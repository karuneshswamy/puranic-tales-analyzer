"""100% local, API-key-free 100K+ Viral Reel Batch Extractor (yt-dlp + faster-whisper + ffmpeg)."""

from __future__ import annotations

import json
import random
import subprocess
import time
from pathlib import Path
from typing import Any

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
VAULT_DIR = BASE_DIR / "data" / "viral_vault"
INDEX_CSV = VAULT_DIR / "viral_index.csv"

INDEX_COLUMNS = [
    "reel_id",
    "url",
    "creator",
    "views",
    "likes",
    "duration_sec",
    "opening_hook",
    "caption",
    "audio_path",
    "transcript_path",
]


def ensure_vault() -> None:
    VAULT_DIR.mkdir(parents=True, exist_ok=True)
    if not INDEX_CSV.exists():
        pd.DataFrame(columns=INDEX_COLUMNS).to_csv(INDEX_CSV, index=False)


def load_viral_index() -> pd.DataFrame:
    """Load previously extracted Reels from data/viral_vault/viral_index.csv."""
    ensure_vault()
    try:
        return pd.read_csv(INDEX_CSV)
    except Exception:
        return pd.DataFrame(columns=INDEX_COLUMNS)


def build_claude_rewrite_prompt(transcript: str, caption: str, creator: str) -> str:
    """Wrap an extracted viral transcript into the @puranic._tales 5-beat Hinglish rewrite prompt."""
    return f"""Rewrite this viral mythology Reel into an original, high-retention 140–175 word Hinglish voiceover script for **@puranic._tales** following my strict 5-Beat Viral Formula:

### Reference Inspiration
- **Original Creator:** {creator}
- **Original Caption:** {caption[:300]}

### Original Spoken Transcript
{transcript}

### Strict 5-Beat Rewrite Rules
1. **Beat 1 — Statement / Paradox Hook (0–3s, max 16 words):** Bold contradiction or unfair fate. NO "Aaj hum", "Kya aapko pata hai", or "3 secrets".
2. **Beat 2 — Immediate Conflict (3–18s):** Drop straight into the crisis (max 2 named characters).
3. **Beat 3 — Impossible Rule / Escalation (18–42s):** Short 8–14 word punchy sentences.
4. **Beat 4 — Emotional / Divine Payoff (42–60s):** 2 crisp high-contrast lines.
5. **Beat 5 — Share or Cliffhanger CTA (60–75s):** Part-2 Cliffhanger or Emotional DM Share Trigger (NO generic "Aisi hi aur kahaniyon ke liye follow karein").

Output ONLY the revised spoken Hinglish script."""


def _run_yt_dlp_json(target: str, cookies_path: str | None = None, max_scan: int = 20) -> list[dict[str, Any]]:
    """Fetch metadata JSON entries using yt-dlp without downloading video."""
    cmd = ["yt-dlp", "--dump-json", "--no-warnings", "--ignore-errors", "--playlist-end", str(max_scan)]
    if cookies_path:
        cmd.extend(["--cookies", cookies_path])
    cmd.append(target)

    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    entries: list[dict[str, Any]] = []
    for line in res.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except Exception:
            continue
    return entries


def _download_audio_mp3(url: str, out_mp3: Path, cookies_path: str | None = None) -> bool:
    """Download audio-only MP3 using yt-dlp + ffmpeg."""
    out_template = str(out_mp3.with_suffix("")) + ".%(ext)s"
    cmd = [
        "yt-dlp",
        "-x",
        "--audio-format",
        "mp3",
        "--no-warnings",
        "-o",
        out_template,
    ]
    if cookies_path:
        cmd.extend(["--cookies", cookies_path])
    cmd.append(url)
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return res.returncode == 0 and out_mp3.exists()


def _transcribe_mp3_local(mp3_path: Path, model_size: str = "base") -> str:
    """Transcribe MP3 locally using faster-whisper (auto-detecting Hindi/Hinglish/English)."""
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(mp3_path), beam_size=1, vad_filter=True)
    return " ".join(seg.text.strip() for seg in segments if seg.text.strip()).strip()


def extract_viral_reels(
    mode: str,
    urls: list[str],
    creator_handle: str,
    min_views: int = 100000,
    include_hidden_views: bool = False,
    whisper_model: str = "base",
    cookies_path: str | None = None,
    max_scan: int = 20,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Scan URLs or Creator Handle, filter by views, download MP3, transcribe, and save to vault."""
    ensure_vault()
    targets: list[str] = []
    if mode == "Batch URLs":
        targets = [u.strip() for u in urls if u.strip()]
    else:
        handle = creator_handle.strip().lstrip("@")
        if handle:
            targets = [f"https://www.instagram.com/{handle}/reels/"]

    extracted: list[dict[str, Any]] = []
    logs: list[str] = []
    existing_df = load_viral_index()

    for t_idx, target in enumerate(targets):
        if t_idx > 0:
            time.sleep(random.uniform(2.0, 4.0))

        entries = _run_yt_dlp_json(target, cookies_path=cookies_path, max_scan=max_scan)
        if not entries:
            logs.append(f"No metadata returned for `{target}` (may require cookies.txt or be private).")
            continue

        for entry in entries:
            reel_id = str(entry.get("id") or f"reel_{int(time.time())}")
            url = entry.get("webpage_url") or target
            views = entry.get("view_count")
            likes = entry.get("like_count") or 0
            duration = float(entry.get("duration") or 0.0)
            creator = entry.get("uploader") or entry.get("channel") or creator_handle or "unknown"
            caption = (entry.get("description") or "").strip()

            if views is None:
                if not include_hidden_views:
                    logs.append(f"Skipped `{reel_id}` (hidden view count).")
                    continue
                views_val = -1
            else:
                views_val = int(views)
                if views_val < min_views:
                    logs.append(f"Skipped `{reel_id}` ({views_val:,} views < {min_views:,}).")
                    continue

            reel_dir = VAULT_DIR / reel_id
            reel_dir.mkdir(parents=True, exist_ok=True)
            mp3_path = reel_dir / "audio.mp3"
            txt_path = reel_dir / "transcript.txt"

            if not mp3_path.exists():
                time.sleep(random.uniform(2.0, 3.5))
                ok = _download_audio_mp3(url, mp3_path, cookies_path=cookies_path)
                if not ok:
                    logs.append(f"Failed audio download for `{reel_id}`.")
                    continue

            if txt_path.exists():
                transcript = txt_path.read_text(encoding="utf-8").strip()
            else:
                transcript = _transcribe_mp3_local(mp3_path, model_size=whisper_model)
                txt_path.write_text(transcript, encoding="utf-8")

            opening_hook = " ".join(transcript.split()[:14]).strip()
            row = {
                "reel_id": reel_id,
                "url": url,
                "creator": creator,
                "views": views_val if views_val >= 0 else "Hidden",
                "likes": int(likes),
                "duration_sec": round(duration, 1),
                "opening_hook": opening_hook,
                "caption": caption,
                "audio_path": str(mp3_path),
                "transcript_path": str(txt_path),
            }
            extracted.append(row)

            # Upsert into viral_index.csv
            existing_df = existing_df[existing_df["reel_id"].astype(str) != reel_id]
            existing_df = pd.concat([existing_df, pd.DataFrame([row])], ignore_index=True)

    existing_df.to_csv(INDEX_CSV, index=False)
    return extracted, logs
