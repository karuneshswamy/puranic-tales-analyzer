"""Universal invariant regression tests for PuranicTales Master Prompt builder (6 fixtures)."""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from analyzer.prompt_builder import (  # noqa: E402
    build_beat_mapping_block,
    build_character_and_prop_block,
    build_reel_mode_block,
    build_section0_mode_rules,
    detect_reel_mode,
    extract_short_title,
    extract_spoken_cta,
    inject_visual_beat_plan,
    resolve_single_duration,
)

TPL = (ROOT / "data" / "master_prompt.txt").read_text(encoding="utf-8")


def _render(script: str, dur: float, chars: list[dict]) -> str:
    mode = detect_reel_mode(script, dur)
    block, _, _ = build_character_and_prop_block(script, chars)
    mode_block = build_reel_mode_block(mode, script, dur)
    return (
        TPL.replace("{section0_mode_rules}", build_section0_mode_rules(mode, script))
        .replace("{reel_mode_block}", mode_block)
        .replace("{beat_mapping_mode_block}", build_beat_mapping_block(mode, script))
        .replace("{story_title}", extract_short_title(script))
        .replace("{audio_duration}", f"{dur:.2f}s")
        .replace("{additional_references}", block)
        .replace("{story_script}", script)
    )


def _assert_universal_invariants(out: str, dur: float, is_story: bool) -> None:
    assert "Cardo-Bold.ttf" in out
    assert "y=1465px" in out
    assert "x=540px" in out
    assert "<=0.7s" in out
    assert "Quiet Output:" in out
    assert "silencedetect=noise=-40dB:d=0.02" in out
    assert "torso_root -> head_neck" in out
    assert "TTS Handle Rule" in out
    assert "> 0.25s" in out
    assert f"{dur:.2f}s" in out
    assert round(dur * 30) > 0
    for bad in ("BHAKTI HAR SANKAT", "strike on Raudra beat", "Clay Diya", "HAR HAR MARKANDEYA", ", .", ", ,", " .", "pin joints", "white rings", "NO sad/frowning", "[CHANT]"):
        assert bad not in out, f"Found forbidden artifact: {bad!r}"
    if is_story:
        for sb in ("MANTRA/NAAM", "Mantra #1", "01/03", "Abhaya mudra", "[VALI]"):
            assert sb not in out, f"Found MANTRA/VALI leak in STORY mode: {sb!r}"
        assert "### PRE-RENDER SCRIPT DERIVATION CONTRACT" in out
        assert "### Active Characters & Scale Ratios" in out
        assert "### Prop Lock (Anchors)" in out
        assert f"Outro CTA Overlay ({max(0.0, dur - 2.5):.2f}s → {dur:.2f}s)" in out
    else:
        assert "MANTRA/NAAM" in out
        assert "01/03" in out and "Abhaya mudra" in out
        assert "Feathered Palm Aura" in out
        assert "Frame 0 Hook (0.0s — STORY)" not in out
        assert "Saveable Payoff Card (STORY)" not in out


def run_all() -> None:
    # 1. Markandeya
    out1 = _render(
        "Yeh kahani hai Rishi Mrikandu aur unki patni Marudvati ke putra Markandeya ki. Jab Yama apna danda aur pasha lekar aaye, Markandeya ne Shivling ko pakad liya.",
        67.8,
        [{"name": "Shiva", "visual_spec": "Slate-blue skin."}, {"name": "Yama", "visual_spec": "Lord of death."}, {"name": "Yamraj", "visual_spec": "Lord of death."}],
    )
    _assert_universal_invariants(out1, 67.8, True)
    assert "[YAMRAJ]" in out1 and "[YAMA]" not in out1

    # 2. Shiv-Parvati Vivaah
    out2 = _render(
        "Yeh kahani hai Shiv-Parvati ke vivaah ki. Jab Shiva apni bhoot gan baraat, bhasm, saanp aur Ganga ke saath pahunche, Himalaya Raj aur Maa Mainavati chakit reh gaye.",
        60.4,
        [{"name": "Shiva", "visual_spec": "Slate-blue skin."}, {"name": "Parvati", "visual_spec": "Graceful goddess."}],
    )
    _assert_universal_invariants(out2, 60.4, True)
    assert "[HIMALAYA]" in out2 and "[MAINAVATI]" in out2

    # 3. Krishna & Sudama
    out3 = _render(
        "Yeh kahani hai Krishna aur unke param mitra Sudama ki. Unki patni ne potli mein pohe diye aur jhopdi se mahal ban gaya.",
        72.6,
        [{"name": "Krishna", "visual_spec": "Slate-blue skin, peacock feather."}],
    )
    _assert_universal_invariants(out3, 72.6, True)

    # 4. Raja Rantideva (0 known deity cards)
    out4 = _render(
        "Yeh kahani hai Raja Rantideva ki jinhone bhojan aur paani sabhi ko daan kiya.",
        64.8,
        [],
    )
    _assert_universal_invariants(out4, 64.8, True)

    # 5. Yudhishthira & Loyal Dog / Dharma Dev
    out5 = _render("Yeh kahani hai Yudhishthira aur unke saath chalne wale shwan aur Dharma Dev ki.", 30.0, [])
    _assert_universal_invariants(out5, 30.0, True)

    # 6. 28s MANTRA/NAAM
    out6 = _render("Shani Dev ke yeh teen mantra bolo. Pehla Om Sham Shanaishcharaya Namah.", 28.0, [{"name": "Shani", "visual_spec": "Deep charcoal-indigo skin."}])
    _assert_universal_invariants(out6, 28.0, False)

    # 7. Beat Plan injection tests
    assert "### Story Beat Plan" not in out1
    bp = "Beat 1 (Hook | line 1): Hero deity silhouette."
    with_bp = inject_visual_beat_plan(out1, "STORY", bp)
    assert "### Story Beat Plan (Line-Anchored — SRT Timestamps Override Any Timing)" in with_bp
    assert with_bp.index("### Story Beat Plan") < with_bp.index("## 8.")
    ignored_bp = inject_visual_beat_plan(out6, "MANTRA/NAAM", bp)
    assert "### Story Beat Plan" not in ignored_bp

    # 8. Overlap Guard & Unused Trishula Guard
    ov = build_reel_mode_block("STORY", "Amrit se pehle zeher.", 24.50, final_srt_end=24.36)
    assert "Overlap Guard:" in ov and "24.36s" in ov and "y=920–1160px" in ov
    no_ov = build_reel_mode_block("STORY", "Amrit se pehle zeher.", 24.50, final_srt_end=21.00)
    assert "Overlap Guard:" not in no_ov

    sagar_blk, _, _ = build_character_and_prop_block(
        "Sirf Mahadev aage badhe aur ban gaye Neelkanth.",
        [{"name": "Shiva", "visual_spec": "Slate-blue skin, holding Trishula."}],
    )
    assert "Trishula" not in sagar_blk
    trishul_blk, _, _ = build_character_and_prop_block(
        "Tab Shiva ne trishula uthaya.",
        [{"name": "Shiva", "visual_spec": "Slate-blue skin, holding Trishula."}],
    )
    assert "Trishula" in trishul_blk

    # 9. Refactor checks: word-boundary false-match guard, CTA extraction, single duration, SRT fast-flash & gap policy
    from analyzer.auto_srt import enforce_srt_invariants, validate_bundle_qc  # noqa: E402

    wb_blk, wb_cids, _ = build_character_and_prop_block(
        "Yeh kahani hai Rameshwar ke mandir ki.",
        [{"name": "Rama", "visual_spec": "Azure-slate skin."}],
    )
    assert "RAMA" not in wb_cids and "[RAMA]" not in wb_blk

    assert extract_spoken_cta("Comment mein likho: Har Har Mahadev.") == "HAR HAR MAHADEV"
    d_val, d_fr, d_src = resolve_single_duration(mp3_dur=37.46, srt_cues=[{"start": 0.0, "end": 37.46}], fallback_dur=52.2)
    assert abs(d_val - 37.46) < 1e-3 and d_fr == round(37.46 * 30) and d_src == "mp3_ffprobe"

    sample_cues = enforce_srt_invariants(
        [
            {"start": 0.0, "end": 0.45, "text": "Teen shakti—mantra bolo"},
            {"start": 0.85, "end": 1.60, "text": "Pehla"},
            {"start": 1.60, "end": 2.40, "text": "Om Namah Shivaya."},
        ],
        audio_dur=2.40,
    )
    assert all(len(c["text"].split()) > 1 for c in sample_cues)
    assert "—" not in " ".join(c["text"] for c in sample_cues)
    qc_res = validate_bundle_qc(2.40, sample_cues)
    assert qc_res["checks"]["fast_flash_guard"] == "WARN"
    assert any(g["policy"] == "HOLD" for g in qc_res["gap_policy"])

    story_no_mantra = build_reel_mode_block("STORY", "Ek raja ne satya ka saath diya.", 42.0)
    assert "Mantra #1" not in story_no_mantra and "Abhaya mudra" not in story_no_mantra

    # 10. 0.25s trailing audio tolerance check
    qc_ok = validate_bundle_qc(10.00, [{"start": 0.0, "end": 9.78, "text": "Shubh din aaya"}])
    assert qc_ok["checks"]["mp3_srt_delta"] == "PASS"
    qc_fail = validate_bundle_qc(10.00, [{"start": 0.0, "end": 9.70, "text": "Shubh din aaya"}])
    assert qc_fail["checks"]["mp3_srt_delta"] == "FAIL"

    # 11. VALI alias false-match check
    from analyzer.character_manager import detect_known_characters  # noqa: E402
    assert all(c["name"] != "Vali" for c in detect_known_characters("Nandi Ji ne shradha aur bali ka bhaav rakha."))

    print("ALL 6 UNIVERSAL INVARIANT FIXTURES + BEAT PLAN + GUARD + REFACTOR TESTS PASSED!")


if __name__ == "__main__":
    run_all()
