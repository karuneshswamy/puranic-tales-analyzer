"""100% local, zero-API-key word-timestamped SRT generator using faster-whisper."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any
import numpy as np
from faster_whisper import WhisperModel

_SRT_MODEL_CACHE: dict[str, WhisperModel] = {}


def _get_srt_model(model_size: str) -> WhisperModel:
    if model_size not in _SRT_MODEL_CACHE:
        _SRT_MODEL_CACHE[model_size] = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
            cpu_threads=os.cpu_count() or 4,
        )
    return _SRT_MODEL_CACHE[model_size]


def _load_audio_16k_mono(audio_path: str) -> np.ndarray:
    cmd = [
        "ffmpeg", "-nostdin", "-threads", "0",
        "-i", str(audio_path),
        "-f", "s16le", "-ac", "1", "-acodec", "pcm_s16le", "-ar", "16000", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(proc.stdout, np.int16).flatten().astype(np.float32) / 32768.0


def _format_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def generate_synced_srt(
    audio_path: str,
    script_text: str = "",
    model_size: str = "small",
    max_words: int = 4,
    pause_threshold: float = 0.35,
) -> tuple[str, str]:
    """Transcribe audio with word_timestamps=True and group into pause-aware SRT cues."""
    model = _get_srt_model(model_size)
    audio_array = _load_audio_16k_mono(audio_path)
    init_prompt = script_text.strip()[:200] if script_text and script_text.strip() else None

    segments, _ = model.transcribe(
        audio_array,
        language="hi",
        task="transcribe",
        word_timestamps=True,
        vad_filter=True,
        initial_prompt=init_prompt,
    )

    all_words: list[dict[str, Any]] = []
    for seg in segments:
        if getattr(seg, "words", None):
            for w in seg.words:
                txt = (w.word or "").strip()
                if txt:
                    all_words.append({"word": txt, "start": float(w.start), "end": float(w.end)})

    cues: list[str] = []
    chunk: list[dict[str, Any]] = []
    cue_idx = 1

    for i, w in enumerate(all_words):
        chunk.append(w)
        next_w = all_words[i + 1] if i + 1 < len(all_words) else None
        gap = (next_w["start"] - w["end"]) if next_w else 0.0
        ends_punct = w["word"][-1] in ".?!," if w["word"] else False

        if len(chunk) >= max_words or (next_w and gap > pause_threshold) or ends_punct or next_w is None:
            c_start = chunk[0]["start"]
            c_end = chunk[-1]["end"]
            line_text = " ".join(item["word"] for item in chunk)
            cues.append(f"{cue_idx}\n{_format_srt_ts(c_start)} --> {_format_srt_ts(c_end)}\n{line_text}\n")
            cue_idx += 1
            chunk = []

    srt_content = "\n".join(cues).strip()
    srt_path = str(Path(audio_path).with_suffix(".srt"))
    Path(srt_path).write_text(srt_content, encoding="utf-8")
    return srt_content, srt_path
