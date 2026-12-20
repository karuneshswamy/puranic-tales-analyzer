"""Hook Analyzer (< 30% Skip Rate Target) & 30% Story Trimmer — 100% Local, Zero API Keys."""

from __future__ import annotations

import streamlit as st
from analyzer.hook_analyzer import analyze_full_story, generate_rewritten_hooks

st.set_page_config(page_title="Hook Analyzer & Story Trimmer", page_icon="🎯", layout="wide")

st.title("🎯 Hook Analyzer (< 30% Skip Target) & 30% Story Trimmer")
st.caption("100% local Roman Hinglish NLP/regex scoring • Extracts 0–3s hook & trims filler by ~30%")

script_text = st.text_area(
    "Full Story Script (Roman Hinglish)",
    height=220,
    placeholder="Paste your full Hinglish Reel script here...",
)

c1, c2, c3 = st.columns([1.2, 1, 1])
with c1:
    visual_framing = st.selectbox(
        "First-Frame Visual Framing",
        options=["Tight Close-up", "Medium Two-Shot", "Wide / Crowded Group", "Dark Silhouette"],
        index=0,
    )
with c2:
    has_gold_contrast = st.checkbox("Warm Gold Contrast / Rim Light (#FFD21F)", value=True)
with c3:
    target_reduction_pct = st.slider("Target Reduction (%)", min_value=15, max_value=45, value=30, step=5)

topic_input = st.text_input(
    "Optional Reel Topic / Character (auto-fills rewritten hook templates)",
    placeholder="e.g., Panchmukhi Hanuman, Kumbhakarna, Karna",
)

if st.button("🎯 Analyze Story & Trim 30%", type="primary"):
    if not script_text.strip():
        st.warning("Please paste your full story script above.")
    else:
        res = analyze_full_story(
            script_text=script_text,
            visual_framing=visual_framing,
            has_gold_contrast=has_gold_contrast,
            target_reduction=target_reduction_pct / 100.0,
        )
        hook_res = res["hook_result"]

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Hook Score", f"{hook_res['score']}/100")
        with m2:
            st.metric("Projected Skip Rate", hook_res["projected_skip_rate"].split(" (")[0])
        with m3:
            st.metric("Original Words / Est. Sec", f"{res['original_words']}w / {res['estimated_duration_sec']}s")
        with m4:
            st.metric(
                "Trimmed Words / Est. Sec",
                f"{res['compressed_words']}w / {res['compressed_duration_sec']}s",
                f"-{res['reduction_pct']}%",
            )

        if hook_res["grade"] == "PASS (<30%)":
            st.success(f"✅ {hook_res['grade']} — Strong 0–3s hook!")
        elif hook_res["grade"] == "NEEDS TWEAK":
            st.warning(f"⚠️ {hook_res['grade']}")
        else:
            st.error(f"🔴 {hook_res['grade']}")

        st.info(f"**Detected 0–3s Hook:** {res['detected_hook']}")
        with st.expander("5-Dimension Hook Breakdown", expanded=False):
            for dim, val in hook_res["breakdown"].items():
                st.write(f"• **{dim}:** {val}")

        st.subheader("✂️ 30% Shorter Story Script")
        st.code(res["compressed_script"], language="text", wrap_lines=True)
        st.download_button(
            label="📥 Download Trimmed Story (.txt)",
            data=res["compressed_script"],
            file_name="trimmed_story.txt",
            mime="text/plain",
        )

        with st.expander(f"Lines / Fillers Removed ({len(res['removed_lines'])})", expanded=False):
            if res["removed_lines"]:
                for line in res["removed_lines"]:
                    st.markdown(f"- ~~{line}~~")
            else:
                st.write("No extra filler lines needed to be removed.")

        if hook_res["score"] < 80:
            st.markdown("---")
            st.subheader("🔧 How to Drop Skip Rate Below 30%")
            if hook_res["issues"]:
                st.markdown("**Exact Issues Found:**")
                for iss in hook_res["issues"]:
                    st.markdown(f"- {iss}")

            st.markdown("**3 Local Rewritten Hook Options:**")
            for h in generate_rewritten_hooks(topic_input or "is katha"):
                st.markdown(f"- {h}")

            st.markdown("**Copyable Hook Fix Prompt:**")
            st.code(hook_res["fix_prompt"], language="markdown")
