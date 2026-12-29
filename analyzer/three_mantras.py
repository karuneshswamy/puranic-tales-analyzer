"""Instant 25-35s '3 Mantras' Viral Mode package generator (zero extra API keys)."""

from __future__ import annotations

from typing import Any

PRESET_TOPICS: list[str] = [
    "Overthinking & Restless Mind",
    "Anger & Frustration",
    "Fear & Anxiety",
    "Focus & Success",
    "Deep Sleep (Neend)",
    "Negative Energy Protection",
    "Custom Topic...",
]

_PRESETS: dict[str, dict[str, Any]] = {
    "Overthinking & Restless Mind": {
        "hook_hi": "Dimaag band nahi ho raha?",
        "hook_en": "Overthinking ruk nahi rahi?",
        "hook_trigger": "OVERTHINKING",
        "items": [
            ("Shiva", "Om Namah Shivaya", "ॐ नमः शिवाय", "turant man ko thanda aur sthir karta hai", "तुरंत मन को शांत और स्थिर करता है"),
            ("Krishna", "Om Kleem Krishnaya Namah", "ॐ क्लीं कृष्णाय नमः", "bechain vicharon ko pyar aur clarity mein badalta hai", "बेचैन विचारों को शांति और स्पष्टता में बदलता है"),
            ("Saraswati", "Om Aim Saraswatyai Namah", "ॐ ऐं सरस्वत्यै नमः", "dimagi shor hata kar gehri focus laata hai", "दिमागी शोर हटाकर गहरी एकाग्रता लाता है"),
        ],
    },
    "Anger & Frustration": {
        "hook_hi": "Gussa control nahi hota?",
        "hook_en": "Gussa control nahi hota?",
        "hook_trigger": "GUSSA",
        "items": [
            ("Shiva", "Om Shanti Shivaya Namah", "ॐ शान्ति शिवाय नमः", "bhadke hue man ko kuch hi pal mein shant karta hai", "भड़के हुए मन को कुछ ही पल में शांत करता है"),
            ("Krishna", "Om Namo Bhagavate Vasudevaya", "ॐ नमो भगवते वासुदेवाय", "reakt karne se pehle dhairya aur samajh deta hai", "प्रतिक्रिया देने से पहले धैर्य और समझ देता है"),
            ("Hanuman", "Om Hanumate Namah", "ॐ हनुमते नमः", "gusse ki urja ko shanti aur sankalp mein badalta hai", "गुस्से की ऊर्जा को शांति और संकल्प में बदलता है"),
        ],
    },
    "Fear & Anxiety": {
        "hook_hi": "Dil mein anjaan darr hai?",
        "hook_en": "Anjaan darr sata raha hai?",
        "hook_trigger": "DARR",
        "items": [
            ("Hanuman", "Om Hanumate Namah", "ॐ हनुमते नमः", "har tarah ka bhay aur kamzori door karta hai", "हर तरह का भय और कमज़ोरी दूर करता है"),
            ("Durga", "Om Dum Durgayei Namah", "ॐ दुं दुर्गायै नमः", "man ke chaaron taraf mazboot raksha kavach banata hai", "मन के चारों तरफ़ मज़बूत रक्षा कवच बनाता है"),
            ("Narasimha", "Om Namo Narasimhaya", "ॐ नमो नरसिंहाय", "sabse gehre darr ko bhi sahas mein badal deta hai", "सबसे गहरे डर को भी साहस में बदल देता है"),
        ],
    },
    "Focus & Success": {
        "hook_hi": "Kaam mein focus nahi lagta?",
        "hook_en": "Mehnat ka fal ruk raha?",
        "hook_trigger": "SUCCESS",
        "items": [
            ("Ganesha", "Om Gam Ganapataye Namah", "ॐ गं गणपतये नमः", "shuruat ki har rukawat aur aalas hatata hai", "शुरुआत की हर रुकावट और आलस हटाता है"),
            ("Saraswati", "Om Aim Saraswatyai Namah", "ॐ ऐं सरस्वत्यै नमः", "padhai aur kaam mein tez buddhi deta hai", "पढ़ाई और काम में तेज़ बुद्धि देता है"),
            ("Gayatri", "Om Bhur Bhuvah Svah", "ॐ भूर्भुवः स्वः", "man ko seedha manzil aur jeet se jodta hai", "मन को सीधा मंज़िल और जीत से जोड़ता है"),
        ],
    },
    "Deep Sleep (Neend)": {
        "hook_hi": "Raat bhar neend nahi aati?",
        "hook_en": "Raat bhar neend nahi aati?",
        "hook_trigger": "NEEND",
        "items": [
            ("Shiva", "Om Namah Shivaya", "ॐ नमः शिवाय", "poore din ki thakan aur stress pighla deta hai", "पूरे दिन की थकान और तनाव पिघला देता है"),
            ("Krishna", "Achyutam Keshavam", "अच्युतं केशवं", "man ko lori ki tarah halka aur sukoon bhara karta hai", "मन को लोरी की तरह हल्का और सुकून भरा करता है"),
            ("Hanuman", "Om Shri Ramaya Namah", "ॐ श्री रामाय नमः", "bure khwaab door kar gehri shant neend deta hai", "बुरे ख़्वाब दूर कर गहरी शांत नींद देता है"),
        ],
    },
    "Negative Energy Protection": {
        "hook_hi": "Ghar mein bhari-pan lagta hai?",
        "hook_en": "Aas-paas negative urja hai?",
        "hook_trigger": "NEGATIVE",
        "items": [
            ("Durga", "Om Dum Durgayei Namah", "ॐ दुं दुर्गायै नमः", "bure prabhav aur nazron se turant bachata hai", "बुरे प्रभाव और बुरी नज़र से तुरंत बचाता है"),
            ("Narasimha", "Om Ugram Veeram", "ॐ उग्रं वीरं", "kharab mahol ko sakaratmak urja mein badalta hai", "ख़राब माहौल को सकारात्मक ऊर्जा में बदलता है"),
            ("Hanuman", "Om Hum Hanumate Rudratmakaya", "ॐ हुं हनुमते रुद्रात्मकाय", "sabse bada suraksha ghera khada kar deta hai", "सबसे बड़ा सुरक्षा घेरा खड़ा कर देता है"),
        ],
    },
}


def generate_three_mantra_package(
    topic: str,
    custom_topic: str = "",
    duration_sec: int = 30,
) -> dict[str, str]:
    """Build Hinglish script, ElevenLabs v3 Hindi TTS script, and 1080x1920 beat plan."""
    dur = max(25, min(35, int(duration_sec)))
    label = (custom_topic or "").strip() if topic == "Custom Topic..." else topic
    if not label:
        label = "Inner Peace & Strength"

    preset = _PRESETS.get(topic)
    if preset is None:
        hook_en = f"{label} se pareshan ho?"
        hook_hi = f"{label} से परेशान हो?"
        hook_trigger = label.split()[0].upper()[:14]
        items = [
            ("Ganesha", "Om Gam Ganapataye Namah", "ॐ गं गणपतये नमः", f"{label.lower()} ki har rukawat door karta hai", "हर रुकावट दूर कर सही राह खोलता है"),
            ("Shiva", "Om Namah Shivaya", "ॐ नमः शिवाय", "bheetar se gehri shanti aur sthirta deta hai", "भीतर से गहरी शांति और स्थिरता देता है"),
            ("Hanuman", "Om Hanumate Namah", "ॐ हनुमते नमः", "atoot sahas aur raksha ka vishwas jagata hai", "अटूट साहस और रक्षा का विश्वास जगाता है"),
        ]
    else:
        hook_en = preset["hook_en"]
        hook_hi = preset["hook_hi"]
        hook_trigger = preset["hook_trigger"]
        items = preset["items"]

    (d1, m1_en, m1_hi, b1_en, b1_hi) = items[0]
    (d2, m2_en, m2_hi, b2_en, b2_hi) = items[1]
    (d3, m3_en, m3_hi, b3_en, b3_hi) = items[2]

    hinglish_script = (
        f"{hook_en} Toh yeh 3 shaktishali mantra roz yaad rakhna — aur teesra wala sabse shaktishali hai.\n\n"
        f"Pehla, {d1} ka: {m1_en}. Yeh {b1_en}.\n\n"
        f"Doosra, {d2} ka: {m2_en}. Yeh {b2_en}.\n\n"
        f"Teesra, {d3} ka: {m3_en}. Yeh {b3_en}.\n\n"
        f"Ise abhi save karo aur aise hi mantras ke liye puranic tales ko follow karo."
    )

    tts_script_hindi = (
        f"[urgent, intriguing] {hook_hi}... तो ये तीन शक्तिशाली मंत्र रोज़ याद रखना... "
        f"और तीसरा वाला सबसे शक्तिशाली है...\n\n"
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
        f"- `1.5–4.0s` (Tease): Subtle push-in (`1.00x → 1.08x`), pale-gold halo flare + caption `AUR TEESRA WALA SABSE SHAKTISHALI HAI`.\n"
        f"- `4.0–{t_b2:.1f}s` (Transition): Quick gold slit wipe (`<=0.55` peak opacity) into full-body sacred backdrop.\n"
        f"- `{t_b2:.1f}–{t_b3:.1f}s` (01/03 — `{d1}`): Top pill `1. {m1_en.upper()}` (`x=540px, y=310–370px`), *Abhaya mudra* feathered `#F5D061` aura + concentric base ripples.\n"
        f"- `{t_b3:.1f}–{t_b4:.1f}s` (02/03 — `{d2}`): Top pill `2. {m2_en.upper()}`, smooth `3/4` turn (`translateX ±14px`, `1.08x`), wavy sine ribbons sweeping behind hand.\n"
        f"- `{t_b4:.1f}–{t_save:.1f}s` (03/03 — `{d3}`): Top pill `3. {m3_en.upper()}`, sunrise god-rays pull-back (`1.02x`) + cascading golden petals/embers.\n"
        f"- `{t_save:.1f}–{dur:.1f}s` (Saveable Payoff Card + Outro CTA): Dim deity to `opacity: 0.22` over `0.20s` FIRST, then reveal 3-row stacked card (`1. {m1_en}` / `2. {m2_en}` / `3. {m3_en}`) at higher `z-index` than particles + visual-only Outro CTA (`SAVE • COMMENT: OM`)."
    )

    return {
        "topic": label,
        "duration_sec": str(dur),
        "hinglish_script": hinglish_script,
        "tts_script_hindi": tts_script_hindi,
        "beat_plan": beat_plan,
    }
