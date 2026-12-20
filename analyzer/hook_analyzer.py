"""100% local, zero-API-key Hook Analyzer (< 30% Skip Rate Target) for Roman Hinglish Reels."""

from __future__ import annotations

import re
from typing import Any

REFRAME_TRIGGERS = [
    r"sirf\b.*\bnahi",
    r"\basal sach\b",
    r"\bsachai\b",
    r"\bsajawat ke liye nahi\b",
    r"\bgalat\b",
    r"\bgalti\b",
    r"\bzyadatar log\b",
    r"\bkya aap\b",
    r"\brahasya\b",
    r"\bchhal\b",
    r"\bshart\b",
    r"\bse bhi zyada\b",
]

FLAT_INTRO_PENALTIES = [
    r"^\s*namaste\b",
    r"^\s*aaj hum\b",
    r"^\s*3 secrets\b",
    r"^\s*3 naam\b",
    r"\bjaaniye\b",
    r"\bis video mein\b",
]

CONTRAST_WORDS = [r"\bpar\b", r"\blekin\b", r"\bphir bhi\b", r"\bkyun\b", r"\bkaise\b", r"\bkaun\b"]
HIGH_STAKES_WORDS = [
    r"\bmaut\b",
    r"\bshraap\b",
    r"\btyag\b",
    r"\bamar\b",
    r"\bkhatarnak\b",
    r"\byodha\b",
    r"\brakshas\b",
    r"\bbhagwan\b",
    r"\braja\b",
]


def generate_rewritten_hooks(topic: str, common_belief: str = "") -> list[str]:
    """Return 3 local Roman Hinglish hook templates (Myth-Bust, Mistake, Paradox)."""
    clean_topic = topic.strip() or "is Puranic katha"
    belief = common_belief.strip() or "ye sirf ek kahani hai"
    return [
        f"**Myth-Bust:** Zyadatar log maante hain ki {belief} — par {clean_topic} ka asal sach bilkul alag hai.",
        f"**Mistake / Correction:** {clean_topic} ke baare mein 90% log ek badi galti karte hain — asal rahasya shraap mein chhupa tha.",
        f"**Emotional Paradox:** {clean_topic} ne sab kuch jeet liya, phir bhi aakhiri pal mein apni hi shart se haar gaya — kyun?",
    ]


def analyze_hook(
    hook_text: str,
    visual_framing: str = "Tight Close-up",
    has_gold_contrast: bool = True,
    duration_sec: float = 3.0,
) -> dict[str, Any]:
    """Score a 0-3s Roman Hinglish hook out of 100 and estimate skip rate."""
    text = (hook_text or "").strip()
    lowered = text.lower()
    words = [w for w in text.split() if w.strip()]
    wc = len(words)
    issues: list[str] = []

    # 1. Pattern Interrupt / Reframe (30 pts)
    reframe_hits = sum(1 for pat in REFRAME_TRIGGERS if re.search(pat, lowered))
    flat_hits = sum(1 for pat in FLAT_INTRO_PENALTIES if re.search(pat, lowered))
    p_reframe = min(30, 12 + reframe_hits * 9) - (flat_hits * 12)
    p_reframe = max(0, min(30, p_reframe))
    if flat_hits > 0:
        issues.append("Avoid flat greeting/list intros ('namaste', 'aaj hum', '3 secrets', 'is video mein').")
    if reframe_hits == 0:
        issues.append("Add a myth-busting or contradiction trigger (e.g. 'asal sach', 'sirf ... nahi', 'zyadatar log').")

    # 2. Open-Loop / Curiosity (25 pts)
    has_q = "?" in text
    contrast_hits = sum(1 for pat in CONTRAST_WORDS if re.search(pat, lowered))
    stakes_hits = sum(1 for pat in HIGH_STAKES_WORDS if re.search(pat, lowered))
    p_curiosity = (8 if has_q else 0) + min(10, contrast_hits * 5) + min(10, stakes_hits * 4)
    p_curiosity = max(0, min(25, p_curiosity))
    if p_curiosity < 15:
        issues.append("Strengthen open-loop curiosity with contrast ('par', 'lekin', 'kyun') or high-stakes words ('shraap', 'maut', 'tyag').")

    # 3. Pacing & Word Count (20 pts)
    if 8 <= wc <= 16 and 2.0 <= duration_sec <= 3.5:
        p_pacing = 20
    elif 6 <= wc <= 19:
        p_pacing = 14
    elif wc < 5:
        p_pacing = 6
        issues.append(f"Hook is too short/vague ({wc} words). Target 8–16 words (~2.5–3.2s).")
    else:
        p_pacing = 8
        issues.append(f"Hook is bloated ({wc} words / {duration_sec:.1f}s). Trim to 8–16 words for a crisp 0–3s punch.")

    # 4. Visual Framing Bonus (15 pts)
    if visual_framing == "Tight Close-up" and has_gold_contrast:
        p_visual = 15
    elif visual_framing == "Tight Close-up" or (visual_framing == "Medium Two-Shot" and has_gold_contrast):
        p_visual = 11
        if not has_gold_contrast:
            issues.append("Enable warm gold contrast / rim light (#FFD21F) on Frame-1 for scroll-stop pop.")
    elif visual_framing == "Medium Two-Shot":
        p_visual = 8
        issues.append("Switch Frame-1 to a Tight Close-up with #FFD21F rim light (matches top-performing reels).")
    else:
        p_visual = 3
        issues.append(f"'{visual_framing}' hurts mute-test retention. Use a Tight Close-up + #FFD21F gold rim light.")

    # 5. Script Purity Check (10 pts)
    has_non_roman = bool(re.search(r"[\u0900-\u097F\u0600-\u06FF]", text))
    p_purity = 10 if (text and not has_non_roman and flat_hits == 0) else (4 if not has_non_roman else 0)
    if has_non_roman:
        issues.append("Non-Roman (Devanagari/Urdu) characters detected. Convert to clean Roman Hinglish.")

    total_score = int(round(p_reframe + p_curiosity + p_pacing + p_visual + p_purity))
    total_score = max(0, min(100, total_score))

    if total_score >= 80:
        grade = "PASS (<30%)"
        projected_skip_rate = "~20%–29% (PASS — Below 30% Target)"
    elif total_score >= 60:
        grade = "NEEDS TWEAK"
        projected_skip_rate = "~32%–42% (NEEDS TWEAK)"
    else:
        grade = "HIGH SKIP RISK"
        projected_skip_rate = "~45%–58% (HIGH SKIP RISK)"

    fix_prompt = ""
    if total_score < 80:
        issues_str = "\n".join(f"- {iss}" for iss in issues) if issues else "- Tighten 0–3s hook to 8–16 words."
        fix_prompt = f"""Rewrite this 0–3s Instagram Reel opening hook for **@puranic._tales** so the projected skip rate drops below 30%:

### Current Hook
"{text}"

### Weak Points Detected (Score: {total_score}/100 | {projected_skip_rate})
{issues_str}

### Output Required
1. Provide 3 rewritten Roman Hinglish hooks (8–16 words each, zero greetings):
   - **Myth-Bust** version
   - **Mistake / Correction** version
   - **Emotional Paradox** version
2. Pair with exact **0–3s Visual Direction**: Tight Close-up on character eyes/action + `#FFD21F` warm gold rim light."""

    return {
        "score": total_score,
        "grade": grade,
        "projected_skip_rate": projected_skip_rate,
        "breakdown": {
            "Pattern Interrupt / Reframe": f"{p_reframe}/30",
            "Open-Loop / Curiosity": f"{p_curiosity}/25",
            "Pacing & Word Count": f"{p_pacing}/20 ({wc} words)",
            "Visual Framing Bonus": f"{p_visual}/15",
            "Script Purity": f"{p_purity}/10",
        },
        "issues": issues,
        "fix_prompt": fix_prompt,
    }
