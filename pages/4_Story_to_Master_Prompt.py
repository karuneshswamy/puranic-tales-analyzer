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
from analyzer.prompt_builder import (
    build_character_and_prop_block,
    build_reel_mode_block,
    detect_reel_mode,
    extract_short_title,
)
from analyzer.srt_generator import generate_synced_srt
from analyzer.viral_batch_extractor import _load_master_prompt

st.set_page_config(page_title="Puranic tales", page_icon="✨", layout="centered")

from utils.ui_theme import apply_puranic_theme
apply_puranic_theme()

st.markdown(
    """
    <div class="pt-hero">
      <h1>Puranic tales</h1>
      <div class="pt-hero-divider"></div>
      <p>Story → Master Prompt Generator • @puranic._tales</p>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    import streamlit_antd_components as sac
    _has_script = bool(st.session_state.get("p4_story_script", "").strip())
    _has_srt = bool(st.session_state.get("p4_synced_srt"))
    _step_idx = 2 if _has_srt else (1 if _has_script else 0)
    sac.steps(
        items=[
            sac.StepsItem(title="Script & Audio"),
            sac.StepsItem(title="SRT Sync"),
            sac.StepsItem(title="Master Prompt"),
            sac.StepsItem(title="Publish Kit"),
        ],
        index=_step_idx,
        color="#D4AF37",
        size="sm",
    )
except Exception:
    pass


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

@st.cache_data(show_spinner=False)
def _load_scriptwriter_prompt() -> str:
    sw_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "scriptwriter_prompt.txt")
    if os.path.exists(sw_path):
        with open(sw_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


with st.expander("📝 Copyable Scriptwriter Prompt (3 Names / Mantras)", expanded=False):
    st.code(_load_scriptwriter_prompt(), language="markdown")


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
        elif not (story_script or "").strip():
            st.warning("Please paste your story script above first so the SRT uses your exact script text.")
        else:
            mode_val = "fast" if "Ultra-Fast" in srt_mode_label else "whisper"
            with st.spinner("Generating synced SRT locally..."):
                with tempfile.TemporaryDirectory() as tmp_d:
                    a_path = os.path.join(tmp_d, srt_audio.name)
                    with open(a_path, "wb") as f:
                        f.write(srt_audio.getbuffer())
                    srt_txt, _ = generate_synced_srt(
                        a_path,
                        script_text=story_script,
                        model_size=srt_whisper_size,
                        mode=mode_val,
                    )
                    from analyzer.srt_generator import get_last_timing_status
                    st.session_state["p4_synced_srt"] = srt_txt
                    st.session_state["p4_srt_status"] = get_last_timing_status()

    if st.session_state.get("p4_synced_srt"):
        if st.session_state.get("p4_srt_status"):
            st.caption(st.session_state["p4_srt_status"])
        st.download_button(
            label="📥 Download synced.srt",
            data=st.session_state["p4_synced_srt"],
            file_name="synced.srt",
            mime="text/plain",
        )
        st.code(st.session_state["p4_synced_srt"], language="text")
    append_srt = st.checkbox("Append SRT to prompt", value=False)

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
    detected_chars: list[str],
) -> dict[str, str]:
    """Build Short Hinglish Caption, Topic-Aware Hashtags (10-12 max), and Pinned Comment."""
    lines = [l.strip() for l in (script_text or "").splitlines() if l.strip()]
    hook_line = lines[0] if lines else title
    second_line = lines[1] if len(lines) > 1 else ""
    if len(second_line) > 160:
        second_line = second_line[:157].rstrip() + "..."

    caption_parts = [hook_line]
    if second_line:
        caption_parts.append(second_line)
    caption_parts.append(
        "Ise save aur share karein, aur aisi hi ansuni Puranic kahaniyon ke liye @puranic._tales ko follow karein."
    )
    caption = "\n\n".join(caption_parts).strip()

    low = f"{title} {script_text} {' '.join(detected_chars)}".lower()
    tags = ["#PuranicTales", "#IndianMythology", "#SanatanDharma", "#MythologyReels", "#HindiStorytelling"]
    topic_map = [
        (["shiva", "mahadev", "shivling", "belpatra"], ["#Mahadev", "#Shiva", "#HarHarMahadev"]),
        (["shani dev", "shani", "shaniwar"], ["#ShaniDev", "#Shaniwar", "#JaiShaniDev"]),
        (["ram", "sita", "hanuman", "lakshmana", "ramayan"], ["#Ramayan", "#JaiShreeRam"]),
        (["krishna", "mahabharat", "kripacharya", "arjun", "karna"], ["#ShriKrishna", "#Mahabharat"]),
        (["ganesh"], ["#GanpatiBappa", "#LordGanesha"]),
        (["vishnu", "narayan"], ["#LordVishnu", "#Narayan"]),
    ]
    for triggers, t_list in topic_map:
        if any(re.search(rf"\b{re.escape(tr)}\b", low) for tr in triggers):
            for t in t_list:
                if t not in tags:
                    tags.append(t)
    hashtags_str = " ".join(tags[:12])

    m_cta = re.search(r"comment mein likhein\s*[:\-–]\s*(.+)", script_text or "", re.IGNORECASE)
    if m_cta:
        extracted_cta = m_cta.group(1).strip().rstrip(".")
        pinned_comment = f"Comment mein likhein: {extracted_cta} 🙏 Aur agli kahani kaunsi sunni hai, zaroor batayein! (@puranic._tales)"
    else:
        pinned_comment = "Agli kahani kaunsi sunni hai? Comment mein batayein aur aise hi Reels ke liye @puranic._tales ko follow karein!"

    return {
        "caption": caption,
        "hashtags": hashtags_str,
        "pinned_comment": pinned_comment,
    }


if st.button("🚀 Generate Master Prompt", type="primary"):
    cleaned_script = _strip_ai_preamble(story_script)
    if not cleaned_script:
        st.warning("Please paste your Roman Hinglish story script above.")
    else:
        combined_text = f"{reel_title} {cleaned_script}"
        known_chars = detect_known_characters(combined_text)
        pending_chars = find_pending_new_characters(combined_text)
        st.session_state["p4_pending_chars"] = pending_chars

        template = _load_master_prompt()
        CANONICAL_ALIASES = {
            "YAMA": "YAMRAJ",
            "SHIV": "SHIVA", "SHANKAR": "SHIVA", "BHOLE": "SHIVA", "MAHADEV": "SHIVA",
            "KANHA": "KRISHNA", "GOVINDA": "KRISHNA", "MADHAV": "KRISHNA", "SHYAM": "KRISHNA",
            "RAGHAV": "RAMA", "SHRI RAM": "RAMA",
            "BAJRANGBALI": "HANUMAN", "MARUTI": "HANUMAN", "PAVANPUTRA": "HANUMAN",
            "PARTHA": "ARJUNA", "DHANANJAYA": "ARJUNA",
        }
        seen_cids: set[str] = set()
        deduped_chars: list[tuple[str, str]] = []
        for cid, full_line in [
            (c["name"].upper(), f"- `[{c['name'].upper()}]` ({c.get('series', '')}) — {c.get('visual_spec', '')}")
            for c in known_chars
        ]:
            canon = CANONICAL_ALIASES.get(cid, cid)
            if canon not in seen_cids:
                seen_cids.add(canon)
                deduped_chars.append((canon, full_line))
        matched_chars = deduped_chars

        refs_lines: list[str] = []
        if matched_chars:
            refs_lines.append("### Active Characters Detected in This Story")
            for _, full_line in matched_chars:
                refs_lines.append(full_line)
        else:
            st.warning("⚠️ No known Sec 6 character refs detected—fill the auto-generated rig card placeholder before rendering.")
            refs_lines.append("- `[MAIN_CHARACTER]` (`1.00x`) — Editorial 2D rig placeholder: specify outfit, crown, build, and expression.")
        if extra_refs.strip():
            refs_lines.append(f"\nExtra Scene Beats / References:\n{extra_refs.strip()}")

        injected_block = "\n".join(refs_lines).strip()
        first_line = cleaned_script.splitlines()[0].strip()
        auto_title = first_line[:60].rsplit(" ", 1)[0] if len(first_line) > 60 and " " in first_line[:60] else first_line[:60]
        clean_title = reel_title.strip() or auto_title
        dur_str = f"{est_duration:.1f}s"

        def _detect_reel_mode(txt: str) -> str:
            if re.search(r"\b(naam|mantra|namah|shlok|jaap|teen naam|3 naam|bolna|sone se pehle|subah)\b", txt, re.IGNORECASE):
                return "MANTRA/NAAM"
            return "STORY"

        def _build_reel_mode_block(mode: str) -> str:
            if mode == "MANTRA/NAAM":
                return (
                    "- **Target Runtime & Payoff (MANTRA/NAAM):** Target 26–34s total (1 punchy benefit line per name/mantra). "
                    "Deliver hook + all names/mantras within 3.5–4.5s (max 6s if voiceover needs breathing room).\n"
                    "- **Frame 1 Hook (0.0s):** Open directly on the calm, heroic, rim-lit deity with a subtly rotating halo/particles. "
                    "Ban bedroom/window setups, stressed figures, shadow monsters, and slow mist reveals.\n"
                    "- **Emotional Hook & Share CTA:** Frame around universal feelings (overthinking, exhaustion, inner peace, waiting for results). "
                    "Tie the outro share CTA to someone specific the viewer cares about."
                )
            return (
                "- **Frame 1 Hook (0.0s — STORY):** Open directly on the hero/conflict visual (no fade-in, no slow mist reveal). "
                "Deliver the core conflict/curiosity hook within 3–4s.\n"
                "- **Narrative Pacing:** Keep tight scene beats around the story's turning point and payoff, matching the exact voiceover.\n"
                "- **Outro CTA:** End with a curiosity or devotional comment & share CTA."
            )

        reel_mode = _detect_reel_mode(cleaned_script)
        mode_block = _build_reel_mode_block(reel_mode)
        char_badge = ", ".join(f"[{cid}]" for cid, _ in matched_chars) if matched_chars else "None"

        prompt_text = (
            template
            .replace("{reel_mode_block}", mode_block)
            .replace("{story_title}", clean_title)
            .replace("{audio_duration}", dur_str)
            .replace("{additional_references}", injected_block)
            .replace("{story_script}", cleaned_script)
            .strip()
        )
        if append_srt and st.session_state.get("p4_synced_srt"):
            prompt_text += (
                "\n\n### ATTACHED WORD-TIMESTAMPED SRT (STRICT SYNC)\n"
                "Lock all scene cuts and captions strictly to these SRT timestamps, "
                "and convert any Devanagari words to Roman Hinglish uppercase matching the story script:\n"
                f"```srt\n{st.session_state['p4_synced_srt']}\n```"
            )

        # Ending CTA Check
        last_two = " ".join(story_script.strip().splitlines()[-2:]).lower()
        if not any(w in last_two for w in ("share", "comment", "save", "follow", "likho", "batao")):
            st.warning("⚠️ Ending CTA Check: Final 2 lines lack a share/comment/save/follow trigger.")

        st.info(f"Auto-mode: {reel_mode} | Chars: {char_badge}")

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
            st.info("No known characters from `data/characters.json` matched this story. Review any new candidates below.")

        with st.expander("📋 Generated Master Prompt (Click to Expand / Copy)", expanded=False):
            st.code(prompt_text, language="markdown")
        st.download_button(
            label="📥 Download master_prompt_ready.txt",
            data=prompt_text,
            file_name="master_prompt_ready.txt",
            mime="text/plain",
        )

        st.session_state["p4_publish_kit"] = build_instagram_publish_kit(
            clean_title,
            cleaned_script,
            [c["name"] for c in known_chars],
        )

if st.session_state.get("p4_publish_kit"):
    kit = st.session_state["p4_publish_kit"]
    with st.expander("📲 Instagram Publish Kit (Caption, Hashtags & Pinned Comment)", expanded=False):
        st.markdown("**Caption**")
        st.code(kit["caption"], language=None)
        st.markdown("**Hashtags**")
        st.code(kit["hashtags"], language=None)
        st.markdown("**Pinned Comment**")
        st.code(kit["pinned_comment"], language=None)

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
