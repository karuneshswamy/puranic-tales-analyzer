"""Voiceover Studio (Free & Unlimited) — Local edge-tts + SRT generator."""

from __future__ import annotations

import os
import streamlit as st

from analyzer.voiceover_engine import (
    OUTPUTS_DIR,
    clean_script,
    delete_voiceover,
    generate_voiceover,
    list_voiceover_history,
)
from utils.mobile_ui import inject_mobile_css
from utils.ui_theme import apply_puranic_theme

st.set_page_config(page_title="Puranic tales — Voiceover Studio", page_icon="🎙️", layout="centered", initial_sidebar_state="collapsed")
apply_puranic_theme()
inject_mobile_css()

st.markdown(
    """
    <div class="pt-hero">
      <h1>Voiceover Studio</h1>
      <div class="pt-hero-divider"></div>
      <p>Free &amp; Unlimited Local Narration (edge-tts) • @puranic._tales</p>
    </div>
    """,
    unsafe_allow_html=True,
)

VOICE_OPTIONS = {
    "Hindi Male — Madhur (hi-IN-MadhurNeural)": "hi-IN-MadhurNeural",
    "Hindi Female — Swara (hi-IN-SwaraNeural)": "hi-IN-SwaraNeural",
    "Indian English Male — Prabhat (en-IN-PrabhatNeural)": "en-IN-PrabhatNeural",
    "Indian English Female — Neerja (en-IN-NeerjaNeural)": "en-IN-NeerjaNeural",
}

raw_script = st.text_area(
    "Narration Script (Hindi Devanagari, Hinglish, or English)",
    height=220,
    placeholder="Paste your narration script here (ElevenLabs [tags] are stripped automatically)...",
)

cleaned_preview = clean_script(raw_script)
wc = len(cleaned_preview.split()) if cleaned_preview else 0
st.caption(f"Words: {wc} • Est. Duration: ~{wc / 2.4:.1f}s")

if st.checkbox("Preview cleaned text (strip [tags])", value=False):
    st.code(cleaned_preview or "(empty)", language="text")

vc1, vc2 = st.columns(2)
with vc1:
    voice_label = st.selectbox("Voice", list(VOICE_OPTIONS.keys()), index=0)
    rate_val = st.slider("Speed (%)", -30, 30, -5, 1)
with vc2:
    pitch_val = st.slider("Pitch (Hz)", -20, 20, -2, 1)
    max_words_cue = st.slider("Max Words / SRT Cue", 2, 6, 4, 1)

trim_sil = st.checkbox("Auto-trim leading silence (SRT-safe)", value=True)

if st.button("🎙️ Generate Free Voiceover", type="primary", use_container_width=True):
    if not cleaned_preview:
        st.warning("Please enter a narration script above.")
    else:
        with st.spinner("Synthesizing voiceover locally via edge-tts..."):
            try:
                res = generate_voiceover(
                    raw_script,
                    voice=VOICE_OPTIONS[voice_label],
                    rate=f"{rate_val:+d}%",
                    pitch=f"{pitch_val:+d}Hz",
                    max_words_per_cue=max_words_cue,
                    trim_silence=trim_sil,
                )
                st.session_state["last_voiceover"] = res
            except Exception as exc:
                st.error(f"Voiceover generation failed: {exc}")

if st.session_state.get("last_voiceover"):
    vo = st.session_state["last_voiceover"]
    m1, m2, m3 = st.columns(3)
    m1.metric("Duration", f"{vo['duration_sec']:.2f}s")
    m2.metric("Words", str(vo["word_count"]))
    m3.metric("Silence Cut", f"{vo['silence_cut_sec']:.2f}s")

    for w in vo.get("warnings", []):
        st.warning(w)

    if os.path.exists(vo["mp3_path"]):
        with open(vo["mp3_path"], "rb") as mf:
            mp3_bytes = mf.read()
        st.audio(mp3_bytes, format="audio/mp3")
        d1, d2, d3 = st.columns(3)
        with d1:
            st.download_button("📥 Download MP3", data=mp3_bytes, file_name="narration.mp3", mime="audio/mpeg", use_container_width=True)
        with d2:
            st.download_button("📥 Download SRT", data=vo["srt_text"], file_name="narration.srt", mime="text/plain", use_container_width=True)
        with d3:
            if st.button("📂 Open Output Folder", use_container_width=True):
                try:
                    os.startfile(os.path.dirname(vo["mp3_path"]))
                except Exception as exc:
                    st.info(f"Output folder: {os.path.dirname(vo['mp3_path'])} ({exc})")

    st.code(vo["srt_text"], language="text")
    edited_srt = st.text_area("Edit Generated SRT", value=vo["srt_text"], height=180)
    vo["srt_text"] = edited_srt

with st.expander("🗂️ Local Voiceover History", expanded=False):
    hist = list_voiceover_history()
    if not hist:
        st.caption(f"No saved voiceovers yet in {OUTPUTS_DIR}.")
    for item in hist[:10]:
        meta = item["meta"]
        st.markdown(f"**{item['name']}** — {meta.get('duration_sec', 0)}s • {meta.get('voice', '')}")
        hc1, hc2, hc3 = st.columns(3)
        with open(item["mp3_path"], "rb") as mf:
            m_bytes = mf.read()
        st.audio(m_bytes, format="audio/mp3")
        with hc1:
            st.download_button("MP3", data=m_bytes, file_name=f"{item['name']}.mp3", mime="audio/mpeg", key=f"hm_{item['name']}")
        with hc2:
            s_txt = open(item["srt_path"], encoding="utf-8").read() if os.path.exists(item["srt_path"]) else ""
            st.download_button("SRT", data=s_txt, file_name=f"{item['name']}.srt", mime="text/plain", key=f"hs_{item['name']}")
        with hc3:
            if st.button("🗑️ Delete", key=f"hd_{item['name']}"):
                delete_voiceover(item["folder"])
                st.rerun()
