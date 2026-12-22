"""Clean, flat 2D editorial mythological SVG deity rigs and motion-graphic widgets."""

from __future__ import annotations

import re

DEITY_CONFIGS: dict[str, dict[str, str]] = {
    "SHANI": {
        "skin": "#2C3548",
        "skin_shadow": "#1D2434",
        "dhoti": "#182032",
        "dhoti_fold": "#111726",
        "sash": "#D4AF37",
        "rim": "#F2DFB2",
        "crown": "mukut",
        "tilak": "tripundra",
        "prop": "none",
    },
    "SHIVA": {
        "skin": "#5E738B",
        "skin_shadow": "#425368",
        "dhoti": "#8B5A2B",
        "dhoti_fold": "#5E3A18",
        "sash": "#D4AF37",
        "rim": "#F2ECE1",
        "crown": "jata",
        "tilak": "tripundra",
        "prop": "trishula",
    },
    "KRISHNA": {
        "skin": "#3A547A",
        "skin_shadow": "#263A59",
        "dhoti": "#D4A438",
        "dhoti_fold": "#A67C22",
        "sash": "#E8C76A",
        "rim": "#F7E7B4",
        "crown": "peacock",
        "tilak": "vaishnava",
        "prop": "flute",
    },
    "RAMA": {
        "skin": "#466380",
        "skin_shadow": "#2F455C",
        "dhoti": "#C97A32",
        "dhoti_fold": "#94551D",
        "sash": "#E8C76A",
        "rim": "#F5E2B8",
        "crown": "mukut",
        "tilak": "vaishnava",
        "prop": "bow",
    },
    "HANUMAN": {
        "skin": "#B86B43",
        "skin_shadow": "#874A2B",
        "dhoti": "#C9522B",
        "dhoti_fold": "#8F3518",
        "sash": "#E8C76A",
        "rim": "#F7DFB0",
        "crown": "mukut",
        "tilak": "vaishnava",
        "prop": "gada",
    },
    "VISHNU": {
        "skin": "#3B577D",
        "skin_shadow": "#273C59",
        "dhoti": "#D4A438",
        "dhoti_fold": "#9E7620",
        "sash": "#F2DFB2",
        "rim": "#F7E7B4",
        "crown": "mukut",
        "tilak": "vaishnava",
        "prop": "chakra",
    },
}


def detect_deity_key(script_text: str) -> str:
    """Auto-detect primary deity from script_text."""
    txt = (script_text or "").lower()
    if re.search(r"\b(shani|shanaishcharaya|shanivaar|shaniwar)\b", txt):
        return "SHANI"
    if re.search(r"\b(shiva|mahadev|bholenath|shankar|neelkanth|mrityunjay)\b", txt):
        return "SHIVA"
    if re.search(r"\b(krishna|kanha|radhe|govinda|madhav|keshav)\b", txt):
        return "KRISHNA"
    if re.search(r"\b(ram|rama|shri ram|ayodhya|raghu)\b", txt):
        return "RAMA"
    if re.search(r"\b(hanuman|bajrangbali|pawanputra|anjani)\b", txt):
        return "HANUMAN"
    if re.search(r"\b(vishnu|narayan|hari|lakshmi)\b", txt):
        return "VISHNU"
    return "SHANI"


def build_deity_svg(deity_key: str) -> str:
    """Return layered 7.2-head athletic SVG deity rig (no thick black outlines)."""
    cfg = DEITY_CONFIGS.get(deity_key, DEITY_CONFIGS["SHANI"])
    skin = cfg["skin"]
    skin_sh = cfg["skin_shadow"]
    dhoti = cfg["dhoti"]
    dhoti_f = cfg["dhoti_fold"]
    sash = cfg["sash"]
    rim = cfg["rim"]

    if cfg["crown"] == "jata":
        crown_svg = (
            f'<path d="M495,455 Q540,375 585,455 Q570,430 540,430 Q510,430 495,455 Z" fill="#181D2B" stroke="{rim}" stroke-width="1.2" stroke-opacity="0.5"/>'
            f'<path d="M555,405 A16,16 0 1,1 540,425 A12,12 0 1,0 555,405 Z" fill="#F2ECE1" opacity="0.9"/>'
        )
    elif cfg["crown"] == "peacock":
        crown_svg = (
            f'<path d="M502,452 L515,402 L540,382 L565,402 L578,452 Z" fill="#B88E2E" stroke="{rim}" stroke-width="1.2"/>'
            f'<ellipse cx="556" cy="378" rx="11" ry="16" fill="#2A6B6B" stroke="#E8C76A" stroke-width="1.2"/>'
            f'<circle cx="556" cy="376" r="5" fill="#172A4A"/>'
        )
    else:
        crown_svg = (
            f'<path d="M500,455 L514,405 L540,372 L566,405 L580,455 Z" fill="#A67F28" stroke="{rim}" stroke-width="1.3"/>'
            f'<polygon points="540,395 548,415 540,435 532,415" fill="{rim}" opacity="0.85"/>'
        )

    if cfg["tilak"] == "tripundra":
        tilak_svg = (
            f'<path d="M524,474 Q540,470 556,474 M526,480 Q540,476 554,480 M528,486 Q540,482 552,486" '
            f'fill="none" stroke="#F7F4EC" stroke-width="1.8" stroke-linecap="round" opacity="0.9"/>'
        )
    else:
        tilak_svg = (
            f'<path d="M533,468 L533,485 Q540,491 547,485 L547,468" fill="none" stroke="#F7F4EC" stroke-width="2" stroke-linecap="round"/>'
            f'<line x1="540" y1="471" x2="540" y2="486" stroke="#D9534F" stroke-width="1.8"/>'
        )

    prop_svg = ""
    if cfg["prop"] == "trishula":
        prop_svg = (
            f'<line x1="652" y1="520" x2="642" y2="1445" stroke="{sash}" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M632,520 Q632,475 652,455 Q672,475 672,520 M652,440 L652,525" fill="none" stroke="{rim}" stroke-width="4" stroke-linecap="round"/>'
        )
    elif cfg["prop"] == "gada":
        prop_svg = (
            f'<line x1="646" y1="785" x2="660" y2="1050" stroke="{sash}" stroke-width="7" stroke-linecap="round"/>'
            f'<ellipse cx="662" cy="1075" rx="22" ry="30" fill="#B88E2E" stroke="{rim}" stroke-width="1.5"/>'
        )
    elif cfg["prop"] == "chakra":
        prop_svg = (
            f'<g transform="translate(652, 742)">'
            f'<circle r="24" fill="none" stroke="{rim}" stroke-width="3" stroke-dasharray="6 4"/>'
            f'<circle r="7" fill="{sash}"/>'
            f'</g>'
        )

    return f"""
    <g id="deity-body" filter="url(#rimGlow)">
      <!-- Grounded legs & feet (y=1468) -->
      <path d="M465,860 L615,860 L642,1452 L572,1468 L542,1115 L512,1468 L438,1452 Z" fill="{dhoti}" stroke="{rim}" stroke-opacity="0.40" stroke-width="1.4"/>
      <path d="M540,860 L578,1135 L542,1462 L516,1135 Z" fill="{dhoti_f}" opacity="0.65"/>
      <ellipse cx="476" cy="1468" rx="34" ry="11" fill="{skin_sh}"/>
      <ellipse cx="604" cy="1468" rx="34" ry="11" fill="{skin_sh}"/>

      <!-- Sculpted V-tapered torso with two-tone vertical shading -->
      <path d="M428,595 Q540,572 652,595 L615,865 L465,865 Z" fill="{skin}" stroke="{rim}" stroke-opacity="0.48" stroke-width="1.5"/>
      <path d="M540,582 Q598,585 652,595 L615,865 L540,865 Z" fill="{skin_sh}" opacity="0.38"/>

      <!-- Beaded mala & armlets -->
      <path d="M492,602 Q540,695 588,602" fill="none" stroke="{sash}" stroke-width="5" stroke-dasharray="2 6" stroke-linecap="round"/>
      <path id="sash-cloth" d="M435,605 Q512,732 622,835 Q648,940 612,1085" fill="none" stroke="{sash}" stroke-opacity="0.72" stroke-width="15" stroke-linecap="round"/>

      <!-- Low asymmetric elbows + articulated mudra hands -->
      <path d="M432,606 Q400,715 442,796 Q472,828 508,798" fill="none" stroke="{skin}" stroke-width="28" stroke-linecap="round"/>
      <path d="M648,606 Q680,708 644,782 Q620,810 590,782" fill="none" stroke="{skin}" stroke-width="28" stroke-linecap="round"/>
      <!-- Distinct mudra palms -->
      <ellipse cx="512" cy="796" rx="13" ry="16" fill="{skin}" stroke="{rim}" stroke-width="1.1"/>
      <ellipse cx="586" cy="782" rx="13" ry="16" fill="{skin}" stroke="{rim}" stroke-width="1.1"/>

      <!-- Defined neck & slender oval-tapered face -->
      <rect x="520" y="544" width="40" height="56" rx="14" fill="{skin_sh}"/>
      <path d="M492,462 Q540,434 588,462 Q592,526 540,560 Q488,526 492,462 Z" fill="{skin}" stroke="{rim}" stroke-opacity="0.52" stroke-width="1.4"/>
      <path d="M540,446 Q572,450 588,462 Q592,526 540,560 Z" fill="{skin_sh}" opacity="0.32"/>

      <!-- Kundal earrings -->
      <circle cx="489" cy="508" r="6" fill="none" stroke="{sash}" stroke-width="2.2"/>
      <circle cx="591" cy="508" r="6" fill="none" stroke="{sash}" stroke-width="2.2"/>

      <!-- Narrow half-lidded almond eyes (white sclera + dark iris) -->
      <path d="M506,496 Q519,491 531,497 Q519,503 506,496 Z" fill="#F7F4EC"/>
      <circle cx="519" cy="496" r="3.4" fill="#111622"/>
      <path d="M505,496 Q519,489 532,496" fill="none" stroke="#0C101A" stroke-width="2.2"/>

      <path d="M549,497 Q561,491 574,496 Q561,503 549,497 Z" fill="#F7F4EC"/>
      <circle cx="561" cy="496" r="3.4" fill="#111622"/>
      <path d="M548,496 Q561,489 575,496" fill="none" stroke="#0C101A" stroke-width="2.2"/>

      <!-- Subtle brows, nose, calm lips -->
      <path d="M504,487 Q519,482 532,487 M548,487 Q561,482 576,487" fill="none" stroke="#111622" stroke-width="2.4" stroke-linecap="round"/>
      <path d="M540,498 L538,518 L543,520" fill="none" stroke="{skin_sh}" stroke-width="1.6" stroke-linecap="round"/>
      <path d="M530,534 Q540,538 550,534" fill="none" stroke="#8C5858" stroke-width="2" stroke-linecap="round"/>

      {tilak_svg}
      {crown_svg}
      {prop_svg}
    </g>
    """


def build_widgets_svg() -> str:
    """Return reusable motion-graphic widgets: MedallionWheel, ManuscriptCard, LotusPedestal, ScaleReveal."""
    return """
    <!-- 1. LotusPedestal -->
    <g id="widget-lotus" opacity="0">
      <ellipse cx="540" cy="1482" rx="340" ry="42" fill="none" stroke="#E8C76A" stroke-opacity="0.25" stroke-width="1.5"/>
      <ellipse cx="540" cy="1482" rx="260" ry="28" fill="none" stroke="#F2DFB2" stroke-opacity="0.35" stroke-width="1.5"/>
      <path d="M430,1475 Q485,1430 540,1465 Q595,1430 650,1475 Q540,1495 430,1475 Z" fill="#C97B84" stroke="#F2DFB2" stroke-width="1.2" opacity="0.85"/>
      <path d="M475,1472 Q540,1418 605,1472 Q540,1488 475,1472 Z" fill="#DF9AA2" stroke="#F2DFB2" stroke-width="1.2" opacity="0.9"/>
    </g>

    <!-- 2. MedallionWheel (3 orbital badges for 3 Naam / 3 Mantras) -->
    <g id="widget-medallion" transform="translate(540, 820)" opacity="0">
      <circle r="245" fill="none" stroke="#E8C76A" stroke-width="1.5" stroke-opacity="0.35" stroke-dasharray="10 10"/>
      <circle r="110" fill="#131928" stroke="#E8C76A" stroke-width="2" stroke-opacity="0.75"/>
      <polygon points="0,-70 18,-18 70,0 18,18 0,70 -18,18 -70,0 -18,-18" fill="#E8C76A" opacity="0.8"/>
      <g id="badge-1" transform="translate(0, -245)">
        <circle r="44" fill="#182032" stroke="#E8C76A" stroke-width="2.5"/>
        <text x="0" y="10" text-anchor="middle" fill="#F7F4EC" font-size="30" font-family="Cinzel, serif">1</text>
      </g>
      <g id="badge-2" transform="translate(212, 122)">
        <circle r="44" fill="#182032" stroke="#E8C76A" stroke-width="2.5"/>
        <text x="0" y="10" text-anchor="middle" fill="#F7F4EC" font-size="30" font-family="Cinzel, serif">2</text>
      </g>
      <g id="badge-3" transform="translate(-212, 122)">
        <circle r="44" fill="#182032" stroke="#E8C76A" stroke-width="2.5"/>
        <text x="0" y="10" text-anchor="middle" fill="#F7F4EC" font-size="30" font-family="Cinzel, serif">3</text>
      </g>
    </g>

    <!-- 3. ManuscriptCard -->
    <g id="widget-manuscript" transform="translate(140, 820)" opacity="0">
      <rect x="0" y="0" width="800" height="220" rx="16" fill="#2A2118" stroke="#D4AF37" stroke-width="2" opacity="0.92"/>
      <rect x="18" y="18" width="764" height="184" rx="10" fill="none" stroke="#E8C76A" stroke-width="1" stroke-opacity="0.45"/>
      <line x1="80" y1="78" x2="720" y2="78" stroke="#F2DFB2" stroke-width="2" stroke-opacity="0.35"/>
      <line x1="80" y1="118" x2="660" y2="118" stroke="#F2DFB2" stroke-width="2" stroke-opacity="0.28"/>
      <line x1="80" y1="158" x2="540" y2="158" stroke="#F2DFB2" stroke-width="2" stroke-opacity="0.22"/>
      <!-- Flickering diya -->
      <path d="M715,180 Q735,198 755,180 Z" fill="#B86B43"/>
      <ellipse id="diya-flame" cx="735" cy="166" rx="7" ry="14" fill="#FFD21F" opacity="0.9"/>
    </g>

    <!-- 4. ScaleReveal -->
    <g id="widget-scale" opacity="0">
      <path d="M180,1470 Q210,1365 240,1470 Z" fill="#07090F"/>
      <circle cx="210" cy="1348" r="16" fill="#07090F"/>
    </g>
    """
