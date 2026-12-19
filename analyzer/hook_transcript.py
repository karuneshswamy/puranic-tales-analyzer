"""Offline speech transcription for the first 5s hook and full script."""

from __future__ import annotations

import os
from typing import Any
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

_MODEL_CACHE: dict[str, WhisperModel] = {}


def _get_whisper_model(model_size: str) -> WhisperModel:
    """Cache WhisperModel in memory so it is only loaded once per model size."""
    if model_size not in _MODEL_CACHE:
        _MODEL_CACHE[model_size] = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
            cpu_threads=os.cpu_count() or 4,
        )
    return _MODEL_CACHE[model_size]


def transcribe_hook(
    wav_path: str,
    rules: dict[str, Any],
    model_size: str = "tiny",
) -> dict[str, Any]:
    """Transcribe audio locally on CPU using faster-whisper and evaluate the 5s hook."""
    hook_rules = rules.get("hook_transcript", {})
    hook_window = float(hook_rules.get("hook_window_sec", 5.0))
    ideal_min = int(hook_rules.get("ideal_word_count_min", 6))
    ideal_max = int(hook_rules.get("ideal_word_count_max", 10))

    model = _get_whisper_model(model_size)
    audio_array, _ = sf.read(wav_path, dtype="float32")
    if audio_array.ndim > 1:
        audio_array = np.mean(audio_array, axis=1)
    segments, info = model.transcribe(audio_array, beam_size=1, word_timestamps=True, vad_filter=True)

    full_parts: list[str] = []
    hook_words: list[str] = []
    hook_3s_words: list[str] = []
    all_words: list[dict[str, Any]] = []

    for seg in segments:
        text = seg.text.strip()
        if text:
            full_parts.append(text)
        if getattr(seg, "words", None):
            for w in seg.words:
                cleaned = w.word.strip()
                if not cleaned:
                    continue
                all_words.append(
                    {
                        "word": cleaned,
                        "start": round(float(w.start), 2),
                        "end": round(float(w.end), 2),
                    }
                )
                if w.start <= hook_window:
                    hook_words.append(cleaned)
                if w.start <= 3.0:
                    hook_3s_words.append(cleaned)
        elif seg.start <= hook_window and text:
            hook_words.extend(text.split())
            if seg.start <= 3.0:
                hook_3s_words.extend(text.split())

    hook_text = " ".join(hook_words).strip()
    full_text = " ".join(full_parts).strip()
    hook_word_count = len(hook_words)
    hook_3s_word_count = len(hook_3s_words)
    total_word_count = len(all_words) if all_words else len(full_text.split())
    audio_duration_sec = float(getattr(info, "duration", 0.0) or 0.0)
    wpm = round((total_word_count / audio_duration_sec) * 60.0, 1) if audio_duration_sec > 0 else 0.0

    if ideal_min <= hook_word_count <= ideal_max:
        hook_pacing_status = "ideal"
        hook_pacing_note = f"Punchy {hook_word_count}-word opening hook (target: {ideal_min}-{ideal_max} words)."
    elif hook_word_count < ideal_min:
        hook_pacing_status = "short"
        hook_pacing_note = f"Only {hook_word_count} words in first {int(hook_window)}s (target: {ideal_min}-{ideal_max})."
    else:
        hook_pacing_status = "long"
        hook_pacing_note = f"{hook_word_count} words in first {int(hook_window)}s — may feel rushed or wordy."

    return {
        "language": getattr(info, "language", "unknown"),
        "hook_text": hook_text,
        "full_text": full_text,
        "hook_word_count": hook_word_count,
        "hook_3s_word_count": hook_3s_word_count,
        "total_word_count": total_word_count,
        "wpm": wpm,
        "words": all_words,
        "hook_pacing_status": hook_pacing_status,
        "hook_pacing_note": hook_pacing_note,
    }
