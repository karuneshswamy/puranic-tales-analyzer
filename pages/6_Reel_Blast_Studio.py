"""Reel Blast Studio — End-to-End Pre-Publish Pipeline (100% Local, Zero API Keys)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from analyzer.story_blast import run_blast_pipeline
from analyzer.viral_batch_extractor import build_master_prompt_from_transcript

st.set_page_config(page_title="Reel Blast Studio", page_icon="🚀", layout="wide")

st.title("🚀 Reel Blast Studio — End-to-End Pre-Publish Pipeline")
st.caption("100% local • Story Arc Scorer + Hook Enhancer + 3–5s Visual Pacing Map + Master Prompt + 2026 SEO")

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

if st.button("🚀 Blast-Optimize Full Reel", type="primary"):
    if not script_text.strip():
        st.warning("Please paste your Roman Hinglish story script above.")
    else:
        st.session_state["blast_result"] = run_blast_pipeline(
            script_text=script_text,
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
