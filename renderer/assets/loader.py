"""Asset auto-loader for PNG-layer deity rigs and props."""

from __future__ import annotations

import base64
import mimetypes
import re
from pathlib import Path

ASSETS_ROOT = Path(__file__).resolve().parent
DEITIES_DIR = ASSETS_ROOT / "deities"
PROPS_DIR = ASSETS_ROOT / "props"

ROLE_NAMES = ("hero", "closeup", "meditate", "profile", "silhouette")
IMAGE_EXTS = (".png", ".webp", ".jpg", ".jpeg")


def detect_deity_key(script_text: str) -> str:
    """Auto-detect primary deity/character from script_text (Tier 1, 2, 3)."""
    txt = (script_text or "").lower()
    patterns = [
        ("shani", r"\b(shani|shanaishcharaya|shanivaar|shaniwar)\b"),
        ("shiva", r"\b(shiva|mahadev|bholenath|shankar|neelkanth|mrityunjay)\b"),
        ("krishna", r"\b(krishna|kanha|radhe|govinda|madhav|keshav)\b"),
        ("rama", r"\b(ram|rama|shri ram|ayodhya|raghu)\b"),
        ("hanuman", r"\b(hanuman|bajrangbali|pawanputra|anjani)\b"),
        ("vishnu", r"\b(vishnu|narayan|hari|lakshmi)\b"),
        ("durga", r"\b(durga|maa durga|devi|bhavani|amba|navratri)\b"),
        ("ganesh", r"\b(ganesh|ganesha|ganpati|vinayak|vighnaharta)\b"),
        ("surya", r"\b(surya|suryadev|surya dev|aditya|ravi)\b"),
        ("lakshmana", r"\b(lakshman|lakshmana)\b"),
        ("sita", r"\b(sita|maa sita|janaki)\b"),
        ("shabri", r"\b(shabri|shabari|mata shabri)\b"),
        ("jatayu", r"\b(jatayu)\b"),
        ("ravana", r"\b(ravan|ravana|lankapati)\b"),
        ("arjuna", r"\b(arjun|arjuna|parth)\b"),
        ("karna", r"\b(karna|karn|daanveer)\b"),
        ("bhishma", r"\b(bhishma|pitamah)\b"),
        ("narasimha", r"\b(narasimha|narsingh)\b"),
        ("valmiki", r"\b(valmiki)\b"),
        ("parshuram", r"\b(parshuram|parashurama)\b"),
        ("hiranyakashipu", r"\b(hiranyakashipu)\b"),
        ("prahlada", r"\b(prahlad|prahlada)\b"),
    ]
    for key, pat in patterns:
        if re.search(pat, txt):
            return key
    return "shani"


def auto_select_palette(script_text: str) -> str:
    """Auto-select muted palette from script mood or Tier 1/2/3 character default."""
    deity = detect_deity_key(script_text)
    defaults = {
        "shiva": "slate_sage",
        "shani": "slate_sage",
        "shabri": "slate_sage",
        "bhishma": "slate_sage",
        "valmiki": "slate_sage",
        "devotee_generic": "slate_sage",
        "krishna": "cosmic_navy",
        "rama": "cosmic_navy",
        "vishnu": "cosmic_navy",
        "ganesh": "cosmic_navy",
        "lakshmana": "cosmic_navy",
        "sita": "cosmic_navy",
        "arjuna": "cosmic_navy",
        "prahlada": "cosmic_navy",
        "hanuman": "storm_crimson",
        "durga": "storm_crimson",
        "surya": "storm_crimson",
        "jatayu": "storm_crimson",
        "ravana": "storm_crimson",
        "karna": "storm_crimson",
        "narasimha": "storm_crimson",
        "parshuram": "storm_crimson",
        "hiranyakashipu": "storm_crimson",
    }
    txt = (script_text or "").lower()
    if re.search(r"\b(yuddh|krodh|shraap|rakshas|tandav|rudra|storm)\b", txt):
        return "storm_crimson"
    if re.search(r"\b(shanti|dhairya|sthirta|dhyan|neend|man|peace)\b", txt):
        return "slate_sage"
    return defaults.get(deity, "cosmic_navy")


def _to_data_uri(data: bytes, filename: str) -> str:
    mime, _ = mimetypes.guess_type(filename)
    if not mime:
        mime = "image/png"
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:{mime};base64,{b64}"


def load_deity_assets(deity_key: str, uploaded_files: dict[str, bytes] | None = None) -> dict[str, str]:
    """Load deity PNG/WebP/JPG assets as data URIs, with fallback to any image in folder."""
    assets: dict[str, str] = {}
    folder = DEITIES_DIR / deity_key.lower()
    fallback_uri: str | None = None

    if folder.exists():
        for f in sorted(folder.iterdir()):
            if f.is_file() and f.suffix.lower() in IMAGE_EXTS:
                uri = _to_data_uri(f.read_bytes(), f.name)
                if fallback_uri is None:
                    fallback_uri = uri
                stem = f.stem.lower()
                for role in ROLE_NAMES:
                    if role in stem and role not in assets:
                        assets[role] = uri

    if uploaded_files:
        for fname, raw in uploaded_files.items():
            uri = _to_data_uri(raw, fname)
            if fallback_uri is None:
                fallback_uri = uri
            stem = Path(fname).stem.lower()
            matched = False
            for role in ROLE_NAMES:
                if role in stem:
                    assets[role] = uri
                    matched = True
                    break
            if not matched and "hero" not in assets:
                assets["hero"] = uri

    if fallback_uri:
        for role in ROLE_NAMES:
            assets.setdefault(role, assets.get("hero", fallback_uri))

    return assets


def save_deity_asset(deity_key: str, filename: str, raw_bytes: bytes) -> str:
    """Save an uploaded deity image permanently to renderer/assets/deities/<deity>/."""
    folder = DEITIES_DIR / deity_key.lower()
    folder.mkdir(parents=True, exist_ok=True)
    out_path = folder / Path(filename).name
    out_path.write_bytes(raw_bytes)
    return str(out_path)
