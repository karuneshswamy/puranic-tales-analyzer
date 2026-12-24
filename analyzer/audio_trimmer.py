"""Zero-bloat audio silence trimmer & SRT remapper using ffmpeg/ffprobe."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

TRIM_PRESETS: dict[str, dict[str, float]] = {
    "Tight Story": {"noise_db": -38.0, "min_silence": 0.25, "keep_pad": 0.08},
    "Balanced Dramatic": {"noise_db": -40.0, "min_silence": 0.35, "keep_pad": 0.12},
    "Mantra / Naam": {"noise_db": -42.0, "min_silence": 0.55, "keep_pad": 0.20},
}


def probe_duration(audio_path: Path | str) -> float:
    """Return exact audio duration in seconds via ffprobe."""
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    try:
        return max(0.1, float(res.stdout.strip()))
    except Exception:
        return 30.0


def detect_silences(
    audio_path: Path | str,
    noise_db: float = -38.0,
    min_silence: float = 0.25,
) -> list[dict[str, float]]:
    """Detect silence intervals using ffmpeg silencedetect."""
    dur = probe_duration(audio_path)
    cmd = [
        "ffmpeg", "-i", str(audio_path),
        "-af", f"silencedetect=noise={noise_db}dB:d={min_silence}",
        "-f", "null", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    silences: list[dict[str, float]] = []
    cur_start: float | None = None
    for line in proc.stderr.splitlines():
        ms = re.search(r"silence_start:\s*([0-9.]+)", line)
        me = re.search(r"silence_end:\s*([0-9.]+)", line)
        if ms:
            cur_start = float(ms.group(1))
        elif me and cur_start is not None:
            end_t = float(me.group(1))
            silences.append({"start": cur_start, "end": end_t, "dur": round(end_t - cur_start, 3)})
            cur_start = None
    if cur_start is not None:
        silences.append({"start": cur_start, "end": dur, "dur": round(dur - cur_start, 3)})
    return silences


def build_trim_plan(
    silences: list[dict[str, float]],
    total_dur: float,
    keep_pad: float = 0.08,
) -> list[dict[str, Any]]:
    """Build editable trim plan rows for internal/leading silences."""
    rows: list[dict[str, Any]] = []
    for idx, s in enumerate(silences, 1):
        cut_dur = max(0.0, s["dur"] - keep_pad)
        rows.append({
            "id": idx,
            "trim": cut_dur >= 0.05,
            "start": round(s["start"], 3),
            "end": round(s["end"], 3),
            "silence_dur": round(s["dur"], 3),
            "cut_dur": round(cut_dur, 3),
        })
    return rows


def render_trimmed_mp3(
    input_path: Path | str,
    output_path: Path | str,
    trim_rows: list[dict[str, Any]],
    total_dur: float,
) -> Path:
    """Render trimmed MP3 keeping speech segments with 10ms fade-in/out at cut boundaries."""
    cuts = sorted(
        [(float(r["start"]), float(r["end"]), float(r["cut_dur"])) for r in trim_rows if r.get("trim") and float(r.get("cut_dur", 0)) > 0.02],
        key=lambda x: x[0],
    )
    if not cuts:
        subprocess.run(["ffmpeg", "-y", "-i", str(input_path), "-c:a", "libmp3lame", "-q:a", "2", str(output_path)], check=True, capture_output=True)
        return Path(output_path)

    keep_segs: list[tuple[float, float]] = []
    pos = 0.0
    for s_start, s_end, cut_d in cuts:
        half_pad = max(0.0, (s_end - s_start - cut_d) / 2.0)
        seg_end = min(total_dur, s_start + half_pad)
        if seg_end - pos > 0.03:
            keep_segs.append((pos, seg_end))
        pos = max(pos, s_end - half_pad)
    if total_dur - pos > 0.03:
        keep_segs.append((pos, total_dur))

    if not keep_segs:
        keep_segs = [(0.0, total_dur)]

    fc_parts: list[str] = []
    labels: list[str] = []
    for i, (st, en) in enumerate(keep_segs):
        dur_seg = max(0.04, en - st)
        fade_out_st = max(0.0, dur_seg - 0.01)
        fc_parts.append(
            f"[0:a]atrim=start={st:.3f}:end={en:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.01,afade=t=out:st={fade_out_st:.3f}:d=0.01[a{i}]"
        )
        labels.append(f"[a{i}]")
    fc = ";".join(fc_parts) + f";{''.join(labels)}concat=n={len(keep_segs)}:v=0:a=1[out]"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(input_path), "-filter_complex", fc, "-map", "[out]", "-c:a", "libmp3lame", "-q:a", "2", str(output_path)],
        check=True,
        capture_output=True,
    )
    return Path(output_path)


def _format_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def format_srt(cues: list[dict[str, Any]]) -> str:
    """Format [{start, end, text}, ...] into sequential 1..N SRT string."""
    blocks = [
        f"{i}\n{_format_ts(float(c['start']))} --> {_format_ts(float(c['end']))}\n{c['text'].strip()}\n"
        for i, c in enumerate(cues, 1)
        if (c.get("text") or "").strip()
    ]
    return "\n".join(blocks).strip()


def parse_srt(srt_text: str) -> list[dict[str, Any]]:
    """Parse SRT string into [{start, end, text}, ...]."""
    cues: list[dict[str, Any]] = []
    for block in re.split(r"\r?\n\r?\n", (srt_text or "").strip()):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        s_str, e_str = lines[1].split("-->", 1)

        def _ts(ts: str) -> float:
            h, m, rest = ts.strip().split(":")
            sec, ms = rest.replace(".", ",").split(",")
            return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000.0

        cues.append({"start": _ts(s_str), "end": _ts(e_str), "text": " ".join(lines[2:])})
    return cues
