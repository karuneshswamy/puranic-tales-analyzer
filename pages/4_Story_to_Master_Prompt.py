"""Story -> Master Prompt Generator (100% Local, Zero API Keys)."""

from __future__ import annotations

import os
import re
import tempfile
import streamlit as st
from analyzer.character_manager import (
    detect_known_characters,
    find_pending_new_characters,
    save_approved_characters,
)
from analyzer.srt_generator import generate_synced_srt
from analyzer.viral_batch_extractor import _load_master_prompt

st.set_page_config(page_title="Puranic tales", page_icon="✨", layout="centered")

st.title("🎬 Story → Master Prompt Generator")
st.caption("100% local • Paste any Roman Hinglish story script and inject it directly into `data/master_prompt.txt`")

HINGLISH_SPELLING_FIXES: dict[str, str] = {
    "niche": "neeche",
    "sidhe": "seedhe",
    "sidha": "seedha",
    "dusra": "doosra",
    "dusre": "doosre",
    "dusri": "doosri",
    "tisra": "teesra",
    "tisre": "teesre",
    "tisri": "teesri",
    "zarur": "zaroor",
    "zaruri": "zaroori",
    "yad": "yaad",
    "bar": "baar",
    "lane": "laane",
    "saman": "saaman",
    "jese": "jaise",
    "ese": "aise",
    "kese": "kaise",
    "lekn": "lekin",
}


def clean_hinglish_spellings(text: str) -> tuple[str, list[str]]:
    """Apply whole-word Hinglish spelling fixes and return (cleaned_text, applied_notes)."""
    if not text:
        return "", []
    cleaned = text
    applied: list[str] = []
    for wrong, right in HINGLISH_SPELLING_FIXES.items():
        pat = re.compile(rf"\b{re.escape(wrong)}\b", re.IGNORECASE)
        if pat.search(cleaned):
            def _repl(m: re.Match[str], target: str = right) -> str:
                tok = m.group(0)
                if tok.isupper():
                    return target.upper()
                if tok[0].isupper():
                    return target[0].upper() + target[1:]
                return target
            cleaned = pat.sub(_repl, cleaned)
            applied.append(f"{wrong}→{right}")
    return cleaned, applied


def _strip_ai_preamble(text: str) -> str:
    """Strip common leading LLM preamble lines before deriving title or script."""
    lines = (text or "").strip().splitlines()
    preamble_pats = ("here is the hinglish script", "here is the script", "sure,", "certainly,")
    while lines and any(lines[0].strip().lower().startswith(p) for p in preamble_pats):
        lines.pop(0)
    return "\n".join(lines).strip()


def build_instagram_publish_kit(
    title: str,
    script_text: str,
    detected_char_names: list[str],
) -> dict[str, str]:
    """Build short Hinglish caption, topic-aware hashtags (10-12), and pinned comment."""
    lines = [l.strip() for l in (script_text or "").splitlines() if l.strip()]
    hook_line = lines[0] if lines else title
    mid_tease = " ".join(lines[1:3]) if len(lines) > 2 else (lines[1] if len(lines) > 1 else "")
    if len(mid_tease) > 180:
        mid_tease = mid_tease[:177].rstrip() + "..."

    caption = (
        f"{hook_line}\n\n"
        f"{mid_tease}\n\n"
        f"Save this reel & share with someone who loves Indian mythology! 🙏\n"
        f"Follow @puranic._tales for more untold Indian mythology stories."
    ).strip()

    low = f"{title} {script_text} {' '.join(detected_char_names)}".lower()
    tags = ["#PuranicTales", "#IndianMythology", "#SanatanDharma", "#MythologyReels", "#HindiStorytelling"]
    topic_tags_map = [
        (("shiva", "mahadev", "bholenath", "belpatra"), ["#Mahadev", "#Shiva", "#HarHarMahadev"]),
        (("ram", "rama", "sita", "hanuman", "lakshman"), ["#Ramayan", "#JaiShreeRam"]),
        (("krishna", "mahabharat", "karna", "arjuna"), ["#ShriKrishna", "#Mahabharat"]),
        (("shani", "shani dev"), ["#ShaniDev", "#Shaniwar"]),
    ]
    for triggers, t_list in topic_tags_map:
        if any(tr in low for tr in triggers):
            for t in t_list:
                if t not in tags:
                    tags.append(t)
    for cname in detected_char_names:
        ctag = "#" + re.sub(r"[^A-Za-z0-9]", "", cname.title())
        if len(ctag) > 2 and ctag not in tags:
            tags.append(ctag)
    hashtags_str = " ".join(tags[:12])

    m_cta = re.search(r"comment mein likhein\s*[:\-–]\s*(.+)", script_text or "", re.IGNORECASE)
    if m_cta:
        pinned_comment = f"{m_cta.group(1).strip()} 🙏🔥 (Follow @puranic._tales for Part 2!)"
    else:
        pinned_comment = "Next kis Puranic katha par reel chahiye? Comment mein batao aur @puranic._tales ko follow karo! 👇🔥"

    return {
        "caption": caption,
        "hashtags": hashtags_str,
        "pinned_comment": pinned_comment,
    }


with st.form("story_prompt_form"):
    story_script = st.text_area(
        "Paste Your Story Script (Roman Hinglish)",
        height=240,
        placeholder="Paste your full story or the enhanced script from Hook Analyzer here...",
    )
    auto_fix_spellings = st.checkbox("Auto-fix common Hinglish spellings", value=True)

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

    submitted_prompt = st.form_submit_button("🚀 Generate Master Prompt & Claude Bundle", type="primary")

with st.expander("🎙️ Audio-to-SRT Generator (Optional — Local)", expanded=False):
    srt_audio = st.file_uploader("Upload Voiceover Audio (.mp3, .wav, .m4a)", type=["mp3", "wav", "m4a"], key="p4_srt_audio")
    sc1, sc2 = st.columns(2)
    with sc1:
        srt_mode_label = st.radio(
            "SRT Mode",
            options=["Ultra-Fast (ffmpeg silence)", "Word-Exact (Whisper tiny)"],
            index=0,
            horizontal=True,
        )
    with sc2:
        srt_whisper_size = st.selectbox("Whisper Model", options=["tiny", "base"], index=0)

    if st.button("🎬 Generate Synced SRT"):
        if srt_audio is None:
            st.warning("Please upload an audio file above.")
        else:
            mode_val = "fast" if "Ultra-Fast" in srt_mode_label else "whisper"
            srt_input_script = story_script
            if auto_fix_spellings and srt_input_script.strip():
                srt_input_script, _ = clean_hinglish_spellings(srt_input_script)
            with st.spinner("Generating synced SRT locally..."):
                with tempfile.TemporaryDirectory() as tmp_d:
                    a_path = os.path.join(tmp_d, srt_audio.name)
                    with open(a_path, "wb") as f:
                        f.write(srt_audio.getbuffer())
                    srt_txt, _ = generate_synced_srt(
                        a_path,
                        script_text=srt_input_script,
                        model_size=srt_whisper_size,
                        mode=mode_val,
                    )
                    st.session_state["p4_synced_srt"] = srt_txt

if submitted_prompt:
    cleaned_script = _strip_ai_preamble(story_script)
    if not cleaned_script:
        st.warning("Please paste your Roman Hinglish story script above.")
    else:
        spelling_notes: list[str] = []
        if auto_fix_spellings:
            cleaned_script, spelling_notes = clean_hinglish_spellings(cleaned_script)

        combined_text = f"{reel_title} {cleaned_script}"
        known_chars = detect_known_characters(combined_text)
        pending_chars = find_pending_new_characters(combined_text)
        st.session_state["p4_pending_chars"] = pending_chars

        template = _load_master_prompt()
        matched_chars = [
            (c["name"].upper(), f"- `[{c['name'].upper()}]` ({c.get('series', '')}) — {c.get('visual_spec', '')}")
            for c in known_chars
        ]

        refs_lines: list[str] = []
        if matched_chars:
            refs_lines.append("### Active Characters Detected in This Story")
            for _, full_line in matched_chars:
                refs_lines.append(full_line)
        if extra_refs.strip():
            refs_lines.append(f"\nExtra Scene Beats / References:\n{extra_refs.strip()}")

        injected_block = "\n".join(refs_lines).strip() or "- (No specific character refs detected)"
        clean_title = reel_title.strip() or cleaned_script.splitlines()[0][:60]
        dur_str = f"{est_duration:.1f}s"

        prompt_text = (
            template
            .replace("{story_title}", clean_title)
            .replace("{audio_duration}", dur_str)
            .replace("{additional_references}", injected_block)
            .replace("{story_script}", cleaned_script)
            .strip()
        )

        srt_val = st.session_state.get("p4_synced_srt", "")
        if srt_val:
            claude_bundle = (
                f"{prompt_text}\n\n"
                "---\n"
                "## ATTACHED AUDIO-LOCKED SRT (USE EXACT TIMESTAMPS — DO NOT GUESS)\n"
                "Strictly lock every caption start/end time, >0.4s pause hide, and scene cut to the `.srt` timestamps below. "
                "Do NOT re-estimate timing uniformly.\n\n"
                f"```srt\n{srt_val}\n```"
            )
        else:
            claude_bundle = prompt_text

        st.session_state["p4_last_output"] = {
            "wc": len([w for w in cleaned_script.split() if w.strip()]),
            "dur": est_duration,
            "matched_chars": matched_chars,
            "spelling_notes": spelling_notes,
            "prompt_text": prompt_text,
            "claude_bundle": claude_bundle,
            "publish_kit": build_instagram_publish_kit(
                clean_title, cleaned_script, [c["name"] for c in known_chars]
            ),
        }

out = st.session_state.get("p4_last_output")
if out:
    if out["spelling_notes"]:
        st.info(f"✨ Fixed {len(out['spelling_notes'])} spelling(s): {', '.join(out['spelling_notes'])}")

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Word Count", f"{out['wc']} words")
    with m2:
        st.metric("Estimated Duration", f"{out['dur']:.1f}s")
    with m3:
        char_names = ", ".join(cid for cid, _ in out["matched_chars"]) if out["matched_chars"] else "None"
        st.metric("Detected Characters", char_names)

    st.download_button(
        label="📥 Download Complete Claude Bundle (.txt)",
        data=out["claude_bundle"],
        file_name="claude_bundle.txt",
        mime="text/plain",
    )
    with st.expander("📋 Copy Complete Claude Bundle (Prompt + SRT)", expanded=False):
        st.code(out["claude_bundle"], language="markdown")

    kit = out["publish_kit"]
    with st.expander("📲 Instagram Publish Kit (Caption, Hashtags & Pinned Comment)", expanded=False):
        st.markdown("**Short Hinglish Caption**")
        st.code(kit["caption"], language="text", wrap_lines=True)
        st.markdown("**Topic-Aware Hashtags**")
        st.code(kit["hashtags"], language="text", wrap_lines=True)
        st.markdown("**Ready-to-Paste Pinned Comment**")
        st.code(kit["pinned_comment"], language="text", wrap_lines=True)

    with st.expander("Advanced: Separate SRT / Raw Prompt", expanded=False):
        st.download_button(
            label="📥 Download master_prompt_ready.txt",
            data=out["prompt_text"],
            file_name="master_prompt_ready.txt",
            mime="text/plain",
        )
        if st.session_state.get("p4_synced_srt"):
            st.download_button(
                label="📥 Download synced.srt",
                data=st.session_state["p4_synced_srt"],
                file_name="synced.srt",
                mime="text/plain",
            )
            st.code(st.session_state["p4_synced_srt"], language="text")

pending_p4 = st.session_state.get("p4_pending_chars", [])
if pending_p4:
    st.markdown("---")
    st.subheader("🔍 New Character Candidates (Review Before Adding)")
    sel_names = st.multiselect(
        "Select real characters to add to `data/characters.json`",
        options=[c["name"] for c in pending_p4],
        default=[],
        key="p4_pending_select",
    )
    if st.button("💾 Save Selected to characters.json", key="p4_save_pending"):
        to_save = [c for c in pending_p4 if c["name"] in sel_names]
        added = save_approved_characters(to_save)
        st.success(f"Saved {added} character(s) to `data/characters.json`!")
