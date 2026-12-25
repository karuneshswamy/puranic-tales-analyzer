"""Reels Tracker & AI Caption Optimizer for @puranic._tales."""

from __future__ import annotations

import os
import re
import streamlit as st
from utils.mobile_ui import inject_mobile_css
from utils.ui_theme import apply_puranic_theme

st.set_page_config(page_title="Puranic tales — Reels Tracker & Optimizer", page_icon="🎯", layout="centered", initial_sidebar_state="collapsed")
apply_puranic_theme()
inject_mobile_css()

st.markdown(
    """
    <div class="pt-hero">
      <h1>Reels Tracker &amp; Optimizer</h1>
      <div class="pt-hero-divider"></div>
      <p>Inspect Metrics • Optimize Captions • Live SEO Score</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("🔗 Meta Graph API Sync (Optional)", expanded=False):
    st.text_input("IG_USER_ID", value=os.getenv("IG_USER_ID", ""), key="rt_ig_id")
    st.text_input("IG_ACCESS_TOKEN", value=os.getenv("IG_ACCESS_TOKEN", ""), type="password", key="rt_ig_tok")

st.subheader("✍️ Caption Inspector & Optimizer")
raw_cap = st.text_area(
    "Paste Reel Caption to Inspect / Optimize",
    height=150,
    placeholder="Amrit se pehle zeher kyun nikla? ...\n#PuranicTales #Mahadev",
)

def _score_caption(txt: str) -> tuple[int, list[str]]:
    lines = [ln.strip() for ln in (txt or "").splitlines() if ln.strip()]
    first = lines[0] if lines else ""
    score = 0
    notes: list[str] = []
    if 10 <= len(first) <= 100:
        score += 30
    else:
        notes.append("Keep first-line hook under 100 chars.")
    if any(w in txt.lower() for w in ("save", "share", "bhejo")):
        score += 25
    else:
        notes.append("Add a Save & DM-share trigger.")
    if "puranic" in txt.lower():
        score += 20
    else:
        notes.append("Include Puranic Tales branding.")
    tags = re.findall(r"#\w+", txt)
    if 3 <= len(tags) <= 5:
        score += 25
    else:
        notes.append(f"Use 3–5 targeted hashtags (found {len(tags)}).")
    return score, notes

if raw_cap.strip():
    sc, hints = _score_caption(raw_cap)
    st.metric("Live SEO Score", f"{sc}/100")
    for h in hints:
        st.warning(h)

if st.button("✨ Optimize Caption for @puranic._tales", type="primary", use_container_width=True):
    first_line = (raw_cap.strip().splitlines()[0] if raw_cap.strip() else "Kya aap jaante hain is Pauranik katha ka asal sach?")[:95]
    optimized = (
        f"{first_line}\n\n"
        "Ise save karein aur kisi apne ko DM mein share karein.\n"
        "Roz aisi hi Puranic Tales ke liye @puranic._tales ko follow karein.\n\n"
        "#PuranicTales #IndianMythology #SanatanDharma #MythologyReels"
    )
    st.code(optimized, language="text")
