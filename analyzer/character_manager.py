"""100% local, zero-API-key 3-Layer Character Detection & Human-in-the-Loop Gate."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
CHARACTERS_PATH = BASE_DIR / "data" / "characters.json"

NON_CHARACTER_WORDS = {
    "jisse", "woh", "wo", "yeh", "ye", "uska", "uski", "uske", "unka", "unki", "unke",
    "kayi", "kai", "aisa", "aisi", "aise", "door", "baar", "pitaji", "mataji", "chacha",
    "bhai", "beta", "putra", "pita", "mata", "teer", "dhanush", "gada", "trishul",
    "chakra", "vajra", "yuddh", "yuddhbhoomi", "yoddha", "rajkumar", "maharaj",
    "devraj", "sena", "lanka", "ayodhya", "swarg", "dharti", "patal", "jungle",
    "vanvaas", "dwaar", "raat", "din", "pal", "ek", "ab", "toh", "phir", "tab",
    "jab", "par", "lekin", "aur", "sirf", "kabhi", "aaj", "bhi", "niyati",
    "pauranik", "katha", "video", "story", "title", "har", "mahadev", "bhagwan",
    "rishi", "muni", "devta", "asur", "rakshasa", "kehte", "unhone", "isliye",
    "kya", "aap", "is", "ki", "ka", "ko", "mein", "ne", "se", "hi", "agar",
    "nahi", "tabhi", "kyunki", "magar", "dosto", "namaste", "mahabharata",
    "ramayana", "puranas", "upanishads", "indian", "mythology", "puranic", "tales",
    "rani", "raja", "devi", "mata", "shri",
}

DEFAULT_HAND_NOTES = (
    "Accurate 5-finger geometry, clear thumb placement, natural wrist/elbow pivot, "
    "consistent prop grip, no floating hands or clipping."
)


def load_characters_live() -> list[dict[str, Any]]:
    """Load characters live from data/characters.json without caching."""
    if not CHARACTERS_PATH.exists():
        CHARACTERS_PATH.write_text("[]", encoding="utf-8")
        return []
    try:
        return json.loads(CHARACTERS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_characters_live(characters: list[dict[str, Any]]) -> None:
    """Safely persist characters list to data/characters.json."""
    CHARACTERS_PATH.write_text(
        json.dumps(characters, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _infer_editorial_spec(name: str, context_text: str) -> str:
    """Infer an Atmospheric 2D Editorial Graphic-Novel visual_spec from context."""
    low = context_text.lower()
    if any(k in low for k in ("rishi", "muni", "sage", "guru", "acharya")):
        return (
            f"Serene elder sage ({name}), softly tapered symmetrical face with subtle two-tone shading, "
            "crisp almond-shaped white sclera with crisp, narrow half-lidded almond-shaped white sclera with the upper lash-line covering the top 20-25% of the dark iris (or calm closed curved eye lines in meditation), "
            "relaxed eyebrows, horizontal white tripundra tilak, layered geometric silver-streaked beard, visible ears with rudraksha kundal. "
            "Heroic full-bodied anatomy in matte muted-ochre robes, hidden/color-matched pin joints (no visible white rings), holding brass kamandalu anchored to palm."
        )
    if any(k in low for k in ("devi", "mata", "rani", "princess", "queen", "goddess")):
        return (
            f"Graceful editorial silhouette ({name}), softly tapered symmetrical face with subtle two-tone shading, "
            "crisp, narrow half-lidded almond-shaped white sclera with the upper lash-line covering the top 20-25% of the dark iris, defined upper lash-lines, soft arched eyebrows, "
            "minimalist forehead bindi/tilak, visible ears with gold kundal earrings, layered dark shoulder-framing hair. "
            "Heroic full-bodied anatomy in matte muted-ivory and crimson-gold silk saree, hidden/color-matched pin joints (no visible white rings)."
        )
    if any(k in low for k in ("asura", "rakshasa", "danava", "demon")):
        return (
            f"Towering imposing asura silhouette ({name}), sculpted dark storm-charcoal geometric face, "
            "blazing crimson-amber narrow eyes, V-angled furrowed brows, jagged layered bronze-obsidian crown. "
            "Heavy matte slate-and-crimson angular armor, subtle blended pin joints, billowing dark smoky aura."
        )
    if any(k in low for k in ("balak", "child", "boy", "young")):
        return (
            f"Fearless young Vedic silhouette ({name}), softly tapered symmetrical face with subtle two-tone shading, "
            "crisp, narrow half-lidded almond-shaped white sclera with the upper lash-line covering the top 20-25% of the dark iris, determined eyebrows, thin gold tilak, visible ears with small gold kundal. "
            "Matte muted-saffron and ivory cotton dhoti, hidden/color-matched pin joints (no visible white rings), grounded upright posture."
        )
    return (
        f"Heroic full-bodied editorial warrior/deity ({name}), broad rounded shoulders, tapered athletic torso, "
        "softly tapered symmetrical face with subtle two-tone shading, crisp, narrow half-lidded almond-shaped white sclera with the upper lash-line covering the top 20-25% of the dark iris, "
        "emotion-matched eyebrows, authentic forehead tilak, visible ears with gold kundal earrings, shoulder-framing dark hair with bronze-gold crown. "
        "Matte muted-silk and antique-gold armor/dhoti, hidden/color-matched pin joints (no visible white rings), weapon anchored cleanly to palm pivot."
    )


def detect_known_characters(story_text: str) -> list[dict[str, Any]]:
    """Layer 1: Match ONLY via strict case-insensitive word-boundary regex against data/characters.json."""
    if not story_text:
        return []
    existing = load_characters_live()
    matched: list[dict[str, Any]] = []
    seen: set[str] = set()
    for c in existing:
        name = (c.get("name") or "").strip()
        if not name or name.lower() in seen:
            continue
        terms = [name] + [a.strip() for a in c.get("aliases", []) if a and a.strip()]
        if any(re.search(rf"\b{re.escape(t)}\b", story_text, re.IGNORECASE) for t in terms):
            seen.add(name.lower())
            matched.append(c)
    return matched


def find_pending_new_characters(
    story_text: str,
    epic: str = "Indian Mythology",
) -> list[dict[str, Any]]:
    """Layer 2 & 3: Mid-sentence proper-noun extractor; returns pending candidates without saving."""
    if not story_text or not story_text.strip():
        return []

    existing = load_characters_live()
    known_terms: set[str] = set()
    for c in existing:
        if c.get("name"):
            known_terms.add(c["name"].strip().lower())
        for a in c.get("aliases", []):
            if a:
                known_terms.add(a.strip().lower())

    # Require mid-sentence: preceded by whitespace/comma, NOT sentence-start punctuation
    pattern = re.compile(r"(?<![.!?:;\"'—\n\r])(?<=\s)([A-Z][a-zA-Z]{2,})\b")
    seen_new: set[str] = set()
    pending: list[dict[str, Any]] = []

    for m in pattern.finditer(story_text):
        cand = m.group(1)
        low = cand.lower()
        if low in NON_CHARACTER_WORDS or low in known_terms or low in seen_new:
            continue
        seen_new.add(low)
        pending.append(
            {
                "name": cand,
                "aliases": [low],
                "series": epic or "Indian Mythology",
                "visual_spec": _infer_editorial_spec(cand, story_text),
                "hand_notes": DEFAULT_HAND_NOTES,
                "image_ref": "",
            }
        )
    return pending


def save_approved_characters(approved_entries: list[dict[str, Any]]) -> int:
    """Persist human-approved character entries to data/characters.json."""
    if not approved_entries:
        return 0
    existing = load_characters_live()
    existing_names = {c.get("name", "").lower() for c in existing}
    added = 0
    for entry in approved_entries:
        if entry.get("name", "").lower() not in existing_names:
            existing.append(entry)
            existing_names.add(entry.get("name", "").lower())
            added += 1
    if added > 0:
        save_characters_live(existing)
    return added
