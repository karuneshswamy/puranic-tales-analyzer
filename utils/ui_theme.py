"""Shared dark-and-gold UI theme for PuranicTales Streamlit dashboard."""

from __future__ import annotations

import streamlit as st


def apply_puranic_theme() -> None:
    """Inject sleek obsidian-and-gold CSS with GPU-only transitions."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;500;600&display=swap');

        :root {
            --pt-bg: #0B0D12;
            --pt-surface: #12161F;
            --pt-gold: #D4AF37;
            --pt-gold-soft: #E5C76B;
            --pt-ivory: #F4F1EA;
            --pt-muted: #9AA3B2;
        }

        html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background-color: var(--pt-bg) !important;
            color: var(--pt-ivory);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            scroll-behavior: smooth;
            -webkit-overflow-scrolling: touch;
            overflow-x: clip;
        }

        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 2.5rem !important;
        }

        #MainMenu, footer { visibility: hidden; }

        @keyframes fadeUp {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .pt-hero, [data-testid="stExpander"], [data-testid="stForm"], .stCodeBlock {
            animation: fadeUp 0.42s cubic-bezier(0.22, 1, 0.36, 1) both;
        }

        .pt-hero {
            background: var(--pt-surface);
            border: 1px solid rgba(212, 175, 55, 0.22);
            border-radius: 14px;
            padding: 1.4rem 1.5rem;
            text-align: center;
            margin-bottom: 1.25rem;
        }
        .pt-hero h1 {
            font-family: 'Cinzel', Georgia, serif !important;
            color: var(--pt-ivory);
            font-size: 2.0rem;
            letter-spacing: 0.12em;
            margin: 0;
        }
        .pt-hero-divider {
            width: 72px;
            height: 1px;
            background: var(--pt-gold);
            margin: 0.5rem auto;
        }
        .pt-hero p {
            color: var(--pt-muted);
            font-size: 0.88rem;
            letter-spacing: 0.05em;
            margin: 0;
        }

        .stButton > button, [data-testid="stExpander"] summary, [data-testid="stPageLink-NavLink"] {
            transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.25s ease, box-shadow 0.25s ease !important;
        }
        .stButton > button:hover, [data-testid="stExpander"] summary:hover {
            transform: translateY(-2px);
            border-color: rgba(212, 175, 55, 0.55) !important;
            box-shadow: 0 6px 18px rgba(212, 175, 55, 0.12) !important;
        }

        textarea:focus, input:focus {
            border-color: var(--pt-gold) !important;
            box-shadow: 0 0 0 1px rgba(212, 175, 55, 0.45) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
