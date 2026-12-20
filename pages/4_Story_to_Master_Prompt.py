"""Story -> Master Prompt Generator (100% Local, Zero API Keys)."""

from __future__ import annotations

import re
import streamlit as st
from analyzer.character_manager import auto_register_missing_characters, load_characters_live, save_characters_live
from analyzer.viral_batch_extractor import _load_master_prompt

st.set_page_config(page_title="Story → Master Prompt Generator", page_icon="🎬", layout="wide")

st.title("🎬 Story → Master Prompt Generator")
st.caption("100% local • Paste any Roman Hinglish story script and inject it directly into `data/master_prompt.txt`")


def _extract_character_refs_from_master(master_text: str) -> dict[str, tuple[str, str]]:
    """Parse locked character reference bullets from data/master_prompt.txt."""
    ref_map: dict[str, tuple[str, str]] = {}
    pattern = re.compile(r"^\s*[-*]\s*`?\[([A-Z0-9_]+)\]`?\s*[—–\-:]\s*(.+)$", re.MULTILINE)
    for m in pattern.finditer(master_text or ""):
        char_id = m.group(1).strip()
        full_line = f"- `[{char_id}]` — {m.group(2).strip()}"
        norm = char_id.lower().replace("_", " ")
        ref_map[norm] = (char_id, full_line)
        ref_map[char_id.lower()] = (char_id, full_line)

    alias_targets = {
        "indrajit": "meghnad",
        "indrajeet": "meghnad",
        "meghnaad": "meghnad",
        "meghnath": "meghnad",
        "nidra": "nidra devi",
        "nidra devi": "nidra devi",
        "nidradevi": "nidra devi",
        "panchmukhi hanuman": "panchmukhi hanuman",
        "panchmukhi": "panchmukhi hanuman",
        "nachiket": "nachiketa",
        "vajashravas": "vajashravasa",
        "vajasravasa": "vajashravasa",
        "yama": "yamraj",
        "yamdev": "yamraj",
        "dharmaraj": "yamraj",
    }
    for alias, target in alias_targets.items():
        if target in ref_map:
            ref_map[alias] = ref_map[target]
    return ref_map


def _detect_story_characters(
    story_text: str,
    ref_map: dict[str, tuple[str, str]],
) -> list[tuple[str, str]]:
    """Detect all locked characters mentioned in story_text using word-boundary search."""
    low = (story_text or "").lower()
    seen_ids: set[str] = set()
    matched: list[tuple[str, str]] = []

    for term, (char_id, full_line) in ref_map.items():
        if char_id in seen_ids:
            continue
        if char_id == "PANCHMUKHI_HANUMAN" and "panchmukhi" not in low:
            continue
        if re.search(rf"\b{re.escape(term)}\b", low):
            seen_ids.add(char_id)
            matched.append((char_id, full_line))

    return matched


story_script = st.text_area(
    "Paste Your Story Script (Roman Hinglish)",
    height=240,
    placeholder="Paste your full story or the enhanced script from Hook Analyzer here...",
)

wc_live = len([w for w in story_script.split() if w.strip()])
est_dur_default = round(wc_live / 2.3, 1) if wc_live > 0 else 45.0

with st.expander("Optional Extra Inputs (Title, Duration, Scene Beats / Character Refs)", expanded=False):
    c1, c2 = st.columns([1.4, 0.8])
    with c1:
        reel_title = st.text_input("Reel Title / Topic (optional)", placeholder="e.g., Urmila & Nidra Devi")
    with c2:
        est_duration = st.number_input(
            "Estimated Duration (seconds)",
            min_value=5.0,
            max_value=180.0,
            value=float(est_dur_default),
            step=1.0,
        )
    extra_refs = st.text_area(
        "Extra Scene Beats / Character References (optional)",
        height=100,
        placeholder="e.g., Custom props, lighting cues, or timestamped beats...",
    )

auto_reg_chars = st.checkbox("Auto-detect & Register New Characters", value=True)

if st.button("🚀 Generate Master Prompt", type="primary"):
    if not story_script.strip():
        st.warning("Please paste your Roman Hinglish story script above.")
    else:
        if auto_reg_chars:
            newly_added = auto_register_missing_characters(f"{reel_title} {story_script}")
            if newly_added:
                st.session_state["last_auto_added_chars"] = newly_added
                names_str = ", ".join(f"[{c['name'].upper()}]" for c in newly_added)
                st.info(f"✨ Auto-added {len(newly_added)} new character(s) to `data/characters.json`: {names_str}")

        template = _load_master_prompt()
        chars_db = load_characters_live()
        search_text = f"{reel_title} {story_script}".lower()
        matched_chars: list[tuple[str, str]] = []
        seen_names: set[str] = set()
        for c in chars_db:
            cname = c.get("name", "")
            if not cname or cname in seen_names:
                continue
            terms = [cname.lower()] + [a.lower() for a in c.get("aliases", []) if a]
            if any(re.search(rf"\b{re.escape(t)}\b", search_text) for t in terms):
                seen_names.add(cname)
                matched_chars.append((cname.upper(), f"- `[{cname.upper()}]` ({c.get('series', '')}) — {c.get('visual_spec', '')}"))

        refs_lines: list[str] = []
        if matched_chars:
            refs_lines.append("### Active Characters Detected in This Story")
            for _, full_line in matched_chars:
                refs_lines.append(full_line)
        if extra_refs.strip():
            refs_lines.append(f"\nExtra Scene Beats / References:\n{extra_refs.strip()}")

        injected_block = "\n".join(refs_lines).strip() or "- (No specific character refs detected)"
        clean_title = reel_title.strip() or story_script.strip().splitlines()[0][:60]
        dur_str = f"{est_duration:.1f}s"

        prompt_text = (
            template
            .replace("{story_title}", clean_title)
            .replace("{audio_duration}", dur_str)
            .replace("{additional_references}", injected_block)
            .replace("{story_script}", story_script.strip())
            .strip()
        )

        # Ending CTA Check
        last_two = " ".join(story_script.strip().splitlines()[-2:]).lower()
        if not any(w in last_two for w in ("share", "comment", "save", "follow", "likho", "batao")):
            st.warning("⚠️ Ending CTA Check: Final 2 lines lack a share/comment/save/follow trigger.")

        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Word Count", f"{wc_live} words")
        with m2:
            st.metric("Estimated Narration Duration", f"{est_duration:.1f}s")
        with m3:
            char_names = ", ".join(cid for cid, _ in matched_chars) if matched_chars else "None"
            st.metric("Detected Characters", char_names)

        st.subheader("🎭 Detected Characters Injected")
        if matched_chars:
            for _, full_line in matched_chars:
                st.markdown(full_line)
        else:
            avail_ids = sorted({cid for cid, _ in ref_map.values()})
            st.warning(f"No locked characters matched. Available IDs in `data/master_prompt.txt`: {', '.join(avail_ids)}")

        st.subheader("📋 Generated Master Prompt")
        st.code(prompt_text, language="markdown")
        st.download_button(
            label="📥 Download master_prompt_ready.txt",
            data=prompt_text,
            file_name="master_prompt_ready.txt",
            mime="text/plain",
        )
