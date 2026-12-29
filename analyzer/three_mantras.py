"""Rotating 25-35s '3 Mantras' Viral Mode generator (zero extra API keys, fresh combos every click)."""

from __future__ import annotations

import itertools
import random
from typing import Any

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

_MANTRA_POOL: dict[str, list[tuple[str, str, str, str, str]]] = {
    "Overthinking & Restless Mind": [
        ("Shiva", "Om Namah Shivaya", "ॐ नमः शिवाय", "turant man ko thanda aur sthir karta hai", "तुरंत मन को शांत और स्थिर करता है"),
        ("Krishna", "Om Kleem Krishnaya Namah", "ॐ क्लीं कृष्णाय नमः", "bechain vicharon ko clarity aur sukoon mein badalta hai", "बेचैन विचारों को स्पष्टता और सुकून में बदलता है"),
        ("Saraswati", "Om Aim Saraswatyai Namah", "ॐ ऐं सरस्वत्यै नमः", "dimagi shor hata kar gehri focus laata hai", "दिमागी शोर हटाकर गहरी एकाग्रता लाता है"),
        ("Vishnu", "Om Namo Bhagavate Vasudevaya", "ॐ नमो भगवते वासुदेवाय", "sab chinta ishwar par chhod kar shanti deta hai", "सब चिंता ईश्वर पर छोड़कर शांति देता है"),
        ("Ganesha", "Om Gam Ganapataye Namah", "ॐ गं गणपतये नमः", "uljhe hue man ki saari gaanth khol deta hai", "उलझे हुए मन की सारी गाँठ खोल देता है"),
        ("Gayatri", "Om Bhur Bhuvah Svah", "ॐ भूर्भुवः स्वः", "bhatakte vicharon ko seedhi raah par le aata hai", "भटकते विचारों को सीधी राह पर ले आता है"),
    ],
    "Anger & Frustration": [
        ("Shiva", "Om Shanti Shivaya Namah", "ॐ शान्ति शिवाय नमः", "bhadke hue man ko kuch hi pal mein shant karta hai", "भड़के हुए मन को कुछ ही पल में शांत करता है"),
        ("Krishna", "Om Namo Bhagavate Vasudevaya", "ॐ नमो भगवते वासुदेवाय", "react karne se pehle dhairya aur samajh deta hai", "प्रतिक्रिया देने से पहले धैर्य और समझ देता है"),
        ("Hanuman", "Om Hanumate Namah", "ॐ हनुमते नमः", "gusse ki urja ko shanti aur sankalp mein badalta hai", "गुस्से की ऊर्जा को शांति और संकल्प में बदलता है"),
        ("Shiva", "Om Namah Shivaya", "ॐ नमः शिवाय", "bheetar ki aag aur chidchidapan pighla deta hai", "भीतर की आग और चिड़चिड़ापन पिघला देता है"),
        ("Shani", "Om Sham Shanaishcharaya Namah", "ॐ शं शनैश्चराय नमः", "tez gussa rok kar sahi faisla lena sikhata hai", "तेज़ गुस्सा रोककर सही फ़ैसला लेना सिखाता है"),
        ("Durga", "Om Dum Durgayei Namah", "ॐ दुं दुर्गायै नमः", "chhoti baaton par tootne wala sabr mazboot karta hai", "छोटी बातों पर टूटने वाला सब्र मज़बूत करता है"),
    ],
    "Fear & Anxiety": [
        ("Hanuman", "Om Hanumate Namah", "ॐ हनुमते नमः", "har tarah ka bhay aur kamzori door karta hai", "हर तरह का भय और कमज़ोरी दूर करता है"),
        ("Durga", "Om Dum Durgayei Namah", "ॐ दुं दुर्गायै नमः", "man ke chaaron taraf mazboot raksha kavach banata hai", "मन के चारों तरफ़ मज़बूत रक्षा कवच बनाता है"),
        ("Narasimha", "Om Namo Narasimhaya", "ॐ नमो नरसिंहाय", "sabse gehre darr ko bhi sahas mein badal deta hai", "सबसे गहरे डर को भी साहस में बदल देता है"),
        ("Shiva", "Om Tryambakam Yajamahe", "ॐ त्र्यम्बकं यजामहे", "anjaani ghabrahat aur chinta se suraksha deta hai", "अनजानी घबराहट और चिंता से सुरक्षा देता है"),
        ("Krishna", "Achyutam Keshavam", "अच्युतं केशवं", "akela-pan aur dil ki ghabrahat ko turant shant karta hai", "अकेलापन और दिल की घबराहट तुरंत शांत करता है"),
        ("Ganesha", "Om Vakratundaya Hum", "ॐ वक्रतुण्डाय हुं", "mushkil waqt se nikalne ka nidar raasta kholta hai", "मुश्किल वक़्त से निकलने का निडर रास्ता खोलता है"),
    ],
    "Focus & Success": [
        ("Ganesha", "Om Gam Ganapataye Namah", "ॐ गं गणपतये नमः", "shuruat ki har rukawat aur aalas hatata hai", "शुरुआत की हर रुकावट और आलस हटाता है"),
        ("Saraswati", "Om Aim Saraswatyai Namah", "ॐ ऐं सरस्वत्यै नमः", "padhai aur kaam mein tez buddhi deta hai", "पढ़ाई और काम में तेज़ बुद्धि देता है"),
        ("Gayatri", "Om Bhur Bhuvah Svah", "ॐ भूर्भुवः स्वः", "man ko seedha manzil aur jeet se jodta hai", "मन को सीधा मंज़िल और जीत से जोड़ता है"),
        ("Surya", "Om Hram Hreem Hraum Suryaya Namah", "ॐ ह्रां ह्रीं ह्रौं सः सूर्याय नमः", "subah-subah aatmvishwas aur tejas jagata hai", "सुबह-सुबह आत्मविश्वास और तेजस जगाता है"),
        ("Lakshmi", "Om Shreem Mahalakshmiyei Namah", "ॐ श्रीं महालक्ष्म्यै नमः", "mehnat ko sthir dhan aur safalta mein badalta hai", "मेहनत को स्थिर धन और सफलता में बदलता है"),
        ("Hanuman", "Om Shri Ramaya Namah", "ॐ श्री रामाय नमः", "bhatke bina lagatar kaam karne ki shakti deta hai", "भटके बिना लगातार काम करने की शक्ति देता है"),
    ],
    "Deep Sleep (Neend)": [
        ("Shiva", "Om Namah Shivaya", "ॐ नमः शिवाय", "poore din ki thakan aur stress pighla deta hai", "पूरे दिन की थकान और तनाव पिघला देता है"),
        ("Krishna", "Achyutam Keshavam", "अच्युतं केशवं", "man ko lori ki tarah halka aur sukoon bhara karta hai", "मन को लोरी की तरह हल्का और सुकून भरा करता है"),
        ("Hanuman", "Om Shri Ramaya Namah", "ॐ श्री रामाय नमः", "bure khwaab door kar gehri shant neend deta hai", "बुरे ख़्वाब दूर कर गहरी शांत नींद देता है"),
        ("Vishnu", "Om Namo Narayanaya", "ॐ नमो नारायणाय", "bhaari dimag ko aaram aur bharose mein sulata hai", "भारी दिमाग को आराम और भरोसे में सुलाता है"),
        ("Durga", "Ya Devi Sarva Bhuteshu", "या देवी सर्वभूतेषु", "raat bhar suraksha aur shanti ka ehsaas deta hai", "रात भर सुरक्षा और शांति का एहसास देता है"),
        ("Shiva", "Om Shanti Shanti Shantih", "ॐ शान्तिः शान्तिः शान्तिः", "saans ko dheema kar turant gehri neend laata hai", "साँस को धीमा कर तुरंत गहरी नींद लाता है"),
    ],
    "Negative Energy Protection": [
        ("Durga", "Om Dum Durgayei Namah", "ॐ दुं दुर्गायै नमः", "bure prabhav aur nazron se turant bachata hai", "बुरे प्रभाव और बुरी नज़र से तुरंत बचाता है"),
        ("Narasimha", "Om Ugram Veeram", "ॐ उग्रं वीरं", "kharab mahol ko sakaratmak urja mein badalta hai", "ख़राब माहौल को सकारात्मक ऊर्जा में बदलता है"),
        ("Hanuman", "Om Hum Hanumate Rudratmakaya", "ॐ हुं हनुमते रुद्रात्मकाय", "sabse bada suraksha ghera khada kar deta hai", "सबसे बड़ा सुरक्षा घेरा खड़ा कर देता है"),
        ("Shiva", "Om Tryambakam Yajamahe", "ॐ त्र्यम्बकं यजामहे", "bheetar aur ghar ki bhaari urja ko shuddh karta hai", "भीतर और घर की भारी ऊर्जा को शुद्ध करता है"),
        ("Ganesha", "Om Gam Ganapataye Namah", "ॐ गं गणपतये नमः", "har buri shuruat aur rukawat ko bahar rakhta hai", "हर बुरी शुरुआत और रुकावट को बाहर रखता है"),
        ("Krishna", "Om Namo Bhagavate Vasudevaya", "ॐ नमो भगवते वासुदेवाय", "man ko pavitra aur shaant rakhta hai", "मन को पवित्र और शांत रखता है"),
    ],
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


def _pick_distinct_trio(
    pool: list[tuple[str, str, str, str, str]],
    seen_combos: set[str],
) -> tuple[str, list[tuple[str, str, str, str, str]]]:
    """Choose 3 entries with distinct deities, avoiding combos in seen_combos."""
    candidates = []
    for trio in itertools.combinations(pool, 3):
        deities = {item[0] for item in trio}
        if len(deities) == 3:
            key = "|".join(sorted(item[1] for item in trio))
            candidates.append((key, list(trio)))
    if not candidates:
        fallback = pool[:3]
        return "|".join(sorted(x[1] for x in fallback)), fallback

    fresh = [c for c in candidates if c[0] not in seen_combos]
    chosen_key, chosen_items = _RNG.choice(fresh if fresh else candidates)
    _RNG.shuffle(chosen_items)
    return chosen_key, chosen_items


def generate_three_mantra_package(
    topic: str,
    custom_topic: str = "",
    duration_sec: int = 30,
    seen_combos: set[str] | None = None,
) -> dict[str, str]:
    """Generate a fresh, non-repeating 3-Mantra package every call."""
    dur = max(25, min(35, int(duration_sec)))
    label = (custom_topic or "").strip() if topic == "Custom Topic..." else topic
    if not label:
        label = "Inner Peace & Strength"

    if topic in _MANTRA_POOL:
        pool = _MANTRA_POOL[topic]
        hook_en, hook_hi, hook_trigger = _RNG.choice(_HOOK_VARIANTS[topic])
    else:
        # Cross-deity rotating pool for Custom Topic...
        pool = [
            ("Ganesha", "Om Gam Ganapataye Namah", "ॐ गं गणपतये नमः", f"{label.lower()} ki har rukawat door karta hai", "हर रुकावट दूर कर सही राह खोलता है"),
            ("Shiva", "Om Namah Shivaya", "ॐ नमः शिवाय", "bheetar se gehri shanti aur sthirta deta hai", "भीतर से गहरी शांति और स्थिरता देता है"),
            ("Hanuman", "Om Hanumate Namah", "ॐ हनुमते नमः", "atoot sahas aur raksha ka vishwas jagata hai", "अटूट साहस और रक्षा का विश्वास जगाता है"),
            ("Krishna", "Om Namo Bhagavate Vasudevaya", "ॐ नमो भगवते वासुदेवाय", "bechain man ko clarity aur bharosa deta hai", "बेचैन मन को स्पष्टता और भरोसा देता है"),
            ("Durga", "Om Dum Durgayei Namah", "ॐ दुं दुर्गायै नमः", "man ke chaaron taraf raksha kavach banata hai", "मन के चारों तरफ़ रक्षा कवच बनाता है"),
            ("Saraswati", "Om Aim Saraswatyai Namah", "ॐ ऐं सरस्वत्यै नमः", "sahi faisle aur tez buddhi deta hai", "सही फ़ैसले और तेज़ बुद्धि देता है"),
        ]
        hook_en = f"{label} se pareshan ho?"
        hook_hi = f"{label} से परेशान हो?"
        hook_trigger = label.split()[0].upper()[:14]

    combo_key, items = _pick_distinct_trio(pool, seen_combos or set())
    tease_en, tease_hi = _RNG.choice(_TEASES)

    (d1, m1_en, m1_hi, b1_en, b1_hi) = items[0]
    (d2, m2_en, m2_hi, b2_en, b2_hi) = items[1]
    (d3, m3_en, m3_hi, b3_en, b3_hi) = items[2]

    hinglish_script = (
        f"{hook_en} Toh yeh 3 shaktishali mantra roz yaad rakhna — {tease_en}.\n\n"
        f"Pehla, {d1} ka: {m1_en}. Yeh {b1_en}.\n\n"
        f"Doosra, {d2} ka: {m2_en}. Yeh {b2_en}.\n\n"
        f"Teesra, {d3} ka: {m3_en}. Yeh {b3_en}.\n\n"
        f"Ise abhi save karo aur aise hi mantras ke liye puranic tales ko follow karo. Comment mein likho: Om."
    )

    tts_script_hindi = (
        f"[urgent, intriguing] {hook_hi}... तो ये तीन शक्तिशाली मंत्र रोज़ याद रखना... "
        f"{tease_hi}...\n\n"
        f"[calm, steady] पहला, {d1} का... {m1_hi}... यह {b1_hi}...\n\n"
        f"[calm, steady] दूसरा, {d2} का... {m2_hi}... यह {b2_hi}...\n\n"
        f"[firm, powerful] तीसरा, {d3} का... {m3_hi}... यह {b3_hi}...\n\n"
        f"[warm, reverent] इसे अभी सेव करो... और ऐसे ही मंत्रों के लिए पुराणिक टेल्स को फ़ॉलो करो।"
    )

    t_save = round(dur - 2.8, 1)
    t_b2 = round(dur * 0.25, 1)
    t_b3 = round(dur * 0.48, 1)
    t_b4 = round(dur * 0.70, 1)
    hook_words = " ".join(hook_en.upper().split()[:4])

    beat_plan = (
        f"# 3 Mantras Compact Beat Plan (0.0–{dur:.1f}s | 1080×1920 @ 30 FPS)\n"
        f"- Layout Locks: Top-safe hook `x=540px, y=260–420px` (1 `#F5D061` trigger word: `{hook_trigger}`) | "
        f"Clear center stage `y=420–1260px` | Lower-safe captions `x=540px, y=1280–1420px` | Watermark `x=895px, y=1465px`.\n"
        f"- `0.0–1.5s` (Hook): Chest-up rim-lit `{d1}` face (almond white sclera, direct gaze) + upper-safe hook `{hook_words}` (`100%` opacity on Frame 0).\n"
        f"- `1.5–4.0s` (Tease): Subtle push-in (`1.00x → 1.08x`), pale-gold halo flare + caption `{tease_en.upper()}`.\n"
        f"- `4.0–{t_b2:.1f}s` (Transition): Quick gold slit wipe (`<=0.55` peak opacity) into full-body sacred backdrop.\n"
        f"- `{t_b2:.1f}–{t_b3:.1f}s` (01/03 — `{d1}`): Top pill `1. {m1_en.upper()}` (`x=540px, y=310–370px`), *Abhaya mudra* feathered `#F5D061` aura + concentric base ripples.\n"
        f"- `{t_b3:.1f}–{t_b4:.1f}s` (02/03 — `{d2}`): Top pill `2. {m2_en.upper()}`, smooth `3/4` turn (`translateX ±14px`, `1.08x`), wavy sine ribbons sweeping behind hand.\n"
        f"- `{t_b4:.1f}–{t_save:.1f}s` (03/03 — `{d3}`): Top pill `3. {m3_en.upper()}`, sunrise god-rays pull-back (`1.02x`) + cascading golden petals/embers.\n"
        f"- `{t_save:.1f}–{dur:.1f}s` (Saveable Payoff Card + Outro CTA): Dim deity to `opacity: 0.22` over `0.20s` FIRST, then reveal 3-row stacked card (`1. {m1_en}` / `2. {m2_en}` / `3. {m3_en}`) at higher `z-index` than particles + visual-only Outro CTA (`SAVE • COMMENT: OM`)."
    )

    return {
        "topic": label,
        "combo_key": combo_key,
        "title": f"3 Mantras: {label} ({d1}, {d2}, {d3})",
        "duration_sec": str(dur),
        "hinglish_script": hinglish_script,
        "tts_script_hindi": tts_script_hindi,
        "beat_plan": beat_plan,
    }
