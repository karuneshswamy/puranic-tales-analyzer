"""Unit tests for analyzer/auto_srt.py (mocked detected_words, <1s runtime)."""

from __future__ import annotations

import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Stub analyzer package so optional voice_generator/edge_tts is not required
pkg = types.ModuleType("analyzer")
pkg.__path__ = [str(ROOT / "analyzer")]
sys.modules.setdefault("analyzer", pkg)

from analyzer.audio_trimmer import format_srt  # noqa: E402
from analyzer.auto_srt import (  # noqa: E402
    align_words_to_script,
    group_words_into_srt_cues,
    phonetic_fold,
)


def test_roman_hinglish_sagar_manthan() -> None:
    script = "Ksheer Sagar se Halahal nikla, aur Neelkanth ne use piya."
    detected = [
        {"text": "sheer", "start": 0.0, "end": 0.4},
        {"text": "sagar", "start": 0.4, "end": 0.8},
        {"text": "se", "start": 0.8, "end": 1.0},
        {"text": "halahal", "start": 1.0, "end": 1.5},
        {"text": "nikla", "start": 1.5, "end": 1.9},
        {"text": "aur", "start": 2.4, "end": 2.6},
        {"text": "nilkanth", "start": 2.6, "end": 3.1},
        {"text": "ne", "start": 3.1, "end": 3.3},
        {"text": "use", "start": 3.3, "end": 3.6},
        {"text": "piya", "start": 3.6, "end": 4.0},
    ]
    aligned, stats = align_words_to_script(detected, script, 4.2)
    assert stats["matched_ratio"] >= 0.8
    assert "Ksheer" in [w["text"] for w in aligned]
    assert "Neelkanth" in [w["text"] for w in aligned]


def test_devanagari_folds_to_roman_hinglish() -> None:
    assert phonetic_fold("नीलकंठ") == phonetic_fold("Neelkanth")
    script = "Neelkanth Mahadev ki jai."
    detected = [
        {"text": "नीलकंठ", "start": 0.0, "end": 0.6},
        {"text": "महादेव", "start": 0.6, "end": 1.2},
        {"text": "की", "start": 1.2, "end": 1.4},
        {"text": "जय", "start": 1.4, "end": 1.8},
    ]
    aligned, stats = align_words_to_script(detected, script, 2.0)
    assert stats["matched_ratio"] >= 0.75
    for w in aligned:
        assert not any("\u0900" <= ch <= "\u097f" for ch in w["text"])


def test_unmatched_interpolation_and_grouping() -> None:
    script = "Ek do teen char panch chheh saat."
    detected = [
        {"text": "ek", "start": 0.2, "end": 0.4},
        {"text": "saat", "start": 3.0, "end": 3.4},
    ]
    aligned, _ = align_words_to_script(detected, script, 3.6)
    for i in range(len(aligned) - 1):
        assert aligned[i]["end"] <= aligned[i + 1]["start"] + 1e-3
    cues = group_words_into_srt_cues(aligned, max_words=4, pause_break=0.35, audio_dur=3.6)
    assert all(len(c["text"].split()) <= 4 for c in cues)
    assert cues[-1]["end"] <= 3.6
    srt = format_srt(cues)
    assert "1\n00:00:" in srt


if __name__ == "__main__":
    test_roman_hinglish_sagar_manthan()
    test_devanagari_folds_to_roman_hinglish()
    test_unmatched_interpolation_and_grouping()
    print("ALL AUTO_SRT TESTS PASSED!")
