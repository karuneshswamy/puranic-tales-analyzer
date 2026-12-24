"""Free & Unlimited local Voiceover Studio backend using edge-tts + ffmpeg."""

from __future__ import annotations

import asyncio
import concurrent.futures
import json
import re
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any

OUTPUTS_DIR = Path(__file__).resolve().parent.parent / "outputs" / "voiceovers"


def clean_script(raw_text: str) -> str:
    """Strip ElevenLabs [bracket] tags and collapse extra whitespace."""
    cleaned = re.sub(r"\[[^\]]+\]\s*", "", raw_text or "")
    return re.sub(r"\s+", " ", cleaned).strip()


def run_async(coro: Any) -> Any:
    """Windows-safe async runner compatible with Streamlit's running event loop."""
    try:
        asyncio.get_running_loop()
        in_loop = True
    except RuntimeError:
        in_loop = False
    if not in_loop:
        return asyncio.run(coro)
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
        return ex.submit(asyncio.run, coro).result()


def _format_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _probe_duration(path: Path) -> float:
    if not shutil.which("ffprobe"):
        return 0.0
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=False,
    )
    try:
        return max(0.0, float(res.stdout.strip()))
    except Exception:
        return 0.0


async def _synthesize_edge_tts(text: str, voice: str, rate: str, pitch: str, raw_mp3: Path) -> list[dict[str, Any]]:
    import edge_tts

    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    words: list[dict[str, Any]] = []
    with open(raw_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start_s = chunk["offset"] / 10_000_000.0
                dur_s = chunk["duration"] / 10_000_000.0
                words.append({"text": chunk["text"], "start": start_s, "end": start_s + dur_s})
    return words


def generate_voiceover(
    script: str,
    voice: str = "hi-IN-MadhurNeural",
    rate: str = "-5%",
    pitch: str = "-2Hz",
    max_words_per_cue: int = 4,
    trim_silence: bool = True,
) -> dict[str, Any]:
    """Generate MP3 + word-synced SRT locally via edge-tts and optional ffmpeg silence trim."""
    cleaned = clean_script(script)
    if not cleaned:
        raise ValueError("Script is empty after stripping [tags].")

    slug = re.sub(r"[^a-zA-Z0-9]+", "_", cleaned[:30]).strip("_").lower() or "voiceover"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = OUTPUTS_DIR / f"{stamp}_{slug}"
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_mp3 = out_dir / "raw.mp3"
    final_mp3 = out_dir / "narration.mp3"
    srt_path = out_dir / "narration.srt"

    words: list[dict[str, Any]] = []
    last_err: Exception | None = None
    for attempt in range(3):
        try:
            words = run_async(_synthesize_edge_tts(cleaned, voice, rate, pitch, raw_mp3))
            last_err = None
            break
        except Exception as exc:
            last_err = exc
            if attempt < 2:
                time.sleep(1.0)
    if last_err is not None:
        raise RuntimeError(f"edge-tts failed after 3 attempts: {last_err}") from last_err

    warnings: list[str] = []
    cut_sec = 0.0
    if trim_silence and shutil.which("ffmpeg"):
        det = subprocess.run(
            ["ffmpeg", "-i", str(raw_mp3), "-af", "silencedetect=noise=-40dB:d=0.02", "-f", "null", "-"],
            capture_output=True, text=True, check=False,
        )
        silences: list[tuple[float, float]] = []
        cur_s: float | None = None
        for line in det.stderr.splitlines():
            ms = re.search(r"silence_start:\s*([0-9.]+)", line)
            me = re.search(r"silence_end:\s*([0-9.]+)", line)
            if ms:
                cur_s = float(ms.group(1))
            elif me and cur_s is not None:
                silences.append((cur_s, float(me.group(1))))
                cur_s = None

        if silences and silences[0][0] <= 0.02:
            cut_sec = max(0.0, silences[0][1] - 0.05)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(raw_mp3),
                    "-af", "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB:start_silence=0.05",
                    "-c:a", "libmp3lame", "-q:a", "2", str(final_mp3),
                ],
                check=True, capture_output=True,
            )
        else:
            shutil.copy2(raw_mp3, final_mp3)

        for s_st, s_en in silences:
            gap = s_en - s_st
            if (s_st < 8.0 and gap > 0.20) or (s_st >= 8.0 and gap > 0.30):
                warnings.append(f"Internal gap {gap:.2f}s at {s_st:.2f}s–{s_en:.2f}s")
    else:
        shutil.copy2(raw_mp3, final_mp3)
        if trim_silence and not shutil.which("ffmpeg"):
            warnings.append("ffmpeg not found on PATH — skipped leading-silence trim.")

    # Group words into 2-4 word SRT cues
    cues: list[dict[str, Any]] = []
    chunk: list[dict[str, Any]] = []
    for i, w in enumerate(words):
        chunk.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        txt = w["text"].strip()
        is_end = txt.endswith(("।", ".", "?", "!", "—", ","))
        if len(chunk) >= max_words_per_cue or is_end or nxt is None:
            s_t = max(0.0, chunk[0]["start"] - cut_sec)
            e_t = max(s_t + 0.08, chunk[-1]["end"] - cut_sec)
            cues.append({"start": s_t, "end": e_t, "text": " ".join(x["text"] for x in chunk)})
            chunk = []

    srt_text = "\n".join(
        f"{i}\n{_format_srt_ts(c['start'])} --> {_format_srt_ts(c['end'])}\n{c['text']}\n"
        for i, c in enumerate(cues, 1)
    ).strip()
    srt_path.write_text(srt_text, encoding="utf-8")

    dur_sec = _probe_duration(final_mp3) or (cues[-1]["end"] if cues else 0.0)
    wc = len(cleaned.split())
    meta = {
        "created_at": stamp,
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
        "duration_sec": round(dur_sec, 2),
        "word_count": wc,
        "silence_cut_sec": round(cut_sec, 3),
        "preview": cleaned[:80],
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return {
        "mp3_path": str(final_mp3),
        "srt_path": str(srt_path),
        "srt_text": srt_text,
        "duration_sec": round(dur_sec, 2),
        "word_count": wc,
        "silence_cut_sec": round(cut_sec, 3),
        "warnings": warnings,
    }


def list_voiceover_history() -> list[dict[str, Any]]:
    """List saved voiceovers newest-first."""
    if not OUTPUTS_DIR.exists():
        return []
    items: list[dict[str, Any]] = []
    for d in sorted(OUTPUTS_DIR.iterdir(), reverse=True):
        if not d.is_dir():
            continue
        meta_p = d / "meta.json"
        mp3_p = d / "narration.mp3"
        srt_p = d / "narration.srt"
        if not mp3_p.exists():
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
        items.append({
            "folder": str(d),
            "name": d.name,
            "mp3_path": str(mp3_p),
            "srt_path": str(srt_p),
            "meta": meta,
        })
    return items


def delete_voiceover(folder_path: str) -> None:
    """Delete a saved voiceover folder from disk."""
    p = Path(folder_path)
    if p.exists() and p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
