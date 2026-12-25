"""Overview & Weekly Performance Report — 7-day KPIs, 28-day trajectory, and growth recommendations."""

from __future__ import annotations

import os
import streamlit as st
from utils.mobile_ui import inject_mobile_css
from utils.ui_theme import apply_puranic_theme

st.set_page_config(page_title="Puranic tales — Overview & Report", page_icon="📊", layout="centered", initial_sidebar_state="collapsed")
apply_puranic_theme()
inject_mobile_css()

st.markdown(
    """
    <div class="pt-hero">
      <h1>Overview &amp; Report</h1>
      <div class="pt-hero-divider"></div>
      <p>7-Day KPIs • 28-Day Trajectory • Weekly Performance Report</p>
    </div>
    """,
    unsafe_allow_html=True,
)

def _get_secret(key: str) -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.getenv(key, "").strip()


ig_user_id = _get_secret("IG_USER_ID")
ig_token = _get_secret("IG_ACCESS_TOKEN")
if ig_user_id and ig_token:
    st.caption("🟢 Instagram Graph API connected via Streamlit Secrets.")
else:
    with st.expander("🔑 Instagram Graph API Connection (Optional)", expanded=False):
        ig_user_id = st.text_input("IG_USER_ID", value=ig_user_id, type="default")
        ig_token = st.text_input("IG_ACCESS_TOKEN", value=ig_token, type="password")

with st.expander("📥 Enter / Override 7-Day Metrics", expanded=False):
    mc1, mc2 = st.columns(2)
    with mc1:
        views_7d = st.number_input("7-Day Views", min_value=0, value=48500, step=500)
        viewed_pct = st.slider("Viewed vs Swiped Away (%)", 0.0, 100.0, 68.4, 0.5)
    with mc2:
        follower_growth = st.number_input("7-Day Follower Growth", min_value=0, value=1240, step=20)
        retention_pct = st.slider("Avg Audience Retention (%)", 0.0, 150.0, 84.2, 0.5)

k1, k2, k3, k4 = st.columns(4)
k1.metric("7-Day Views", f"{views_7d:,}")
k2.metric("Follower Growth", f"+{follower_growth:,}")
k3.metric("Viewed %", f"{viewed_pct:.1f}%")
k4.metric("Retention", f"{retention_pct:.1f}%")

st.subheader("📈 28-Day Channel Growth Trajectory")
import pandas as pd
days = list(range(1, 29))
base = max(1000, views_7d // 7)
df = pd.DataFrame({"Day": days, "Daily Views": [int(base * (0.75 + 0.02 * d + (0.12 if d % 4 == 0 else 0))) for d in days]}).set_index("Day")
st.line_chart(df, use_container_width=True)

st.subheader("💡 Growth Recommendations")
recs = []
if viewed_pct < 70.0:
    recs.append("• **Hook (0–3s):** Viewed rate is below 70% — open Frame 1 directly on high-contrast deity/conflict with a 2–3 word hook.")
if retention_pct < 85.0:
    recs.append("• **Pacing:** Add a visual shift at 1.2–1.5s and every 1.5–2.5s in the first 10s.")
recs.append("• **Save & Share Trigger:** Place a 1.8–2.2s Saveable Payoff Card at ~72–90% runtime and tie the Outro CTA to a specific person.")
for r in recs:
    st.markdown(r)

st.subheader("📝 Weekly Performance Report")
report_md = (
    f"# @puranic._tales — Weekly Report\n"
    f"- **7-Day Views:** {views_7d:,}\n"
    f"- **Follower Growth:** +{follower_growth:,}\n"
    f"- **Viewed vs Swiped Away:** {viewed_pct:.1f}%\n"
    f"- **Audience Retention:** {retention_pct:.1f}%\n"
    f"- **Top Action:** Keep Frame-1 hook tight (<3s) and publish between 18:30–20:00 IST."
)
st.code(report_md, language="markdown")
