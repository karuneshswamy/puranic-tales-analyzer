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

_SRT_MODEL_CACHE: dict[str, Any] = {}
_LAST_TIMING_STATUS: str = ""


def get_last_timing_status() -> str:
    """Return human-readable timing mode and pause count from the last SRT run."""
    return _LAST_TIMING_STATUS


def _get_srt_model(model_size: str) -> Any:
    if model_size not in _SRT_MODEL_CACHE:
        from faster_whisper import WhisperModel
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


def _split_script_into_clauses(script_text: str, max_words: int = 5) -> list[str]:
    """Split script_text into 2-5 word Reels-ready chunks respecting punctuation."""
    norm = re.sub(r"\s+", " ", (script_text or "").strip())
    if not norm:
        return []
    raw_parts = re.split(r"(?<=[.!?।—:;,…])\s+", norm)
    chunks: list[str] = []
    for part in raw_parts:
        words = part.strip().split()
        if not words:
            continue
        i = 0
        while i < len(words):
            rem = len(words) - i
            if rem <= max_words:
                chunks.append(" ".join(words[i:]))
                break
            take = max_words
            if rem - take == 1 and max_words >= 3:
                take = max_words - 1  # avoid 1-word orphan
            chunks.append(" ".join(words[i : i + take]))
            i += take
    return chunks


def validate_srt_against_script(
    script_text: str,
    srt_cues: list[dict[str, Any]],
    audio_duration: float,
) -> None:
    """Assert 1:1 word match, monotonic timestamps, and non-truncated end time."""
    expected_words = re.findall(r"\S+", (script_text or "").strip())
    actual_words: list[str] = []
    for i, cue in enumerate(srt_cues):
        s, e = float(cue["start"]), float(cue["end"])
        if not (s < e):
            raise ValueError(f"Non-monotonic cue {i + 1}: start={s:.3f} >= end={e:.3f}")
        if i + 1 < len(srt_cues) and e > float(srt_cues[i + 1]["start"]) + 1e-3:
            raise ValueError(f"Overlapping cues {i + 1}->{i + 2}: {e:.3f} > {srt_cues[i + 1]['start']:.3f}")
        actual_words.extend(re.findall(r"\S+", cue["text"].strip()))

    if actual_words != expected_words:
        raise ValueError(
            f"SRT word mismatch: expected {len(expected_words)} words, got {len(actual_words)}."
        )
    if srt_cues:
        last_end = float(srt_cues[-1]["end"])
        if last_end > audio_duration + 0.05:
            raise ValueError(f"Final cue end {last_end:.2f}s exceeds audio duration {audio_duration:.2f}s.")


def _parse_srt_to_cues(srt_content: str) -> list[dict[str, Any]]:
    cues: list[dict[str, Any]] = []
    for block in re.split(r"\r?\n\r?\n", (srt_content or "").strip()):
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


def _map_clauses_to_speech_segments(
    clauses: list[str],
    speech_segs: list[tuple[float, float]],
) -> str:
    """Map exact script clauses proportionally by word count onto active speech segments."""
    if not clauses or not speech_segs:
        return ""
    total_speech_dur = sum(max(0.1, e - s) for s, e in speech_segs)
    total_word_cnt = sum(max(1, len(c.split())) for c in clauses)

    cues: list[str] = []
    cue_idx = 1
    seg_idx = 0
    seg_cursor = speech_segs[0][0]

    prev_end = 0.0
    for idx, clause in enumerate(clauses):
        wc = max(1, len(clause.split()))
        ch_dur = (wc / max(1, total_word_cnt)) * total_speech_dur

        while seg_idx < len(speech_segs) - 1 and (speech_segs[seg_idx][1] - seg_cursor) < 0.15:
            seg_idx += 1
            seg_cursor = speech_segs[seg_idx][0]

        seg_start, seg_end = speech_segs[seg_idx]
        c_start = max(prev_end, seg_cursor)
        if idx == len(clauses) - 1:
            c_end = min(speech_segs[-1][1], c_start + max(1.2, ch_dur) + 0.25)
        else:
            c_end = min(seg_end, c_start + max(0.70, ch_dur))
            c_end = max(min(seg_end, c_start + 0.70), c_end)

        seg_cursor = c_end
        if seg_cursor >= seg_end - 0.01 and seg_idx < len(speech_segs) - 1:
            seg_idx += 1
            seg_cursor = speech_segs[seg_idx][0]

        prev_end = c_end
        cues.append(f"{cue_idx}\n{_format_srt_ts(c_start)} --> {_format_srt_ts(c_end)}\n{clause}\n")
        cue_idx += 1
    return "\n".join(cues).strip()


def _verify_srt_uses_only_script_words(srt_content: str, script_text: str) -> None:
    """Hard safety check: ensure every word in SRT comes strictly from script_text."""
    script_words = set(re.findall(r"\S+", script_text.lower()))
    for block in srt_content.strip().split("\n\n"):
        lines = block.strip().splitlines()
        if len(lines) < 3:
            continue
        for line in lines[2:]:
            for w in re.findall(r"\S+", line.lower()):
                if w not in script_words:
                    raise ValueError(f"SRT safety check failed: unexpected word {w!r} not in script_text.")


def _detect_pauses_numpy_rms(audio_path: str, min_silence_sec: float = 0.35, rms_thresh: float = 0.015) -> tuple[list[tuple[float, float]], float]:
    """Detect active speech segments using 50ms RMS energy on 16kHz float32 PCM."""
    import numpy as np

    tmp_wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(audio_path), "-ar", "16000", "-ac", "1", "-sample_fmt", "s16", "-loglevel", "error", tmp_wav],
            check=True,
        )
        arr = _load_wav_float32(tmp_wav)
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)

    sr = 16000
    total_dur = len(arr) / sr if len(arr) else _get_audio_duration(audio_path)
    win = int(0.05 * sr)  # 50ms
    if len(arr) < win:
        return [(0.0, max(0.5, total_dur))], total_dur

    n_frames = len(arr) // win
    frames = arr[: n_frames * win].reshape(n_frames, win)
    rms = np.sqrt(np.mean(frames * frames, axis=1))
    is_speech = rms >= rms_thresh

    speech_segs: list[tuple[float, float]] = []
    min_sil_frames = max(1, int(round(min_silence_sec / 0.05)))
    in_speech = False
    seg_start = 0.0
    sil_run = 0
    for idx, sp in enumerate(is_speech):
        t = idx * 0.05
        if sp:
            if not in_speech:
                in_speech = True
                seg_start = t
            sil_run = 0
        else:
            if in_speech:
                sil_run += 1
                if sil_run >= min_sil_frames:
                    seg_end = (idx - sil_run + 1) * 0.05
                    if seg_end - seg_start >= 0.15:
                        speech_segs.append((seg_start, seg_end))
                    in_speech = False
                    sil_run = 0
    if in_speech:
        speech_segs.append((seg_start, total_dur))
    return (speech_segs or [(0.0, total_dur)]), total_dur


def _generate_fast_ffmpeg_srt(
    audio_path: str,
    script_text: str,
    max_words: int = 4,
) -> tuple[str, str]:
    """Instant (<1s) SRT using ffmpeg silencedetect + NumPy RMS fallback + exact script clauses."""
    global _LAST_TIMING_STATUS
    t0 = time.perf_counter()
    total_dur = _get_audio_duration(audio_path)
    cmd = ["ffmpeg", "-i", str(audio_path), "-af", "silencedetect=noise=-30dB:d=0.35", "-f", "null", "-"]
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

    speech_segs: list[tuple[float, float]] = []
    pos = 0.0
    for s_start, s_end in silences:
        if s_start - pos >= 0.15:
            speech_segs.append((pos, s_start))
        pos = max(pos, s_end)
    if total_dur - pos >= 0.15:
        speech_segs.append((pos, total_dur))

    if silences and speech_segs:
        _LAST_TIMING_STATUS = f"Timing: ffmpeg silencedetect ({len(silences)} pauses cleared, {len(speech_segs)} speech segments)"
    else:
        speech_segs, total_dur = _detect_pauses_numpy_rms(audio_path, min_silence_sec=0.35)
        n_pauses = max(0, len(speech_segs) - 1)
        if n_pauses > 0:
            _LAST_TIMING_STATUS = f"Timing: NumPy RMS energy ({n_pauses} pauses cleared, {len(speech_segs)} speech segments)"
        else:
            _LAST_TIMING_STATUS = "Timing: uniform fallback (0 pauses >0.35s detected)"

    clauses = _split_script_into_clauses(script_text)
    srt_content = _map_clauses_to_speech_segments(clauses, speech_segs)
    _verify_srt_uses_only_script_words(srt_content, script_text)
    validate_srt_against_script(script_text, _parse_srt_to_cues(srt_content), total_dur)
    srt_path = str(Path(audio_path).with_suffix(".srt"))
    Path(srt_path).write_text(srt_content, encoding="utf-8")
    print(f"[srt_generator] fast_ffmpeg_srt: {time.perf_counter() - t0:.2f}s")
    return srt_content, srt_path


def _load_wav_float32(wav_path: str) -> Any:
    """Read 16-bit PCM mono 16kHz WAV into a float32 NumPy array (bypasses PyAV)."""
    import numpy as np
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
    if not (script_text or "").strip():
        raise ValueError("script_text is required: raw Whisper transcripts are never written to SRT.")
    if mode == "fast":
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
            vad_filter=False,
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

    clauses = _split_script_into_clauses(script_text)
    aligned_words: list[dict[str, Any]] = []
    engine_name = "faster-whisper"
    try:
        import stable_whisper
        sw_model = stable_whisper.load_faster_whisper(
            model_size, device="cpu", compute_type="int8", cpu_threads=4, num_workers=1
        )
        aligned = sw_model.align(audio_array, script_text.strip(), language="hi")
        for seg in aligned.segments:
            for w in getattr(seg, "words", []) or []:
                aligned_words.append({"start": float(w.start), "end": float(w.end)})
        if aligned_words:
            engine_name = f"stable-ts {model_size}"
    except ImportError:
        pass

    if not aligned_words:
        if not all_words:
            raise RuntimeError("faster-whisper returned 0 word timestamps.")
        # Map clauses proportionally onto actual spoken word timestamps (preserving >0.40s pauses)
        total_dur = _get_audio_duration(audio_path)
        w_segs: list[tuple[float, float]] = []
        seg_s = 0.0 if all_words[0]["start"] <= 0.40 else all_words[0]["start"]
        for i, w in enumerate(all_words):
            nxt = all_words[i + 1] if i + 1 < len(all_words) else None
            if nxt is None or (nxt["start"] - w["end"]) > 0.40:
                end_t = total_dur if (nxt is None and (total_dur - w["end"]) <= 0.40) else max(seg_s + 0.20, w["end"])
                w_segs.append((seg_s, end_t))
                if nxt is not None:
                    seg_s = nxt["start"]
        srt_content = _map_clauses_to_speech_segments(clauses, w_segs)
        merged = _parse_srt_to_cues(srt_content)
        engine_name = f"faster-whisper {model_size}"
    else:
        cues_data: list[dict[str, Any]] = []
        w_idx = 0
        for clause in clauses:
            wc = len(re.findall(r"\S+", clause))
            if w_idx >= len(aligned_words):
                break
            slice_w = aligned_words[w_idx : min(len(aligned_words), w_idx + wc)]
            w_idx += len(slice_w)
            cues_data.append({"start": slice_w[0]["start"], "end": slice_w[-1]["end"], "text": clause})

        merged = []
        for c in cues_data:
            if merged and (c["end"] - c["start"]) < 0.70 and (c["start"] - merged[-1]["end"]) <= 0.40:
                merged[-1]["end"] = c["end"]
                merged[-1]["text"] = f"{merged[-1]['text']} {c['text']}"
            else:
                merged.append(c)

        for i in range(len(merged) - 1):
            if (merged[i + 1]["start"] - merged[i]["end"]) <= 0.40:
                merged[i]["end"] = merged[i + 1]["start"]

        srt_content = "\n".join(
            f"{i + 1}\n{_format_srt_ts(c['start'])} --> {_format_srt_ts(c['end'])}\n{c['text']}\n"
            for i, c in enumerate(merged)
        ).strip()

    _verify_srt_uses_only_script_words(srt_content, script_text)
    validate_srt_against_script(script_text, merged, _get_audio_duration(audio_path))
    global _LAST_TIMING_STATUS
    _LAST_TIMING_STATUS = f"Timing: {engine_name} ({len(merged)} cues)"
    srt_path = str(Path(audio_path).with_suffix(".srt"))
    Path(srt_path).write_text(srt_content, encoding="utf-8")
    return srt_content, srt_path
