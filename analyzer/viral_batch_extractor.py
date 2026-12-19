"""100% local, zero-API-key MP4/MP3 Upload -> Story Extractor -> Master Prompt Generator."""

from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
VAULT_DIR = BASE_DIR / "data" / "viral_vault"
MASTER_PROMPT_PATH = BASE_DIR / "data" / "master_prompt.txt"

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a"}


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", text.strip().lower()).strip("_")
    return slug[:60] or "uploaded_media"


def has_arabic_urdu_script(text: str) -> bool:
    """Return True if text contains any Arabic/Urdu Unicode characters."""
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))


def devanagari_to_hinglish(text: str) -> str:
    """Convert Hindi Devanagari text to clean, natural spoken Hinglish (Roman)."""
    if not text:
        return ""
    try:
        from indic_transliteration import sanscript
        out = sanscript.transliterate(text, sanscript.DEVANAGARI, sanscript.ITRANS)
    except Exception:
        return text

    out = out.replace(".n", "n").replace(".m", "n").replace("M", "n")
    out = out.replace("A", "a").replace("I", "i").replace("U", "u")
    out = out.replace("~", "").replace("^", "")
    out = re.sub(r"\s+", " ", out).strip().lower()
    # Capitalize sentence starts
    sentences = re.split(r"([.!?]\s+)", out)
    result = []
    for idx, part in enumerate(sentences):
        if idx % 2 == 0 and part:
            result.append(part[0].upper() + part[1:])
        else:
            result.append(part)
    return "".join(result).strip()


def _load_master_prompt() -> str:
    if MASTER_PROMPT_PATH.exists():
        return MASTER_PROMPT_PATH.read_text(encoding="utf-8")
    return "## 5. CHARACTER CONSISTENCY REFERENCES\n{additional_references}\n\n## 6. STORY SCRIPT\n{story_script}"


def build_master_prompt_from_transcript(
    transcript: str,
    segments: list[dict[str, Any]],
    duration_sec: float,
    story_title: str,
    epic_source: str,
) -> str:
    """Populate data/master_prompt.txt Sections 5 and 6 using local Whisper segments & transcript."""
    if segments:
        beat_lines = [
            f"- {seg['start']:.1f}s – {seg['end']:.1f}s: {seg['text']}"
            for seg in segments
        ]
    else:
        beat_lines = [f"- 0.0s – {duration_sec:.1f}s: {transcript[:120]}"]

    beats_block = "\n".join(beat_lines)
    additional_references = (
        f"- **Story Title:** {story_title}\n"
        f"- **Epic / Source:** {epic_source or 'Indian Mythology'}\n"
        f"- **Exact Audio Duration:** {duration_sec:.2f}s\n\n"
        f"Scene Direction / Timestamped Beats:\n{beats_block}"
    )

    template = _load_master_prompt()
    return template.format(
        additional_references=additional_references.strip(),
        story_script=transcript.strip(),
    ).strip()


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
        vad_filter=True,
        initial_prompt="यह एक हिंदी पौराणिक कथा है। राम, लक्ष्मण, हनुमान, रावण, अहिरावण, पंचमुखी, पाताल, दीपक, नरसिंह, हिरण्यकशिपु।",
    )

    segments: list[dict[str, Any]] = []
    plain_parts: list[str] = []
    ts_lines: list[str] = []
    for seg in raw_segments:
        txt = seg.text.strip()
        if txt:
            segments.append({"start": round(seg.start, 2), "end": round(seg.end, 2), "text": txt})
            plain_parts.append(txt)
            ts_lines.append(f"[{seg.start:.2f}s - {seg.end:.2f}s] {txt}")

    transcript = " ".join(plain_parts).strip()
    duration_sec = round(float(getattr(info, "duration", 0.0) or 0.0), 2)

    out_txt.write_text(
        transcript + "\n\n--- TIMESTAMPED SEGMENTS ---\n" + "\n".join(ts_lines),
        encoding="utf-8",
    )

    master_prompt = build_master_prompt_from_transcript(
        transcript=transcript,
        segments=segments,
        duration_sec=duration_sec,
        story_title=title,
        epic_source=epic_source,
    )
    out_prompt.write_text(master_prompt, encoding="utf-8")

    return {
        "slug": slug,
        "filename": filename,
        "title": title,
        "epic_source": epic_source,
        "duration_sec": duration_sec,
        "audio_path": str(out_mp3),
        "transcript_path": str(out_txt),
        "prompt_path": str(out_prompt),
        "transcript": transcript,
        "transcript_hinglish": devanagari_to_hinglish(transcript),
        "has_urdu": has_arabic_urdu_script(transcript),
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
