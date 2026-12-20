"""Unified 100% local Reel Blast Studio pipeline (Story Arc, Visual Pacing, SEO & Hook)."""

from __future__ import annotations

import re
from typing import Any

from analyzer.hook_analyzer import analyze_hook, enhance_full_story
from analyzer.seo_caption import generate_seo_caption

CONFLICT_WORDS = (
    "shraap", "maut", "tyag", "chhal", "shart", "krodh", "yudh",
    "par", "lekin", "tabhi", "raaz", "sach",
)
TWIST_PHRASES = ("par asli raaz", "tabhi", "lekin", "roop badal", "uske baad jo hua", "tab")
PAYOFF_WORDS = (
    "matlab", "isliye", "ise hi", "karma", "aatma", "daanveer",
    "balidan", "tyag", "bhagwan", "jeet", "sikh",
)
CTA_WORDS = ("share", "comment", "save", "follow", "likho", "batao", "tag")


def _split_lines(script_text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?।])\s+|\n+", (script_text or "").strip())
    return [p.strip() for p in parts if p.strip()]


def score_story_arc(script_text: str) -> dict[str, Any]:
    """Score storytelling power out of 100 across 5 viral levers."""
    lines = _split_lines(script_text)
    low = (script_text or "").lower()
    first_line = lines[0] if lines else ""

    # 1. Hook Power (25 pts)
    h_eval = analyze_hook(first_line, visual_framing="Tight Close-up", has_gold_contrast=True, duration_sec=3.0)
    p_hook = int(round((h_eval["score"] / 100.0) * 25))

    # 2. Conflict & Escalation (20 pts)
    c_hits = sum(1 for w in CONFLICT_WORDS if re.search(rf"\b{re.escape(w)}\b", low))
    p_conflict = min(20, 4 + c_hits * 4) if lines else 0

    # 3. Mid-Story Twist / Open Loop (20 pts)
    if len(lines) >= 3:
        s_idx = max(1, int(len(lines) * 0.30))
        e_idx = max(s_idx + 1, int(len(lines) * 0.75))
        mid_text = " ".join(lines[s_idx:e_idx]).lower()
    else:
        mid_text = low
    t_hits = sum(1 for p in TWIST_PHRASES if p in mid_text)
    p_twist = min(20, 6 + t_hits * 7) if lines else 0

    # 4. Emotional / Karma Payoff (20 pts)
    tail_count = max(1, int(len(lines) * 0.25))
    tail_text = " ".join(lines[-tail_count:]).lower() if lines else ""
    pay_hits = sum(1 for w in PAYOFF_WORDS if re.search(rf"\b{re.escape(w)}\b", tail_text))
    p_payoff = min(20, 6 + pay_hits * 7) if lines else 0

    # 5. Share / Save / Comment Trigger (15 pts)
    last_two = " ".join(lines[-2:]).lower() if lines else ""
    cta_hits = sum(1 for w in CTA_WORDS if w in last_two)
    p_cta = 15 if cta_hits >= 2 else (10 if cta_hits == 1 else 0)

    total = max(0, min(100, p_hook + p_conflict + p_twist + p_payoff + p_cta))
    return {
        "score": total,
        "hook_eval": h_eval,
        "breakdown": {
            "Hook Power": f"{p_hook}/25",
            "Conflict & Escalation": f"{p_conflict}/20",
            "Mid-Story Twist / Open Loop": f"{p_twist}/20",
            "Emotional / Karma Payoff": f"{p_payoff}/20",
            "Share / Save / Comment Trigger": f"{p_cta}/15",
        },
    }


def generate_visual_pacing_map(script_text: str) -> list[dict[str, Any]]:
    """Split story into 3-5s visual beats (~2.3 words/sec) with PuranicTales camera directives."""
    lines = _split_lines(script_text)
    if not lines:
        return []

    beats: list[dict[str, Any]] = []
    cur_t = 0.0
    total_lines = len(lines)

    for idx, line in enumerate(lines, start=1):
        wc = max(1, len(line.split()))
        dur = max(2.5, min(6.0, round(wc / 2.3, 1)))
        start_t = round(cur_t, 1)
        end_t = round(cur_t + dur, 1)
        cur_t = end_t

        if idx == 1:
            cam = "Tight Close-up | Warm gold rim light (#FFD21F) | Slow push-in | Zero fade-in"
        elif idx == total_lines:
            cam = "Calm hero portrait | Floating golden embers | Safe text zone"
        elif idx == max(2, total_lines // 2 + 1) or any(p in line.lower() for p in TWIST_PHRASES):
            cam = "Dramatic close-up | God-rays / impact shake | Peak expression"
        else:
            cam = "Medium action shot / Whip-pan | Moody amber-indigo contrast | Anticipation + 4f hold"

        beats.append(
            {
                "beat_no": idx,
                "time_range": f"{start_t:.1f}s – {end_t:.1f}s",
                "text": line,
                "camera_and_mood": cam,
            }
        )
    return beats


def run_blast_pipeline(
    script_text: str,
    topic: str = "",
    epic: str = "Indian Mythology",
    cta_style: str = "Comment + Share",
) -> dict[str, Any]:
    """Run full local Reel Blast pipeline: Enhance + Story Arc + Pacing Map + SEO."""
    enh = enhance_full_story(
        script_text=script_text,
        visual_framing="Tight Close-up",
        has_gold_contrast=True,
        topic=topic,
    )
    arc_before = score_story_arc(script_text)
    arc_after = score_story_arc(enh["enhanced_script"])
    pacing_map = generate_visual_pacing_map(enh["enhanced_script"])
    seo = generate_seo_caption(
        story_text=enh["enhanced_script"],
        topic=topic,
        epic=epic,
        cta_style=cta_style,
    )

    blast_before = int(round((arc_before["score"] * 0.6) + (enh["hook_result"]["score"] * 0.4)))
    blast_after = int(
        round(
            (arc_after["score"] * 0.45)
            + (enh["enhanced_hook_result"]["score"] * 0.30)
            + (seo["score_result"]["score"] * 0.25)
        )
    )

    return {
        "enhanced": enh,
        "arc_before": arc_before,
        "arc_after": arc_after,
        "pacing_map": pacing_map,
        "seo": seo,
        "blast_before": blast_before,
        "blast_after": blast_after,
        "blast_delta": blast_after - blast_before,
    }


def build_transcript_fix_prompt(
    exact_transcript: str,
    segments: list[dict[str, Any]],
    arc_result: dict[str, Any],
    hook_result: dict[str, Any],
    duration_sec: float,
    topic: str = "",
) -> str:
    """Build a copyable prompt containing exact verbatim transcript, segments, and weak spots."""
    weaknesses = list(hook_result.get("issues", []))
    bd = arc_result.get("breakdown", {})
    for lever, val in bd.items():
        num, den = val.split("/")
        if int(num) < int(int(den) * 0.6):
            weaknesses.append(f"{lever} is low ({val}) — strengthen tension/payoff/CTA.")

    weak_block = "\n".join(f"- {w}" for w in weaknesses) if weaknesses else "- Tighten pacing and 0–3s hook punch."
    seg_lines = (
        "\n".join(f"- {s['start']:.1f}s–{s['end']:.1f}s | {s['text']}" for s in segments)
        if segments
        else "- (No timestamped segments available)"
    )

    return f"""### Goal
Upgrade this exact Roman Hinglish mythology story for **@puranic._tales** ({topic or 'Indian Mythology'}) targeting **< 30% skip rate**, stronger emotional payoff, and higher shares/comments—while keeping **100% of the factual plot intact**.

### Current Exact Audit
- **Hook Score:** {hook_result.get('score', 0)}/100 ({hook_result.get('projected_skip_rate', '')})
- **Story Blast Score:** {arc_result.get('score', 0)}/100
- **Exact Audio Duration:** {duration_sec:.1f}s

**Weaknesses Found:**
{weak_block}

### Strict Edit Rules
- Keep **Roman Hinglish ONLY** (zero Devanagari/Urdu script, zero English translation).
- Keep **every core plot beat and Hindu terminology intact**—do NOT cut the story shorter.
- Upgrade **only** the weak 0–3s hook (provide 2 punchy, human-sounding options), flatten slow transitions, sharpen the emotional/karma payoff near the end, and add a crisp Share/Comment CTA if missing.
- Match the exact audio pacing (`~2.3 words/sec`, close to `{duration_sec:.1f}s`).

### Exact Original Transcript (Verbatim)
```text
{exact_transcript.strip()}
```

### Timestamped Beat Map
{seg_lines}"""
