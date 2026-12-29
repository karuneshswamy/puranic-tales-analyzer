"""Fresh Story Generator & persistent 'Mark as Done' tracker (zero repeats)."""

from __future__ import annotations

import json
import os
import random
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STORIES_BANK_PATH = DATA_DIR / "stories_bank.json"
USED_STORIES_PATH = DATA_DIR / "used_stories.json"
_RNG = random.SystemRandom()


def load_story_bank() -> list[dict[str, Any]]:
    if not STORIES_BANK_PATH.exists():
        return []
    try:
        data = json.loads(STORIES_BANK_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def load_done_titles() -> list[str]:
    if not USED_STORIES_PATH.exists():
        return []
    try:
        data = json.loads(USED_STORIES_PATH.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [str(x).strip() for x in data if str(x).strip()]
        return []
    except Exception:
        return []


def _save_done_titles(titles: list[str]) -> None:
    USED_STORIES_PATH.parent.mkdir(parents=True, exist_ok=True)
    USED_STORIES_PATH.write_text(json.dumps(titles, indent=2, ensure_ascii=False), encoding="utf-8")


def mark_story_done(title: str) -> list[str]:
    t = (title or "").strip()
    done = load_done_titles()
    if t and t.lower() not in {x.lower() for x in done}:
        done.append(t)
        _save_done_titles(done)
    return done


def unmark_story_done(title: str) -> list[str]:
    t_low = (title or "").strip().lower()
    done = [x for x in load_done_titles() if x.lower() != t_low]
    _save_done_titles(done)
    return done


def list_epics() -> list[str]:
    epics = sorted({str(s.get("epic", "")).strip() for s in load_story_bank() if str(s.get("epic", "")).strip()})
    return ["All"] + epics


def pick_fresh_story(
    epic_filter: str = "All",
    exclude_titles: set[str] | None = None,
) -> dict[str, Any] | None:
    """Pick a random story NOT marked done and NOT in exclude_titles."""
    done_low = {x.lower() for x in load_done_titles()}
    excl_low = {x.lower() for x in (exclude_titles or set())}
    blocked = done_low | excl_low

    pool = []
    for s in load_story_bank():
        title = str(s.get("title", "")).strip()
        if not title or title.lower() in blocked:
            continue
        if epic_filter and epic_filter != "All" and str(s.get("epic", "")).strip() != epic_filter:
            continue
        pool.append(s)

    if not pool:
        return None
    return _RNG.choice(pool)


def format_story_to_hinglish_draft(story: dict[str, Any]) -> str:
    """Build a concise Roman Hinglish draft from a story bank entry."""
    hooks = story.get("hook_options") or []
    hook = hooks[0] if hooks else str(story.get("title", "")).strip()
    beats = story.get("direction_beats") or {}
    beat_lines = [str(v).strip() for v in beats.values() if str(v).strip()]
    body = " ".join(beat_lines)
    if not body:
        body = f"Yeh kahani hai {story.get('title', 'ek pavitra ghatna')} ki."
    return (
        f"{hook}\n\n"
        f"{body}\n\n"
        "Ise abhi save karo aur aisi hi ansuni kahaniyon ke liye puranic tales ko follow karo."
    ).strip()


def generate_fresh_story_gemini(
    epic: str,
    done_titles: list[str],
    api_key: str,
    model_name: str = "gemini-2.5-flash",
) -> dict[str, Any] | None:
    """Optional live Gemini story generator that explicitly avoids all done titles."""
    key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not key:
        return None
    try:
        from google import genai

        client = genai.Client(api_key=key)
        epic_line = f"Epic/Category: {epic}" if epic and epic != "All" else "Any authentic Indian mythology epic (Puranas, Mahabharata, Ramayana)"
        avoid = ", ".join(done_titles[-40:]) if done_titles else "None yet"
        prompt = (
            "Generate ONE completely new, lesser-known authentic Indian mythology story for a 45-60s @puranic._tales Instagram Reel.\n"
            f"{epic_line}\n"
            f"NEVER repeat or overlap with these already-done stories: {avoid}\n"
            "Return STRICT JSON with keys: title, epic, hook_options (list of 2 Roman Hinglish hooks), "
            "hinglish_script (85-110 words Roman Hinglish story with zero bracket tags, spell handle as 'puranic tales', "
            "ending with 'Comment mein likho: <deity chant>'), source_reference."
        )
        resp = client.models.generate_content(model=model_name, contents=prompt)
        raw = (resp.text or "").strip().strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
        data = json.loads(raw)
        if isinstance(data, dict) and data.get("title") and data.get("hinglish_script"):
            return data
    except Exception:
        return None
    return None
