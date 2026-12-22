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
    """Auto-detect primary deity from script_text."""
    txt = (script_text or "").lower()
    if re.search(r"\b(shani|shanaishcharaya|shanivaar|shaniwar)\b", txt):
        return "shani"
    if re.search(r"\b(shiva|mahadev|bholenath|shankar|neelkanth|mrityunjay)\b", txt):
        return "shiva"
    if re.search(r"\b(krishna|kanha|radhe|govinda|madhav|keshav)\b", txt):
        return "krishna"
    if re.search(r"\b(ram|rama|shri ram|ayodhya|raghu)\b", txt):
        return "rama"
    if re.search(r"\b(hanuman|bajrangbali|pawanputra|anjani)\b", txt):
        return "hanuman"
    if re.search(r"\b(vishnu|narayan|hari|lakshmi)\b", txt):
        return "vishnu"
    return "shani"


def auto_select_palette(script_text: str) -> str:
    """Auto-select muted palette from script mood."""
    txt = (script_text or "").lower()
    if re.search(r"\b(yuddh|krodh|shraap|rakshas|tandav|rudra|storm)\b", txt):
        return "storm_crimson"
    if re.search(r"\b(shanti|dhairya|sthirta|dhyan|neend|man|peace)\b", txt):
        return "slate_sage"
    return "cosmic_navy"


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
