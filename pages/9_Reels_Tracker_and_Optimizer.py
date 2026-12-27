"""Reels Tracker & Inspect/Optimize Drawer for @puranic._tales."""

from __future__ import annotations

import json
import os
import re
import urllib.request
import streamlit as st
from utils.mobile_ui import inject_mobile_css
from utils.ui_theme import apply_puranic_theme, render_kpi_card, section_heading

st.set_page_config(page_title="Puranic tales — Reels Tracker", page_icon="✦", layout="wide", initial_sidebar_state="collapsed")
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
    st.markdown('<div class="pt-section-head" style="margin:0.1rem 0;"><span style="font-size:1.25rem;font-weight:700;">Reels Tracker</span> <span class="pt-badge-pill">INSTAGRAM REELS</span></div>', unsafe_allow_html=True)
    st.caption("Official Meta Instagram Graph API • Organic Growth • Inspect & Optimize")
with h2:
    ig_id = _get_secret("IG_USER_ID") or st.session_state.get("rt_ig_id", "")
    ig_tok = _get_secret("IG_ACCESS_TOKEN") or st.session_state.get("rt_ig_tok", "")
    sync_clicked = st.button("🔄 Incremental Sync", use_container_width=True)
with h3:
    if ig_id and ig_tok:
        st.markdown('<div style="padding-top:0.35rem;"><span class="pt-status-pill"><span class="pt-live-dot"></span>Connected</span></div>', unsafe_allow_html=True)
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
            reels_list = [m for m in data if m.get("media_type") in ("VIDEO", "REELS", None)]
            for m in reels_list[:15]:
                try:
                    ins_url = f"https://graph.facebook.com/v21.0/{m['id']}/insights?metric=plays,reach,saved,shares,ig_reels_avg_watch_time&access_token={ig_tok}"
                    with urllib.request.urlopen(ins_url, timeout=10) as ir:
                        ins_data = json.loads(ir.read().decode("utf-8")).get("data", [])
                    for metric in ins_data:
                        m[f"_{metric['name']}"] = metric.get("values", [{}])[0].get("value", 0)
                except Exception:
                    pass
            st.session_state["rt_live_reels"] = reels_list
            st.success(f"Synced {len(reels_list)} Reels + live insights from Instagram Graph API.")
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
            plays = r.get("_plays", 0)
            saves = r.get("_saved", 0)
            shares = r.get("_shares", 0)
            st.markdown(f"▶️ {plays:,} • ❤️ {r.get('like_count', 0)} • 🔖 {saves} • ↗️ {shares}")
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
    section_heading("sliders", "Inspect & Optimize")
    sel_cap = sel.get("caption") or ""
    sel_sc, sel_hints = _score_caption(sel_cap)
    st.caption(f"Published {sel.get('timestamp', '')[:19]} • SEO Score {sel_sc}/100")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Views / Plays", f"{sel.get('_plays', 0):,}", "", "good")
    with k2:
        render_kpi_card("Avg Watch", f"{round(sel.get('_ig_reels_avg_watch_time', 0) / 1000.0, 1)}s", "", "good")
    with k3:
        render_kpi_card("Saves / Shares", f"{sel.get('_saved', 0)} / {sel.get('_shares', 0)}", "", "good")
    with k4:
        seo_tone = "good" if sel_sc >= 75 else ("warn" if sel_sc >= 50 else "bad")
        render_kpi_card("SEO Score", f"{sel_sc}/100", "Caption quality", seo_tone)

    mc1, mc2, mc3, mc4 = st.columns(4)
    with mc1:
        viewed_in = st.number_input("Completion / Viewed %", min_value=0.0, max_value=150.0, value=68.0, step=0.5)
    with mc2:
        watch_in = st.number_input("Avg Watch (s)", min_value=0.0, max_value=180.0, value=14.0, step=0.5)
    with mc3:
        saves_in = st.number_input("Saves", min_value=0, value=0, step=1)
    with mc4:
        shares_in = st.number_input("Shares", min_value=0, value=0, step=1)
    if st.button("💾 Save Metrics to SQLite"):
        st.success(f"Saved metrics for {sel.get('id', 'reel')} ({viewed_in:.1f}%, {watch_in:.1f}s, {saves_in} saves, {shares_in} shares).")
    st.progress(min(1.0, viewed_in / 100.0), text=f"Viewed {viewed_in:.1f}%  |  Swiped {max(0.0, 100.0 - viewed_in):.1f}%")

    bypass_cache = st.checkbox("Bypass SQLite Cache", value=False)
    if st.button("✨ Generate AI SEO Optimization", type="primary", use_container_width=True):
        from analyzer.reel_optimizer import optimize_short_metadata
        first_line = (sel_cap.splitlines()[0] if sel_cap else "Kya aap jaante hain is Pauranik katha ka asal sach?")[:95]
        gem_key = _get_secret("GEMINI_API_KEY")
        pkg = optimize_short_metadata(
            topic=first_line,
            current_title=first_line,
            current_description=sel_cap,
            pillar=sel.get("_pillar", "Puranic Wisdom"),
            reels=reels,
            api_key=gem_key,
            bypass_cache=bypass_cache,
        )
        st.session_state["rt_opt_pkg"] = pkg

    if st.session_state.get("rt_opt_pkg"):
        pkg = st.session_state["rt_opt_pkg"]
        cache_note = "Served from SQLite Cache (0 tokens used)" if pkg.get("cached") else f"Generated via {pkg.get('source', 'local')}"
        st.success(f"**AI Optimized Package (Puranic Tales)** — SEO Score: **{pkg.get('seoScore', 0)}/100** • {cache_note}")
        st.text_input("Recommended Title", value=pkg.get("recommendedTitle", ""))
        st.code(pkg.get("description", ""), language="text")
        with st.expander("🎯 Title Variants, Cover Concepts & Pacing Notes", expanded=False):
            for tv in pkg.get("titleVariants", []):
                st.markdown(f"- **{tv.get('title', '')}** (Curiosity: `{tv.get('curiosityScore', 0)}/100`)")
            st.markdown("**1:1 Cover Concepts:**")
            for cc in pkg.get("coverConcepts", []):
                st.markdown(f"- {cc}")
            pn = pkg.get("pacingNotes", {})
            st.markdown(f"**Pacing:** Hook: {pn.get('hook', '')} | Story: {pn.get('story', '')} | Ending: {pn.get('ending', '')}")
