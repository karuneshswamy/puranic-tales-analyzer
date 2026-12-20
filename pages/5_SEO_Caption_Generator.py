"""Instagram SEO Caption Generator & Scorer (2026 5-Hashtag Rules) — 100% Local."""

from __future__ import annotations

import streamlit as st
from analyzer.seo_caption import generate_seo_caption, score_caption

st.set_page_config(page_title="SEO Caption Generator & Scorer", page_icon="📈", layout="wide")

st.title("📈 Instagram SEO Caption Generator & Scorer")
st.caption("100% local • Tuned for @puranic._tales • First-125-char keyword front-load & strictly max 5 hashtags")

tab1, tab2 = st.tabs(["✨ Generate SEO Caption from Story", "🔍 Score Existing Caption"])

with tab1:
    story_text = st.text_area(
        "Story Script (Roman Hinglish)",
        height=200,
        placeholder="Paste your Roman Hinglish story script here...",
    )
    c1, c2 = st.columns(2)
    with c1:
        topic = st.text_input("Reel Topic / Title (optional)", placeholder="e.g., Nachiketa & Yamraj")
        epic = st.selectbox(
            "Epic / Source",
            options=["Indian Mythology", "Mahabharata", "Ramayana", "Shiva Purana", "Upanishads", "Bhagavad Gita"],
        )
    with c2:
        primary_kw = st.text_input("Primary Keyword (optional, auto-detected if blank)", placeholder="e.g., Nachiketa")
        cta_style = st.selectbox("CTA Style", options=["Comment + Share", "Save for Later", "Follow + Comment"])

    if st.button("🚀 Generate SEO Caption & Score", type="primary"):
        if not story_text.strip() and not topic.strip():
            st.warning("Please paste a story script or enter a topic above.")
        else:
            res = generate_seo_caption(
                story_text=story_text,
                topic=topic,
                epic=epic,
                primary_keyword=primary_kw,
                cta_style=cta_style,
            )
            sr = res["score_result"]

            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric("SEO Score", f"{sr['score']}/100")
            with m2:
                st.metric("Hashtag Count", f"{sr['hashtag_count']}/5")
            with m3:
                st.metric("Keyword in First 125 Chars", "Yes" if sr["keyword_in_first_125"] else "No")
            with m4:
                if sr["score"] >= 95:
                    st.success(f"🏆 {sr['grade']} (95+)")
                elif sr["score"] >= 85:
                    st.success(f"✅ {sr['grade']}")
                elif sr["score"] >= 70:
                    st.warning(f"⚠️ {sr['grade']}")
                else:
                    st.error(f"🔴 {sr['grade']}")

            with st.expander("5-Dimension Score Breakdown", expanded=False):
                for dim, val in sr["breakdown"].items():
                    st.write(f"• **{dim}:** {val}")

            with st.expander("View All 3 Caption Variants", expanded=False):
                for cand in res.get("all_candidates", []):
                    st.markdown(f"**{cand['variant']} — {cand['score']}/100**")
                    st.code(cand["caption"], language="text", wrap_lines=True)

            st.subheader("📋 Ready-to-Post Caption")
            st.code(res["caption"], language="text", wrap_lines=True)
            st.download_button(
                label="📥 Download caption.txt",
                data=res["caption"],
                file_name="caption.txt",
                mime="text/plain",
            )

            st.subheader("🖼️ Instagram Alt Text (Advanced Settings)")
            st.code(res["alt_text"], language="text", wrap_lines=True)

with tab2:
    draft_caption = st.text_area("Paste Draft Caption", height=180, placeholder="Paste your draft Instagram caption...")
    draft_pk = st.text_input("Optional Primary Keyword", placeholder="e.g., Nachiketa")
    if st.button("🔍 Score My Caption", type="primary"):
        if not draft_caption.strip():
            st.warning("Please paste a draft caption above.")
        else:
            sr = score_caption(draft_caption, primary_keyword=draft_pk)
            m1, m2, m3 = st.columns(3)
            with m1:
                st.metric("SEO Score", f"{sr['score']}/100")
            with m2:
                st.metric("Hashtag Count", f"{sr['hashtag_count']}/5")
            with m3:
                st.metric("Keyword in First 125 Chars", "Yes" if sr["keyword_in_first_125"] else "No")

            st.subheader("5-Dimension Breakdown")
            for dim, val in sr["breakdown"].items():
                st.write(f"• **{dim}:** {val}")

            if sr["issues"]:
                st.subheader("⚠️ Issues to Fix")
                for iss in sr["issues"]:
                    st.markdown(f"- {iss}")
            else:
                st.success("✅ Clean 2026 Instagram SEO compliance!")
