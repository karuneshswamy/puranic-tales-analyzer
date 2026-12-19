"""Generate a structured, ready-to-paste Claude fix prompt from local audit results."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from .diagnostics import format_mm_ss

MASTER_PROMPT_PATH = Path(__file__).resolve().parent.parent / "data" / "master_prompt.txt"


def _load_master_prompt() -> str:
    if MASTER_PROMPT_PATH.exists():
        return MASTER_PROMPT_PATH.read_text(encoding="utf-8")
    return "USER INPUT\n\nSTORY SCRIPT:\n{story_script}\n\nADDITIONAL REFERENCES:\n{additional_references}"


def generate_claude_fix_prompt(
    analysis_results: dict[str, Any],
    video_meta: dict[str, Any],
    manual_checks: dict[str, bool],
    user_focus: str = "",
) -> str:
    """Build a structured, ready-to-paste Claude prompt containing all audit findings."""
    video_res = analysis_results.get("video", {})
    audio_res = analysis_results.get("audio", {})
    hook_res = analysis_results.get("hook", {})
    diag_res = analysis_results.get("diagnostics", {})

    title = video_meta.get("title") or video_meta.get("filename") or "Untitled Reel"
    dur_sec = float(video_res.get("duration_sec", 0.0))
    dur_mm_ss = format_mm_ss(dur_sec)
    resolution = video_res.get("resolution", "unknown")
    fps = video_res.get("fps", 30)
    score = video_meta.get("readiness_score", 0)
    verdict = video_meta.get("verdict", "Unknown")

    # 0.0s - 3.0s hook critique
    delay_ms = int(audio_res.get("start_delay_ms", 0))
    hook_text = hook_res.get("hook_text", "") or "(No speech detected in first 5s)"
    hook_3s_wc = int(hook_res.get("hook_3s_word_count", 0))
    wpm = float(hook_res.get("wpm", 0.0))

    unchecked_items = [label for label, passed in manual_checks.items() if not passed]
    unchecked_str = (
        "\n  - " + "\n  - ".join(unchecked_items)
        if unchecked_items
        else " None (all manual Frame-1 checks passed)"
    )

    # Timestamped problems
    problems: list[str] = []
    if delay_ms > 150:
        problems.append(
            f"- **Start Dead Air:** Trim `0.00s – {delay_ms / 1000.0:.2f}s` ({delay_ms}ms delay) so the first spoken word hits at `0.00s`."
        )

    for gap in diag_res.get("silence_gaps", []):
        problems.append(
            f"- **Mid-Video Silence Gap:** `{gap['label']}` ({gap['duration_sec']}s) — jump-cut this pause."
        )

    for stretch in diag_res.get("static_stretches", []):
        problems.append(
            f"- **Static / Slow Visual Stretch:** `{stretch['label']}` ({stretch['duration_sec']}s) — >4.0s without motion/scene cut."
        )

    if wpm > 0 and (wpm < 130 or wpm > 195):
        pace_issue = "too slow (<130 WPM, skip risk)" if wpm < 130 else "too fast (>195 WPM, hard to follow)"
        problems.append(f"- **Speaking Pace:** `{wpm:.0f} WPM` ({pace_issue}).")

    if dur_sec > 75:
        problems.append(
            f"- **Runtime Warning:** `{dur_mm_ss}` ({dur_sec:.1f}s) exceeds 75s (high skip-rate risk). Target `35s–48s` for listicles or `48s–70s` for lore stories."
        )
    elif dur_sec > 48:
        problems.append(
            f"- **Runtime Note:** `{dur_mm_ss}` ({dur_sec:.1f}s) is in the 49s–75s range (acceptable for lore stories; tighten to `35s–48s` if listicle)."
        )

    problems_block = "\n".join(problems) if problems else "- No major timestamped issues detected."

    focus_block = (
        f"\n### Specific Focus Requested\n- {user_focus.strip()}\n"
        if user_focus and user_focus.strip()
        else ""
    )

    full_transcript = hook_res.get("full_text", "") or hook_text
    story_script = (
        f"Title / File: {title}\n"
        f"First 5s Hook: {hook_text}\n\n"
        f"Full Spoken Transcript:\n{full_transcript}"
    )

    additional_references = (
        f"### Pre-Publish Audit Summary\n"
        f"- Duration: {dur_mm_ss} ({dur_sec:.1f}s) | Specs: {resolution} @ {fps} FPS\n"
        f"- Hook Readiness Score: {score}/100 ({verdict})\n"
        f"- Audio Start Delay: {delay_ms} ms | First 3s Word Count: {hook_3s_wc} words\n"
        f"- Unchecked Manual Frame-1 Items:{unchecked_str}\n\n"
        f"### Exact Timestamped Problems & Fixes\n"
        f"{problems_block}"
        f"{focus_block}"
    )

    master_template = _load_master_prompt()
    return master_template.format(
        story_script=story_script.strip(),
        additional_references=additional_references.strip(),
    ).strip()
