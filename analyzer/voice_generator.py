"""Free offline-friendly edge-tts voiceover generator with energetic storytelling presets."""

from __future__ import annotations

import asyncio
import re
import edge_tts

VOICE_PRESETS: dict[str, dict[str, str]] = {
    "🔥 Puranic Narrator (Energetic & Clear)": {
        "voice": "hi-IN-MadhurNeural",
        "rate": "+8%",
        "pitch": "-4Hz",
        "volume": "+15%",
    },
    "⚡ Hook Punch (Fast & Intense)": {
        "voice": "hi-IN-MadhurNeural",
        "rate": "+14%",
        "pitch": "-3Hz",
        "volume": "+18%",
    },
    "🕉️ Calm Devotional Story": {
        "voice": "hi-IN-MadhurNeural",
        "rate": "+2%",
        "pitch": "-6Hz",
        "volume": "+12%",
    },
    "✨ Swara (Expressive Female Hindi)": {
        "voice": "hi-IN-SwaraNeural",
        "rate": "+6%",
        "pitch": "-1Hz",
        "volume": "+15%",
    },
}


def format_for_dramatic_tts(text: str) -> str:
    """Clean and pace Hinglish/Hindi narration for natural dramatic edge-tts delivery."""
    if not text:
        return ""
    cleaned = re.sub(r"[ \t]+", " ", text)
    cleaned = re.sub(r"\n{2,}", "\n", cleaned)
    cleaned = cleaned.replace("..", "... ").replace("—", "... ")
    lines: list[str] = []
    for raw_line in cleaned.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line[-1] not in ".!?":
            line += "."
        lines.append(line)
    return " ".join(lines).strip()


async def _synthesize_async(
    text: str,
    voice: str,
    rate: str,
    pitch: str,
    volume: str,
) -> bytes:
    communicate = edge_tts.Communicate(
        text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        volume=volume,
    )
    chunks: list[bytes] = []
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio":
            chunks.append(chunk["data"])
    return b"".join(chunks)


def generate_voiceover_mp3(
    text: str,
    voice: str = "hi-IN-MadhurNeural",
    rate: str = "+8%",
    pitch: str = "-4Hz",
    volume: str = "+15%",
) -> bytes:
    """Generate MP3 audio bytes from Hinglish/Hindi narration using edge-tts."""
    paced_text = format_for_dramatic_tts(text)
    if not paced_text:
        return b""
    return asyncio.run(_synthesize_async(paced_text, voice, rate, pitch, volume))
