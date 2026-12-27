"""Shared dark-editorial obsidian & pale-gold SaaS theme for PuranicTales."""

from __future__ import annotations

import streamlit as st

_MANDALA_SVG = (
    '<svg class="pt-hero-mandala" viewBox="0 0 240 240" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<circle cx="120" cy="120" r="108" stroke="rgba(245,208,97,0.16)" stroke-width="0.9"/>'
    '<circle cx="120" cy="120" r="82" stroke="rgba(245,208,97,0.20)" stroke-width="0.9" stroke-dasharray="3 5"/>'
    '<circle cx="120" cy="120" r="56" stroke="rgba(245,208,97,0.24)" stroke-width="1"/>'
    '<path d="M120 18 L131 96 L208 120 L131 144 L120 222 L109 144 L32 120 L109 96 Z" stroke="rgba(245,208,97,0.16)" stroke-width="0.8"/>'
    '<path d="M120 42 C142 80 142 160 120 198 C98 160 98 80 120 42 Z" stroke="rgba(245,208,97,0.15)" stroke-width="0.8"/>'
    '<path d="M42 120 C80 98 160 98 198 120 C160 142 80 142 42 120 Z" stroke="rgba(245,208,97,0.15)" stroke-width="0.8"/>'
    '<circle cx="120" cy="120" r="6" fill="rgba(245,208,97,0.35)"/>'
    '</svg>'
)


def apply_puranic_theme() -> None:
    """Inject obsidian-and-gold glassmorphism CSS with GPU-only animations."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;500;600;700&display=swap');

        :root {
            --pt-bg: #0B0D12;
            --pt-glass: rgba(255, 255, 255, 0.03);
            --pt-glass-hover: rgba(255, 255, 255, 0.055);
            --pt-border: rgba(245, 208, 97, 0.12);
            --pt-border-strong: rgba(245, 208, 97, 0.38);
            --pt-gold: #F5D061;
            --pt-gold-dim: rgba(245, 208, 97, 0.14);
            --pt-ivory: #F3F4F6;
            --pt-muted: #9CA3AF;
            --pt-green: #34D399;
            --pt-amber: #FBBF24;
            --pt-red: #F87171;
        }

        html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background-color: var(--pt-bg) !important;
            background-image:
                radial-gradient(640px 320px at 50% -60px, rgba(245, 208, 97, 0.08), transparent 70%),
                radial-gradient(480px 300px at 100% 100%, rgba(245, 208, 97, 0.04), transparent 70%);
            color: var(--pt-ivory);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            scroll-behavior: smooth;
            -webkit-overflow-scrolling: touch;
            overflow-x: clip;
        }

        [data-testid="stSidebar"] {
            background: rgba(11, 13, 18, 0.88) !important;
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border-right: 1px solid var(--pt-border) !important;
        }

        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 2.5rem !important;
        }

        #MainMenu, footer { visibility: hidden; }

        /* GPU-only micro-animations (transform + opacity only) */
        @keyframes ptFadeUp {
            from { opacity: 0; transform: translate3d(0, 10px, 0); }
            to { opacity: 1; transform: translate3d(0, 0, 0); }
        }
        @keyframes ptPulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.45; transform: scale(0.86); }
        }
        @keyframes ptSpinSlow {
            from { transform: translate(-50%, -50%) rotate(0deg); }
            to { transform: translate(-50%, -50%) rotate(360deg); }
        }

        .pt-hero, .pt-kpi-card, .pt-glass-card, .pt-report-card,
        [data-testid="stExpander"], [data-testid="stForm"], .stCodeBlock {
            animation: ptFadeUp 0.38s cubic-bezier(0.22, 1, 0.36, 1) both;
        }

        /* Editorial Top Hero Banner */
        .pt-hero {
            position: relative;
            overflow: hidden;
            background: linear-gradient(180deg, rgba(245, 208, 97, 0.06) 0%, rgba(255, 255, 255, 0.025) 100%);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--pt-border);
            border-radius: 16px;
            padding: 1.65rem 1.5rem;
            text-align: center;
            margin-bottom: 1.25rem;
        }
        .pt-hero-mandala {
            position: absolute;
            top: 50%;
            left: 50%;
            width: 280px;
            height: 280px;
            pointer-events: none;
            opacity: 0.6;
            animation: ptSpinSlow 90s linear infinite;
            will-change: transform;
        }
        .pt-hero-inner {
            position: relative;
            z-index: 1;
        }
        .pt-hero h1 {
            font-family: 'Cinzel', Georgia, serif !important;
            color: var(--pt-ivory);
            font-size: 1.95rem;
            font-weight: 700;
            letter-spacing: 0.11em;
            margin: 0;
        }
        .pt-hero-divider {
            width: 68px;
            height: 1.5px;
            background: linear-gradient(90deg, transparent, var(--pt-gold), transparent);
            margin: 0.55rem auto;
        }
        .pt-hero p {
            color: var(--pt-muted);
            font-size: 0.87rem;
            letter-spacing: 0.04em;
            margin: 0;
        }

        /* Live Status Pill + Pulsing Dot */
        .pt-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.28rem 0.72rem;
            border-radius: 999px;
            background: rgba(52, 211, 153, 0.10);
            border: 1px solid rgba(52, 211, 153, 0.26);
            color: var(--pt-green);
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.02em;
            white-space: nowrap;
        }
        .pt-live-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--pt-green);
            display: inline-block;
            animation: ptPulse 2s ease-in-out infinite;
        }
        .pt-badge-pill {
            display: inline-block;
            padding: 0.18rem 0.55rem;
            border-radius: 999px;
            background: var(--pt-gold-dim);
            border: 1px solid var(--pt-border);
            color: var(--pt-gold);
            font-size: 0.70rem;
            font-weight: 600;
            letter-spacing: 0.05em;
            vertical-align: middle;
            white-space: nowrap;
        }

        /* Animated Frosted-Glass KPI Card */
        .pt-kpi-card {
            background: var(--pt-glass);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--pt-border);
            border-radius: 14px;
            padding: 1.05rem 1.1rem;
            transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.22s ease, opacity 0.22s ease;
            margin-bottom: 0.65rem;
        }
        .pt-kpi-card:hover {
            transform: translate3d(0, -3px, 0);
            border-color: var(--pt-border-strong);
        }
        .pt-kpi-label {
            color: var(--pt-muted);
            font-size: 0.74rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.35rem;
        }
        .pt-kpi-value {
            color: var(--pt-ivory);
            font-size: 1.55rem;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
            line-height: 1.2;
        }
        .pt-kpi-delta {
            display: inline-block;
            margin-top: 0.42rem;
            padding: 0.14rem 0.50rem;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 600;
            font-variant-numeric: tabular-nums;
        }
        .pt-delta-good {
            background: rgba(52, 211, 153, 0.12);
            color: var(--pt-green);
        }
        .pt-delta-warn {
            background: rgba(251, 191, 36, 0.12);
            color: var(--pt-amber);
        }
        .pt-delta-bad {
            background: rgba(248, 113, 113, 0.12);
            color: var(--pt-red);
        }

        /* Glass Content & Report Cards */
        .pt-glass-card, .pt-report-card {
            background: var(--pt-glass);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--pt-border);
            border-radius: 14px;
            padding: 1.05rem 1.2rem;
            margin-bottom: 0.85rem;
        }
        .pt-report-card h3 {
            font-family: 'Cinzel', Georgia, serif !important;
            color: var(--pt-gold);
            font-size: 1.05rem;
            margin: 0 0 0.65rem 0;
            letter-spacing: 0.04em;
        }
        .pt-report-card ul {
            margin: 0;
            padding-left: 1.15rem;
            color: var(--pt-ivory);
            font-size: 0.92rem;
            line-height: 1.65;
        }
        .pt-rec-item {
            background: var(--pt-glass);
            border: 1px solid var(--pt-border);
            border-left: 3px solid var(--pt-gold);
            border-radius: 10px;
            padding: 0.72rem 0.95rem;
            margin-bottom: 0.55rem;
            color: var(--pt-ivory);
            font-size: 0.90rem;
            line-height: 1.5;
        }

        /* Native Streamlit Widgets Polish */
        [data-testid="stExpander"] {
            background: var(--pt-glass) !important;
            border: 1px solid var(--pt-border) !important;
            border-radius: 12px !important;
        }
        .stButton > button, [data-testid="stDownloadButton"] > button,
        [data-testid="stExpander"] summary, [data-testid="stPageLink-NavLink"] {
            transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.22s ease, opacity 0.22s ease !important;
        }
        .stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {
            transform: translate3d(0, -2px, 0);
            border-color: var(--pt-border-strong) !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #F5D061 0%, #D4AF37 100%) !important;
            color: #0B0D12 !important;
            border: none !important;
            font-weight: 600 !important;
        }
        .stButton > button[kind="primary"]:hover {
            opacity: 0.92;
        }

        /* Tabs Polish */
        [data-baseweb="tab-list"] {
            gap: 0.35rem;
            border-bottom: 1px solid var(--pt-border) !important;
        }
        [data-baseweb="tab"][aria-selected="true"] {
            color: var(--pt-gold) !important;
            border-bottom-color: var(--pt-gold) !important;
        }

        textarea:focus, input:focus {
            border-color: var(--pt-gold) !important;
            box-shadow: 0 0 0 1px rgba(245, 208, 97, 0.42) !important;
        }

        @media (max-width: 480px) {
            .pt-hero { padding: 1.25rem 1rem; }
            .pt-hero h1 { font-size: 1.48rem; letter-spacing: 0.08em; }
            .pt-hero-mandala { width: 200px; height: 200px; }
            .pt-kpi-value { font-size: 1.32rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_editorial_hero(title: str, subtitle: str, live_status: str = "") -> None:
    """Render a frosted obsidian-and-gold hero banner with inline mandala SVG."""
    status_html = (
        f'<div style="margin-top:0.7rem;"><span class="pt-status-pill">'
        f'<span class="pt-live-dot"></span>{live_status}</span></div>'
        if live_status
        else ""
    )
    st.markdown(
        f"""
        <div class="pt-hero">
          {_MANDALA_SVG}
          <div class="pt-hero-inner">
            <h1>{title}</h1>
            <div class="pt-hero-divider"></div>
            <p>{subtitle}</p>
            {status_html}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, delta: str = "", tone: str = "good") -> None:
    """Render an animated frosted-glass KPI card with tabular numerals."""
    cls = {"good": "pt-delta-good", "warn": "pt-delta-warn", "bad": "pt-delta-bad"}.get(tone, "pt-delta-good")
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
