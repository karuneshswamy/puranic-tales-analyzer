"""Offline Viral Story & Hook Generator for @puranic._tales."""

from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Any


DEFAULT_EXCLUDED_TOPICS = {
    "kumbhakarna",
    "3 sabse bhayanak astra",
    "shani dev & ravana",
    "jatayu",
    "narayani sena",
}


def load_stories_bank(bank_path: Path) -> list[dict[str, Any]]:
    """Load the local mythology story bank JSON."""
    if not bank_path.exists():
        return []
    with open(bank_path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_stories(
    bank: list[dict[str, Any]],
    count: int = 5,
    epic_filter: str = "All",
    format_filter: str = "All",
    exclude_already_posted: bool = True,
    hook_intensity: str = "Shock / Paradox",
) -> list[dict[str, Any]]:
    """Filter, randomly sample without repetition, and rank hooks by intensity."""
    filtered: list[dict[str, Any]] = []
    for item in bank:
        if epic_filter != "All" and item.get("epic") != epic_filter:
            continue
        if format_filter != "All" and item.get("format") != format_filter:
            continue
        if exclude_already_posted:
            tags = {t.lower() for t in item.get("avoid_overlap_tags", [])}
            title_l = item.get("title", "").lower()
            if any(ex in title_l or ex in tags for ex in DEFAULT_EXCLUDED_TOPICS):
                continue
        filtered.append(item)

    if not filtered:
        return []

    sample_size = min(count, len(filtered))
    chosen = random.sample(filtered, sample_size)

    # Rotate/select best hook based on requested intensity
    results: list[dict[str, Any]] = []
    for story in chosen:
        hooks = list(story.get("hook_options", []))
        if hooks:
            if hook_intensity == "Ranking / Curiosity" and len(hooks) > 1:
                best_hook = hooks[1]
            elif hook_intensity == "Emotional / Goosebumps" and len(hooks) > 2:
                best_hook = hooks[2]
            else:
                best_hook = hooks[0]
        else:
            best_hook = story.get("title", "")

        story_dict = {
            **story,
            "best_hook": best_hook,
        }
        story_dict["claude_master_prompt"] = build_claude_ready_master_prompt(story_dict, best_hook)
        results.append(story_dict)
    return results


def build_full_story_direction(story: dict[str, Any], best_hook: str) -> str:
    """Format the full story direction into a clean copyable block."""
    beats = story.get("direction_beats", {})
    beats_text = "\n".join(f"- **{ts}:** {desc}" for ts, desc in beats.items())
    return (
        f"Title: {story.get('title')}\n"
        f"Epic: {story.get('epic')} | Format: {story.get('format')} | Target Runtime: {story.get('target_runtime')}\n"
        f"Best Hook (0.0s): {best_hook}\n"
        f"Frame-1 Visual (0.0s): {story.get('frame_1_visual')}\n\n"
        f"Scene Beats:\n{beats_text}\n\n"
        f"Viral Trigger: {story.get('viral_trigger')}\n"
        f"Source: {story.get('source_reference')}"
    )


MASTER_PROMPT_PATH = Path(__file__).resolve().parent.parent / "data" / "master_prompt.txt"


def _load_master_prompt() -> str:
    if MASTER_PROMPT_PATH.exists():
        return MASTER_PROMPT_PATH.read_text(encoding="utf-8")
    return "USER INPUT\n\nSTORY SCRIPT:\n{story_script}\n\nADDITIONAL REFERENCES:\n{additional_references}"


def build_full_hinglish_script(story: dict[str, Any], chosen_hook: str) -> str:
    """Build a complete, dramatic ~85-130 word spoken Hinglish voiceover script."""
    clean_hook = re.sub(r"[*_`#>\[\]()]", "", chosen_hook).strip()
    if clean_hook and clean_hook[-1] not in ".!?":
        clean_hook += "?"

    epic = story.get("epic", "Puranas")
    beats = story.get("direction_beats", {})
    beat_values = [re.sub(r"\[[^\]]*\]|[*_`#>]", "", str(v)).strip() for v in beats.values()]

    # Build natural Hinglish narration paragraphs without meta notes or brackets
    b1 = beat_values[1] if len(beat_values) > 1 else ""
    b2 = beat_values[2] if len(beat_values) > 2 else ""
    b3 = beat_values[3] if len(beat_values) > 3 else ""

    parts = [
        clean_hook,
        f"Ye kahani {epic} ke sabse ansune aur powerful adhyayon mein se ek hai. {b1}",
        f"Jab baat aage badhi, toh kisi ne nahi socha tha ki aisa mod aayega. {b2}",
        f"Isi ek pal ne poori kahani ki disha hamesha ke liye badal di. {b3}",
        "Agar aapko ye Puranic katha pasand aayi, toh is video ko save zaroor karein aur comment mein apni raay likhein.",
    ]
    script = "\n\n".join(p.strip() for p in parts if p.strip())
    return re.sub(r"\s+\n", "\n", script).strip()


def build_claude_ready_master_prompt(story: dict[str, Any], chosen_hook: str) -> str:
    """Insert a generated story + full Hinglish script verbatim into data/master_prompt.txt."""
    beats = story.get("direction_beats", {})
    beats_text = "\n".join(f"- {ts}: {desc}" for ts, desc in beats.items())
    full_script = build_full_hinglish_script(story, chosen_hook)

    story_script = (
        f"Title: {story.get('title')}\n"
        f"Chosen Viral Hook (0.0s–3.0s): \"{chosen_hook}\"\n\n"
        f"{full_script}"
    )

    additional_references = (
        f"- **Epic & Format:** {story.get('epic')} | {story.get('format')}\n"
        f"- **Target Runtime:** {story.get('target_runtime')}\n"
        f"- **Scriptural Source:** {story.get('source_reference')}\n"
        f"- **Frame-1 (0.0s) Visual Direction:** {story.get('frame_1_visual')}\n"
        f"- **Timestamped Scene Direction Beats:**\n{beats_text}\n"
        f"- **Viral Trigger:** {story.get('viral_trigger')}"
    )

    master_template = _load_master_prompt()
    if "{story_script}" in master_template or "{additional_references}" in master_template:
        return master_template.format(
            story_script=story_script.strip(),
            additional_references=additional_references.strip(),
        ).strip()

    return (
        master_template
        .replace("[Paste complete Hinglish script]", story_script.strip())
        .replace("[Attach character designs, visual references or special requirements]", additional_references.strip())
        .strip()
    )


def build_claude_script_prompt(story: dict[str, Any], best_hook: str) -> str:
    """Alias for build_claude_ready_master_prompt."""
    return build_claude_ready_master_prompt(story, best_hook)


def build_elevenlabs_narration(story: dict[str, Any], chosen_hook: str) -> str:
    """Extract clean spoken Hinglish narration lines ready to paste into ElevenLabs."""
    lines: list[str] = []
    clean_hook = re.sub(r"[*_`#>\[\]()]", "", chosen_hook).strip()
    if clean_hook:
        lines.append(clean_hook)

    beats = story.get("direction_beats", {})
    for ts, desc in beats.items():
        if ts.startswith("0.0s"):
            continue
        # Strip bracketed notes, markdown symbols, and leading labels
        cleaned = re.sub(r"\[[^\]]*\]", "", str(desc))
        cleaned = re.sub(r"[*_`#>]", "", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if cleaned:
            lines.append(cleaned)

    return "\n\n".join(lines).strip()


def estimate_narration_stats(text: str) -> tuple[int, str]:
    """Return word count and estimated speaking time range at ~150 WPM."""
    words = [w for w in text.split() if w.strip()]
    wc = len(words)
    if wc == 0:
        return 0, "~0s"
    sec_low = max(1, int(round(wc / 2.8)))
    sec_high = max(sec_low + 2, int(round(wc / 2.2)))
    return wc, f"~{sec_low}–{sec_high}s"
