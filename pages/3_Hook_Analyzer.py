"""Story Enhancer (< 30% Skip Rate Target) — 100% Local, Zero API Keys."""

from __future__ import annotations

import streamlit as st
from analyzer.hook_analyzer import enhance_full_story, generate_rewritten_hooks

st.set_page_config(page_title="Story Enhancer (<30% Skip Target)", page_icon="🎯", layout="wide")

st.title("🎯 Story Enhancer (< 30% Skip Rate Target)")
st.caption("100% local Roman Hinglish enhancer • Preserves 100% of your plot while upgrading hook, tension & CTA")

script_text = st.text_area(
    "Full Story Script (Roman Hinglish)",
    height=220,
    placeholder="Paste your full Hinglish Reel script here...",
)

c1, c2 = st.columns([1.2, 1])
with c1:
    visual_framing = st.selectbox(
        "First-Frame Visual Framing",
        options=["Tight Close-up", "Medium Two-Shot", "Wide / Crowded Group", "Dark Silhouette"],
        index=0,
    )
with c2:
    has_gold_contrast = st.checkbox("Warm Gold Contrast / Rim Light (#FFD21F)", value=True)

topic_input = st.text_input(
    "Optional Reel Topic / Character (auto-fills rewritten hook templates)",
    placeholder="e.g., Panchmukhi Hanuman, Kumbhakarna, Karna",
)

if st.button("🎯 Analyze & Enhance Story (< 30% Skip Target)", type="primary"):
    if not script_text.strip():
        st.warning("Please paste your full story script above.")
    else:
        res = enhance_full_story(
            script_text=script_text,
            visual_framing=visual_framing,
            has_gold_contrast=has_gold_contrast,
            topic=topic_input,
        )
        hook_res = res["hook_result"]
        enh_res = res["enhanced_hook_result"]
        delta = res["score_delta"]

        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric(
                "Original Hook Score (Before)",
                f"{hook_res['score']}/100",
                hook_res["projected_skip_rate"].split(" (")[0],
            )
        with m2:
            st.metric(
                "Enhanced Hook Score (After)",
                f"{enh_res['score']}/100",
                f"+{delta} pts | {enh_res['projected_skip_rate'].split(' (')[0]}",
            )
        with m3:
            st.metric("Words / Est. Duration", f"{res['enhanced_words']}w / {res['estimated_duration_sec']}s")

        h_col1, h_col2 = st.columns(2)
        with h_col1:
            st.warning(f"**Original Line:**\n\n{res['detected_hook']}")
        with h_col2:
            st.success(f"**Winning 90+ Hook:**\n\n{res['upgraded_hook']}")

        if res.get("ranked_hooks"):
            with st.expander("🎯 Real Audience Hook Test (4 Candidates Ranked)", expanded=True):
                for r_idx, cand in enumerate(res["ranked_hooks"], start=1):
                    st.markdown(
                        f"**{r_idx}. [{cand['archetype']}] — {cand['score']}/100** "
                        f"*(Audience: {cand['audience_score']}/100)*\n"
                        f"> {cand['hook']}\n"
                        f"*{cand['verdict']}*"
                    )
        with st.expander("5-Dimension Hook Breakdown", expanded=False):
            for dim, val in hook_res["breakdown"].items():
                st.write(f"• **{dim}:** {val}")

        st.subheader("✨ Enhanced Story Script (Full Plot Preserved)")
        st.code(res["enhanced_script"], language="text", wrap_lines=True)
        st.download_button(
            label="📥 Download Enhanced Story (.txt)",
            data=res["enhanced_script"],
            file_name="enhanced_story.txt",
            mime="text/plain",
        )

        st.subheader("🔍 What Was Enhanced")
        st.write(f"• **Visual Direction:** {res['visual_direction']}")
        if res["changes_made"]:
            for ch in res["changes_made"]:
                st.markdown(f"- {ch}")
        else:
            st.write("• Opening hook, transitions, and CTA already look strong!")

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
            st.code(res["fix_prompt"], language="markdown")
