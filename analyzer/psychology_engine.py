"""Shared Human-Psychology Storytelling Engine for @puranic._tales."""

from __future__ import annotations

import random

_RNG = random.SystemRandom()

PSYCHOLOGY_TRIGGERS: list[dict[str, str]] = [
    {
        "id": "silent_burden",
        "name": "Silent Burden",
        "feeling": "carrying family/life pressure quietly while pretending everything is fine",
        "share_cue": "us ek apne ko bhejo jo bina bole sab sambhaal raha hai",
    },
    {
        "id": "comparison_delay",
        "name": "Feeling Left Behind",
        "feeling": "watching everyone else move ahead while your own efforts feel delayed",
        "share_cue": "use bhejo jo aaj apni raftaar se thak chuka hai",
    },
    {
        "id": "night_overthinking",
        "name": "2 AM Overthinking",
        "feeling": "replaying one conversation, regret, or fear late at night when the house is silent",
        "share_cue": "save karo aur raat ko jab dimag na ruke tab phir dekhna",
    },
    {
        "id": "imposter_doubt",
        "name": "Hidden Self-Doubt",
        "feeling": "feeling smaller than you really are after one rejection, taana, or failure",
        "share_cue": "apne us dost ko bhejo jo apni asli taqat bhool gaya hai",
    },
    {
        "id": "betrayal_letting_go",
        "name": "One-Sided Effort & Letting Go",
        "feeling": "giving your purest heart to people who stopped valuing your presence",
        "share_cue": "save karo taaki agli baar khud ko chhota na samjho",
    },
    {
        "id": "unseen_sacrifice",
        "name": "Unnoticed Sacrifice",
        "feeling": "doing the right thing quietly even when nobody claps or thanks you",
        "share_cue": "us insaan ko bhejo jiski mehnat kisi ne notice nahi ki",
    },
    {
        "id": "fear_of_wrong_turn",
        "name": "Fear of Closed Doors",
        "feeling": "heartbreak over an opportunity, exam, or dream that slipped away unexpectedly",
        "share_cue": "save karo — sahi waqt aane par iska matlab samajh aayega",
    },
    {
        "id": "quiet_strength",
        "name": "Calm Under Chaos",
        "feeling": "staying composed on the outside while a storm is breaking inside your chest",
        "share_cue": "save karo aur khud ko yaad dilao ki tumhare andar gehri shanti hai",
    },
]

PSYCHOLOGY_RULES_BLOCK = (
    "HUMAN PSYCHOLOGY ENGINE (MANDATORY — NEVER SOUND LIKE A TEXTBOOK):\n"
    "1. Validate a SECRET unspoken pain in 0–2s (something viewers feel at 11 PM but never admit out loud). "
    "BAN textbook intros ('Ek samay ki baat hai', 'Aaj hum jaanenge', 'Kya aapko pata hai', 'Namaskar').\n"
    "2. THE MIRROR TWIST: Make the VIEWER the main character — connect their real modern moment "
    "(seen-zone, rejection, silent tears, pressure, doubt) directly to a timeless Puranic moment where the deity/hero felt that exact human weight.\n"
    "3. OPEN CURIOSITY GAP: Do NOT spoil the resolution in line 1. Raise emotional stakes before the reveal.\n"
    "4. DIGNITY REFRAME (ZERO PREACHING): Never lecture. Reframe the viewer's pain as hidden strength, divine timing, or quiet grace.\n"
    "5. SCREENSHOT / OPEN-LOOP ENDING: Close with ONE quotable line worth saving/sending to 1 specific person OR an unforgettable question that lingers after the reel ends. "
    "BAN generic 'Aisi hi aur kahaniyon ke liye follow karein'."
)


def pick_psychology_trigger(used_ids: list[str] | None = None) -> dict[str, str]:
    """Return a fresh human-psychology emotional nerve without immediate repetition."""
    used = set(used_ids or [])
    fresh = [t for t in PSYCHOLOGY_TRIGGERS if t["id"] not in used]
    return _RNG.choice(fresh if fresh else PSYCHOLOGY_TRIGGERS)
