"""6 flagship Human-Psychology storytelling styles + non-repeating rotation for @puranic._tales."""

from __future__ import annotations

import random
from typing import Any

_RNG = random.SystemRandom()

STORY_STYLES: list[dict[str, str]] = [
    {
        "id": "two_am_therapy",
        "name": "🧠 2 AM Therapy (Modern Pain → Ancient Mirror)",
        "hook_rule": "Open with ONE hyper-specific unspoken real-life feeling (NOT cliché phone/bathroom tropes), hard-cut to a fresh lesser-known Puranic parallel, and end with one quiet healing reframe.",
        "tone": "intimate, healing, deeply understood",
    },
    {
        "id": "unsent_letter",
        "name": "🧠 Unsent Letter (Bhagwan Ki Personal Chitthi)",
        "hook_rule": "Write like a quiet 1-on-1 personal message left by the deity for the viewer — warm, specific, grounded in the exact emotional nerve, avoiding generic phrases like 'Dear beta'.",
        "tone": "tender, personal, comforting",
    },
    {
        "id": "forgotten_5_sec",
        "name": "🧠 The Forgotten 5 Seconds (Untold Detail)",
        "hook_rule": "Zoom into a lesser-known 5-second overlooked moment inside an epic or Purana that 99% of viewers skipped, and reveal its deep human psychology.",
        "tone": "revelatory, hushed, unforgettable",
    },
    {
        "id": "other_side_pov",
        "name": "🧠 The Other Side (Unsung / Villain POV)",
        "hook_rule": "Step inside the mind of an overlooked side character or flawed figure from the Puranas — their quiet wound, fear, or hard choice — with zero cartoonish villain framing.",
        "tone": "psychologically sharp, raw, reflective",
    },
    {
        "id": "psychology_of_gods",
        "name": "🧠 Psychology of Gods (Decoded Habit)",
        "hook_rule": "Decode a fresh Puranic moment or divine symbol into crisp, surprising modern human psychology (boundaries, grief, ambition, restraint, forgiveness) without sounding preachy.",
        "tone": "smart, sharp, share-worthy",
    },
    {
        "id": "open_loop_question",
        "name": "🧠 Open-Loop Mirror Question (No Preaching)",
        "hook_rule": "Tell a tight, tense micro-moment from the Puranas and end WITHOUT lecturing — leave ONE piercing question that exposes a hidden truth in the viewer's own life.",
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
    """Return chosen style or rotate cleanly across all 6 Human-Psychology styles without repeating."""
    if selected_name and selected_name != "Auto-Rotate (No Repeat)":
        for s in STORY_STYLES:
            if s["name"] == selected_name:
                return s
    used_set = set(used_ids or [])
    fresh = [s for s in STORY_STYLES if s["id"] not in used_set]
    return _RNG.choice(fresh if fresh else STORY_STYLES)
