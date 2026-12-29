"""Single-Deity Rotating 25-35s '3 Mantras' Viral Mode generator (zero extra API keys)."""

from __future__ import annotations

import itertools
import random

_RNG = random.SystemRandom()

PRESET_TOPICS: list[str] = [
    "Overthinking & Restless Mind",
    "Anger & Frustration",
    "Fear & Anxiety",
    "Focus & Success",
    "Deep Sleep (Neend)",
    "Negative Energy Protection",
    "Custom Topic...",
]

DEITY_OPTIONS: list[str] = [
    "Auto-Rotate (All Gods)",
    "Shiva",
    "Krishna",
    "Hanuman",
    "Ganesha",
    "Durga",
    "Vishnu",
    "Saraswati",
    "Shani",
    "Lakshmi",
    "Surya",
]

# 5–6 authentic distinct mantras/names per SINGLE God
_DEITY_MANTRAS: dict[str, dict[str, object]] = {
    "Shiva": {
        "chant": "HAR HAR MAHADEV",
        "chant_hi": "हर हर महादेव",
        "mantras": [
            ("Om Namah Shivaya", "ॐ नमः शिवाय", "man ko turant thanda aur sthir karta hai", "मन को तुरंत शांत और स्थिर करता है"),
            ("Om Tryambakam Yajamahe", "ॐ त्र्यम्बकं यजामहे", "anjaan darr aur chinta se raksha deta hai", "अनजान डर और चिंता से रक्षा देता है"),
            ("Om Shanti Shivaya Namah", "ॐ शान्ति शिवाय नमः", "gussa aur bechaini ko gehri shanti mein badalta hai", "गुस्सा और बेचैनी को गहरी शांति में बदलता है"),
            ("Om Neelkanthaya Namah", "ॐ नीलकण्ठाय नमः", "dil ki kadwahat aur dard ko halka karta hai", "दिल की कड़वाहट और दर्द को हल्का करता है"),
            ("Om Ashutoshaya Namah", "ॐ आशुतोषाय नमः", "sacchi pukaar par turant sahara aur kripa deta hai", "सच्ची पुकार पर तुरंत सहारा और कृपा देता है"),
        ],
    },
    "Krishna": {
        "chant": "RADHE RADHE",
        "chant_hi": "राधे राधे",
        "mantras": [
            ("Om Kleem Krishnaya Namah", "ॐ क्लीं कृष्णाय नमः", "bechain vicharon ko clarity aur sukoon deta hai", "बेचैन विचारों को स्पष्टता और सुकून देता है"),
            ("Om Namo Bhagavate Vasudevaya", "ॐ नमो भगवते वासुदेवाय", "sab chinta ishwar par chhod kar shanti deta hai", "सब चिंता ईश्वर पर छोड़कर शांति देता है"),
            ("Achyutam Keshavam", "अच्युतं केशवं", "akela-pan aur dil ki ghabrahat ko turant shant karta hai", "अकेलापन और दिल की घबराहट तुरंत शांत करता है"),
            ("Om Govindaya Namah", "ॐ गोविन्दाय नमः", "bhatakte man ko sahi aur shaant raah dikhata hai", "भटकते मन को सही और शांत राह दिखाता है"),
            ("Hare Krishna Hare Rama", "हरे कृष्ण हरे राम", "poore din ki thakan aur stress pighla deta hai", "पूरे दिन की थकान और तनाव पिघला देता है"),
        ],
    },
    "Hanuman": {
        "chant": "JAI BAJRANGBALI",
        "chant_hi": "जय बजरंगबली",
        "mantras": [
            ("Om Hanumate Namah", "ॐ हनुमते नमः", "har tarah ka bhay aur kamzori door karta hai", "हर तरह का भय और कमज़ोरी दूर करता है"),
            ("Om Hum Hanumate Rudratmakaya", "ॐ हुं हनुमते रुद्रात्मकाय", "negative urja ke khilaaf raksha kavach banata hai", "नेगेटिव ऊर्जा के ख़िलाफ़ रक्षा कवच बनाता है"),
            ("Om Anjaneyaya Namah", "ॐ आञ्जनेयाय नमः", "toota hua aatmvishwas aur himmat wapas laata hai", "टूटा हुआ आत्मविश्वास और हिम्मत वापस लाता है"),
            ("Om Sankatmochanaya Namah", "ॐ संकटमोचनाय नमः", "mushkil waqt aur bade sankat se bahar nikalta hai", "मुश्किल वक़्त और बड़े संकट से बाहर निकालता है"),
            ("Jai Shri Ram Jai Hanuman", "जय श्री राम जय हनुमान", "gusse ki urja ko shanti aur sankalp mein badalta hai", "गुस्से की ऊर्जा को शांति और संकल्प में बदलता है"),
        ],
    },
    "Ganesha": {
        "chant": "GANPATI BAPPA MORYA",
        "chant_hi": "गणपति बप्पा मोरया",
        "mantras": [
            ("Om Gam Ganapataye Namah", "ॐ गं गणपतये नमः", "shuruat ki har rukawat aur aalas hatata hai", "शुरुआत की हर रुकावट और आलस हटाता है"),
            ("Om Vakratundaya Hum", "ॐ वक्रतुण्डाय हुं", "uljhe hue kaam aur raste seedhe karta hai", "उलझे हुए काम और रास्ते सीधे करता है"),
            ("Om Vighnahartaye Namah", "ॐ विघ्नहर्ताय नमः", "aane wali mushkil ko pehle hi door kar deta hai", "आने वाली मुश्किल को पहले ही दूर कर देता है"),
            ("Om Ekadantaya Vidmahe", "ॐ एकदन्ताय विद्महे", "focus aur tez buddhi mein izafa karta hai", "फ़ोकस और तेज़ बुद्धि में इज़ाफ़ा करता है"),
            ("Om Lambodaraya Namah", "ॐ लम्बोदराय नमः", "man ko sabr aur sukoon se bhar deta hai", "मन को सब्र और सुकून से भर देता है"),
        ],
    },
    "Durga": {
        "chant": "JAI MATA DI",
        "chant_hi": "जय माता दी",
        "mantras": [
            ("Om Dum Durgayei Namah", "ॐ दुं दुर्गायै नमः", "man ke chaaron taraf mazboot raksha kavach banata hai", "मन के चारों तरफ़ मज़बूत रक्षा कवच बनाता है"),
            ("Ya Devi Sarva Bhuteshu", "या देवी सर्वभूतेषु", "har kathin pal mein shakti aur shanti jagata hai", "हर कठिन पल में शक्ति और शांति जगाता है"),
            ("Om Aim Hreem Kleem Chamundayai", "ॐ ऐं ह्रीं क्लीं चामुण्डायै", "bure prabhav aur ghabrahat ko turant kaat deta hai", "बुरे प्रभाव और घबराहट को तुरंत काट देता है"),
            ("Om Katyayani Namah", "ॐ कात्यायनी नमः", "mushkil faislon mein spasht sahas deta hai", "मुश्किल फ़ैसलों में स्पष्ट साहस देता है"),
        ],
    },
    "Vishnu": {
        "chant": "JAI SHRI HARI",
        "chant_hi": "जय श्री हरि",
        "mantras": [
            ("Om Namo Narayanaya", "ॐ नमो नारायणाय", "bhaari dimag ko gehra sukoon aur bharosa deta hai", "भारी दिमाग को गहरा सुकून और भरोसा देता है"),
            ("Om Vishnave Namah", "ॐ विष्णवे नमः", "jivan mein sahi disha aur sthirta laata hai", "जीवन में सही दिशा और स्थिरता लाता है"),
            ("Om Namo Bhagavate Vasudevaya", "ॐ नमो भगवते वासुदेवाय", "purani chinta aur dard ko shaant karta hai", "पुरानी चिंता और दर्द को शांत करता है"),
            ("Om Hari Namah", "ॐ हरये नमः", "man ka saara bojh aur thakan har leta hai", "मन का सारा बोझ और थकान हर लेता है"),
        ],
    },
    "Saraswati": {
        "chant": "JAI MAA SARASWATI",
        "chant_hi": "जय माँ सरस्वती",
        "mantras": [
            ("Om Aim Saraswatyai Namah", "ॐ ऐं सरस्वत्यै नमः", "dimagi shor hata kar gehri focus laata hai", "दिमागी शोर हटाकर गहरी एकाग्रता लाता है"),
            ("Om Aim Hreem Kleem Maha Saraswatyai", "ॐ ऐं ह्रीं क्लीं महा सरस्वत्यै", "padhai aur kaam mein tez yaad-shakti deta hai", "पढ़ाई और काम में तेज़ याद-शक्ति देता है"),
            ("Ya Kundendu Tushara Hara", "या कुन्देन्दु तुषार हार", "man aur boli mein shuddh clarity laata hai", "मन और बोली में शुद्ध स्पष्टता लाता है"),
            ("Om Sharda Devi Namah", "ॐ शारदा देव्यै नमः", "interview aur exam ki ghabrahat door karta hai", "इंटरव्यू और एग्जाम की घबराहट दूर करता है"),
        ],
    },
    "Shani": {
        "chant": "JAI SHANI DEV",
        "chant_hi": "जय शनि देव",
        "mantras": [
            ("Om Sham Shanaishcharaya Namah", "ॐ शं शनैश्चराय नमः", "dhairya aur karm-shakti ko mazboot karta hai", "धैर्य और कर्म-शक्ति को मज़बूत करता है"),
            ("Om Nilanjana Samabhasam", "ॐ नीलाञ्जन समाभासं", "mushkil samay mein sahas aur sahi raah deta hai", "मुश्किल समय में साहस और सही राह देता है"),
            ("Om Suryaputraya Namah", "ॐ सूर्यपुत्राय नमः", "atke hue kaamon mein niyam aur disha laata hai", "अटके हुए कामों में नियम और दिशा लाता है"),
            ("Om Chhayaputraya Namah", "ॐ छायापुत्राय नमः", "jaldbaazi rok kar pakki safalta deta hai", "जल्दबाज़ी रोककर पक्की सफलता देता है"),
        ],
    },
    "Lakshmi": {
        "chant": "JAI MAA LAKSHMI",
        "chant_hi": "जय माँ लक्ष्मी",
        "mantras": [
            ("Om Shreem Mahalakshmiyei Namah", "ॐ श्रीं महालक्ष्म्यै नमः", "mehnat ko sthir dhan aur barkat mein badalta hai", "मेहनत को स्थिर धन और बरकत में बदलता है"),
            ("Om Hreem Shreem Lakshmibhyo Namah", "ॐ ह्रीं श्रीं लक्ष्मीभ्यो नमः", "ghar mein shanti aur sakaratmak samriddhi laata hai", "घर में शांति और सकारात्मक समृद्धि लाता है"),
            ("Om Maha Lakshmyai Cha Vidmahe", "ॐ महालक्ष्म्यै च विद्महे", "paisa aur sukh dono mein santulan deta hai", "पैसा और सुख दोनों में संतुलन देता है"),
            ("Om Kamala Vasinyai Namah", "ॐ कमलवासिन्यै नमः", "dil mein santosh aur aatmvishwas jagata hai", "दिल में संतोष और आत्मविश्वास जगाता है"),
        ],
    },
    "Surya": {
        "chant": "JAI SURYA DEV",
        "chant_hi": "जय सूर्य देव",
        "mantras": [
            ("Om Suryaya Namah", "ॐ सूर्याय नमः", "subah-subah aatmvishwas aur tejas jagata hai", "सुबह-सुबह आत्मविश्वास और तेजस जगाता है"),
            ("Om Hram Hreem Hraum Suryaya Namah", "ॐ ह्रां ह्रीं ह्रौं सः सूर्याय नमः", "aalas aur kamzori door kar urja bhar deta hai", "आलस और कमज़ोरी दूर कर ऊर्जा भर देता है"),
            ("Om Adityaya Vidmahe", "ॐ आदित्याय विद्महे", "career aur pehchan mein nayi chamak laata hai", "करियर और पहचान में नई चमक लाता है"),
            ("Om Bhaskaraya Namah", "ॐ भास्कराय नमः", "man ki udasi hata kar roshni bhar deta hai", "मन की उदासी हटाकर रोशनी भर देता है"),
        ],
    },
}

_HOOK_VARIANTS: dict[str, list[tuple[str, str, str]]] = {
    "Overthinking & Restless Mind": [
        ("Overthinking ruk nahi rahi?", "ओवरथिंकिंग रुक नहीं रही?", "OVERTHINKING"),
        ("Dimaag band nahi ho raha?", "दिमाग बंद नहीं हो रहा?", "DIMAAG"),
        ("Ek hi baat ghoom rahi?", "एक ही बात घूम रही?", "SHANTI"),
    ],
    "Anger & Frustration": [
        ("Gussa control nahi hota?", "गुस्सा कंट्रोल नहीं होता?", "GUSSA"),
        ("Baat-baat par chidchidapan hai?", "बात-बात पर चिड़चिड़ापन है?", "SHANTI"),
        ("Krodh se pachtana padta hai?", "क्रोध से पछताना पड़ता है?", "KRODH"),
    ],
    "Fear & Anxiety": [
        ("Anjaan darr sata raha?", "अनजान डर सता रहा?", "DARR"),
        ("Dil ajeeb ghabra raha hai?", "दिल अजीब घबरा रहा है?", "SAHAS"),
        ("Har faisle se darr lagta?", "हर फ़ैसले से डर लगता?", "NIDAR"),
    ],
    "Focus & Success": [
        ("Mehnat ka fal ruk raha?", "मेहनत का फल रुक रहा?", "SUCCESS"),
        ("Kaam mein focus nahi lagta?", "काम में फ़ोकस नहीं लगता?", "FOCUS"),
        ("Shuruat se pehle atak rahe?", "शुरुआत से पहले अटक रहे?", "JEET"),
    ],
    "Deep Sleep (Neend)": [
        ("Raat bhar neend nahi aati?", "रात भर नींद नहीं आती?", "NEEND"),
        ("Sone se pehle bechaini hai?", "सोने से पहले बेचैनी है?", "SUKOON"),
        ("Aankhein thaki, dimag jaaga?", "आँखें थकी, दिमाग जागा?", "SHANTI"),
    ],
    "Negative Energy Protection": [
        ("Aas-paas negative urja hai?", "आस-पास नेगेटिव ऊर्जा है?", "NEGATIVE"),
        ("Ghar mein bhari-pan lagta hai?", "घर में भारीपन लगता है?", "RAKSHA"),
        ("Kisi ki buri nazar lag rahi?", "किसी की बुरी नज़र लग रही?", "KAVACH"),
    ],
}

_TEASES = [
    ("aur teesra wala sabse shaktishali hai", "और तीसरा वाला सबसे शक्तिशाली है"),
    ("par teesre ka asar sabse gehra hota hai", "पर तीसरे का असर सबसे गहरा होता है"),
    ("khaaskar teesra zaroor yaad rakhna", "ख़ासकर तीसरा ज़रूर याद रखना"),
]


def _choose_deity(selected: str, used_deities: list[str] | None = None) -> str:
    if selected and selected != "Auto-Rotate (All Gods)" and selected in _DEITY_MANTRAS:
        return selected
    all_deities = list(_DEITY_MANTRAS.keys())
    used_set = set(used_deities or [])
    fresh = [d for d in all_deities if d not in used_set]
    return _RNG.choice(fresh if fresh else all_deities)


def generate_three_mantra_package(
    topic: str,
    custom_topic: str = "",
    duration_sec: int = 30,
    seen_combos: set[str] | None = None,
    deity: str = "Auto-Rotate (All Gods)",
    used_deities: list[str] | None = None,
) -> dict[str, str]:
    """Generate 3 distinct mantras/names focused on ONE God per Reel (no repeat combos)."""
    dur = max(25, min(35, int(duration_sec)))
    label = (custom_topic or "").strip() if topic == "Custom Topic..." else topic
    if not label:
        label = "Inner Peace & Strength"

    god = _choose_deity(deity, used_deities)
    d_info = _DEITY_MANTRAS[god]
    pool = list(d_info["mantras"])  # type: ignore[arg-type]
    chant = str(d_info["chant"])
    chant_hi = str(d_info["chant_hi"])

    # Pick 3 distinct mantras from THIS single God
    seen = seen_combos or set()
    combos = []
    for trio in itertools.combinations(pool, 3):
        key = f"{god}::" + "|".join(sorted(item[0] for item in trio))
        combos.append((key, list(trio)))
    fresh = [c for c in combos if c[0] not in seen]
    combo_key, items = _RNG.choice(fresh if fresh else combos)
    _RNG.shuffle(items)

    if topic in _HOOK_VARIANTS:
        hook_en, hook_hi, hook_trigger = _RNG.choice(_HOOK_VARIANTS[topic])
    else:
        hook_en = f"{label} se pareshan ho?"
        hook_hi = f"{label} से परेशान हो?"
        hook_trigger = label.split()[0].upper()[:14]

    tease_en, tease_hi = _RNG.choice(_TEASES)

    (m1_en, m1_hi, b1_en, b1_hi) = items[0]
    (m2_en, m2_hi, b2_en, b2_hi) = items[1]
    (m3_en, m3_hi, b3_en, b3_hi) = items[2]

    hinglish_script = (
        f"{hook_en} Toh {god} ke yeh 3 shaktishali mantra roz yaad rakhna — {tease_en}.\n\n"
        f"Pehla: {m1_en}. Yeh {b1_en}.\n\n"
        f"Doosra: {m2_en}. Yeh {b2_en}.\n\n"
        f"Teesra: {m3_en}. Yeh {b3_en}.\n\n"
        f"Ise abhi save karo aur aise hi mantras ke liye puranic tales ko follow karo. Comment mein likho: {chant.title()}."
    )

    tts_script_hindi = (
        f"[urgent, intriguing] {hook_hi}... तो {god} के ये तीन शक्तिशाली मंत्र रोज़ याद रखना... "
        f"{tease_hi}...\n\n"
        f"[calm, steady] पहला... {m1_hi}... यह {b1_hi}...\n\n"
        f"[calm, steady] दूसरा... {m2_hi}... यह {b2_hi}...\n\n"
        f"[firm, powerful] तीसरा... {m3_hi}... यह {b3_hi}...\n\n"
        f"[warm, reverent] इसे अभी सेव करो... और ऐसे ही मंत्रों के लिए पुराणिक टेल्स को फ़ॉलो करो... कमेंट में लिखो, {chant_hi}।"
    )

    t_save = round(dur - 2.8, 1)
    t_b2 = round(dur * 0.25, 1)
    t_b3 = round(dur * 0.48, 1)
    t_b4 = round(dur * 0.70, 1)
    hook_words = " ".join(hook_en.upper().split()[:4])

    beat_plan = (
        f"# 3 Mantras — {god} (0.0–{dur:.1f}s | 1080×1920 @ 30 FPS)\n"
        f"- Focus Deity: **`[{god.upper()}]` ONLY** (consistent face, crown, halo & palette across the entire Reel).\n"
        f"- Layout Locks: Top-safe hook `x=540px, y=260–420px` (1 `#F5D061` trigger word: `{hook_trigger}`) | "
        f"Clear center stage `y=420–1260px` | Lower-safe captions `x=540px, y=1280–1420px` | Watermark `x=895px, y=1465px`.\n"
        f"- `0.0–1.5s` (Hook): Chest-up rim-lit `{god}` face (almond white sclera, direct gaze) + upper-safe hook `{hook_words}` (`100%` opacity on Frame 0).\n"
        f"- `1.5–4.0s` (Tease): Subtle push-in (`1.00x → 1.08x`), pale-gold halo flare + caption `{tease_en.upper()}`.\n"
        f"- `4.0–{t_b2:.1f}s` (Transition): Quick gold slit wipe (`<=0.55` peak opacity) into full-body `{god}`.\n"
        f"- `{t_b2:.1f}–{t_b3:.1f}s` (01/03): Top pill `1. {m1_en.upper()}` (`x=540px, y=310–370px`), *Abhaya mudra* feathered `#F5D061` aura + concentric base ripples.\n"
        f"- `{t_b3:.1f}–{t_b4:.1f}s` (02/03): Top pill `2. {m2_en.upper()}`, smooth `3/4` turn (`translateX ±14px`, `1.08x`), wavy sine ribbons sweeping behind hand.\n"
        f"- `{t_b4:.1f}–{t_save:.1f}s` (03/03): Top pill `3. {m3_en.upper()}`, sunrise god-rays pull-back (`1.02x`) + cascading golden petals/embers.\n"
        f"- `{t_save:.1f}–{dur:.1f}s` (Saveable Payoff Card + Outro CTA): Dim `{god}` to `opacity: 0.22` over `0.20s` FIRST, then reveal 3-row stacked card (`1. {m1_en}` / `2. {m2_en}` / `3. {m3_en}`) at higher `z-index` than particles + stacked `COMMENT: {chant}` above & `SHARE & FOLLOW` below."
    )

    return {
        "topic": label,
        "deity": god,
        "combo_key": combo_key,
        "title": f"{god} Ke 3 Mantra: {label}",
        "duration_sec": str(dur),
        "hinglish_script": hinglish_script,
        "tts_script_hindi": tts_script_hindi,
        "beat_plan": beat_plan,
        "source": "local_preset",
    }


def generate_three_mantra_gemini(
    topic: str,
    custom_topic: str,
    duration_sec: int,
    api_key: str,
    deity: str = "Auto-Rotate (All Gods)",
    used_deities: list[str] | None = None,
    seen_combos: set[str] | None = None,
    model_name: str = "gemini-2.5-flash",
) -> dict[str, str] | None:
    """Optional live Gemini 3-Mantra generator focused on ONE God per Reel."""
    import json
    import os

    key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not key:
        return None
    dur = max(25, min(35, int(duration_sec)))
    label = (custom_topic or "").strip() if topic == "Custom Topic..." else topic
    if not label:
        label = "Inner Peace & Strength"
    god = _choose_deity(deity, used_deities)
    d_info = _DEITY_MANTRAS[god]
    chant = str(d_info["chant"])
    avoid = ", ".join(list(seen_combos or set())[-25:]) or "None yet"

    try:
        from google import genai

        client = genai.Client(api_key=key)
        prompt = (
            f"Create ONE fresh {dur}s viral '@puranic._tales' 3-Mantras Reel focused ONLY on Lord/Goddess {god}.\n"
            f"Audience Problem: {label}\n"
            f"Do NOT repeat these previous mantra sets: {avoid}\n"
            "Rules:\n"
            "- 0.0-1.5s sharp 3-4 word pain-point question hook.\n"
            "- 1.5-4.0s tease ('aur teesra wala sabse shaktishali hai' or similar).\n"
            f"- 3 distinct authentic short mantras/names of {god} ONLY with a 1-line real-life benefit each.\n"
            f"- Spell '@puranic._tales' as 'puranic tales' in spoken text; end with 'Comment mein likho: {chant.title()}.'\n"
            "Return STRICT JSON with keys: title, hinglish_script (65-85 words, no bracket tags), "
            "tts_script_hindi (Devanagari Hindi with [urgent, intriguing], [calm, steady], [firm, powerful], [warm, reverent] tags and '...' pauses), "
            "beat_plan (compact 1080x1920 timeline locked to x=540px, y=260-420px hook, y=420-1260px clear center, y=1280-1420px captions, final 2.8s Save Card)."
        )
        resp = client.models.generate_content(model=model_name, contents=prompt)
        raw = (resp.text or "").strip().strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
        data = json.loads(raw)
        if isinstance(data, dict) and data.get("hinglish_script") and data.get("tts_script_hindi"):
            return {
                "topic": label,
                "deity": god,
                "combo_key": f"{god}::ai::{data.get('title', label)}",
                "title": str(data.get("title") or f"{god} Ke 3 Mantra: {label}"),
                "duration_sec": str(dur),
                "hinglish_script": str(data["hinglish_script"]).strip(),
                "tts_script_hindi": str(data["tts_script_hindi"]).strip(),
                "beat_plan": str(data.get("beat_plan") or "").strip(),
                "source": "gemini_ai",
            }
    except Exception:
        return None
    return None
