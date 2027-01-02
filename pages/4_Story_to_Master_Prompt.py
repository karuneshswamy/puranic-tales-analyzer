"""Story -> Master Prompt Generator (100% Local, Zero API Keys)."""

from __future__ import annotations

import hashlib
import io
import os
import re
import tempfile
import zipfile
import streamlit as st
from analyzer.character_manager import (
    detect_known_characters,
    find_pending_new_characters,
    save_approved_characters,
)
from analyzer.prompt_builder import (
    build_beat_mapping_block,
    build_character_and_prop_block,
    build_reel_mode_block,
    build_section0_mode_rules,
    detect_reel_mode,
    extract_short_title,
    inject_visual_beat_plan,
    resolve_single_duration,
    sync_beat_plan_to_audio,
)
from analyzer.srt_generator import generate_synced_srt
from analyzer.viral_batch_extractor import _load_master_prompt

st.set_page_config(page_title="Puranic tales", page_icon="✨", layout="centered", initial_sidebar_state="collapsed")

from utils.ui_theme import apply_puranic_theme
from utils.mobile_ui import inject_mobile_css
apply_puranic_theme()
inject_mobile_css()


def _get_gemini_key() -> str:
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        return os.getenv("GEMINI_API_KEY", "").strip()


_CACHE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "last_generated_cache.json")
_PERSIST_KEYS = (
    "ms_package",
    "ms_selected_opt",
    "tm_package",
    "ns_current_story",
    "p4_story_script",
    "p4_reel_title",
    "p4_beat_plan",
    "p4_generated_prompt",
    "p4_compressed_prompt",
    "p4_compressed_note",
    "vp_package",
)


def _restore_persisted_stories() -> None:
    if st.session_state.get("_p4_cache_loaded"):
        return
    st.session_state["_p4_cache_loaded"] = True
    if not os.path.exists(_CACHE_PATH):
        return
    try:
        import json
        with open(_CACHE_PATH, encoding="utf-8") as fh:
            saved = json.load(fh)
        if isinstance(saved, dict):
            for k in _PERSIST_KEYS:
                if k in saved and saved[k] not in (None, "") and k not in st.session_state:
                    st.session_state[k] = saved[k]
    except Exception:
        pass


def _save_persisted_stories() -> None:
    try:
        import json
        os.makedirs(os.path.dirname(_CACHE_PATH), exist_ok=True)
        payload = {k: st.session_state.get(k) for k in _PERSIST_KEYS if k in st.session_state}
        with open(_CACHE_PATH, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
    except Exception:
        pass


_restore_persisted_stories()

st.markdown(
    """
    <div class="pt-hero">
      <h1>Puranic tales</h1>
      <div class="pt-hero-divider"></div>
      <p>Story → Master Prompt Generator • @puranic._tales</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "p4_pending_view" in st.session_state:
    st.session_state["p4_workspace_view"] = st.session_state.pop("p4_pending_view")

_p4_view = st.radio(
    "Workspace Mode",
    [
        "Story → Master Prompt",
        "Mini Story (25–40s Viral)",
        "3 Mantras (25–35s Viral Mode)",
        "New Story (No Repeats)",
        "🔥 Viral Playbook",
        "Claude 2-Chat Flow",
    ],
    horizontal=True,
    label_visibility="collapsed",
    key="p4_workspace_view",
)

if _p4_view == "🔥 Viral Playbook":
    from analyzer.story_picker import load_done_titles, mark_story_done
    from analyzer.three_mantras import (
        DEITY_OPTIONS,
        generate_three_mantra_gemini,
        generate_three_mantra_package,
        get_last_three_mantra_error,
        load_used_mantras,
        save_used_mantra,
    )
    from analyzer.viral_stories import (
        VIRAL_ARCHETYPES,
        apply_elevenlabs_v3_tags,
        generate_viral_story_gemini,
        generate_viral_story_package,
        get_last_viral_story_error,
        load_used_viral_stories,
        save_used_viral_story,
    )
    from utils.ui_theme import render_copy_button

    st.caption("Choose **3 Mantras** or **Viral Story** — unlimited, non-repeating Reels modeled on our **Top-50 Mantra & Top-27 Storytelling IG study**.")

    vp_kind = st.selectbox(
        "What do you want to generate?",
        [
            "3 Mantras / 3 Naam (Saveable Utility • 140K–851K)",
            "Viral Story (Top-27 IG Archetypes • 58K–5.7M)",
        ],
        index=0,
        key="vp_content_type",
    )
    vp_gem_key = _get_gemini_key()

    if vp_kind.startswith("Viral Story"):
        vp_c1, vp_c2 = st.columns(2)
        with vp_c1:
            vp_arch = st.selectbox("Storytelling Archetype", VIRAL_ARCHETYPES, index=0, key="vp_archetype")
        with vp_c2:
            vp_story_deity = st.selectbox("Focus God / Figure (Optional)", DEITY_OPTIONS, index=0, key="vp_story_deity")
        if st.button("🚀 Generate Unique Viral Story (No Repeat)", type="primary", use_container_width=True, key="vp_gen_story_btn"):
            _vs_hist = load_used_viral_stories()
            _vs_seen_keys = set(st.session_state.get("vp_seen_story_keys", [])) | set(_vs_hist["keys"]) | set(load_done_titles())
            _vs_seen_titles = set(st.session_state.get("vp_seen_story_titles", [])) | set(_vs_hist["titles"])
            _vs_used_arch = list(st.session_state.get("vp_used_archetypes", []) or _vs_hist["archetypes"])
            vp_story_new = None
            if vp_gem_key:
                vp_story_new = generate_viral_story_gemini(
                    vp_gem_key,
                    archetype=vp_arch,
                    deity=vp_story_deity,
                    seen_keys=_vs_seen_keys,
                    seen_titles=_vs_seen_titles,
                    used_archetypes=_vs_used_arch,
                    dur=38,
                )
            if vp_story_new is None:
                _vs_err = get_last_viral_story_error()
                if vp_gem_key and _vs_err:
                    st.caption(f"Gemini fallback used ({_vs_err})")
                vp_story_new = generate_viral_story_package(
                    archetype=vp_arch,
                    deity=vp_story_deity,
                    seen_keys=_vs_seen_keys | _vs_seen_titles,
                    used_archetypes=_vs_used_arch,
                    dur=38,
                )
            _vs_seen_keys.add(vp_story_new["combo_key"])
            _vs_seen_titles.add(vp_story_new["title"])
            if vp_story_new["archetype"] in _vs_used_arch:
                _vs_used_arch = []
            _vs_used_arch.append(vp_story_new["archetype"])
            st.session_state["vp_seen_story_keys"] = list(_vs_seen_keys)
            st.session_state["vp_seen_story_titles"] = list(_vs_seen_titles)
            st.session_state["vp_used_archetypes"] = _vs_used_arch
            st.session_state["vp_package"] = vp_story_new
            save_used_viral_story(vp_story_new["combo_key"], vp_story_new["title"], vp_story_new["archetype"])
            _save_persisted_stories()
    else:
        vp_deity = st.selectbox("Focus God (Top-Reach Auto-Rotate)", DEITY_OPTIONS, index=0, key="vp_deity")
        if st.button("🚀 Generate Viral Mantra Reel (Unlimited • No Repeat)", type="primary", use_container_width=True, key="vp_gen_btn"):
            _vp_hist = load_used_mantras()
            _vp_seen = set(st.session_state.get("vp_seen_combos", [])) | set(_vp_hist["combos"]) | set(load_done_titles())
            _vp_probs = set(st.session_state.get("vp_seen_problems", [])) | set(_vp_hist["problems"])
            _vp_gods = list(st.session_state.get("vp_used_deities", []) or _vp_hist["deities"])
            vp_pkg_new = None
            if vp_gem_key:
                vp_pkg_new = generate_three_mantra_gemini(
                    "Auto (Gemini Picks Daily Problem)", "", 22, vp_gem_key,
                    deity=vp_deity, used_deities=_vp_gods, seen_combos=_vp_seen,
                    emotion="Auto (Match Problem + Gemini)", fast_hook=True, seen_problems=_vp_probs,
                )
            if vp_pkg_new is None:
                _vp_err = get_last_three_mantra_error()
                if vp_gem_key and _vp_err:
                    st.caption(f"Gemini fallback used ({_vp_err})")
                vp_pkg_new = generate_three_mantra_package(
                    "Auto (Gemini Picks Daily Problem)", "", 22,
                    seen_combos=_vp_seen, deity=vp_deity, used_deities=_vp_gods,
                    emotion="Auto (Match Problem + Gemini)", fast_hook=True, seen_problems=_vp_probs,
                )
            vp_pkg_new["kind"] = "mantra"
            _vp_seen.add(vp_pkg_new["combo_key"])
            _vp_probs.add(vp_pkg_new.get("topic", ""))
            if vp_pkg_new["deity"] in _vp_gods:
                _vp_gods = []
            _vp_gods.append(vp_pkg_new["deity"])
            st.session_state["vp_seen_combos"] = list(_vp_seen)
            st.session_state["vp_seen_problems"] = list(_vp_probs)
            st.session_state["vp_used_deities"] = _vp_gods
            st.session_state["vp_package"] = vp_pkg_new
            save_used_mantra(vp_pkg_new["combo_key"], vp_pkg_new.get("topic", ""), vp_pkg_new.get("deity", ""))
            _save_persisted_stories()

    _vp_pkg = st.session_state.get("vp_package")
    if _vp_pkg:
        _vp_src = "Gemini AI" if _vp_pkg.get("source") == "gemini_ai" else "Built-in Bank"
        _vp_is_story = _vp_pkg.get("kind") == "story"
        if _vp_is_story:
            _vp_hist_cnt = len(load_used_viral_stories()["titles"])
            _vp_meta = (
                f"Type: **Viral Story** • Archetype: **{_vp_pkg.get('archetype', '')}** • "
                f"Figure: **{_vp_pkg.get('deity', '')}** • Source: _{_vp_pkg.get('source_ref', '')}_ • "
                f"_{_vp_src}_ • Saved: **{_vp_hist_cnt}** (never repeats)"
            )
        else:
            _vp_hist_cnt = len(load_used_mantras()["combos"])
            _vp_meta = (
                f"Type: **3 Mantras** • Focus Deity: **{_vp_pkg.get('deity', '')}** • "
                f"{_vp_pkg.get('title', '')} • _{_vp_src}_ • History saved: **{_vp_hist_cnt}** (never repeats)"
            )
        st.caption(_vp_meta)
        if st.button("Send All to Story → Master Prompt", type="primary", use_container_width=True, key="vp_send_all"):
            mark_story_done(_vp_pkg.get("combo_key", _vp_pkg.get("title", _vp_pkg["topic"])))
            st.session_state["p4_story_script"] = _vp_pkg["hinglish_script"]
            st.session_state["p4_reel_title"] = _vp_pkg.get("title", _vp_pkg["topic"])
            st.session_state["p4_beat_plan"] = _vp_pkg["beat_plan"]
            st.session_state["p4_include_beat_plan"] = True
            st.session_state["p4_pending_view"] = "Story → Master Prompt"
            _save_persisted_stories()
            st.rerun()

        st.markdown(
            f'<div class="pt-report-card"><h4>1. Clean Script in Hinglish ({_vp_pkg["duration_sec"]}s — Top-50 Format)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.93rem;line-height:1.6;">{_vp_pkg["hinglish_script"]}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(_vp_pkg["hinglish_script"], label="Copy Hinglish Script")

        _vp_tts_tagged = apply_elevenlabs_v3_tags(
            _vp_pkg.get("tts_script_hindi", ""),
            kind="story" if _vp_is_story else "mantra",
            archetype=_vp_pkg.get("archetype", ""),
        )
        _vp_tts_html = _vp_tts_tagged.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        st.markdown(
            '<div class="pt-report-card"><h4>2. TTS Script + ElevenLabs v3 (Devanagari Hindi)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.93rem;line-height:1.6;">{_vp_tts_html}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(_vp_tts_tagged, label="Copy Hindi TTS Script")

        st.markdown(
            f'<div class="pt-report-card"><h4>3. 100K+ Winner Beat Map &amp; Cover Blueprint ({_vp_pkg["duration_sec"]}s)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.86rem;line-height:1.55;">{_vp_pkg["beat_plan"]}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(_vp_pkg["beat_plan"], label="Copy Beat Map")

        if _vp_pkg.get("ig_caption"):
            _vp_ig_caption = _vp_pkg["ig_caption"]
        else:
            import re as _re_vp
            _vp_raw_script = (_vp_pkg.get("hinglish_script", "") or "").strip()
            _vp_lines = [l.strip() for l in _vp_raw_script.splitlines() if l.strip()]
            _vp_hook_src = _vp_lines[0] if _vp_lines else (_vp_pkg.get("title", "") or "")
            _vp_sent_match = _re_vp.split(r"(?<=[.!?])\s+", _vp_hook_src)
            _vp_hook = (_vp_sent_match[0] if _vp_sent_match else _vp_hook_src).strip()
            if len(_vp_hook) > 110:
                _vp_hook = _vp_hook[:107].rstrip() + "..."
            _vp_god_raw = (_vp_pkg.get("deity", "") or "").split("(", 1)[0].strip()
            _vp_god_slug = "".join(ch for ch in _vp_god_raw if ch.isalnum()) or "Bhakti"
            _vp_topic = (_vp_pkg.get("topic", "") or _vp_pkg.get("title", "")).strip()
            _vp_cta_m = _re_vp.search(r"comment(?:\s+mein\s+likhein|\s+karein)?\s*[:\-–]\s*([^\n.!?]+)", _vp_raw_script, _re_vp.IGNORECASE)
            _vp_comment_cta = _vp_cta_m.group(1).strip() if _vp_cta_m else f"Jai {_vp_god_raw}"
            _vp_tags_5 = [
                f"#{_vp_god_slug}",
                "#MantraReels",
                "#PuranicTales",
                "#SanatanDharma",
                "#BhaktiReels",
            ]
            _vp_seo_kw = f"{_vp_god_raw} mantra · {_vp_topic} · daily mantra · powerful Hindi mantra · Puranic Tales"
            _vp_ig_caption = (
                f"🙏 {_vp_hook}\n\n"
                f"📌 Save kar lo taaki zaroorat ke waqt turant yaad aaye\n"
                f"📤 Us dost ya family member ko bhejo jise iski zaroorat hai\n"
                f"💬 Comment mein likhein: {_vp_comment_cta}\n\n"
                f"✨ Daily 3-Mantra Reels ke liye follow karein: @puranic._tales\n"
                f"·\n"
                f"·\n"
                f"{' '.join(_vp_tags_5)}\n"
                f"{_vp_seo_kw}"
            )
        _vp_ig_html = _vp_ig_caption.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        st.markdown(
            '<div class="pt-report-card"><h4>4. Ready-to-Post Instagram Caption (5 #Hashtags + SEO Keywords)</h4>'
            '<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.92rem;line-height:1.68;font-family:Inter,-apple-system,sans-serif;">'
            f'{_vp_ig_html}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(_vp_ig_caption, label="📋 1-Tap Copy Caption & Hashtags")

    st.markdown("---")
    st.caption("Reference: Extracted from **Top 50 Viral Instagram Mantra Reels (`61K–3.1M likes`)** + your **48 `@puranic._tales` Reels (`140K–851K`)**.")

    st.markdown(
        '<div class="pt-report-card"><h4>1. Your Proven Growth Formula (80 / 20 Rule)</h4>'
        '<div style="color:#F4F4F5;font-size:0.9rem;line-height:1.65;">'
        '• <b>80% Reels → 3 Mantras / 3 Naam Utility</b> (<i>851K Krishna • 575K Kaal Bhairav • 397K Durga • 280K Mahadev • 198K Kali • 140K Jagannath</i>)<br>'
        '• <b>20% Reels → Stories</b> (max 1 in 5 — ONLY when tied to 1 strong Mantra/Remedy)<br>'
        '• <b>Top-Reach Gods:</b> Kaal Bhairav, Jagannath, Krishna, Durga, Hanuman, Shiva, Rama, Narasimha, Kali, Ganesha, Lakshmi, Shani'
        '</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="pt-report-card" style="margin-top:12px;"><h4>2. Exact 3-Zone Poster Cover Blueprint (cover_9x16.png)</h4>'
        '<div style="color:#F4F4F5;font-size:0.9rem;line-height:1.65;">'
        '• <b>TOP ZONE:</b> Giant bold 2–4 word desi pain hook (<code>NAZAR LAG RAHI HAI?</code>, <code>ACHANAK DARR?</code>, <code>GUSSA SHANT</code>)<br>'
        '• <b>CENTER ZONE:</b> Bright symmetrical glowing deity face + ornate halo (NO dark muddy shadows!)<br>'
        '• <b>BOTTOM ZONE:</b> Giant bold <code>[GOD] KE 3 MANTRA / 3 NAAM</code> promise (missing on 1.8K flops!)<br>'
        '• <b>Safe Crop:</b> Keep face + text inside <code>y=420–1450px</code> for Instagram grid preview'
        '</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="pt-report-card" style="margin-top:12px;"><h4>3. 5 Proven Top-50 Viral Hook Templates</h4>'
        '<div style="color:#F4F4F5;font-size:0.9rem;line-height:1.65;">'
        '1. <code>[GOD] Ji ko maante ho? Toh yeh 3 mantra yaad kar lo.</code> <i>(2.1M likes pattern)</i><br>'
        '2. <code>Sirf 3 baar suno — [daily benefit].</code> <i>(1.2M & 670K likes pattern)</i><br>'
        '3. <code>Ghar se nikalne se pehle yeh 3 naam zaroor bolna!</code> <i>(1M shares pattern)</i><br>'
        '4. <code>Padha hua bhool jaate ho? Exam se pehle yeh 3 mantra.</code> <i>(138K likes / 123K shares)</i><br>'
        '5. <code>Raat ko man shant nahi rehta? Sone se pehle [GOD] ke 3 naam.</code> <i>(851K views — YOUR #1!)</i>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="pt-report-card" style="margin-top:12px;"><h4>4. Break Trial Reel 1.3K Plateau Checklist</h4>'
        '<div style="color:#F4F4F5;font-size:0.9rem;line-height:1.65;">'
        '• <b>Skip Rate (0–3s):</b> Target <b>&lt; 40%</b> (Bright Frame 0 face + simple desi hook, NO English jargon like Panic/Overthinking)<br>'
        '• <b>Share Rate:</b> Target <b>&gt;= 4%</b> (Use specific dost CTA: <i>"Us dost ko bhejo jiska exam aa raha hai"</i>)<br>'
        '• <b>Save Rate:</b> Target <b>&gt;= 3%</b> (Use time-anchors: <i>sone se pehle / subah / ghar se nikalne se pehle</i>)<br>'
        '• <b>Follow Pill:</b> <code>FOLLOW @puranic._tales • DAILY REELS</code><br>'
        '• <b>Hashtags (2026–2027 Meta):</b> <b>5 #hashtags</b> + plain-text SEO keywords<br>'
        '• <b>Best Posting Times:</b> Night <b>8:30–10:00 PM</b> & Morning <b>6:30–8:00 AM</b>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    _vp_ideas = (
        "1. BURE SAPNE AA RAHE? | HANUMAN JI KE 3 NAAM | 9:00 PM\n"
        "2. PAISA TIK NAHI RAHA? | MAA LAKSHMI KE 3 MANTRA | 7:00 AM\n"
        "3. AKELE SAFAR KAR RAHE? | KAAL BHAIRAV KE 3 NAAM | 8:30 PM\n"
        "4. PADHAI MEIN FOCUS NAHI? | MAA SARASWATI KE 3 MANTRA | 6:30 AM\n"
        "5. RUKA HUA KAAM? | GANPATI JI KE 3 NAAM | 7:30 AM\n"
        "6. DIL BHAARI LAG RAHA? | SHRI JAGANNATH KE 3 NAAM | 9:30 PM\n"
        "7. KISI KI NAZAR LAGI? | NARASIMHA DEV KE 3 MANTRA | 8:30 PM\n"
        "8. SUBAH UTHNE SE PEHLE | SURYA DEV KE 3 NAAM | 6:30 AM\n"
        "9. SHANI KI SADE SAATI? | SHANI DEV KE 3 MANTRA | 8:00 PM\n"
        "10. GHAR MEIN KALESH? | SHRI RAM KE 3 NAAM | 9:00 PM"
    )
    st.markdown(
        '<div class="pt-report-card" style="margin-top:12px;"><h4>5. Next 10 Ready-to-Post High-Reach Ideas</h4>'
        f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.86rem;line-height:1.6;">{_vp_ideas}</div></div>',
        unsafe_allow_html=True,
    )
    render_copy_button(_vp_ideas, label="Copy 10 Viral Ideas")

    st.markdown(
        '<div class="pt-report-card" style="margin-top:12px;"><h4>6. 7 Viral Storytelling Archetypes (27+ IG Reels • 58K–5.7M Likes)</h4>'
        '<div style="color:#F4F4F5;font-size:0.88rem;line-height:1.68;">'
        '<b>1. Moral Dilemma / Karmic Twist Fable</b> <i>(2.6M–3.3M likes • Highest comments + shares)</i><br>'
        '• Ex: <code>@kushkreatesyt</code> (Barbarik/Krishna, 2.6M likes, 161K shares) • <code>@kavimotion4</code> (Rama’s ring, 3.3M likes, 337K shares)<br>'
        '• Style: Bright 2D cartoon or shadow-puppetry • Torn-paper yellow/white headline pills • Ends with a debate question (<i>"Sahi kiya ya galat?"</i>)<br><br>'
        '<b>2. Untold "Why Did X Happen?" Backstory</b> <i>(265K–1.3M likes • Save + Authority Magnet)</i><br>'
        '• Ex: <code>@kaal.aur.karma</code> (Yudhishthir & dog, 1.3M likes, 218K shares) • <code>@divinestoriesstudio</code> (Sampati, 539K) • <code>@almost.relevant7</code> (Parshuram Pt 2, 383K)<br>'
        '• Style: Moody 2D painterly or felt-cutout • Word-by-word gold active highlight • Adds <b>SOURCE</b> (Parva/Adhyaya) in caption for trust!<br><br>'
        '<b>3. Epic Climax / "What If" Spectacle</b> <i>(77K–5.7M likes • Highest raw reach)</i><br>'
        '• Ex: <code>@ray.creativee</code> (Draupadi prayer, 5.7M) • <code>@rachnakaar.cgi</code> (Viraat Roop, 2.7M) • <code>@yaksha.ai</code> (Krishna vow-break, 524K)<br>'
        '• Style: Letterboxed 16:9 or full-bleed cinematic + <i>Hai Katha Sangram Ki</i> BGM • Zero clutter text<br><br>'
        '<b>4. Deity POV / Emotional Confession</b> <i>(58.6K–1.6M likes • High DM-share)</i><br>'
        '• Ex: <code>@thelostpuranas</code> (<i>"Keshav, main Gita bhool gaya hoon"</i>, 58.6K) • <code>@driven.beast</code> (1.6M likes)<br>'
        '• Style: Extreme close-up eye/portrait • Reflective ambient flute/piano<br><br>'
        '<b>5. Dark Afterlife & Forbidden Lore (Garud Puran)</b> <i>(509K likes • 144K shares)</i><br>'
        '• Ex: <code>@shlokrahasya</code> (<i>"Marne ke baad aatma ke 16 nagar!"</i>, 509K) • <code>@puranlok.official</code> (Ep 19/23 series)<br>'
        '• Style: Dark maroon radial starburst + 2D puppetry + top pill badge (<code>रोचक कथा • गरुड़ पुराण</code>) + gold active word<br><br>'
        '<b>6. Counter-Intuitive Philosophy / Myth-Buster</b> <i>(27.4K+ likes • High save/share)</i><br>'
        '• Ex: <code>@vfx_nishant</code> (<i>"Bhagwan ko kisi cheez ki kami nahi… phir roz puja kyun?"</i>, 8,465 shares)<br>'
        '• Style: Soft pastel devotional 2D illustration + gold diamond pill<br><br>'
        '<b>7. Serialized Daily Challenge (Day X/365 • 1/700)</b> <i>(44% share-to-like ratio!)</i><br>'
        '• Ex: <code>@hyeakhil</code> (<i>"Day 1/365 of Bhagavad Gita"</i>, 94.3K likes, <b>41.9K shares</b>) • <code>@shubh.tithi_</code> (21-day Sankalp)<br>'
        '• Style: Minimal editorial poster • CTA: <i>"Comment mein likho DIN 1"</i>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    _vp_story_hooks = (
        "1. [HERO] ne [shocking sacrifice] kyun kiya? (Untold 'Why' — 1.3M likes)\n"
        "2. [DEITY] ne maanga [precious thing] — Diya ya Nahi? (Binary Cliffhanger — 2.6M likes)\n"
        "3. [FAMOUS CHAR] ka [unknown relation] kaun tha? Jiske saath [fate]... (Hidden Fact — 539K likes)\n"
        "4. [GRANTH] ke [Number] [hidden/shocking secrets]! (Forbidden Lore — 509K likes)\n"
        "5. What if [DEITY A] was in [EPIC B]? / [DEITY] breaking His own vow! (Crossover/Climax — 524K–5.7M)\n"
        "6. [DEITY]... main [sacred lesson] bhool gaya hoon. (Emotional POV — 58.6K–1.6M)\n"
        "7. Day 1/365 of [TEXT] / Episode 19/23 (Serialized Habit — 44% share-to-like!)"
    )
    st.markdown(
        '<div class="pt-report-card" style="margin-top:12px;"><h4>7. 7 Viral Storytelling Hook Templates + Best CTA & Source Rule</h4>'
        f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.86rem;line-height:1.62;">{_vp_story_hooks}</div>'
        '<div style="color:#F5D061;font-size:0.84rem;margin-top:10px;line-height:1.55;">'
        '• <b>Pro Tip — Cite the Source:</b> Add <i>SOURCE: Mahabharata / Garud Puran, Adhyaya X</i> in captions for instant trust.<br>'
        '• <b>Best Audio Pairing:</b> Epic war/climax → <i>Hai Katha Sangram Ki</i> • Emotional/philosophy → Soft flute / acoustic instrumental.<br>'
        '• <b>Best CTA by Archetype:</b> Dilemma → <i>"Sahi kiya ya galat?"</i> • Garud Puran → Tradition poll • Challenge → <i>"Comment: DIN 1"</i>'
        '</div></div>',
        unsafe_allow_html=True,
    )
    render_copy_button(_vp_story_hooks, label="📋 1-Tap Copy 7 Storytelling Hooks")
    st.stop()

if _p4_view == "Claude 2-Chat Flow":
    from utils.ui_theme import render_copy_button

    _chat1_prompt = (
        "ONLY write and output the complete single-file render.py script "
        "(skia-python, 1080×1920, 30 FPS). DO NOT render frames, DO NOT run ffmpeg, "
        "DO NOT use WebSearch/WebFetch, and DO NOT create task checklists."
    )
    _chat2_prompt = (
        "Run render.py to generate all 1080×1920 @ 30 FPS frames, trim leading silence "
        "(silencedetect -40dB:0.02, silenceremove if silence_start <= 0.02), encode with "
        "ffmpeg -v error -c:v libx264 -preset veryfast -crf 23 -maxrate 2.8M -bufsize 5.6M "
        "-pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart, and return ONLY the final "
        "MP4 + 6-frame contact sheet. DO NOT edit the artwork or use WebSearch."
    )

    st.caption("Save **70–80% Claude High-model quota** with **0% quality loss** (pixel-for-pixel identical MP4).")

    st.markdown(
        '<div class="pt-report-card"><h4>Step 1 — Claude Chat #1 (High Mode): Write render.py Only</h4>'
        '<p style="color:#8B949E;font-size:0.84rem;margin:0 0 8px 0;">Paste your full Master Prompt + attach <code>input.mp3</code> + add this line at the bottom:</p>'
        f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.92rem;line-height:1.55;">{_chat1_prompt}</div></div>',
        unsafe_allow_html=True,
    )
    render_copy_button(_chat1_prompt, label="Copy Chat #1 Prompt")

    if st.session_state.get("p4_generated_prompt"):
        _combined_c1 = st.session_state["p4_generated_prompt"].rstrip() + f"\n\n---\n{_chat1_prompt}"
        with st.expander("Ready-to-Copy: Full Master Prompt + Chat #1 Line", expanded=False):
            st.code(_combined_c1, language="markdown")

    st.markdown(
        '<div class="pt-report-card" style="margin-top:14px;"><h4>Step 2 — Claude Chat #2 (Low / Medium Mode): Render MP4 Only</h4>'
        '<p style="color:#8B949E;font-size:0.84rem;margin:0 0 8px 0;">Attach <code>render.py</code> + <code>input.mp3</code> and paste this:</p>'
        f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.92rem;line-height:1.55;">{_chat2_prompt}</div></div>',
        unsafe_allow_html=True,
    )
    render_copy_button(_chat2_prompt, label="Copy Chat #2 Prompt")
    st.stop()

if _p4_view == "Mini Story (25–40s Viral)":
    from analyzer.mini_story import generate_mini_story_gemini, generate_mini_story_package
    from analyzer.story_picker import load_done_titles, mark_story_done
    from analyzer.story_styles import STYLE_NAMES
    from analyzer.storyboard_100k import score_viral_hook
    from analyzer.three_mantras import DEITY_OPTIONS
    from utils.ui_theme import render_copy_button

    mc1, mc2 = st.columns([1.0, 1.4])
    with mc1:
        ms_deity = st.selectbox("Focus God", DEITY_OPTIONS, index=0, key="ms_deity")
    with mc2:
        ms_style = st.selectbox("Storytelling Style", STYLE_NAMES, index=0, key="ms_style")
    ms_idea = st.text_input("Optional Topic / Idea (leave blank for Gemini Auto)", placeholder="e.g., Arjun's doubt, Silent sacrifice, Exam fear...", key="ms_idea")
    ms_dur = st.slider("Target Duration (seconds)", min_value=25, max_value=40, value=30, step=1, key="ms_dur")

    ms_gem_key = _get_gemini_key()
    ms_use_ai = st.checkbox("Unlimited Real-Time AI via Gemini (falls back to bank)", value=bool(ms_gem_key), key="ms_use_ai")

    if st.button("Generate Mini Story Package", type="primary", use_container_width=True, key="ms_gen_btn"):
        seen_ms = set(st.session_state.get("ms_seen_titles", [])) | set(load_done_titles())
        used_ms_styles = list(st.session_state.get("ms_used_styles", []))
        pkg_ms = None
        if ms_use_ai and ms_gem_key:
            pkg_ms = generate_mini_story_gemini(
                ms_gem_key, ms_deity, ms_style, ms_dur, seen_titles=seen_ms, used_styles=used_ms_styles, custom_idea=ms_idea
            )
        if pkg_ms is None:
            from analyzer.mini_story import get_last_mini_story_error
            _ms_err = get_last_mini_story_error()
            if ms_use_ai and ms_gem_key and _ms_err:
                st.caption(f"Gemini fallback used ({_ms_err})")
            pkg_ms = generate_mini_story_package(
                ms_deity, ms_style, ms_dur, seen_titles=seen_ms, used_styles=used_ms_styles, custom_idea=ms_idea
            )
        seen_ms.add(pkg_ms["title"])
        st.session_state["ms_seen_titles"] = list(seen_ms)
        st.session_state["ms_used_styles"] = (used_ms_styles + [pkg_ms["style"]])[-15:]
        st.session_state["ms_package"] = pkg_ms
        st.session_state["ms_selected_opt"] = 0
        st.session_state["ms_opt_radio"] = 0
        _save_persisted_stories()

    ms_pkg = st.session_state.get("ms_package")
    if ms_pkg:
        _opts = ms_pkg.get("all_options") or []
        if len(_opts) > 1:
            _labels = [
                f"{'★ BEST • ' if i == 0 else ''}{opt.get('psych_score', '-')}/100 ({opt.get('psych_tier', '')}) — {opt.get('title', 'Option')} [{opt.get('psych_trigger', '')}]"
                for i, opt in enumerate(_opts)
            ]
            _cur_idx = int(st.session_state.get("ms_selected_opt", 0))
            if _cur_idx >= len(_opts):
                _cur_idx = 0
            _pick = st.radio(
                "3 Different Story Options (auto-sorted by Human Psychology)",
                range(len(_opts)),
                index=_cur_idx,
                format_func=lambda idx: _labels[idx],
                key="ms_opt_radio",
            )
            st.session_state["ms_selected_opt"] = _pick
            ms_pkg = _opts[_pick]

        _hk = score_viral_hook(ms_pkg["hinglish_script"], ms_pkg["style"])
        _src = "Gemini AI" if ms_pkg.get("source") == "gemini_ai" else "Built-in Bank"
        _nerve = f" • Nerve: _{ms_pkg['psych_trigger']}_" if ms_pkg.get("psych_trigger") else ""
        _ps = (
            f" • **Psych Auto-Pick: {ms_pkg['psych_score']}/100 ({ms_pkg['psych_tier']}, best of {ms_pkg.get('candidates_evaluated', '1')})**"
            if ms_pkg.get("psych_score")
            else ""
        )
        st.caption(f"Focus Deity: **{ms_pkg['deity']}** • Style: _{ms_pkg['style']}_{_nerve}{_ps} • **Hook Score: {_hk['score']}/100 ({_hk['tier']})** • _{_src}_")
        if ms_pkg.get("psych_reason"):
            st.caption(f"Why selected: _{ms_pkg['psych_reason']}_")
        if st.button("Send All to Story → Master Prompt", type="primary", use_container_width=True, key="ms_send_all"):
            mark_story_done(ms_pkg["title"])
            st.session_state["p4_story_script"] = ms_pkg["hinglish_script"]
            st.session_state["p4_reel_title"] = ms_pkg["title"]
            st.session_state["p4_beat_plan"] = ms_pkg["beat_plan"]
            st.session_state["p4_pending_view"] = "Story → Master Prompt"
            _save_persisted_stories()
            st.rerun()

        st.markdown(
            f'<div class="pt-report-card"><h4>1. Clean Script in Hinglish ({ms_pkg["duration_sec"]}s)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.93rem;line-height:1.6;">{ms_pkg["hinglish_script"]}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(ms_pkg["hinglish_script"], label="Copy Hinglish Script")

        st.markdown(
            '<div class="pt-report-card"><h4>2. TTS Script + ElevenLabs v3 (Hindi)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.93rem;line-height:1.6;">{ms_pkg["tts_script_hindi"]}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(ms_pkg["tts_script_hindi"], label="Copy Hindi TTS Script")

        st.markdown(
            f'<div class="pt-report-card"><h4>3. 100K Viral Storyboard (0.0–{ms_pkg["duration_sec"]}.0s, 1080×1920)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.86rem;line-height:1.55;">{ms_pkg["beat_plan"]}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(ms_pkg["beat_plan"], label="Copy 100K Storyboard")
    st.stop()

if _p4_view == "New Story (No Repeats)":
    from analyzer.story_picker import (
        CONTENT_TYPES,
        format_story_to_hinglish_draft,
        generate_fresh_story_gemini,
        list_epics,
        load_done_titles,
        load_story_bank,
        mark_story_done,
        pick_fresh_story,
        unmark_story_done,
    )
    from analyzer.story_styles import STYLE_NAMES, pick_story_style
    from utils.ui_theme import render_copy_button

    done_list = load_done_titles()
    c_type, c_ep, c_stat = st.columns([1.2, 1.2, 1.0])
    with c_type:
        ns_type = st.selectbox("Content Type", CONTENT_TYPES, index=0, key="ns_type")
    with c_ep:
        ns_epic = st.selectbox("Filter by Deity / Epic", list_epics(ns_type), index=0, key="ns_epic")
    total_bank = len(load_story_bank(ns_type))
    done_low = {x.lower() for x in done_list}
    remaining = sum(1 for x in load_story_bank(ns_type) if str(x.get("title", "")).strip().lower() not in done_low)
    with c_stat:
        st.metric("Unused Left", f"{remaining} / {total_bank}")

    ns_style_choice = st.selectbox("Storytelling Style (6 Human-Psychology Formats)", STYLE_NAMES, index=0, key="ns_style_choice")

    gem_key = ""
    try:
        gem_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        pass
    use_ai = st.checkbox(
        "Unlimited AI Mode via Gemini (brand-new scripts every click; falls back to Bank)",
        value=bool(gem_key),
        key="ns_use_ai",
    )

    if st.button("Generate New Unused Item", type="primary", use_container_width=True, key="ns_gen_btn"):
        seen_now = set(st.session_state.get("ns_seen_session", []))
        used_styles = list(st.session_state.get("ns_used_styles", []))
        chosen_style = pick_story_style(ns_style_choice, used_styles)
        if chosen_style["id"] in used_styles:
            used_styles = []
        used_styles.append(chosen_style["id"])
        st.session_state["ns_used_styles"] = used_styles

        picked = None
        if use_ai and gem_key:
            picked = generate_fresh_story_gemini(
                ns_epic, done_list + list(seen_now), gem_key, content_type=ns_type, style_dict=chosen_style
            )
        if picked is None:
            picked = pick_fresh_story(ns_epic, exclude_titles=seen_now, content_type=ns_type)
        if picked is None:
            picked = pick_fresh_story(ns_epic, exclude_titles=set(), content_type=ns_type)
            st.session_state["ns_seen_session"] = []
        if picked:
            picked = {**picked, "storytelling_style": picked.get("storytelling_style") or chosen_style["name"]}
            seen_list = list(st.session_state.get("ns_seen_session", []))
            seen_list.append(str(picked.get("title", "")))
            st.session_state["ns_seen_session"] = seen_list
            st.session_state["ns_current_story"] = picked
            _save_persisted_stories()
        else:
            st.warning("Everything in this filter is marked Done! Pick another type/epic or unmark one below.")

    cur = st.session_state.get("ns_current_story")
    if cur:
        cur_title = str(cur.get("title", "Untitled"))
        cur_script = str(cur.get("hinglish_script") or format_story_to_hinglish_draft(cur))
        cur_src = str(cur.get("source_reference", ""))
        cur_epic = str(cur.get("epic", "Puranas"))
        cur_kind = str(cur.get("content_type", "Stories"))
        cur_style = str(cur.get("storytelling_style", ""))
        is_done = cur_title.lower() in done_low
        st.markdown(
            f'<div class="pt-report-card"><h4>{cur_title}</h4>'
            f'<p style="color:#8B949E;font-size:0.82rem;margin:0 0 0.65rem 0;">{cur_kind} • {cur_epic}'
            + (f' • Style: <span style="color:#F5D061;">{cur_style}</span>' if cur_style else '')
            + (f' • {cur_src}' if cur_src else '')
            + '</p>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.92rem;line-height:1.6;">{cur_script}</div></div>',
            unsafe_allow_html=True,
        )
        b1, b2, b3 = st.columns(3)
        with b1:
            render_copy_button(cur_script, label="Copy Script")
        with b2:
            if not is_done:
                if st.button("Mark as Done (Never Repeat)", type="primary", use_container_width=True, key="ns_mark_done"):
                    mark_story_done(cur_title)
                    st.success(f"Marked '{cur_title}' as Done — it won't repeat!")
                    st.rerun()
            else:
                st.success("Already Marked Done")
        with b3:
            if st.button("Send to Story → Prompt", use_container_width=True, key="ns_send_btn"):
                mark_story_done(cur_title)
                from analyzer.storyboard_100k import build_100k_storyboard
                _wc = max(20, len(cur_script.split()))
                _est = max(20.0, min(55.0, round(_wc / 2.4, 1)))
                st.session_state["p4_story_script"] = cur_script
                st.session_state["p4_reel_title"] = cur_title
                st.session_state["p4_beat_plan"] = build_100k_storyboard(cur_title, cur_script, cur_style or "Cold-Open Action Scene", _est)
                _save_persisted_stories()
                st.session_state["p4_pending_view"] = "Story → Master Prompt"
                st.rerun()

        # 100K Viral Hook Score & Cinematic Storyboard
        from analyzer.storyboard_100k import build_100k_storyboard, score_viral_hook
        _hk = score_viral_hook(cur_script, cur_style)
        _est_d = max(20.0, min(55.0, round(len(cur_script.split()) / 2.4, 1)))
        _sb_txt = build_100k_storyboard(cur_title, cur_script, cur_style or "Cold-Open Action Scene", _est_d)
        st.markdown(
            f'<div class="pt-report-card" style="margin-top:0.65rem;">'
            f'<h4>100K Hook Score: {_hk["score"]}/100 — {_hk["tier"]}</h4>'
            f'<p style="color:#8B949E;font-size:0.80rem;margin:0 0 0.45rem 0;">'
            f'{_hk["words"]} words • Opening line: {_hk["hook_words"]} words</p>'
            + (
                "<ul>" + "".join(f"<li>{t}</li>" for t in _hk["tips"]) + "</ul>"
                if _hk["tips"]
                else '<p style="color:#10B981;font-size:0.86rem;margin:0;">Strong hook speed, curiosity gap, emotional anchor, and save/share trigger.</p>'
            )
            + "</div>",
            unsafe_allow_html=True,
        )
        with st.expander("100K Viral Storyboard (Auto-sent with Story → Prompt)", expanded=False):
            st.markdown(f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.85rem;line-height:1.55;">{_sb_txt}</div>', unsafe_allow_html=True)
            render_copy_button(_sb_txt, label="Copy 100K Storyboard")

    with st.expander(f"Done Stories History ({len(done_list)}) — Never Repeated", expanded=False):
        if not done_list:
            st.caption("No stories marked Done yet.")
        else:
            for idx, dtitle in enumerate(done_list):
                dc1, dc2 = st.columns([4, 1])
                dc1.markdown(f"- {dtitle}")
                if dc2.button("Undo", key=f"ns_undo_{idx}"):
                    unmark_story_done(dtitle)
                    st.rerun()
    st.stop()

if _p4_view == "3 Mantras (25–35s Viral Mode)":
    from analyzer.three_mantras import (
        DEITY_OPTIONS,
        EMOTION_STORY_OPTIONS,
        PRESET_TOPICS,
        generate_three_mantra_gemini,
        generate_three_mantra_package,
    )
    from utils.ui_theme import render_copy_button

    tm_deity = st.selectbox("Focus God", DEITY_OPTIONS, index=0, key="tm_deity")
    tm_gem_key = _get_gemini_key()

    with st.expander("Advanced Options (Auto-configured for viral reels)", expanded=False):
        tm_topic = st.selectbox("Audience Problem", PRESET_TOPICS, index=0, key="tm_topic")
        tm_emotion = st.selectbox("Emotional Micro-Story", EMOTION_STORY_OPTIONS, index=0, key="tm_emotion")
        tm_custom = ""
        if tm_topic == "Custom Topic...":
            tm_custom = st.text_input("Custom Topic", placeholder="e.g., Exam Stress & Confidence", key="tm_custom")
        tm_dur = st.slider("Target Duration (seconds)", min_value=20, max_value=35, value=24, step=1, key="tm_dur")
        tm_fast_hook = st.checkbox(
            "Fast-Hook Mode (<=2s opener, Mantra #1 by 3s + CapCut/IG SFX cues)",
            value=True,
            key="tm_fast_hook",
        )
        tm_use_ai = st.checkbox(
            "Use Gemini AI (auto-falls back to built-in bank)",
            value=bool(tm_gem_key),
            key="tm_use_ai",
        )

    if st.button("✨ Generate 3-Mantra Reel", type="primary", use_container_width=True, key="tm_gen_btn"):
        from analyzer.story_picker import load_done_titles
        from analyzer.three_mantras import load_used_mantras, save_used_mantra
        _tm_hist = load_used_mantras()
        seen_tm = set(st.session_state.get("tm_seen_combos", [])) | set(_tm_hist["combos"]) | set(load_done_titles())
        seen_probs = set(st.session_state.get("tm_seen_problems", [])) | set(_tm_hist["problems"])
        used_gods = list(st.session_state.get("tm_used_deities", []) or _tm_hist["deities"])
        new_pkg = None
        if tm_use_ai and tm_gem_key:
            try:
                new_pkg = generate_three_mantra_gemini(
                    tm_topic, tm_custom, tm_dur, tm_gem_key, deity=tm_deity, used_deities=used_gods, seen_combos=seen_tm, emotion=tm_emotion, fast_hook=tm_fast_hook, seen_problems=seen_probs
                )
            except TypeError:
                new_pkg = generate_three_mantra_gemini(
                    tm_topic, tm_custom, tm_dur, tm_gem_key, deity=tm_deity, used_deities=used_gods, seen_combos=seen_tm, emotion=tm_emotion
                )
        if new_pkg is None:
            from analyzer.three_mantras import get_last_three_mantra_error
            _tm_err = get_last_three_mantra_error()
            if tm_use_ai and tm_gem_key and _tm_err:
                st.caption(f"Gemini fallback used ({_tm_err})")
            try:
                new_pkg = generate_three_mantra_package(
                    tm_topic, tm_custom, tm_dur, seen_combos=seen_tm, deity=tm_deity, used_deities=used_gods, emotion=tm_emotion, fast_hook=tm_fast_hook, seen_problems=seen_probs
                )
            except TypeError:
                new_pkg = generate_three_mantra_package(
                    tm_topic, tm_custom, tm_dur, seen_combos=seen_tm, deity=tm_deity, used_deities=used_gods, emotion=tm_emotion
                )
        seen_tm.add(new_pkg["combo_key"])
        seen_probs.add(new_pkg.get("topic", ""))
        if new_pkg["deity"] in used_gods:
            used_gods = []
        used_gods.append(new_pkg["deity"])
        st.session_state["tm_seen_combos"] = list(seen_tm)
        st.session_state["tm_seen_problems"] = list(seen_probs)
        st.session_state["tm_used_deities"] = used_gods
        st.session_state["tm_package"] = new_pkg
        save_used_mantra(new_pkg["combo_key"], new_pkg.get("topic", ""), new_pkg.get("deity", ""))
        _save_persisted_stories()

    pkg = st.session_state.get("tm_package")
    if pkg:
        src_badge = "Gemini AI" if pkg.get("source") == "gemini_ai" else "Built-in Bank"
        emo_note = f" • Emotion: _{pkg['emotion']}_" if pkg.get("emotion") else ""
        st.caption(f"Focus Deity: **{pkg.get('deity', '')}**{emo_note} • {pkg.get('title', '')} • _{src_badge}_")
        if st.button("Send All to Story → Master Prompt", type="primary", use_container_width=True, key="tm_send_all"):
            from analyzer.story_picker import mark_story_done
            mark_story_done(pkg.get("combo_key", pkg.get("title", pkg["topic"])))
            st.session_state["p4_story_script"] = pkg["hinglish_script"]
            st.session_state["p4_reel_title"] = pkg.get("title", pkg["topic"])
            st.session_state["p4_beat_plan"] = pkg["beat_plan"]
            st.session_state["p4_include_beat_plan"] = True
            st.session_state["p4_pending_view"] = "Story → Master Prompt"
            _save_persisted_stories()
            st.rerun()

        st.markdown(
            f'<div class="pt-report-card"><h4>1. Clean Script in Hinglish ({pkg["duration_sec"]}s)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.93rem;line-height:1.6;">{pkg["hinglish_script"]}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(pkg["hinglish_script"], label="Copy Hinglish Script")

        st.markdown(
            '<div class="pt-report-card"><h4>2. TTS Script + ElevenLabs v3 (Hindi)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.93rem;line-height:1.6;">{pkg["tts_script_hindi"]}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(pkg["tts_script_hindi"], label="Copy Hindi TTS Script")

        st.markdown(
            f'<div class="pt-report-card"><h4>3. Compact Beat Plan (0.0–{pkg["duration_sec"]}.0s, 1080×1920)</h4>'
            f'<div style="white-space:pre-wrap;color:#F4F4F5;font-size:0.86rem;line-height:1.55;">{pkg["beat_plan"]}</div></div>',
            unsafe_allow_html=True,
        )
        render_copy_button(pkg["beat_plan"], label="Copy Beat Plan")
    st.stop()

try:
    import streamlit_antd_components as sac
    _has_script = bool(st.session_state.get("p4_story_script", "").strip())
    _has_srt = bool(st.session_state.get("p4_synced_srt"))
    _step_idx = 2 if _has_srt else (1 if _has_script else 0)
    sac.steps(
        items=[
            sac.StepsItem(title="Script & Audio"),
            sac.StepsItem(title="SRT Sync"),
            sac.StepsItem(title="Master Prompt"),
            sac.StepsItem(title="Publish Kit"),
        ],
        index=_step_idx,
        color="#D4AF37",
        size="sm",
    )
except Exception:
    pass


def _extract_character_refs_from_master(master_text: str) -> dict[str, tuple[str, str]]:
    """Parse locked character reference bullets from data/master_prompt.txt."""
    ref_map: dict[str, tuple[str, str]] = {}
    pattern = re.compile(r"^\s*[-*]\s*`?\[([A-Z0-9_]+)\]`?\s*[—–\-:]\s*(.+)$", re.MULTILINE)
    for m in pattern.finditer(master_text or ""):
        char_id = m.group(1).strip()
        full_line = f"- `[{char_id}]` — {m.group(2).strip()}"
        norm = char_id.lower().replace("_", " ")
        ref_map[norm] = (char_id, full_line)
        ref_map[char_id.lower()] = (char_id, full_line)

    alias_targets = {
        "indrajit": "meghnad",
        "indrajeet": "meghnad",
        "meghnaad": "meghnad",
        "meghnath": "meghnad",
        "nidra": "nidra devi",
        "nidra devi": "nidra devi",
        "nidradevi": "nidra devi",
        "panchmukhi hanuman": "panchmukhi hanuman",
        "panchmukhi": "panchmukhi hanuman",
        "nachiket": "nachiketa",
        "vajashravas": "vajashravasa",
        "vajasravasa": "vajashravasa",
        "yama": "yamraj",
        "yamdev": "yamraj",
        "dharmaraj": "yamraj",
    }
    for alias, target in alias_targets.items():
        if target in ref_map:
            ref_map[alias] = ref_map[target]
    return ref_map


def _detect_story_characters(
    story_text: str,
    ref_map: dict[str, tuple[str, str]],
) -> list[tuple[str, str]]:
    """Detect all locked characters mentioned in story_text using word-boundary search."""
    low = (story_text or "").lower()
    seen_ids: set[str] = set()
    matched: list[tuple[str, str]] = []

    for term, (char_id, full_line) in ref_map.items():
        if char_id in seen_ids:
            continue
        if char_id == "PANCHMUKHI_HANUMAN" and "panchmukhi" not in low:
            continue
        if re.search(rf"\b{re.escape(term)}\b", low):
            seen_ids.add(char_id)
            matched.append((char_id, full_line))

    return matched


story_script = st.text_area(
    "Paste Your Story Script (Roman Hinglish)",
    height=240,
    placeholder="Paste your full story or the enhanced script from Hook Analyzer here...",
    key="p4_story_script",
)

wc_live = len([w for w in story_script.split() if w.strip()])
est_dur_default = max(5.0, min(180.0, round(wc_live / 2.3, 1))) if wc_live > 0 else 45.0

with st.expander("Optional Extra Inputs (Title, Duration, Scene Beats / Character Refs)", expanded=False):
    c1, c2 = st.columns([1.4, 0.8])
    with c1:
        reel_title = st.text_input("Reel Title / Topic (optional)", placeholder="e.g., Urmila & Nidra Devi", key="p4_reel_title")
    with c2:
        est_duration = st.number_input(
            "Estimated Duration (seconds)",
            min_value=5.0,
            max_value=180.0,
            value=float(est_dur_default),
            step=1.0,
        )
    extra_refs = st.text_area(
        "Extra Scene Beats / Character References (optional)",
        height=100,
        placeholder="e.g., Custom props, lighting cues, or timestamped beats...",
    )
    include_beat_plan = st.checkbox(
        "Include Visual Beat Map directions (optional — uncheck to let Claude direct scenes freely)",
        value=False,
        key="p4_include_beat_plan",
    )
    beat_plan_input = ""
    if include_beat_plan:
        beat_plan_input = st.text_area(
            "Optional Visual Beat Plan (line-anchored, no ElevenLabs tags)",
            height=180,
            placeholder="Beat 1 (Hook | line cue): ...",
            key="p4_beat_plan",
        )
        st.caption("Anchor beats to script lines instead of fixed seconds — actual SRT timestamps always take precedence.")
    else:
        st.caption("Claude will direct shot variety, camera angles & visual metaphors freely (best creative output!).")

@st.cache_data(show_spinner=False)
def _load_scriptwriter_prompt() -> str:
    sw_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "scriptwriter_prompt.txt")
    if os.path.exists(sw_path):
        with open(sw_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


with st.expander("📝 Copyable Scriptwriter Prompt (3 Names / Mantras)", expanded=False):
    st.code(_load_scriptwriter_prompt(), language="markdown")


with st.expander("🎙️ Audio & SRT Trimmer + Auto-SRT (MP3 Only)", expanded=False):
    from analyzer.audio_trimmer import (
        TRIM_PRESETS,
        build_trim_plan,
        detect_silences,
        format_srt,
        parse_srt,
        probe_duration,
        render_trimmed_mp3,
    )
    from analyzer.auto_srt import align_words_to_script, group_words_into_srt_cues, transcribe_words

    srt_audio = st.file_uploader("Upload Voiceover Audio (.mp3, .wav, .m4a)", type=["mp3", "wav", "m4a"], key="p4_srt_audio")
    srt_flow = st.radio(
        "SRT Mode",
        ["Auto-generate NEW SRT from trimmed MP3 (Recommended — MP3 only)", "Remap existing SRT"],
        index=0,
        horizontal=True,
    )
    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        trim_preset_name = st.selectbox("Trimmer Preset", list(TRIM_PRESETS.keys()), index=0)
    with tc2:
        srt_whisper_size = st.selectbox("Whisper Model", ["tiny", "base", "small", "medium"], index=0)
    with tc3:
        srt_lang = st.selectbox("Language", ["hi", "auto", "en"], index=0)

    preset_cfg = TRIM_PRESETS[trim_preset_name]
    with st.expander("⚙️ Advanced Trim Settings", expanded=False):
        sc_a, sc_b = st.columns(2)
        with sc_a:
            noise_db = st.slider("Silence Threshold (dB)", -50.0, -25.0, float(preset_cfg["noise_db"]), 1.0)
        with sc_b:
            keep_pad = st.slider("Keep Pause Pad (s)", 0.02, 0.40, float(preset_cfg["keep_pad"]), 0.02)

    align_script = st.text_area(
        "Script for Roman Hinglish Alignment",
        value=story_script,
        height=110,
        help="Optional but recommended: uses exact Sec 7 spellings and keeps output in Roman Hinglish.",
    )
    st.caption("Optional but recommended: uses exact Sec 7 spellings and keeps output in Roman Hinglish.")

    if st.button("🔍 Analyze Pauses"):
        if srt_audio is None:
            st.warning("Please upload an audio file above.")
        else:
            with tempfile.TemporaryDirectory() as tmp_d:
                a_path = os.path.join(tmp_d, srt_audio.name)
                with open(a_path, "wb") as f:
                    f.write(srt_audio.getbuffer())
                o_dur = probe_duration(a_path)
                sils = detect_silences(a_path, noise_db=noise_db, min_silence=float(preset_cfg["min_silence"]))
                st.session_state["p4_trim_plan"] = build_trim_plan(sils, o_dur, keep_pad=keep_pad)
                st.session_state["p4_orig_dur"] = o_dur

    if st.session_state.get("p4_trim_plan"):
        plan_rows = st.session_state["p4_trim_plan"]
        edited_plan = []
        with st.expander(f"Review Pauses to Cut ({len(plan_rows)} detected)", expanded=False):
            for r in plan_rows:
                lbl = f"Cut? #{r['id']} • {r['start']:.2f}s–{r['end']:.2f}s (gap {r['silence_dur']:.2f}s → remove {r['cut_dur']:.2f}s)"
                checked = st.checkbox(lbl, value=bool(r.get("trim", True)), key=f"p4_cut_{r['id']}")
                edited_plan.append({**r, "trim": checked})
    else:
        edited_plan = []

    bc1, bc2 = st.columns(2)
    with bc1:
        trim_and_gen = st.button("✂️ Trim MP3 & Generate New SRT", type="primary", use_container_width=True)
    with bc2:
        skip_trim_gen = st.button("⚡ Skip Trimming — Generate SRT Directly", use_container_width=True)

    if trim_and_gen or skip_trim_gen:
        if srt_audio is None:
            st.warning("Please upload an audio file above.")
        else:
            with st.spinner("Processing audio & generating synced SRT..."):
                with tempfile.TemporaryDirectory() as tmp_d:
                    a_path = os.path.join(tmp_d, srt_audio.name)
                    with open(a_path, "wb") as f:
                        f.write(srt_audio.getbuffer())
                    o_dur = probe_duration(a_path)
                    out_mp3_path = os.path.join(tmp_d, "trimmed.mp3")
                    if trim_and_gen:
                        plan_to_use = edited_plan or build_trim_plan(
                            detect_silences(a_path, noise_db=noise_db, min_silence=float(preset_cfg["min_silence"])),
                            o_dur,
                            keep_pad=keep_pad,
                        )
                        render_trimmed_mp3(a_path, out_mp3_path, plan_to_use, o_dur)
                    else:
                        with open(a_path, "rb") as src_f, open(out_mp3_path, "wb") as dst_f:
                            dst_f.write(src_f.read())
                    t_dur = probe_duration(out_mp3_path)
                    with open(out_mp3_path, "rb") as mf:
                        mp3_bytes = mf.read()
                    sha12 = hashlib.sha256(mp3_bytes).hexdigest()[:12]
                    st.session_state["active_bundle"] = {
                        "audio_sha256": sha12,
                        "source_name": srt_audio.name,
                        "mp3_bytes": mp3_bytes,
                        "duration_sec": t_dur,
                        "srt_text": "",
                        "srt_cues": [],
                        "engine_used": "",
                        "qc_report": {},
                        "script_sha256": hashlib.sha256(align_script.encode("utf-8")).hexdigest()[:12],
                    }
                    st.session_state["p4_trimmed_mp3_bytes"] = mp3_bytes
                    st.session_state["p4_orig_dur"] = o_dur
                    st.session_state["p4_trimmed_dur"] = t_dur

                    if "Auto-generate" in srt_flow:
                        try:
                            words, _ = transcribe_words(
                                out_mp3_path,
                                model_size=srt_whisper_size,
                                language=srt_lang,
                                initial_prompt=align_script.strip()[:200],
                            )
                            if align_script.strip():
                                aligned, stats = align_words_to_script(words, align_script, t_dur)
                                cues = group_words_into_srt_cues(aligned, max_words=4, pause_break=0.35, audio_dur=t_dur)
                                st.session_state["p4_match_pct"] = stats["matched_ratio"] * 100.0
                            else:
                                cues = group_words_into_srt_cues(words, max_words=4, pause_break=0.35, audio_dur=t_dur)
                                st.session_state["p4_match_pct"] = 0.0
                            st.session_state["p4_synced_srt"] = format_srt(cues)
                            st.session_state["p4_srt_end"] = cues[-1]["end"] if cues else 0.0
                        except RuntimeError as exc:
                            st.warning(str(exc))

    if st.session_state.get("p4_trimmed_mp3_bytes"):
        o_d = float(st.session_state.get("p4_orig_dur", 0.0))
        t_d = float(st.session_state.get("p4_trimmed_dur", 0.0))
        s_e = float(st.session_state.get("p4_srt_end", 0.0))
        m_pct = float(st.session_state.get("p4_match_pct", 0.0))
        mc1, mc2, mc3, mc4 = st.columns(4)
        mc1.metric("Original Dur", f"{o_d:.2f}s")
        mc2.metric("Trimmed MP3", f"{t_d:.2f}s", f"-{max(0.0, o_d - t_d):.2f}s")
        mc3.metric("Final SRT End", f"{s_e:.2f}s", f"Δ {t_d - s_e:.2f}s")
        mc4.metric("Script Match", f"{m_pct:.0f}%")
        st.audio(st.session_state["p4_trimmed_mp3_bytes"], format="audio/mp3")

    if st.session_state.get("p4_synced_srt"):
        edited_srt = st.text_area("Review / Edit Generated SRT", value=st.session_state["p4_synced_srt"], height=220)
        st.session_state["p4_synced_srt"] = edited_srt
        dc1, dc2, dc3 = st.columns(3)
        with dc1:
            if st.session_state.get("p4_trimmed_mp3_bytes"):
                st.download_button("📥 Download trimmed.mp3", data=st.session_state["p4_trimmed_mp3_bytes"], file_name="trimmed.mp3", mime="audio/mpeg")
        with dc2:
            st.download_button("📥 Download trimmed.srt", data=edited_srt, file_name="trimmed.srt", mime="text/plain")
        with dc3:
            if st.button("✅ Apply Trimmed Duration & SRT to Prompt Builder"):
                if "active_bundle" in st.session_state:
                    from analyzer.auto_srt import enforce_srt_invariants, validate_bundle_qc
                    cues_clean = enforce_srt_invariants(parse_srt(edited_srt), st.session_state["active_bundle"]["duration_sec"])
                    st.session_state["active_bundle"]["srt_cues"] = cues_clean
                    st.session_state["active_bundle"]["srt_text"] = format_srt(cues_clean)
                    st.session_state["active_bundle"]["qc_report"] = validate_bundle_qc(
                        st.session_state["active_bundle"]["duration_sec"], cues_clean
                    )
                st.success("Applied trimmed duration & SRT to Prompt Builder.")

    append_srt = st.checkbox("Append SRT to prompt", value=False)

def _strip_ai_preamble(text: str) -> str:
    """Strip common leading LLM preamble lines before deriving title or script."""
    lines = (text or "").strip().splitlines()
    preamble_pats = ("here is the hinglish script", "here is the script", "sure,", "certainly,")
    while lines and any(lines[0].strip().lower().startswith(p) for p in preamble_pats):
        lines.pop(0)
    return "\n".join(lines).strip()


def build_instagram_publish_kit(
    title: str,
    script_text: str,
    detected_chars: list[str],
) -> dict[str, str]:
    """Build Short Hinglish Caption, Topic-Aware Hashtags (10-12 max), and Pinned Comment."""
    lines = [l.strip() for l in (script_text or "").splitlines() if l.strip()]
    hook_line = lines[0] if lines else title
    second_line = lines[1] if len(lines) > 1 else ""
    if len(second_line) > 160:
        second_line = second_line[:157].rstrip() + "..."

    caption_parts = [hook_line]
    if second_line:
        caption_parts.append(second_line)
    caption_parts.append(
        "Ise save aur share karein, aur aisi hi ansuni Puranic kahaniyon ke liye @puranic._tales ko follow karein."
    )
    caption = "\n\n".join(caption_parts).strip()

    low = f"{title} {script_text} {' '.join(detected_chars)}".lower()
    tags = ["#PuranicTales", "#IndianMythology", "#SanatanDharma", "#MythologyReels", "#HindiStorytelling"]
    topic_map = [
        (["shiva", "mahadev", "shivling", "belpatra"], ["#Mahadev", "#Shiva", "#HarHarMahadev"]),
        (["shani dev", "shani", "shaniwar"], ["#ShaniDev", "#Shaniwar", "#JaiShaniDev"]),
        (["ram", "sita", "hanuman", "lakshmana", "ramayan"], ["#Ramayan", "#JaiShreeRam"]),
        (["krishna", "mahabharat", "kripacharya", "arjun", "karna"], ["#ShriKrishna", "#Mahabharat"]),
        (["ganesh"], ["#GanpatiBappa", "#LordGanesha"]),
        (["vishnu", "narayan"], ["#LordVishnu", "#Narayan"]),
    ]
    for triggers, t_list in topic_map:
        if any(re.search(rf"\b{re.escape(tr)}\b", low) for tr in triggers):
            for t in t_list:
                if t not in tags:
                    tags.append(t)
    clean_tags = [t if t.startswith("#") else f"#{t.lstrip('#')}" for t in tags[:12] if t.strip()]
    # 2026-2027 Instagram meta: 5 #hashtags + remaining plain-text SEO keywords
    hashtags_str = " ".join(clean_tags[:5] + [t.lstrip("#") for t in clean_tags[5:]])

    m_cta = re.search(r"comment mein likhein\s*[:\-–]\s*(.+)", script_text or "", re.IGNORECASE)
    if m_cta:
        extracted_cta = m_cta.group(1).strip().rstrip(".")
        pinned_comment = f"Comment mein likhein: {extracted_cta} 🙏 Aur agli kahani kaunsi sunni hai, zaroor batayein! (@puranic._tales)"
    else:
        pinned_comment = "Agli kahani kaunsi sunni hai? Comment mein batayein aur aise hi Reels ke liye @puranic._tales ko follow karein!"

    return {
        "caption": caption,
        "hashtags": hashtags_str,
        "pinned_comment": pinned_comment,
    }


mode_override = st.radio(
    "Reel Mode",
    ["Auto-detect", "STORY", "MANTRA/NAAM"],
    horizontal=True,
    index=0,
)

if st.button("🚀 Generate Master Prompt", type="primary"):
    cleaned_script = _strip_ai_preamble(story_script)
    if not cleaned_script:
        st.warning("Please paste your Roman Hinglish story script above.")
    else:
        combined_text = f"{reel_title} {cleaned_script}"
        known_chars = detect_known_characters(combined_text)
        pending_chars = find_pending_new_characters(combined_text)
        st.session_state["p4_pending_chars"] = pending_chars

        template = _load_master_prompt()
        injected_block, active_cids, char_warnings = build_character_and_prop_block(
            combined_text, known_chars, extra_refs=extra_refs
        )
        for w_msg in char_warnings:
            st.warning(f"⚠️ {w_msg}")

        bundle = st.session_state.get("active_bundle") or {}
        mp3_dur = bundle.get("duration_sec") if isinstance(bundle, dict) else None
        srt_text_active = st.session_state.get("p4_synced_srt") or bundle.get("srt_text") or ""
        srt_cues_active = parse_srt(srt_text_active) if srt_text_active.strip() else []
        if srt_cues_active and mp3_dur:
            from analyzer.auto_srt import enforce_srt_invariants
            srt_cues_active = enforce_srt_invariants(srt_cues_active, float(mp3_dur))
        final_srt_end = max((float(c["end"]) for c in srt_cues_active), default=None) if srt_cues_active else None

        active_dur, active_frames, dur_source = resolve_single_duration(
            mp3_dur=mp3_dur,
            srt_cues=srt_cues_active,
            fallback_dur=est_duration,
        )
        if mp3_dur and final_srt_end is not None and abs(float(mp3_dur) - final_srt_end) > 0.25:
            st.error(
                f"⛔ Audio/SRT Gate Mismatch: MP3={float(mp3_dur):.2f}s vs SRT End={final_srt_end:.2f}s "
                f"(Δ={abs(float(mp3_dur) - final_srt_end):.2f}s > 0.25s). Renderer must halt (exit 1)."
            )

        clean_title = extract_short_title(cleaned_script, reel_title)
        dur_str = f"{active_dur:.2f}s"
        reel_mode = (
            detect_reel_mode(cleaned_script, active_dur)
            if mode_override == "Auto-detect"
            else mode_override
        )
        primary_deity = next((cid for cid in active_cids if cid in ("SHIVA", "KRISHNA", "RAMA", "HANUMAN", "VISHNU", "SHANI")), "SHIVA")
        mode_block = build_reel_mode_block(
            reel_mode,
            cleaned_script,
            active_dur,
            primary_deity,
            final_srt_end=final_srt_end,
        )
        char_badge = ", ".join(f"[{cid}]" for cid in active_cids) if active_cids else "None"

        prompt_text = (
            template
            .replace("{section0_mode_rules}", build_section0_mode_rules(reel_mode, cleaned_script))
            .replace("{reel_mode_block}", mode_block)
            .replace("{beat_mapping_mode_block}", build_beat_mapping_block(reel_mode, cleaned_script))
            .replace("{story_title}", clean_title)
            .replace("{audio_duration}", dur_str)
            .replace("{additional_references}", injected_block)
            .replace("{story_script}", cleaned_script)
            .strip()
        )
        synced_beat_plan = (
            sync_beat_plan_to_audio(beat_plan_input, active_dur, srt_cues_active)
            if (include_beat_plan and beat_plan_input.strip())
            else ""
        )
        try:
            prompt_text = inject_visual_beat_plan(prompt_text, reel_mode, synced_beat_plan, allow_mantra=True)
        except TypeError:
            prompt_text = inject_visual_beat_plan(prompt_text, reel_mode, synced_beat_plan)
        if append_srt and st.session_state.get("p4_synced_srt"):
            prompt_text += (
                "\n\n### ATTACHED WORD-TIMESTAMPED SRT (STRICT SYNC)\n"
                "Lock all scene cuts and captions strictly to these SRT timestamps, "
                "and convert any Devanagari words to Roman Hinglish uppercase matching the story script:\n"
                f"```srt\n{st.session_state['p4_synced_srt']}\n```"
            )

        # Auto-append Style Reference so users only need to copy once
        _style_ref_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data",
            "puranic_tales_style_reference.md",
        )
        if os.path.exists(_style_ref_path):
            try:
                with open(_style_ref_path, "r", encoding="utf-8") as _sf:
                    _style_txt = _sf.read().strip()
                if _style_txt:
                    prompt_text += f"\n\n---\n\n{_style_txt}"
            except Exception:
                pass

        # Ending CTA Check
        last_two = " ".join(story_script.strip().splitlines()[-2:]).lower()
        if not any(w in last_two for w in ("share", "comment", "save", "follow", "likho", "batao")):
            st.warning("⚠️ Ending CTA Check: Final 2 lines lack a share/comment/save/follow trigger.")

        st.info(f"Auto-mode: {reel_mode} | Chars: {char_badge}")

        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Word Count", f"{wc_live} words")
        with m2:
            st.metric("Synced Duration", f"{active_dur:.2f}s ({active_frames}f)")
        with m3:
            char_names = ", ".join(active_cids) if active_cids else "None"
            st.metric("Detected Characters", char_names)

        st.subheader("🎭 Detected Characters Injected")
        if active_cids:
            for cid in active_cids:
                st.markdown(f"- `[{cid}]`")
        else:
            st.info("No known characters from `data/characters.json` matched this story. Review any new candidates below.")

        st.session_state["p4_generated_prompt"] = prompt_text
        st.session_state.pop("p4_compressed_prompt", None)
        st.session_state.pop("p4_compressed_note", None)
        st.session_state["p4_publish_kit"] = build_instagram_publish_kit(
            clean_title,
            cleaned_script,
            [c["name"] for c in known_chars],
        )
        _save_persisted_stories()

if st.session_state.get("p4_generated_prompt"):
    _full_prompt = st.session_state["p4_generated_prompt"]
    _exp_open = bool(st.session_state.get("p4_compressed_note"))
    with st.expander("📋 Generated Master Prompt (Click to Expand / Copy)", expanded=_exp_open):
        _opt_col1, _opt_col2 = st.columns([1.8, 1.0])
        with _opt_col1:
            st.caption(f"Full prompt size: **{len(_full_prompt):,} chars** (~{len(_full_prompt)//4:,} tokens)")
        with _opt_col2:
            _opt_clicked = st.button("⚡ Compress via Gemini", key="p4_compress_gemini", use_container_width=True)
        if _opt_clicked:
            from analyzer.prompt_builder import optimize_master_prompt_with_gemini
            with st.spinner("Compressing via Gemini Flash (SRT & pixel locks preserved)..."):
                _c_txt, _c_note = optimize_master_prompt_with_gemini(_full_prompt, _get_gemini_key())
            st.session_state["p4_compressed_prompt"] = _c_txt
            st.session_state["p4_compressed_note"] = _c_note
            _save_persisted_stories()
            st.rerun()
        _show_prompt = st.session_state.get("p4_compressed_prompt") or _full_prompt
        if st.session_state.get("p4_compressed_note"):
            st.success(st.session_state["p4_compressed_note"])
            if st.button("Reset to Full Original Prompt", key="p4_reset_full_prompt"):
                st.session_state.pop("p4_compressed_prompt", None)
                st.session_state.pop("p4_compressed_note", None)
                _save_persisted_stories()
                st.rerun()
        st.code(_show_prompt, language="markdown")

    st.download_button(
        label="📥 Download master_prompt_ready.txt",
        data=st.session_state.get("p4_compressed_prompt") or _full_prompt,
        file_name="master_prompt_ready.txt",
        mime="text/plain",
        key="p4_dl_master_prompt",
    )

    with st.expander("🎨 Style Reference (for Claude)", expanded=False):
        st.caption("Upload or paste this with your story spec + MP3 + SRT instead of reference MP4s.")
        _style_ref_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data",
            "puranic_tales_style_reference.md",
        )
        try:
            with open(_style_ref_path, "r", encoding="utf-8") as _sf:
                _style_ref_text = _sf.read()
            st.code(_style_ref_text, language="markdown")
            st.download_button(
                "Download .md",
                data=_style_ref_text.encode("utf-8"),
                file_name="puranic_tales_style_reference.md",
                mime="text/markdown",
                key="p4_dl_style_ref",
            )
        except FileNotFoundError:
            st.warning("Style reference file not found at data/puranic_tales_style_reference.md.")

if st.session_state.get("p4_publish_kit"):
    kit = st.session_state["p4_publish_kit"]
    with st.expander("📲 Instagram Publish Kit (Caption, Hashtags & Pinned Comment)", expanded=False):
        st.markdown("**Caption**")
        st.code(kit["caption"], language=None)
        st.markdown("**Hashtags**")
        st.code(kit["hashtags"], language=None)
        st.markdown("**Pinned Comment**")
        st.code(kit["pinned_comment"], language=None)

pending_p4 = st.session_state.get("p4_pending_chars", [])
if pending_p4:
    st.markdown("---")
    st.subheader("🔍 New Character Candidates (Review Before Adding)")
    sel_names = st.multiselect(
        "Select real characters to add to `data/characters.json`",
        options=[c["name"] for c in pending_p4],
        default=[],
        key="p4_pending_select",
    )
    if st.button("💾 Save Selected to characters.json", key="p4_save_pending"):
        to_save = [c for c in pending_p4 if c["name"] in sel_names]
        added = save_approved_characters(to_save)
        st.success(f"Saved {added} character(s) to `data/characters.json`!")
