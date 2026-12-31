"""100K-Target Viral Storyboard Builder & Hook Score Auditor for @puranic._tales."""

from __future__ import annotations

import re
from typing import Any


def score_viral_hook(script_text: str, style_name: str = "") -> dict[str, Any]:
    """Score a script 0-100 on 100K Reel retention levers with sharp actionable tips."""
    txt = (script_text or "").strip()
    low = txt.lower()
    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
    first_line = lines[0] if lines else ""
    first_words = len(first_line.split())
    total_words = len(txt.split())

    score = 0
    tips: list[str] = []

    # 1. Hook Speed (25 pts): sharp <= 12-word first line
    if 3 <= first_words <= 12:
        score += 25
    elif first_words <= 18:
        score += 15
        tips.append("Trim the opening line to <= 12 words so the hook lands inside 2.0s.")
    else:
        score += 8
        tips.append("Opening line is too long — cut straight to the conflict/question.")

    # 2. Curiosity / Pattern Break (25 pts)
    curiosity_cues = (
        "kyun", "kya", "galti", "raaz", "par ", "lekin", "achanak", "shok", "shock",
        "khatam", "chhod", "roka", "?", "—", "...", "yaad rakhna",
    )
    if any(c in first_line.lower() for c in curiosity_cues) or "100K" in style_name:
        score += 25
    else:
        score += 12
        tips.append("Add a curiosity gap ('kyun', 'galti', twist, or '?') in the first 3 seconds.")

    # 3. Tight Runtime Pacing (20 pts): sweet spot 50-110 words (~22-45s)
    if 48 <= total_words <= 115:
        score += 20
    elif 35 <= total_words <= 140:
        score += 12
        tips.append("Tighten to 55–105 words (~24–42s) for >90% completion & rewatches.")
    else:
        score += 6
        tips.append(f"Current length ({total_words}w) risks drop-off — aim for 55–105 words.")

    # 4. Emotional / Personal Connection (15 pts)
    emo_cues = ("tum", "tumhari", "tumhare", "dil", "mann", "raat", "akela", "bharosa", "dard", "shanti", "sabr", "darr")
    if sum(1 for e in emo_cues if re.search(rf"\b{re.escape(e)}", low)) >= 2:
        score += 15
    else:
        score += 7
        tips.append("Speak directly to the viewer ('tum'/'tumhara mann') to trigger saves.")

    # 5. Payoff / Save / Share Trigger (15 pts)
    if any(w in low for w in ("save", "share", "bhejo", "comment")):
        score += 15
    else:
        score += 5
        tips.append("Add a personal DM-share trigger ('us ek apne ko bhejo jo...') at the end.")

    tier = "🔥 100K-READY" if score >= 85 else ("⚡ STRONG — POLISH HOOK" if score >= 70 else "⚠️ RE-HOOK BEFORE RENDER")
    return {"score": score, "tier": tier, "tips": tips, "words": total_words, "hook_words": first_words}


def build_100k_storyboard(
    title: str,
    script_text: str,
    style_name: str = "Cold-Open Action Scene",
    duration_sec: float = 30.0,
) -> str:
    """Build a cinematic 6-shot Claude_1 / claude_2-grade 1080x1920 viral storyboard."""
    dur = max(18.0, min(60.0, float(duration_sec)))
    t0 = 0.0
    t1 = round(dur * 0.10, 1)   # ~2.5-3.0s hook
    t2 = round(dur * 0.25, 1)   # object/symbol cut
    t3 = round(dur * 0.48, 1)   # epic scale / conflict
    t4 = round(dur * 0.72, 1)   # climax / 3/4 profile reveal
    t5 = round(dur - 2.6, 1)    # payoff + save card
    loop_t = round(dur - 0.4, 1)

    first_line = (script_text.strip().splitlines()[0] if script_text.strip() else title)[:65]

    return (
        f"# 100K VIRAL STORYBOARD — {title} (0.0–{dur:.1f}s | 1080×1920 @ 30 FPS)\n"
        f"- **Format:** `{style_name}` | **Style Lock:** `Claude_1` / `claude_2` prestige lineless 2D (zero UI clutter, exact `1080×1920`).\n"
        f"- **Color Evolution:** `Cosmic Navy (#070B14)` → `Twilight Indigo (#121E36)` → `Warm Golden-Amber Dawn (#2A1E15 → #F5D061)`.\n"
        f"- **3-Layer Parallax:** Sky/clouds `0.2×` | Temple/mountains `0.6×` | Foreground blurred golden bokeh/petals `1.6×` (edges only, never over face/text).\n"
        f"- **Audio Texture Cues (CapCut/IG):** `0.00s` soft bass thump/temple bell (`-14 dB`) | `0.00–{dur:.1f}s` subtle Tanpura/ambient bed (`-24 dB`) | Scene whoosh (`-18 dB`) at `{t1:.1f}s`, `{t3:.1f}s`, `{t4:.1f}s`.\n\n"
        f"1. **`{t0:.1f}–{t1:.1f}s` [SHOT 1 — MID-MOTION COLD OPEN]:**\n"
        f"   - Start **already moving** (`1.24x → 1.08x` rapid micro settle in `0.8s`), halo rotating, golden dust rising.\n"
        f"   - Large backlit close-up deity/protagonist eyes; **hook line:** `\"{first_line}\"` (`100%` opacity on Frame 0, `x=540px, y=280–360px`).\n"
        f"2. **`{t1:.1f}–{t2:.1f}s` [SHOT 2 — OBJECT-ONLY / SYMBOL CUT]:**\n"
        f"   - Hard clean swap (`<=0.35s`, zero ghosting) to floating **palm-leaf *granth* scroll / glowing *diya* / weapon / sacred symbol** framed by lumpy dark top & bottom clouds.\n"
        f"3. **`{t2:.1f}–{t3:.1f}s` [SHOT 3 — EPIC SCALE CONTRAST]:**\n"
        f"   - Tiny dark mortal silhouette facing a **towering backlit divine figure** under atmospheric mist (`12–18%` contrast haze) + expanding golden ripples.\n"
        f"4. **`{t3:.1f}–{t4:.1f}s` [SHOT 4 — `3/4` PROFILE TURN + WAVY MOTION]:**\n"
        f"   - **Switch set** to twilight mountain peaks / dramatic storm clouds; hero turns `3/4` profile (`head ±14°`, `1.12x` push-in), articulated prop action + 8–10 flowing wavy Bézier hair/cloth ribbons.\n"
        f"5. **`{t4:.1f}–{t5:.1f}s` [SHOT 5 — GOLDEN SUNRISE CLIMAX & PAYOFF]:**\n"
        f"   - **Switch set** to warm **golden-amber sunrise horizon** (soft feathered rays `<=0.16` + cascading petals/embers); focal `#F5D061` glow pulse on crown/tilak/prop tip on the key payoff line.\n"
        f"6. **`{t5:.1f}–{dur:.1f}s` [SHOT 6 — SAVE CARD + LOOP MATCH-CUT]:**\n"
        f"   - Dim glowing scene smoothly to **`0.28–0.32`** (warm halo alive behind card), reveal clean centered payoff card + stacked CTA (hide running captions).\n"
        f"   - At `{loop_t:.1f}–{dur:.1f}s`, ease back toward the backlit halo silhouette of Frame `0.0s` for a seamless Instagram replay loop."
    )
