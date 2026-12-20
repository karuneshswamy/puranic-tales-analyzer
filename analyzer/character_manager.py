"""100% local, zero-API-key automatic unknown-character builder & saver for data/characters.json."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
CHARACTERS_PATH = BASE_DIR / "data" / "characters.json"

STOPWORDS = {
    "kehte", "jab", "tab", "lekin", "par", "unka", "unhone", "isliye", "pauranik",
    "katha", "bhagwan", "rishi", "devta", "asur", "swarg", "dharti", "yuddh",
    "antim", "sanskar", "daanveer", "har", "mahadev", "video", "story", "title",
    "sirf", "kya", "aap", "aur", "ek", "ye", "is", "ki", "ka", "ko", "mein",
    "ne", "se", "hi", "bhi", "toh", "phir", "uske", "baad", "agar", "nahi",
    "tabhi", "kyunki", "magar", "dosto", "namaste", "mahabharata", "ramayana",
    "puranas", "upanishads", "indian", "mythology", "puranic", "tales",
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
    """Infer an Atmospheric 2D Editorial Shadow-Puppet visual_spec from context."""
    low = context_text.lower()
    if any(k in low for k in ("rishi", "muni", "sage", "guru", "acharya")):
        return (
            f"Serene elder sage silhouette ({name}), sculpted symmetrical weathered face, "
            "calm narrow glowing ivory-amber almond eyes, layered geometric silver-streaked beard and tall banded jata. "
            "Matte muted-ochre and off-white robes, minimal rudraksha mala, sleek matte-tinted pin joints, "
            "holding glowing-rimmed brass kamandalu anchored to palm with soft sacred-geometry aura."
        )
    if any(k in low for k in ("devi", "mata", "rani", "princess", "queen", "goddess")):
        return (
            f"Graceful editorial silhouette ({name}), sculpted symmetrical face, "
            "calm narrow glowing-ivory almond eyes, layered dark geometric hair with refined gold pin accents. "
            "Matte muted-ivory and crimson-gold silk saree with delicate border, subtle matte-tinted pin joints, "
            "tall stoic posture with soft pale-gold rim light against deep slate mist."
        )
    if any(k in low for k in ("asura", "rakshasa", "danava", "demon")):
        return (
            f"Towering imposing asura silhouette ({name}), sculpted dark storm-charcoal geometric face, "
            "blazing crimson-amber narrow eyes, jagged layered bronze-obsidian crown. "
            "Heavy matte slate-and-crimson angular armor, subtle blended pin joints, "
            "billowing dark smoky aura rising behind shoulders."
        )
    if any(k in low for k in ("balak", "child", "boy", "young")):
        return (
            f"Fearless young Vedic silhouette ({name}), clean symmetrical tapered face, "
            "unwavering glowing ivory-amber almond eyes, neat dark geometric hair with thin gold tilak. "
            "Matte muted-saffron and ivory cotton dhoti, delicate matte pin joints, "
            "standing upright inside soft pale-gold volumetric glow."
        )
    # Default: Heroic Warrior / Royal / Deity
    return (
        f"Tall heroic editorial silhouette ({name}), sculpted symmetrical geometric face with clean tapered jawline, "
        "piercing narrow glowing ivory-gold almond eyes, layered dark hair with refined bronze-gold geometric crown. "
        "Matte muted-silk and antique-gold armor/dhoti, subtle matte-tinted circular pin joints, "
        "glowing flat-lit weapon anchored cleanly to palm pivot with rotating thin sacred-geometry halo."
    )


def auto_register_missing_characters(
    story_text: str,
    epic: str = "Indian Mythology",
) -> list[dict[str, Any]]:
    """Detect unknown capitalized characters in story_text, generate Editorial 2D specs, and save."""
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

    candidates = re.findall(r"\b[A-Z][a-zA-Z]{2,}\b", story_text)
    seen_new: set[str] = set()
    newly_added: list[dict[str, Any]] = []

    for cand in candidates:
        low = cand.lower()
        if low in STOPWORDS or low in known_terms or low in seen_new:
            continue
        seen_new.add(low)
        spec = _infer_editorial_spec(cand, story_text)
        entry = {
            "name": cand,
            "aliases": [low],
            "series": epic or "Indian Mythology",
            "visual_spec": spec,
            "hand_notes": DEFAULT_HAND_NOTES,
            "image_ref": "",
        }
        existing.append(entry)
        newly_added.append(entry)

    if newly_added:
        save_characters_live(existing)

    return newly_added
