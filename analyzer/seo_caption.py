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
    """Generate 3 Roman Hinglish caption variants, score & auto-optimize to 95+."""
    entities = _extract_entities(topic, story_text)
    pk = primary_keyword.strip() or topic.strip() or (entities[0] if entities else "Puranic Katha")
    # Strip any stray Devanagari/Urdu
    pk = re.sub(r"[\u0900-\u097F\u0600-\u06FF]", "", pk).strip() or "Puranic Katha"

    # Build 3 distinct Line-1 hooks (all with pk inside first 80 chars + curiosity trigger)
    variants_l1 = [
        ("Myth-Bust Hook", f"Sirf katha nahi tha {pk}—asal sach aur rahasya kya aap jaante hain?"),
        ("Direct Curiosity Question", f"{pk} ka ye ansuna rahasya zyadatar log nahi jaante—kya aapne suna hai?"),
        ("Emotional Conflict", f"{pk} ne sabse bada tyag kiya, par iska asal sach kya tha?"),
    ]

    sec_ent = entities[1] if len(entities) > 1 else epic
    context = (
        f"{epic} ke is adhyay mein {pk} aur {sec_ent} ki kahani humein ek gehra sabak deti hai.\n"
        f"Bina shor kiye, sach aur tyag ki taqat ne poori katha ka rukh badal diya."
    )

    if cta_style == "Save for Later":
        cta_line = "Is katha ko Save zaroor karein aur Comment mein apni raay share karein! 📌"
    elif cta_style == "Follow + Comment":
        cta_line = "Apna favorite moment Comment mein likho, Share karo aur @puranic._tales ko Follow karo! 👇"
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

    for fallback_tag in ("#MythologyReels", "#HinduStories", "#SanatanDharma", "#IndianHistory"):
        if len(tag_list) >= 5:
            break
        if fallback_tag.lower() not in {x.lower() for x in tag_list}:
            tag_list.append(fallback_tag)

    hashtags = tag_list[:5]
    tag_str = " ".join(hashtags)

    all_candidates: list[dict[str, Any]] = []
    for v_name, l1 in variants_l1:
        cap = f"{l1}\n\n{context}\n\n{cta_line}\n\n{tag_str}"
        sr = score_caption(cap, primary_keyword=pk, secondary_keywords=entities + [epic, "katha", "mythology"])
        all_candidates.append({"variant": v_name, "caption": cap, "score": sr["score"], "score_result": sr})

    all_candidates.sort(key=lambda x: x["score"], reverse=True)
    winner = all_candidates[0]
    best_cap = winner["caption"]
    best_sr = winner["score_result"]

    # Auto-polish pass if < 95
    if best_sr["score"] < 95:
        if not best_sr["keyword_in_first_125"]:
            best_cap = f"{pk} ka ye rahasya—{best_cap}"
        if len(best_cap) < 220:
            best_cap = best_cap.replace(f"\n\n{tag_str}", f"\nYe {epic} ki sabse ansuni kahaniyon mein se ek hai.\n\n{tag_str}")
        best_sr = score_caption(best_cap, primary_keyword=pk, secondary_keywords=entities + [epic, "katha", "mythology"])

    alt_text = f"{pk} {epic} story explained in Hinglish — @puranic._tales"
    return {
        "caption": best_cap,
        "alt_text": alt_text,
        "score_result": best_sr,
        "primary_keyword": pk,
        "hashtags": hashtags,
        "all_candidates": all_candidates,
        "winning_variant": winner["variant"],
    }
