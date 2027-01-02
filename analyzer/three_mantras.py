"""Single-Deity Rotating 25-35s '3 Mantras' Viral Mode generator (zero extra API keys)."""

from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

_RNG = random.SystemRandom()
USED_MANTRAS_PATH = Path(__file__).resolve().parent.parent / "data" / "used_mantras.json"


def load_used_mantras() -> dict[str, list[str]]:
    """Load permanently saved used 3-mantra combo keys & problems across sessions."""
    if not USED_MANTRAS_PATH.exists():
        return {"combos": [], "problems": [], "deities": []}
    try:
        data = json.loads(USED_MANTRAS_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {
                "combos": list(data.get("combos", [])),
                "problems": list(data.get("problems", [])),
                "deities": list(data.get("deities", [])),
            }
    except Exception:
        pass
    return {"combos": [], "problems": [], "deities": []}


def save_used_mantra(combo_key: str, problem: str = "", deity: str = "") -> None:
    """Persist a generated/used 3-mantra set permanently so it never repeats across days."""
    state = load_used_mantras()
    if combo_key and combo_key not in state["combos"]:
        state["combos"].append(combo_key)
    if problem and problem not in state["problems"]:
        state["problems"].append(problem)
    if deity:
        if deity in state["deities"]:
            state["deities"] = []
        state["deities"].append(deity)
    # Keep bounded history for fast prompts
    state["combos"] = state["combos"][-500:]
    state["problems"] = state["problems"][-500:]
    try:
        USED_MANTRAS_PATH.parent.mkdir(parents=True, exist_ok=True)
        USED_MANTRAS_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass

PRESET_TOPICS: list[str] = [
    "Auto (Gemini Picks Daily Problem)",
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
    "Kaal Bhairav",
    "Jagannath",
    "Krishna",
    "Durga",
    "Hanuman",
    "Shiva",
    "Rama",
    "Ganesha",
    "Kali",
    "Parvati",
    "Vishnu",
    "Narasimha",
    "Lakshmi",
    "Saraswati",
    "Surya",
    "Shani",
    "Kartikeya",
    "Radha",
    "Sita",
    "Dhanvantari",
    "Kuber",
    "Gayatri",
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
    "Rama": {
        "chant": "JAI SHRI RAM",
        "chant_hi": "जय श्री राम",
        "mantras": [
            ("Om Shri Ramaya Namah", "ॐ श्री रामाय नमः", "man ko maryada, shanti aur sthirta deta hai", "मन को मर्यादा, शांति और स्थिरता देता है"),
            ("Shri Ram Jai Ram Jai Jai Ram", "श्री राम जय राम जय जय राम", "har chinta aur darr ko halka kar bharosa jagata hai", "हर चिंता और डर को हल्का कर भरोसा जगाता है"),
            ("Om Raghavaya Namah", "ॐ राघवाय नमः", "parivar mein prem aur samanjasya badhata hai", "परिवार में प्रेम और सामंजस्य बढ़ाता है"),
            ("Om Dasharathaye Vidmahe", "ॐ दाशरथाय विद्महे", "kathin samay mein sahi dharm aur disha dikhata hai", "कठिन समय में सही धर्म और दिशा दिखाता है"),
        ],
    },
    "Kali": {
        "chant": "JAI MAA KALI",
        "chant_hi": "जय माँ काली",
        "mantras": [
            ("Om Kreem Kalikayei Namah", "ॐ क्रीं कालिकायै नमः", "sabse gehre darr aur nakaratmakta ko jad se kaatta hai", "सबसे गहरे डर और नकारात्मकता को जड़ से काटता है"),
            ("Om Aim Hreem Kleem Kalikayei", "ॐ ऐं ह्रीं क्लीं कालिकायै", "toote hue aatmvishwas ko nidar shakti mein badalta hai", "टूटे हुए आत्मविश्वास को निडर शक्ति में बदलता है"),
            ("Om Maha Kalikayei Namah", "ॐ महाकालिकायै नमः", "buri nazar aur toxic mahol se raksha kavach deta hai", "बुरी नज़र और टॉक्सिक माहौल से रक्षा कवच देता है"),
            ("Om Bhadrakalyai Namah", "ॐ भद्रकाल्यै नमः", "krodh ko shaant kar sahi nyay aur sahas deta hai", "क्रोध को शांत कर सही न्याय और साहस देता है"),
        ],
    },
    "Parvati": {
        "chant": "JAI MAA PARVATI",
        "chant_hi": "जय माँ पार्वती",
        "mantras": [
            ("Om Hreem Uma Devyai Namah", "ॐ ह्रीं उमा देव्यै नमः", "man aur ghar mein gehri shanti aur prem bhar deta hai", "मन और घर में गहरी शांति और प्रेम भर देता है"),
            ("Om Gauri Shankara Namah", "ॐ गौरी शंकराय नमः", "rishton mein vishwas aur samajh ko mazboot karta hai", "रिश्तों में विश्वास और समझ को मज़बूत करता है"),
            ("Om Parvatyai Namah", "ॐ पार्वत्यै नमः", "dhairya aur sankalp-shakti ko atoot banata hai", "धैर्य और संकल्प-शक्ति को अटूट बनाता है"),
            ("Om Shailaputryai Namah", "ॐ शैलपुत्र्यै नमः", "nayi shuruat mein man ko sthir aur majboot rakhta hai", "नई शुरुआत में मन को स्थिर और मज़बूत रखता है"),
        ],
    },
    "Narasimha": {
        "chant": "JAI NARASIMHA DEV",
        "chant_hi": "जय नरसिंह देव",
        "mantras": [
            ("Om Namo Narasimhaya", "ॐ नमो नरसिंहाय", "anjaan bhay aur bhaari chinta ko turant door karta hai", "अनजान भय और भारी चिंता को तुरंत दूर करता है"),
            ("Om Ugram Veeram Maha Vishnum", "ॐ उग्रं वीरं महाविष्णुं", "mushkil se mushkil sankat mein raksha karta hai", "मुश्किल से मुश्किल संकट में रक्षा करता है"),
            ("Om Lakshmi Narasimhaya Namah", "ॐ लक्ष्मी नरसिंहाय नमः", "darr ke saath sthir samriddhi aur shanti deta hai", "डर के साथ स्थिर समृद्धि और शांति देता है"),
            ("Om Prahlada Rakshakaya Namah", "ॐ प्रह्लाद रक्षकाय नमः", "sachche vishwas aur dhairya ko kabhi tootne nahi deta", "सच्चे विश्वास और धैर्य को कभी टूटने नहीं देता"),
        ],
    },
    "Kartikeya": {
        "chant": "OM SARAVANABHAVA",
        "chant_hi": "ॐ शरवणभव",
        "mantras": [
            ("Om Saravanabhava", "ॐ शरवणभव", "focus, tez buddhi aur jeet ki urja jagata hai", "फ़ोकस, तेज़ बुद्धि और जीत की ऊर्जा जगाता है"),
            ("Om Skandaya Namah", "ॐ स्कन्दाय नमः", "aalas aur confuse mind ko seedhi raah par laata hai", "आलस और कन्फ्यूज़्ड मन को सीधी राह पर लाता है"),
            ("Om Murugaya Namah", "ॐ मुरुगाय नमः", "competitions aur career mein sahas deta hai", "कम्पटीशन और करियर में साहस देता है"),
            ("Om Subrahmanyaya Namah", "ॐ सुब्रह्मण्याय नमः", "galat sangati aur nakaratmak vicharon se bachata hai", "गलत संगति और नकारात्मक विचारों से बचाता है"),
        ],
    },
    "Radha": {
        "chant": "RADHE RADHE",
        "chant_hi": "राधे राधे",
        "mantras": [
            ("Om Hreem Radhikayai Namah", "ॐ ह्रीं राधिकायै नमः", "dil ki kadwahat aur dard ko prem mein badalta hai", "दिल की कड़वाहट और दर्द को प्रेम में बदलता है"),
            ("Radhe Radhe Govinda", "राधे राधे गोविन्दा", "akela-pan door kar man ko halka karta hai", "अकेलापन दूर कर मन को हल्का करता है"),
            ("Om Vrishabhanujayai Namah", "ॐ वृषभानुजायै नमः", "rishton mein komalta aur sukoon bhar deta hai", "रिश्तों में कोमलता और सुकून भर देता है"),
            ("Shri Radhe Krishna Sharanam", "श्री राधे कृष्ण शरणं", "overthinking rok kar dil ko gehri shanti deta hai", "ओवरथिंकिंग रोककर दिल को गहरी शांति देता है"),
        ],
    },
    "Sita": {
        "chant": "JAI MAA SITA",
        "chant_hi": "जय माँ सीता",
        "mantras": [
            ("Om Janaknandinyai Namah", "ॐ जनकनन्दिन्यै नमः", "kathin paristhiti mein dhairya aur shanti deta hai", "कठिन परिस्थिति में धैर्य और शांति देता है"),
            ("Om Sitayai Namah", "ॐ सीतायै नमः", "dil ko pavitra aur sthir banata hai", "दिल को पवित्र और स्थिर बनाता है"),
            ("Om Sita Ramaya Namah", "ॐ सीतारामाय नमः", "ghar mein shanti, prem aur mangal laata hai", "घर में शांति, प्रेम और मंगल लाता है"),
            ("Om Maithilyai Namah", "ॐ मैथिल्यै नमः", "sabar aur aatma-samman ko majboot karta hai", "सब्र और आत्म-सम्मान को मज़बूत करता है"),
        ],
    },
    "Dhanvantari": {
        "chant": "OM DHANVANTARAYE NAMAH",
        "chant_hi": "ॐ धन्वन्तरये नमः",
        "mantras": [
            ("Om Namo Bhagavate Dhanvantaraye", "ॐ नमो भगवते धन्वन्तरये", "mann aur sharir ki thakan ko shaant karta hai", "मन और शरीर की थकान को शांत करता है"),
            ("Om Dhanvantaraye Namah", "ॐ धन्वन्तरये नमः", "bimari ki chinta aur kamzori se rahat deta hai", "बीमारी की चिंता और कमज़ोरी से राहत देता है"),
            ("Om Amritakalashahastaya Namah", "ॐ अमृतकलशहस्ताय नमः", "positive health habits aur urja ko badhata hai", "पॉज़िटिव हेल्थ हैबिट्स और ऊर्जा को बढ़ाता है"),
            ("Om Rogaharaya Namah", "ॐ रोगहराय नमः", "subah-shaam man mein suraksha aur arogya jagata hai", "सुबह-शाम मन में सुरक्षा और आरोग्य जगाता है"),
        ],
    },
    "Kuber": {
        "chant": "OM KUBERAYA NAMAH",
        "chant_hi": "ॐ कुबेराय नमः",
        "mantras": [
            ("Om Yakshaya Kuberaya Namah", "ॐ यक्षाय कुबेराय नमः", "ruke hue kaam aur dhan-pravah mein sudhaar laata hai", "रुके हुए काम और धन-प्रवाह में सुधार लाता है"),
            ("Om Shreem Hreem Kleem Kuberaya", "ॐ श्रीं ह्रीं क्लीं कुबेराय", "mehnat aur paison mein barkat ka vishwas deta hai", "मेहनत और पैसों में बरकत का विश्वास देता है"),
            ("Om Dhanadaya Namah", "ॐ धनदाय नमः", "arthik chinta kam kar sahi planning ki soch deta hai", "आर्थिक चिंता कम कर सही प्लानिंग की सोच देता है"),
            ("Om Vaishravanaya Namah", "ॐ वैश्रवणाय नमः", "vyapar aur career mein sthir vriddhi laata hai", "व्यापार और करियर में स्थिर वृद्धि लाता है"),
        ],
    },
    "Gayatri": {
        "chant": "JAI MAA GAYATRI",
        "chant_hi": "जय माँ गायत्री",
        "mantras": [
            ("Om Bhur Bhuvah Svah", "ॐ भूर्भुवः स्वः", "subah man ko pavitra aur tez focus se bhar deta hai", "सुबह मन को पवित्र और तेज़ फ़ोकस से भर देता है"),
            ("Om Tat Savitur Varenyam", "ॐ तत्सवितुर्वरेण्यं", "sahi disha aur sachchi samajh jagata hai", "सही दिशा और सच्ची समझ जगाता है"),
            ("Om Bhargo Devasya Dhimahi", "ॐ भर्गो देवस्य धीमहि", "man ke andar ki negativity aur aalas jalata hai", "मन के अंदर की नेगेटिविटी और आलस जलाता है"),
            ("Om Dhiyo Yo Nah Prachodayat", "ॐ धियो यो नः प्रचोदयात्", "buddhi ko shaant, spasht aur sakaratmak banata hai", "बुद्धि को शांत, स्पष्ट और सकारात्मक बनाता है"),
        ],
    },
    "Kaal Bhairav": {
        "chant": "JAI KAAL BHAIRAV",
        "chant_hi": "जय काल भैरव",
        "mantras": [
            ("Om Kaal Bhairavaya Namah", "ॐ काल भैरवाय नमः", "achanak darr aur ghabrahat ko turant shaant karta hai", "अचानक डर और घबराहट को तुरंत शांत करता है"),
            ("Om Hreem Batukaya Aapaduddhaaranaya", "ॐ ह्रीं बटुकाय आपदुद्धारणाय", "mushkil pal aur bure waqt se seedhi suraksha deta hai", "मुश्किल पल और बुरे वक़्त से सीधी सुरक्षा देता है"),
            ("Om Bhram Bhairavaya Namah", "ॐ भ्रं भैरवाय नमः", "bure sapne, nazar aur negative energy ko door rakhta hai", "बुरे सपने, नज़र और नेगेटिव एनर्जी को दूर रखता है"),
            ("Jai Kaal Bhairav", "जय काल भैरव", "akele safar aur raat ke waqt atoot himmat deta hai", "अकेले सफ़र और रात के वक़्त अटूट हिम्मत देता है"),
        ],
    },
    "Jagannath": {
        "chant": "JAI JAGANNATH",
        "chant_hi": "जय जगन्नाथ",
        "mantras": [
            ("Om Jagannathaya Namah", "ॐ जगन्नाथाय नमः", "akelapan aur dil ka bhaari-pan door karta hai", "अकेलापन और दिल का भारीपन दूर करता है"),
            ("Nilachalaya Namah", "नीलाचलाय नमः", "ruke hue kaam aur bhagya mein sthirta laata hai", "रुके हुए काम और भाग्य में स्थिरता लाता है"),
            ("Patitapavanaya Namah", "पतितपावनाय नमः", "purani galtiyon ke bojh se mann halka karta hai", "पुरानी ग़लतियों के बोझ से मन हल्का करता है"),
            ("Jai Jagannath", "जय जगन्नाथ", "har mushkil pal mein sahara aur shaanti deta hai", "हर मुश्किल पल में सहारा और शांति देता है"),
        ],
    },
}

_HOOK_VARIANTS: dict[str, list[tuple[str, str, str]]] = {
    "Overthinking & Restless Mind": [
        ("Raat 2 baje dimag chal raha hai?", "रात 2 बजे दिमाग चल रहा है?", "OVERTHINKING"),
        ("Overthinking band nahi ho rahi hai?", "ओवरथिंकिंग बंद नहीं हो रही है?", "BAND"),
        ("Ek hi baat baar-baar ghoom rahi hai?", "एक ही बात बार-बार घूम रही है?", "SHANTI"),
    ],
    "Anger & Frustration": [
        ("Gussa turant shaant kaise karein?", "गुस्सा तुरंत शांत कैसे करें?", "GUSSA"),
        ("Chhoti baat par gussa aa jaata hai?", "छोटी बात पर गुस्सा आ जाता है?", "SHANTI"),
        ("Krodh ke baad pachtana padta hai?", "क्रोध के बाद पछताना पड़ता है?", "KRODH"),
    ],
    "Fear & Anxiety": [
        ("Kal ki chinta sata rahi hai?", "कल की चिंता सता रही है?", "DARR"),
        ("Dil achanak ghabra jaata hai?", "दिल अचानक घबरा जाता है?", "SAHAS"),
        ("Har faisle se darr lagta hai?", "हर फ़ैसले से डर लगता है?", "NIDAR"),
    ],
    "Focus & Success": [
        ("Mehnat ke baad bhi fal nahi mil raha?", "मेहनत के बाद भी फल नहीं मिल रहा?", "SUCCESS"),
        ("Paanch minute bhi focus nahi hota?", "पाँच मिनट भी फ़ोकस नहीं होता?", "FOCUS"),
        ("Har kaam beech mein atak jaata hai?", "हर काम बीच में अटक जाता है?", "JEET"),
    ],
    "Deep Sleep (Neend)": [
        ("Raat 2 baje neend khul jaati hai?", "रात 2 बजे नींद खुल जाती है?", "NEEND"),
        ("Aankhein thaki hain, par dimag jaag raha hai?", "आँखें थकी हैं, पर दिमाग जाग रहा है?", "SUKOON"),
        ("Raat ko gehri neend nahi aati hai?", "रात को गहरी नींद नहीं आती है?", "SHANTI"),
    ],
    "Negative Energy Protection": [
        ("Ghar mein ajeeb bhari-pan lagta hai?", "घर में अजीब भारीपन लगता है?", "NEGATIVE"),
        ("Lagta hai kisi ki buri nazar lagi hai?", "लगता है किसी की बुरी नज़र लगी है?", "KAVACH"),
        ("Mann bina wajah udaas rehta hai?", "मन बिना वजह उदास रहता है?", "RAKSHA"),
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


_RESPECT_NAME: dict[str, tuple[str, str]] = {
    "Shiva": ("Mahadev", "महादेव"),
    "Krishna": ("Shri Krishna Ji", "श्री कृष्ण जी"),
    "Hanuman": ("Hanuman Ji", "हनुमान जी"),
    "Rama": ("Shri Ram Ji", "श्री राम जी"),
    "Ganesha": ("Ganpati Ji", "गणपति जी"),
    "Durga": ("Maa Durga", "माँ दुर्गा"),
    "Kali": ("Maa Kali", "माँ काली"),
    "Parvati": ("Maa Parvati", "माँ पार्वती"),
    "Vishnu": ("Bhagwan Vishnu Ji", "भगवान विष्णु जी"),
    "Narasimha": ("Narasimha Dev", "नरसिंह देव"),
    "Lakshmi": ("Maa Lakshmi", "माँ लक्ष्मी"),
    "Saraswati": ("Maa Saraswati", "माँ सरस्वती"),
    "Surya": ("Surya Dev", "सूर्य देव"),
    "Shani": ("Shani Dev", "शनि देव"),
    "Kartikeya": ("Kartikeya Ji", "कार्तिकेय जी"),
    "Radha": ("Radha Rani", "राधा रानी"),
    "Sita": ("Maa Sita", "माँ सीता"),
    "Dhanvantari": ("Dhanvantari Dev", "धन्वन्तरि देव"),
    "Kuber": ("Kuber Dev", "कुबेर देव"),
    "Gayatri": ("Maa Gayatri", "माँ गायत्री"),
    "Kaal Bhairav": ("Shri Kaal Bhairav Ji", "श्री काल भैरव जी"),
    "Jagannath": ("Shri Jagannath Ji", "श्री जगन्नाथ जी"),
}


def _respect(god: str) -> tuple[str, str]:
    return _RESPECT_NAME.get(god, (f"{god} Ji", f"{god} जी"))


EMOTION_STORY_OPTIONS: list[str] = [
    "Auto (Match Problem + Gemini)",
    "Raat Ko Akele Rona",
    "Chuppi & Thakan",
    "Ghar Ki Zimmedari",
    "Toota Hua Dil / Dhoka",
    "Career & Deri Se Safalta",
    "Kisi Apne Ki Chinta",
]

_PROBLEM_TO_EMOTION: dict[str, list[str]] = {
    "Overthinking & Restless Mind": ["Chuppi & Thakan", "Raat Ko Akele Rona"],
    "Anger & Frustration": ["Ghar Ki Zimmedari", "Chuppi & Thakan"],
    "Fear & Anxiety": ["Raat Ko Akele Rona", "Kisi Apne Ki Chinta"],
    "Focus & Success": ["Career & Deri Se Safalta"],
    "Deep Sleep (Neend)": ["Raat Ko Akele Rona"],
    "Negative Energy Protection": ["Kisi Apne Ki Chinta"],
}

_EMOTION_STORIES: dict[str, tuple[str, str, str, str]] = {
    "Raat Ko Akele Rona": (
        "Din bhar sabke saamne muskurate rahe, aur raat hote hi takiye mein chup-chaap toot gaye?",
        "दिन भर सबके सामने मुस्कुराते रहे... और रात होते ही तकिये में चुपचाप टूट गए?",
        "Us ek apne ko bhejo jo chup-chaap sab seh raha hai.",
        "उस एक अपने को भेजो... जो चुपचाप सब सह रहा है।",
    ),
    "Chuppi & Thakan": (
        "Ab kisi ko kuch samjhane ka mann nahi karta — bas thoda sukoon chahiye?",
        "अब किसी को कुछ समझाने का मन नहीं करता... बस थोड़ा सुकून चाहिए?",
        "Us dost ko bhejo jo aaj bas shaant rehna chahta hai.",
        "उस दोस्त को भेजो... जो आज बस शांत रहना चाहता है।",
    ),
    "Ghar Ki Zimmedari": (
        "Ghar ki saari zimmedari bina shikayat utha li, par tumse kisi ne nahi poochha tum kaise ho?",
        "घर की सारी ज़िम्मेदारी बिना शिकायत उठा ली... पर तुमसे किसी ने नहीं पूछा तुम कैसे हो?",
        "Us bhai, behen ya maa-baap ko bhejo jo sabka sahara hain.",
        "उस भाई, बहन या माँ-बाप को भेजो... जो सबका सहारा हैं।",
    ),
    "Toota Hua Dil / Dhoka": (
        "Jis par sabse zyada bharosa tha, usi ne chup kar ke akela chhod diya?",
        "जिस पर सबसे ज़्यादा भरोसा था... उसी ने चुप करके अकेला छोड़ दिया?",
        "Us apne ko bhejo jo aaj kisi purani yaad se nikal raha hai.",
        "उस अपने को भेजो... जो आज किसी पुरानी याद से निकल रहा है।",
    ),
    "Career & Deri Se Safalta": (
        "Sabko aage badhte dekh lagta hai kya tumhari baari kabhi nahi aayegi?",
        "सबको आगे बढ़ते देख लगता है... क्या तुम्हारी बारी कभी नहीं आएगी?",
        "Us dost ko bhejo jo aaj apne waqt ka intezaar kar raha hai.",
        "उस दोस्त को भेजो... जो आज अपने वक़्त का इंतज़ार कर रहा है।",
    ),
    "Kisi Apne Ki Chinta": (
        "Jab kisi apne ki sehat ya future ki chinta neend cheen le, tab haath uth kar bas bharosa rakhna.",
        "जब किसी अपने की सेहत या भविष्य की चिंता नींद छीन ले... तब बस भरोसा रखना।",
        "Apne parivar ke group mein zaroor share karo.",
        "अपने परिवार के ग्रुप में ज़रूर शेयर करो।",
    ),
}


def _choose_emotion(selected: str, topic: str = "") -> tuple[str, str, str, str, str]:
    keys = list(_EMOTION_STORIES.keys())
    if selected and selected in _EMOTION_STORIES:
        k = selected
    elif topic in _PROBLEM_TO_EMOTION:
        k = _RNG.choice(_PROBLEM_TO_EMOTION[topic])
    else:
        k = _RNG.choice(keys)
    e_en, e_hi, s_en, s_hi = _EMOTION_STORIES[k]
    return k, e_en, e_hi, s_en, s_hi


_REALTIME_PROBLEMS: list[tuple[str, str, str, str]] = [
    ("Ghar Se Nikalne Se Pehle", "Ghar se nikalne se pehle yeh 3 naam zaroor bolna!", "घर से निकलने से पहले ये 3 नाम ज़रूर बोलना!", "SURAKSHA"),
    ("Padhai & Exam Se Pehle", "Padha hua bhool jaate ho? Exam se pehle yeh 3 mantra.", "पढ़ा हुआ भूल जाते हो? एग्जाम से पहले ये 3 मंत्र।", "EXAM"),
    ("Subah 3 Baar Sunein", "Subah uthte hi sirf 3 baar sun lo yeh 3 mantra!", "सुबह उठते ही सिर्फ़ 3 बार सुन लो ये 3 मंत्र!", "SUBAH"),
    ("Jal Chadhate Samay", "Surya Dev ko jal chadhate samay yeh 3 mantra bolo!", "सूर्य देव को जल चढ़ाते समय ये 3 मंत्र बोलो!", "SURYA"),
    ("Nahate Samay 7-Sec Mantra", "Nahate samay sirf 7 second mein yeh 3 naam bol lo!", "नहाते समय सिर्फ़ 7 सेकंड में ये 3 नाम बोल लो!", "SHANTI"),
    ("Achanak Darr & Ghabrahat", "Achanak darr ya bechaini ho rahi hai?", "अचानक डर या बेचैनी हो रही है?", "DARR"),
    ("Bure Sapne & Negative Energy", "Raat ko bure sapne ya negative energy lagti hai?", "रात को बुरे सपने या नेगेटिव एनर्जी लगती है?", "RAKSHA"),
    ("Raat Ko Man Shant Na Ho", "Raat ko man shant nahi rehta?", "रात को मन शांत नहीं रहता?", "NEEND"),
    ("Buri Nazar & Ghar Suraksha", "Ghar par kisi ki nazar ya bhaari-pan lag raha hai?", "घर पर किसी की नज़र या भारीपन लग रहा है?", "NAZAR"),
    ("Overthinking at 2 AM", "Raat 2 baje dimag band nahi ho raha hai?", "रात 2 बजे दिमाग बंद नहीं हो रहा है?", "OVERTHINKING"),
    ("Comparing Yourself on Social Media", "Doosron ki life dekh kar khud ko kam samajh rahe ho?", "दूसरों की ज़िंदगी देखकर ख़ुद को कम समझ रहे हो?", "SHANTI"),
    ("Waiting for Job / Exam Result", "Mehnat ke baad bhi result ka intezaar khatam nahi ho raha?", "मेहनत के बाद भी रिज़ल्ट का इंतज़ार ख़त्म नहीं हो रहा?", "BHAROSA"),
    ("Silent Office Burnout", "Kaam karte-karte andar se poori tarah thak chuke ho?", "काम करते-करते अंदर से पूरी तरह थक चुके हो?", "SUKOON"),
    ("Family Expectation Pressure", "Gharwalon ki umeedon ke neeche dab raha hai mann?", "घरवालों की उम्मीदों के नीचे दब रहा है मन?", "HIMMAT"),
    ("Money Stress & Unstable Income", "Paison ki chinta ne raat ki neend uda di hai?", "पैसों की चिंता ने रात की नींद उड़ा दी है?", "BARKAT"),
    ("Trusting Again After Betrayal", "Kisi apne ke dhokhe ke baad bharosa toot gaya hai?", "किसी अपने के धोखे के बाद भरोसा टूट गया है?", "SHANTI"),
    ("Feeling Left Behind by Friends", "Sab dost aage badh gaye, bas tum wahin atke lagte ho?", "सब दोस्त आगे बढ़ गए, बस तुम वहीं अटके लगते हो?", "WAQT"),
    ("Starting Something With Zero Support", "Nayi shuruat karni hai, par koi saath nahi de raha?", "नई शुरुआत करनी है, पर कोई साथ नहीं दे रहा?", "SAHAS"),
    ("Constant Irritability at Home", "Chhoti si baat par ghar mein behes ho jaati hai?", "छोटी सी बात पर घर में बहस हो जाती है?", "SHANTI"),
    ("Guilt While Resting", "Aaram karne baithte hi ajeeb guilt hone lagta hai?", "आराम करने बैठते ही अजीब गिल्ट होने लगता है?", "SUKOON"),
    ("Regret Over Past Mistakes", "Purani galtiyan baar-baar yaad aakar tod rahi hain?", "पुरानी ग़लतियाँ बार-बार याद आकर तोड़ रही हैं?", "MAAFI"),
    ("Sudden Health Worry", "Apni ya kisi apne ki sehat ki chinta sata rahi hai?", "अपनी या किसी अपने की सेहत की चिंता सता रही है?", "AROGYA"),
    ("Decision Paralysis", "Sahi aur galat ke beech faisla nahi kar paa rahe?", "सही और ग़लत के बीच फ़ैसला नहीं कर पा रहे?", "DISHA"),
    ("Loneliness in a Crowded Room", "Sabke beech reh kar bhi bilkul akela mehsoos hota hai?", "सबके बीच रहकर भी बिल्कुल अकेला महसूस होता है?", "SAATH"),
    ("Creative / Study Block", "Paanch minute bhi ek jagah dhyan nahi lagta hai?", "पाँच मिनट भी एक जगह ध्यान नहीं लगता है?", "FOCUS"),
    ("Fear of Losing Someone", "Kisi apne ko kho dene ka darr mann mein baitha hai?", "किसी अपने को खो देने का डर मन में बैठा है?", "RAKSHA"),
    ("Unspoken Anger & Resentment", "Baatein dil mein daba kar rakhte-rakhte bhaari lag raha hai?", "बातें दिल में दबाकर रखते-रखते भारी लग रहा है?", "MUKTI"),
    ("Sudden Bad Luck Streak", "Lag raha hai har sahi kaam bhi galat ho raha hai?", "लग रहा है हर सही काम भी ग़लत हो रहा है?", "KRIPA"),
    ("Heavy Energy at Home", "Ghar mein aate hi ajeeb bhari-pan aur udaasi lagti hai?", "घर में आते ही अजीब भारीपन और उदासी लगती है?", "SHUDDHI"),
]


def _pick_realtime_problem(seen_problems: set[str] | None = None) -> tuple[str, str, str, str]:
    seen = seen_problems or set()
    fresh = [p for p in _REALTIME_PROBLEMS if p[0] not in seen]
    return _RNG.choice(fresh if fresh else _REALTIME_PROBLEMS)


def _get_ig_audio_suggestion(god_en: str) -> str:
    """Return a real, popular Instagram-available devotional audio match for the deity."""
    low = (god_en or "").lower()
    if any(k in low for k in ("krishna", "radha", "jagannath")):
        return "Krishna Flute Peaceful OR Achyutam Keshavam (Lofi/Flute) — search 'Krishna flute peaceful' (10–14% under VO)"
    if any(k in low for k in ("shiva", "mahadev", "kaal bhairav", "bhairav")):
        return "Namo Namo (Instrumental/Flute) OR Om Namah Shivaya (Deep Chant) — search 'Mahadev flute ambient' (12–15% under VO)"
    if any(k in low for k in ("durga", "kali", "parvati")):
        return "Aigiri Nandini (Slow/Instrumental) OR Durga Mantra Chant — search 'Aigiri Nandini lofi' (12–15% under VO)"
    if any(k in low for k in ("hanuman",)):
        return "Hanuman Chalisa (Lofi/Flute) OR Bajrang Baan Instrumental — search 'Hanuman Chalisa lofi' (12–15% under VO)"
    if any(k in low for k in ("ram", "sita")):
        return "Ram Siya Ram (Flute/Instrumental) OR Shree Ram Dhun — search 'Ram Siya Ram flute' (10–14% under VO)"
    if any(k in low for k in ("ganesh", "ganpati")):
        return "Deva Shree Ganesha (Instrumental/Lofi) OR Vakratunda Mahakaya — search 'Ganesh mantra lofi' (10–14% under VO)"
    if any(k in low for k in ("vishnu", "narasimha", "dhanvantari", "lakshmi", "kuber")):
        return "Shree Hari Stotram (Slow/Instrumental) OR Om Namo Bhagavate — search 'Vishnu flute mantra' (10–14% under VO)"
    if any(k in low for k in ("shani", "surya")):
        return "Om Suryaya / Shani Mantra Chant (Deep Ambient) — search 'deep temple tanpura om' (10–14% under VO)"
    return "Tanpura + Bansuri Morning OR Gayatri Mantra (Lofi/Instrumental) — search 'peaceful mantra flute' (10–14% under VO)"


def generate_three_mantra_package(
    topic: str,
    custom_topic: str = "",
    duration_sec: int = 24,
    seen_combos: set[str] | None = None,
    deity: str = "Auto-Rotate (All Gods)",
    used_deities: list[str] | None = None,
    emotion: str = "Auto (Match Problem + Gemini)",
    fast_hook: bool = True,
    seen_problems: set[str] | None = None,
) -> dict[str, str]:
    """Generate 3 distinct mantras/names focused on ONE God per Reel (no repeat combos)."""
    dur = max(20, min(35, int(duration_sec)))
    rt_prob = None
    if topic.startswith("Auto"):
        rt_prob = _pick_realtime_problem(seen_problems)
        label = rt_prob[0]
    else:
        label = (custom_topic or "").strip() if topic == "Custom Topic..." else topic
    if not label:
        label = "Inner Peace & Strength"

    god = _choose_deity(deity, used_deities)
    d_info = _DEITY_MANTRAS[god]
    pool = list(d_info["mantras"])  # type: ignore[arg-type]
    chant = str(d_info["chant"])
    chant_hi = str(d_info["chant_hi"])

    # Pick 3 distinct mantras from THIS single God + unique (god, problem) pairing
    seen = seen_combos or set()
    if rt_prob is not None:
        fresh_probs = [p for p in _REALTIME_PROBLEMS if not any(k.startswith(f"{god}::") and k.endswith(f"::{p[0].lower()}") for k in seen)]
        if fresh_probs:
            rt_prob = _RNG.choice(fresh_probs)
            label = rt_prob[0]
    combos = []
    for trio in itertools.combinations(pool, 3):
        key = f"{god}::" + "|".join(sorted(item[0] for item in trio)) + f"::{label.lower()}"
        combos.append((key, list(trio)))
    fresh = [c for c in combos if c[0] not in seen]
    combo_key, items = _RNG.choice(fresh if fresh else combos)
    _RNG.shuffle(items)

    if rt_prob is not None:
        _, hook_en, hook_hi, hook_trigger = rt_prob
    elif topic in _HOOK_VARIANTS:
        hook_en, hook_hi, hook_trigger = _RNG.choice(_HOOK_VARIANTS[topic])
    else:
        hook_en = f"{label} se pareshan ho?"
        hook_hi = f"{label} से परेशान हो?"
        hook_trigger = label.split()[0].upper()[:14]

    tease_en, tease_hi = _RNG.choice(_TEASES)

    (m1_en, m1_hi, b1_en, b1_hi) = items[0]
    (m2_en, m2_hi, b2_en, b2_hi) = items[1]
    (m3_en, m3_hi, b3_en, b3_hi) = items[2]

    god_en, god_hi = _respect(god)
    emo_key, emo_en, emo_hi, share_en, share_hi = _choose_emotion(emotion, topic)

    if fast_hook:
        hinglish_script = (
            f"{hook_en} {god_en} ke yeh 3 mantra.\n\n"
            f"Pehla: {m1_en}. Yeh {b1_en}.\n\n"
            f"Doosra: {m2_en}. Yeh {b2_en}.\n\n"
            f"Teesra: {m3_en}. Yeh {b3_en}.\n\n"
            f"Save karo. {share_en} Comment: {chant.title()}."
        )
        tts_script_hindi = (
            f"[urgent, intriguing] {hook_hi}... {god_hi} के ये 3 मंत्र।\n\n"
            f"[calm, steady] पहला... {m1_hi}... यह {b1_hi}...\n\n"
            f"[calm, steady] दूसरा... {m2_hi}... यह {b2_hi}...\n\n"
            f"[firm, powerful] तीसरा... {m3_hi}... यह {b3_hi}...\n\n"
            f"[warm, reverent] सेव करो... {share_hi} कमेंट में लिखो, {chant_hi}।"
        )
    else:
        hinglish_script = (
            f"{hook_en} {emo_en} Toh {god_en} ke yeh 3 shaktishali mantra roz yaad rakhna — {tease_en}.\n\n"
            f"Pehla: {m1_en}. Yeh {b1_en}.\n\n"
            f"Doosra: {m2_en}. Yeh {b2_en}.\n\n"
            f"Teesra: {m3_en}. Yeh {b3_en}.\n\n"
            f"Ise abhi save karo. {share_en} Aur aise hi mantras ke liye puranic tales ko follow karo. Comment mein likho: {chant.title()}."
        )
        tts_script_hindi = (
            f"[urgent, intriguing] {hook_hi}... [warm, reverent] {emo_hi}... तो {god_hi} के ये तीन शक्तिशाली मंत्र रोज़ याद रखना... "
            f"{tease_hi}...\n\n"
            f"[calm, steady] पहला... {m1_hi}... यह {b1_hi}...\n\n"
            f"[calm, steady] दूसरा... {m2_hi}... यह {b2_hi}...\n\n"
            f"[firm, powerful] तीसरा... {m3_hi}... यह {b3_hi}...\n\n"
            f"[warm, reverent] इसे अभी सेव करो... {share_hi}... और ऐसे ही मंत्रों के लिए पुराणिक टेल्स को फ़ॉलो करो... कमेंट में लिखो, {chant_hi}।"
        )

    t_save = round(dur - 2.6, 1)
    t_b2 = round(dur * (0.14 if fast_hook else 0.25), 1)
    t_b3 = round(dur * (0.41 if fast_hook else 0.48), 1)
    t_b4 = round(dur * (0.67 if fast_hook else 0.70), 1)
    hook_words = " ".join(hook_en.upper().split()[:4])

    beat_plan = (
        f"# 100K+ Winner Mantra Beat Map — {god_en} (0.0–{dur:.1f}s | 1080×1920 @ 30 FPS | {'FAST-HOOK' if fast_hook else 'STANDARD'})\n"
        f"- Focus Deity: **`[{god.upper()}]` ONLY** — prioritize **BREATHTAKING DIVINE FACES** + **3 completely different poses, expressions, camera angles & mood color ramps** across Mantras #1/#2/#3 (NEVER reuse the same standing pose!).\n"
        f"- Audio Texture Cues (add in CapCut/IG): `0.00s` soft temple bell (`-14 dB`) | `0.00–{dur:.1f}s` Tanpura/Om ambient bed (`-24 dB`) | `{t_b2:.1f}s` / `{t_b3:.1f}s` / `{t_b4:.1f}s` airy whoosh (`-18 dB`).\n"
        f"- 🎵 Instagram Audio Suggestion: {_get_ig_audio_suggestion(god_en)}\n"
        f"- Layout Locks: Top-safe hook `x=540px, y=240–320px` (`52–60px` bold, 1 `#F5D061` trigger word: `{hook_trigger}`) | "
        f"Crown clearance `0.85–0.90x`, `+60–70px` shift (`y>=380px`), **hide top pill on tight close-ups** | "
        f"Sleek translucent glass pill captions `x=540px, y=1350–1435px` over deeper scrim (`y=1220–1560px`) | Watermark `x=895px, y=1465px`.\n"
        f"- `0.0–0.8s` [HOOK — EXTREME *DARSHAN* FACE CLOSE-UP]: Large luminous backlit `{god_en}` face filling center stage (`0.88x`, `+65px` crown-safe), **Royal Indigo → Deep Plum** sky + rotating astrolabe halo, soulful lotus-almond eye contact (blink once), gentle breathing + hook `100%` opacity on Frame 0.\n"
        f"- `0.8–{t_b2:.1f}s` [PATTERN INTERRUPT]: Smooth subtle lean-in + golden halo pulse at **`0.8s`** (`1.06x`, slight head tilt `±2.5°`) to stop the swipe before `1.5s`.\n"
        f"- `{t_b2:.1f}–{t_b3:.1f}s` [01/03 — `{m1_en}` | SERENE *ABHAYA* BLESSING POSE]: **Mood: Sacred Forest Teal (`#0F3540 → #2E6F6D`)** over moonlit rippled water & pink-gold lotus. **Waist-up/Full-body front view**, calm compassionate half-smile, right palm raised gently into feathered `#F5D061` *Abhaya mudra* triggering expanding golden ripples.\n"
        f"- `{t_b3:.1f}–{t_b4:.1f}s` [02/03 — `{m2_en}` | DRAMATIC `3/4` SIDE-PROFILE FACE + ACTIVE PROP]: **Mood: Twilight Rose-Plum / Sunset Crimson** amidst drifting mountain clouds. **Smooth `3/4` face & shoulder turn (`±14°`, `1.14x` close push-in)** showing sculpted profile jawline, focused protective gaze, opposite hand extending/raising signature prop while 8–10 wavy hair ribbons flow behind.\n"
        f"- `{t_b4:.1f}–{t_save:.1f}s` [03/03 — `{m3_en}` | RADIANT SUNRISE POWER POSE + GLOWING SMILE]: **Mood: Warm Amber → Pale-Gold Sunrise (`#C9782F → #F5D061 → #FCE5A8`)** (soft rays `<=0.16` + cascading petals). **Tight-to-mid pull-back (`1.02x`)**, open heroic shoulders facing forward, gentle upward chin lift (`-2°`), warm radiant smile + blessing hand(s).\n"
        f"- `{t_save:.1f}–{dur:.1f}s` [SAVE CARD + STACKED OUTRO CTA]: Dim glowing divine halo smoothly to **`opacity: 0.28–0.32`** over `0.20s` FIRST, reveal translucent 3-row Save Card (`1. {m1_en}` / `2. {m2_en}` / `3. {m3_en}`) above particles (captions hidden) + stacked **`COMMENT: {chant}`** above & **`SHARE & FOLLOW`** below."
    )

    return {
        "topic": label,
        "deity": god,
        "emotion": emo_key,
        "combo_key": combo_key,
        "title": f"{god_en} Ke 3 Mantra: {label}",
        "duration_sec": str(dur),
        "hinglish_script": hinglish_script,
        "tts_script_hindi": tts_script_hindi,
        "beat_plan": beat_plan,
        "source": "local_preset",
    }


_LAST_GEMINI_ERROR: str = ""


def get_last_three_mantra_error() -> str:
    """Return the last Gemini fallback error reason (empty if last call succeeded)."""
    return _LAST_GEMINI_ERROR


def generate_three_mantra_gemini(
    topic: str,
    custom_topic: str,
    duration_sec: int,
    api_key: str,
    deity: str = "Auto-Rotate (All Gods)",
    used_deities: list[str] | None = None,
    seen_combos: set[str] | None = None,
    emotion: str = "Auto (Match Problem + Gemini)",
    model_name: str = "gemini-2.5-flash",
    fast_hook: bool = True,
    seen_problems: set[str] | None = None,
) -> dict[str, str] | None:
    """Real-time live Gemini 3-Mantra generator creating unlimited unique daily problems per Reel."""
    global _LAST_GEMINI_ERROR
    _LAST_GEMINI_ERROR = ""
    import datetime
    import json
    import os

    key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not key:
        return None
    dur = max(20, min(35, int(duration_sec)))
    now = datetime.datetime.now()
    day_ctx = now.strftime("%A, %B %d, %Y")
    nonce = _RNG.randint(100000, 999999)
    avoid_probs = ", ".join(list(seen_problems or set())[-30:]) or "None yet"

    if topic.startswith("Auto"):
        label = (
            "Pick ONE high-intent, immediately actionable daily devotional problem Indians search & save for "
            "(restless sleep / raat ko man shant na hona, sudden fear / achanak ghabrahat, "
            "bad dreams / bure sapne, negative energy at home, buri nazar protection, solo travel safety, "
            "sudden panic / overthinking, ghar ki barkat & debt relief, ruka hua kaam, anger control, "
            "exam/interview confidence, family health worry, morning peace). "
            "NO abstract therapy essays, NO relationship-guilt metaphors. "
            f"Do NOT repeat ANY of these recent problems: {avoid_probs}."
        )
    else:
        label = (custom_topic or "").strip() if topic == "Custom Topic..." else topic
    if not label:
        label = "Sudden Fear & Night Peace"

    # Weight Auto-Rotate toward proven high-reach protector/sleep/peace deities
    top_reach_gods = [
        "Kaal Bhairav", "Jagannath", "Krishna", "Durga", "Hanuman", "Shiva",
        "Rama", "Narasimha", "Kali", "Ganesha", "Lakshmi", "Shani",
    ]
    if deity and deity != "Auto-Rotate (All Gods)":
        god = deity
    else:
        used_g = set(used_deities or [])
        avail = [g for g in top_reach_gods if g in _DEITY_MANTRAS and g not in used_g]
        god = _RNG.choice(avail if avail else [g for g in top_reach_gods if g in _DEITY_MANTRAS])
    d_info = _DEITY_MANTRAS[god]
    chant = str(d_info["chant"])
    avoid = ", ".join(list(seen_combos or set())[-25:]) or "None yet"

    god_en, god_hi = _respect(god)
    emo_key = "Instant Relief & Protection"
    top50_hooks = [
        f"'{god_en} ko maante ho? Toh yeh 3 mantra yaad kar lo.' (2.1M-like devotion qualifier)",
        "'Sirf 3 baar suno — [clear daily benefit].' (1.2M & 670K repetition trigger)",
        "'Ghar se nikalne se pehle / Sone se pehle / Padhai se pehle / Nahate samay...' (1M-share ritual time anchor)",
        "'Sirf 7 second mein...' or '2 minute mein mann shant...' (fast-reward micro-ritual)",
        f"'Agar yeh reel aap tak pahunchi hai, toh samjho {god_en} ne aapko chuna hai.' (94.5K-like chosen hook)",
    ]
    chosen_hook_pattern = _RNG.choice(top50_hooks)
    try:
        from google import genai

        client = genai.Client(api_key=key)
        prompt = (
            f"Create ONE punchy, high-save {dur}s viral '@puranic._tales' 3-MANTRAS UTILITY REEL focused ONLY on {god_en} ({god_hi}).\n"
            f"Context: {day_ctx} | Seed: #{nonce}\n"
            f"Daily Problem: {label}\n"
            f"Use This Top-50 Viral Hook Pattern: {chosen_hook_pattern}\n"
            f"Do NOT repeat these previous sets: {avoid}\n\n"
            "STRICTLY COPY THE PROVEN TOP-50 INSTAGRAM MANTRA META (108K–2.1M LIKES, ZERO STORYTELLING, ZERO THERAPY LECTURES!):\n"
            "Example A (2.1M likes, 485K shares): 'Hanuman Ji ko maante ho? Toh yeh mantra yaad kar lo... Exam ho ya ruka kaam... Us dost ko bhejo jiska exam aa raha hai!'\n"
            "Example B (1M likes, 1M shares): 'Ghar se nikalne se pehle zaroor sunein Mahadev ka yeh chamatkari mantra!'\n"
            "Example C (851K views / 108K likes): 'Raat ko man shant nahi rehta? Sone se pehle Shri Krishna Ji ke yeh 3 naam bolein.'\n"
            "Example D (575K views): 'Achanak darr ya bechaini? Shri Kaal Bhairav Ji ke 3 chhote mantra.'\n\n"
            "HARD RULES:\n"
            f"- ALWAYS address the deity with respect: '{god_en}' / '{god_hi}'.\n"
            "- TOTAL LENGTH: 45–60 words max (fast 18–24s rewatch loop!).\n"
            "- Line 1 = crisp 4–10 word desi Hinglish hook (NO English jargon like Panic/Overthinking, NO backstory, NO therapy lectures!).\n"
            f"- Exactly 3 short authentic chantable mantras/names of {god_en}, EACH with a 3–6 word concrete benefit ('...ke liye').\n"
            f"- Use a SPECIFIC-PERSON share CTA (e.g. 'Us dost ko bhejo jiska exam aa raha hai' / 'Us apne ko bhejo jiski fikar hai') + 'Save karo, kaam aayega. Comment: {chant.title()}.'\n"
            "- `hinglish_script`: 100% Roman Hinglish (no Devanagari, no bracket tags).\n"
            "- `tts_script_hindi`: STRICTLY 100% DEVANAGARI HINDI outside [bracket] emotion tags ([urgent, intriguing], [calm, steady], [firm, powerful], [warm, reverent]).\n"
            "Return STRICT JSON with keys: topic (short 3-5w problem name), title (e.g. 'Shri Kaal Bhairav Ji Ke 3 Mantra: Achanak Darr'), "
            "hinglish_script, tts_script_hindi, "
            "beat_plan (compact 1080x1920 timeline, x=540px, y=260-380px hook, y=420-1260px clear center, y=1300-1380px captions, final 2.6s 3-row Save Card)."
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
        for m in candidates:
            try:
                resp = client.models.generate_content(model=m, contents=prompt)
                if resp and (resp.text or "").strip():
                    _LAST_GEMINI_ERROR = ""
                    break
            except Exception as exc:
                _LAST_GEMINI_ERROR = str(exc).splitlines()[0][:120]
                resp = None
                continue
        if resp is None:
            return None
        raw = (resp.text or "").strip().strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
        data = json.loads(raw)
        if isinstance(data, dict) and data.get("hinglish_script") and data.get("tts_script_hindi"):
            t_save = round(dur - 2.6, 1)
            t_b2 = round(dur * (0.14 if fast_hook else 0.25), 1)
            t_b3 = round(dur * (0.41 if fast_hook else 0.48), 1)
            t_b4 = round(dur * (0.67 if fast_hook else 0.70), 1)
            locked_beat_plan = (
                f"# 100K+ Winner Mantra Beat Map — {god_en} (0.0–{dur:.1f}s | 1080×1920 @ 30 FPS)\n"
                f"- Focus Deity: **`[{god.upper()}]` ONLY** — prioritize **BREATHTAKING DIVINE FACES** + **3 completely different poses, expressions, camera angles & mood color ramps**.\n"
                f"- 🎵 Instagram Audio Suggestion: {_get_ig_audio_suggestion(god_en)}\n"
                f"- `0.0–0.8s` [HOOK — EXTREME *DARSHAN* FACE CLOSE-UP]: Large luminous backlit `{god_en}` face (`0.85–0.90x`, `+60–70px` crown-safe, **top pill hidden**), **Royal Indigo → Deep Plum** sky + rotating astrolabe halo, direct soulful gaze & blink.\n"
                f"- `0.8–{t_b2:.1f}s` [PATTERN INTERRUPT]: Subtle lean-in + golden halo pulse (`1.06x`, head tilt `±2.5°`).\n"
                f"- `{t_b2:.1f}–{t_b3:.1f}s` [01/03 — SERENE *ABHAYA* BLESSING POSE]: **Mood: Sacred Forest Teal (`#0F3540 → #2E6F6D`)** over moonlit rippled water & lotus; calm front-facing face, gentle half-smile, right palm raised into feathered `#F5D061` *Abhaya mudra* + golden ripples.\n"
                f"- `{t_b3:.1f}–{t_b4:.1f}s` [02/03 — DRAMATIC `3/4` SIDE-PROFILE FACE + ACTIVE PROP]: **Mood: Twilight Rose-Plum / Sunset Crimson** in drifting clouds & mountains; smooth `±14°` `3/4` turn (`1.14x` close push-in), focused protective gaze, opposite hand extending signature prop + 8–10 wavy hair ribbons.\n"
                f"- `{t_b4:.1f}–{t_save:.1f}s` [03/03 — RADIANT SUNRISE POWER POSE]: **Mood: Warm Amber → Pale-Gold Sunrise (`#C9782F → #F5D061 → #FCE5A8`)** + cascading petals; open heroic shoulders facing forward (`1.02x`), upward chin lift (`-2°`), warm radiant smile & blessing hand(s).\n"
                f"- `{t_save:.1f}–{dur:.1f}s` [SAVE CARD + STACKED OUTRO CTA]: Dim halo smoothly to **`opacity: 0.28–0.32`**, reveal translucent 3-row Save Card above particles (captions hidden) + stacked **`COMMENT: {chant}`** above & **`SHARE & FOLLOW`** below."
            )
            return {
                "topic": str(data.get("topic") or data.get("title") or label[:50]),
                "deity": god,
                "combo_key": f"{god}::ai::{data.get('title', nonce)}",
                "title": str(data.get("title") or f"{god_en} Ke 3 Mantra: {label}"),
                "duration_sec": str(dur),
                "hinglish_script": str(data["hinglish_script"]).strip(),
                "tts_script_hindi": str(data["tts_script_hindi"]).strip(),
                "beat_plan": locked_beat_plan,
                "source": "gemini_ai",
            }
    except Exception as exc:
        _LAST_GEMINI_ERROR = str(exc).splitlines()[0][:120]
        return None
    return None
