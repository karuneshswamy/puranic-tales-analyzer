"""100% local, zero-API-key word-timestamped SRT generator (Ultra-Fast ffmpeg + Whisper tiny)."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import time
import wave
from pathlib import Path
from typing import Any
import numpy as np
from faster_whisper import WhisperModel

_SRT_MODEL_CACHE: dict[str, WhisperModel] = {}


def _get_srt_model(model_size: str) -> WhisperModel:
    if model_size not in _SRT_MODEL_CACHE:
        t0 = time.perf_counter()
        _SRT_MODEL_CACHE[model_size] = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
            cpu_threads=4,
            num_workers=1,
            local_files_only=False,
        )
        print(f"[srt_generator] model_load ({model_size}): {time.perf_counter() - t0:.2f}s")
    return _SRT_MODEL_CACHE[model_size]


def _format_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _get_audio_duration(audio_path: str) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    try:
        return max(0.5, float(res.stdout.strip()))
    except Exception:
        return 30.0


def _generate_fast_ffmpeg_srt(
    audio_path: str,
    script_text: str,
    max_words: int = 4,
) -> tuple[str, str]:
    """Instant (<1s) SRT using ffmpeg silencedetect + proportional Roman Hinglish word distribution."""
    t0 = time.perf_counter()
    total_dur = _get_audio_duration(audio_path)
    cmd = ["ffmpeg", "-i", str(audio_path), "-af", "silencedetect=noise=-26dB:d=0.25", "-f", "null", "-"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)

    silences: list[tuple[float, float]] = []
    cur_start: float | None = None
    for line in proc.stderr.splitlines():
        m_s = re.search(r"silence_start:\s*([0-9.]+)", line)
        m_e = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m_s:
            cur_start = float(m_s.group(1))
        elif m_e and cur_start is not None:
            silences.append((cur_start, float(m_e.group(1))))
            cur_start = None
    if cur_start is not None:
        silences.append((cur_start, total_dur))

    # Invert silences into speech intervals
    speech_segs: list[tuple[float, float]] = []
    pos = 0.0
    for s_start, s_end in silences:
        if s_start - pos >= 0.15:
            speech_segs.append((pos, s_start))
        pos = max(pos, s_end)
    if total_dur - pos >= 0.15:
        speech_segs.append((pos, total_dur))
    if not speech_segs:
        speech_segs = [(0.0, total_dur)]

    words = [w.strip() for w in (script_text or "").upper().split() if w.strip()]

    # Group words into 2-4 word chunks (max_words or punctuation)
    chunks: list[list[str]] = []
    cur: list[str] = []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or w[-1] in ".?!,—":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)

    total_speech_dur = sum(e - s for s, e in speech_segs)
    total_word_cnt = sum(len(c) for c in chunks)

    # Distribute chunks proportionally across speech_segs
    cues: list[str] = []
    cue_idx = 1
    seg_idx = 0
    seg_cursor = speech_segs[0][0]

    for ch in chunks:
        ch_dur = (len(ch) / max(1, total_word_cnt)) * total_speech_dur
        c_start = seg_cursor
        rem = ch_dur
        while rem > 0.01 and seg_idx < len(speech_segs):
            avail = speech_segs[seg_idx][1] - seg_cursor
            if rem <= avail:
                seg_cursor += rem
                rem = 0.0
            else:
                rem -= avail
                seg_idx += 1
                if seg_idx < len(speech_segs):
                    seg_cursor = speech_segs[seg_idx][0]
        c_end = max(c_start + 0.15, seg_cursor)
        cues.append(f"{cue_idx}\n{_format_srt_ts(c_start)} --> {_format_srt_ts(c_end)}\n{' '.join(ch)}\n")
        cue_idx += 1

    srt_content = "\n".join(cues).strip()
    srt_path = str(Path(audio_path).with_suffix(".srt"))
    Path(srt_path).write_text(srt_content, encoding="utf-8")
    print(f"[srt_generator] fast_ffmpeg_srt: {time.perf_counter() - t0:.2f}s")
    return srt_content, srt_path


def _load_wav_float32(wav_path: str) -> np.ndarray:
    """Read 16-bit PCM mono 16kHz WAV into a float32 NumPy array (bypasses PyAV)."""
    with wave.open(wav_path, "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def generate_synced_srt(
    audio_path: str,
    script_text: str = "",
    model_size: str = "tiny",
    max_words: int = 4,
    pause_threshold: float = 0.35,
    mode: str = "whisper",
) -> tuple[str, str]:
    """Generate pause-aware SRT via Ultra-Fast ffmpeg ('fast') or faster-whisper ('whisper')."""
    if mode == "fast" and (script_text or "").strip():
        return _generate_fast_ffmpeg_srt(audio_path, script_text=script_text, max_words=max_words)

    tmp_wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    try:
        t0 = time.perf_counter()
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(audio_path), "-ar", "16000", "-ac", "1", "-sample_fmt", "s16", "-loglevel", "error", tmp_wav],
            check=True,
        )
        print(f"[srt_generator] ffmpeg_wav: {time.perf_counter() - t0:.2f}s")

        if not os.path.exists(tmp_wav) or os.path.getsize(tmp_wav) == 0:
            raise RuntimeError("ffmpeg produced an empty WAV file.")
        audio_array = _load_wav_float32(tmp_wav)
        if len(audio_array) == 0:
            raise RuntimeError("Decoded audio array is empty.")

        model = _get_srt_model(model_size)
        init_prompt = script_text.strip()[:200] if script_text and script_text.strip() else None

        t1 = time.perf_counter()
        segments_gen, _ = model.transcribe(
            audio_array,
            language="hi",
            task="transcribe",
            beam_size=1,
            best_of=1,
            temperature=0.0,
            condition_on_previous_text=False,
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=350, speech_pad_ms=200),
            word_timestamps=True,
            initial_prompt=init_prompt,
        )
        segments = list(segments_gen)
        print(f"[srt_generator] transcribe ({model_size}): {time.perf_counter() - t1:.2f}s")
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)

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
