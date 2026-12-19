"""Audio extraction, dead-air detection, and loudness estimation."""

from __future__ import annotations

import shutil
import subprocess
from typing import Any
import librosa
import numpy as np
import soundfile as sf


def check_ffmpeg_available() -> tuple[bool, str]:
    """Check whether ffmpeg is installed and reachable on PATH."""
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        return True, ffmpeg_path
    return False, (
        "ffmpeg was not found on your system PATH. "
        "Install it on Windows via `winget install Gyan.FFmpeg` or download from ffmpeg.org, "
        "then restart your terminal."
    )


def extract_audio_wav(video_path: str, wav_path: str) -> None:
    """Extract 16kHz mono WAV audio from an MP4 video using ffmpeg."""
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        video_path,
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        wav_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg audio extraction failed: {result.stderr.strip()}")


def analyze_audio(wav_path: str, rules: dict[str, Any]) -> dict[str, Any]:
    """Analyze opening dead air (0.0s-0.5s) and overall RMS loudness vs -14 LUFS target."""
    audio_rules = rules.get("audio", {})
    dead_air_window = float(audio_rules.get("dead_air_window_sec", 0.5))
    silence_threshold_db = float(audio_rules.get("silence_threshold_db", -40.0))
    target_lufs = float(audio_rules.get("target_lufs", -14.0))
    quiet_warning_db = float(audio_rules.get("quiet_warning_db_below_target", 6.0))

    y, sr = sf.read(wav_path, dtype="float32")
    if y.ndim > 1:
        y = np.mean(y, axis=1)
    if y.size == 0:
        return {
            "has_audio": False,
            "start_delay_ms": int(dead_air_window * 1000),
            "dead_air_detected": True,
            "rms_dbfs": -90.0,
            "target_lufs": target_lufs,
            "is_quiet": True,
            "loudness_note": "No audio track or empty audio detected.",
        }

    # Overall RMS loudness in dBFS (approx. LUFS proxy for speech-heavy reels)
    rms_linear = float(np.sqrt(np.mean(np.square(y))))
    rms_dbfs = round(20.0 * np.log10(max(rms_linear, 1e-9)), 2)

    # Frame-level RMS in 10ms hops to find exact start delay
    hop_length = max(1, int(sr * 0.01))
    frame_rms = librosa.feature.rms(y=y, frame_length=hop_length * 2, hop_length=hop_length)[0]
    frame_db = 20.0 * np.log10(np.maximum(frame_rms, 1e-9))

    non_silent_indices = np.where(frame_db > silence_threshold_db)[0]
    if non_silent_indices.size > 0:
        first_idx = int(non_silent_indices[0])
        start_delay_ms = int(round((first_idx * hop_length / sr) * 1000))
    else:
        start_delay_ms = int(round((len(y) / sr) * 1000))

    dead_air_detected = start_delay_ms > int(dead_air_window * 1000)
    is_quiet = rms_dbfs < (target_lufs - quiet_warning_db)

    if is_quiet:
        loudness_note = (
            f"Audio is noticeably quiet ({rms_dbfs:.1f} dBFS vs {target_lufs:.1f} LUFS target). "
            "Normalize or boost dialogue."
        )
    else:
        loudness_note = f"Loudness looks healthy ({rms_dbfs:.1f} dBFS vs {target_lufs:.1f} LUFS target)."

    return {
        "has_audio": True,
        "start_delay_ms": start_delay_ms,
        "dead_air_detected": dead_air_detected,
        "rms_dbfs": rms_dbfs,
        "target_lufs": target_lufs,
        "is_quiet": is_quiet,
        "loudness_note": loudness_note,
    }
