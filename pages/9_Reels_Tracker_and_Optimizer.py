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
    ig_id = st.text_input("IG_USER_ID", value=os.getenv("IG_USER_ID", ""), key="rt_ig_id")
    ig_tok = st.text_input("IG_ACCESS_TOKEN", value=os.getenv("IG_ACCESS_TOKEN", ""), type="password", key="rt_ig_tok")
    if st.button("🔄 Sync Live Reels"):
        if not ig_id or not ig_tok:
            st.warning("Enter IG_USER_ID and IG_ACCESS_TOKEN first.")
        else:
            import json
            import urllib.request
            url = f"https://graph.facebook.com/v21.0/{ig_id}/media?fields=id,caption,media_type,permalink,timestamp,like_count,comments_count&limit=15&access_token={ig_tok}"
            try:
                with urllib.request.urlopen(url, timeout=20) as resp:
                    data = json.loads(resp.read().decode("utf-8")).get("data", [])
                st.session_state["rt_live_reels"] = [m for m in data if m.get("media_type") in ("VIDEO", "REELS", None)]
                st.success(f"Synced {len(st.session_state['rt_live_reels'])} Reels!")
            except Exception as exc:
                st.error(f"Graph API sync failed: {exc}")

if st.session_state.get("rt_live_reels"):
    st.subheader("📱 Synced Instagram Reels")
    for m in st.session_state["rt_live_reels"][:10]:
        cap_prev = (m.get("caption") or "").splitlines()[0][:60] if m.get("caption") else "(no caption)"
        st.markdown(f"**{cap_prev}** — ❤️ {m.get('like_count', 0)} • 💬 {m.get('comments_count', 0)}")
        if st.button("Load Caption into Optimizer", key=f"load_{m['id']}"):
            st.session_state["rt_loaded_cap"] = m.get("caption", "")

st.subheader("✍️ Caption Inspector & Optimizer")
raw_cap = st.text_area(
    "Paste Reel Caption to Inspect / Optimize",
    value=st.session_state.get("rt_loaded_cap", ""),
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
