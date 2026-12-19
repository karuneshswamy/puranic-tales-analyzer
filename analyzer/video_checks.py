"""Video specification, keyframe extraction, and scene-cut pacing analysis."""

from __future__ import annotations

from typing import Any
import cv2
import numpy as np


def _classify_duration(duration_sec: float, video_rules: dict[str, Any]) -> dict[str, str]:
    """Classify runtime into green, yellow, or red buckets."""
    green_min = float(video_rules.get("duration_green_min", 35))
    green_max = float(video_rules.get("duration_green_max", 48))
    yellow_max = float(video_rules.get("duration_yellow_max", 75))

    if green_min <= duration_sec <= green_max:
        return {
            "status": "green",
            "label": "Sweet Spot (35s-48s)",
            "detail": "Tight, high-completion runtime.",
        }
    if duration_sec <= yellow_max:
        if duration_sec < green_min:
            return {
                "status": "yellow",
                "label": f"Short (< {int(green_min)}s)",
                "detail": "Fast pacing; ensure enough story payoff.",
            }
        return {
            "status": "yellow",
            "label": "Acceptable (49s-75s)",
            "detail": "Works for strong curiosity or stat-driven reels.",
        }
    return {
        "status": "red",
        "label": "High Skip-Rate Risk (> 75s)",
        "detail": "Too long for cold audiences; trim or split into parts.",
    }


def _extract_keyframes(
    cap: cv2.VideoCapture,
    timestamps: list[float],
    fps: float,
    duration_sec: float,
) -> list[dict[str, Any]]:
    """Extract RGB keyframes at specified timestamps."""
    keyframes: list[dict[str, Any]] = []
    for ts in timestamps:
        clamped_ts = min(ts, max(0.0, duration_sec - 0.05)) if duration_sec > 0 else 0.0
        frame_idx = int(round(clamped_ts * fps)) if fps > 0 else 0
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ok, frame = cap.read()
        if ok and frame is not None:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            keyframes.append({"timestamp": ts, "image": rgb})
        else:
            keyframes.append({"timestamp": ts, "image": None})
    return keyframes


def _detect_scene_cuts(
    cap: cv2.VideoCapture,
    fps: float,
    duration_sec: float,
    window_sec: float,
    static_threshold_sec: float,
    diff_threshold: float,
) -> dict[str, Any]:
    """Detect approximate scene changes in the opening window using frame differences."""
    analyze_sec = min(window_sec, duration_sec)
    if analyze_sec <= 0 or fps <= 0:
        return {
            "cut_timestamps": [],
            "cut_count_10s": 0,
            "cut_count_4s": 0,
            "static_opening": True,
            "avg_motion_score": 0.0,
        }

    # Sample at ~10 Hz for fast, reliable difference scoring
    sample_interval_frames = max(1, int(round(fps / 10.0)))
    max_frame = int(analyze_sec * fps)

    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    prev_gray = None
    cut_timestamps: list[float] = []
    diff_scores: list[float] = []
    last_cut_ts = -1.0

    frame_idx = 0
    while frame_idx <= max_frame:
        ok = cap.grab()
        if not ok:
            break
        if frame_idx % sample_interval_frames == 0:
            ok_ret, frame = cap.retrieve()
            if not ok_ret or frame is None:
                break

            small = cv2.resize(frame, (320, 180))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

            if prev_gray is not None:
                diff = cv2.absdiff(gray, prev_gray)
                mean_diff = float(np.mean(diff))
                diff_scores.append(mean_diff)
                ts = frame_idx / fps
                if mean_diff >= diff_threshold and (ts - last_cut_ts) >= 0.4:
                    cut_timestamps.append(round(ts, 2))
                    last_cut_ts = ts

            prev_gray = gray
        frame_idx += 1

    cut_count_4s = sum(1 for t in cut_timestamps if t <= static_threshold_sec)
    avg_motion = float(np.mean(diff_scores)) if diff_scores else 0.0
    static_opening = cut_count_4s == 0 and avg_motion < (diff_threshold * 0.35)

    return {
        "cut_timestamps": cut_timestamps,
        "cut_count_10s": len(cut_timestamps),
        "cut_count_4s": cut_count_4s,
        "static_opening": static_opening,
        "avg_motion_score": round(avg_motion, 2),
    }


def analyze_video(video_path: str, rules: dict[str, Any]) -> dict[str, Any]:
    """Run all video specification, keyframe, and pacing checks on an MP4 file."""
    video_rules = rules.get("video", {})
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video file: {video_path}")

    try:
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration_sec = round(frame_count / fps, 2) if fps > 0 else 0.0

        target_w = int(video_rules.get("target_width", 1080))
        target_h = int(video_rules.get("target_height", 1920))
        target_fps = float(video_rules.get("target_fps", 30))

        is_vertical = height > width
        aspect_ratio = round(width / height, 4) if height > 0 else 0.0
        is_9_16 = abs(aspect_ratio - (9 / 16)) < 0.03
        resolution_match = width == target_w and height == target_h
        fps_match = abs(fps - target_fps) <= 1.5

        duration_info = _classify_duration(duration_sec, video_rules)
        timestamps = [float(t) for t in video_rules.get("keyframe_timestamps", [0.0, 0.5, 1.5, 3.0])]
        keyframes = _extract_keyframes(cap, timestamps, fps, duration_sec)

        scene_info = _detect_scene_cuts(
            cap=cap,
            fps=fps,
            duration_sec=duration_sec,
            window_sec=float(video_rules.get("scene_cut_window_sec", 10.0)),
            static_threshold_sec=float(video_rules.get("static_opening_threshold_sec", 4.0)),
            diff_threshold=float(video_rules.get("scene_diff_threshold", 28.0)),
        )

        return {
            "width": width,
            "height": height,
            "resolution": f"{width}x{height}",
            "fps": round(fps, 2),
            "frame_count": frame_count,
            "duration_sec": duration_sec,
            "is_vertical": is_vertical,
            "is_9_16": is_9_16,
            "resolution_match": resolution_match,
            "fps_match": fps_match,
            "duration_status": duration_info["status"],
            "duration_label": duration_info["label"],
            "duration_detail": duration_info["detail"],
            "keyframes": keyframes,
            **scene_info,
        }
    finally:
        cap.release()
