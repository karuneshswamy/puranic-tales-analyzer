"""100% local, zero-API-key MP4/MP3 Upload -> Story Extractor -> Master Prompt Generator."""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
VAULT_DIR = BASE_DIR / "data" / "viral_vault"
MASTER_PROMPT_PATH = BASE_DIR / "data" / "master_prompt.txt"
CHARACTERS_PATH = BASE_DIR / "data" / "characters.json"

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a"}


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", text.strip().lower()).strip("_")
    return slug[:60] or "uploaded_media"


MYTH_FIXES: list[tuple[str, str]] = [
    (r"\baheeraavan\b", "Ahiravan"),
    (r"\bnrsing\b", "Narasimha"),
    (r"\bgarur\b", "Garuda"),
    (r"\bhay agreef\b", "Hayagriva"),
    (r"\bmakar dhaj\b", "Makardhwaj"),
    (r"\bhirannya kashippu\b", "Hiranyakashipu"),
    (r"\b(paj|pach)\b", "paanch"),
    (r"\bdonkey\b", "gada"),
    (r"\bhanumana\b", "Hanuman"),
    (r"\braavana\b", "Ravan"),
    (r"\bdeepaka\b", "deepak"),
]


def has_non_roman_chars(text: str) -> bool:
    """Return True if text contains Devanagari (\\u0900-\\u097F) or Urdu/Arabic (\\u0600-\\u06FF)."""
    return bool(re.search(r"[\u0900-\u097F\u0600-\u06FF]", text or ""))


def has_arabic_urdu_script(text: str) -> bool:
    """Return True if text contains any Arabic/Urdu Unicode characters."""
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))


def _collapse_repeats(text: str) -> str:
    """Strip Whisper repetition loops like 'jalatititititi...'."""
    if not text:
        return ""
    cleaned = re.sub(r"([a-zA-Z]{2,3})\1{2,}", r"\1", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"(\b\w{1,3})\1{2,}", r"\1", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"(.)\1{3,}", r"\1\1", cleaned)
    return cleaned


def _urdu_to_hindi(text: str) -> str:
    """Translate any Urdu/Arabic script in text to Devanagari Hindi via deep-translator."""
    if not text or not re.search(r"[\u0600-\u06FF]", text):
        return text
    try:
        from deep_translator import GoogleTranslator
        translated = GoogleTranslator(source="ur", target="hi").translate(text)
        return translated or text
    except Exception:
        return text


def devanagari_to_hinglish(text: str) -> str:
    """Convert Hindi/Urdu text to clean, natural spoken Hinglish (Roman)."""
    if not text:
        return ""
    text = _collapse_repeats(text)
    text = _urdu_to_hindi(text)
    try:
        from indic_transliteration import sanscript
        out = sanscript.transliterate(text, sanscript.DEVANAGARI, sanscript.ITRANS)
    except Exception:
        out = text

    out = out.replace(".n", "n").replace(".m", "n").replace("M", "n")
    out = out.replace("A", "a").replace("I", "i").replace("U", "u")
    out = out.replace("~", "").replace("^", "").replace("|", "").replace("\u093c", "")
    out = out.replace("کو", "ko")
    out = re.sub(r"\s+", " ", out).strip().lower()

    for pattern, repl in MYTH_FIXES:
        out = re.sub(pattern, repl, out, flags=re.IGNORECASE)

    # Capitalize sentence starts
    sentences = re.split(r"([.!?]\s+)", out)
    result = []
    for idx, part in enumerate(sentences):
        if idx % 2 == 0 and part:
            result.append(part[0].upper() + part[1:])
        else:
            result.append(part)
    return "".join(result).strip()


def _format_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def build_srt_from_segments(segments: list[dict[str, Any]]) -> str:
    """Build uppercase Roman Hinglish .srt captions (2-5 words per cue when possible)."""
    cues: list[str] = []
    cue_idx = 1
    for seg in segments:
        words = seg["text"].upper().split()
        if not words:
            continue
        start = float(seg["start"])
        end = float(seg["end"])
        dur = max(0.2, end - start)
        chunks = [words[i : i + 4] for i in range(0, len(words), 4)]
        step = dur / len(chunks)
        for c_i, chunk in enumerate(chunks):
            c_start = start + c_i * step
            c_end = start + (c_i + 1) * step
            cues.append(f"{cue_idx}\n{_format_srt_ts(c_start)} --> {_format_srt_ts(c_end)}\n{' '.join(chunk)}\n")
            cue_idx += 1
    return "\n".join(cues).strip()


def _load_master_prompt() -> str:
    if MASTER_PROMPT_PATH.exists():
        return MASTER_PROMPT_PATH.read_text(encoding="utf-8")
    return "## 5. CHARACTER CONSISTENCY REFERENCES\n{additional_references}\n\n## 6. STORY SCRIPT\n{story_script}"


def _detect_characters_from_json(text: str) -> list[str]:
    """Auto-detect characters from data/characters.json using word-boundary regex."""
    if not text or not CHARACTERS_PATH.exists():
        return []
    try:
        chars = json.loads(CHARACTERS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []
    low = text.lower()
    matched: list[str] = []
    seen: set[str] = set()
    for c in chars:
        name = c.get("name", "")
        if not name or name in seen:
            continue
        terms = [name.lower()] + [a.lower() for a in c.get("aliases", []) if a]
        if any(re.search(rf"\b{re.escape(t)}\b", low) for t in terms):
            seen.add(name)
            matched.append(f"- **[{name.upper()}]** ({c.get('series', '')}): {c.get('visual_spec', '')}")
    return matched


def build_master_prompt_from_transcript(
    transcript: str,
    segments: list[dict[str, Any]],
    duration_sec: float,
    story_title: str,
    epic_source: str,
) -> str:
    """Populate data/master_prompt.txt Sections 6 and 7 using local Whisper segments & transcript."""
    if segments:
        beat_lines = [
            f"- {seg['start']:.1f}s – {seg['end']:.1f}s: {seg['text']}"
            for seg in segments
        ]
    else:
        beat_lines = [f"- 0.0s – {duration_sec:.1f}s: {transcript[:120]}"]

    beats_block = "\n".join(beat_lines)
    detected_chars = _detect_characters_from_json(f"{story_title} {transcript}")
    char_block = (
        "\n### Active Characters Detected in This Story\n" + "\n".join(detected_chars) + "\n"
        if detected_chars
        else ""
    )

    additional_references = (
        f"{char_block}\n"
        f"Scene Direction / Timestamped Beats:\n{beats_block}"
    )

    template = _load_master_prompt()
    dur_str = f"{duration_sec:.1f}s"
    return (
        template
        .replace("{story_title}", story_title.strip() or "PuranicTales Story")
        .replace("{audio_duration}", dur_str)
        .replace("{additional_references}", additional_references.strip())
        .replace("{story_script}", transcript.strip())
        .strip()
    )


def process_uploaded_media(
    file_bytes: bytes,
    filename: str,
    story_title: str = "",
    epic_source: str = "",
    whisper_model: str = "base",
) -> dict[str, Any]:
    """Extract/save MP3, transcribe locally with faster-whisper, and build Master Prompt."""
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    stem = Path(filename).stem
    ext = Path(filename).suffix.lower()
    title = story_title.strip() or stem.replace("_", " ").replace("-", " ").title()
    slug = _slugify(stem)

    item_dir = VAULT_DIR / slug
    item_dir.mkdir(parents=True, exist_ok=True)
    out_mp3 = item_dir / "audio.mp3"
    out_txt = item_dir / "transcript.txt"
    out_prompt = item_dir / "master_prompt_ready.txt"

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_in = Path(tmp_dir) / f"input{ext}"
        tmp_in.write_bytes(file_bytes)

        if ext in VIDEO_EXTS:
            cmd = [
                "ffmpeg", "-y", "-i", str(tmp_in),
                "-vn", "-acodec", "libmp3lame", "-q:a", "2", str(out_mp3),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if res.returncode != 0:
                raise RuntimeError(f"ffmpeg failed: {res.stderr.strip()}")
        elif ext == ".mp3":
            out_mp3.write_bytes(file_bytes)
        else:
            cmd = [
                "ffmpeg", "-y", "-i", str(tmp_in),
                "-acodec", "libmp3lame", "-q:a", "2", str(out_mp3),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if res.returncode != 0:
                raise RuntimeError(f"ffmpeg failed: {res.stderr.strip()}")

    from faster_whisper import WhisperModel
    model = WhisperModel(whisper_model, device="cpu", compute_type="int8")

    def _load_audio_16k_mono(audio_path: str) -> np.ndarray:
        cmd = [
            "ffmpeg", "-nostdin", "-threads", "0",
            "-i", str(audio_path),
            "-f", "s16le", "-ac", "1", "-acodec", "pcm_s16le", "-ar", "16000", "-"
        ]
        proc = subprocess.run(cmd, capture_output=True, check=True)
        return np.frombuffer(proc.stdout, np.int16).flatten().astype(np.float32) / 32768.0

    audio_array = _load_audio_16k_mono(str(out_mp3))
    raw_segments, info = model.transcribe(
        audio_array,
        language="hi",
        task="transcribe",
        beam_size=5,
        temperature=0.0,
        condition_on_previous_text=False,
        vad_filter=True,
        initial_prompt="यह एक हिंदी पौराणिक कथा है। राम, लक्ष्मण, हनुमान, रावण, अहिरावण, पंचमुखी, पाताल, दीपक, नरसिंह, हिरण्यकशिपु।",
    )

    segments: list[dict[str, Any]] = []
    raw_parts: list[str] = []
    hinglish_parts: list[str] = []
    ts_lines: list[str] = []
    for seg in raw_segments:
        raw_txt = seg.text.strip()
        if raw_txt:
            h_txt = devanagari_to_hinglish(raw_txt)
            segments.append({"start": round(seg.start, 2), "end": round(seg.end, 2), "text": h_txt})
            raw_parts.append(raw_txt)
            hinglish_parts.append(h_txt)
            ts_lines.append(f"[{seg.start:.2f}s - {seg.end:.2f}s] {h_txt}")

    raw_transcript = " ".join(raw_parts).strip()
    hinglish_transcript = " ".join(hinglish_parts).strip()
    duration_sec = round(float(getattr(info, "duration", 0.0) or 0.0), 2)

    out_txt.write_text(
        hinglish_transcript + "\n\n--- TIMESTAMPED SEGMENTS (HINGLISH) ---\n" + "\n".join(ts_lines),
        encoding="utf-8",
    )

    master_prompt = build_master_prompt_from_transcript(
        transcript=hinglish_transcript,
        segments=segments,
        duration_sec=duration_sec,
        story_title=title,
        epic_source=epic_source,
    )
    out_prompt.write_text(master_prompt, encoding="utf-8")

    srt_text = build_srt_from_segments(segments)
    (item_dir / "captions.srt").write_text(srt_text, encoding="utf-8")

    return {
        "slug": slug,
        "filename": filename,
        "title": title,
        "epic_source": epic_source,
        "duration_sec": duration_sec,
        "audio_path": str(out_mp3),
        "transcript_path": str(out_txt),
        "prompt_path": str(out_prompt),
        "transcript": raw_transcript,
        "transcript_hinglish": hinglish_transcript,
        "srt_text": srt_text,
        "has_non_roman_chars": has_non_roman_chars(hinglish_transcript),
        "has_urdu": has_arabic_urdu_script(raw_transcript),
        "segments": segments,
        "master_prompt": master_prompt,
    }


def list_saved_vault_items() -> list[dict[str, str]]:
    """List previously saved folders inside data/viral_vault/."""
    if not VAULT_DIR.exists():
        return []
    items: list[dict[str, str]] = []
    for p in sorted(VAULT_DIR.iterdir()):
        if p.is_dir():
            items.append(
                {
                    "slug": p.name,
                    "has_audio": "Yes" if (p / "audio.mp3").exists() else "No",
                    "has_transcript": "Yes" if (p / "transcript.txt").exists() else "No",
                    "has_prompt": "Yes" if (p / "master_prompt_ready.txt").exists() else "No",
                }
            )
    return items
