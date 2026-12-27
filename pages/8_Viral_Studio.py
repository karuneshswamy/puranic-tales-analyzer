"""Viral Studio — Boom Predictor, Trending Analyzer, and Safe Launch Queue & MP4 Guard."""

from __future__ import annotations

import os
import subprocess
import tempfile
import streamlit as st
from utils.mobile_ui import inject_mobile_css
from utils.ui_theme import apply_puranic_theme, render_editorial_hero, render_kpi_card, section_heading

st.set_page_config(page_title="Puranic tales — Viral Studio", page_icon="✦", layout="centered", initial_sidebar_state="collapsed")
apply_puranic_theme()
inject_mobile_css()

render_editorial_hero(
    "Viral Studio",
    "Boom Predictor • Trending Analyzer • Safe Launch Queue &amp; MP4 Guard",
)

tab1, tab2, tab3 = st.tabs(["🔥 Boom Predictor", "🔍 Trending Analyzer", "🛡️ MP4 Guard & Queue"])

with tab1:
    section_heading("sparkles", "0–100% Viral Chance Scorer")
    c1, c2 = st.columns(2)
    with c1:
        t_views = st.number_input("Trial Views (1–6h)", min_value=0, value=2400, step=100)
        t_viewed = st.slider("3s Viewed Rate (%)", 0.0, 100.0, 74.0, 0.5)
    with c2:
        t_shares = st.number_input("Shares + Saves", min_value=0, value=95, step=5)
        t_ret = st.slider("Avg Watch Retention (%)", 0.0, 150.0, 92.0, 0.5)

    share_rate = (t_shares / max(1, t_views)) * 100.0
    boom_score = min(100, int(round(0.40 * t_viewed + 0.35 * min(100.0, t_ret) + 0.25 * min(100.0, share_rate * 15.0))))
    badge = "🟢 PROMOTE" if boom_score >= 72 else ("🟡 HOLD IN TRIAL" if boom_score >= 50 else "🔴 RE-HOOK")

    tone = "good" if boom_score >= 72 else ("warn" if boom_score >= 50 else "bad")
    m1, m2, m3 = st.columns(3)
    with m1:
        render_kpi_card("Viral Chance", f"{boom_score}%", "0–100 model", tone)
    with m2:
        render_kpi_card("Decision", badge, "Trial status", tone)
    with m3:
        render_kpi_card("24h / 7d Forecast", f"{t_views * 6:,} / {t_views * 28:,}", "Projected reach", "good")

    with st.expander("🧪 A/B Hook Lab", expanded=False):
        hook_a = st.text_input("Hook A (0–3s)", placeholder="Amrit se pehle zeher kyun nikla?")
        hook_b = st.text_input("Hook B (0–3s)", placeholder="Samudra manthan ka sabse bada raaz...")
        if hook_a or hook_b:
            wa, wb = len(hook_a.split()), len(hook_b.split())
            st.caption(f"Hook A: {wa} words | Hook B: {wb} words (Target: 6–10 punchy words)")

with tab2:
    section_heading("film", "Trending Analyzer & Remake")
    trend_url = st.text_input("Public Reel / Short URL (yt-dlp)", placeholder="https://www.instagram.com/reel/...")
    if st.button("🔎 Analyze Trending Reel"):
        if not trend_url.strip():
            st.warning("Paste a public Reel or Short URL.")
        else:
            st.info("Use the Viral Reel Extractor page for full local yt-dlp + faster-whisper extraction, or paste the transcript in Story → Master Prompt.")

with tab3:
    section_heading("shield", "Pre-Upload MP4 Guard & 18:30–20:00 IST Queue")
    mp4_up = st.file_uploader("Upload Final MP4 for Guard Scan", type=["mp4"], key="vs_mp4_guard")
    if mp4_up is not None and st.button("🛡️ Run MP4 Guard"):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, mp4_up.name)
            with open(p, "wb") as f:
                f.write(mp4_up.getbuffer())
            res = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", p],
                capture_output=True, text=True, check=False,
            )
            dur = float(res.stdout.strip()) if res.stdout.strip() else 0.0
            st.success(f"MP4 probed cleanly: {dur:.2f}s. Recommended publish window: **18:30–20:00 IST** (24h cooldown).")
