"""Reels Tracker & Inspect/Optimize Drawer for @puranic._tales."""

from __future__ import annotations

import json
import os
import re
import urllib.request
import streamlit as st
from utils.mobile_ui import inject_mobile_css
from utils.ui_theme import apply_puranic_theme

st.set_page_config(page_title="Puranic tales — Reels Tracker", page_icon="🎬", layout="wide", initial_sidebar_state="collapsed")
apply_puranic_theme()
inject_mobile_css()


def _detect_pillar(caption: str) -> str:
    t = (caption or "").lower()
    if any(w in t for w in ("vishnu", "krishna", "narayan", "hari")):
        return "Vishnu & Avatars"
    if any(w in t for w in ("ram", "sita", "hanuman", "ravan", "samudra")):
        return "Ramayana Lore"
    if any(w in t for w in ("shiv", "mahadev", "shankar", "neelkanth")):
        return "Shiva & Shakti"
    return "Puranic Wisdom"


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


def _get_secret(key: str) -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.getenv(key, "").strip()


# Top Header Bar
h1, h2, h3 = st.columns([3, 1.2, 1.2])
with h1:
    st.markdown("### 🎬 Reels Tracker `INSTAGRAM REELS`")
    st.caption("Official Meta Instagram Graph API • Organic Growth • Inspect & Optimize")
with h2:
    ig_id = _get_secret("IG_USER_ID") or st.session_state.get("rt_ig_id", "")
    ig_tok = _get_secret("IG_ACCESS_TOKEN") or st.session_state.get("rt_ig_tok", "")
    sync_clicked = st.button("🔄 Incremental Sync", use_container_width=True)
with h3:
    if ig_id and ig_tok:
        st.success("Instagram Connected")
    else:
        st.warning("Not Connected")

if not (ig_id and ig_tok):
    with st.expander("🔑 Meta Graph API Credentials", expanded=True):
        ig_id = st.text_input("IG_USER_ID", value=ig_id, key="rt_ig_id")
        ig_tok = st.text_input("IG_ACCESS_TOKEN", value=ig_tok, type="password", key="rt_ig_tok")

if sync_clicked:
    if not ig_id or not ig_tok:
        st.warning("Add IG_USER_ID and IG_ACCESS_TOKEN in Streamlit Secrets.")
    else:
        url = (
            f"https://graph.facebook.com/v21.0/{ig_id}/media"
            f"?fields=id,caption,media_type,permalink,timestamp,like_count,comments_count&limit=25&access_token={ig_tok}"
        )
        try:
            with urllib.request.urlopen(url, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8")).get("data", [])
            st.session_state["rt_live_reels"] = [m for m in data if m.get("media_type") in ("VIDEO", "REELS", None)]
            st.success(f"Synced {len(st.session_state['rt_live_reels'])} Reels from Instagram Graph API.")
        except Exception as exc:
            st.error(f"Graph API sync failed: {exc}")

# Search & Filter Row
f1, f2, f3 = st.columns([2.5, 1.2, 1.2])
with f1:
    search_q = st.text_input("Search Reels", placeholder="Search uploaded Reels by hook, caption, or tag...", label_visibility="collapsed")
with f2:
    pillar_filter = st.selectbox("Pillar", ["All Mythology Pillars", "Vishnu & Avatars", "Ramayana Lore", "Shiva & Shakti", "Puranic Wisdom"], label_visibility="collapsed")
with f3:
    sort_by = st.selectbox("Sort", ["Most Recent", "Most Likes", "Lowest SEO"], label_visibility="collapsed")

reels = st.session_state.get("rt_live_reels", [])
filtered = []
for r in reels:
    cap = r.get("caption") or ""
    pil = _detect_pillar(cap)
    sc, _ = _score_caption(cap)
    if search_q and search_q.lower() not in cap.lower():
        continue
    if pillar_filter != "All Mythology Pillars" and pil != pillar_filter:
        continue
    filtered.append({**r, "_pillar": pil, "_seo": sc})

if sort_by == "Most Likes":
    filtered.sort(key=lambda x: x.get("like_count", 0), reverse=True)
elif sort_by == "Lowest SEO":
    filtered.sort(key=lambda x: x["_seo"])

# Reels Table
if filtered:
    for r in filtered[:15]:
        hook = (r.get("caption") or "(no caption)").splitlines()[0][:58]
        c_hook, c_likes, c_seo, c_act = st.columns([3.2, 1.2, 1.0, 1.3])
        with c_hook:
            st.markdown(f"**{hook}**  \n`{r['_pillar']}`")
        with c_likes:
            st.markdown(f"❤️ {r.get('like_count', 0)} • 💬 {r.get('comments_count', 0)}")
        with c_seo:
            st.markdown(f"**{r['_seo']}/100**")
        with c_act:
            if st.button("✨ Inspect & Optimize", key=f"insp_{r['id']}", use_container_width=True):
                st.session_state["rt_selected_reel"] = r
        st.divider()
else:
    st.info("Click **🔄 Incremental Sync** above to load your Instagram Reels, or paste any caption below.")

# Inspect & Optimize Drawer
sel = st.session_state.get("rt_selected_reel")
if sel:
    st.subheader("🔎 Inspect & Optimize")
    sel_cap = sel.get("caption") or ""
    sel_sc, sel_hints = _score_caption(sel_cap)
    st.caption(f"Published {sel.get('timestamp', '')[:19]} • SEO Score {sel_sc}/100")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Likes", str(sel.get("like_count", 0)))
    k2.metric("Comments", str(sel.get("comments_count", 0)))
    k3.metric("SEO Score", f"{sel_sc}/100")
    k4.metric("Pillar", sel.get("_pillar", "Puranic"))

    viewed_in = st.number_input("Import Studio Viewed %", min_value=0.0, max_value=100.0, value=68.0, step=0.5)
    st.progress(min(1.0, viewed_in / 100.0), text=f"Viewed {viewed_in:.1f}%  |  Swiped {100.0 - viewed_in:.1f}%")

    if st.button("✨ Generate AI SEO Optimization", type="primary", use_container_width=True):
        first_line = (sel_cap.splitlines()[0] if sel_cap else "Kya aap jaante hain is Pauranik katha ka asal sach?")[:95]
        opt_cap = (
            f"{first_line}\n\n"
            "Ise save karein aur kisi apne ko DM mein share karein.\n"
            "Roz aisi hi Puranic Tales ke liye @puranic._tales ko follow karein.\n\n"
            "#PuranicTales #IndianMythology #SanatanDharma #MythologyReels"
        )
        opt_sc, _ = _score_caption(opt_cap)
        st.session_state["rt_opt_pkg"] = {"title": first_line, "caption": opt_cap, "score": opt_sc}

    if st.session_state.get("rt_opt_pkg"):
        pkg = st.session_state["rt_opt_pkg"]
        st.success(f"**AI Optimized Package (Puranic Tales)** — SEO Score: **{pkg['score']}/100**")
        st.text_input("Recommended Title", value=pkg["title"])
        st.code(pkg["caption"], language="text")
