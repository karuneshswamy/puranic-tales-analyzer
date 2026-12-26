"""Instagram Reels AI SEO Optimizer with SQLite ai_cache, Gemini + local fallback, and SEO scoring."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Any

CACHE_DB = Path(__file__).resolve().parent.parent / "data" / "ai_cache.db"


def _init_cache_db() -> sqlite3.Connection:
    CACHE_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CACHE_DB))
    conn.execute(
        "CREATE TABLE IF NOT EXISTS ai_cache (cache_key TEXT PRIMARY KEY, payload TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
    )
    conn.commit()
    return conn


def analyze_channel_patterns(reels: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Summarize top-performing pillar and engagement averages from synced Reels."""
    if not reels:
        return {"top_pillar": "Puranic Wisdom", "avg_likes": 0, "avg_comments": 0, "count": 0}
    pillar_counts: dict[str, int] = {}
    tot_likes, tot_comments = 0, 0
    for r in reels:
        pil = r.get("_pillar") or "Puranic Wisdom"
        pillar_counts[pil] = pillar_counts.get(pil, 0) + 1
        tot_likes += int(r.get("like_count", 0))
        tot_comments += int(r.get("comments_count", 0))
    top_pil = max(pillar_counts.items(), key=lambda x: x[1])[0]
    n = len(reels)
    return {
        "top_pillar": top_pil,
        "avg_likes": round(tot_likes / n, 1),
        "avg_comments": round(tot_comments / n, 1),
        "count": n,
    }


def compute_seo_score(
    title: str,
    description: str,
    tags: list[str],
    hashtags: list[str],
) -> tuple[int, dict[str, int]]:
    """Score recommendedTitle, description, tags, and hashtags out of 100."""
    first_line = (description or "").splitlines()[0].strip() if description else ""
    s_hook = 30 if 10 <= len(first_line) <= 100 else 10
    s_cta = 25 if any(w in (description or "").lower() for w in ("save", "share", "dm", "bhejo")) else 5
    s_brand = 15 if "puranic tales" in (description or "").lower() else 0
    s_tags = 15 if 8 <= len(tags) <= 12 else (8 if tags else 0)
    s_hash = 15 if 10 <= len(hashtags) <= 16 else (8 if hashtags else 0)
    total = min(100, s_hook + s_cta + s_brand + s_tags + s_hash)
    return total, {"hook": s_hook, "cta": s_cta, "brand": s_brand, "tags": s_tags, "hashtags": s_hash}


def build_local_metadata_optimization(
    topic: str,
    current_title: str,
    current_description: str,
    pillar: str,
    channel_ctx: dict[str, Any],
) -> dict[str, Any]:
    """Deterministic local fallback matching the exact Gemini JSON schema."""
    hook = (current_title or topic or "Kya aap jaante hain is Pauranik katha ka asal sach?").strip()[:95]
    hashtags = [
        "#puranictales", "#indianmythology", "#sanatandharma", "#mythologyreels",
        "#reelsindia", "#hindumythology", "#hindishorts", "#spiritualindia",
        "#purankatha", "#devotionalreels", "#bhakti", "#ancientindia",
    ]
    tags = [
        "puranic tales", "indian mythology", "hindu mythology", "sanatan dharma",
        "mythology reels", "hindi storytelling", "bhakti shorts", "ancient wisdom",
        "puran katha", pillar.lower(),
    ]
    desc = (
        f"{hook}\n\n"
        "Ise Save karein aur kisi apne ko DM mein Share karein.\n"
        "Roz aisi hi ansuni Puranic Tales ke liye @puranic._tales ko follow karein.\n\n"
        + " ".join(hashtags)
    )
    return {
        "recommendedTitle": hook,
        "description": desc,
        "hashtags": hashtags,
        "tags": tags[:10],
        "titleVariants": [
            {"title": hook, "curiosityScore": 88},
            {"title": f"{pillar}: {hook[:60]}", "curiosityScore": 82},
            {"title": f"Asal Sach — {hook[:60]}", "curiosityScore": 85},
        ],
        "coverConcepts": [
            "1:1 safe-zone: Rim-lit deity silhouette center-frame + 3-word #F5D061 hook in upper-safe band (y=260–420px)",
            "1:1 safe-zone: Close-up expressive eyes + glowing sacred-geometry halo behind crown",
        ],
        "pacingNotes": {
            "hook": "0–3s: Frame 1 direct deity/conflict reveal, 2–3 word single-line hook.",
            "story": "3s–payoff: Micro-shift every 1.5–2.5s; Saveable Payoff Card at 72–90%.",
            "ending": "Final 2.5s: Visual-only Comment + DM-Share CTA above watermark.",
        },
        "source": "local_fallback",
    }


def optimize_short_metadata(
    topic: str,
    current_title: str,
    current_description: str,
    pillar: str,
    reels: list[dict[str, Any]] | None = None,
    api_key: str = "",
    model_name: str = "gemini-2.5-flash",
    bypass_cache: bool = False,
) -> dict[str, Any]:
    """Run SQLite cache check -> Channel Pattern Context -> Gemini/Local SEO -> compute_seo_score."""
    key_payload = json.dumps(
        {
            "platform": "instagram",
            "topic": topic,
            "currentTitle": current_title,
            "currentDescription": current_description,
            "pillar": pillar,
            "model": model_name,
        },
        sort_keys=True,
    )
    cache_key = hashlib.sha256(key_payload.encode("utf-8")).hexdigest()

    conn = _init_cache_db()
    try:
        if not bypass_cache:
            row = conn.execute("SELECT payload FROM ai_cache WHERE cache_key = ?", (cache_key,)).fetchone()
            if row:
                cached_res = json.loads(row[0])
                cached_res["cached"] = True
                return cached_res

        ctx = analyze_channel_patterns(reels)
        result: dict[str, Any] | None = None
        if api_key.strip():
            try:
                from google import genai
                client = genai.Client(api_key=api_key.strip())
                prompt = (
                    f"You are @puranic._tales Instagram Reels growth strategist. Channel context: {json.dumps(ctx)}.\n"
                    f"Topic: {topic}\nCurrent Title: {current_title}\nCurrent Caption: {current_description}\nPillar: {pillar}\n"
                    "Return STRICT JSON with keys: recommendedTitle, description (first-line hook <100 chars, includes 'Puranic Tales', Save & DM-Share triggers, ends with 10-16 hashtags), "
                    "hashtags (list of 10-16), tags (list of 8-12 lowercase), titleVariants (3 objects with title and curiosityScore 0-100), "
                    "coverConcepts (2 strings for 1:1 profile-grid safe zone), pacingNotes (object with hook, story, ending)."
                )
                resp = client.models.generate_content(model=model_name, contents=prompt)
                raw = re.sub(r"^```json\s*|\s*```$", "", (resp.text or "").strip())
                result = json.loads(raw)
                result["source"] = f"gemini ({model_name})"
            except Exception:
                result = None

        if result is None:
            result = build_local_metadata_optimization(topic, current_title, current_description, pillar, ctx)

        score, breakdown = compute_seo_score(
            result.get("recommendedTitle", ""),
            result.get("description", ""),
            result.get("tags", []),
            result.get("hashtags", []),
        )
        result["seoScore"] = score
        result["seoBreakdown"] = breakdown
        result["cached"] = False

        conn.execute(
            "INSERT OR REPLACE INTO ai_cache (cache_key, payload) VALUES (?, ?)",
            (cache_key, json.dumps(result)),
        )
        conn.commit()
        return result
    finally:
        conn.close()
