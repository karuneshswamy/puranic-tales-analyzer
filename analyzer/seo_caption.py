"""100% local, zero-API-key Instagram SEO Caption Generator & Scorer (2026 5-hashtag rules)."""

from __future__ import annotations

import re
from typing import Any

SPAM_HASHTAGS = {
    "#viral",
    "#trending",
    "#explore",
    "#explorepage",
    "#reels",
    "#instagood",
    "#fyp",
    "#love",
}

CURIOSITY_PATTERNS = [
    r"\?",
    r"sirf\b.*\bnahi",
    r"\basal sach\b",
    r"\brahasya\b",
    r"\btyag\b",
    r"\bkya aap\b",
    r"\bsachai\b",
    r"\bshraap\b",
]

CTA_WORDS = ("share", "comment", "save", "follow", "likho", "batao", "tag", "bhejo")


def _extract_hashtags(caption: str) -> list[str]:
    return re.findall(r"#[A-Za-z0-9_]+", caption or "")


def _slug_tag(text: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]", "", text.title())
    return f"#{cleaned}" if cleaned else ""


def score_caption(
    caption: str,
    primary_keyword: str = "",
    secondary_keywords: list[str] | None = None,
) -> dict[str, Any]:
    """Score an Instagram caption out of 100 across 5 weighted 2026 SEO dimensions."""
    text = (caption or "").strip()
    low = text.lower()
    first_125 = low[:125]
    issues: list[str] = []

    # 1. First-125-Char Hook & Keyword Front-Load (30 pts)
    pk = (primary_keyword or "").strip().lower()
    keyword_in_first_125 = bool(pk and pk in first_125) if pk else bool(re.search(r"[a-z]{3,}", first_125))
    curiosity_hits = sum(1 for pat in CURIOSITY_PATTERNS if re.search(pat, first_125))
    p_hook = (18 if keyword_in_first_125 else 5) + min(12, curiosity_hits * 6)
    p_hook = max(0, min(30, p_hook))
    if pk and not keyword_in_first_125:
        issues.append(f"Primary keyword '{primary_keyword}' is missing from the first 125 characters.")
    if curiosity_hits == 0:
        issues.append("Add a curiosity/open-loop phrase (?, 'rahasya', 'asal sach', 'tyag') in the first 125 chars.")

    # 2. Body Keyword Relevance (20 pts)
    sec_kws = [k.strip().lower() for k in (secondary_keywords or []) if k.strip()]
    theme_kws = sec_kws + ["mahabharata", "ramayana", "purana", "upanishad", "gita", "mythology", "katha", "yodha"]
    kw_hits = len({k for k in theme_kws if k in low})
    p_body = min(20, 6 + kw_hits * 5) if text else 0
    if kw_hits < 2:
        issues.append("Include 2–4 natural story/epic keywords (e.g., character name, epic name) in the body.")

    # 3. Hashtag Compliance — Strictly 3-5 Tags (20 pts)
    tags = _extract_hashtags(text)
    ht_count = len(tags)
    flagged = [t for t in tags if t.lower() in SPAM_HASHTAGS]
    if 3 <= ht_count <= 5 and not flagged:
        p_tags = 20
    elif ht_count > 5:
        p_tags = 6
        issues.append(f"Too many hashtags ({ht_count}). Instagram 2026 cap is strictly 3–5 targeted tags.")
    elif ht_count == 0:
        p_tags = 0
        issues.append("Add 3–5 targeted hashtags (including #PuranicTales).")
    else:
        p_tags = 10

    if flagged:
        p_tags = max(0, p_tags - len(flagged) * 5)
        issues.append(f"Remove generic spam hashtags: {', '.join(flagged)}.")

    # 4. Engagement CTA (15 pts)
    cta_hits = sum(1 for w in CTA_WORDS if w in low)
    p_cta = 15 if cta_hits >= 2 else (10 if cta_hits == 1 else 0)
    if cta_hits == 0:
        issues.append("Add a clear Share, Comment, Save, or Follow CTA.")

    # 5. Readability & Structure (15 pts)
    has_breaks = "\n" in text
    has_non_roman = bool(re.search(r"[\u0900-\u097F\u0600-\u06FF]", text))
    length_ok = 140 <= len(text) <= 750
    p_read = (6 if has_breaks else 2) + (5 if not has_non_roman else 0) + (4 if length_ok else 1)
    if not has_breaks:
        issues.append("Break caption into short scannable lines/paragraphs.")
    if has_non_roman:
        issues.append("Non-Roman (Devanagari/Urdu) characters detected; keep Roman Hinglish.")

    total = max(0, min(100, int(round(p_hook + p_body + p_tags + p_cta + p_read))))
    if total >= 85:
        grade = "SEO STRONG (85+)"
    elif total >= 70:
        grade = "GOOD (70–84)"
    else:
        grade = "NEEDS OPTIMIZATION (<70)"

    return {
        "score": total,
        "grade": grade,
        "hashtag_count": ht_count,
        "flagged_hashtags": flagged,
        "keyword_in_first_125": keyword_in_first_125,
        "breakdown": {
            "First-125-Char Hook & Keyword": f"{p_hook}/30",
            "Body Keyword Relevance": f"{p_body}/20",
            "Hashtag Compliance (3–5)": f"{p_tags}/20 ({ht_count} tags)",
            "Engagement CTA": f"{p_cta}/15",
            "Readability & Structure": f"{p_read}/15",
        },
        "issues": issues,
    }


def _extract_entities(topic: str, story_text: str) -> list[str]:
    """Extract capitalized/key mythology entities from topic + story_text."""
    combined = f"{topic} {story_text[:300]}"
    ignore = {"Sirf", "Par", "Lekin", "Kya", "Aap", "Aur", "Jab", "Tabhi", "Ek", "Ye", "Is", "Ki", "Ka"}
    candidates = re.findall(r"\b[A-Z][a-zA-Z]{2,}\b", combined)
    entities: list[str] = []
    for c in candidates:
        if c not in ignore and c not in entities:
            entities.append(c)
    return entities[:4]


def generate_seo_caption(
    story_text: str,
    topic: str = "",
    epic: str = "Indian Mythology",
    primary_keyword: str = "",
    cta_style: str = "Comment + Share",
) -> dict[str, Any]:
    """Generate a high-scoring (85+) Roman Hinglish caption with exactly 5 targeted hashtags."""
    entities = _extract_entities(topic, story_text)
    pk = primary_keyword.strip() or topic.strip() or (entities[0] if entities else "Puranic Katha")

    # Line 1: Hook + Primary Keyword inside 125 chars
    first_line_raw = (story_text or "").strip().splitlines()[0] if (story_text or "").strip() else ""
    if pk.lower() in first_line_raw.lower() and len(first_line_raw) <= 120:
        line1 = first_line_raw
    else:
        line1 = f"{pk} ka wo asal rahasya jo zyadatar log nahi jaante—kya aapne ye katha suni hai?"
    if len(line1) > 125:
        line1 = line1[:122].rstrip() + "..."

    # Short 2-3 line Story Context
    context = (
        f"{epic} ke is adhyay mein {pk} ki kahani humein ek gehra sabak deti hai.\n"
        f"Bina shor kiye, sach aur tyag ki taqat ne poori katha ka rukh badal diya."
    )

    # CTA Line
    if cta_style == "Save for Later":
        cta_line = "Is katha ko Save zaroor karein taaki ye Puranic gyan hamesha yaad rahe! 📌"
    elif cta_style == "Follow + Comment":
        cta_line = "Apna favorite moment Comment mein likho aur @puranic._tales ko Follow karo! 👇🔥"
    else:
        cta_line = "Ye kahani kisi apne ke saath Share karo—aur Comment mein apni raay batao! 👇"

    # Exactly 5 Targeted Hashtags
    tag_list = ["#PuranicTales"]
    for ent in entities:
        t = _slug_tag(ent)
        if t and t.lower() not in {x.lower() for x in tag_list} and t.lower() not in SPAM_HASHTAGS:
            tag_list.append(t)
        if len(tag_list) >= 3:
            break
    if len(tag_list) < 3:
        pk_tag = _slug_tag(pk)
        if pk_tag and pk_tag.lower() not in {x.lower() for x in tag_list}:
            tag_list.append(pk_tag)

    epic_tag = _slug_tag(epic) or "#IndianMythology"
    if epic_tag.lower() not in {x.lower() for x in tag_list}:
        tag_list.append(epic_tag)

    for fallback_tag in ("#HinduStories", "#MythologyReels", "#SanatanDharma", "#IndianHistory"):
        if len(tag_list) >= 5:
            break
        if fallback_tag.lower() not in {x.lower() for x in tag_list}:
            tag_list.append(fallback_tag)

    hashtags = tag_list[:5]
    caption = f"{line1}\n\n{context}\n\n{cta_line}\n\n{' '.join(hashtags)}"
    alt_text = f"{pk} {epic} story explained in Hinglish — @puranic._tales"

    score_result = score_caption(caption, primary_keyword=pk, secondary_keywords=entities + [epic])
    return {
        "caption": caption,
        "alt_text": alt_text,
        "score_result": score_result,
        "primary_keyword": pk,
        "hashtags": hashtags,
    }
