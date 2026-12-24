"""PuranicTales Pre-Publish Reel Analyzer — Dark-Mode Streamlit Dashboard."""

from __future__ import annotations

import json
import os
import re
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from analyzer.audio_checks import analyze_audio, check_ffmpeg_available, extract_audio_wav
from analyzer.diagnostics import apply_safe_zone_overlay, run_diagnostics
from analyzer.hook_transcript import transcribe_hook
from analyzer.prompt_generator import generate_claude_fix_prompt
from analyzer.seo_generator import generate_seo_package, generate_story_seo_package, suggest_topic
from analyzer.story_generator import (
    CTA_MODES,
    HOOK_ARCHETYPES,
    build_claude_ready_master_prompt,
    build_claude_script_prompt,
    build_elevenlabs_narration,
    build_full_hinglish_script,
    build_full_story_direction,
    estimate_narration_stats,
    evaluate_viral_guardrails,
    generate_fresh_story_with_gemini,
    generate_hinglish_story_with_meta,
    generate_stories,
    get_next_unused_story,
    get_story_pool_stats,
    load_stories_bank,
    reset_used_stories,
)
from analyzer.video_checks import analyze_video
from analyzer.voice_generator import VOICE_PRESETS, generate_voiceover_mp3

BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "rules.json"
HASHTAGS_PATH = BASE_DIR / "hashtags.json"
STORIES_BANK_PATH = BASE_DIR / "data" / "stories_bank.json"
BACKLOG_PATH = BASE_DIR / "data" / "story_backlog.csv"
FAVORITES_PATH = BASE_DIR / "data" / "favorites.json"
CHARACTERS_PATH = BASE_DIR / "data" / "characters.json"
HISTORY_PATH = BASE_DIR / "data" / "history.csv"


def load_rules() -> dict[str, Any]:
    with open(RULES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def inject_dark_studio_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&display=swap');
        html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            scroll-behavior: smooth;
            -webkit-overflow-scrolling: touch;
            overscroll-behavior-y: contain;
            overflow-x: clip;
        }
        [data-testid="stExpander"], .stCodeBlock, pre {
            contain: layout style;
        }
        .stApp {
            background-color: #0B0E17;
            color: #F2ECE1;
        }
        .hero-header {
            text-align: center;
            padding: 12px 0 8px 0;
        }
        .hero-title {
            font-family: 'Cinzel', Georgia, serif;
            font-size: 2.3rem;
            font-weight: 600;
            color: #F2ECE1;
            letter-spacing: 0.14em;
            margin: 0;
        }
        .hero-divider {
            width: 110px;
            height: 1px;
            background: #D4AF37;
            margin: 10px auto 8px auto;
        }
        .hero-caption {
            color: #A8B0C2;
            font-size: 0.9rem;
            letter-spacing: 0.06em;
            margin: 0;
        }
        h1, h2, h3 {
            color: #F5C518 !important;
            letter-spacing: 0.02em;
        }
        .studio-card {
            background: #141821;
            border: 1px solid rgba(245, 197, 24, 0.25);
            border-radius: 12px;
            padding: 16px 18px;
            margin-bottom: 12px;
        }
        .verdict-banner {
            border-radius: 12px;
            padding: 18px 22px;
            margin: 12px 0 18px 0;
            font-weight: 600;
        }
        .verdict-strong {
            background: linear-gradient(90deg, #0f2f24 0%, #143d2e 100%);
            border: 1px solid #2ea043;
            color: #7ee787;
        }
        .verdict-trial {
            background: linear-gradient(90deg, #33270d 0%, #423210 100%);
            border: 1px solid #d29922;
            color: #f2cc60;
        }
        .verdict-recut {
            background: linear-gradient(90deg, #381316 0%, #4a181c 100%);
            border: 1px solid #f85149;
            color: #ffa198;
        }
        .badge-green { color: #3fb950; font-weight: 700; }
        .badge-yellow { color: #d29922; font-weight: 700; }
        .badge-red { color: #f85149; font-weight: 700; }
        [data-testid="stCode"] button,
        [data-testid="stCodeCopyButton"] {
            opacity: 1 !important;
            visibility: visible !important;
            min-width: 40px !important;
            min-height: 40px !important;
            background: rgba(255, 255, 255, 0.12) !important;
            border: 1px solid rgba(255, 255, 255, 0.25) !important;
            border-radius: 8px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def compute_readiness_score(
    video_res: dict[str, Any],
    audio_res: dict[str, Any],
    hook_res: dict[str, Any],
    checklist_passed: int,
    rules: dict[str, Any],
) -> tuple[int, str, str, list[str]]:
    """Compute weighted 0-100 readiness score, verdict, CSS class, and timestamped fixes."""
    weights = rules.get("scoring_weights", {})
    w_runtime = float(weights.get("runtime_pacing", 25))
    w_audio = float(weights.get("audio_start", 25))
    w_hook = float(weights.get("hook_words", 20))
    w_visual = float(weights.get("visual_specs", 15))
    w_cuts = float(weights.get("scene_cuts", 15))

    fixes: list[str] = []

    # 1. Runtime & pacing (25%)
    dur_status = video_res["duration_status"]
    if dur_status == "green":
        s_runtime = w_runtime
    elif dur_status == "yellow":
        s_runtime = w_runtime * 0.65
        fixes.append(
            f"[00:35-00:48] Runtime is {video_res['duration_sec']}s ({video_res['duration_label']}). "
            "Trim filler to hit the 35s-48s sweet spot."
        )
    else:
        s_runtime = w_runtime * 0.2
        fixes.append(
            f"[00:48+] Runtime is {video_res['duration_sec']}s (>75s). "
            "High skip-rate risk: cut mid-video exposition or split into Part 1 / Part 2."
        )

    # 2. Audio start delay / zero dead air (25%)
    delay_ms = audio_res["start_delay_ms"]
    if not audio_res["has_audio"]:
        s_audio = 0.0
        fixes.append("[00:00.0] No audio track detected. Add voiceover/hook audio starting at 0.0s.")
    elif delay_ms <= 150:
        s_audio = w_audio
    elif delay_ms <= 500:
        s_audio = w_audio * 0.7
        fixes.append(
            f"[00:00.0-00:00.{delay_ms:03d}] Minor {delay_ms}ms audio delay. "
            "Trim leading silence so voice starts immediately at 0.0s."
        )
    else:
        s_audio = w_audio * 0.2
        fixes.append(
            f"[00:00.0-00:00.500+] Dead air detected ({delay_ms}ms delay). "
            "Cut the silent intro before exporting."
        )

    if audio_res.get("is_quiet"):
        s_audio = max(0.0, s_audio - (w_audio * 0.2))
        fixes.append(
            f"[00:00-End] Audio loudness is {audio_res['rms_dbfs']} dBFS "
            f"(target: {audio_res['target_lufs']} LUFS). Boost/normalize dialogue."
        )

    # 3. First-5s hook word count & speed (20%)
    wc_status = hook_res["hook_pacing_status"]
    if wc_status == "ideal":
        s_hook = w_hook
    elif wc_status == "short":
        s_hook = w_hook * 0.55
        fixes.append(
            f"[00:00-00:05] Only {hook_res['hook_word_count']} spoken words detected. "
            "Aim for 6-10 punchy words in the first 5 seconds."
        )
    else:
        s_hook = w_hook * 0.65
        fixes.append(
            f"[00:00-00:05] {hook_res['hook_word_count']} spoken words detected. "
            "Tighten the opening line to 6-10 words for instant clarity."
        )

    # 4. Visual specs & safe framing (15%)
    spec_points = 0.0
    if video_res["is_9_16"]:
        spec_points += 0.4
    else:
        fixes.append(
            f"[00:00] Aspect ratio is {video_res['resolution']} (not 9:16). "
            "Export in 1080x1920 vertical 9:16."
        )
    if video_res["fps_match"]:
        spec_points += 0.2
    else:
        fixes.append(f"[00:00] Frame rate is {video_res['fps']} FPS. Export at 30 FPS.")
    spec_points += 0.4 * (checklist_passed / 3.0)
    if checklist_passed < 3:
        fixes.append("[00:00-00:03] Complete all 3 visual hook & safe-zone checklist items.")
    s_visual = w_visual * spec_points

    # 5. First-10s scene cut activity (15%)
    if not video_res["static_opening"] and video_res["cut_count_10s"] >= 2:
        s_cuts = w_cuts
    elif not video_res["static_opening"] or video_res["cut_count_10s"] >= 1:
        s_cuts = w_cuts * 0.65
        fixes.append(
            "[00:00-00:10] Moderate opening pacing. Add a visual cut or zoom-in before 4.0s."
        )
    else:
        s_cuts = w_cuts * 0.2
        fixes.append(
            "[00:00-00:04] Opening 4 seconds are static/slow. "
            "Add a dynamic cut, B-roll switch, or kinetic text pop by 2.0s."
        )

    total_score = int(round(s_runtime + s_audio + s_hook + s_visual + s_cuts))
    total_score = max(0, min(100, total_score))

    verdicts = rules.get("verdicts", {})
    strong_min = int(verdicts.get("strong_min", 80))
    trial_min = int(verdicts.get("trial_min", 60))

    if total_score >= strong_min:
        verdict = "Strong Main-Grid Candidate"
        css_class = "verdict-strong"
    elif total_score >= trial_min:
        verdict = "Upload to Trial Tab First"
        css_class = "verdict-trial"
    else:
        verdict = "Re-cut Opening Hook Before Uploading"
        css_class = "verdict-recut"

    return total_score, verdict, css_class, fixes


def load_history() -> pd.DataFrame:
    if HISTORY_PATH.exists():
        return pd.read_csv(HISTORY_PATH)
    return pd.DataFrame()


def append_history(row: dict[str, Any]) -> None:
    df = load_history()
    new_df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    new_df.to_csv(HISTORY_PATH, index=False)


def load_favorites() -> list[dict[str, Any]]:
    if not FAVORITES_PATH.exists():
        FAVORITES_PATH.write_text("[]", encoding="utf-8")
        return []
    try:
        return json.loads(FAVORITES_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_favorites(items: list[dict[str, Any]]) -> None:
    FAVORITES_PATH.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


def load_characters() -> list[dict[str, Any]]:
    if not CHARACTERS_PATH.exists():
        CHARACTERS_PATH.write_text("[]", encoding="utf-8")
        return []
    try:
        return json.loads(CHARACTERS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_characters(items: list[dict[str, Any]]) -> None:
    CHARACTERS_PATH.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


def auto_detect_characters(text: str, characters: list[dict[str, Any]]) -> list[str]:
    """Detect characters in text using word-boundary regex on name + aliases."""
    if not text:
        return []
    lowered = text.lower()
    matches: list[tuple[int, str]] = []
    for c in characters:
        name = c.get("name", "")
        terms = [name.lower()] + [a.lower() for a in c.get("aliases", []) if a]
        earliest_pos: int | None = None
        for term in terms:
            m = re.search(rf"\b{re.escape(term)}\b", lowered)
            if m:
                if earliest_pos is None or m.start() < earliest_pos:
                    earliest_pos = m.start()
        if earliest_pos is not None:
            matches.append((earliest_pos, name))
    matches.sort(key=lambda x: x[0])
    seen: set[str] = set()
    ordered: list[str] = []
    for _, name in matches:
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def _inject_character_refs_into_prompt(
    base_prompt: str,
    selected_names: list[str],
    characters: list[dict[str, Any]],
) -> str:
    """Prepend selected characters' locked visual_spec + hand_notes into Section 5."""
    if not selected_names:
        return base_prompt
    char_map = {c.get("name"): c for c in characters}
    lines = []
    for name in selected_names:
        c = char_map.get(name)
        if c:
            lines.append(
                f"- **{c['name']}** ({c.get('series', '')}): {c.get('visual_spec', '')}"
            )
    if not lines:
        return base_prompt

    char_block = "Locked 2D Character References:\n" + "\n".join(lines) + "\n\nScene Direction / Visual Beats:\n"
    marker = "## 5. CHARACTER CONSISTENCY REFERENCES\n"
    if marker in base_prompt:
        return base_prompt.replace(marker, marker + char_block, 1)
    return base_prompt + "\n\n" + char_block


def _parse_int_setting(val: str, suffix: str) -> int:
    return int(val.replace(suffix, "").replace("+", "").strip())


def _render_voiceover_section(text: str, key_prefix: str) -> None:
    """Render the free edge-tts voiceover generator with presets and fine-tune sliders."""
    st.markdown("**🔊 Generate Free Voiceover (MP3)**")
    preset_names = list(VOICE_PRESETS.keys())
    selected_preset = st.selectbox(
        "Voice Preset",
        options=preset_names,
        index=0,
        key=f"vo_preset_{key_prefix}",
    )
    p = VOICE_PRESETS[selected_preset]
    default_rate = _parse_int_setting(p["rate"], "%")
    default_pitch = _parse_int_setting(p["pitch"], "Hz")
    default_vol = _parse_int_setting(p["volume"], "%")

    with st.expander("Fine-tune voice", expanded=False):
        rate_val = st.slider("Speed (%)", -20, 30, default_rate, key=f"vo_rate_{key_prefix}")
        pitch_val = st.slider("Pitch (Hz)", -15, 15, default_pitch, key=f"vo_pitch_{key_prefix}")
        vol_val = st.slider("Volume boost (%)", 0, 30, default_vol, key=f"vo_vol_{key_prefix}")

    st.caption(
        "Tip: Use Devanagari for tricky mythological names (e.g., बर्बरीक, कुंभकर्ण) if a Latin spelling sounds off."
    )

    rate_str = f"{rate_val:+d}%"
    pitch_str = f"{pitch_val:+d}Hz"
    vol_str = f"{vol_val:+d}%"
    cache_key = f"vo_mp3_{key_prefix}_{selected_preset}_{rate_str}_{pitch_str}_{vol_str}_{hash(text)}"

    if st.button("🎙️ Generate Voiceover MP3", key=f"vo_btn_{key_prefix}"):
        with st.spinner("Synthesizing energetic Hindi/Hinglish voiceover..."):
            st.session_state[cache_key] = generate_voiceover_mp3(
                text=text,
                voice=p["voice"],
                rate=rate_str,
                pitch=pitch_str,
                volume=vol_str,
            )

    mp3_bytes = st.session_state.get(cache_key)
    if mp3_bytes:
        st.audio(mp3_bytes, format="audio/mp3")
        st.download_button(
            label="📥 Download Voiceover (.mp3)",
            data=mp3_bytes,
            file_name=f"{key_prefix}_voiceover.mp3",
            mime="audio/mpeg",
            key=f"vo_dl_{key_prefix}",
        )


def main() -> None:
    st.set_page_config(
        page_title="Puranic tales",
        page_icon="✨",
        layout="centered",
        initial_sidebar_state="collapsed",
    )
    inject_dark_studio_css()
    from utils.ui_theme import apply_puranic_theme
    from utils.mobile_ui import inject_mobile_css
    apply_puranic_theme()
    inject_mobile_css()
    rules = load_rules()

    st.markdown(
        """
        <div class="pt-hero">
            <h1>Puranic tales</h1>
            <div class="pt-hero-divider"></div>
            <p>@puranic._tales — 2D Editorial Reel Studio</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav1, nav2 = st.columns(2)
    with nav1:
        st.page_link("pages/4_Story_to_Master_Prompt.py", label="🎬 Story → Master Prompt", use_container_width=True)
    with nav2:
        st.page_link("pages/2_Viral_Reel_Extractor.py", label="🎞️ Viral Reel Extractor", use_container_width=True)

    ffmpeg_ok, ffmpeg_info = check_ffmpeg_available()
    if not ffmpeg_ok:
        st.error(f"**Missing `ffmpeg`:** {ffmpeg_info}")

    with st.sidebar:
        st.header("⚙️ Audit Settings")
        reel_title = st.text_input("Reel Title / Topic", placeholder="e.g., Why Shiva drank Halahala")
        enable_whisper = st.checkbox(
            "Enable Whisper Transcript",
            value=True,
            help="Uncheck on large videos if running on free 1GB RAM cloud tier.",
        )
        whisper_model = st.selectbox(
            "Whisper Model (CPU Offline)",
            options=["tiny", "base"],
            index=0,
            disabled=not enable_whisper,
            help="`tiny` is fastest on CPU; `base` is slightly more accurate.",
        )
        gemini_api_key_input = st.text_input(
            "Gemini API Key (optional)",
            type="password",
            placeholder="Uses .env or Streamlit Secrets if blank",
        )
        with st.expander("🎯 Target Benchmarks", expanded=False):
            st.write("• **Format:** 1080×1920 (9:16), 30 FPS")
            st.write("• **Sweet Spot:** 35s – 48s (Stories: 45s–80s)")
            st.write("• **Audio:** 0ms dead air, -14 LUFS")
            st.write("• **5s Hook:** 6 – 10 punchy words")

    uploaded_file = st.file_uploader("Upload Instagram Reel (.mp4)", type=["mp4"])

    if uploaded_file is not None and ffmpeg_ok:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_video = os.path.join(tmp_dir, "input_reel.mp4")
            tmp_wav = os.path.join(tmp_dir, "extracted_audio.wav")
            with open(tmp_video, "wb") as f:
                f.write(uploaded_file.getbuffer())

            with st.spinner("Running local video, audio, and hook analysis..."):
                video_res = analyze_video(tmp_video, rules)
                extract_audio_wav(tmp_video, tmp_wav)
                audio_res = analyze_audio(tmp_wav, rules)
                if enable_whisper:
                    hook_res = transcribe_hook(tmp_wav, rules, model_size=whisper_model)
                else:
                    hook_res = {
                        "language": "skipped",
                        "hook_text": "",
                        "full_text": "",
                        "hook_word_count": 0,
                        "hook_3s_word_count": 0,
                        "total_word_count": 0,
                        "wpm": 0.0,
                        "words": [],
                        "hook_pacing_status": "short",
                        "hook_pacing_note": "Whisper transcription skipped (disabled in settings).",
                    }
                diag_res = run_diagnostics(tmp_video, tmp_wav, video_res, audio_res, hook_res, rules)

        # Manual visual hook checklist
        st.subheader("1. Frame-1 Visual Hook Strip (0.0s – 3.0s)")
        show_safe_zones = st.checkbox(
            "Show IG 9:16 Safe Zone Guides (0.0s & 1.5s)",
            value=False,
            help="Overlays translucent boxes over top (~14%), bottom (~20%), and right (~15%) IG UI zones.",
        )
        col_frames, col_check = st.columns([3, 1.4])

        with col_frames:
            kf_cols = st.columns(len(video_res["keyframes"]))
            for idx, kf in enumerate(video_res["keyframes"]):
                with kf_cols[idx]:
                    if kf["image"] is not None:
                        img_to_show = kf["image"]
                        if show_safe_zones and kf["timestamp"] in (0.0, 1.5):
                            img_to_show = apply_safe_zone_overlay(img_to_show)
                        st.image(img_to_show, caption=f"{kf['timestamp']:.1f}s", use_container_width=True)
                    else:
                        st.warning(f"No frame at {kf['timestamp']:.1f}s")

        with col_check:
            st.markdown('<div class="studio-card">', unsafe_allow_html=True)
            st.markdown("**Manual Visual Hook Checklist**")
            c1 = st.checkbox("Extreme close-up of face/eyes or best visual at 0.0s", value=False)
            c2 = st.checkbox("Complete 6–8 word paradox/ranking title readable instantly", value=False)
            c3 = st.checkbox("Text sits inside Instagram 9:16 safe zones", value=False)
            checklist_passed = int(c1) + int(c2) + int(c3)
            st.markdown("</div>", unsafe_allow_html=True)

        # Compute Readiness Score
        score, verdict, css_class, fixes = compute_readiness_score(
            video_res, audio_res, hook_res, checklist_passed, rules
        )

        # Verdict Banner & Score
        st.markdown(
            f'<div class="verdict-banner {css_class}">'
            f'Hook Readiness Score: {score}/100 &nbsp;|&nbsp; Verdict: {verdict}'
            f"</div>",
            unsafe_allow_html=True,
        )
        st.progress(score / 100.0)

        # Weakness Diagnosis & Improvement Plan
        st.subheader("🔍 Where It's Lacking & How to Fix It")
        if diag_res["top_3_fixes"]:
            st.markdown("**Top 3 Fixes Before Posting**")
            for item in diag_res["top_3_fixes"]:
                st.markdown(
                    f'<div class="studio-card">'
                    f'<strong>{item["badge"]} &nbsp;|&nbsp; {item["category"]}</strong> '
                    f'<code>{item["where"]}</code><br/>'
                    f'<span style="color:#9da7b3;">Why it hurts retention:</span> {item["why"]}<br/>'
                    f'<span style="color:#7ee787;">Exact fix:</span> {item["fix"]}'
                    f"</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.success("🟢 Good — No high or medium impact weaknesses detected!")

        col_tl, col_cp = st.columns([1.2, 1])
        with col_tl:
            st.markdown("**Timeline Issue Strip**")
            if diag_res["timeline_events"]:
                st.dataframe(
                    pd.DataFrame(diag_res["timeline_events"]),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("🟢 Clean timeline — no silence gaps or static stretches flagged.")

        with col_cp:
            st.markdown("**One-Click Copyable Improvement Checklist**")
            st.code(diag_res["copyable_checklist"], language="markdown")

        # Ready-to-Paste Claude Fix Prompt
        st.subheader("🤖 Ready-to-Paste Claude Fix Prompt")
        user_focus = st.text_input(
            "What specific change do you want Claude to focus on? (optional)",
            placeholder="e.g., Make it under 50s, or Start on the staircase shot",
        )
        manual_checks_map = {
            "Extreme close-up of face/eyes or best visual at 0.0s": c1,
            "Complete 6–8 word paradox/ranking title readable instantly": c2,
            "Text sits inside Instagram 9:16 safe zones": c3,
        }
        claude_prompt = generate_claude_fix_prompt(
            analysis_results={
                "video": video_res,
                "audio": audio_res,
                "hook": hook_res,
                "diagnostics": diag_res,
            },
            video_meta={
                "title": reel_title.strip() or uploaded_file.name,
                "filename": uploaded_file.name,
                "readiness_score": score,
                "verdict": verdict,
            },
            manual_checks=manual_checks_map,
            user_focus=user_focus,
        )
        st.code(claude_prompt, language="markdown")
        st.download_button(
            label="⬇️ Download Prompt (.txt)",
            data=claude_prompt,
            file_name="claude_fix_prompt.txt",
            mime="text/plain",
        )

        # Instagram SEO Caption & Hashtags Generator
        st.markdown("---")
        st.subheader("📈 Instagram SEO Caption & Hashtags")
        default_topic = reel_title.strip() or suggest_topic(uploaded_file.name, hook_res.get("full_text", ""))

        seo_c1, seo_c2, seo_c3 = st.columns([1.2, 1, 1.3])
        with seo_c1:
            seo_topic = st.text_input("Main Topic / Character", value=default_topic)
        with seo_c2:
            seo_style = st.selectbox(
                "Format",
                options=["Curiosity/Ranking Listicle", "Emotional/Lore Story", "Unknown Fact"],
            )
        with seo_c3:
            seo_keywords = st.text_input(
                "Optional Keyword(s) (comma-separated)",
                placeholder="e.g., Kumbhakarna height, Burj Khalifa, Valmiki Ramayana",
            )

        seo_pkg = generate_seo_package(
            topic=seo_topic,
            reel_style=seo_style,
            keywords_csv=seo_keywords,
            full_text=hook_res.get("full_text", ""),
            hook_text=hook_res.get("hook_text", ""),
            hashtags_path=HASHTAGS_PATH,
        )

        cap_t1, cap_t2, cap_t3 = st.tabs(
            ["Option 1: Curiosity / Hook-First", "Option 2: Story / Value-Driven", "Option 3: Short & Punchy"]
        )
        with cap_t1:
            st.code(seo_pkg["caption_1"], language="text", wrap_lines=True)
        with cap_t2:
            st.code(seo_pkg["caption_2"], language="text", wrap_lines=True)
        with cap_t3:
            st.code(seo_pkg["caption_3"], language="text", wrap_lines=True)

        st.markdown("**Combined Caption + Tiered Hashtags (10–12 tags)**")
        st.code(seo_pkg["combined_caption"], language="text", wrap_lines=True)

        seo_left, seo_right = st.columns(2)
        with seo_left:
            st.markdown("**Keyword Density & SEO Checklist**")
            checks = seo_pkg["seo_checks"]
            st.write(
                f"{'🟢' if checks['in_first_line'] else '🟡'} Primary keyword (`{checks['primary_kw']}`) in first line"
            )
            st.write(
                f"{'🟢' if checks['in_transcript'] else '🟡'} Spoken transcript mentions main keyword/topic"
            )
            st.markdown("**Alt-Text / Search Keyword Suggestions:**")
            for alt in seo_pkg["alt_text_suggestions"]:
                st.markdown(f"- `{alt}`")

        with seo_right:
            st.markdown("**Copyable Pinned Comment (Boost Early Comments)**")
            st.code(seo_pkg["pinned_comment"], language="text")
            st.caption(
                f"Hashtag mix: {len(seo_pkg['hashtags']['niche_brand'])} Niche • "
                f"{len(seo_pkg['hashtags']['topic_specific'])} Topic • "
                f"{len(seo_pkg['hashtags']['discovery_reach'])} Discovery"
            )

        # Top Metric Cards
        m1, m2, m3, m4 = st.columns(4)
        dur_badge = f"badge-{video_res['duration_status']}"
        with m1:
            st.metric("Runtime", f"{video_res['duration_sec']}s", video_res["duration_label"])
            st.markdown(f'<span class="{dur_badge}">● {video_res["duration_detail"]}</span>', unsafe_allow_html=True)
        with m2:
            st.metric("Video Specs", video_res["resolution"], f"{video_res['fps']} FPS")
        with m3:
            st.metric(
                "Audio Start Delay",
                f"{audio_res['start_delay_ms']} ms",
                "Dead air!" if audio_res["dead_air_detected"] else "Instant start",
            )
        with m4:
            st.metric(
                "5s Hook Words",
                f"{hook_res['hook_word_count']} words",
                hook_res["hook_pacing_status"].title(),
            )

        # Detailed Sections
        c_left, c_right = st.columns(2)
        with c_left:
            st.subheader("2. Scene-Cut & Pacing (First 10s)")
            st.write(f"• **Detected Cuts (0–10s):** {video_res['cut_count_10s']}")
            st.write(f"• **Cut Timestamps:** {video_res['cut_timestamps'] or 'None detected'}")
            st.write(f"• **Avg Motion Score:** {video_res['avg_motion_score']}")
            if video_res["static_opening"]:
                st.warning("Opening 4 seconds are static/slow. Add a cut or zoom-in.")
            else:
                st.success("Opening 4 seconds have active visual movement.")

            st.subheader("3. Audio Start & Loudness")
            st.write(f"• **Start Delay:** {audio_res['start_delay_ms']} ms")
            st.write(f"• **Estimated RMS Loudness:** {audio_res['rms_dbfs']} dBFS (Target: -14.0 LUFS)")
            if audio_res["is_quiet"]:
                st.warning(audio_res["loudness_note"])
            else:
                st.success(audio_res["loudness_note"])

        with c_right:
            st.subheader("4. Offline Hook Transcript (faster-whisper)")
            st.info(f"**First 5s Hook ({hook_res['hook_word_count']} words):**\n\n{hook_res['hook_text'] or '(No speech detected in first 5s)'}")
            st.caption(hook_res["hook_pacing_note"])
            with st.expander("View Full Script Transcript"):
                st.write(hook_res["full_text"] or "(No speech detected)")

            if hook_res.get("full_text"):
                st.markdown("**🎙️ Extracted Narration (ElevenLabs Ready)**")
                st.code(hook_res["full_text"], language="text", wrap_lines=True)

            st.subheader("5. Timestamped Fixes Before Exporting")
            if fixes:
                for fix in fixes:
                    st.markdown(f"- {fix}")
            else:
                st.success("No critical fixes needed — ready for Main Grid!")

        # Save to History
        st.markdown("---")
        if st.button("💾 Save Analysis to Local History (data/history.csv)", type="primary"):
            append_history(
                {
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "reel_title": reel_title.strip() or uploaded_file.name,
                    "duration_sec": video_res["duration_sec"],
                    "resolution": video_res["resolution"],
                    "fps": video_res["fps"],
                    "readiness_score": score,
                    "verdict": verdict,
                    "audio_delay_ms": audio_res["start_delay_ms"],
                    "hook_word_count": hook_res["hook_word_count"],
                    "scene_cuts_10s": video_res["cut_count_10s"],
                    "ig_views": None,
                    "ig_skip_rate_pct": None,
                    "ig_watch_time_sec": None,
                    "ig_share_rate_pct": None,
                }
            )
            st.success("Saved to `data/history.csv`!")

    # Viral Story & Hook Generator
    st.markdown("---")
    st.subheader("🔥 Viral Story & Hook Generator")
    sg_c1, sg_c2, sg_c3, sg_c4 = st.columns([0.9, 1, 1.2, 1.2])
    with sg_c1:
        story_count = st.number_input("How many stories?", min_value=1, max_value=20, value=5, step=1)
    with sg_c2:
        epic_filter = st.selectbox(
            "Epic",
            options=["All", "Mahabharata", "Ramayana", "Puranas", "Vedic / Mixed"],
        )
    with sg_c3:
        format_filter = st.selectbox(
            "Format",
            options=[
                "All",
                "Curiosity/Ranking Listicle",
                "Emotional/Lore Story",
                "Unknown Fact / Scale",
                "What-If / Paradox",
            ],
        )
    with sg_c4:
        hook_intensity = st.selectbox(
            "Target Hook Intensity",
            options=["Shock / Paradox", "Ranking / Curiosity", "Emotional / Goosebumps"],
        )

    sg_v1, sg_v2, sg_v3, sg_v4 = st.columns([1.3, 1, 1.2, 1.2])
    with sg_v1:
        gemini_topic = st.text_input(
            "Optional Topic (blank = fresh Puranic mystery)",
            placeholder="e.g., Shani Dev's Gaze on Ganesha",
        )
    with sg_v2:
        gemini_model_choice = st.selectbox(
            "Gemini Model",
            options=["gemini-3.8-flash", "gemini-4-hydrogen"],
            index=0,
        )
    with sg_v3:
        hook_archetype = st.selectbox("Hook Archetype", options=HOOK_ARCHETYPES, index=0)
    with sg_v4:
        cta_mode = st.radio("CTA Mode", options=CTA_MODES, horizontal=True)

    exclude_posted = st.checkbox("Exclude already-posted topics (e.g., Kumbhakarna, Jatayu, Narayani Sena)", value=True)
    used_cnt, total_cnt = get_story_pool_stats(
        bank_path=STORIES_BANK_PATH,
        epic_filter=epic_filter,
        format_filter=format_filter,
        exclude_already_posted=exclude_posted,
    )
    st.caption(f"📊 **Used: {used_cnt} / {total_cnt} unique stories**")

    btn_c1, btn_c2, btn_c3, btn_c4 = st.columns([1.2, 1.2, 1, 1])
    with btn_c1:
        if st.button("✨ Generate Fresh Gemini Story", type="primary"):
            with st.spinner(f"Generating 5-beat Hinglish story via {gemini_model_choice}..."):
                g_story, g_status = generate_fresh_story_with_gemini(
                    topic=gemini_topic,
                    model_name=gemini_model_choice,
                    hook_archetype=hook_archetype,
                    cta_mode=cta_mode,
                    api_key_override=gemini_api_key_input,
                )
            if g_story:
                st.session_state["generated_stories"] = [g_story]
                st.session_state.pop("pasted_script_override", None)
                st.toast(g_status, icon="✨")
                st.rerun()
            else:
                st.warning(g_status)
    with btn_c2:
        if st.button("🎲 Generate New Story Idea"):
            next_story, was_reset = get_next_unused_story(
                bank_path=STORIES_BANK_PATH,
                epic_filter=epic_filter,
                format_filter=format_filter,
                exclude_already_posted=exclude_posted,
                hook_intensity=hook_intensity,
            )
            if was_reset:
                st.toast(f"All {total_cnt} stories used — reshuffling pool", icon="🔄")
            if next_story:
                st.session_state["generated_stories"] = [next_story]
                st.session_state.pop("pasted_script_override", None)
                st.rerun()
            else:
                st.warning("No stories matched the selected filters.")
    with btn_c3:
        if st.button("✨ Generate Batch"):
            bank = load_stories_bank(STORIES_BANK_PATH)
            st.session_state["generated_stories"] = generate_stories(
                bank=bank,
                count=int(story_count),
                epic_filter=epic_filter,
                format_filter=format_filter,
                exclude_already_posted=exclude_posted,
                hook_intensity=hook_intensity,
            )
            st.session_state.pop("pasted_script_override", None)
            st.rerun()
    with btn_c4:
        if st.button("🔄 Reset Story History"):
            reset_used_stories()
            st.toast("Story history cleared! Fresh rotation ready.", icon="✅")
            st.rerun()

    generated_stories = st.session_state.get("generated_stories", [])
    if generated_stories:
        for idx, story in enumerate(generated_stories, start=1):
            with st.expander(
                f"{idx}. {story['title']}  •  [{story['epic']}]  •  [{story['format']}]  •  ⏱️ {story['target_runtime']}",
                expanded=(idx == 1),
            ):
                st.caption(f"**Scriptural Source:** {story['source_reference']}  |  **Viral Trigger:** {story['viral_trigger']}")
                hook_opts = story.get("hook_options", [story["best_hook"]])
                default_idx = hook_opts.index(story["best_hook"]) if story["best_hook"] in hook_opts else 0
                chosen_hook = st.radio(
                    "🔥 Choose 0.0s Viral Hook (updates Claude Master Prompt below):",
                    options=hook_opts,
                    index=default_idx,
                    key=f"hook_radio_{idx}_{story['title'][:15]}",
                )

                st.markdown(f"**🎬 0.0s Frame-1 Visual Direction:** {story['frame_1_visual']}")
                st.markdown("**⏱️ Timestamped Scene Beats:**")
                for ts, desc in story.get("direction_beats", {}).items():
                    st.markdown(f"- `{ts}`: {desc}")

                if story.get("full_script_override"):
                    full_script = story["full_script_override"]
                    actual_m = story.get("model_used", gemini_model_choice)
                    script_source_badge = f"Generated by `{actual_m}` (JSON)"
                else:
                    full_script, script_source_badge = generate_hinglish_story_with_meta(
                        story,
                        chosen_hook,
                        hook_archetype=hook_archetype,
                        cta_mode=cta_mode,
                    )
                el_wc, el_dur = estimate_narration_stats(full_script)
                viral_check = evaluate_viral_guardrails(full_script, cta_mode)
                st.markdown("**📜 Full Story Script (ElevenLabs Ready)**")
                st.caption(f"~{el_wc} words | {el_dur}")
                st.code(full_script, language="text", wrap_lines=True)
                st.markdown(f"🔍 **Viral Check:** {viral_check['badge_text']}")
                if viral_check["runtime_warning"]:
                    st.warning(viral_check["runtime_warning"])
                if not viral_check["hook_ok"]:
                    st.warning("⚠️ Opening hook starts with a generic intro — swap to a bold statement/paradox.")
                if not viral_check["cta_ok"]:
                    st.warning("⚠️ Generic CTA detected — use a Part-2 Cliffhanger or Emotional Share Trigger.")
                st.caption(script_source_badge)

                _render_voiceover_section(full_script, f"story_{idx}_{story['title'][:12]}")

                characters_list = load_characters()
                combined_story_text = (
                    f"{story.get('title', '')} {chosen_hook} {full_script} "
                    + " ".join(str(v) for v in story.get("direction_beats", {}).values())
                )
                auto_detected = auto_detect_characters(combined_story_text, characters_list)
                selected_chars = st.multiselect(
                    "Detected Characters (auto-filled — edit only if needed)",
                    options=[c["name"] for c in characters_list],
                    default=auto_detected,
                    key=f"chars_story_{idx}_{story['title'][:15]}",
                )

                base_master_prompt = (
                    story["claude_master_prompt"]
                    if chosen_hook == story["best_hook"] and "claude_master_prompt" in story
                    else build_claude_ready_master_prompt(story, chosen_hook)
                )
                active_master_prompt = _inject_character_refs_into_prompt(
                    base_master_prompt, selected_chars, characters_list
                )

                story_seo = generate_story_seo_package(story, chosen_hook, HASHTAGS_PATH)
                st.markdown("**📈 Instagram SEO Caption, Pinned Comment & Hashtags**")
                st.code(story_seo["seo_caption"], language="text", wrap_lines=True)
                st.code(story_seo["pinned_comment"], language="text", wrap_lines=True)
                st.code(story_seo["hashtags"], language="text", wrap_lines=True)

                col_dir, col_prm = st.columns(2)
                with col_dir:
                    st.markdown("**Copy Full Story Direction**")
                    st.code(build_full_story_direction(story, chosen_hook), language="markdown")
                with col_prm:
                    st.markdown("**Copy Complete Claude Master Prompt**")
                    st.code(active_master_prompt, language="markdown")
                    sec5_idx = active_master_prompt.find("## 5. CHARACTER CONSISTENCY REFERENCES")
                    if sec5_idx != -1:
                        st.markdown("**Copy Complete Section 5 + 6 for `master_prompt.txt`**")
                        st.code(active_master_prompt[sec5_idx:], language="markdown")
                    st.download_button(
                        label="📥 Download Claude Prompt (.txt)",
                        data=active_master_prompt,
                        file_name=f"claude_prompt_{idx}.txt",
                        mime="text/plain",
                        key=f"dl_prompt_{idx}_{story['title'][:15]}",
                    )

                fav_col, blk_col = st.columns(2)
                with fav_col:
                    if st.button("⭐ Add to Favorites", key=f"fav_btn_{idx}_{story['title'][:15]}"):
                        favs = load_favorites()
                        favs.append(
                            {
                                "id": f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{idx}",
                                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                "title": story["title"],
                                "epic": story["epic"],
                                "format": story["format"],
                                "target_runtime": story["target_runtime"],
                                "chosen_hook": chosen_hook,
                                "full_script": full_script,
                                "claude_master_prompt": active_master_prompt,
                                "seo_caption": story_seo["seo_caption"],
                                "pinned_comment": story_seo["pinned_comment"],
                                "hashtags": story_seo["hashtags"],
                                "status": "Working On",
                            }
                        )
                        save_favorites(favs)
                        st.success(f"Added '{story['title']}' to ⭐ Favorites!")
                with blk_col:
                    if st.button("📌 Mark as Used / Save to Backlog", key=f"backlog_btn_{idx}_{story['title'][:15]}"):
                        backlog_df = pd.read_csv(BACKLOG_PATH) if BACKLOG_PATH.exists() else pd.DataFrame()
                        new_entry = pd.DataFrame(
                            [
                                {
                                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                    "title": story["title"],
                                    "epic": story["epic"],
                                    "format": story["format"],
                                    "target_runtime": story["target_runtime"],
                                    "selected_hook": chosen_hook,
                                    "status": "Planned",
                                }
                            ]
                        )
                        pd.concat([backlog_df, new_entry], ignore_index=True).to_csv(BACKLOG_PATH, index=False)
                        st.success(f"Saved '{story['title']}' to `data/story_backlog.csv`!")

    # Favorites (Working On)
    st.markdown("---")
    st.subheader("⭐ Favorites (Working On)")
    favorites_list = load_favorites()
    if favorites_list:
        st.download_button(
            label="📥 Download Favorites JSON (Backup)",
            data=json.dumps(favorites_list, indent=2, ensure_ascii=False),
            file_name="puranic_tales_favorites.json",
            mime="application/json",
        )
        status_options = [
            "Working On",
            "ElevenLabs Audio Done",
            "Animating in Claude",
            "Ready to Post",
            "Posted",
        ]
        for f_idx, fav in enumerate(favorites_list):
            fav_id = fav.get("id", str(f_idx))
            cur_status = fav.get("status", "Working On")
            status_idx = status_options.index(cur_status) if cur_status in status_options else 0
            with st.expander(f"⭐ {fav.get('title')}  •  [{cur_status}]  •  [{fav.get('epic')}]", expanded=False):
                new_status = st.selectbox(
                    "Status",
                    options=status_options,
                    index=status_idx,
                    key=f"fav_status_{fav_id}",
                )
                if new_status != cur_status:
                    favorites_list[f_idx]["status"] = new_status
                    save_favorites(favorites_list)
                    st.rerun()

                with st.expander("🎙️ Full Script (ElevenLabs)", expanded=False):
                    st.code(fav.get("full_script", ""), language="text", wrap_lines=True)
                    _render_voiceover_section(fav.get("full_script", ""), f"fav_{fav_id}")
                with st.expander("🎬 Claude Master Prompt", expanded=False):
                    fav_chars_list = load_characters()
                    fav_combined_text = f"{fav.get('title', '')} {fav.get('chosen_hook', '')} {fav.get('full_script', '')}"
                    fav_auto_detected = auto_detect_characters(fav_combined_text, fav_chars_list)
                    fav_selected_chars = st.multiselect(
                        "Detected Characters (auto-filled — edit only if needed)",
                        options=[c["name"] for c in fav_chars_list],
                        default=fav_auto_detected,
                        key=f"chars_fav_{fav_id}",
                    )
                    fav_prompt = _inject_character_refs_into_prompt(
                        fav.get("claude_master_prompt", ""), fav_selected_chars, fav_chars_list
                    )
                    st.code(fav_prompt, language="markdown")
                with st.expander("📝 SEO Caption + Pinned Comment + Hashtags", expanded=False):
                    st.code(fav.get("seo_caption", ""), language="text", wrap_lines=True)
                    st.code(fav.get("pinned_comment", ""), language="text", wrap_lines=True)
                    st.code(fav.get("hashtags", ""), language="text", wrap_lines=True)

                if st.button("🗑️ Remove", key=f"fav_del_{fav_id}"):
                    updated = [item for i, item in enumerate(favorites_list) if i != f_idx]
                    save_favorites(updated)
                    st.rerun()
    else:
        st.info("No favorites saved yet. Click '⭐ Add to Favorites' on any generated story above.")

    # Characters Library
    st.markdown("---")
    st.subheader("🎭 Characters Library (2D Paper-Cutout Specs)")
    chars_data = load_characters()
    st.download_button(
        label="📥 Download characters.json",
        data=json.dumps(chars_data, indent=2, ensure_ascii=False),
        file_name="characters.json",
        mime="application/json",
    )
    if chars_data:
        chars_df = pd.DataFrame(chars_data)
        edited_chars_df = st.data_editor(
            chars_df,
            use_container_width=True,
            num_rows="dynamic",
            key="characters_editor",
        )
        if st.button("💾 Save Characters Library"):
            save_characters(edited_chars_df.fillna("").to_dict(orient="records"))
            st.success("Saved changes to `data/characters.json`!")
    else:
        st.info("No characters in `data/characters.json` yet.")

    # Local History Logger Table
    st.markdown("---")
    st.subheader("📊 Pre-Publish & Post-Publish History Logger")
    history_df = load_history()
    if not history_df.empty:
        edited_df = st.data_editor(
            history_df,
            use_container_width=True,
            num_rows="dynamic",
            key="history_editor",
        )
        if st.button("Update History Table"):
            edited_df.to_csv(HISTORY_PATH, index=False)
            st.success("Updated `data/history.csv` with your Instagram stats!")
    else:
        st.info("No reels logged yet. Upload a `.mp4` above and click Save Analysis.")


if __name__ == "__main__":
    main()
