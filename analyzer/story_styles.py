"""6 flagship Human-Psychology storytelling styles + non-repeating rotation for @puranic._tales."""

from __future__ import annotations

import random
from typing import Any

_RNG = random.SystemRandom()

STORY_STYLES: list[dict[str, str]] = [
    {
        "id": "two_am_therapy",
        "name": "🧠 2 AM Therapy (Modern Pain → Ancient Mirror)",
        "hook_rule": "Open with a sharp, unspoken 11 PM modern human pain (blue-tick silence, bathroom tears, feeling left behind), hard-cut to the exact Puranic moment a deity/hero felt it too, and end with a quiet healing truth.",
        "tone": "intimate, healing, deeply understood",
    },
    {
        "id": "unsent_letter",
        "name": "🧠 Unsent Letter (Bhagwan Ki Personal Chitthi)",
        "hook_rule": "Write like a quiet 1-on-1 personal letter left by the deity for the viewer ('Dear beta… maine dekha tha jab…') — zero shouting, pure emotional intimacy that sparks 'Needed this' comments.",
        "tone": "tender, personal, comforting",
    },
    {
        "id": "forgotten_5_sec",
        "name": "🧠 The Forgotten 5 Seconds (Untold Detail)",
        "hook_rule": "Zoom into the ONE 5-second forgotten moment 99% of people missed inside a famous epic (e.g., Urmila's 14-year vigil, Sabari's quiet wait) to trigger curiosity + rewatch.",
        "tone": "revelatory, hushed, unforgettable",
    },
    {
        "id": "other_side_pov",
        "name": "🧠 The Other Side (Unsung / Villain POV)",
        "hook_rule": "Explore the raw grey human emotion of a side character or flawed figure — why they broke, what they silently feared — sparking thoughtful comments and debates.",
        "tone": "psychologically sharp, raw, reflective",
    },
    {
        "id": "psychology_of_gods",
        "name": "🧠 Psychology of Gods (Decoded Habit)",
        "hook_rule": "Decode a Puranic moment as crisp modern human psychology (e.g., Hanuman = imposter syndrome, Neelkanth = emotional boundaries, Krishna's flute = calm under chaos) with zero preachy textbook tone.",
        "tone": "smart, sharp, share-worthy",
    },
    {
        "id": "open_loop_question",
        "name": "🧠 Open-Loop Mirror Question (No Preaching)",
        "hook_rule": "Build tension around a hidden inner fear, then end WITHOUT lecturing — leave ONE piercing question that lingers in the viewer's mind for hours and compels a comment.",
        "tone": "haunting, honest, reflective",
    },
]

GODS_POV_ARCHETYPES: list[dict[str, str]] = [
    {
        "id": "silent_witness",
        "name": "The Silent Witness",
        "cue": "Main dekh raha hoon...",
        "rule": "Speak directly to the viewer's hidden private struggle (crying alone, silent responsibility, staying quiet) and affirm that the deity saw every moment.",
    },
    {
        "id": "why_i_delayed",
        "name": "Why I Delayed It",
        "cue": "Maine tumhe kyun roka...",
        "rule": "Reframe a closed door, delay, or lost relationship as divine protection leading toward something far greater.",
    },
    {
        "id": "unseen_shield",
        "name": "The Unseen Shield",
        "cue": "Jab tumhe laga tum akele ho...",
        "rule": "Reveal that the deity stood silently behind the viewer during their darkest, loneliest, or most frightening moment.",
    },
    {
        "id": "puranic_memory",
        "name": "Puranic Memory in First Person",
        "cue": "Uss din maine bhi...",
        "rule": "Recall ONE authentic Puranic moment in first person and mirror its exact lesson onto the viewer's life today.",
    },
    {
        "id": "mantra_whisper",
        "name": "Direct Mantra / Naam Whisper",
        "cue": "Jab mann bhari ho, bas yeh kehna...",
        "rule": "Comfort the viewer's exact daily emotion (barkat, overthinking, focus, sleep) and whisper 3 short names/mantras of the deity to hold onto.",
    },
]

STYLE_NAMES: list[str] = ["Auto-Rotate (No Repeat)"] + [s["name"] for s in STORY_STYLES]


def pick_story_style(
    selected_name: str = "Auto-Rotate (No Repeat)",
    used_ids: list[str] | None = None,
) -> dict[str, str]:
    """Return chosen style or rotate cleanly across all 14 styles without repeating."""
    if selected_name and selected_name != "Auto-Rotate (No Repeat)":
        for s in STORY_STYLES:
            if s["name"] == selected_name:
                return s
    used_set = set(used_ids or [])
    fresh = [s for s in STORY_STYLES if s["id"] not in used_set]
    return _RNG.choice(fresh if fresh else STORY_STYLES)
