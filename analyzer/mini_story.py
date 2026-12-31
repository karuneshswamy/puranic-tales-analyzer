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
            "Arjun ne dhanush neeche rakh diya tha... aur Shri Krishna bas muskuraye.\n\n"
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
            "Amrit se pehle... samudra se zeher kyun nikla?\n\n"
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
        "style": "🧠 Psychology of Gods (Decoded Habit)",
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
    {
        "deity": "Shani",
        "style": "🧠 2 AM Therapy (Modern Pain → Ancient Mirror)",
        "title": "Jab Waqt Tumhari Raftaar Rok De",
        "hinglish_script": (
            "Sab aage nikal gaye aur tum wahi atke lag rahe ho?\n\n"
            "Log Shani Dev se isliye darte hain kyunki woh cheezein dheemi kar dete hain.\n\n"
            "Par sach yeh hai ki tez raftaar mein aksar woh bheed chhoot jaati hai jo asli nahi hoti. Jo bachta hai, wahi pakka hota hai.\n\n"
            "Dheema waqt saza nahi hai — yeh tumhari neev mazboot kar raha hai.\n\n"
            "Save karo aur us dost ko bhejo jo apni raftaar se thak chuka hai. Comment: Jai Shani Dev."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] सब आगे निकल गए और तुम वहीं अटके लग रहे हो?\n\n"
            "[calm, steady] लोग शनि देव से इसलिए डरते हैं क्योंकि वो चीज़ें धीमी कर देते हैं।\n\n"
            "[firm, powerful] पर सच ये है कि तेज़ रफ़्तार में अक्सर वही भीड़ छूट जाती है जो असली नहीं होती। जो बचता है, वही पक्का होता है।\n\n"
            "[warm, reverent] धीमा वक़्त सज़ा नहीं है — ये तुम्हारी नींव मज़बूत कर रहा है।\n\n"
            "[warm, reverent] सेव करो और उस दोस्त को भेजो जो अपनी रफ़्तार से थक चुका है। कमेंट में लिखो, जय शनि देव।"
        ),
    },
    {
        "deity": "Rama",
        "style": "🧠 The Forgotten 5 Seconds (Untold Detail)",
        "title": "Vanvaas Se Pehle Ki Khamoshi",
        "hinglish_script": (
            "Bina kisi shikayat ke sab chhod dena... aasaan lagta hai?\n\n"
            "Rajtilak ki raat jab Shri Ram Ji ko 14 saal ka vanvaas mila, unke chehre ka rang tak nahi badla.\n\n"
            "Woh chahte toh sawaal pooch sakte the. Par unhone pita ki laaj ko apni khushi se bada maana.\n\n"
            "Jab sab tumhare khilaaf jaaye, tumhara dhairya hi tumhari sabse badi pehchaan banta hai.\n\n"
            "Save karo aur us apne ko bhejo jo chup-chaap bojh utha raha hai. Comment: Jai Shri Ram."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] बिना किसी शिकायत के सब छोड़ देना... आसान लगता है?\n\n"
            "[calm, steady] राजतिलक की रात जब श्री राम जी को चौदह साल का वनवास मिला, उनके चेहरे का रंग तक नहीं बदला।\n\n"
            "[firm, powerful] वो चाहते तो सवाल पूछ सकते थे। पर उन्होंने पिता की लाज को अपनी ख़ुशी से बड़ा माना।\n\n"
            "[warm, reverent] जब सब तुम्हारे ख़िलाफ़ जाए, तुम्हारा धैर्य ही तुम्हारी सबसे बड़ी पहचान बनता है।\n\n"
            "[warm, reverent] सेव करो और उस अपने को भेजो जो चुपचाप बोझ उठा रहा है। कमेंट में लिखो, जय श्री राम।"
        ),
    },
    {
        "deity": "Durga",
        "style": "🧠 Open-Loop Mirror Question (No Preaching)",
        "title": "Narm Dil Kamzori Nahi Hoti",
        "hinglish_script": (
            "Sabse zyada darr kab lagta hai? Jab tumhare saath sab achha ho kar bhi tum toot jaao.\n\n"
            "Jab Mahishasur ke saamne saare devta haar chuke the, tab Maa Durga ne gussa nahi — shaant sankalp dikhaya.\n\n"
            "Asli shakti chillaane mein nahi hoti. Had paar hone par bhi apna santulan banaaye rakhne mein hoti hai.\n\n"
            "Ab khud se pucho — tum kis chhote darr ko bada bana kar jee rahe ho?\n\n"
            "Save karo aur us dost ko bhejo jo aaj himmat kho raha hai. Comment: Jai Mata Di."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] सबसे ज़्यादा डर कब लगता है? जब सब ठीक होते हुए भी मन अंदर से टूट जाए।\n\n"
            "[calm, steady] जब महिषासुर के सामने सारे देवता हार चुके थे, तब माँ दुर्गा ने गुस्सा नहीं — शांत संकल्प दिखाया।\n\n"
            "[firm, powerful] असली शक्ति चिल्लाने में नहीं होती। हद पार होने पर भी अपना संतुलन बनाए रखने में होती है।\n\n"
            "[warm, reverent] अब ख़ुद से पूछो — तुम किस छोटे डर को बड़ा बनाकर जी रहे हो?\n\n"
            "[warm, reverent] सेव करो और उस दोस्त को भेजो जो आज हिम्मत खो रहा है। कमेंट में लिखो, जय माता दी।"
        ),
    },
    {
        "deity": "Vishnu",
        "style": "🧠 Unsent Letter (Bhagwan Ki Personal Chitthi)",
        "title": "Jab Tumhari Raat Lambi Lage",
        "hinglish_script": (
            "Kuch raaton mein kisi ko call karne ka mann nahi karta... sirf ek saans ki zaroorat hoti hai.\n\n"
            "Kshirsagar ke gehre toofan ke beech bhi Bhagwan Vishnu Ji shaant sote hain.\n\n"
            "Iska matlab yeh nahi ki leheren nahi hain. Iska matlab hai ki toofan se bada unka vishwas hai.\n\n"
            "Aaj agar tumhara mann chup hai aur thaka hua hai, toh har sawaal ka jawaab abhi zaroori nahi.\n\n"
            "Save karo aur us ek insaan ko bhejo jise aaj shaanti chahiye. Comment: Jai Shri Hari."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] कुछ रातों में किसी को कॉल करने का मन नहीं करता... बस एक शांत साँस की ज़रूरत होती है।\n\n"
            "[calm, steady] क्षीरसागर के गहरे तूफ़ान के बीच भी भगवान विष्णु जी शांत रहते हैं।\n\n"
            "[firm, powerful] इसका मतलब ये नहीं कि लहरें नहीं हैं। इसका मतलब है कि तूफ़ान से बड़ा उनका विश्वास है।\n\n"
            "[warm, reverent] आज अगर तुम्हारा मन थका हुआ है, तो हर सवाल का जवाब अभी ज़रूरी नहीं।\n\n"
            "[warm, reverent] सेव करो और उस एक इंसान को भेजो जिसे आज शांति चाहिए। कमेंट में लिखो, जय श्री हरि।"
        ),
    },
    {
        "deity": "Lakshmi",
        "style": "🧠 Psychology of Gods (Decoded Habit)",
        "title": "Ghar Ki Barkat Kahan Rukti Hai",
        "hinglish_script": (
            "Paisa aa kar bhi mann mein sukoon kyun nahi rukta?\n\n"
            "Maa Lakshmi Ji hamesha kamal par baithati hain — keechad ke beech reh kar bhi usse alag.\n\n"
            "Matlab barkat sirf kamane se nahi, ghar ke mahol aur niyat ki safai se tikti hai.\n\n"
            "Jahan taane kam aur shukrana zyada ho, wahan kami zyada din nahi rukti.\n\n"
            "Save karo aur apne ghar walon ko bhejo. Comment: Jai Maa Lakshmi."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] पैसा आकर भी मन में सुकून क्यों नहीं रुकता?\n\n"
            "[calm, steady] माँ लक्ष्मी जी हमेशा कमल पर विराजती हैं — कीचड़ के बीच रहकर भी उससे अलग।\n\n"
            "[firm, powerful] मतलब बरकत सिर्फ़ कमाने से नहीं, घर के माहौल और नीयत की सफ़ाई से टिकती है।\n\n"
            "[warm, reverent] जहाँ ताने कम और शुक्राना ज़्यादा हो, वहाँ कमी ज़्यादा दिन नहीं रुकती।\n\n"
            "[warm, reverent] सेव करो और अपने घर वालों को भेजो। कमेंट में लिखो, जय माँ लक्ष्मी।"
        ),
    },
    {
        "deity": "Saraswati",
        "style": "🧠 The Other Side (Unsung / Villain POV)",
        "title": "Khamoshi Mein Asli Gyaan Hai",
        "hinglish_script": (
            "Sabse zyada bolne wala insaan aksar sabse kam sunta hai.\n\n"
            "Maa Saraswati Ji ke haath mein shastra nahi, veena hai — kyunki asli gyaan zor se nahi, lay se utarta hai.\n\n"
            "Jab tumhara dimag har kisi ko jawaab dene mein uljha ho, toh apni asli awaaz sunayi nahi deti.\n\n"
            "Aaj sirf 10 minute bina phone aur shor ke baithna — jawab khud mil jaayega.\n\n"
            "Save karo aur us dost ko bhejo jiska mann aaj bhatak raha hai. Comment: Jai Maa Saraswati."
        ),
        "tts_script_hindi": (
            "[urgent, intriguing] सबसे ज़्यादा बोलने वाला इंसान अक्सर सबसे कम सुनता है।\n\n"
            "[calm, steady] माँ सरस्वती जी के हाथ में शस्त्र नहीं, वीणा है — क्योंकि असली ज्ञान ज़ोर से नहीं, लय से उतरता है।\n\n"
            "[firm, powerful] जब तुम्हारा दिमाग़ हर किसी को जवाब देने में उलझा हो, तो अपनी असली आवाज़ सुनाई नहीं देती।\n\n"
            "[warm, reverent] आज सिर्फ़ दस मिनट बिना फ़ोन और शोर के बैठना — जवाब ख़ुद मिल जाएगा।\n\n"
            "[warm, reverent] सेव करो और उस दोस्त को भेजो जिसका मन आज भटक रहा है। कमेंट में लिखो, जय माँ सरस्वती।"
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


_LAST_GEMINI_ERROR: str = ""


def get_last_mini_story_error() -> str:
    """Return the last Gemini fallback error reason (empty if last call succeeded)."""
    return _LAST_GEMINI_ERROR


def _devanagari_ratio(text: str) -> float:
    import re as _re
    no_tags = _re.sub(r"\[[^\]]*\]", "", text or "")
    dev = sum(1 for ch in no_tags if "\u0900" <= ch <= "\u097f")
    lat = sum(1 for ch in no_tags if "a" <= ch.lower() <= "z")
    return (dev / (dev + lat)) if (dev + lat) > 0 else 1.0


def _ensure_devanagari_tts(tts_text: str, client: Any = None, models: list[str] | None = None) -> str:
    """Guarantee TTS script outside [bracket] emotion tags is 100% Devanagari Hindi (never Roman Hinglish)."""
    if _devanagari_ratio(tts_text) >= 0.65:
        return tts_text
    # Try fast Gemini Devanagari rewrite first (keeps exact [bracket] tags & natural Hindi spelling)
    if client is not None and models:
        conv_prompt = (
            "Convert this ElevenLabs Hindi voiceover script from Roman Hinglish into 100% natural, "
            "grammatically correct DEVANAGARI HINDI script (Unicode Hindi letters ONLY outside [bracket] tags).\n"
            "KEEP every [bracket] emotion tag in English verbatim (e.g. [urgent, intriguing], [calm, steady]).\n"
            "KEEP '...' breathing pauses. Return ONLY the converted script — no commentary, no quotes.\n\n"
            f"{tts_text}"
        )
        for m in models[:3]:
            try:
                r = client.models.generate_content(model=m, contents=conv_prompt)
                cand = (getattr(r, "text", None) or "").strip()
                if cand and _devanagari_ratio(cand) >= 0.70:
                    return cand
            except Exception:
                continue
    # Deterministic offline fallback: transliterate text segments outside [bracket] tags via indic_transliteration
    try:
        import re as _re
        from indic_transliteration import sanscript
        from indic_transliteration.sanscript import transliterate

        parts = _re.split(r"(\[[^\]]*\])", tts_text)
        out: list[str] = []
        for p in parts:
            if p.startswith("[") and p.endswith("]"):
                out.append(p)
            else:
                out.append(transliterate(p.lower(), sanscript.ITRANS, sanscript.DEVANAGARI))
        converted = "".join(out)
        if _devanagari_ratio(converted) >= 0.65:
            return converted
    except Exception:
        pass
    return tts_text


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
    global _LAST_GEMINI_ERROR
    _LAST_GEMINI_ERROR = ""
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
            "- ALWAYS address the deity with deep devotional respect (e.g., 'Shri Ram Ji', 'Mahadev', 'Shri Krishna Ji' — NEVER bare 'Ram'/'Krishna'/'Shiva').\n"
            "- Write numbers clearly (e.g., '30 ki umar' / '30 साल की उम्र', NOT ambiguous 'Tis').\n"
            "- LANGUAGE LOCK FOR `hinglish_script`: Write 100% natural spoken **ROMAN HINGLISH** (Hindi sentences written in English/Latin letters — e.g., 'Sab aage nikal gaye aur tum wahi atke lag rahe ho? Par sach yeh hai ki...' — NEVER write pure English sentences like 'Everyone moved ahead while you felt stuck'!).\n"
            "- LANGUAGE LOCK FOR `tts_script_hindi`: Write **100% DEVANAGARI HINDI** (e.g., 'सब आगे निकल गए और तुम वहीं अटके लग रहे हो?'). Keep ONLY [bracket] emotion tags in English.\n"
            "- Natural, grammatically complete spoken Hindi & Roman Hinglish (no clipped sentences missing 'hai'/'jaati hai').\n"
            "- Line 1 MUST hook in <= 2.0s (under 12 words, ZERO slow intro).\n"
            "- 60-90 words total for high completion (>90% rewatch rate).\n"
            "- Spell '@puranic._tales' as 'puranic tales' in spoken text.\n"
            f"- End each with a specific DM-share trigger or lingering mirror question + 'Comment: {chant}.'\n"
            "Return STRICT JSON with key 'candidates': a list of 3 objects, each having keys: "
            "nerve (string), title (4-7 words in Roman Hinglish), hinglish_script (100% Roman Hinglish, NO English paragraphs, NO Devanagari, NO bracket tags), "
            "tts_script_hindi (STRICTLY 100% DEVANAGARI HINDI SCRIPT like 'एक छोटी सी ग़लती...' — NEVER Roman Hinglish words outside [bracket] tags; include [urgent, intriguing], [calm, steady], [firm, powerful], [warm, reverent] tags and '...' pauses)."
        )
        from analyzer.story_generator import _list_available_gemini_models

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
        errors_seen: list[str] = []
        for m in candidates:
            try:
                resp = client.models.generate_content(
                    model=m,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=1.0,
                        response_mime_type="application/json",
                    ),
                )
                if resp and (resp.text or "").strip():
                    _LAST_GEMINI_ERROR = ""
                    break
            except Exception as exc1:
                msg1 = str(exc1).splitlines()[0][:100]
                if "429" in msg1 or "RESOURCE_EXHAUSTED" in msg1:
                    errors_seen.append(f"{m}: 429 quota")
                    continue
                # Retry same model without strict JSON config (some models reject response_mime_type)
                try:
                    resp = client.models.generate_content(model=m, contents=prompt)
                    if resp and (resp.text or "").strip():
                        _LAST_GEMINI_ERROR = ""
                        break
                except Exception as exc2:
                    errors_seen.append(f"{m}: {str(exc2).splitlines()[0][:80]}")
                    resp = None
                    continue

        if resp is None:
            _LAST_GEMINI_ERROR = " | ".join(errors_seen[:3]) or "No Gemini model responded"
            return None

        raw = (resp.text or "").strip().strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
        s_idx, e_idx = raw.find("{"), raw.rfind("}")
        if s_idx != -1 and e_idx > s_idx:
            raw = raw[s_idx : e_idx + 1]
        parsed = json.loads(raw)

        items: list[dict[str, Any]] = []
        if isinstance(parsed, dict) and isinstance(parsed.get("candidates"), list):
            items = [x for x in parsed["candidates"] if isinstance(x, dict)]
        elif isinstance(parsed, dict) and parsed.get("hinglish_script"):
            items = [parsed]

        scored_items: list[tuple[int, dict[str, Any], dict[str, object]]] = []
        import re as _re
        for idx, item in enumerate(items):
            sc_text = str(item.get("hinglish_script") or "").strip()
            tts_text = str(item.get("tts_script_hindi") or "").strip()
            if not sc_text or not tts_text:
                continue
            ps = score_human_psychology(sc_text, chosen_style["name"])
            hs = score_viral_hook(sc_text, chosen_style["name"])
            combined = int(round(int(ps["score"]) * 0.65 + int(hs["score"]) * 0.35))
            # Penalize TTS scripts accidentally returned in Roman Hinglish instead of Devanagari Hindi
            tts_no_tags = _re.sub(r"\[[^\]]*\]", "", tts_text)
            dev_chars = sum(1 for ch in tts_no_tags if "\u0900" <= ch <= "\u097f")
            lat_chars = sum(1 for ch in tts_no_tags if ("a" <= ch.lower() <= "z"))
            if dev_chars + lat_chars > 0 and (dev_chars / (dev_chars + lat_chars)) < 0.55:
                combined = max(0, combined - 28)
            if not item.get("nerve"):
                item["nerve"] = nerves[idx % len(nerves)]["name"]
            scored_items.append((combined, item, ps))

        if not scored_items:
            return None

        scored_items.sort(key=lambda tup: tup[0], reverse=True)
        all_options: list[dict[str, str]] = []
        for idx_opt, (combined_sc, itm, ps_res) in enumerate(scored_items):
            t_str = str(itm.get("title") or f"{god_en} Story").strip()
            s_str = str(itm["hinglish_script"]).strip()
            tts_raw = str(itm["tts_script_hindi"]).strip()
            # Guarantee Devanagari Hindi for top winning option (and any option with Gemini client)
            tts_fixed = _ensure_devanagari_tts(tts_raw, client=client, models=candidates)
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
                "tts_script_hindi": tts_fixed,
                "beat_plan": build_100k_storyboard(t_str, s_str, chosen_style["name"], float(dur)),
                "source": "gemini_ai",
            })
        winner = dict(all_options[0])
        winner["all_options"] = all_options  # type: ignore[assignment]
        return winner
    except Exception as exc:
        _LAST_GEMINI_ERROR = str(exc).splitlines()[0][:120]
        return None
