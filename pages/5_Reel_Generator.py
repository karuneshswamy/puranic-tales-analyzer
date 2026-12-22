"""Local HTML/SVG + Playwright + FFmpeg Reel Generator page."""

from __future__ import annotations

import os
import tempfile
import streamlit as st

from analyzer.srt_generator import generate_synced_srt
from renderer.assets import build_deity_svg, build_widgets_svg
from renderer.reel_builder import (
    build_scene_beats,
    check_render_dependencies,
    get_audio_duration,
    parse_srt_cues,
    render_preview_png,
    render_reel_mp4,
)

st.set_page_config(page_title="Puranic tales — Reel Generator", page_icon="🎬", layout="centered")

st.markdown(
    """
    <div style="text-align:center; padding: 0.4rem 0 0.8rem 0;">
      <div style="font-family: 'Cinzel', Georgia, serif; font-size: 2.0rem; letter-spacing: 0.12em; color: #F2ECE1;">
        Puranic tales
      </div>
      <div style="width: 72px; height: 1px; background: #D4AF37; margin: 0.45rem auto;"></div>
      <div style="font-size: 0.85rem; color: #B8B2A6; letter-spacing: 0.06em;">
        Local HTML/SVG + Playwright + FFmpeg Reel Generator
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

ok_deps, dep_msg = check_render_dependencies()
if ok_deps:
    st.caption(f"🟢 {dep_msg}")
else:
    st.warning(f"⚠️ {dep_msg}")

script_text = st.text_area(
    "Story / Mantra Script (Roman Hinglish)",
    height=150,
    placeholder="Paste your exact Hinglish script here...",
)

c1, c2 = st.columns(2)
with c1:
    mp3_file = st.file_uploader("Upload Voiceover (.mp3 / .wav)", type=["mp3", "wav", "m4a"], key="p5_mp3")
with c2:
    srt_file = st.file_uploader("Upload .srt (Optional — auto-generated if omitted)", type=["srt"], key="p5_srt")

p1, p2 = st.columns(2)
with p1:
    palette = st.selectbox("Palette", ["Slate Mystique", "Cosmic Navy", "Storm Crimson"], index=0)
with p2:
    render_mode = st.radio(
        "Render Quality",
        ["Fast Preview (540×960 @ 15fps)", "Final Export (1080×1920 @ 30fps)"],
        index=0,
    )

col_prev, col_rend = st.columns(2)
with col_prev:
    preview_clicked = st.button("🖼️ Preview Frame (t=0.5s)", use_container_width=True)
with col_rend:
    render_clicked = st.button("🎬 Render Reel MP4", type="primary", use_container_width=True)

if preview_clicked:
    srt_txt = srt_file.getvalue().decode("utf-8", errors="ignore") if srt_file else ""
    if not srt_txt and script_text.strip():
        srt_txt = f"1\n00:00:00,000 --> 00:00:03,000\n{script_text.strip().splitlines()[0][:36].upper()}\n"
    try:
        deity_key, scenes = build_scene_beats(script_text, 30.0)
        png = render_preview_png(
            {
                "duration": 30.0,
                "palette": palette,
                "watermark": "@puranic._tales",
                "deity_svg": build_deity_svg(deity_key),
                "widgets_svg": build_widgets_svg(),
                "scenes": scenes,
                "srt_cues": parse_srt_cues(srt_txt),
            },
            t=0.5,
        )
        st.image(png, caption=f"Preview — {palette}", use_container_width=True)
    except Exception as exc:
        st.error(f"Preview failed: {exc}")

if render_clicked:
    if mp3_file is None:
        st.warning("Please upload a voiceover MP3/WAV file.")
    elif not script_text.strip() and srt_file is None:
        st.warning("Please paste your script or upload an .srt file.")
    else:
        is_final = "Final Export" in render_mode
        fps = 30 if is_final else 15
        w, h = (1080, 1920) if is_final else (540, 960)
        prog_bar = st.progress(0.0, text="Preparing render...")
        try:
            with tempfile.TemporaryDirectory() as tmp_d:
                a_path = os.path.join(tmp_d, mp3_file.name)
                with open(a_path, "wb") as f:
                    f.write(mp3_file.getbuffer())

                if srt_file is not None:
                    srt_txt = srt_file.getvalue().decode("utf-8", errors="ignore")
                else:
                    srt_txt, _ = generate_synced_srt(a_path, script_text=script_text, mode="fast")

                slug = os.path.splitext(mp3_file.name)[0]
                out_mp4 = render_reel_mp4(
                    audio_path=a_path,
                    srt_text=srt_txt,
                    output_slug=slug,
                    palette=palette,
                    fps=fps,
                    width=w,
                    height=h,
                    script_text=script_text,
                    progress_cb=lambda frac, msg: prog_bar.progress(min(1.0, frac), text=msg),
                )
            prog_bar.progress(1.0, text="Render complete!")
            st.video(out_mp4)
            with open(out_mp4, "rb") as vf:
                st.download_button(
                    "📥 Download Rendered MP4",
                    data=vf.read(),
                    file_name=os.path.basename(out_mp4),
                    mime="video/mp4",
                )
        except Exception as exc:
            st.error(f"Render failed: {exc}")
