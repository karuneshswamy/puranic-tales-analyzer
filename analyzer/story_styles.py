"""14 scroll-stopping storytelling styles + non-repeating rotation for @puranic._tales."""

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
    {
        "id": "cold_open_action",
        "name": "🔥 Cold-Open Action Scene (100K)",
        "hook_rule": "Drop straight INSIDE a vivid, tense mid-action moment at 0.0s with ZERO intro or explanation (e.g., 'Arjun ne dhanush neeche rakh diya tha...').",
        "tone": "cinematic, breathless, gripping",
    },
    {
        "id": "modern_parallel",
        "name": "🔥 Modern Life → Puranic Parallel (100K)",
        "hook_rule": "Open with a 5s hyper-modern relatable moment (rejection email, unread message, breaking inside while smiling), then hard-cut to the exact Puranic parallel.",
        "tone": "relatable, sharp, transformative",
    },
    {
        "id": "one_mistake_warning",
        "name": "🔥 One Mistake Warning Hook (100K)",
        "hook_rule": "Warn the viewer about 1 subtle daily mistake in line 1 ('Yeh 1 galti roz mat karo...') and reveal the sacred remedy only at the climax.",
        "tone": "urgent, protective, crisp",
    },
    {
        "id": "reversed_ending",
        "name": "🔥 Reversed Ending / Flash-Forward (100K)",
        "hook_rule": "Reveal the shocking climax/ending first at 0.0s, then rewind ('Par hua kya tha?...') to force viewers through the middle.",
        "tone": "suspenseful, bold",
    },
    {
        "id": "two_line_dialogue",
        "name": "🔥 Two-Line Micro-Dialogue (100K)",
        "hook_rule": "Open with a sharp 2-line movie-trailer exchange between two contrasting voices right at 0.0s (no narration preamble).",
        "tone": "dramatic, intense",
    },
    {
        "id": "one_question_pov",
        "name": "🔥 If You Could Ask One Question (100K)",
        "hook_rule": "Pose an unforgettable thought experiment ('Agar Mahadev aaj tumhare saamne hote... toh pehla sawaal kya poochte?') that sparks instant comments.",
        "tone": "intimate, thought-provoking",
    },
    {
        "id": "paradox_question",
        "name": "Paradox / Forbidden Question",
        "hook_rule": "Open with a sharp contradiction people never questioned (e.g., why nectar came only after poison).",
        "tone": "intrigued, bold",
    },
    {
        "id": "midnight_whisper",
        "name": "Midnight Whisper (Intimate)",
        "hook_rule": "Speak softly like a 2 AM friend comforting a restless mind; short breathing pauses.",
        "tone": "calm, intimate, warm",
    },
    {
        "id": "countdown_321",
        "name": "Countdown 3 → 2 → 1 Reveal",
        "hook_rule": "Start with '3 chizein... aur #1 sabse shaktishali hai' and escalate intensity upward.",
        "tone": "brisk, escalating",
    },
    {
        "id": "hidden_secret",
        "name": "Secret You Were Never Told",
        "hook_rule": "Frame as a forgotten verse or lesser-known Puranic detail most people skip.",
        "tone": "mysterious, reverent",
    },
    {
        "id": "emotional_mirror",
        "name": "Emotional Mirror (You vs. Deity)",
        "hook_rule": "Name the viewer's exact daily feeling in line 1, then immediately answer it with the deity's lesson.",
        "tone": "empathetic, grounded",
    },
    {
        "id": "epic_scale",
        "name": "Epic Scale Comparison",
        "hook_rule": "Contrast something tiny/ordinary with the infinite cosmic scale of the divine.",
        "tone": "cinematic, awe-filled",
    },
    {
        "id": "silent_sacrifice",
        "name": "Silent Sacrifice / Unfair Twist",
        "hook_rule": "Open on an unfair moment or quiet sacrifice that makes viewers stop and feel empathy.",
        "tone": "emotional, firm",
    },
    {
        "id": "mid_dialogue",
        "name": "Mid-Dialogue Opener",
        "hook_rule": "Drop straight into a deity's or sage's direct spoken line at 0.0s with zero setup.",
        "tone": "dramatic, commanding",
    },
    {
        "id": "ten_second_ritual",
        "name": "10-Second Daily Ritual",
        "hook_rule": "Promise one tiny doable habit (before phone / before sleep) that shifts energy today.",
        "tone": "practical, encouraging",
    },
    {
        "id": "myth_buster",
        "name": "Why Most People Do It Wrong",
        "hook_rule": "Gently challenge a common misunderstanding in the first 3 words to open a curiosity gap.",
        "tone": "sharp, clear",
    },
    {
        "id": "deity_pov",
        "name": "First-Person Deity POV",
        "hook_rule": "Write as if the deity is speaking directly to 'tum' in calm, loving authority.",
        "tone": "divine, reassuring",
    },
    {
        "id": "symbol_decode",
        "name": "Riddle / Symbol Decode",
        "hook_rule": "Zoom into ONE sacred symbol (tilak, crescent, shankh, morpankh, diya) and decode its secret.",
        "tone": "curious, crisp",
    },
    {
        "id": "two_paths",
        "name": "Two Paths Contrast",
        "hook_rule": "Contrast the anxious modern habit against timeless Vedic calm in side-by-side beats.",
        "tone": "reflective, decisive",
    },
    {
        "id": "rapid_micro_cut",
        "name": "Rapid-Fire Micro-Cut (Loop)",
        "hook_rule": "Ultra-short 4–6 word punchy lines where the final line loops seamlessly back into Frame 0.",
        "tone": "fast, rhythmic",
    },
    {
        "id": "gods_pov_5",
        "name": "God's POV (5 Viral Archetypes — Gemini)",
        "hook_rule": (
            "Write strictly in loving, intimate FIRST-PERSON God's POV ('Main', 'Maine', 'Tum') rotating through "
            "5 viral archetypes: (1) The Silent Witness ('Main dekh raha hoon...'), "
            "(2) Why I Delayed It ('Maine tumhe kyun roka...'), "
            "(3) The Unseen Shield ('Jab tumhe laga tum akele ho...'), "
            "(4) Puranic Memory in First Person ('Uss din maine bhi...'), "
            "(5) Direct Mantra/Naam Whisper ('Jab mann bhari ho, bas yeh kehna...')."
        ),
        "tone": "intimate, deeply reassuring, divine authority",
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
