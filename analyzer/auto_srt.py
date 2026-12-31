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


_STOPWORDS = {
    "se", "ke", "ki", "ka", "ko", "ne", "hai", "aur", "par", "mein",
    "tha", "the", "thi", "ho", "to", "hi", "bhi", "ek", "ye", "woh",
}


def align_words_to_script(
    detected_words: list[dict[str, Any]],
    script_text: str,
    audio_dur: float,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Rate-aware monotonic alignment onto exact Sec 7 script words."""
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
    raw_matched: dict[int, tuple[float, float]] = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            run_len = i2 - i1
            for k in range(run_len):
                fk = s_keys[i1 + k]
                if run_len == 1 and (fk in _STOPWORDS or len(fk) <= 2):
                    continue  # do not trust lone short/stopword anchors
                dw = detected_words[j1 + k]
                raw_matched[i1 + k] = (float(dw["start"]), float(dw["end"]))

    # Anchor-slope sanity check: drop interior anchors with <0.7 w/s or >6.5 w/s
    sorted_idx = sorted(raw_matched.keys())
    matched: dict[int, tuple[float, float]] = {}
    for pos, s_i in enumerate(sorted_idx):
        st_t, en_t = raw_matched[s_i]
        if pos > 0 and pos < len(sorted_idx) - 1:
            prev_i = sorted_idx[pos - 1]
            dt = st_t - raw_matched[prev_i][1]
            dw_cnt = s_i - prev_i
            if dt > 0.15:
                rate = dw_cnt / dt
                if rate < 0.7 or rate > 6.5:
                    continue
        matched[s_i] = (st_t, en_t)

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
    return enforce_srt_invariants(cues, audio_dur)


def enforce_srt_invariants(cues: list[dict[str, Any]], audio_dur: float | None = None) -> list[dict[str, Any]]:
    """Enforce zero overlaps, sanitizer, orphan merge, min_cue_dur >= 0.25s, and clamp to [0, audio_dur]."""
    cleaned: list[dict[str, Any]] = []
    for c in cues:
        txt = (
            (c.get("text") or "")
            .replace("\u200b", "")
            .replace("\ufeff", "")
            .replace("\u2026", "...")
            .replace("\u2014", " ")
            .replace("\u2013", " ")
            .replace("\u2018", "'")
            .replace("\u2019", "'")
            .replace("\u201c", '"')
            .replace("\u201d", '"')
        )
        txt = re.sub(r"\s+", " ", txt).strip()
        if not txt:
            continue
        s = max(0.0, float(c.get("start", 0.0)))
        e = max(s + 0.05, float(c.get("end", s + 0.25)))
        if audio_dur is not None:
            e = min(audio_dur, e)
            s = min(s, max(0.0, e - 0.05))
        cleaned.append({"start": round(s, 3), "end": round(e, 3), "text": txt})

    cleaned.sort(key=lambda x: (x["start"], x["end"]))

    # Merge 1-word orphan cues into adjacent cues (keeps OM attached to mantra name too)
    merged: list[dict[str, Any]] = []
    i = 0
    while i < len(cleaned):
        cur = cleaned[i]
        toks = cur["text"].split()
        if len(toks) == 1 and len(cleaned) > 1:
            word_u = toks[0].upper().rstrip(".,!?:;")
            attach_next = word_u in ("OM", "AUR", "PAR", "PEHLA", "DOOSRA", "TEESRA", "PHIR", "BAS", "ABHI", "SUBAH")
            if attach_next and i + 1 < len(cleaned):
                cleaned[i + 1]["start"] = cur["start"]
                cleaned[i + 1]["text"] = f"{cur['text']} {cleaned[i + 1]['text']}"
                i += 1
                continue
            elif merged:
                merged[-1]["end"] = cur["end"]
                merged[-1]["text"] = f"{merged[-1]['text']} {cur['text']}"
                i += 1
                continue
            elif i + 1 < len(cleaned):
                cleaned[i + 1]["start"] = cur["start"]
                cleaned[i + 1]["text"] = f"{cur['text']} {cleaned[i + 1]['text']}"
                i += 1
                continue
        merged.append(cur)
        i += 1
    cleaned = merged

    for i in range(1, len(cleaned)):
        if cleaned[i]["start"] < cleaned[i - 1]["end"]:
            cleaned[i]["start"] = cleaned[i - 1]["end"]
        if cleaned[i]["end"] <= cleaned[i]["start"]:
            cleaned[i]["end"] = round(cleaned[i]["start"] + 0.25, 3)
        if audio_dur is not None and cleaned[i]["end"] > audio_dur:
            cleaned[i]["end"] = round(audio_dur, 3)
            cleaned[i]["start"] = round(min(cleaned[i]["start"], max(0.0, audio_dur - 0.05)), 3)

    # Borrow slack to reach min_cue_dur >= 0.25s where room exists
    for i in range(len(cleaned)):
        dur = cleaned[i]["end"] - cleaned[i]["start"]
        if dur < 0.25:
            nxt_s = cleaned[i + 1]["start"] if i + 1 < len(cleaned) else (audio_dur if audio_dur is not None else cleaned[i]["start"] + 0.25)
            cleaned[i]["end"] = round(min(nxt_s, cleaned[i]["start"] + 0.25), 3)

    # Auto-snap tiny trailing silence tails (<= 0.60s) to exact audio_dur so reels never false-halt
    if cleaned and audio_dur is not None:
        tail_gap = float(audio_dur) - float(cleaned[-1]["end"])
        if 0.0 < tail_gap <= 0.60:
            cleaned[-1]["end"] = round(float(audio_dur), 3)

    return cleaned


def align_script_to_speech_segments(
    script_text: str,
    speech_segs: list[tuple[float, float]],
    audio_dur: float,
) -> list[dict[str, Any]]:
    """Distribute script words across active speech segments by character weight with zero lost time."""
    tokens = re.findall(r"\S+", (script_text or "").strip())
    if not tokens:
        return []
    if not speech_segs:
        speech_segs = [(0.0, audio_dur)]
    # Map cumulative active-speech time linearly -> real timeline so zero time is dropped at segment edges
    seg_starts: list[float] = []
    seg_cum: list[float] = [0.0]
    for s, e in speech_segs:
        dur = max(0.05, float(e) - float(s))
        seg_starts.append(float(s))
        seg_cum.append(seg_cum[-1] + dur)
    total_speech = seg_cum[-1]

    def _to_real_time(u_time: float) -> float:
        u_clamped = max(0.0, min(total_speech, u_time))
        for idx in range(len(seg_starts)):
            if u_clamped <= seg_cum[idx + 1] or idx == len(seg_starts) - 1:
                return seg_starts[idx] + (u_clamped - seg_cum[idx])
        return audio_dur

    total_chars = sum(max(1, len(t)) for t in tokens)
    words: list[dict[str, Any]] = []
    u_cursor = 0.0
    for tok in tokens:
        w_dur = (max(1, len(tok)) / total_chars) * total_speech
        w_s = _to_real_time(u_cursor)
        w_e = _to_real_time(u_cursor + w_dur)
        words.append({"text": tok, "start": round(w_s, 3), "end": round(max(w_s + 0.04, w_e), 3)})
        u_cursor += w_dur
    return group_words_into_srt_cues(words, max_words=4, pause_break=0.35, audio_dur=audio_dur)


def validate_bundle_qc(
    duration_sec: float,
    srt_cues: list[dict[str, Any]],
    prompt_text: str = "",
) -> dict[str, Any]:
    """Mirror Claude's pre-flight QC gate on active_bundle."""
    checks: dict[str, str] = {}
    hard_fails: list[str] = []

    if prompt_text:
        dur_1 = f"{duration_sec:.1f}s"
        dur_2 = f"{duration_sec:.2f}s"
        hits = max(prompt_text.count(dur_1), prompt_text.count(dur_2))
        checks["duration_sync"] = "PASS" if hits >= 2 else "FAIL"
        if checks["duration_sync"] == "FAIL":
            hard_fails.append(f"duration_sync ({dur_1}/{dur_2} missing in Sec 1/5/6)")
    else:
        checks["duration_sync"] = "PASS"

    last_end = float(srt_cues[-1]["end"]) if srt_cues else 0.0
    delta = abs(duration_sec - last_end)
    checks["mp3_srt_delta"] = "PASS" if delta <= 0.25 else "FAIL"
    if checks["mp3_srt_delta"] == "FAIL":
        hard_fails.append(f"mp3_srt_delta ({delta:.2f}s > 0.25s)")

    overlaps = sum(1 for i in range(1, len(srt_cues)) if float(srt_cues[i]["start"]) < float(srt_cues[i - 1]["end"]) - 1e-3)
    checks["overlap_count"] = "PASS" if overlaps == 0 else "FAIL"
    if overlaps > 0:
        hard_fails.append(f"overlap_count ({overlaps})")

    min_dur = min((float(c["end"]) - float(c["start"]) for c in srt_cues), default=0.0)
    checks["min_cue_dur"] = "PASS" if min_dur >= 0.25 else ("WARN" if min_dur >= 0.18 else "FAIL")
    if checks["min_cue_dur"] == "FAIL":
        hard_fails.append(f"min_cue_dur ({min_dur:.2f}s < 0.18s)")

    max_wps = max((len(c["text"].split()) / max(0.05, float(c["end"]) - float(c["start"])) for c in srt_cues), default=0.0)
    checks["max_wps"] = "PASS" if max_wps <= 5.5 else "WARN"

    if len(srt_cues) >= 4:
        mid = len(srt_cues) // 2
        w1 = sum(len(c["text"].split()) for c in srt_cues[:mid])
        d1 = max(0.1, float(srt_cues[mid - 1]["end"]) - float(srt_cues[0]["start"]))
        w2 = sum(len(c["text"].split()) for c in srt_cues[mid:])
        d2 = max(0.1, float(srt_cues[-1]["end"]) - float(srt_cues[mid]["start"]))
        r1, r2 = w1 / d1, w2 / d2
        ratio = max(r1, r2) / max(min(r1, r2), 0.01)
    else:
        ratio = 1.0
    checks["half_rate_ratio"] = "PASS" if ratio <= 2.0 else "FAIL"
    if ratio > 2.2:
        hard_fails.append(f"half_rate_ratio ({ratio:.2f} > 2.2)")

    dev_cnt = sum(1 for c in srt_cues for ch in c["text"] if "\u0900" <= ch <= "\u097f")
    checks["devanagari_count"] = "PASS" if dev_cnt == 0 else "FAIL"
    if dev_cnt > 0:
        hard_fails.append(f"devanagari_count ({dev_cnt})")

    # Fast-Flash Guard: flag any cue with >= 3 words and duration < 0.55s
    fast_flash = [
        {"text": c["text"], "dur": round(float(c["end"]) - float(c["start"]), 3)}
        for c in srt_cues
        if len(c["text"].split()) >= 3 and (float(c["end"]) - float(c["start"])) < 0.55
    ]
    checks["fast_flash_guard"] = "PASS" if not fast_flash else "WARN"

    # Micro-Gap Policy: <= 0.7s -> HOLD, > 0.7s -> CLEAR
    gap_policy = []
    for i in range(1, len(srt_cues)):
        gap = round(float(srt_cues[i]["start"]) - float(srt_cues[i - 1]["end"]), 3)
        if gap > 0.01:
            gap_policy.append({"after_idx": i - 1, "gap_sec": gap, "policy": "HOLD" if gap <= 0.7 else "CLEAR"})

    return {
        "checks": checks,
        "hard_fails": hard_fails,
        "passed": len(hard_fails) == 0,
        "half_rate_ratio": round(ratio, 2),
        "fast_flash_cues": fast_flash,
        "gap_policy": gap_policy,
    }
