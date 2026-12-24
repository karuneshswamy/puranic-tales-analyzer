"""Shared mobile-responsive CSS helper for PuranicTales Streamlit pages."""

from __future__ import annotations

import streamlit as st


def inject_mobile_css() -> None:
    """Inject mobile-first responsive CSS using stable data-testid selectors."""
    st.markdown(
        """
        <style>
        @media (max-width: 768px) {
            html, body, [data-testid="stAppViewContainer"] {
                overflow-x: hidden !important;
            }
            .block-container {
                padding: 2.75rem 0.85rem 2.25rem 0.85rem !important;
                max-width: 100% !important;
            }
            button[kind], [data-testid="stDownloadButton"] button, [data-testid="stFileUploader"] button {
                min-height: 44px !important;
                padding: 0.55rem 0.85rem !important;
            }
            [data-testid="stCheckbox"], [data-testid="stRadio"] {
                gap: 0.5rem !important;
            }
            input, textarea, [data-baseweb="select"], [data-baseweb="input"] {
                font-size: 16px !important;
            }
            textarea {
                max-height: 320px !important;
            }
            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
                gap: 0.5rem !important;
            }
            [data-testid="stColumn"] {
                min-width: 45% !important;
            }
            [data-testid="stMetricValue"] {
                font-size: 1.35rem !important;
            }
            [data-testid="stCodeBlock"] pre {
                white-space: pre-wrap !important;
                word-break: break-word !important;
                font-size: 12.5px !important;
                max-height: 360px !important;
            }
            audio, video, img {
                max-width: 100% !important;
                height: auto !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
