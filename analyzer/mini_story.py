"""Real-time 25-40s 'Mini Story' Viral Mode generator (Gemini AI + rich offline fallback)."""

from __future__ import annotations

import datetime
import json
import os
import random
from typing import Any

from analyzer.psychology_engine import (
    PSYCHOLOGY_RULES_BLOCK,
    pick_multiple_triggers,
    pick_opening_angle,
    pick_psychology_trigger,
    score_human_psychology,
)
from analyzer.storyboard_100k import build_100k_storyboard, score_viral_hook
from analyzer.story_styles import STORY_STYLES
from analyzer.three_mantras import DEITY_OPTIONS, _respect

_RNG = random.SystemRandom()

_MINI_STORY_BANK: list[dict[str, str]] = [
    {
        "deity": "Krishna",
        "style": "🔥 Cold-Open Action Scene (100K)",
        "title": "Jab Arjun Ne Dhanush Neeche Rakh Diya",
        "hinglish_script": (
            "Arjun ne dhanush neeche rakh diya tha… aur Shri Krishna bas muskuraye.\n\n"
            "Sabse bada yoddha jung ke beech haar maan chuka tha. Haath kaamp rahe the, aankhon mein aansu the.\n\n"
            "Tab Shri Krishna ne kaha: 'Tum natija dekh kar dar rahe ho — par karm tumhara hai, parinaam mera.'\n\n"
            "Yaad rakhna, jab tumhara hausla toote, toh baagdor unke haath mein de dena.\n\n"
            "Save karo aur us dost ko bhejo jo aaj haar maanne wala hai. Comment: Radhe Radhe."
        ),
        "tts_script_hindi": (
            "[dramatic, firm] अर्जुन ने धनुष नीचे रख दिया था... और श्री कृष्ण बस मुस्कुराए।\n\n"
            "[calm, steady] सबसे बड़ा योद्धा जंग के बीच हार मान चुका था... हाथ काँप रहे थे, आँखों में आँसू थे।\n\n"
            "[warm, reverent] तब श्री कृष्ण ने कहा — तुम नतीजा देखकर डर रहे हो, पर कर्म तुम्हारा है... परिणाम मेरा।\n\n"
            "[firm, powerful] याद रखना, जब तुम्हारा हौसला टूटे, तो बागडोर उनके हाथ में दे देना।\n\n"
            "[warm, reverent] सेव करो... और उस दोस्त को भेजो जो आज हार मानने वाला है। कमेंट में लिखो, राधे राधे।"
        ),
    },
    {
        "deity": "Shiva",
        "style": "🔥 Reversed Ending / Flash-Forward (100K)",
        "title": "Mahadev Ne Zeher Kyun Piya?",
        "hinglish_script": (
            "Amrit se pehle… samudra se zeher kyun nikla?\n\n"
            "Devta aur asur sirf amrit chahte the. Par sabse pehle Halahal nikla — itna bhayankar ki saari srishti jalne lagi.\n\n"
            "Sab peeche hat gaye. Sirf Mahadev aage badhe aur bina soche woh vish gale mein rok liya.\n\n"
            "Zindagi mein bhi sabse meethi jeet se pehle kadwa waqt aata hai. Himmat mat haaro.\n\n"
            "Save karo aur bhejo jise aaj sahara chahiye. Comment: Har Har Mahadev."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] अमृत से पहले... समुद्र से ज़हर क्यों निकला?\n\n"
            "[calm, steady] देवता और असुर सिर्फ़ अमृत चाहते थे... पर सबसे पहले हलाहल निकला, जिससे सारी सृष्टि जलने लगी।\n\n"
            "[firm, powerful] सब पीछे हट गए। सिर्फ़ महादेव आगे बढ़े... और बिना सोचे वो विष गले में रोक लिया।\n\n"
            "[warm, reverent] ज़िंदगी में भी मीठी जीत से पहले कड़वा वक़्त आता है। हिम्मत मत हारो।\n\n"
            "[warm, reverent] सेव करो... और उसे भेजो जिसे आज सहारा चाहिए। कमेंट में लिखो, हर हर महादेव।"
        ),
    },
    {
        "deity": "Hanuman",
        "style": "🔥 Modern Life → Puranic Parallel (100K)",
        "title": "Jab Tum Khud Ko Kamzor Samjho",
        "hinglish_script": (
            "Ek rejection ya taane ke baad lagta hai tum kisi kaam ke nahi ho?\n\n"
            "Samundar ke kinaare Hanuman Ji bhi bhool gaye the ki woh ud sakte hain.\n\n"
            "Jambavan ne unhe koi nayi shakti nahi di — bas purani taqat yaad dilayi. Aur ek hi chhalang mein unhone samundar paar kar liya.\n\n"
            "Tum kamzor nahi ho, bas tumhe abhi apni asli taqat yaad nahi aayi hai.\n\n"
            "Save karo aur apne best friend ko bhejo. Comment: Jai Bajrangbali."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] एक रिजेक्शन या ताने के बाद लगता है तुम किसी काम के नहीं हो?\n\n"
            "[calm, steady] समुद्र के किनारे हनुमान जी भी भूल गए थे कि वो उड़ सकते हैं।\n\n"
            "[firm, powerful] जाम्बवंत ने उन्हें कोई नई शक्ति नहीं दी — बस पुरानी ताक़त याद दिलाई। और एक ही छलांग में उन्होंने समुद्र पार कर लिया।\n\n"
            "[warm, reverent] तुम कमज़ोर नहीं हो... बस अपनी असली ताक़त भूल गए हो।\n\n"
            "[warm, reverent] सेव करो और अपने बेस्ट फ़्रेंड को भेजो। कमेंट में लिखो, जय बजरंगबली।"
        ),
    },
    {
        "deity": "Ganesha",
        "style": "🔥 One Mistake Warning Hook (100K)",
        "title": "Asli Jeet Shor Se Nahi Hoti",
        "hinglish_script": (
            "Duniya ko jeetne ki race mein yeh ek galti mat karna.\n\n"
            "Jab poore sansaar ki parikrama ki shart lagi, toh sab tezi se bhaag pade.\n\n"
            "Sirf Ganpati Ji shaant khade rahe — aur unhone apne maa-baap ke chaaron taraf ghoom liya.\n\n"
            "Isiliye sabse pehle unhi ki pooja hoti hai. Sahi soch hamesha tez bhaagne se jeetti hai.\n\n"
            "Save karo aur apne parivar ko bhejo. Comment: Ganpati Bappa Morya."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] दुनिया को जीतने की रेस में ये एक ग़लती मत करना।\n\n"
            "[calm, steady] जब पूरे संसार की परिक्रमा की शर्त लगी, तो सब तेज़ी से भाग पड़े।\n\n"
            "[warm, reverent] सिर्फ़ गणपति जी शांत खड़े रहे — और अपने माँ-बाप के चारों तरफ़ घूम लिया।\n\n"
            "[firm, powerful] इसीलिए सबसे पहले उन्हीं की पूजा होती है। सही सोच हमेशा तेज़ भागने से जीतती है।\n\n"
            "[warm, reverent] सेव करो और अपने परिवार को भेजो। कमेंट में लिखो, गणपति बप्पा मोरया।"
        ),
    },
]

_CHANTS: dict[str, str] = {
    "Shiva": "Har Har Mahadev",
    "Krishna": "Radhe Radhe",
    "Hanuman": "Jai Bajrangbali",
    "Rama": "Jai Shri Ram",
    "Ganesha": "Ganpati Bappa Morya",
    "Durga": "Jai Mata Di",
    "Kali": "Jai Maa Kali",
    "Parvati": "Jai Maa Parvati",
    "Vishnu": "Jai Shri Hari",
    "Narasimha": "Jai Narasimha Dev",
    "Lakshmi": "Jai Maa Lakshmi",
    "Saraswati": "Jai Maa Saraswati",
    "Surya": "Jai Surya Dev",
    "Shani": "Jai Shani Dev",
    "Kartikeya": "Om Saravanabhava",
    "Radha": "Radhe Radhe",
    "Sita": "Jai Maa Sita",
    "Dhanvantari": "Om Dhanvantaraye Namah",
    "Kuber": "Om Kuberaya Namah",
    "Gayatri": "Jai Maa Gayatri",
}


def generate_mini_story_package(
    deity: str = "Auto-Rotate (All Gods)",
    style_choice: str = "Auto-Rotate (No Repeat)",
    duration_sec: int = 30,
    seen_titles: set[str] | None = None,
    used_styles: list[str] | None = None,
    custom_idea: str = "",
) -> dict[str, str]:
    """Offline fallback Mini Story package (25-40s) with 100K Viral Storyboard."""
    dur = max(25, min(40, int(duration_sec)))
    seen = {t.lower() for t in (seen_titles or set())}
    pool = _MINI_STORY_BANK
    if deity and deity != "Auto-Rotate (All Gods)":
        d_pool = [x for x in pool if x["deity"] == deity]
        if d_pool:
            pool = d_pool
    fresh = [x for x in pool if x["title"].lower() not in seen]
    chosen = _RNG.choice(fresh if fresh else pool)
    sb = build_100k_storyboard(chosen["title"], chosen["hinglish_script"], chosen["style"], float(dur))
    return {
        "deity": chosen["deity"],
        "style": chosen["style"],
        "title": chosen["title"],
        "duration_sec": str(dur),
        "hinglish_script": chosen["hinglish_script"],
        "tts_script_hindi": chosen["tts_script_hindi"],
        "beat_plan": sb,
        "source": "local_bank",
    }


def generate_mini_story_gemini(
    api_key: str,
    deity: str = "Auto-Rotate (All Gods)",
    style_choice: str = "Auto-Rotate (No Repeat)",
    duration_sec: int = 30,
    seen_titles: set[str] | None = None,
    used_styles: list[str] | None = None,
    custom_idea: str = "",
    model_name: str = "gemini-2.5-flash",
) -> dict[str, str] | None:
    """Real-time unlimited Gemini Mini Story (25-40s) engineered for 100K+ retention."""
    key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not key:
        return None
    dur = max(25, min(40, int(duration_sec)))
    all_gods = [d for d in DEITY_OPTIONS if d != "Auto-Rotate (All Gods)"]
    god = deity if (deity and deity != "Auto-Rotate (All Gods)") else _RNG.choice(all_gods)
    god_en, god_hi = _respect(god)
    chant = _CHANTS.get(god, "Har Har Mahadev")

    used_s = set(used_styles or [])
    if style_choice and style_choice != "Auto-Rotate (No Repeat)":
        chosen_style = next((s for s in STORY_STYLES if s["name"] == style_choice), STORY_STYLES[0])
    else:
        fresh_styles = [s for s in STORY_STYLES if s["id"] not in used_s and s["name"] not in used_s]
        chosen_style = _RNG.choice(fresh_styles if fresh_styles else STORY_STYLES)

    avoid = ", ".join(list(seen_titles or set())[-40:]) or "None yet"
    day_ctx = datetime.datetime.now().strftime("%A, %B %d, %Y")
    nonce = _RNG.randint(100000, 999999)
    nerves = pick_multiple_triggers(3)
    angles = [pick_opening_angle() for _ in range(3)]
    idea_line = (
        f"User Idea / Theme: {custom_idea.strip()}"
        if custom_idea.strip()
        else "Pick 3 genuinely DIFFERENT, surprising, rarely-told Puranic episodes, sages, minor characters, or forgotten dialogues — NOT mainstream top-5 stories."
    )

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=key)
        prompt = (
            f"Write 3 completely different, original, psychologically gripping {dur}s Instagram Reel MINI STORIES "
            f"for @puranic._tales centered on {god_en} ({god_hi}).\n"
            f"Context: {day_ctx} | Seed #{nonce}\n"
            f"Style: {chosen_style['name']} — {chosen_style['hook_rule']} (Tone: {chosen_style['tone']})\n"
            f"Candidate 1 Nerve: {nerves[0]['name']} — {nerves[0]['feeling']} | Opening: {angles[0]}\n"
            f"Candidate 2 Nerve: {nerves[1]['name']} — {nerves[1]['feeling']} | Opening: {angles[1]}\n"
            f"Candidate 3 Nerve: {nerves[2]['name']} — {nerves[2]['feeling']} | Opening: {angles[2]}\n"
            f"{PSYCHOLOGY_RULES_BLOCK}\n"
            f"{idea_line}\n"
            f"NEVER repeat these already-done stories or similar plots: {avoid}\n"
            "Strict Quality Rules (for ALL 3 candidates):\n"
            "- ALWAYS address the deity with deep devotional respect.\n"
            "- Natural, grammatically complete spoken Hindi & Roman Hinglish (no clipped sentences missing 'hai'/'jaati hai').\n"
            "- Line 1 MUST hook in <= 2.0s (under 12 words, ZERO slow intro).\n"
            "- 60-90 words total for high completion (>90% rewatch rate).\n"
            "- Spell '@puranic._tales' as 'puranic tales' in spoken text.\n"
            f"- End each with a specific DM-share trigger or lingering mirror question + 'Comment: {chant}.'\n"
            "Return STRICT JSON with key 'candidates': a list of 3 objects, each having keys: "
            "nerve (string), title (4-7 words), hinglish_script (no bracket tags), "
            "tts_script_hindi (Devanagari Hindi with [urgent, intriguing], [calm, steady], [firm, powerful], [warm, reverent] tags and '...' pauses)."
        )
        candidates = [model_name]
        for fb in ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"):
            if fb not in candidates:
                candidates.append(fb)

        resp = None
        for m in candidates:
            try:
                resp = client.models.generate_content(
                    model=m,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=1.05,
                        top_p=0.95,
                        response_mime_type="application/json",
                    ),
                )
                if resp and (resp.text or "").strip():
                    break
            except Exception:
                resp = None
                continue

        if resp is None:
            return None

        raw = (resp.text or "").strip().strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
        parsed = json.loads(raw)

        items: list[dict[str, Any]] = []
        if isinstance(parsed, dict) and isinstance(parsed.get("candidates"), list):
            items = [x for x in parsed["candidates"] if isinstance(x, dict)]
        elif isinstance(parsed, dict) and parsed.get("hinglish_script"):
            items = [parsed]

        scored_items: list[tuple[int, dict[str, Any], dict[str, object]]] = []
        for idx, item in enumerate(items):
            sc_text = str(item.get("hinglish_script") or "").strip()
            tts_text = str(item.get("tts_script_hindi") or "").strip()
            if not sc_text or not tts_text:
                continue
            ps = score_human_psychology(sc_text, chosen_style["name"])
            hs = score_viral_hook(sc_text, chosen_style["name"])
            combined = int(round(int(ps["score"]) * 0.65 + int(hs["score"]) * 0.35))
            if not item.get("nerve"):
                item["nerve"] = nerves[idx % len(nerves)]["name"]
            scored_items.append((combined, item, ps))

        if not scored_items:
            return None

        scored_items.sort(key=lambda tup: tup[0], reverse=True)
        all_options: list[dict[str, str]] = []
        for combined_sc, itm, ps_res in scored_items:
            t_str = str(itm.get("title") or f"{god_en} Story").strip()
            s_str = str(itm["hinglish_script"]).strip()
            all_options.append({
                "deity": god,
                "style": chosen_style["name"],
                "psych_trigger": str(itm.get("nerve") or nerves[0]["name"]),
                "psych_score": str(combined_sc),
                "psych_tier": str(ps_res["tier"]),
                "psych_reason": str(ps_res["best_reason"]),
                "candidates_evaluated": str(len(scored_items)),
                "title": t_str,
                "duration_sec": str(dur),
                "hinglish_script": s_str,
                "tts_script_hindi": str(itm["tts_script_hindi"]).strip(),
                "beat_plan": build_100k_storyboard(t_str, s_str, chosen_style["name"], float(dur)),
                "source": "gemini_ai",
            })
        winner = dict(all_options[0])
        winner["all_options"] = all_options  # type: ignore[assignment]
        return winner
    except Exception:
        return None
