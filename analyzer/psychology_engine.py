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


def pick_multiple_triggers(count: int = 3, used_ids: list[str] | None = None) -> list[dict[str, str]]:
    """Return `count` distinct human-psychology emotional nerves."""
    used = set(used_ids or [])
    pool = [t for t in PSYCHOLOGY_TRIGGERS if t["id"] not in used]
    if len(pool) < count:
        pool = list(PSYCHOLOGY_TRIGGERS)
    return _RNG.sample(pool, min(count, len(pool)))


_HINGLISH_MARKERS = {
    "hai", "hain", "tha", "the", "thi", "ho", "hota", "hoti", "nahi", "nahin",
    "jab", "tab", "par", "aur", "mein", "se", "ka", "ki", "ke", "ko", "ne",
    "kya", "kyun", "kisko", "jise", "jo", "woh", "yeh", "tum", "tumhara",
    "tumhari", "tumhe", "apne", "apni", "apna", "khud", "sab", "sirf", "bas",
    "bhi", "toh", "kar", "karo", "raha", "rahi", "gaya", "gayi", "dil", "mann",
    "aaj", "raat", "waqt", "ghar", "log", "dost", "baat", "sach",
}

_ENGLISH_STOPWORDS = {
    "the", "and", "that", "have", "with", "this", "from", "they", "would",
    "there", "their", "what", "about", "which", "when", "make", "could",
    "just", "into", "your", "been", "because", "through", "before", "after",
    "while", "never", "always", "every", "someone", "everyone", "nothing",
}


def compute_hinglish_ratio(text: str) -> float:
    """Return 0.0-1.0 confidence that text is natural Roman Hinglish (not pure English)."""
    words = [w.strip(".,!?;:'\"()[]…—-") for w in (text or "").lower().split()]
    words = [w for w in words if w.isalpha()]
    if not words:
        return 0.0
    hi_hits = sum(1 for w in words if w in _HINGLISH_MARKERS)
    en_hits = sum(1 for w in words if w in _ENGLISH_STOPWORDS)
    total = hi_hits + en_hits
    if total == 0:
        return 0.5
    return hi_hits / total


def score_human_psychology(script: str, style_name: str = "") -> dict[str, object]:
    """Score a story 0-100 across 6 human-psychology & Roman Hinglish retention dimensions."""
    txt = (script or "").strip()
    low = txt.lower()
    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
    first_line = lines[0] if lines else ""
    first_low = first_line.lower()
    first_words = len(first_line.split())
    total_words = len(txt.split())

    # 1. Unspoken Pain & Emotional Nerve Resonance (0-24)
    pain_hits = sum(
        1
        for kw in (
            "khamoshi", "thak", "chup", "bojh", "darr", "dar", "bharosa", "akela",
            "akelapan", "galti", "maaf", "intezar", "intezaar", "waqt", "raftaar",
            "haar", "sapne", "parivar", "maa-baap", "pita", "dost", "chinta",
            "gussa", "pachtawa", "nazar", "peeche", "toot", "shikayat", "mehnat",
            "kismat", "sabr", "sabar", "bheed", "dard", "aansu", "zimmedari",
            "rishta", "rishte", "sukoon", "shanti", "akeli", "kamzor", "shakti",
        )
        if kw in low
    )
    pain_score = min(24, 6 + pain_hits * 4)

    # 2. Curiosity Gap / Pattern-Break Opener (0-18)
    bad_starts = ("ek samay", "aaj hum", "kya aapko pata", "namaskar", "hello", "dosto")
    if any(first_low.startswith(b) for b in bad_starts):
        hook_score = 3
    else:
        hook_score = 12 if 3 <= first_words <= 13 else 8
        if any(ch in first_line for ch in ("?", "...", "—", ":")):
            hook_score += 4
        if len(first_line) <= 78:
            hook_score += 2
    hook_score = min(18, hook_score)

    # 3. Mirror Connection & Emotional Contrast (0-20)
    intimacy_hits = sum(
        1 for kw in ("tum", "tumhare", "tumhari", "tumhe", "aap", "apne", "khud", "dil", "mann", "ghar")
        if kw in low
    )
    contrast_hits = sum(
        1 for kw in ("par ", "lekin", "magar", "phir bhi", "asli", "sach ", "sirf", "nahi —", "nahi,")
        if kw in low
    )
    mirror_score = min(20, 4 + intimacy_hits * 2 + contrast_hits * 3)

    # 4. Pacing & Zero-Cliché Hygiene (0-18)
    cliches = ("bathroom", "blue-tick", "blue tick", "seen-zone", "dear beta", "aisi hi aur kahaniyon")
    cliche_count = sum(1 for c in cliches if c in low)
    pacing_bonus = 6 if 48 <= total_words <= 105 else (3 if 35 <= total_words <= 130 else 0)
    hygiene_score = max(0, 12 + pacing_bonus - cliche_count * 6)

    # 5. Share / Open-Loop Ending (0-20)
    tail = " ".join(lines[-2:]).lower() if lines else ""
    ending_score = 3
    if any(k in tail for k in ("bhejo", "share")):
        ending_score += 7
    if "save" in tail:
        ending_score += 5
    if any(k in tail for k in ("?", "socho", "pucho", "comment")):
        ending_score += 5
    ending_score = min(20, ending_score)

    raw_total = pain_score + hook_score + mirror_score + hygiene_score + ending_score

    # Strict Roman Hinglish penalty (prevents pure English scripts from ranking #1!)
    hi_ratio = compute_hinglish_ratio(txt)
    if hi_ratio < 0.35:
        lang_penalty = 30
    elif hi_ratio < 0.55:
        lang_penalty = 14
    else:
        lang_penalty = 0

    total = max(0, min(100, raw_total - lang_penalty))
    if total >= 84:
        tier = "ELITE 100K+"
    elif total >= 70:
        tier = "STRONG"
    elif total >= 55:
        tier = "GOOD"
    else:
        tier = "WEAK"

    breakdown = {
        "pain": pain_score,
        "hook": hook_score,
        "mirror": mirror_score,
        "hygiene": hygiene_score,
        "ending": ending_score,
    }
    top_dim = max(breakdown, key=breakdown.get)
    reason_map = {
        "pain": "Deep unspoken emotional nerve",
        "hook": "Sharp zero-intro curiosity opener",
        "mirror": "Strong personal mirror & twist",
        "hygiene": "Crisp 30s pacing & cliché-free",
        "ending": "High DM-share & open-loop ending",
    }
    best_reason = "Pure English detected — lower rank" if lang_penalty >= 30 else reason_map[top_dim]
    return {
        "score": total,
        "tier": tier,
        "hinglish_ratio": round(hi_ratio, 2),
        "breakdown": breakdown,
        "best_reason": best_reason,
    }
