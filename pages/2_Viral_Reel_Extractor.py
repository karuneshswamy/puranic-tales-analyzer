"""Video / Audio -> Story & Master Prompt Extractor (100% Local, Zero API Keys)."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import streamlit as st

from analyzer.hook_analyzer import enhance_full_story
from analyzer.viral_batch_extractor import (
    build_master_prompt_from_transcript,
    list_saved_vault_items,
    process_uploaded_media,
)

st.set_page_config(page_title="Story & Master Prompt Extractor", page_icon="🎬", layout="wide")

st.title("🎬 Video / Audio → Story & Master Prompt")
st.caption("100% local & API-key-free (`ffmpeg` + `faster-whisper`) • Extract clean MP3, edit transcript, and generate Claude Master Prompt")

uploaded_files = st.file_uploader(
    "Upload Video or Audio Files",
    type=["mp4", "mov", "mkv", "webm", "mp3", "wav", "m4a"],
    accept_multiple_files=True,
)

c1, c2, c3, c4 = st.columns([1.1, 1.1, 0.7, 1.1])
with c1:
    story_title = st.text_input("Optional Story Title (defaults to filename)", placeholder="e.g., Why Hanuman Forgot His Powers")
with c2:
    epic_source = st.text_input("Optional Epic / Source", placeholder="e.g., Ramayana | Valmiki Ramayana")
with c3:
    whisper_model = st.selectbox("Whisper Model", options=["base", "small"], index=1)
with c4:
    output_script = st.radio(
        "Output Script",
        options=["Hinglish (Roman)", "Hindi (Devanagari)"],
        index=0,
        horizontal=True,
    )

if st.button("🚀 Extract Audio, Story & Generate Master Prompt", type="primary"):
    if not uploaded_files:
        st.warning("Please upload at least one video or audio file above.")
    else:
        results = []
        for uf in uploaded_files:
            with st.spinner(f"Processing `{uf.name}` locally with `ffmpeg` + `faster-whisper`..."):
                res = process_uploaded_media(
                    file_bytes=uf.getvalue(),
                    filename=uf.name,
                    story_title=story_title,
                    epic_source=epic_source,
                    whisper_model=whisper_model,
                )
                results.append(res)
        st.session_state["extracted_media_results"] = results

results = st.session_state.get("extracted_media_results", [])
if results:
    for idx, item in enumerate(results, start=1):
        slug = item["slug"]
        with st.expander(f"{idx}. {item['title']} ({item['filename']}) • ⏱️ {item['duration_sec']}s", expanded=True):
            audio_p = Path(item["audio_path"])
            if audio_p.exists():
                audio_bytes = audio_p.read_bytes()
                st.audio(audio_bytes, format="audio/mp3")
                st.download_button(
                    label="📥 Download MP3",
                    data=audio_bytes,
                    file_name=f"{slug}_audio.mp3",
                    mime="audio/mpeg",
                    key=f"dl_mp3_{slug}_{idx}",
                )

            if item.get("has_non_roman_chars") or item.get("has_urdu"):
                st.warning(
                    "⚠️ Non-Roman (Devanagari/Urdu) characters remain in the transcript — "
                    "switch the Whisper Model to `small` or fix the highlighted lines before exporting."
                )

            default_tx = (
                item.get("transcript_hinglish", item["transcript"])
                if output_script == "Hinglish (Roman)"
                else item["transcript"]
            )
            edited_tx = st.text_area(
                "Editable Story Transcript",
                value=default_tx,
                height=150,
                key=f"tx_edit_{slug}_{idx}_{output_script}",
            )
            wc = len([w for w in edited_tx.split() if w.strip()])
            st.caption(f"📊 **Word Count:** {wc} words | **Exact Duration:** {item['duration_sec']}s")

            story_eval = enhance_full_story(edited_tx, topic=item["title"])
            hook_eval = story_eval["hook_result"]
            st.info(
                f"🎯 **0–3s Hook Score:** **{hook_eval['score']}/100** ({hook_eval['grade']}) "
                f"• Projected Skip Rate: `{hook_eval['projected_skip_rate'].split(' (')[0]}` "
                f"• Enhanced: `{story_eval['enhanced_words']}w / {story_eval['estimated_duration_sec']}s`"
            )
            with st.expander("✨ Enhanced Story Script Preview (Full Plot Preserved)", expanded=False):
                st.code(story_eval["enhanced_script"], language="text", wrap_lines=True)
            if hook_eval["score"] < 80 and hook_eval["fix_prompt"]:
                with st.expander("🔧 Fix Hook Prompt (Target < 30% Skip)", expanded=False):
                    st.code(hook_eval["fix_prompt"], language="markdown")

            live_prompt = build_master_prompt_from_transcript(
                transcript=edited_tx,
                segments=item["segments"],
                duration_sec=item["duration_sec"],
                story_title=item["title"],
                epic_source=item["epic_source"],
            )
            st.markdown("**Generated Complete Master Prompt (Sections 1–7)**")
            st.code(live_prompt, language="markdown")
            dl_p1, dl_p2 = st.columns(2)
            with dl_p1:
                st.download_button(
                    label="📥 Download Master Prompt (.txt)",
                    data=live_prompt,
                    file_name=f"{slug}_master_prompt.txt",
                    mime="text/plain",
                    key=f"dl_prm_{slug}_{idx}",
                )
            with dl_p2:
                st.download_button(
                    label="📥 Download Captions (.srt)",
                    data=item.get("srt_text", ""),
                    file_name=f"{slug}_captions.srt",
                    mime="text/plain",
                    key=f"dl_srt_{slug}_{idx}",
                )

st.markdown("---")
st.subheader("📦 Saved Vault History (`data/viral_vault/`)")
vault_items = list_saved_vault_items()
if vault_items:
    st.dataframe(pd.DataFrame(vault_items), use_container_width=True, hide_index=True)
else:
    st.info("No processed media saved in `data/viral_vault/` yet.")
