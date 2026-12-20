"""Hook Analyzer (< 30% Skip Rate Target) — 100% Local, Zero API Keys."""

from __future__ import annotations

import streamlit as st
from analyzer.hook_analyzer import analyze_hook, generate_rewritten_hooks

st.set_page_config(page_title="Hook Analyzer (<30% Skip Target)", page_icon="🎯", layout="wide")

st.title("🎯 Hook Analyzer (< 30% Skip Rate Target)")
st.caption("100% local Roman Hinglish NLP/regex scoring • Tuned for @puranic._tales 0–3s retention")

hook_text = st.text_area(
    "Opening Hook Text (0–3s, Roman Hinglish)",
    height=100,
    placeholder="e.g., Ravan se bhi khatarnak ek rakshas tha—jise maarne ke liye 5 diye ek saath bujhane the.",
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
    duration_sec = st.slider("Hook Duration (seconds)", min_value=1.5, max_value=6.0, value=3.0, step=0.1)

topic_input = st.text_input(
    "Optional Reel Topic / Character (auto-fills rewritten hook templates)",
    placeholder="e.g., Panchmukhi Hanuman, Kumbhakarna, Karna",
)

if st.button("🎯 Analyze Hook (< 30% Skip Target)", type="primary"):
    if not hook_text.strip():
        st.warning("Please enter your 0–3s opening hook text above.")
    else:
        res = analyze_hook(
            hook_text=hook_text,
            visual_framing=visual_framing,
            has_gold_contrast=has_gold_contrast,
            duration_sec=float(duration_sec),
        )

        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Hook Score", f"{res['score']}/100")
        with m2:
            st.metric("Projected Skip Rate (Heuristic)", res["projected_skip_rate"].split(" (")[0])
        with m3:
            if res["grade"] == "PASS (<30%)":
                st.success(f"✅ {res['grade']}")
            elif res["grade"] == "NEEDS TWEAK":
                st.warning(f"⚠️ {res['grade']}")
            else:
                st.error(f"🔴 {res['grade']}")

        st.subheader("5-Dimension Breakdown")
        for dim, val in res["breakdown"].items():
            st.write(f"• **{dim}:** {val}")

        if res["score"] < 80:
            st.markdown("---")
            st.subheader("🔧 How to Drop Skip Rate Below 30%")
            if res["issues"]:
                st.markdown("**Exact Issues Found:**")
                for iss in res["issues"]:
                    st.markdown(f"- {iss}")

            st.markdown("**3 Local Rewritten Hook Options:**")
            for h in generate_rewritten_hooks(topic_input or "is katha"):
                st.markdown(f"- {h}")

            st.markdown("**Copyable Fix Prompt:**")
            st.code(res["fix_prompt"], language="markdown")
