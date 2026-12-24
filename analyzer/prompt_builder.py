"""Pure-Python Master Prompt builder with strict STORY vs MANTRA/NAAM branching."""

from __future__ import annotations

import re
from typing import Any

CANONICAL_ALIASES: dict[str, str] = {
    "YAMA": "YAMRAJ",
    "SHIV": "SHIVA", "SHANKAR": "SHIVA", "BHOLE": "SHIVA", "MAHADEV": "SHIVA",
    "KANHA": "KRISHNA", "GOVINDA": "KRISHNA", "MADHAV": "KRISHNA", "SHYAM": "KRISHNA",
    "RAGHAV": "RAMA", "SHRI RAM": "RAMA",
    "BAJRANGBALI": "HANUMAN", "MARUTI": "HANUMAN", "PAVANPUTRA": "HANUMAN",
    "PARTHA": "ARJUNA", "DHANANJAYA": "ARJUNA",
}

HEIGHT_RATIOS: dict[str, str] = {
    "SHIVA": "1.12x",
    "YAMRAJ": "1.10x",
    "RAVANA": "1.14x",
    "RAMA": "1.02x",
    "KRISHNA": "1.02x",
    "ARJUNA": "1.00x",
    "MRIKANDU": "0.96x",
    "SUDAMA": "0.92x",
    "MARUDVATI": "0.88x",
    "MARKANDEYA": "0.84x",
}

PROP_SPECS: list[tuple[str, str, str, str]] = [
    (r"\b(shivling|lingam)\b", "Shivling", "Stone pedestal (center-ground)", "Embraced/held by devotee until climax glow"),
    (r"\b(trishula|trishul)\b", "Trishula", "Right palm pivot (SHIVA)", "Vertical/forward strike on Raudra beat"),
    (r"\b(danda)\b", "Kaal Danda", "Right palm pivot (YAMRAJ)", "Raised at confrontation; lowered on Shiva reveal"),
    (r"\b(pasha|paash)\b", "Kaal Pasha (noose)", "Left palm pivot (YAMRAJ)", "Cast toward devotee; dissolved by Shiva rim light"),
    (r"\b(dhanush|bow)\b", "Bow", "Left palm grip", "Slung at rest; drawn on combat beat"),
    (r"\b(baan|arrow)\b", "Arrow", "Right-hand nock/quiver", "Drawn from quiver on strike beat"),
    (r"\b(gada)\b", "Gada", "Right palm grip", "Grounded/held upright"),
    (r"\b(chakra)\b", "Sudarshana Chakra", "Right index/palm pivot", "Spinning aura on reveal beat"),
    (r"\b(bansuri|flute)\b", "Bansuri", "Two-hand diagonal hold", "Held at lips on calm beat"),
    (r"\b(lota|kamandalu)\b", "Lota / Kamandalu", "Right palm handle", "Poured/offered on ritual beat"),
    (r"\b(thali)\b", "Puja Thali", "Two-hand palm support", "Held at chest level"),
    (r"\b(granth|scroll)\b", "Palm-Leaf Granth", "Two-hand open hold", "Unrolled on wisdom beat"),
    (r"\b(diya)\b", "Clay Diya", "Palm/foreground ledge", "Flickering warm flame"),
    (r"\b(shankh)\b", "Shankh", "Two-hand hold", "Raised on invocation beat"),
]

SECONDARY_PATTERNS = [
    r"\b(?:Rishi|Maharshi|Raja|Bhakt|Mata|Patni|Putra|Pita|Bhrata|Putri|Guru|Rani|Senapati)\s+([A-Z][a-z]{2,})\b",
]

DEITY_CTA_MAP: dict[str, tuple[str, str]] = {
    "SHIVA": ("HAR HAR MAHADEV", "SAVE • SHARE TO A SHIV BHAKT"),
    "KRISHNA": ("RADHE RADHE", "SAVE • SHARE TO A KRISHNA BHAKT"),
    "RAMA": ("JAI SHRI RAM", "SAVE • SHARE TO A RAM BHAKT"),
    "HANUMAN": ("JAI BAJRANGBALI", "SAVE • SHARE TO A HANUMAN BHAKT"),
    "VISHNU": ("OM NAMO NARAYANAYA", "SAVE • SHARE TO A VISHNU BHAKT"),
    "SHANI": ("JAI SHANI DEV", "SAVE • SHARE TO A SHANI BHAKT"),
}


def detect_reel_mode(script_text: str, duration_sec: float = 0.0) -> str:
    """Strictly classify script into STORY or MANTRA/NAAM."""
    txt = (script_text or "").lower()
    if re.search(r"\b(yeh kahani hai|kahani hai|ek baar|rishi|raja)\b", txt) or duration_sec > 40.0:
        if not re.search(r"\b(teen naam|3 naam|teen mantra|3 mantra)\b", txt):
            return "STORY"
    if re.search(r"\b(naam|mantra|namah|shlok|jaap|teen naam|3 naam|bolna|sone se pehle|subah)\b", txt):
        return "MANTRA/NAAM"
    return "STORY"


def extract_short_title(script_text: str, reel_title: str = "") -> str:
    """Return concise 3-8 word title, stripping boilerplate prefixes."""
    if reel_title and reel_title.strip():
        return reel_title.strip()
    first_line = re.split(r"[.!?।—\n]", (script_text or "").strip())[0].strip()
    first_line = re.sub(r"^(yeh\s+kahani\s+hai|ek\s+baar\s+ki\s+baat\s+hai|aaj\s+hum\s+baat\s+karenge)\s+", "", first_line, flags=re.I).strip()
    words = first_line.split()
    return " ".join(words[:7]) if len(words) > 7 else first_line


def build_reel_mode_block(mode: str, script_text: str, duration_sec: float, primary_deity: str = "SHIVA") -> str:
    """Emit exclusive STORY or MANTRA/NAAM bullets for Section 1."""
    last_two = " ".join((script_text or "").strip().splitlines()[-2:]).lower()
    has_spoken_cta = any(w in last_two for w in ("share", "comment", "save", "follow", "likho", "batao"))
    dur_s = f"{duration_sec:.1f}s"
    start_cta = f"{max(0.0, duration_sec - 2.5):.1f}s"
    chant, share_line = DEITY_CTA_MAP.get(primary_deity, ("HAR HAR MAHADEV", "SAVE • SHARE TO SOMEONE WHO NEEDS FAITH"))

    if mode == "MANTRA/NAAM":
        return (
            "- **Target Runtime & Payoff (MANTRA/NAAM):** Target 26–34s total (1 punchy benefit line per name/mantra). "
            "Deliver hook + all names/mantras within 3.5–4.5s (max 6s if voiceover needs breathing room).\n"
            "- **Frame 1 Hook (0.0s — MANTRA/NAAM):** Open directly on the calm, heroic, rim-lit deity with a subtly rotating halo/particles. "
            "Ban bedroom/window setups, stressed figures, shadow monsters, and slow mist reveals.\n"
            "- **Emotional Hook & Share CTA:** Frame around universal feelings (overthinking, exhaustion, inner peace, waiting for results). "
            "Tie the outro share CTA to someone specific the viewer cares about."
        )

    outro_line = (
        "- **Outro CTA:** Spoken CTA present in Sec 7—sync cleanly to final SRT beat."
        if has_spoken_cta
        else (
            f"- **Outro CTA Overlay ({start_cta} → {dur_s}):** Clean 2.5s visual-only 2-line overlay inside safe box (zero invented audio, zero silent padding):\n"
            f"  * Line 1: `COMMENT: {chant}`\n"
            f"  * Line 2: `{share_line}`"
        )
    )
    return (
        "- **Frame 1 Hook (0.0s — STORY):** Direct high-contrast conflict OR calm heroic deity (no fade-in, no mist reveal); trigger first visual shift at `1.2–1.5s`.\n"
        "- **Narrative Pacing:** Dynamic arc aligned to script beats (`0–28%` setup → `28–55%` build/conflict → `55–76%` climax → `76–100%` payoff/blessing).\n"
        "- **Saveable Payoff Card (STORY):** Anchored on post-climax takeaway/blessing beat (`~72–90%`, aligned to exact SRT line—never mid-conflict): "
        "hold 1.8–2.2s, slow halo rotation + dust drift (never static) + `BHAKTI HAR SANKAT HAR LETI HAI`.\n"
        + outro_line
    )


def build_character_and_prop_block(
    combined_text: str,
    known_chars: list[dict[str, Any]],
    extra_refs: str = "",
) -> tuple[str, list[str], list[str]]:
    """Canonicalize aliases, add secondary chars, height ratios, expression overrides, and Prop Lock."""
    seen_cids: set[str] = set()
    card_lines: list[str] = []
    warnings: list[str] = []

    has_raudra = bool(re.search(r"\b(raudra|krodh|gussa|tandav|pralay|dukhi|dukh|shok|tadap|bhay|darr)\b", combined_text, re.I))

    for c in known_chars:
        raw_id = c["name"].upper()
        canon = CANONICAL_ALIASES.get(raw_id, raw_id)
        if canon in seen_cids:
            continue
        seen_cids.add(canon)
        ratio = HEIGHT_RATIOS.get(canon, "1.00x")
        alias_note = f", alias: {raw_id}" if raw_id != canon else ""
        line = f"- `[{canon}]` (`{ratio}`{alias_note}) — {c.get('visual_spec', '')}"
        if has_raudra and canon in ("SHIVA", "RAMA", "KRISHNA", "VISHNU"):
            line += " **Expression arc:** serene baseline → Raudra/tension beat ONLY: furrowed V-brows, stern mouth, intensified aura, retaining narrow almond white sclera (NOT beast amber eyes)."
        card_lines.append(line)

    # Secondary-character extraction (Rishi, Maharshi, Raja, Patni, Putra, Mata, Bhakt)
    for pat in SECONDARY_PATTERNS:
        for m in re.finditer(pat, combined_text):
            sec_name = m.group(1).upper()
            canon_sec = CANONICAL_ALIASES.get(sec_name, sec_name)
            if canon_sec not in seen_cids:
                seen_cids.add(canon_sec)
                ratio = HEIGHT_RATIOS.get(canon_sec, "0.88x" if "PATNI" in m.group(0).upper() or "MATA" in m.group(0).upper() else "0.96x")
                card_lines.append(
                    f"- `[{canon_sec}]` (`{ratio}`, auto-stub) — Editorial 2D rig, color-matched pin joints, facial-hair/drape placeholder (review before render)."
                )
                warnings.append(f"Auto-stubbed secondary character `[{canon_sec}]`—verify rig details before render.")

    if not card_lines:
        warnings.append("No known Sec 6 character refs detected—fill `[MAIN_CHARACTER]` rig placeholder before render.")
        card_lines.append("- `[MAIN_CHARACTER]` (`1.00x`, auto-stub) — Editorial 2D rig, color-matched pin joints, outfit/crown placeholder.")

    # Structured Prop Lock (scan Sec 7 script AND matched Sec 6 card descriptions)
    prop_scan_text = f"{combined_text}\n" + "\n".join(card_lines)
    prop_lines: list[str] = []
    for pat, pname, anchor, action in PROP_SPECS:
        if pname == "Clay Diya" and not re.search(pat, combined_text, re.I):
            continue
        if re.search(pat, prop_scan_text, re.I):
            prop_lines.append(f"- **{pname}:** Anchor `{anchor}` → {action}.")

    blocks = ["### Active Characters & Scale Ratios", *card_lines]
    if prop_lines:
        blocks.extend(["\n### Prop Lock", *prop_lines])
    if extra_refs.strip():
        blocks.append(f"\nExtra Scene Beats / References:\n{extra_refs.strip()}")

    return "\n".join(blocks).strip(), sorted(seen_cids), warnings
