"""Reel Blast Studio — End-to-End Pre-Publish Pipeline (100% Local, Zero API Keys)."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import streamlit as st

from analyzer.character_manager import find_pending_new_characters, save_approved_characters
from analyzer.hook_analyzer import analyze_hook
from analyzer.story_blast import build_transcript_fix_prompt, run_blast_pipeline, score_story_arc
from analyzer.viral_batch_extractor import build_master_prompt_from_transcript, process_uploaded_media

st.set_page_config(page_title="Puranic tales", page_icon="✨", layout="centered")

st.title("🚀 Reel Blast Studio — End-to-End Pre-Publish Pipeline")
st.caption("100% local • Story Arc Scorer + Hook Enhancer + 3–5s Visual Pacing Map + Master Prompt + 2026 SEO")

input_mode = st.radio(
    "Input Mode",
    options=["Paste Story Script", "Upload Video (Extract Audio & Story)"],
    horizontal=True,
)

script_text = ""
if input_mode == "Upload Video (Extract Audio & Story)":
    up_media = st.file_uploader(
        "Upload Video or Audio",
        type=["mp4", "mov", "mkv", "webm", "mp3", "wav", "m4a"],
    )
    if st.button("🎙️ Extract Exact Audio & Audit Transcript", type="primary"):
        if up_media is None:
            st.warning("Please upload a video or audio file first.")
        else:
            with st.spinner("Extracting audio & transcribing verbatim locally..."):
                media_res = process_uploaded_media(
                    file_bytes=up_media.getvalue(),
                    filename=up_media.name,
                    whisper_model="small",
                )
            exact_tx = media_res["transcript_hinglish"]
            segs = media_res["segments"]
            dur_sec = media_res["duration_sec"]
            first_line = exact_tx.splitlines()[0] if exact_tx.strip() else ""
            h_res = analyze_hook(first_line, visual_framing="Tight Close-up", has_gold_contrast=True, duration_sec=3.0)
            a_res = score_story_arc(exact_tx)
            fix_prm = build_transcript_fix_prompt(
                exact_transcript=exact_tx,
                segments=segs,
                arc_result=a_res,
                hook_result=h_res,
                duration_sec=dur_sec,
                topic=media_res["title"],
            )
            st.session_state["extracted_exact_transcript"] = exact_tx
            st.session_state["extracted_segments"] = segs
            st.session_state["extracted_duration_sec"] = dur_sec
            st.session_state["extracted_audio_path"] = media_res["audio_path"]
            st.session_state["extracted_hook_res"] = h_res
            st.session_state["extracted_arc_res"] = a_res
            st.session_state["extracted_fix_prompt"] = fix_prm

    if st.session_state.get("extracted_exact_transcript") is not None:
        audio_p = Path(st.session_state["extracted_audio_path"])
        if audio_p.exists():
            st.audio(audio_p.read_bytes(), format="audio/mp3")

        st.subheader("🔍 Uploaded Video Transcript Audit")
        ex_dur = st.session_state["extracted_duration_sec"]
        ex_hook = st.session_state["extracted_hook_res"]
        ex_arc = st.session_state["extracted_arc_res"]
        ex_tx = st.session_state["extracted_exact_transcript"]
        ex_fix = st.session_state["extracted_fix_prompt"]

        am1, am2, am3, am4 = st.columns(4)
        with am1:
            st.metric("Exact Audio Duration", f"{ex_dur:.1f}s")
        with am2:
            st.metric("Hook Score", f"{ex_hook['score']}/100")
        with am3:
            st.metric("Projected Skip Rate", ex_hook["projected_skip_rate"].split(" (")[0])
        with am4:
            st.metric("Story Blast Score", f"{ex_arc['score']}/100")

        st.markdown("**Exact Verbatim Transcript (Untouched)**")
        st.code(ex_tx, language="text", wrap_lines=True)
        st.download_button(
            label="📥 Download exact_transcript.txt",
            data=ex_tx,
            file_name="exact_transcript.txt",
            mime="text/plain",
        )

        st.markdown("**What Needs Fixing (Exact Weak Spots)**")
        for iss in ex_hook.get("issues", []):
            st.markdown(f"- {iss}")

        st.markdown("**Copyable Prompt to Improve This Story Transcript**")
        st.code(ex_fix, language="markdown")
        st.download_button(
            label="📥 Download fix_story_prompt.txt",
            data=fix_prm if "fix_prm" in locals() else ex_fix,
            file_name="fix_story_prompt.txt",
            mime="text/plain",
        )

        script_text = st.text_area(
            "Paste Upgraded Script to Blast (Optional — defaults to Exact Transcript)",
            value=ex_tx,
            height=180,
        )
else:
    script_text = st.text_area(
        "Story Script (Roman Hinglish)",
        height=220,
        placeholder="Paste your Roman Hinglish story script here...",
    )

c1, c2, c3 = st.columns(3)
with c1:
    topic = st.text_input("Reel Topic / Title", placeholder="e.g., Nachiketa & Yamraj")
with c2:
    epic = st.selectbox(
        "Epic / Source",
        options=["Indian Mythology", "Mahabharata", "Ramayana", "Shiva Purana", "Upanishads", "Bhagavad Gita"],
    )
with c3:
    cta_style = st.selectbox("CTA Style", options=["Comment + Share", "Save for Later", "Follow + Comment"])

def _strip_ai_preamble(text: str) -> str:
    lines = (text or "").strip().splitlines()
    preamble_pats = ("here is the hinglish script", "here is the script", "sure,", "certainly,")
    while lines and any(lines[0].strip().lower().startswith(p) for p in preamble_pats):
        lines.pop(0)
    return "\n".join(lines).strip()


if st.button("🚀 Blast-Optimize Full Reel", type="primary"):
    cleaned_blast_script = _strip_ai_preamble(script_text)
    if not cleaned_blast_script:
        st.warning("Please paste your Roman Hinglish story script above.")
    else:
        st.session_state["p6_pending_chars"] = find_pending_new_characters(f"{topic} {cleaned_blast_script}", epic=epic)
        last_two = " ".join(cleaned_blast_script.splitlines()[-2:]).lower()
        if not any(w in last_two for w in ("share", "comment", "save", "follow", "likho", "batao")):
            st.info("ℹ️ Note: Your original script lacked a share/comment CTA — Reel Blast Studio will auto-append one in the Enhanced Script.")
        st.session_state["blast_result"] = run_blast_pipeline(
            script_text=cleaned_blast_script,
            topic=topic,
            epic=epic,
            cta_style=cta_style,
        )
        st.session_state["blast_topic"] = topic.strip() or "PuranicTales Story"
        st.session_state["blast_epic"] = epic

res = st.session_state.get("blast_result")
if res:
    enh = res["enhanced"]
    seo = res["seo"]
    seo_sr = seo["score_result"]
    enh_hook = enh["enhanced_hook_result"]

    t1, t2, t3, t4, t5 = st.tabs(
        [
            "📊 Overview & Blast Score",
            "✨ Enhanced Script",
            "🎬 Visual Pacing Map",
            "🤖 Master Prompt (Auto-Injected)",
            "📈 SEO Caption & Alt Text",
        ]
    )

    with t1:
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric(
                "Reel Blast Score",
                f"{res['blast_after']}/100",
                f"+{res['blast_delta']} pts (was {res['blast_before']})",
            )
        with m2:
            st.metric(
                "Hook Score / Skip Rate",
                f"{enh_hook['score']}/100",
                enh_hook["projected_skip_rate"].split(" (")[0],
            )
        with m3:
            st.metric("SEO Score", f"{seo_sr['score']}/100", f"{seo_sr['hashtag_count']}/5 hashtags")
        with m4:
            st.metric("Est. Duration", f"{enh['estimated_duration_sec']}s", f"{enh['enhanced_words']} words")

        st.subheader("5-Lever Story Arc Breakdown (After Blast)")
        for lever, val in res["arc_after"]["breakdown"].items():
            st.write(f"• **{lever}:** {val}")

    with t2:
        st.subheader("✨ Enhanced Story Script")
        st.code(enh["enhanced_script"], language="text", wrap_lines=True)
        st.download_button(
            label="📥 Download enhanced_story.txt",
            data=enh["enhanced_script"],
            file_name="enhanced_story.txt",
            mime="text/plain",
        )
        if enh["changes_made"]:
            st.subheader("🔍 Exact Upgrades Applied")
            for ch in enh["changes_made"]:
                st.markdown(f"- {ch}")

    with t3:
        st.subheader("🎬 3–5s Visual Pacing Map")
        if res["pacing_map"]:
            df_map = pd.DataFrame(res["pacing_map"]).rename(
                columns={
                    "beat_no": "Beat",
                    "time_range": "Time",
                    "text": "Line",
                    "camera_and_mood": "Camera & Lighting",
                }
            )
            st.dataframe(df_map, use_container_width=True, hide_index=True)

    with t4:
        st.subheader("🤖 Master Prompt (Auto-Injected)")
        # Build segments from pacing_map for Section 5
        segs = []
        for b in res["pacing_map"]:
            parts = b["time_range"].replace("s", "").split("–")
            segs.append(
                {
                    "start": float(parts[0].strip()),
                    "end": float(parts[1].strip()),
                    "text": b["text"],
                }
            )
        master_prompt = build_master_prompt_from_transcript(
            transcript=enh["enhanced_script"],
            segments=segs,
            duration_sec=enh["estimated_duration_sec"],
            story_title=st.session_state.get("blast_topic", "PuranicTales Story"),
            epic_source=st.session_state.get("blast_epic", "Indian Mythology"),
        )
        st.code(master_prompt, language="markdown")
        st.download_button(
            label="📥 Download master_prompt_ready.txt",
            data=master_prompt,
            file_name="master_prompt_ready.txt",
            mime="text/plain",
        )

    with t5:
        st.subheader("📈 Ready-to-Post SEO Caption")
        st.code(seo["caption"], language="text", wrap_lines=True)
        st.subheader("🖼️ Instagram Alt Text")
        st.code(seo["alt_text"], language="text", wrap_lines=True)

pending_p6 = st.session_state.get("p6_pending_chars", [])
if pending_p6:
    st.markdown("---")
    st.subheader("🔍 New Character Candidates (Review Before Adding)")
    sel_p6 = st.multiselect(
        "Select real characters to add to `data/characters.json`",
        options=[c["name"] for c in pending_p6],
        default=[],
        key="p6_pending_select",
    )
    if st.button("💾 Save Selected to characters.json", key="p6_save_pending"):
        to_save = [c for c in pending_p6 if c["name"] in sel_p6]
        added = save_approved_characters(to_save)
        st.success(f"Saved {added} character(s) to `data/characters.json`!")
