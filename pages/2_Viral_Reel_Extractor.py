"""100K+ Viral Reel Batch Extractor — Dedicated Streamlit Multipage."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from analyzer.viral_batch_extractor import (
    INDEX_CSV,
    build_claude_rewrite_prompt,
    extract_viral_reels,
    load_viral_index,
)

st.set_page_config(page_title="100K+ Viral Reel Extractor", page_icon="🔥", layout="wide")

st.title("🔥 100K+ Viral Reel Batch Extractor")
st.caption("100% local & API-key-free (`yt-dlp` + `faster-whisper` + `ffmpeg`) • Saves to `data/viral_vault/`")

mode = st.radio("Extraction Mode", options=["Batch URLs", "Creator Handle"], horizontal=True)

urls_list: list[str] = []
creator_handle = ""
cookies_path: str | None = None

if mode == "Batch URLs":
    urls_text = st.text_area(
        "Public Instagram Reel URLs (one per line)",
        height=120,
        placeholder="https://www.instagram.com/reel/...\nhttps://www.instagram.com/reel/...",
    )
    urls_list = [u.strip() for u in urls_text.splitlines() if u.strip()]
    uploaded_urls = st.file_uploader("Or upload .txt / .csv with URLs", type=["txt", "csv"])
    if uploaded_urls is not None:
        raw_lines = uploaded_urls.getvalue().decode("utf-8", errors="ignore").splitlines()
        for line in raw_lines:
            for part in line.split(","):
                p = part.strip().strip('"').strip("'")
                if p.startswith("http"):
                    urls_list.append(p)
else:
    creator_handle = st.text_input("Creator Handle (max 20 Reels, polite 2–4s delay)", placeholder="e.g., puranic._tales")

cookies_file = st.file_uploader("Optional cookies.txt (helps avoid Instagram 429)", type=["txt"])

c1, c2, c3 = st.columns(3)
with c1:
    min_views = st.number_input("Minimum Views", min_value=0, value=100000, step=10000)
with c2:
    include_hidden = st.checkbox("Include Reels with hidden view count", value=False)
with c3:
    whisper_model = st.selectbox("Whisper Model (Auto-detect Hindi/Hinglish/EN)", options=["base", "small"], index=0)

if st.button("🚀 Scan & Extract 100K+ Reels Locally", type="primary"):
    with tempfile.TemporaryDirectory() as tmp_dir:
        if cookies_file is not None:
            c_path = os.path.join(tmp_dir, "cookies.txt")
            with open(c_path, "wb") as f:
                f.write(cookies_file.getbuffer())
            cookies_path = c_path

        with st.spinner("Scanning & extracting Reels locally (polite 2–4s delay)..."):
            extracted, logs = extract_viral_reels(
                mode=mode,
                urls=urls_list,
                creator_handle=creator_handle,
                min_views=int(min_views),
                include_hidden_views=include_hidden,
                whisper_model=whisper_model,
                cookies_path=cookies_path,
                max_scan=20,
            )
            st.session_state["viral_last_logs"] = logs
            st.session_state["viral_last_count"] = len(extracted)

if st.session_state.get("viral_last_logs"):
    with st.expander("Scan Logs", expanded=False):
        for msg in st.session_state["viral_last_logs"]:
            st.write(f"- {msg}")

vault_df = load_viral_index()
if not vault_df.empty:
    st.subheader(f"📦 Viral Vault ({len(vault_df)} Reels)")
    st.download_button(
        label="📥 Download viral_index.csv",
        data=vault_df.to_csv(index=False),
        file_name="viral_index.csv",
        mime="text/csv",
    )

    summary_df = pd.DataFrame(
        {
            "Creator": vault_df["creator"],
            "Views": vault_df["views"],
            "Likes": vault_df["likes"],
            "Duration (s)": vault_df["duration_sec"],
            "Opening Hook": vault_df["opening_hook"],
            "Caption Preview": vault_df["caption"].astype(str).str.slice(0, 80),
        }
    )
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    for idx, row in vault_df.iterrows():
        reel_id = str(row["reel_id"])
        with st.expander(f"🎬 {row['creator']} • {row['views']} views • {reel_id}", expanded=False):
            audio_p = Path(str(row["audio_path"]))
            if audio_p.exists():
                st.audio(str(audio_p), format="audio/mp3")

            st.markdown("**Instagram Caption**")
            st.code(str(row.get("caption", "")), language="text", wrap_lines=True)

            txt_p = Path(str(row["transcript_path"]))
            cur_transcript = txt_p.read_text(encoding="utf-8") if txt_p.exists() else ""
            edited_transcript = st.text_area(
                "Spoken Story Transcript (editable)",
                value=cur_transcript,
                height=140,
                key=f"viral_tx_{reel_id}_{idx}",
            )
            if st.button("💾 Save Transcript", key=f"save_tx_{reel_id}_{idx}"):
                txt_p.write_text(edited_transcript, encoding="utf-8")
                st.success("Saved `transcript.txt`!")

            st.markdown("**1-Click Copy Claude Rewrite Prompt**")
            rewrite_prompt = build_claude_rewrite_prompt(
                transcript=edited_transcript,
                caption=str(row.get("caption", "")),
                creator=str(row.get("creator", "")),
            )
            st.code(rewrite_prompt, language="markdown")
else:
    st.info("No Reels in `data/viral_vault/viral_index.csv` yet. Paste public Reel URLs above and click Scan & Extract.")
