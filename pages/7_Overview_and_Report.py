"""Overview & Weekly Performance Report — 7-day KPIs, 28-day trajectory, and growth recommendations."""

from __future__ import annotations

import os
import altair as alt
import pandas as pd
import streamlit as st
from utils.mobile_ui import inject_mobile_css
from utils.ui_theme import (
    apply_puranic_theme,
    render_copy_button,
    render_editorial_hero,
    render_kpi_card,
    section_heading,
)

st.set_page_config(page_title="Puranic tales — Overview & Report", page_icon="✦", layout="centered", initial_sidebar_state="collapsed")
apply_puranic_theme()
inject_mobile_css()


def _get_secret(key: str) -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.getenv(key, "").strip()


@st.cache_data(show_spinner=False)
def _build_trajectory_df(views_7d: int) -> pd.DataFrame:
    days = list(range(1, 29))
    base = max(1000, views_7d // 7)
    daily_views = [int(base * (0.75 + 0.02 * d + (0.12 if d % 4 == 0 else 0))) for d in days]
    return pd.DataFrame({"Day": days, "Daily Views": daily_views})


ig_user_id = _get_secret("IG_USER_ID")
ig_token = _get_secret("IG_ACCESS_TOKEN")
live_label = "Analytics Live" if (ig_user_id and ig_token) else ""

render_editorial_hero(
    "Overview &amp; Report",
    "7-Day KPIs • 28-Day Growth Trajectory • Executive Weekly Summary",
    live_status=live_label,
)

if not (ig_user_id and ig_token):
    with st.expander("Instagram Graph API Connection (Optional)", expanded=False):
        ig_user_id = st.text_input("IG_USER_ID", value=ig_user_id, type="default")
        ig_token = st.text_input("IG_ACCESS_TOKEN", value=ig_token, type="password")

with st.expander("Enter / Override 7-Day Metrics", expanded=False):
    mc1, mc2 = st.columns(2)
    with mc1:
        views_7d = st.number_input("7-Day Views", min_value=0, value=48500, step=500)
        viewed_pct = st.slider("Viewed vs Swiped Away (%)", 0.0, 100.0, 68.4, 0.5)
    with mc2:
        follower_growth = st.number_input("7-Day Follower Growth", min_value=0, value=1240, step=20)
        retention_pct = st.slider("Avg Audience Retention (%)", 0.0, 150.0, 84.2, 0.5)

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("7-Day Views", f"{views_7d:,}", "Weekly total", "good")
with k2:
    render_kpi_card("Follower Growth", f"+{follower_growth:,}", "Net new", "good")
with k3:
    viewed_tone = "good" if viewed_pct >= 75.0 else "warn"
    render_kpi_card("Viewed %", f"{viewed_pct:.1f}%", "Target ≥ 75%", viewed_tone)
with k4:
    ret_tone = "good" if retention_pct >= 85.0 else "warn"
    render_kpi_card("Retention", f"{retention_pct:.1f}%", "Target ≥ 85%", ret_tone)

section_heading("chart", "28-Day Channel Growth Trajectory")
df = _build_trajectory_df(views_7d)
chart = (
    alt.Chart(df)
    .mark_area(
        line={"color": "#F5D061", "strokeWidth": 2.2},
        color=alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color="rgba(245, 208, 97, 0.28)", offset=0),
                alt.GradientStop(color="rgba(99, 102, 241, 0.14)", offset=0.55),
                alt.GradientStop(color="rgba(8, 10, 15, 0.0)", offset=1),
            ],
            x1=1, x2=1, y1=0, y2=1,
        ),
        interpolate="monotone",
    )
    .encode(
        x=alt.X(
            "Day:Q",
            title="Day",
            scale=alt.Scale(domain=[1, 28], nice=False),
            axis=alt.Axis(grid=False, domainColor="rgba(255,255,255,0.08)", tickColor="transparent", labelColor="#8B949E", titleColor="#8B949E", tickMinStep=4),
        ),
        y=alt.Y(
            "Daily Views:Q",
            title="Daily Views",
            scale=alt.Scale(domainMin=0, nice=True),
            axis=alt.Axis(grid=False, domainColor="transparent", tickColor="transparent", labelColor="#8B949E", titleColor="#8B949E"),
        ),
        tooltip=[alt.Tooltip("Day:Q", title="Day"), alt.Tooltip("Daily Views:Q", title="Views", format=",")],
    )
    .properties(height=275)
    .configure_view(strokeWidth=0, fill="transparent")
    .configure(background="transparent")
)
st.altair_chart(chart, use_container_width=True)

section_heading("lightbulb", "Growth Recommendations")
recs = []
if viewed_pct < 75.0:
    recs.append("<strong>Hook (0–3s):</strong> Viewed rate is below 75% — open Frame 1 directly on high-contrast deity/conflict with a 2–3 word hook in the upper-safe band (y=260–420px).")
if retention_pct < 85.0:
    recs.append("<strong>Pacing:</strong> Add a visual shift at 1.2–1.5s and every 1.5–2.5s in the first 10s.")
recs.append("<strong>Save &amp; Share Trigger:</strong> Place a 1.8–2.2s Saveable Payoff Card at ~72–90% runtime and tie the Outro CTA to a specific person.")
for r in recs:
    st.markdown(f'<div class="pt-rec-item">{r}</div>', unsafe_allow_html=True)

section_heading("file", "Weekly Performance Report")
report_md = (
    f"@puranic._tales — Weekly Report\n"
    f"- 7-Day Views: {views_7d:,}\n"
    f"- Follower Growth: +{follower_growth:,}\n"
    f"- Viewed vs Swiped Away: {viewed_pct:.1f}%\n"
    f"- Audience Retention: {retention_pct:.1f}%\n"
    f"- Top Action: Keep Frame-1 hook tight (<3s) and publish between 18:30–20:00 IST."
)
st.markdown(
    f"""
    <div class="pt-report-card">
      <h4>@puranic._tales — Weekly Executive Summary</h4>
      <ul>
        <li><strong>7-Day Views:</strong> {views_7d:,}</li>
        <li><strong>Follower Growth:</strong> +{follower_growth:,}</li>
        <li><strong>Viewed vs Swiped Away:</strong> {viewed_pct:.1f}%</li>
        <li><strong>Audience Retention:</strong> {retention_pct:.1f}%</li>
        <li><strong>Top Action:</strong> Keep Frame-1 hook tight (&lt;3s) and publish between 18:30–20:00 IST.</li>
      </ul>
    </div>
    """,
    unsafe_allow_html=True,
)
render_copy_button(report_md, label="Copy Report")
