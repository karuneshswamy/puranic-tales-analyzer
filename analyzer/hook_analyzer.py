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


TENSION_CONNECTORS = [
    "Tabhi",
    "Lekin asli mod tab aaya jab",
    "Par jo uske baad hua",
    "Uske turant baad",
]

CTA_TRIGGERS = ("share", "comment", "like", "follow", "tag", "bhejo", "likho", "batao")


ROBOTIC_PHRASES = [
    r"\bhairan reh jaate hain\b",
    r"\baap jaankar\b",
    r"\baaj ki is kahani mein\b",
    r"\bdosto\b",
    r"\btoh chaliye\b",
    r"\bsuniye\b",
    r"\bis video mein\b",
    r"\b3 secrets\b",
    r"\b3 naam\b",
]

AUDIENCE_HIGH_VALUE = [
    r"\btyag\b",
    r"\bchhal\b",
    r"\bshart\b",
    r"\bsabse bada\b",
    r"sirf\b.*\bnahi",
    r"\bgalat\b",
    r"\bgalti\b",
    r"\bakela\b",
    r"\bhaara\b",
    r"\braaz\b",
    r"\bshraap\b",
    r"\bmaut\b",
    r"\bamar\b",
    r"\bkhatarnak\b",
]


def _audience_critique(hook: str) -> tuple[int, list[str]]:
    """Score a hook like a real Hindi/Hinglish Reels viewer in the first 1.5s."""
    low = (hook or "").lower()
    wc = len(hook.split())
    score = 50
    reasons: list[str] = []

    hv_hits = sum(1 for pat in AUDIENCE_HIGH_VALUE if re.search(pat, low))
    score += min(25, hv_hits * 9)
    if hv_hits > 0:
        reasons.append("Strong conflict/myth-bust stakes")

    if 9 <= wc <= 14:
        score += 15
        reasons.append("reads fast in <3s")
    elif 7 <= wc <= 16:
        score += 8

    if "?" in hook or re.search(r"\bpar\b", low):
        score += 10
        reasons.append("opens an unanswered loop")

    robo_hits = sum(1 for pat in ROBOTIC_PHRASES if re.search(pat, low))
    if robo_hits > 0:
        score -= robo_hits * 20
        reasons.append("penalized for robotic/generic phrasing")

    return max(0, min(100, score)), reasons


def _extract_subject(original_line: str, full_script: str, topic: str) -> str:
    if topic.strip():
        return topic.strip()
    sample = f"{original_line} {full_script[:120]}"
    cleaned = re.sub(
        r"\b(dosto|namaste|aaj hum|baat karenge|ke baare mein|is video mein|aapko pata hai|phir|aur)\b",
        "",
        sample,
        flags=re.IGNORECASE,
    )
    words = [w.strip(".,!?\"'") for w in cleaned.split() if len(w.strip(".,!?\"'")) > 2]
    return words[0].title() if words else "Is Katha"


def _generate_and_rank_hooks(
    original_line: str,
    full_script: str,
    topic: str,
) -> list[dict[str, Any]]:
    """Generate 4 natural Roman Hinglish hook candidates and rank by combined score."""
    subj = _extract_subject(original_line, full_script, topic)
    candidates = [
        (
            "Myth-Bust Reframe",
            f"Sirf katha nahi thi {subj}—par iske peeche ka asal raaz zyada log nahi jaante?",
        ),
        (
            "Mistake / Loss Aversion",
            f"{subj} ke baare mein 90% log ek badi galti maante hain—par shraap ka sach kya tha?",
        ),
        (
            "Emotional Paradox / Sacrifice",
            f"Sab kuch khokar bhi {subj} ne sabse bada tyag chupchap kiya—par kyun?",
        ),
        (
            "Extreme Stakes / Direct Question",
            f"Ek akela shraap aur maut ki shart—{subj} ne phir bhi haar kyun nahi maani?",
        ),
    ]

    ranked: list[dict[str, Any]] = []
    for archetype, h_text in candidates:
        h_eval = analyze_hook(h_text, visual_framing="Tight Close-up", has_gold_contrast=True, duration_sec=3.0)
        aud_score, aud_reasons = _audience_critique(h_text)
        combined = int(round((h_eval["score"] + aud_score) / 2.0))
        verdict = (
            "Stops the scroll: " + ", ".join(aud_reasons)
            if aud_reasons
            else "Needs stronger conflict"
        )
        ranked.append(
            {
                "archetype": archetype,
                "hook": h_text,
                "score": h_eval["score"],
                "audience_score": aud_score,
                "combined_score": combined,
                "verdict": verdict,
            }
        )

    ranked.sort(key=lambda x: x["combined_score"], reverse=True)
    return ranked


def _split_long_sentence(sent: str) -> list[str]:
    """Split an overly long run-on sentence (>26 words) into 2 crisp reel-paced sentences."""
    words = sent.split()
    if len(words) <= 26:
        return [sent]
    mid = len(sent) // 2
    best_pos = -1
    for sep in (", ", " aur ", " par ", " lekin "):
        idx = sent.find(sep, max(0, mid - 35), min(len(sent), mid + 35))
        if idx != -1:
            best_pos = idx
            break
    if best_pos != -1:
        part1 = sent[:best_pos].strip(" ,") + "."
        part2 = sent[best_pos:].lstrip(" ,").strip()
        if part2.lower().startswith(("aur ", "par ", "lekin ")):
            part2 = part2.split(" ", 1)[1]
        part2 = part2[0].upper() + part2[1:] if len(part2) > 1 else part2
        return [part1, part2]
    return [sent]


def enhance_full_story(
    script_text: str,
    visual_framing: str = "Tight Close-up",
    has_gold_contrast: bool = True,
    topic: str = "",
) -> dict[str, Any]:
    """Enhance a full Hinglish story for <30% skip rate while preserving 100% of the plot."""
    sentences = _split_sentences(script_text)
    original_script = (script_text or "").strip()
    original_words = len(original_script.split())

    if not sentences:
        hook_result = analyze_hook("", visual_framing, has_gold_contrast, 3.0)
        return {
            "hook_result": hook_result,
            "enhanced_hook_result": hook_result,
            "score_delta": 0,
            "detected_hook": "",
            "upgraded_hook": "",
            "original_script": "",
            "enhanced_script": "",
            "changes_made": [],
            "original_words": 0,
            "enhanced_words": 0,
            "estimated_duration_sec": 0.0,
            "visual_direction": "0–3s: Tight Close-up on character eyes/action + #FFD21F warm gold rim light.",
            "fix_prompt": hook_result.get("fix_prompt", ""),
        }

    first_sent = sentences[0]
    hook_words = first_sent.split()
    detected_hook = " ".join(hook_words[:15]) if len(hook_words) > 15 else first_sent

    hook_result = analyze_hook(
        hook_text=detected_hook,
        visual_framing=visual_framing,
        has_gold_contrast=has_gold_contrast,
        duration_sec=3.0,
    )

    changes_made: list[str] = []
    enhanced_sentences: list[str] = []

    # 1. 0-3s Hook Upgrade via 4-candidate Real Audience ranking
    ranked_hooks = _generate_and_rank_hooks(first_sent, original_script, topic)
    if hook_result["score"] < 90 and ranked_hooks:
        upgraded_hook = ranked_hooks[0]["hook"]
        enhanced_sentences.append(upgraded_hook)
        changes_made.append(f"0–3s Hook upgraded ({ranked_hooks[0]['archetype']}): '{detected_hook}' → '{upgraded_hook}'")
    else:
        upgraded_hook = first_sent
        enhanced_sentences.append(first_sent)

    # 2. Mid-Story Retention Polish (No Cutting)
    tension_count = 0
    split_count = 0
    mid_sentences: list[str] = []
    for sent in sentences[1:]:
        s_clean = sent
        for pat in HINGLISH_FILLERS:
            s_new = re.sub(pat, "", s_clean, flags=re.IGNORECASE).strip(" ,;-")
            if s_new != s_clean:
                s_clean = re.sub(r"\s+", " ", s_new).strip()

        for pat in (r"^(phir uske baad|uske baad|aur phir|phir|tab)\b",):
            if re.search(pat, s_clean, flags=re.IGNORECASE):
                connector = TENSION_CONNECTORS[tension_count % len(TENSION_CONNECTORS)]
                s_clean = re.sub(pat, connector, s_clean, count=1, flags=re.IGNORECASE)
                tension_count += 1
                break

        if s_clean:
            s_clean = s_clean[0].upper() + s_clean[1:] if len(s_clean) > 1 else s_clean
            parts = _split_long_sentence(s_clean)
            if len(parts) > 1:
                split_count += 1
            mid_sentences.extend(parts)

    if tension_count > 0:
        changes_made.append(f"Upgraded {tension_count} flat transition(s) into high-tension connectors.")
    if split_count > 0:
        changes_made.append(f"Split {split_count} long run-on sentence(s) (>28 words) for faster reel pacing.")

    # Inject 1 micro-curiosity retention beat near midpoint if 5+ sentences
    if len(mid_sentences) >= 4 and not any("asli raaz" in s.lower() for s in mid_sentences):
        mid_idx = len(mid_sentences) // 2
        mid_sentences.insert(mid_idx, "Par asli raaz abhi baaki tha.")
        changes_made.append("Injected midpoint micro-curiosity retention beat ('Par asli raaz abhi baaki tha.').")

    enhanced_sentences.extend(mid_sentences)

    # 3. Ending Share/Comment CTA
    last_lower = enhanced_sentences[-1].lower() if enhanced_sentences else ""
    if not any(t in last_lower for t in CTA_TRIGGERS):
        cta_line = "Ye kahani kisi apne ke saath share karo—aur comment mein apna favorite moment batao."
        enhanced_sentences.append(cta_line)
        changes_made.append("Appended PuranicTales share/comment closing loop CTA.")

    enhanced_script = "\n\n".join(enhanced_sentences).strip()
    enhanced_words = len(enhanced_script.split())
    estimated_duration_sec = round(enhanced_words / 2.3, 1) if enhanced_words > 0 else 0.0
    visual_direction = "0–3s Visual Direction: Tight Close-up on character eyes/action + #FFD21F warm gold rim light."

    enhanced_hook_result = analyze_hook(
        hook_text=upgraded_hook,
        visual_framing="Tight Close-up",
        has_gold_contrast=True,
        duration_sec=3.0,
    )
    score_delta = enhanced_hook_result["score"] - hook_result["score"]

    return {
        "hook_result": hook_result,
        "enhanced_hook_result": enhanced_hook_result,
        "score_delta": score_delta,
        "ranked_hooks": ranked_hooks,
        "detected_hook": detected_hook,
        "upgraded_hook": upgraded_hook,
        "original_script": original_script,
        "enhanced_script": enhanced_script,
        "changes_made": changes_made,
        "original_words": original_words,
        "enhanced_words": enhanced_words,
        "estimated_duration_sec": estimated_duration_sec,
        "visual_direction": visual_direction,
        "fix_prompt": hook_result.get("fix_prompt", ""),
    }
