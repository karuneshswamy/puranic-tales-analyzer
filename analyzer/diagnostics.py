"""Weakness diagnosis, exact timestamped issues, safe-zone overlay, and fix plan."""

from __future__ import annotations

from typing import Any
import cv2
import librosa
import numpy as np
import soundfile as sf


def format_mm_ss(seconds: float) -> str:
    """Format seconds as MM:SS."""
    sec = max(0, int(round(seconds)))
    return f"{sec // 60:02d}:{sec % 60:02d}"


def apply_safe_zone_overlay(rgb_image: np.ndarray) -> np.ndarray:
    """Draw translucent IG 9:16 safe-zone guides (top 14%, bottom 20%, right 15%)."""
    if rgb_image is None or rgb_image.size == 0:
        return rgb_image

    overlay = rgb_image.copy()
    h, w = overlay.shape[:2]

    top_h = int(h * 0.14)
    bot_y = int(h * 0.80)
    right_x = int(w * 0.85)

    # Translucent crimson/amber tint for unsafe UI zones
    cv2.rectangle(overlay, (0, 0), (w, top_h), (220, 50, 50), -1)
    cv2.rectangle(overlay, (0, bot_y), (w, h), (220, 50, 50), -1)
    cv2.rectangle(overlay, (right_x, top_h), (w, bot_y), (220, 140, 30), -1)

    blended = cv2.addWeighted(overlay, 0.35, rgb_image, 0.65, 0)

    # Crisp border lines
    cv2.line(blended, (0, top_h), (w, top_h), (255, 90, 90), 2)
    cv2.line(blended, (0, bot_y), (w, bot_y), (255, 90, 90), 2)
    cv2.line(blended, (right_x, top_h), (right_x, bot_y), (255, 180, 60), 2)
    return blended


def detect_mid_video_silence_gaps(
    wav_path: str,
    min_gap_sec: float = 0.8,
    silence_threshold_db: float = -40.0,
) -> list[dict[str, Any]]:
    """Detect pauses/dead air longer than min_gap_sec anywhere after the opening 0.5s."""
    try:
        y, sr = sf.read(wav_path, dtype="float32")
        if y.ndim > 1:
            y = np.mean(y, axis=1)
    except Exception:
        return []

    if y.size == 0:
        return []

    hop_length = max(1, int(sr * 0.05))  # 50ms resolution
    frame_rms = librosa.feature.rms(y=y, frame_length=hop_length * 2, hop_length=hop_length)[0]
    frame_db = 20.0 * np.log10(np.maximum(frame_rms, 1e-9))

    gaps: list[dict[str, Any]] = []
    in_silence = False
    start_idx = 0

    for idx, db_val in enumerate(frame_db):
        if db_val <= silence_threshold_db:
            if not in_silence:
                in_silence = True
                start_idx = idx
        else:
            if in_silence:
                in_silence = False
                start_sec = start_idx * 0.05
                end_sec = idx * 0.05
                if (end_sec - start_sec) >= min_gap_sec and start_sec >= 0.5:
                    gaps.append(
                        {
                            "start_sec": round(start_sec, 2),
                            "end_sec": round(end_sec, 2),
                            "duration_sec": round(end_sec - start_sec, 2),
                            "label": f"{format_mm_ss(start_sec)} – {format_mm_ss(end_sec)}",
                        }
                    )

    if in_silence:
        start_sec = start_idx * 0.05
        end_sec = len(frame_db) * 0.05
        if (end_sec - start_sec) >= min_gap_sec and start_sec >= 0.5:
            gaps.append(
                {
                    "start_sec": round(start_sec, 2),
                    "end_sec": round(end_sec, 2),
                    "duration_sec": round(end_sec - start_sec, 2),
                    "label": f"{format_mm_ss(start_sec)} – {format_mm_ss(end_sec)}",
                }
            )

    return gaps


def detect_static_stretches(
    video_path: str,
    min_static_sec: float = 4.0,
    motion_threshold: float = 8.0,
) -> list[dict[str, Any]]:
    """Detect visual stretches longer than min_static_sec with minimal motion."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return []

    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if fps <= 0 or frame_count <= 0:
            return []

        # Sample at ~2 Hz for fast full-video scan
        step_frames = max(1, int(round(fps / 2.0)))
        prev_gray = None
        static_start_sec: float | None = None
        stretches: list[dict[str, Any]] = []

        frame_idx = 0
        while frame_idx < frame_count:
            ok = cap.grab()
            if not ok:
                break
            if frame_idx % step_frames == 0:
                ok_ret, frame = cap.retrieve()
                if not ok_ret or frame is None:
                    break

                small = cv2.resize(frame, (240, 135))
                gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
                ts = frame_idx / fps

                if prev_gray is not None:
                    mean_diff = float(np.mean(cv2.absdiff(gray, prev_gray)))
                    if mean_diff < motion_threshold:
                        if static_start_sec is None:
                            static_start_sec = max(0.0, ts - 0.5)
                    else:
                        if static_start_sec is not None:
                            if (ts - static_start_sec) >= min_static_sec:
                                stretches.append(
                                    {
                                        "start_sec": round(static_start_sec, 2),
                                        "end_sec": round(ts, 2),
                                        "duration_sec": round(ts - static_start_sec, 2),
                                        "label": f"{format_mm_ss(static_start_sec)} – {format_mm_ss(ts)}",
                                    }
                                )
                            static_start_sec = None

                prev_gray = gray
            frame_idx += 1

        total_sec = frame_count / fps
        if static_start_sec is not None and (total_sec - static_start_sec) >= min_static_sec:
            stretches.append(
                {
                    "start_sec": round(static_start_sec, 2),
                    "end_sec": round(total_sec, 2),
                    "duration_sec": round(total_sec - static_start_sec, 2),
                    "label": f"{format_mm_ss(static_start_sec)} – {format_mm_ss(total_sec)}",
                }
            )

        return stretches
    finally:
        cap.release()


def run_diagnostics(
    video_path: str,
    wav_path: str,
    video_res: dict[str, Any],
    audio_res: dict[str, Any],
    hook_res: dict[str, Any],
    rules: dict[str, Any],
) -> dict[str, Any]:
    """Run all weakness diagnostics and build prioritized fix plan + timeline."""
    issues: list[dict[str, Any]] = []
    timeline_events: list[dict[str, Any]] = []

    # 1. Dead Air at Start (0.0s - 0.5s)
    delay_ms = int(audio_res.get("start_delay_ms", 0))
    if not audio_res.get("has_audio", True):
        issues.append(
            {
                "impact": "High Impact",
                "badge": "🔴 High",
                "category": "Audio Start",
                "where": "00:00 – End (No audio track)",
                "why": "Silent reels get swiped away immediately.",
                "fix": "Add voiceover/hook audio starting at 0.00s.",
            }
        )
        timeline_events.append({"Type": "Dead Air", "Range": "00:00 – End", "Severity": "🔴 High"})
    elif delay_ms > 150:
        delay_sec = delay_ms / 1000.0
        impact = "High Impact" if delay_ms > 400 else "Medium Impact"
        badge = "🔴 High" if delay_ms > 400 else "🟡 Medium"
        issues.append(
            {
                "impact": impact,
                "badge": badge,
                "category": "Dead Air at Start",
                "where": f"0.00s – {delay_sec:.2f}s",
                "why": "Any silence in the first 0.5s spikes instant swipe-away rate.",
                "fix": f"Trim 0.00s – {delay_sec:.2f}s so the first spoken word hits at 0.00s.",
            }
        )
        timeline_events.append(
            {"Type": "Start Dead Air", "Range": f"0.00s – {delay_sec:.2f}s", "Severity": badge}
        )

    # 2. Mid-Video Silence Gaps (> 0.8s)
    silence_gaps = detect_mid_video_silence_gaps(
        wav_path,
        min_gap_sec=0.8,
        silence_threshold_db=float(rules.get("audio", {}).get("silence_threshold_db", -40.0)),
    )
    for gap in silence_gaps:
        issues.append(
            {
                "impact": "Medium Impact",
                "badge": "🟡 Medium",
                "category": "Mid-Video Silence Gap",
                "where": f"{gap['label']} ({gap['duration_sec']}s)",
                "why": "Pauses longer than 0.8s break narrative momentum and cause mid-reel drop-offs.",
                "fix": f"Jump-cut silence gap at {gap['label']}.",
            }
        )
        timeline_events.append(
            {"Type": "Silence Gap", "Range": gap["label"], "Severity": "🟡 Medium"}
        )

    # 3. Static / Slow Visual Stretches (> 4.0s)
    static_stretches = detect_static_stretches(video_path, min_static_sec=4.0, motion_threshold=8.0)
    for stretch in static_stretches:
        is_early = stretch["start_sec"] < 10.0
        impact = "High Impact" if is_early else "Medium Impact"
        badge = "🔴 High" if is_early else "🟡 Medium"
        issues.append(
            {
                "impact": impact,
                "badge": badge,
                "category": "Static / Slow Visual",
                "where": f"{stretch['label']} ({stretch['duration_sec']}s)",
                "why": "Static visuals >4.0s (especially in the first 10s) trigger viewer boredom.",
                "fix": f"Add a B-roll cut, zoom-in, or kinetic text pop during {stretch['label']}.",
            }
        )
        timeline_events.append(
            {"Type": "Static Visual", "Range": stretch["label"], "Severity": badge}
        )

    # 4. Caption / Hook Density & WPM
    hook_3s_wc = int(hook_res.get("hook_3s_word_count", 0))
    wpm = float(hook_res.get("wpm", 0.0))

    if hook_3s_wc < 6 or hook_3s_wc > 8:
        detail = "too slow/sparse" if hook_3s_wc < 6 else "too crowded"
        issues.append(
            {
                "impact": "High Impact",
                "badge": "🔴 High",
                "category": "3s Hook Density",
                "where": f"00:00 – 00:03 ({hook_3s_wc} words)",
                "why": f"First 3s has {hook_3s_wc} words ({detail}; target: 6–8 punchy words).",
                "fix": "Rewrite the opening line to 6–8 punchy words that land in the first 3 seconds.",
            }
        )
        timeline_events.append(
            {"Type": "3s Hook Density", "Range": "00:00 – 00:03", "Severity": "🔴 High"}
        )

    if wpm > 0 and (wpm < 130 or wpm > 195):
        pace_note = "too slow (skip risk)" if wpm < 130 else "too fast (hard to read/follow)"
        issues.append(
            {
                "impact": "Medium Impact",
                "badge": "🟡 Medium",
                "category": "Speaking Pace (WPM)",
                "where": f"Full Reel ({wpm:.0f} WPM)",
                "why": f"Speaking pace is {wpm:.0f} WPM — {pace_note}. Target is 130–195 WPM.",
                "fix": "Tighten pauses or adjust voiceover speed toward 145–175 WPM.",
            }
        )

    # 5. Runtime check
    dur_sec = float(video_res.get("duration_sec", 0.0))
    if dur_sec > 75:
        issues.append(
            {
                "impact": "High Impact",
                "badge": "🔴 High",
                "category": "Runtime",
                "where": f"Full Reel ({format_mm_ss(dur_sec)})",
                "why": "Reels >75s have high skip-rate risk for cold audiences.",
                "fix": f"Tighten runtime from {format_mm_ss(dur_sec)} toward 35s–48s (or 48s–70s max).",
            }
        )

    # Sort by impact priority
    priority_order = {"High Impact": 0, "Medium Impact": 1, "Low Impact": 2}
    issues.sort(key=lambda x: priority_order.get(x["impact"], 3))

    top_3_fixes = issues[:3]

    if issues:
        checklist_lines = ["### PuranicTales Pre-Export Fix Checklist"]
        for idx, item in enumerate(issues, start=1):
            checklist_lines.append(
                f"- [ ] **[{item['impact']}]** `{item['where']}` — {item['fix']}"
            )
        copyable_checklist = "\n".join(checklist_lines)
    else:
        copyable_checklist = "### PuranicTales Pre-Export Fix Checklist\n- [x] No critical issues detected. Ready to export!"

    return {
        "issues": issues,
        "top_3_fixes": top_3_fixes,
        "silence_gaps": silence_gaps,
        "static_stretches": static_stretches,
        "timeline_events": timeline_events,
        "copyable_checklist": copyable_checklist,
    }
