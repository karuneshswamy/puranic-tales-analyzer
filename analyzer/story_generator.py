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

HOOK_ARCHETYPES = [
    "Auto / Rotate",
    "Paradox / Love-Hate Twist",
    "Unfair Tragedy / Sacrifice",
    "Impossible Condition / Threat",
    "Hidden Sacrifice Reveal",
]

CTA_MODES = [
    "Part-2 Cliffhanger",
    "Emotional Share Trigger",
]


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


def _get_gemini_api_key(api_key_override: str | None = None) -> str | None:
    """Safely read GEMINI_API_KEY from override, .env/environment, or Streamlit secrets."""
    if api_key_override and api_key_override.strip():
        return api_key_override.strip()
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except Exception:
        pass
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


def _find_available_flash_model(client: Any) -> str | None:
    """Query client.models.list() for the first available flash/gemini model supporting generateContent."""
    try:
        models = list(client.models.list())
        flash_match = None
        gemini_match = None
        for m in models:
            name = getattr(m, "name", "") or ""
            actions = getattr(m, "supported_actions", None) or []
            if actions and "generateContent" not in actions:
                continue
            short_name = name.replace("models/", "")
            if "flash" in short_name.lower() and not flash_match:
                flash_match = short_name
            elif "gemini" in short_name.lower() and not gemini_match:
                gemini_match = short_name
        return flash_match or gemini_match
    except Exception:
        return None


def generate_hinglish_story_with_gemini(
    title: str,
    epic: str,
    hook: str,
    beats: dict[str, Any],
    source: str,
    hook_archetype: str = "Auto / Rotate",
    cta_mode: str = "Part-2 Cliffhanger",
) -> tuple[str, str]:
    """Generate a 5-beat viral Hinglish script using Gemini, returning (text, source_badge)."""
    api_key = _get_gemini_api_key()
    if not api_key:
        return "", "Fallback template (reason: GEMINI_API_KEY not set)"

    beats_summary = "\n".join(f"- {k}: {v}" for k, v in beats.items())
    cta_instruction = (
        'End with a Part-2 Cliffhanger Bridge teasing the next connected character/mystery (e.g., "Par ek janm abhi baaki tha—wo teesra janm kiska tha? Follow karo, agli katha wahi hai.").'
        if cta_mode == "Part-2 Cliffhanger"
        else 'End with an Emotional DM Share Trigger telling the viewer exactly who to send it to (e.g., "Ye kahani us ek insaan ko bhejo jo bina shor kiye sab kuch seh leta hai.").'
    )

    prompt = f"""Write a gripping, high-retention spoken Hinglish voiceover script (140-175 words, ~55-75s at 1.15x pacing) for @puranic._tales following this STRICT 5-Beat Viral Formula:

Story Title: {title}
Epic: {epic}
Scriptural Source: {source}
Hook Archetype: {hook_archetype}
Seed Hook: {hook}

Story Beats & Facts:
{beats_summary}

STRICT 5-BEAT STRUCTURE:
1. Beat 1 — Statement / Paradox Hook (0.0-3.0s, max 16 words): Bold statement or paradox. NO slow questions or intros ("Aaj hum baat karenge", "Kya aapko pata hai", "3 secrets of", "Namaskar" are BANNED).
2. Beat 2 — Immediate Conflict (3-18s): Drop straight into the crisis with max 2 named characters. Zero long family trees or slow backstory dumps.
3. Beat 3 — Impossible Rule / Escalation (18-42s): State the exact curse, boon, or constraint. Keep every sentence short (8-14 words) and punchy.
4. Beat 4 — Emotional / Divine Payoff (42-60s): Deliver the twist or resolution in 2 crisp high-contrast lines.
5. Beat 5 — Share or Cliffhanger CTA (60-75s): {cta_instruction}
   Strictly BAN generic endings like "Aisi hi aur rochak kahaniyon ke liye follow karein", "Like and subscribe", or "Follow for more".

Output ONLY the pure spoken Hinglish script text (no labels, no Beat numbers, no brackets)."""

    last_err = "unknown error"
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        candidates = ["gemini-3.8-flash", "gemini-2.5-flash"]
        for model_name in candidates:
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
                if "404" in str(e) or "NOT_FOUND" in str(e):
                    discovered = _find_available_flash_model(client)
                    if discovered and discovered not in candidates:
                        try:
                            response = client.models.generate_content(model=discovered, contents=prompt)
                            text = (getattr(response, "text", None) or "").strip()
                            if text:
                                return text, f"Generated by `{discovered}`"
                        except Exception as e2:
                            last_err = str(e2).splitlines()[0][:80]
                continue
        return "", f"Fallback template (reason: {last_err})"
    except Exception as e:
        return "", f"Fallback template (reason: {str(e).splitlines()[0][:80]})"


def evaluate_viral_guardrails(script_text: str, cta_mode: str) -> dict[str, Any]:
    """Evaluate word count, 1.15x runtime, opening hook, and CTA compliance."""
    words = [w for w in script_text.split() if w.strip()]
    wc = len(words)
    est_sec = int(round(wc / 2.65)) if wc > 0 else 0  # ~1.15x pacing

    runtime_warning = (
        "⚠️ >80s risk — trim middle backstory to protect completion rate"
        if wc > 185
        else ""
    )

    first_line = script_text.splitlines()[0].strip().lower() if script_text.strip() else ""
    banned_starts = ("aaj hum", "kya aap", "3 secrets", "namaskar")
    hook_ok = not any(first_line.startswith(b) for b in banned_starts)
    hook_score = "Strong (Statement/Paradox)" if hook_ok else "⚠️ Weak (Generic Intro)"

    lowered = script_text.lower()
    banned_ctas = ("aisi hi aur", "like and subscribe", "follow for more")
    cta_ok = not any(b in lowered for b in banned_ctas)

    badge_text = f"**Word Count:** {wc} | **Est. Runtime (1.15x):** ~{est_sec}s | **Hook:** {hook_score} | **CTA:** {cta_mode}"
    return {
        "word_count": wc,
        "est_runtime_sec": est_sec,
        "runtime_warning": runtime_warning,
        "hook_ok": hook_ok,
        "cta_ok": cta_ok,
        "hook_score": hook_score,
        "badge_text": badge_text,
    }


def generate_fresh_story_with_gemini(
    topic: str = "",
    model_name: str = "gemini-3.8-flash",
    hook_archetype: str = "Auto / Rotate",
    cta_mode: str = "Part-2 Cliffhanger",
    api_key_override: str | None = None,
) -> tuple[dict[str, Any] | None, str]:
    """Generate a fresh, non-repeating structured 5-beat story JSON using google-genai."""
    api_key = _get_gemini_api_key(api_key_override)
    if not api_key:
        return None, "GEMINI_API_KEY not found in .env, Streamlit secrets, or sidebar."

    used_titles = load_used_stories()
    used_list_str = ", ".join(used_titles[-40:]) if used_titles else "None"

    system_instruction = (
        "You are an expert Indian mythology Reels scriptwriter for @puranic._tales.\n"
        "- Language: Natural, punchy Hinglish (Roman script) — NO formal textbook Hindi, NO English filler.\n"
        "- Target Length: 140-175 words (~55-75s at 1.15x-1.2x voiceover pacing).\n"
        "- Strict 5-Beat Structure:\n"
        "  1. Beat 1 — Statement/Paradox Hook (0-3s, max 16 words): Immediate contradiction, unfair fate, or high-stakes mystery. NEVER start with 'Aaj hum', 'Kya aapko pata hai', '3 secrets', or 'Namaskar'.\n"
        "  2. Beat 2 — Immediate Conflict (3-18s): Drop straight into crisis with max 2 named characters.\n"
        "  3. Beat 3 — Impossible Rule/Escalation (18-42s): Exact curse, boon, or constraint.\n"
        "  4. Beat 4 — Emotional/Divine Payoff (42-60s): Resolution in 2 crisp high-contrast lines.\n"
        "  5. Beat 5 — Share or Cliffhanger CTA (60-75s): Part-2 cliffhanger bridge or emotional DM-share trigger. Strictly ban 'Aisi hi aur kahaniyon ke liye follow karein'.\n"
        "Output ONLY valid JSON with keys: title, epic, scriptural_source, hook_archetype, hook_line, frame_1_visual, "
        "beat_map (dict with keys '0-3s', '3-18s', '18-42s', '42-60s', '60-75s'), full_script, cta_type, word_count."
    )

    topic_line = f"Requested Topic: {topic.strip()}" if topic.strip() else "Topic: Pick a fresh, lesser-known, high-curiosity Puranic mystery."
    user_prompt = (
        f"{topic_line}\n"
        f"Hook Archetype: {hook_archetype}\n"
        f"CTA Mode: {cta_mode}\n"
        f"NEVER repeat any of these already-used stories: [{used_list_str}]\n"
        "Return ONLY the JSON object."
    )

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        candidates = [model_name, "gemini-2.5-flash"]
        last_err = "unknown error"
        for m in candidates:
            try:
                resp = client.models.generate_content(
                    model=m,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                    ),
                )
                used_model = m
            except Exception as e:
                err_str = str(e)
                if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                    return None, "Rate limit (429) hit on Gemini Free Tier — wait a few seconds and try again."
                if ("404" in err_str or "NOT_FOUND" in err_str):
                    discovered = _find_available_flash_model(client)
                    if discovered and discovered not in candidates:
                        try:
                            resp = client.models.generate_content(
                                model=discovered,
                                contents=user_prompt,
                                config=types.GenerateContentConfig(
                                    system_instruction=system_instruction,
                                    response_mime_type="application/json",
                                ),
                            )
                            used_model = discovered
                        except Exception as e2:
                            last_err = str(e2).splitlines()[0][:100]
                            continue
                    else:
                        last_err = err_str.splitlines()[0][:100]
                        continue
                else:
                    last_err = err_str.splitlines()[0][:100]
                    continue

            raw = (getattr(resp, "text", None) or "").strip()
            if not raw:
                continue
            data = json.loads(raw)
            title = data.get("title", "Untitled Puranic Story")
            if title and title not in used_titles:
                used_titles.append(title)
                save_used_stories(used_titles)

            hook_line = data.get("hook_line", title)
            beat_map = data.get("beat_map", {})
            story_dict: dict[str, Any] = {
                "title": title,
                "epic": data.get("epic", "Puranas"),
                "format": data.get("hook_archetype", hook_archetype),
                "target_runtime": "55s–75s",
                "hook_options": [hook_line],
                "best_hook": hook_line,
                "frame_1_visual": data.get("frame_1_visual", ""),
                "direction_beats": beat_map,
                "viral_trigger": data.get("cta_type", cta_mode),
                "source_reference": data.get("scriptural_source", "Puranas"),
                "full_script_override": data.get("full_script", ""),
                "model_used": used_model,
            }
            story_dict["claude_master_prompt"] = build_claude_ready_master_prompt(story_dict, hook_line)
            return story_dict, f"Generated by `{used_model}`"
        return None, f"Gemini generation failed: {last_err}"
    except Exception as e:
        return None, f"Gemini SDK error: {str(e).splitlines()[0][:100]}"


def generate_hinglish_story_with_meta(
    story: dict[str, Any],
    chosen_hook: str,
    hook_archetype: str = "Auto / Rotate",
    cta_mode: str = "Part-2 Cliffhanger",
) -> tuple[str, str]:
    """Return (full_script, source_badge) for a story, chosen hook, archetype, and CTA mode."""
    clean_hook = re.sub(r"[*_`#>\[\]()]", "", chosen_hook).strip()
    if clean_hook and clean_hook[-1] not in ".!?":
        clean_hook += "."

    gemini_script, badge = generate_hinglish_story_with_gemini(
        title=story.get("title", ""),
        epic=story.get("epic", "Puranas"),
        hook=clean_hook,
        beats=story.get("direction_beats", {}),
        source=story.get("source_reference", ""),
        hook_archetype=hook_archetype,
        cta_mode=cta_mode,
    )
    if gemini_script:
        return gemini_script, badge

    title = re.sub(r"[:\-–].*$", "", story.get("title", "is katha")).strip()
    cta_line = (
        "Par is katha ka ek aur rahasya abhi baaki hai—wo agla mod kaun laaya? Follow karo, agli katha wahi hai."
        if cta_mode == "Part-2 Cliffhanger"
        else "Ye kahani us ek insaan ko bhejo jo bina shor kiye sab kuch seh leta hai."
    )

    parts = [
        clean_hook,
        f"{title} ki ye ghatna us pal shuru hui jab sab kuch haath se nikal chuka tha. Samne ek aisi shart thi jise todna kisi ke bas mein nahi tha.",
        "Har taraf sirf ek hi niyam tha—ek chhoti si galti aur poori baazi khatam. Kisi ne nahi socha tha ki is bandish ka koi rasta nikal sakta hai.",
        "Par aakhiri pal mein ek aisa faisla hua jisne niyati ka rukh mod diya. Jo namumkin lag raha tha, wahi sabse badi jeet ban gaya.",
        cta_line,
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
