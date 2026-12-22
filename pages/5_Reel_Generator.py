"""Local PNG-Layer + Multi-Scene Motion-Graphics Compositor page."""

from __future__ import annotations

import os
import tempfile
import streamlit as st

from analyzer.srt_generator import generate_synced_srt
from renderer.assets import auto_select_palette, detect_deity_key, load_deity_assets, save_deity_asset
from renderer.reel_builder import (
    build_scene_plan,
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
        PNG-Layer + Multi-Scene Motion-Graphics Compositor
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

deity_key = detect_deity_key(script_text)
auto_pal = auto_select_palette(script_text)
pal_options = ["cosmic_navy", "slate_sage", "storm_crimson"]

c1, c2 = st.columns(2)
with c1:
    mp3_file = st.file_uploader("Upload Voiceover (.mp3 / .wav)", type=["mp3", "wav", "m4a"], key="p5_mp3")
with c2:
    srt_file = st.file_uploader("Upload .srt (Optional — auto-generated if omitted)", type=["srt"], key="p5_srt")

with st.expander(f"🖼️ Deity PNG Assets (Auto-detected: {deity_key.upper()})", expanded=False):
    uploaded_pngs = st.file_uploader(
        "Drop deity PNGs (hero.png, closeup.png, meditate.png, profile.png, silhouette.png)",
        type=["png", "webp", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="p5_deity_pngs",
    )
    save_to_lib = st.checkbox(f"Save uploaded PNGs to renderer/assets/deities/{deity_key}/ for reuse", value=False)

uploaded_map = {f.name: f.getvalue() for f in uploaded_pngs} if uploaded_pngs else {}
if save_to_lib and uploaded_map:
    for fname, raw in uploaded_map.items():
        save_deity_asset(deity_key, fname, raw)
    st.success(f"Saved {len(uploaded_map)} asset(s) to renderer/assets/deities/{deity_key}/")

deity_assets = load_deity_assets(deity_key, uploaded_map)

p1, p2 = st.columns(2)
with p1:
    palette = st.selectbox("Palette", pal_options, index=pal_options.index(auto_pal))
with p2:
    render_mode = st.radio(
        "Render Quality",
        ["Fast Preview (540×960 @ 15fps)", "Final Export (1080×1920 @ 30fps)"],
        index=0,
    )

srt_preview_txt = srt_file.getvalue().decode("utf-8", errors="ignore") if srt_file else ""
if script_text.strip() or srt_preview_txt:
    cues_prev = parse_srt_cues(srt_preview_txt)
    est_dur = cues_prev[-1]["end"] if cues_prev else max(15.0, len(script_text.split()) / 2.3)
    _, plan_scenes = build_scene_plan(script_text, cues_prev, est_dur, deity_assets)
    with st.expander("📋 Scene Plan Preview", expanded=False):
        rows = [
            {
                "Time": f"{s['start']:.1f}s–{s['end']:.1f}s",
                "Scene Type": s["scene_type"],
                "Asset": s["asset_label"],
                "Caption": s["caption_preview"][:42],
            }
            for s in plan_scenes
        ]
        st.dataframe(rows, use_container_width=True, hide_index=True)

col_prev, col_rend = st.columns(2)
with col_prev:
    preview_clicked = st.button("🖼️ Preview Frame (t=0.5s)", use_container_width=True)
with col_rend:
    render_clicked = st.button("🎬 Render Reel MP4", type="primary", use_container_width=True)

if preview_clicked:
    srt_txt = srt_preview_txt
    if not srt_txt and script_text.strip():
        srt_txt = f"1\n00:00:00,000 --> 00:00:03,000\n{script_text.strip().splitlines()[0][:36].upper()}\n"
    try:
        cues = parse_srt_cues(srt_txt)
        _, scenes = build_scene_plan(script_text, cues, 30.0, deity_assets)
        png = render_preview_png(
            {
                "duration": 30.0,
                "palette": palette,
                "watermark": "@puranic._tales",
                "deity_assets": deity_assets,
                "scenes": scenes,
                "srt_cues": cues,
            },
            t=0.5,
        )
        st.image(png, caption=f"Preview — {deity_key.upper()} ({palette})", use_container_width=True)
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
                    deity_assets=deity_assets,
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
