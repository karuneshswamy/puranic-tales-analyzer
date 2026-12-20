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


HINGLISH_FILLERS = [
    r"\baaj ki is kahani mein\b",
    r"\baapko pata hai ki\b",
    r"\bek baar ki baat hai\b",
    r"\bphir uske baad\b",
    r"\basliyat mein\b",
    r"\btoh chaliye\b",
    r"\bdosto\b",
    r"\bisliye\b",
    r"\bmatlab\b",
    r"\bsuniye\b",
]

DENSITY_KEYWORDS = [
    r"\b(par|lekin|tabhi|sirf|kyunki|magar)\b",
    r"\b(maut|shraap|tyag|amar|khatarnak|yodha|rakshas|bhagwan|raja|yuddh|astra|vardaan)\b",
    r"\b(ram|krishna|shiva|hanuman|ravan|karna|arjuna|bhishma|ganesha|shani|brahma|vishnu)\b",
    r"\d+",
]


def _split_sentences(script_text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?।])\s+|\n+", (script_text or "").strip())
    return [p.strip() for p in parts if p.strip()]


def _sentence_density_score(sentence: str) -> float:
    low = sentence.lower()
    hits = sum(len(re.findall(pat, low)) for pat in DENSITY_KEYWORDS)
    wc = len(sentence.split())
    return hits * 3.0 + min(wc, 16) * 0.1


def compress_story(script_text: str, target_reduction: float = 0.30) -> dict[str, Any]:
    """Compress a Hinglish story script by ~target_reduction while protecting hook & CTA."""
    sentences = _split_sentences(script_text)
    orig_words = len((script_text or "").split())
    if not sentences or orig_words == 0:
        return {
            "compressed_script": "",
            "compressed_words": 0,
            "reduction_pct": 0.0,
            "compressed_duration_sec": 0.0,
            "removed_lines": [],
        }

    target_words = max(1, int(round(orig_words * (1.0 - target_reduction))))
    removed_lines: list[str] = []

    # First pass: strip Hinglish filler phrases from middle sentences (protect first & last)
    cleaned_sentences: list[str] = []
    for idx, sent in enumerate(sentences):
        if idx == 0 or idx == len(sentences) - 1:
            cleaned_sentences.append(sent)
            continue
        s_clean = sent
        for pat in HINGLISH_FILLERS:
            s_new = re.sub(pat, "", s_clean, flags=re.IGNORECASE).strip(" ,;-")
            if s_new != s_clean:
                s_clean = re.sub(r"\s+", " ", s_new).strip()
        if s_clean:
            cleaned_sentences.append(s_clean[0].upper() + s_clean[1:] if len(s_clean) > 1 else s_clean)
        else:
            removed_lines.append(sent)

    # Second pass: drop lowest-density middle sentences until close to target_words
    if len(cleaned_sentences) > 2:
        middle_indices = list(range(1, len(cleaned_sentences) - 1))
        middle_indices.sort(key=lambda i: _sentence_density_score(cleaned_sentences[i]))
        keep = [True] * len(cleaned_sentences)
        cur_words = sum(len(s.split()) for s in cleaned_sentences)
        for m_i in middle_indices:
            if cur_words <= target_words:
                break
            keep[m_i] = False
            removed_lines.append(cleaned_sentences[m_i])
            cur_words -= len(cleaned_sentences[m_i].split())
        final_sentences = [s for i, s in enumerate(cleaned_sentences) if keep[i]]
    else:
        final_sentences = cleaned_sentences

    compressed_script = "\n\n".join(final_sentences).strip()
    compressed_words = len(compressed_script.split())
    reduction_pct = round(((orig_words - compressed_words) / orig_words) * 100.0, 1) if orig_words > 0 else 0.0
    compressed_duration_sec = round(compressed_words / 2.3, 1)

    return {
        "compressed_script": compressed_script,
        "compressed_words": compressed_words,
        "reduction_pct": reduction_pct,
        "compressed_duration_sec": compressed_duration_sec,
        "removed_lines": removed_lines,
    }


def analyze_full_story(
    script_text: str,
    visual_framing: str = "Tight Close-up",
    has_gold_contrast: bool = True,
    target_reduction: float = 0.30,
) -> dict[str, Any]:
    """Analyze the 0-3s hook of a full story script and return a ~30% shorter version."""
    sentences = _split_sentences(script_text)
    if sentences:
        first_sent = sentences[0]
        hook_words = first_sent.split()
        detected_hook = " ".join(hook_words[:15]) if len(hook_words) > 15 else first_sent
    else:
        detected_hook = " ".join((script_text or "").split()[:15])

    original_words = len((script_text or "").split())
    estimated_duration_sec = round(original_words / 2.3, 1) if original_words > 0 else 0.0
    target_words = max(1, int(round(original_words * (1.0 - target_reduction))))

    hook_result = analyze_hook(
        hook_text=detected_hook,
        visual_framing=visual_framing,
        has_gold_contrast=has_gold_contrast,
        duration_sec=3.0,
    )
    comp = compress_story(script_text, target_reduction=target_reduction)

    return {
        "detected_hook": detected_hook,
        "original_words": original_words,
        "estimated_duration_sec": estimated_duration_sec,
        "target_words": target_words,
        "hook_result": hook_result,
        **comp,
    }
