"""Regression tests for PuranicTales Master Prompt builder (all 4 fixtures)."""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from analyzer.prompt_builder import (  # noqa: E402
    build_character_and_prop_block,
    build_reel_mode_block,
    detect_reel_mode,
    extract_short_title,
)

TPL = (ROOT / "data" / "master_prompt.txt").read_text(encoding="utf-8")


def _render(script: str, dur: float, chars: list[dict]) -> str:
    mode = detect_reel_mode(script, dur)
    block, cids, _ = build_character_and_prop_block(script, chars)
    mode_block = build_reel_mode_block(mode, script, dur)
    return (
        TPL.replace("{reel_mode_block}", mode_block)
        .replace("{story_title}", extract_short_title(script))
        .replace("{audio_duration}", f"{dur:.1f}s")
        .replace("{additional_references}", block)
        .replace("{story_script}", script)
    )


def _assert_common_locks(out: str, dur: float) -> None:
    assert "Cardo-Bold.ttf" in out
    assert "y≈1458–1478px" in out
    assert f"{dur:.1f}s" in out
    assert round(dur * 30) > 0


def test_markandeya_story() -> None:
    script = (
        "Yeh kahani hai Rishi Mrikandu aur unki patni Marudvati ke putra Markandeya ki. "
        "Jab Yama apna danda aur pasha lekar aaye, Markandeya ne Shivling ko pakad liya. "
        "Tab Shiva ne Raudra Roop mein trishula uthaya aur Yamraj ko rok diya."
    )
    chars = [
        {"name": "Shiva", "visual_spec": "Slate-blue skin, jata with crescent."},
        {"name": "Yama", "visual_spec": "Lord of death."},
        {"name": "Yamraj", "visual_spec": "Lord of death."},
    ]
    out = _render(script, 67.8, chars)
    _assert_common_locks(out, 67.8)
    assert "MANTRA/NAAM" not in out
    assert "Outro CTA Overlay (65.3s → 67.8s)" in out
    assert "BHAKTI HAR SANKAT" not in out
    assert "strike on Raudra beat" not in out
    assert "Clay Diya" not in out
    assert "HAR HAR MARKANDEYA" not in out
    assert out.count("[YAMRAJ]") == 1 and "[YAMA]" not in out
    assert "[MRIKANDU]" in out and "[MARUDVATI]" in out
    assert "[DERIVE FROM SEC 7" in out


def test_shiv_parvati_vivaah() -> None:
    script = (
        "Yeh kahani hai Shiv-Parvati ke vivaah ki. Jab Shiva apni bhoot gan baraat, bhasm, saanp "
        "aur Ganga ke saath pahunche, Himalaya Raj aur Maa Mainavati chakit reh gaye."
    )
    chars = [
        {"name": "Shiva", "visual_spec": "Slate-blue skin, trishul."},
        {"name": "Parvati", "visual_spec": "Graceful goddess."},
    ]
    out = _render(script, 60.4, chars)
    _assert_common_locks(out, 60.4)
    assert "MANTRA/NAAM" not in out
    assert "[HIMALAYA]" in out and "[MAINAVATI]" in out and "[BARAAT_CROWD]" in out
    assert "Clay Diya" not in out


def test_raja_rantideva() -> None:
    script = "Yeh kahani hai Raja Rantideva ki jinhone bhojan aur paani sabhi ko daan kar diya."
    out = _render(script, 64.8, [])
    _assert_common_locks(out, 64.8)
    assert "MANTRA/NAAM" not in out
    assert "[RANTIDEVA]" in out
    assert "[DERIVE FROM SEC 7" in out


def test_mantra_naam() -> None:
    script = "Shani Dev ke yeh teen mantra bolo. Pehla Om Sham Shanaishcharaya Namah."
    out = _render(script, 28.0, [{"name": "Shani", "visual_spec": "Deep charcoal-indigo skin."}])
    _assert_common_locks(out, 28.0)
    assert "MANTRA/NAAM" in out
    assert "Frame 1 Hook (0.0s — STORY)" not in out
    assert "Saveable Payoff Card (STORY)" not in out


if __name__ == "__main__":
    test_markandeya_story()
    test_shiv_parvati_vivaah()
    test_raja_rantideva()
    test_mantra_naam()
    print("ALL 4 REGRESSION FIXTURES PASSED!")
