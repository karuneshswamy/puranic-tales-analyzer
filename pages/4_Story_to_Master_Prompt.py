"""Story -> Master Prompt Generator (100% Local, Zero API Keys)."""

from __future__ import annotations

import re
import streamlit as st
from analyzer.viral_batch_extractor import _load_master_prompt

st.set_page_config(page_title="Story → Master Prompt Generator", page_icon="🎬", layout="wide")

st.title("🎬 Story → Master Prompt Generator")
st.caption("100% local • Paste any Roman Hinglish story script and inject it directly into `data/master_prompt.txt`")

LOCKED_CHAR_TAGS = {
    "Urmila": "[URMILA]",
    "Nidra Devi": "[NIDRA_DEVI]",
    "Meghnad": "[MEGHNAD]",
    "Indrajit": "[MEGHNAD]",
    "Panchmukhi Hanuman": "[PANCHMUKHI_HANUMAN]",
}


def _detect_locked_chars(text: str) -> list[str]:
    low = (text or "").lower()
    found: list[str] = []
    for name, tag in LOCKED_CHAR_TAGS.items():
        if re.search(rf"\b{re.escape(name.lower())}\b", low) and tag not in found:
            found.append(tag)
    return found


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

if st.button("🚀 Generate Master Prompt", type="primary"):
    if not story_script.strip():
        st.warning("Please paste your Roman Hinglish story script above.")
    else:
        detected_tags = _detect_locked_chars(story_script)
        refs_lines = [
            f"- **Reel Title / Topic:** {reel_title.strip() or 'PuranicTales Story'}",
            f"- **Estimated Narration Duration:** {est_duration:.1f}s ({wc_live} words)",
        ]
        if detected_tags:
            refs_lines.append(f"- **Detected Locked Characters:** {', '.join(detected_tags)}")
        if extra_refs.strip():
            refs_lines.append(f"\nExtra Scene Beats / References:\n{extra_refs.strip()}")

        additional_references = "\n".join(refs_lines)
        template = _load_master_prompt()
        prompt_text = template.format(
            additional_references=additional_references.strip(),
            story_script=story_script.strip(),
        ).strip()

        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Word Count", f"{wc_live} words")
        with m2:
            st.metric("Estimated Narration Duration", f"{est_duration:.1f}s")
        with m3:
            st.metric("Detected Characters", ", ".join(detected_tags) if detected_tags else "None")

        st.subheader("📋 Generated Master Prompt")
        st.code(prompt_text, language="markdown")
        st.download_button(
            label="📥 Download master_prompt_ready.txt",
            data=prompt_text,
            file_name="master_prompt_ready.txt",
            mime="text/plain",
        )
