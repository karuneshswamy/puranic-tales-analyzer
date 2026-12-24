"""Local faster-whisper + script-guided Roman Hinglish SRT generator."""

from __future__ import annotations

import difflib
import re
from pathlib import Path
from typing import Any

from analyzer.audio_trimmer import format_srt

_MODEL_CACHE: dict[str, Any] = {}

_DEV_MAP: dict[str, str] = {
    "अ": "a", "आ": "a", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ऋ": "ri",
    "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "अं": "an", "अः": "ah",
    "ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "ृ": "ri",
    "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ं": "n", "ः": "h", "ँ": "n",
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n",
    "च": "ch", "छ": "ch", "ज": "j", "झ": "jh", "ञ": "n",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "f", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v", "श": "s", "ष": "s", "स": "s", "ह": "h",
    "क्ष": "ksh", "त्र": "tr", "ज्ञ": "gy", "ड़": "d", "ढ़": "dh", "ज़": "j", "फ़": "f", "क़": "k",
    "्": "",
}


def transcribe_words(
    audio_path: Path | str,
    model_size: str = "small",
    language: str = "hi",
    initial_prompt: str = "",
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Transcribe word-level timestamps using cached faster-whisper (lazy import)."""
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("Install local Whisper for auto-SRT: pip install faster-whisper") from exc

    if model_size not in _MODEL_CACHE:
        _MODEL_CACHE[model_size] = WhisperModel(model_size, device="cpu", compute_type="int8")
    model = _MODEL_CACHE[model_size]

    import os
    import subprocess
    import tempfile
    import wave
    import numpy as np

    tmp_wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(audio_path), "-ar", "16000", "-ac", "1", "-sample_fmt", "s16", "-loglevel", "error", tmp_wav],
            check=True,
        )
        with wave.open(tmp_wav, "rb") as wf:
            frames = wf.readframes(wf.getnframes())
        audio_array = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)

    segs_gen, _ = model.transcribe(
        audio_array,
        language=None if language == "auto" else language,
        initial_prompt=initial_prompt or None,
        word_timestamps=True,
        vad_filter=False,
    )
    words: list[dict[str, Any]] = []
    segments: list[dict[str, Any]] = []
    for seg in segs_gen:
        segments.append({"text": (seg.text or "").strip(), "start": float(seg.start), "end": float(seg.end)})
        for w in getattr(seg, "words", []) or []:
            txt = (w.word or "").strip()
            if txt:
                words.append({"text": txt, "start": float(w.start), "end": float(w.end)})
    return words, segments


def phonetic_fold(word: str) -> str:
    """Fold Devanagari or Roman Hinglish word into a compact ASCII phonetic key."""
    out: list[str] = []
    for ch in word:
        if "\u0900" <= ch <= "\u097f":
            out.append(_DEV_MAP.get(ch, ""))
        else:
            out.append(ch)
    s = "".join(out).lower()
    s = re.sub(r"[^a-z0-9]", "", s)
    for src, dst in (("ph", "f"), ("w", "v"), ("ee", "i"), ("oo", "u"), ("aa", "a"), ("sh", "s"), ("chh", "ch"), ("z", "j"), ("q", "k")):
        s = s.replace(src, dst)
    s = re.sub(r"(.)\1+", r"\1", s)
    return s


def align_words_to_script(
    detected_words: list[dict[str, Any]],
    script_text: str,
    audio_dur: float,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Align detected word timestamps onto exact Sec 7 script words."""
    clean = (
        (script_text or "")
        .replace("\u200b", "")
        .replace("\ufeff", "")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )
    script_tokens = re.findall(r"\S+", clean.strip())
    if not detected_words or not script_tokens:
        return [], {
            "matched_ratio": 0.0,
            "script_word_count": len(script_tokens),
            "detected_word_count": len(detected_words),
            "has_devanagari_fallback": False,
        }

    s_keys = [phonetic_fold(w) for w in script_tokens]
    d_keys = [phonetic_fold(w["text"]) for w in detected_words]

    sm = difflib.SequenceMatcher(None, s_keys, d_keys, autojunk=False)
    matched: dict[int, tuple[float, float]] = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                dw = detected_words[j1 + k]
                matched[i1 + k] = (float(dw["start"]), float(dw["end"]))

    # Interpolate unmatched runs proportionally by character count
    aligned: list[dict[str, Any]] = [{"text": tok, "start": 0.0, "end": 0.0} for tok in script_tokens]
    idx = 0
    while idx < len(script_tokens):
        if idx in matched:
            aligned[idx]["start"], aligned[idx]["end"] = matched[idx]
            idx += 1
            continue
        run_start = idx
        while idx < len(script_tokens) and idx not in matched:
            idx += 1
        run_end = idx
        t_left = aligned[run_start - 1]["end"] if run_start > 0 else 0.0
        t_right = matched[run_end][0] if run_end < len(script_tokens) else audio_dur
        t_right = max(t_left + 0.05 * (run_end - run_start), min(audio_dur, t_right))
        total_chars = sum(max(1, len(script_tokens[k])) for k in range(run_start, run_end))
        cur = t_left
        for k in range(run_start, run_end):
            frac = max(1, len(script_tokens[k])) / total_chars
            nxt = min(audio_dur, cur + frac * (t_right - t_left))
            aligned[k]["start"] = round(cur, 3)
            aligned[k]["end"] = round(max(cur + 0.04, nxt), 3)
            cur = aligned[k]["end"]

    stats = {
        "matched_ratio": round(len(matched) / max(1, len(script_tokens)), 3),
        "script_word_count": len(script_tokens),
        "detected_word_count": len(detected_words),
        "has_devanagari_fallback": False,
    }
    return aligned, stats


def group_words_into_srt_cues(
    words: list[dict[str, Any]],
    max_words: int = 4,
    pause_break: float = 0.35,
    audio_dur: float | None = None,
) -> list[dict[str, Any]]:
    """Group aligned words into 2-4 word monotonic SRT cues."""
    if not words:
        return []
    cues: list[dict[str, Any]] = []
    chunk: list[dict[str, Any]] = []
    for i, w in enumerate(words):
        chunk.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (float(nxt["start"]) - float(w["end"])) if nxt else 0.0
        txt = w["text"].strip()
        sent_end = txt.endswith((".", "?", "!", "..."))
        clause_end = txt.endswith((",", "—")) and len(chunk) >= 2
        if len(chunk) >= max_words or sent_end or clause_end or (nxt and gap > pause_break) or nxt is None:
            c_start = float(chunk[0]["start"])
            c_end = max(c_start + 0.08, float(chunk[-1]["end"]))
            if audio_dur is not None:
                c_end = min(audio_dur, c_end)
                c_start = min(c_start, max(0.0, c_end - 0.05))
            cues.append({"start": round(c_start, 3), "end": round(c_end, 3), "text": " ".join(x["text"] for x in chunk)})
            chunk = []
    return cues
