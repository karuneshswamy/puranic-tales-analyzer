"""Shared dark-editorial SaaS design system helpers for PuranicTales."""

from __future__ import annotations

import json
import pathlib
import streamlit as st
import streamlit.components.v1 as components

_THEME_CSS_PATH = pathlib.Path(__file__).resolve().parent.parent / "assets" / "theme.css"

_LUCIDE_ICONS = {
    "chart": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "sparkles": '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
    "film": '<rect x="2" y="2" width="20" height="20" rx="2.18"/><line x1="7" y1="2" x2="7" y2="22"/><line x1="17" y1="2" x2="17" y2="22"/><line x1="2" y1="12" x2="22" y2="12"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "lightbulb": '<path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/>',
    "sliders": '<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/>',
}


@st.cache_data(show_spinner=False)
def _load_theme_css() -> str:
    try:
        return _THEME_CSS_PATH.read_text(encoding="utf-8")
    except OSError:
        return ""


def render_sidebar_brand() -> None:
    """Render branded PURANIC TALES wordmark & Studio v2 badge in the sidebar."""
    st.sidebar.markdown(
        """
        <div class="pt-sidebar-brand">
          <div class="pt-sidebar-wordmark">PURANIC TALES</div>
          <span class="pt-studio-pill">Studio v2</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def apply_puranic_theme() -> None:
    """Load assets/theme.css and render sidebar branding once per page run."""
    css = _load_theme_css()
    if css:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    render_sidebar_brand()


def section_heading(icon: str, title: str) -> None:
    """Render a clean section heading with a Lucide-style inline monochrome SVG icon."""
    path = _LUCIDE_ICONS.get(icon, _LUCIDE_ICONS["sparkles"])
    svg = (
        f'<svg width="17" height="17" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{path}</svg>'
    )
    st.markdown(
        f'<div class="pt-section-head">{svg}<span>{title}</span></div>',
        unsafe_allow_html=True,
    )


def render_editorial_hero(title: str, subtitle: str, live_status: str = "", eyebrow: str = "@puranic._tales") -> None:
    """Render an executive hero strip with subtle editorial gradient and optional live pulse pill."""
    status_html = (
        f'<div class="pt-hero-strip-right"><span class="pt-status-pill">'
        f'<span class="pt-live-dot"></span>{live_status}</span></div>'
        if live_status
        else ""
    )
    st.markdown(
        f"""
        <div class="pt-hero-strip">
          <div class="pt-hero-strip-left">
            <div class="pt-hero-eyebrow">{eyebrow}</div>
            <div class="pt-hero-title">{title}</div>
            <div class="pt-hero-sub">{subtitle}</div>
          </div>
          {status_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, delta: str = "", tone: str = "good") -> None:
    """Render an elevated bento KPI card with tabular numerals and status pill badge."""
    cls = "pt-delta-good" if tone == "good" else "pt-delta-warn"
    delta_html = f'<span class="pt-kpi-delta {cls}">{delta}</span>' if delta else ""
    st.markdown(
        f"""
        <div class="pt-kpi-card">
          <div class="pt-kpi-label">{label}</div>
          <div class="pt-kpi-value">{value}</div>
          {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_copy_button(text: str, label: str = "Copy Report") -> None:
    """Render a lightweight client-side Copy button matching the dark-editorial theme."""
    payload = json.dumps(text)
    components.html(
        f"""
        <div style="margin:0;padding:0;background:transparent;">
          <button id="ptCopyBtn"
            style="font-family:Inter,-apple-system,sans-serif;font-size:13px;font-weight:600;
                   padding:7px 14px;border-radius:8px;cursor:pointer;
                   background:#10141D;color:#F5D061;
                   border:1px solid rgba(245,208,97,0.32);transition:opacity 0.18s ease;">
            {label}
          </button>
        </div>
        <script>
          const btn = document.getElementById('ptCopyBtn');
          btn.addEventListener('click', async () => {{
            try {{
              await navigator.clipboard.writeText({payload});
              btn.textContent = 'Copied';
              setTimeout(() => btn.textContent = {json.dumps(label)}, 1600);
            }} catch (e) {{
              btn.textContent = 'Copy failed';
              setTimeout(() => btn.textContent = {json.dumps(label)}, 1600);
            }}
          }});
        </script>
        """,
        height=44,
    )
