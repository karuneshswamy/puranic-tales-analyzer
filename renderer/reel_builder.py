"""100% local HTML/SVG + Playwright + FFmpeg Reel Renderer."""

from __future__ import annotations

import asyncio
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

from renderer.assets import auto_select_palette, detect_deity_key, load_deity_assets


TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "reel_template.html"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output" / "reels"


def check_render_dependencies() -> tuple[bool, str]:
    """Verify ffmpeg and Playwright Chromium are available locally."""
    if not shutil.which("ffmpeg"):
        return False, "FFmpeg is not installed or not on PATH. Install FFmpeg to render MP4s."
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except ImportError:
        return False, "Playwright is not installed. Run: pip install playwright && playwright install chromium"
    return True, "Playwright + FFmpeg ready."


def _parse_srt_ts(ts: str) -> float:
    h, m, rest = ts.strip().split(":")
    s, ms = rest.replace(".", ",").split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def parse_srt_cues(srt_text: str) -> list[dict]:
    """Parse standard SRT text into [{start, end, text}, ...]."""
    cues: list[dict] = []
    for block in re.split(r"\r?\n\r?\n", (srt_text or "").strip()):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        s_str, e_str = lines[1].split("-->", 1)
        cues.append({
            "start": _parse_srt_ts(s_str),
            "end": _parse_srt_ts(e_str),
            "text": " ".join(lines[2:]),
        })
    return cues


def get_audio_duration(audio_path: str) -> float:
    """Get exact MP3/WAV duration via ffprobe."""
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    try:
        return max(1.0, float(res.stdout.strip()))
    except Exception:
        return 30.0


def ensure_chromium_installed() -> None:
    """Install Playwright Chromium if the executable is missing (first run on Streamlit Cloud)."""
    cache_dir = Path.home() / ".cache" / "ms-playwright"
    local_win = Path.home() / "AppData" / "Local" / "ms-playwright"
    has_cache = any(
        d.exists() and any(d.glob("chromium*"))
        for d in (cache_dir, local_win)
    )
    if not has_cache:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)


def _run_sync_playwright(fn: Callable[[], Any]) -> Any:
    """Run a sync_playwright function safely even when an asyncio loop is active (e.g. Streamlit)."""
    try:
        asyncio.get_running_loop()
        in_loop = True
    except RuntimeError:
        in_loop = False
    if not in_loop:
        return fn()
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
        return ex.submit(fn).result()


def build_scene_plan(
    script_text: str,
    srt_cues: list[dict],
    duration: float,
    deity_assets: dict[str, str] | None = None,
) -> tuple[str, list[dict]]:
    """Build 3-5s alternating scene plan using the 8 locked PNG-layer & cutaway layouts."""
    deity_key = detect_deity_key(script_text)
    is_mantra = bool(re.search(r"\b(naam|mantra|namah|shlok|jaap|teen naam|3 naam|bolna|sone se pehle|subah)\b", script_text or "", re.I))
    assets = deity_assets or {}

    if is_mantra:
        seq = [
            ("hero_lotus", "hero", 0),
            ("medallion_wheel", "hero", 1),
            ("closeup_dramatic", "closeup", 0),
            ("medallion_wheel", "hero", 2),
            ("book_manuscript_reveal", "hero", 0),
            ("medallion_wheel", "hero", 3),
            ("sacred_geo_meditation", "meditate", 0),
            ("constellation_lineart", "hero", 0),
            ("hero_lotus", "hero", 0),
        ]
    else:
        seq = [
            ("hero_lotus", "hero", 0),
            ("closeup_dramatic", "closeup", 0),
            ("action_duel_profile", "profile", 0),
            ("flash_silhouette_reveal", "silhouette", 0),
            ("book_manuscript_reveal", "hero", 0),
            ("sacred_geo_meditation", "meditate", 0),
            ("constellation_lineart", "hero", 0),
            ("hero_lotus", "hero", 0),
        ]

    scenes: list[dict] = []
    t = 0.0
    idx = 0
    step = 3.5 if duration > 15.0 else 2.5
    while t < duration - 0.1:
        end_t = min(duration, t + step)
        s_type, a_key, badge = seq[idx % len(seq)]
        if idx == 0:
            s_type, a_key, badge = "hero_lotus", "hero", 0
        elif end_t >= duration - 0.05 and idx > 0:
            s_type, a_key, badge = "hero_lotus", "hero", 0

        mid_t = (t + end_t) / 2.0
        cue_txt = ""
        for c in srt_cues:
            if c["start"] <= mid_t <= c["end"]:
                cue_txt = c["text"]
                break
        if not cue_txt and srt_cues:
            cue_txt = srt_cues[min(idx, len(srt_cues) - 1)]["text"]

        asset_label = a_key if a_key in assets else ("hero" if "hero" in assets else "emblem")
        scenes.append({
            "start": round(t, 3),
            "end": round(end_t, 3),
            "scene_type": s_type,
            "asset_key": a_key,
            "asset_label": asset_label,
            "active_badge": badge,
            "book_text": cue_txt or (script_text.splitlines()[0][:60] if script_text else ""),
            "caption_preview": cue_txt,
        })
        t = end_t
        idx += 1
    return deity_key, scenes


def render_preview_png(
    payload: dict,
    t: float = 0.5,
    width: int = 540,
    height: int = 960,
) -> bytes:
    """Render a single static PNG frame via headless Chromium."""
    ok, msg = check_render_dependencies()
    if not ok:
        raise RuntimeError(msg)

    ensure_chromium_installed()
    from playwright.sync_api import sync_playwright

    def _do() -> bytes:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
            page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=width / 1080.0)
            page.goto(TEMPLATE_PATH.as_uri(), wait_until="networkidle")
            page.evaluate("(pl) => { initScene(pl); }", payload)
            page.evaluate("(sec) => window.renderFrame(sec)", t)
            png_bytes = page.screenshot(type="png")
            browser.close()
        return png_bytes

    return _run_sync_playwright(_do)


def render_reel_mp4(
    audio_path: str,
    srt_text: str,
    output_slug: str = "puranic_reel",
    palette: str = "cosmic_navy",
    fps: int = 30,
    width: int = 1080,
    height: int = 1920,
    script_text: str = "",
    deity_assets: dict[str, str] | None = None,
    progress_cb: Callable[[float, str], None] | None = None,
) -> str:
    """Render deterministic HTML/SVG frames in Playwright and pipe to FFmpeg MP4."""
    ok, msg = check_render_dependencies()
    if not ok:
        raise RuntimeError(msg)

    from playwright.sync_api import sync_playwright

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", output_slug).strip("_") or "puranic_reel"
    out_mp4 = str(OUTPUT_DIR / f"{safe_slug}.mp4")

    duration = get_audio_duration(audio_path)
    total_frames = max(1, int(round(duration * fps)))
    cues = parse_srt_cues(srt_text)
    deity_key = detect_deity_key(script_text)
    assets = deity_assets if deity_assets is not None else load_deity_assets(deity_key)
    _, scenes = build_scene_plan(script_text, cues, duration, assets)
    payload = {
        "duration": duration,
        "palette": palette or auto_select_palette(script_text),
        "watermark": "@puranic._tales",
        "deity_assets": assets,
        "scenes": scenes,
        "srt_cues": cues,
    }

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(fps), "-i", "-",
        "-i", str(audio_path),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        out_mp4,
    ]
    ff_proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    try:
        ensure_chromium_installed()

        def _render_frames() -> None:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
                page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=width / 1080.0)
                page.goto(TEMPLATE_PATH.as_uri(), wait_until="networkidle")
                page.evaluate("(pl) => { initScene(pl); }", payload)

                for idx in range(total_frames):
                    t = idx / float(fps)
                    page.evaluate("(sec) => window.renderFrame(sec)", t)
                    png_bytes = page.screenshot(type="jpeg", quality=92)
                    assert ff_proc.stdin is not None
                    ff_proc.stdin.write(png_bytes)
                    if progress_cb and (idx % max(1, fps // 2) == 0 or idx == total_frames - 1):
                        progress_cb((idx + 1) / total_frames, f"Rendering frame {idx + 1}/{total_frames}")

                browser.close()

        _run_sync_playwright(_render_frames)
        if ff_proc.stdin:
            ff_proc.stdin.close()
        ff_proc.wait()
        if ff_proc.returncode != 0:
            raise RuntimeError(f"FFmpeg failed with exit code {ff_proc.returncode}")
    except Exception:
        ff_proc.kill()
        raise

    return out_mp4
