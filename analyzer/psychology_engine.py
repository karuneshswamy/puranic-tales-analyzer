"""Shared Human-Psychology Storytelling Engine for @puranic._tales (Anti-Cliché Variety)."""

from __future__ import annotations

import random

_RNG = random.SystemRandom()

# 18 distinct unspoken human emotional nerves (rotated so no two reels feel the same)
PSYCHOLOGY_TRIGGERS: list[dict[str, str]] = [
    {
        "id": "silent_burden",
        "name": "Silent Family Burden",
        "feeling": "carrying everyone else's expectations and expenses quietly while hiding your own exhaustion",
        "share_cue": "us ek apne ko bhejo jo bina bole poora ghar sambhaal raha hai",
    },
    {
        "id": "comparison_delay",
        "name": "Watching Peers Race Ahead",
        "feeling": "seeing people younger than you hit milestones while your own timing feels painfully stuck",
        "share_cue": "use bhejo jo aaj doosron ki raftaar dekh kar haar raha hai",
    },
    {
        "id": "aging_parents",
        "name": "Guilt Around Aging Parents",
        "feeling": "noticing your parents' hair turning grey faster than your career is taking off",
        "share_cue": "save karo aur aaj apne maa-baap ki ek chup baat zaroor sunna",
    },
    {
        "id": "outgrown_friends",
        "name": "Outgrowing Old Friends",
        "feeling": "realizing people you once trusted completely no longer feel safe to open up to",
        "share_cue": "save karo — har insaan poori yatra ke liye nahi hota",
    },
    {
        "id": "guilt_of_resting",
        "name": "Guilt of Taking a Break",
        "feeling": "feeling guilty the moment you sit still, even when your body and mind are completely drained",
        "share_cue": "us dost ko bhejo jo khud ko kabhi aaraam ki ijaazat nahi deta",
    },
    {
        "id": "hidden_self_doubt",
        "name": "Quiet Self-Doubt After Failure",
        "feeling": "losing confidence in your own decisions after one harsh mistake, taunt, or failed attempt",
        "share_cue": "use bhejo jo ek haar ke baad khud par bharosa kho baitha hai",
    },
    {
        "id": "unspoken_apology",
        "name": "Words Left Unsaid",
        "feeling": "carrying regret over pride that stopped you from saying sorry before distance grew permanent",
        "share_cue": "us ek insaan ko bhejo jisse baat abhi bhi sudhar sakti hai",
    },
    {
        "id": "people_pleasing",
        "name": "Exhaustion of Pleasing Everyone",
        "feeling": "saying yes to everyone else's demands until you forget what your own soul actually wants",
        "share_cue": "save karo taaki agli baar 'na' kehne se dar na lage",
    },
    {
        "id": "money_anxiety",
        "name": "Quiet Financial Pressure",
        "feeling": "lying awake doing silent mental math about rent, savings, and tomorrow's security",
        "share_cue": "us insaan ko bhejo jo chup-chaap aarthik chinta se lad raha hai",
    },
    {
        "id": "starting_over",
        "name": "Fear of Starting From Zero",
        "feeling": "terrified to leave a wrong path because you already spent years walking it",
        "share_cue": "save karo — der se shuru karna, galat raaste par rukne se behtar hai",
    },
    {
        "id": "one_sided_loyalty",
        "name": "Unreturned Loyalty",
        "feeling": "showing up wholeheartedly for people who disappear the moment you need them",
        "share_cue": "use bhejo jiska saaf dil aksar logon ne halka samjha",
    },
    {
        "id": "unnoticed_effort",
        "name": "Invisible Hard Work",
        "feeling": "giving your 100% silently in rooms where nobody notices until something goes wrong",
        "share_cue": "us insaan ko bhejo jiski mehnat kisi ne notice nahi ki",
    },
    {
        "id": "fear_of_closed_doors",
        "name": "Heartbreak of a Closed Door",
        "feeling": "mourning an opportunity, relationship, or dream that collapsed right when you thought it was yours",
        "share_cue": "save karo — sahi waqt par band darwaze ka matlab samajh aata hai",
    },
    {
        "id": "angry_regret",
        "name": "Instant Anger, Long Regret",
        "feeling": "saying sharp words in five seconds of frustration and regretting them for days",
        "share_cue": "save karo aur agli baar bolne se pehle 3 second ruk jaana",
    },
    {
        "id": "loneliness_in_crowd",
        "name": "Lonely Inside a Busy House",
        "feeling": "surrounded by family, calls, and noise yet feeling deeply unseen inside",
        "share_cue": "use bhejo jiske chehre par hansi aur dil mein khamoshi hai",
    },
    {
        "id": "forgiving_self",
        "name": "Trouble Forgiving Yourself",
        "feeling": "forgiving everyone else easily while punishing yourself endlessly for past mistakes",
        "share_cue": "save karo — purani galti tumhara permanent pata nahi hai",
    },
    {
        "id": "waiting_for_sign",
        "name": "Waiting for One Clear Sign",
        "feeling": "feeling paralyzed between two hard choices with nobody wise enough to guide you",
        "share_cue": "save karo aur sahi faisle ka intezaar mat chhodna",
    },
    {
        "id": "calm_under_chaos",
        "name": "Staying Gentle in a Harsh World",
        "feeling": "struggling to keep your softness when life keeps teaching you to turn bitter",
        "share_cue": "use bhejo jo mushkil waqt mein bhi nek dil bana raha",
    },
]

# 10 distinct narrative openings so stories never sound structurally identical
OPENING_ANGLES: list[str] = [
    "Open with ONE sensory micro-moment (cold tea, fan noise, unread draft, temple bell echo) — ZERO cliché labels.",
    "Open mid-thought with a blunt 6-word confession the viewer secretly agrees with.",
    "Open with a surprising historical/Puranic contradiction nobody questions.",
    "Open directly with a single haunting line spoken by an overlooked character.",
    "Open by naming the exact age/phase of life where silent doubt hits hardest.",
    "Open with a contrast between what people *saw* on the outside vs. what happened inside.",
    "Open with a tiny everyday object (broken pot, old key, single grain, lamp wick) carrying huge meaning.",
    "Open with a raw question that exposes a comforting lie people tell themselves.",
    "Open on the exact second *after* a loss or failure, not before.",
    "Open with a quiet vow or unspoken promise from the Puranas mirrored onto today.",
]

BANNED_CLICHES = (
    "bathroom tears, blue-tick, seen-zone, 'Dear beta', 'Ek samay ki baat hai', "
    "'Aaj hum jaanenge', 'Kya aapko pata hai', 'Namaskar', 'Aisi hi aur kahaniyon ke liye follow karein', "
    "overused defaults like Arjun dropping Gandiva / Urmila's 14 years / Sabari's berries / Hanuman imposter syndrome "
    "unless the user explicitly asks for them."
)

PSYCHOLOGY_RULES_BLOCK = (
    "HUMAN PSYCHOLOGY ENGINE (MANDATORY — EVERY STORY MUST FEEL COMPLETELY DIFFERENT):\n"
    "1. UNSPOKEN TRUTH (0–2s): Name a specific, sharp human feeling — NOT a generic motivational slogan.\n"
    "2. ORIGINAL MIRROR: Connect today's exact real-life nerve to a FRESH, lesser-told Puranic episode, character, or dialogue.\n"
    "3. NO SPOILER HOOK: Build real curiosity before revealing the Puranic parallel or emotional turn.\n"
    "4. DIGNITY, ZERO LECTURE: Do NOT preach or give generic advice; give ONE crisp shift in perspective.\n"
    "5. LINGERING ENDING: Close with ONE quotable line worth saving/sending to 1 real person OR a sharp question that stays in mind.\n"
    f"STRICT ANTI-CLICHÉ BAN: NEVER use {BANNED_CLICHES}"
)


def pick_psychology_trigger(used_ids: list[str] | None = None) -> dict[str, str]:
    """Return a fresh human-psychology emotional nerve without immediate repetition."""
    used = set(used_ids or [])
    fresh = [t for t in PSYCHOLOGY_TRIGGERS if t["id"] not in used]
    return _RNG.choice(fresh if fresh else PSYCHOLOGY_TRIGGERS)


def pick_opening_angle() -> str:
    """Return a varied narrative opening lens so stories don't start the same way."""
    return _RNG.choice(OPENING_ANGLES)
