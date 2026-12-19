"""Offline Instagram SEO Caption, Tiered Hashtags, and Pinned Comment generator."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def load_hashtag_bank(hashtags_path: Path) -> dict[str, Any]:
    """Load editable tiered hashtag bank from hashtags.json."""
    if hashtags_path.exists():
        with open(hashtags_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "niche_brand": ["#puranictales", "#indianmythology", "#sanatandharma"],
        "discovery_reach": ["#mythologyfacts", "#hinduhistory", "#ancientindia", "#reelsindia"],
        "topic_map": {},
    }


def suggest_topic(filename: str, full_text: str) -> str:
    """Auto-suggest a clean main topic/character from filename or transcript."""
    stem = Path(filename).stem
    cleaned = re.sub(r"[_\-]+", " ", stem).strip()
    if cleaned and len(cleaned) >= 3 and not cleaned.lower().startswith("input"):
        return cleaned.title()

    words = [w.strip(".,!?;:\"'()[]") for w in full_text.split() if len(w) > 3]
    return " ".join(words[:4]).title() if words else "Indian Mythology"


def _slugify_tag(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]", "", text.lower())
    return f"#{slug}" if slug else ""


def _build_tiered_hashtags(
    topic: str,
    keywords: list[str],
    full_text: str,
    bank: dict[str, Any],
) -> dict[str, list[str]]:
    niche = list(bank.get("niche_brand", []))[:3]
    reach = list(bank.get("discovery_reach", []))[:4]
    topic_map: dict[str, list[str]] = bank.get("topic_map", {})

    topic_tags: list[str] = []
    combined_search = f"{topic} {' '.join(keywords)} {full_text}".lower()

    for key, mapped_tags in topic_map.items():
        if key in combined_search:
            for t in mapped_tags:
                if t not in topic_tags:
                    topic_tags.append(t)

    # Add dynamic tags from topic and user keywords
    for candidate in [topic, *keywords]:
        tag = _slugify_tag(candidate)
        if tag and len(tag) > 2 and tag not in topic_tags and tag not in niche and tag not in reach:
            topic_tags.append(tag)

    topic_tags = topic_tags[:4]
    if not topic_tags:
        topic_tags = ["#indianmythologyfacts", "#puranikatha", "#hinduism"]

    all_tags = niche + topic_tags + reach
    # Deduplicate preserving order, cap at 12
    seen: set[str] = set()
    final_tags: list[str] = []
    for t in all_tags:
        tl = t.lower()
        if tl not in seen:
            seen.add(tl)
            final_tags.append(t)
    final_tags = final_tags[:12]

    return {
        "niche_brand": niche,
        "topic_specific": topic_tags,
        "discovery_reach": reach,
        "all": final_tags,
    }


def generate_seo_package(
    topic: str,
    reel_style: str,
    keywords_csv: str,
    full_text: str,
    hook_text: str,
    hashtags_path: Path,
) -> dict[str, Any]:
    """Generate 3 Hinglish/English SEO captions, tiered hashtags, SEO checks, and pinned comment."""
    clean_topic = topic.strip() or "Indian Mythology"
    keywords = [k.strip() for k in keywords_csv.split(",") if k.strip()]
    kw_phrase = ", ".join(keywords[:3]) if keywords else clean_topic

    # Option 1: Curiosity / Hook-First (< 125 chars first line)
    if reel_style == "Curiosity/Ranking Listicle":
        line1_opt1 = f"{clean_topic} ka ye sach 99% log nahi jaante! 👀"
    elif reel_style == "Emotional/Lore Story":
        line1_opt1 = f"{clean_topic} ki ye katha aapki soch badal degi. 🙏"
    else:
        line1_opt1 = f"Did you know this hidden truth about {clean_topic}? 🤯"

    if len(line1_opt1) > 125:
        line1_opt1 = line1_opt1[:122].rstrip() + "..."

    caption_1 = (
        f"{line1_opt1}\n\n"
        f"Is reel mein humne {kw_phrase} ke baare mein authentic Puranic reference share kiya hai.\n"
        f"Comment mein batao — kya aapne pehle ye suna tha? 👇\n\n"
        f"Follow @puranic._tales for daily Indian mythology & untold lore."
    )

    # Option 2: Story / Value-Driven
    caption_2 = (
        f"{clean_topic}: The untold Puranic perspective. ✨\n\n"
        f"Scripture aur ancient texts mein {kw_phrase} ka zikr bahut gehra hai, "
        f"par aksar log sirf adhuri kahani jaante hain. Save this reel taaki aap ye fact bhool na jaayein! 📌\n\n"
        f"Share with someone jo Indian mythology pasand karta hai. 🚩"
    )

    # Option 3: Short & Punchy
    caption_3 = (
        f"{clean_topic} — fact ya myth? 👇\n"
        f"Apna opinion comments mein likho aur @puranic._tales ko follow karo! 🔥"
    )

    bank = load_hashtag_bank(hashtags_path)
    hashtags = _build_tiered_hashtags(clean_topic, keywords, full_text, bank)
    hashtag_str = " ".join(hashtags["all"])

    combined_caption = f"{caption_1}\n\n.\n.\n.\n{hashtag_str}"

    # SEO Checklist
    primary_kw = keywords[0].lower() if keywords else clean_topic.lower()
    in_first_line = primary_kw in line1_opt1.lower()
    in_transcript = primary_kw in full_text.lower() or clean_topic.lower() in full_text.lower()

    alt_text_suggestions = [
        f"{clean_topic} Indian mythology fact explained in Hindi",
        f"{kw_phrase} Puranic story @puranic._tales",
        f"Ancient Hindu scripture lore about {clean_topic}",
    ]

    pinned_comment = (
        f"Aapke hisaab se {clean_topic} ka sabse powerful moment kaunsa tha? "
        f"Neeche comment karo! 👇🔥"
    )

    return {
        "caption_1": caption_1,
        "caption_2": caption_2,
        "caption_3": caption_3,
        "hashtags": hashtags,
        "hashtag_str": hashtag_str,
        "combined_caption": combined_caption,
        "seo_checks": {
            "primary_kw": primary_kw,
            "in_first_line": in_first_line,
            "in_transcript": in_transcript,
        },
        "alt_text_suggestions": alt_text_suggestions,
        "pinned_comment": pinned_comment,
    }


def generate_story_seo_package(
    story: dict[str, Any],
    chosen_hook: str,
    hashtags_path: Path,
) -> dict[str, Any]:
    """Generate a ready-to-paste SEO caption, pinned comment, and 12-15 hashtags for a story card."""
    title = story.get("title", "Indian Mythology")
    epic = story.get("epic", "Puranas")
    tags = story.get("avoid_overlap_tags", [])
    kw_str = ", ".join(tags[:3]) if tags else epic

    seo_caption = (
        f"{chosen_hook}\n\n"
        f"{epic} ki is ansuni katha mein {title} ka asli rahasya chhupa hai. "
        f"Share with someone who loves {epic}! 🙏\n"
        f"Follow @puranic._tales"
    )

    pinned_comment = (
        f"Aapke hisaab se {title.split(':')[0]} ka sabse shocking moment kaunsa tha? "
        f"Neeche comment karo! 👇🔥"
    )

    bank = load_hashtag_bank(hashtags_path)
    tiered = _build_tiered_hashtags(title, tags, f"{title} {epic} {kw_str}", bank)
    extra_hinglish = ["#puranikatha", "#hindugods", "#sanatan", "#indianstorytelling"]
    combined_tags = list(tiered["all"])
    for t in extra_hinglish:
        if t not in combined_tags and len(combined_tags) < 15:
            combined_tags.append(t)

    return {
        "seo_caption": seo_caption,
        "pinned_comment": pinned_comment,
        "hashtags": " ".join(combined_tags[:15]),
    }
