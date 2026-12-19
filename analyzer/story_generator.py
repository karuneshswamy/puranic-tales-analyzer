"""Offline Viral Story & Hook Generator for @puranic._tales."""

from __future__ import annotations

import json
import os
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

USED_STORIES_PATH = Path(__file__).resolve().parent.parent / "data" / "used_stories.json"
_SYS_RNG = random.SystemRandom()


def get_story_pool_stats(
    bank_path: Path,
    used_path: Path = USED_STORIES_PATH,
    epic_filter: str = "All",
    format_filter: str = "All",
    exclude_already_posted: bool = True,
) -> tuple[int, int]:
    """Return (used_count_in_pool, total_pool_count) for the current filters."""
    bank = load_stories_bank(bank_path)
    filtered_titles: set[str] = set()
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
        filtered_titles.add(item.get("title", ""))

    used_set = set(load_used_stories(used_path))
    return len(filtered_titles & used_set), len(filtered_titles)


def load_used_stories(used_path: Path = USED_STORIES_PATH) -> list[str]:
    """Load list of already-used story titles from data/used_stories.json."""
    if not used_path.exists():
        used_path.write_text("[]", encoding="utf-8")
        return []
    try:
        return json.loads(used_path.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_used_stories(titles: list[str], used_path: Path = USED_STORIES_PATH) -> None:
    """Persist list of used story titles to data/used_stories.json."""
    used_path.write_text(json.dumps(titles, indent=2, ensure_ascii=False), encoding="utf-8")


def reset_used_stories(used_path: Path = USED_STORIES_PATH) -> None:
    """Clear data/used_stories.json to start fresh."""
    save_used_stories([], used_path)


def get_next_unused_story(
    bank_path: Path,
    used_path: Path = USED_STORIES_PATH,
    epic_filter: str = "All",
    format_filter: str = "All",
    exclude_already_posted: bool = True,
    hook_intensity: str = "Shock / Paradox",
) -> tuple[dict[str, Any] | None, bool]:
    """Pick a random unused story, save it to used_stories.json, and auto-reset if exhausted."""
    bank = load_stories_bank(bank_path)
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
        return None, False

    used = load_used_stories(used_path)
    used_set = set(used)
    unused = [s for s in filtered if s.get("title") not in used_set]

    was_reset = False
    if not unused:
        # Exhausted all matching stories; reset history and reshuffle
        used = []
        unused = filtered
        was_reset = True

    chosen = _SYS_RNG.choice(unused)
    used.append(chosen.get("title", ""))
    save_used_stories(used, used_path)

    hooks = list(chosen.get("hook_options", []))
    if hooks:
        if hook_intensity == "Ranking / Curiosity" and len(hooks) > 1:
            best_hook = hooks[1]
        elif hook_intensity == "Emotional / Goosebumps" and len(hooks) > 2:
            best_hook = hooks[2]
        else:
            best_hook = hooks[0]
    else:
        best_hook = chosen.get("title", "")

    story_dict = {
        **chosen,
        "best_hook": best_hook,
    }
    story_dict["claude_master_prompt"] = build_claude_ready_master_prompt(story_dict, best_hook)
    return story_dict, was_reset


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


def _get_gemini_api_key() -> str | None:
    """Safely read GEMINI_API_KEY from environment or Streamlit secrets."""
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key.strip()
    try:
        import streamlit as st
        secret_key = st.secrets.get("GEMINI_API_KEY")
        if secret_key:
            return str(secret_key).strip()
    except Exception:
        pass
    return None


def generate_hinglish_story_with_gemini(
    title: str,
    epic: str,
    hook: str,
    beats: dict[str, Any],
    source: str,
) -> tuple[str, str]:
    """Generate an engaging spoken Hinglish script using Gemini, returning (text, source_badge)."""
    api_key = _get_gemini_api_key()
    if not api_key:
        return "", "Fallback template (reason: GEMINI_API_KEY not set)"

    beats_summary = "\n".join(f"- {k}: {v}" for k, v in beats.items())
    prompt = f"""Write a gripping, cinematic, emotionally engaging spoken Hinglish voiceover script (90-125 words, ~38-50s speaking time) for the Instagram mythology page @puranic._tales.

Story Title: {title}
Epic: {epic}
Scriptural Source: {source}
Required Opening Line (use this exact hook as the first line): {hook}

Story Beats & Facts:
{beats_summary}

Strict Rules:
- Open with the exact provided hook as the first line.
- Include the real scriptural facts, dramatic twist, and character moments from the beats/source.
- Strictly NO English outline notes, NO bullet numbers (1., 2., 3.), NO literal "CTA:" or "Hook:" labels, and NO generic filler sentences.
- End with a short, natural story-specific question + follow line (@puranic._tales).
- Output ONLY the spoken script text."""

    last_err = "unknown error"
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        for model_name in ("gemini-2.5-flash", "gemini-flash-latest"):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                text = (getattr(response, "text", None) or "").strip()
                if text:
                    return text, f"Generated by `{model_name}`"
            except Exception as e:
                last_err = str(e).splitlines()[0][:80]
                continue
        return "", f"Fallback template (reason: {last_err})"
    except Exception as e:
        return "", f"Fallback template (reason: {str(e).splitlines()[0][:80]})"


def generate_hinglish_story_with_meta(story: dict[str, Any], chosen_hook: str) -> tuple[str, str]:
    """Return (full_script, source_badge) for a story and chosen hook."""
    clean_hook = re.sub(r"[*_`#>\[\]()]", "", chosen_hook).strip()
    if clean_hook and clean_hook[-1] not in ".!?":
        clean_hook += "?"

    gemini_script, badge = generate_hinglish_story_with_gemini(
        title=story.get("title", ""),
        epic=story.get("epic", "Puranas"),
        hook=clean_hook,
        beats=story.get("direction_beats", {}),
        source=story.get("source_reference", ""),
    )
    if gemini_script:
        return gemini_script, badge

    raw_epic = story.get("epic", "Puranas")
    epic_spoken = "Vedic aur Puranic" if "mixed" in raw_epic.lower() or "vedic" in raw_epic.lower() else raw_epic
    title = re.sub(r"[:\-–].*$", "", story.get("title", "is katha")).strip()
    source = story.get("source_reference", "hamare prachin granthon")

    parts = [
        clean_hook,
        f"Aaj hum baat kar rahe hain {epic_spoken} itihaas ke ek aise ansune adhyay ki, jiske baare mein bahut kam log jaante hain.",
        f"{title} se judi ye ghatna sirf ek kahani nahi hai, balki ek aisa sabak hai jo aaj bhi har kisi ko sochne par majboor kar deta hai.",
        f"Jab paristithiyan bilkul vipreet thi aur har taraf andhera tha, tab ek aise faisle ne janm liya jisne poori katha ki disha hamesha ke liye badal di.",
        f"{source} mein iska zikr bahut hi gehrai se milta hai, par aksar log iske peeche ka asli rahasya bhool jaate hain.",
        "Agar aapko ye Puranic katha pasand aayi, toh is reel ko save zaroor karein, apne doston ke saath share karein, aur comment mein apni raay likhna na bhulein.",
    ]
    return "\n\n".join(parts).strip(), badge


def build_full_hinglish_script(story: dict[str, Any], chosen_hook: str) -> str:
    """Build a pure, natural ~90-125 word spoken Hinglish voiceover script."""
    script, _ = generate_hinglish_story_with_meta(story, chosen_hook)
    return script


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
