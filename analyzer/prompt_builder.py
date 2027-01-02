"""Pure-Python Master Prompt builder: Technical Locks + Appearance-Only Rig Library + Derivation Contract."""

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
    "GAURI": "PARVATI", "UMA": "PARVATI",
    "DHARMARAJ": "DHARMA", "DHARMA DEV": "DHARMA",
    "SURYA DEV": "SURYA",
}

HEIGHT_RATIOS: dict[str, str] = {
    "SHIVA": "1.12x",
    "YAMRAJ": "1.10x",
    "RAVANA": "1.14x",
    "RAMA": "1.02x",
    "KRISHNA": "1.02x",
    "ARJUNA": "1.00x",
    "PARVATI": "0.96x",
    "MRIKANDU": "0.96x",
    "SUDAMA": "0.92x",
    "MARUDVATI": "0.88x",
    "MARKANDEYA": "0.84x",
}

# Appearance-only prop anchors (no hardcoded combat/plot verbs)
PROP_ANCHORS: list[tuple[str, str, str]] = [
    (r"\b(shivling|lingam)\b", "Shivling", "Stone pedestal (center-ground)"),
    (r"\b(trishula|trishul)\b", "Trishula", "Right palm pivot (SHIVA)"),
    (r"\b(danda)\b", "Kaal Danda", "Right palm pivot (YAMRAJ)"),
    (r"\b(pasha|paash)\b", "Kaal Pasha (noose)", "Left palm pivot (YAMRAJ)"),
    (r"\b(dhanush|bow)\b", "Bow", "Left palm grip"),
    (r"\b(baan|arrow)\b", "Arrow", "Right-hand nock/quiver"),
    (r"\b(gada)\b", "Gada", "Right palm grip"),
    (r"\b(chakra)\b", "Sudarshana Chakra", "Right index/palm pivot"),
    (r"\b(bansuri|flute)\b", "Bansuri", "Two-hand diagonal hold"),
    (r"\b(lota|kamandalu)\b", "Lota / Kamandalu", "Right palm handle"),
    (r"\b(thali)\b", "Puja Thali", "Two-hand palm support"),
    (r"\b(granth|scroll)\b", "Palm-Leaf Granth", "Two-hand open hold"),
    (r"\b(diya)\b", "Clay Diya", "Palm/foreground ledge"),
    (r"\b(saanp|naag|sarp)\b", "Saanp / Naag", "Draped around neck/shoulders (SHIVA)"),
    (r"\b(ganga)\b", "Ganga Stream", "Jata crown pivot (SHIVA)"),
    (r"\b(varmala|mala)\b", "Varmala / Garland", "Two-hand palm hold"),
    (r"\b(havan|agni|yagya)\b", "Havan / Sacred Agni", "Center-ground altar"),
    (r"\b(shankh)\b", "Shankh", "Two-hand hold"),
]

SECONDARY_PATTERNS = [
    r"\b(?:Rishi|Maharshi|Raja|Bhakt|Mata|Patni|Putra|Pita|Bhrata|Putri|Guru|Rani|Senapati|Maa|Amma|Pitaji|Bhai|Behen|Sakha|Sasur|Daasi)\s+([A-Z][a-z]{2,})\b",
    r"\b([A-Z][a-z]{2,})\s+(?:Raj|Dev|Muni|Rishi|Asur)\b",
]

CROWD_PATTERNS: list[tuple[str, str, str]] = [
    (r"\b(baraat)\b", "BARAAT_CROWD", "0.90x–1.05x"),
    (r"\b(devta|devtaon)\b", "DEVTA_GROUP", "1.00x"),
    (r"\b(bhoot|pret|pishaach|gan)\b", "SHIVA_GANA_CROWD", "0.85x–0.98x"),
    (r"\b(sena)\b", "SENA_CROWD", "0.95x"),
    (r"\b(praja|gaav)\b", "PRAJA_CROWD", "0.92x"),
]


def detect_reel_mode(script_text: str, duration_sec: float = 0.0) -> str:
    """Strictly classify script into STORY or MANTRA/NAAM."""
    txt = (script_text or "").lower()
    is_story_opener = bool(re.search(r"\b(yeh kahani hai|kahani hai|ek baar)\b", txt))
    has_mantra_cue = bool(
        re.search(
            r"\b(mantra|namah|shlok|jaap|stotra|chalisa|teen naam|3 naam|do naam|2 naam|paanch naam|5 naam|teen mantra|3 mantra|karagre|vasate)\b",
            txt,
        )
    )
    if has_mantra_cue and not is_story_opener:
        return "MANTRA/NAAM"
    if is_story_opener or re.search(r"\b(rishi|raja)\b", txt) or duration_sec > 40.0:
        return "STORY"
    return "STORY"


def extract_story_manifest(script_text: str, mode: str = "STORY") -> dict[str, Any]:
    """Offline manifest extractor (clean hook for optional LLM JSON extraction later)."""
    return {
        "mode": mode,
        "title": "[DERIVE FROM SEC 7: concise 3–6 word story title]",
        "payoff_takeaway": "[DERIVE FROM SEC 7: 3–6 word UPPERCASE Hinglish takeaway]",
        "cta_line_1": "[DERIVE FROM SEC 7: short devotional/curiosity comment prompt]",
        "cta_line_2": "[DERIVE FROM SEC 7: concise <=6 word share prompt]",
    }


def extract_short_title(script_text: str, reel_title: str = "") -> str:
    """Return user-provided title or explicit derivation slot (never truncate mid-sentence)."""
    if reel_title and reel_title.strip():
        return reel_title.strip()
    return "[DERIVE FROM SEC 7: concise 3–6 word story title]"


def extract_spoken_cta(script_text: str) -> str:
    """Auto-extract exact spoken comment CTA chant from Section 7 (e.g. 'comment mein likho: Har Har Mahadev')."""
    if not script_text:
        return ""
    m = re.search(
        r"comment\s+(?:mein\s+likho|mein\s+likhein|me\s+likho|karo|karein)?\s*[:\-–]\s*([^\n.!?]+)",
        script_text,
        re.IGNORECASE,
    )
    if not m:
        return ""
    chant = re.sub(r"\s+", " ", m.group(1)).strip(" .!?,\"'")
    return chant.upper() if chant else ""


def resolve_single_duration(
    mp3_dur: float | None = None,
    srt_cues: list[dict[str, Any]] | None = None,
    fallback_dur: float = 30.0,
) -> tuple[float, int, str]:
    """Single source of truth for duration: MP3 ffprobe -> SRT end -> fallback estimate."""
    if mp3_dur is not None and mp3_dur > 0:
        d = float(mp3_dur)
        return d, int(round(d * 30)), "mp3_ffprobe"
    if srt_cues:
        d = max((float(c.get("end", 0.0)) for c in srt_cues), default=0.0)
        if d > 0:
            return d, int(round(d * 30)), "srt_end"
    d = max(5.0, float(fallback_dur))
    return d, int(round(d * 30)), "estimate"


def build_section0_mode_rules(mode: str, script_text: str) -> str:
    """Emit mode-locked Section 0 override bullets (STORY vs MANTRA/NAAM)."""
    spoken_chant = extract_spoken_cta(script_text)
    comment_label = f"COMMENT: {spoken_chant}" if spoken_chant else "COMMENT BELOW"
    if mode == "MANTRA/NAAM":
        return (
            "- **Keep `OM` Attached:** Never split `OM` away from its mantra phrase.\n"
            "- **Mandatory Pose & Pill Discipline:**\n"
            "  * Beat 2 (`01/03`): Full-body (`1.00x`) + concentric pale-gold base ripples. Keep Pill 1 visible until Beat 2 finishes.\n"
            "  * Beat 3 (`02/03`): Smooth `3/4` side-profile shift (`1.08x` push-in + `translateX ±14px`) + wavy sine ribbons parting clouds. Trigger wipe (`<=0.55` gold peak opacity) and swap to Pill 2 cleanly at Beat 3 start (no early haze wash).\n"
            "  * Beat 4 (`03/03`): Pull back (`1.02x`) + sunrise god-rays + cascading petals/embers + Pill 3.\n"
            "- **Feathered Palm Aura:** Abhaya mudra glow MUST be a soft feathered radial `#F5D061` gradient (`blur 18px`, `opacity 0.25–0.55`). Ban solid yellow circles.\n"
            f"- **Save Card & Stacked Outro CTA:** (1) Dim deity layer to `opacity: 0.28–0.32` over `0.20s` FIRST before revealing the 3-row numbered Save Card border + text together. (2) Higher `z-index` than particles/motes. (3) Stack `{comment_label}` cleanly ABOVE it and `SHARE & FOLLOW` pill below."
        )
    return (
        "- **Story-Arc Stage Discipline:** Use dynamic story-derived top pills (`y=310–370px`, centered `x=540px`) aligned to narrative beats (`Hook / Setup -> Build / Conflict -> Climax -> Payoff`). Do NOT emit numbered mantra boilerplate.\n"
        f"- **Payoff Card & Stacked Outro CTA:** (1) Dim background to `opacity: 0.28–0.32` over `0.20s` FIRST before revealing Payoff Card border + text together. (2) Higher `z-index` than particles/motes. (3) Stack `{comment_label}` cleanly ABOVE it and `SHARE & FOLLOW` pill below."
    )


def build_beat_mapping_block(mode: str, script_text: str) -> str:
    """Emit mode-locked VISUAL BEAT MAPPING action bullets (STORY vs MANTRA/NAAM)."""
    if mode == "MANTRA/NAAM":
        return (
            "- **100K+ Winner Divine-Face & Distinct-Pose Beat Map (MANTRA/NAAM — NEVER Static / NEVER Repeat Pose):**\n"
            "  * **Hook (`0.00s`–Beat 1 End — Extreme *Darshan* Face Close-Up):** Large luminous divine face (`0.85–0.90x`, `+60–70px` crown-safe, hide top pill), Royal Indigo/Plum sky + rotating astrolabe halo, soulful direct eye contact + subtle nod (`±2.5°`), pulling smoothly on tease.\n"
            "  * **Mantra #1 (`01/03` — Serene *Abhaya* Blessing Pose):** **Mood: Sacred Forest Teal (`#0F3540 → #2E6F6D`)** over moonlit rippled water & lotus. Calm front-facing divine face, gentle half-smile, right palm raised into feathered `#F5D061` *Abhaya mudra* triggering expanding golden ripples.\n"
            "  * **Mantra #2 (`02/03` — Dramatic `3/4` Side-Profile Face + Active Prop):** **Mood: Twilight Rose-Plum / Sunset Crimson** in drifting clouds & mountains. Smooth `3/4` head & shoulder turn (`±14°`, `1.14x` close push-in), focused protective gaze, opposite hand extending/raising signature prop with 8–10 flowing wavy hair ribbons.\n"
            "  * **Mantra #3 (`03/03` — Radiant Sunrise Power Pose):** **Mood: Warm Amber → Pale-Gold Sunrise (`#C9782F → #F5D061 → #FCE5A8`)** (soft rays `<=0.16` + cascading petals). Pull back (`1.02x`), open heroic shoulders facing forward, gentle upward chin lift (`-2°`), warm radiant smile & blessing hand(s)."
        )
    return (
        "- **Distinct Physical Action Per Beat (STORY Arc):**\n"
        "  * **Hook / Setup (`0–28%`):** Chest-up lean-in (`1.18x → 1.02x`), expressive brow/head tilt matched to Sec 7 conflict, and crisp opening prop/environment reveal.\n"
        "  * **Build / Conflict (`28–55%`):** Switch camera angle to `3/4` profile (`translateX ±14px`, `1.08x` push-in), shift staging set, and animate character-to-character eyelines/gestures dynamically.\n"
        "  * **Climax (`55–76%`):** High-contrast rim flare / vertical slit wipe (`<=0.55` gold peak opacity) with decisive articulated arm/prop action aligned strictly to the SRT peak line.\n"
        "  * **Payoff (`76–100%`):** Pull back (`1.02x`), warm pale-gold lighting arc + sunrise god-rays/dust drift, then dim hero to `opacity: 0.28–0.32` before revealing the Payoff Card and stacked CTA."
    )


def build_reel_mode_block(
    mode: str,
    script_text: str,
    duration_sec: float,
    primary_deity: str = "",
    payoff_override: str = "",
    cta_l1_override: str = "",
    cta_l2_override: str = "",
    final_srt_end: float | None = None,
) -> str:
    """Emit exclusive, isolated STORY or MANTRA/NAAM bullets for Section 1."""
    last_two = " ".join((script_text or "").strip().splitlines()[-2:]).lower()
    has_spoken_cta = any(w in last_two for w in ("share", "comment", "save", "follow", "likho", "batao"))
    spoken_chant = extract_spoken_cta(script_text)
    dur_s = f"{duration_sec:.2f}s"
    frames = int(round(duration_sec * 30))
    start_cta = f"{max(0.0, duration_sec - 2.5):.2f}s"
    comment_pill = f"COMMENT: {spoken_chant}" if spoken_chant else (cta_l1_override.strip() or "COMMENT BELOW")

    if mode == "MANTRA/NAAM":
        return (
            f"- **Duration & Frames (MANTRA/NAAM):** `{dur_s}` (`{frames}` frames @ 30 FPS). Target 26–34s tight utility pacing (1 punchy benefit line per name/mantra); allow `0.4–0.6s` breath pauses.\n"
            "- **Frame 0 Opener (0.0s — MANTRA/NAAM):** Chest-up rim-lit deity face with almond white sclera eye contact (ban blank, bedroom, window, and slow mist openers). Upper-safe 2-line hook at `x=540px, y=280–360px` (`100%` opacity on Frame 0); shift deity down `+50px` if crown/topknot enters `y<380px`.\n"
            "- **Numbered Mantra Pills & Actions:** Emit `1. [NAME]`, `2. [NAME]`, `3. [NAME]` top pills (`y=310–370px`, centered `x=540px`) paired with *Abhaya mudra* blessing actions and feathered `#F5D061` palm aura (`blur 18px`, `opacity 0.25–0.55`).\n"
            f"- **Save Card & Stacked Outro CTA:** Dim deity layer to `opacity: 0.28–0.32` over `0.20s` FIRST before revealing the 3-row numbered Save Card (higher `z-index` than particles/motes). Stack `{comment_pill}` cleanly ABOVE it and `SHARE & FOLLOW` pill below."
        )

    manifest = extract_story_manifest(script_text, mode)
    takeaway = payoff_override.strip() or "[DERIVE: sacred emblem + 3–6w UPPERCASE Hinglish takeaway]"
    cta_l1 = cta_l1_override.strip() or (comment_pill if spoken_chant else manifest["cta_line_1"])
    cta_l2 = cta_l2_override.strip() or manifest["cta_line_2"]

    cta_start = max(0.0, duration_sec - 2.5)
    overlap_note = ""
    if final_srt_end is not None and final_srt_end > cta_start:
        overlap_note = (
            f"\n  * **Overlap Guard:** Final SRT cue ends at {final_srt_end:.2f}s "
            f"(inside CTA window {cta_start:.2f}s→{duration_sec:.2f}s); "
            f"place Outro CTA at y=920–1160px clear of captions (y=1300–1380px), "
            f"and end Saveable Payoff Card <= {cta_start:.2f}s."
        )

    outro_line = (
        f"- **Outro CTA:** Spoken CTA synced cleanly to final SRT beat (`{comment_pill}` above payoff / `SHARE & FOLLOW` below)."
        if has_spoken_cta
        else (
            f"- **Outro CTA Overlay ({start_cta} → {dur_s}):** Visual-only 2-line overlay centered at `x=540px` (no added audio/padding):\n"
            f"  * Line 1: `{cta_l1}`\n"
            f"  * Line 2: `{cta_l2}`{overlap_note}"
        )
    )
    return (
        f"- **Duration & Frames (STORY):** `{dur_s}` (`{frames}` frames @ 30 FPS).\n"
        "- **Frame 0 Hook (0.0s — STORY):** Direct high-contrast conflict OR calm heroic deity (no fade-in, no mist reveal); trigger first visual shift at `1.2–1.5s`.\n"
        "- **Narrative Arc & Dynamic Stage Pills:** `Hook / Setup (0–28%) → Build / Conflict (28–55%) → Climax (55–76%) → Payoff (76–100%)`. Derive concise stage pills strictly from the story beats (no numbered mantra boilerplate).\n"
        "- **Saveable Payoff Card (STORY):** Anchored on post-climax takeaway/resolution beat (`~72–90%`, aligned to exact SRT line): "
        f"dim background to `opacity: 0.28–0.32` over `0.20s` first, hold 1.8–2.2s, slow halo rotation + dust drift + `{takeaway}`.\n"
        + outro_line
    )


def _clean_card_text(text: str) -> str:
    """Strip pin-joint/emotion-freeze boilerplate and fix punctuation artifacts."""
    t = re.sub(r"\(?\b(?:hidden/|subtle\s+matte\s+)?(?:color-matched\s+)?pin\s+joints[^.,;)]*\)?", "", text, flags=re.I)
    t = re.sub(r"\(?\bno\s+(?:visible\s+)?white\s+rings[^)]*\)?", "", t, flags=re.I)
    t = re.sub(r"\(?\bNO\s+sad/frowning\s+mouth[^)]*\)?", "", t, flags=re.I)
    t = re.sub(r"\s*,\s*\.", ".", t)
    t = re.sub(r"\s*,\s*,+", ",", t)
    t = re.sub(r"\s+\.", ".", t)
    t = re.sub(r"\s{2,}", " ", t)
    return t.strip(" ,")


def build_character_and_prop_block(
    combined_text: str,
    known_chars: list[dict[str, Any]],
    extra_refs: str = "",
) -> tuple[str, list[str], list[str]]:
    """Emit optional visual seed cards + unconditional Derivation Contract & Prop Lock."""
    seen_cids: set[str] = set()
    card_lines: list[str] = []
    warnings: list[str] = []

    for c in known_chars:
        raw_id = c["name"].upper().strip()
        aliases = [a.strip() for a in c.get("aliases", []) if a and a.strip()]
        match_terms = [raw_id] + aliases
        if not any(re.search(rf"\b{re.escape(t)}\b", combined_text, re.IGNORECASE) for t in match_terms):
            continue
        canon = CANONICAL_ALIASES.get(raw_id, raw_id)
        if canon in seen_cids:
            continue
        seen_cids.add(canon)
        ratio = HEIGHT_RATIOS.get(canon, "1.00x")
        alias_note = f", alias: {raw_id}" if raw_id != canon else ""
        spec = _clean_card_text(c.get("visual_spec", ""))
        if canon == "SHIVA" and not re.search(r"\b(trishul|trishula|trident)\b", combined_text, re.I):
            spec = re.sub(r",?\s*(?:holding|with)\s+trishul(?:a)?[^.,;]*", "", spec, flags=re.I).strip(" ,")
        card_lines.append(f"- `[{canon}]` (`{ratio}`{alias_note}) — {spec}")

    for pat in SECONDARY_PATTERNS:
        for m in re.finditer(pat, combined_text):
            sec_name = m.group(1).upper()
            canon_sec = CANONICAL_ALIASES.get(sec_name, sec_name)
            if canon_sec not in seen_cids:
                seen_cids.add(canon_sec)
                is_fem = any(k in m.group(0).upper() for k in ("PATNI", "MATA", "MAA", "AMMA", "PUTRI", "BEHEN", "RANI", "DAASI"))
                ratio = HEIGHT_RATIOS.get(canon_sec, "0.88x" if is_fem else "1.02x")
                default_desc = (
                    "Graceful mortal woman rig, slender oval-tapered face, almond eyes, matte saree & soft pallu drape, zero facial hair."
                    if is_fem
                    else "Dignified mortal man/sage rig, 7.0-head proportions, matte dhoti/shawl drape, clean-shaven unless bearded sage."
                )
                card_lines.append(f"- `[{canon_sec}]` (`{ratio}`, auto-rig) — {default_desc}")
                warnings.append(f"Auto-stubbed secondary character `[{canon_sec}]`—verify rig details before render.")

    crowd_lines: list[str] = []
    for c_pat, c_id, c_ratio in CROWD_PATTERNS:
        if re.search(c_pat, combined_text, re.I) and c_id not in seen_cids:
            seen_cids.add(c_id)
            crowd_lines.append(f"`[{c_id}]` (`{c_ratio}`)")
    if len(crowd_lines) > 1 and any("[BARAAT_CROWD]" in ln for ln in crowd_lines):
        crowd_lines = [ln for ln in crowd_lines if "[BARAAT_CROWD]" not in ln]
    if crowd_lines:
        card_lines.append("- **Crowds (dark layered silhouettes):** " + ", ".join(crowd_lines))

    card_lines.append(
        "- [DERIVE FROM SEC 7: add rig cards + height ratios for any named character, unnamed role (patni/maa/pita/etc.), animal, or crowd NOT seeded above.]"
    )

    prop_scan_text = f"{combined_text}\n" + "\n".join(card_lines)
    prop_lines: list[str] = []
    for pat, pname, anchor in PROP_ANCHORS:
        if pname == "Clay Diya" and not re.search(pat, combined_text, re.I):
            continue
        if pname == "Trishula" and not re.search(r"\b(trishul|trishula|trident)\b", combined_text, re.I):
            continue
        if re.search(pat, prop_scan_text, re.I):
            prop_lines.append(f"- **{pname}:** Anchor `{anchor}` → `[DERIVE FROM SEC 7: beat action / handoff / dissolve]`.")

    if not prop_lines:
        prop_lines.append(
            "- [DERIVE FROM SEC 7: list every held, transferred, or key set-piece prop with owner + anchor palm/pivot + beat action/handoff/dissolve, plus major set shifts.]"
        )

    blocks = [
        "### PRE-RENDER SCRIPT DERIVATION CONTRACT",
        "- Before writing HTML/SVG, read Sec 7 end-to-end and lock ALL missing items not already seeded below: (a) concise 3–6w Title, (b) every named character, unnamed acting/speaking kinship role (e.g., patni/maa/pita), animal/bird, and grouped crowd (with height ratio 0.80x–1.20x & facial-hair lock), (c) any form/appearance or emotion transitions (keep almond white sclera on deities), (d) every held, transferred, or key set-piece prop (owner + palm/ground anchor + beat action/handoff/dissolve) plus major set shifts (e.g., hut->palace), (e) Saveable Payoff Card (dim deity to `opacity: 0.28–0.32` over `0.20s` first, higher `z-index` than particles, sacred emblem + 3–6w UPPERCASE Hinglish takeaway before DUR-2.5s), and (f) stacked Outro CTA (auto-extracted spoken CTA above, `SHARE & FOLLOW` below — avoid triple `@puranic._tales`).",
        "- Print a compact 1-line locked manifest before rendering.",
        "\n### Active Characters & Scale Ratios",
        "- *Baseline Rule:* Default face is baseline ONLY; match beat emotion/form from Sec 7 while keeping almond white sclera on deities.",
        *card_lines,
        "\n### Prop Lock (Anchors)",
        *prop_lines,
    ]
    if extra_refs.strip():
        blocks.append(f"\nExtra Scene Beats / References:\n{extra_refs.strip()}")

    return "\n".join(blocks).strip(), sorted(seen_cids), warnings


def sync_beat_plan_to_audio(
    beat_plan: str,
    duration_sec: float,
    srt_cues: list[dict[str, Any]] | None = None,
) -> str:
    """Dynamically retime a Beat Plan to match exact audio duration & real SRT cue timestamps."""
    bp = (beat_plan or "").strip()
    if not bp or duration_sec <= 0:
        return bp

    dur = float(duration_sec)
    # 1. Detect original total duration from header (e.g. "0.0–30.0s")
    m_hdr = re.search(r"0\.0+\s*[–\-]\s*(\d+(?:\.\d+)?)\s*s", bp)
    orig_dur = float(m_hdr.group(1)) if m_hdr else dur
    scale = (dur / orig_dur) if orig_dur > 0 else 1.0

    # 2. If SRT cues exist, anchor key mantra/save beats to real spoken cue starts
    t_b2 = t_b3 = t_b4 = t_save = None
    if srt_cues:
        for c in srt_cues:
            txt = (c.get("text") or "").lower()
            st_t = float(c.get("start", 0.0))
            if t_b2 is None and re.search(r"\bpehla\b", txt):
                t_b2 = st_t
            elif t_b2 is not None and t_b3 is None and re.search(r"\bdoosra\b", txt):
                t_b3 = st_t
            elif t_b3 is not None and t_b4 is None and re.search(r"\bteesra\b", txt):
                t_b4 = st_t
            elif t_b4 is not None and t_save is None and re.search(r"\b(save|comment|follow)\b", txt):
                t_save = st_t

    def _rescale_range(match: re.Match[str]) -> str:
        s_val = float(match.group(1))
        e_val = float(match.group(2))
        ns = min(dur, s_val * scale)
        ne = min(dur, e_val * scale)
        if abs(e_val - orig_dur) < 0.05:
            ne = dur
        return f"`{ns:.2f}–{ne:.2f}s`"

    lines: list[str] = []
    for ln in bp.splitlines():
        low = ln.lower()
        if t_b2 is not None and ("(01/03" in low or "01/03" in low) and t_b3 is not None:
            ln = re.sub(r"`\d+(?:\.\d+)?\s*[–\-]\s*\d+(?:\.\d+)?s`", f"`{t_b2:.2f}–{t_b3:.2f}s`", ln, count=1)
        elif t_b3 is not None and ("(02/03" in low or "02/03" in low) and t_b4 is not None:
            ln = re.sub(r"`\d+(?:\.\d+)?\s*[–\-]\s*\d+(?:\.\d+)?s`", f"`{t_b3:.2f}–{t_b4:.2f}s`", ln, count=1)
        elif t_b4 is not None and ("(03/03" in low or "03/03" in low):
            end_4 = t_save if t_save is not None else max(t_b4 + 1.0, dur - 2.8)
            ln = re.sub(r"`\d+(?:\.\d+)?\s*[–\-]\s*\d+(?:\.\d+)?s`", f"`{t_b4:.2f}–{end_4:.2f}s`", ln, count=1)
        elif t_save is not None and ("saveable payoff" in low or "outro cta" in low):
            ln = re.sub(r"`\d+(?:\.\d+)?\s*[–\-]\s*\d+(?:\.\d+)?s`", f"`{t_save:.2f}–{dur:.2f}s`", ln, count=1)
        else:
            ln = re.sub(r"`(\d+(?:\.\d+)?)\s*[–\-]\s*(\d+(?:\.\d+)?)s`", _rescale_range, ln)
        lines.append(ln)

    out = "\n".join(lines)
    if m_hdr:
        out = re.sub(r"0\.0+\s*[–\-]\s*\d+(?:\.\d+)?\s*s", f"0.00–{dur:.2f}s", out, count=1)
    return out


def inject_visual_beat_plan(prompt_text: str, mode: str, beat_plan: str = "", allow_mantra: bool = False) -> str:
    """Inject optional line-anchored Beat Plan right before ## 8. (STORY by default, or MANTRA when allow_mantra=True)."""
    if (mode != "STORY" and not allow_mantra) or not (beat_plan or "").strip():
        return prompt_text
    cleaned = (
        beat_plan.strip()
        .replace("\u200b", "")
        .replace("\ufeff", "")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )
    block = (
        "### Story Beat Plan (Line-Anchored — SRT Timestamps Override Any Timing)\n"
        "- Follow beat visuals/transitions below, aligned strictly to real SRT timestamps (never hardcode estimated seconds).\n"
        f"{cleaned}\n\n"
    )
    if "## 8." in prompt_text:
        return prompt_text.replace("## 8.", f"{block}## 8.", 1)
    return f"{prompt_text}\n\n{block.strip()}"


def optimize_master_prompt_with_gemini(
    prompt_text: str,
    api_key: str,
    model_name: str = "gemini-2.5-flash",
) -> tuple[str, str]:
    """Compress verbose/duplicate Master Prompt prose via Gemini Flash while preserving 100% of exact locks & SRT verbatim."""
    key = (api_key or "").strip()
    if not key:
        return prompt_text, "Skipped (GEMINI_API_KEY not set)."

    # Slice out attached SRT so zero timestamps or words can ever drift
    srt_marker = "### ATTACHED WORD-TIMESTAMPED SRT"
    if srt_marker in prompt_text:
        head_part, tail_part = prompt_text.split(srt_marker, 1)
        srt_suffix = f"\n\n{srt_marker}{tail_part}"
    else:
        head_part = prompt_text
        srt_suffix = ""

    # Drop redundant appended Style Reference doc (saves ~2,000 tokens & stops conflicting old rules)
    for _s_marker in (
        "\n\n---\n\n# Puranic Tales — Visual, Character Craft & Animation Reference",
        "\n\n---\n\n# ",
    ):
        if _s_marker in head_part:
            _after = head_part.split(_s_marker, 1)[1][:160]
            if "Style Reference" in _after or "Visual, Character Craft" in _after or _s_marker.endswith("Reference"):
                head_part = head_part.split(_s_marker, 1)[0]
                break
    # Also strip if the reference block somehow landed AFTER the SRT inside srt_suffix
    if srt_suffix:
        for _s_marker in (
            "\n\n---\n\n# Puranic Tales — Visual, Character Craft & Animation Reference",
            "\n\n---\n\n# ",
        ):
            if _s_marker in srt_suffix:
                _after = srt_suffix.split(_s_marker, 1)[1][:160]
                if "Style Reference" in _after or "Visual, Character Craft" in _after or _s_marker.endswith("Reference"):
                    srt_suffix = srt_suffix.split(_s_marker, 1)[0].rstrip()
                    break

    sys_instruction = (
        "You are a precision prompt compressor for @puranic._tales Claude 2D video specs.\n"
        "TASK: Remove duplicate rules, filler words, and repetitive prose so Claude uses ~35-45% FEWER tokens.\n"
        "STRICT PRESERVATION LOCK (NEVER DELETE, ALTER, OR ROUND ANY OF THESE):\n"
        "- Exact resolution 1080×1920, 30 FPS, duration, frame count, and MP3/SRT 0.25s gate\n"
        "- ALL pixel coordinates & opacity locks (x=540px, y=240-320px, y>=380px, y=1240-1500px, y=1300-1380px, x=895px, y=1465px, 0.28-0.32 dim, 0.85-0.90x + +60-70px crown clearance, hide top pill on tight close-ups)\n"
        "- ALL hex color codes (mood-shifting Indigo/Plum/Crimson/Rose/Teal/Amber/Parchment + #F5D061 + #FFF7E6 + #261410)\n"
        "- Fonts (Cardo-Bold.ttf / Cardo-Regular.ttf), <meta charset=\"utf-8\">, full ffmpeg encoding command (-v error, -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart), STRICT NO WebSearch/WebFetch/task-checklists rule, and Quiet Output rule\n"
        "- Section 6 active character cards & props, Section 7 full story script verbatim, Story Beat Plan timings, and exact stacked CTA (COMMENT: ... above card + SHARE & FOLLOW below)\n"
        "Return ONLY the compressed clean Markdown spec — no preamble, no code fences, no commentary."
    )

    try:
        from google import genai
        from google.genai import types
        from analyzer.story_generator import _list_available_gemini_models

        client = genai.Client(api_key=key)
        candidates: list[str] = []
        for m_init in (model_name, "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"):
            if m_init and m_init not in candidates:
                candidates.append(m_init)
        try:
            for dm in _list_available_gemini_models(client):
                if dm not in candidates:
                    candidates.append(dm)
        except Exception:
            pass

        resp = None
        used_model = ""
        last_err = ""
        for m in candidates:
            try:
                resp = client.models.generate_content(
                    model=m,
                    contents=head_part,
                    config=types.GenerateContentConfig(
                        system_instruction=sys_instruction,
                        temperature=0.1,
                    ),
                )
                if resp and (resp.text or "").strip():
                    used_model = m
                    break
            except Exception as exc:
                last_err = str(exc).splitlines()[0][:100]
                resp = None
                continue

        if resp is None:
            return prompt_text, f"Gemini unavailable ({last_err}) — kept full original prompt."

        compressed_head = (resp.text or "").strip()
        if len(compressed_head) < 1200:
            return prompt_text, "Safety guard: compressed output too short — kept full original prompt."

        final_txt = compressed_head + srt_suffix
        orig_len = max(1, len(prompt_text))
        saved_pct = round((1.0 - (len(final_txt) / orig_len)) * 100.0, 1)
        if saved_pct <= 0:
            return prompt_text, f"Original prompt already compact ({len(prompt_text):,} chars)."
        return (
            final_txt,
            f"Compressed via {used_model}: {len(prompt_text):,} → {len(final_txt):,} chars (~{saved_pct}% fewer tokens; SRT untouched).",
        )
    except Exception as exc:
        return prompt_text, f"Optimization skipped ({str(exc).splitlines()[0][:90]})."
