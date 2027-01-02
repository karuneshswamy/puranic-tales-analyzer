"""Unlimited, non-repeating Viral Storytelling Reel generator based on Top-27+ Instagram Reels study."""

from __future__ import annotations

import json
import pathlib
import random
import re
import time
from typing import Any

USED_VIRAL_STORIES_PATH = pathlib.Path(__file__).resolve().parent.parent / "data" / "used_viral_stories.json"

VIRAL_ARCHETYPE_AUTO = "Auto (Best Viral Archetype Rotate)"

VIRAL_ARCHETYPES: list[str] = [
    VIRAL_ARCHETYPE_AUTO,
    "Moral Dilemma / Karmic Twist (2.6M–3.3M)",
    "Untold 'Why' Backstory + Source (265K–1.3M)",
    "Epic Climax / 'What If' Spectacle (77K–5.7M)",
    "Deity POV / Emotional Confession (58K–1.6M)",
    "Dark Afterlife / Garud Puran Lore (509K)",
    "Counter-Intuitive Philosophy / Myth-Buster (27K+)",
    "Serialized Daily Challenge (Day X/365)",
]

_ARCHETYPE_META: dict[str, dict[str, str]] = {
    "Moral Dilemma / Karmic Twist (2.6M–3.3M)": {
        "hook_rule": "Open with an impossible sacrifice or binary cliffhanger ('[Deity] ne maanga [precious thing] — Diya ya Nahi?').",
        "visual": "Bright 2D hand-painted/shadow-puppetry style. Top yellow torn-paper headline pill + bottom white contrast pill. Expressive close-ups.",
        "cta": "End with a moral debate question ('Batao: Sahi kiya ya galat? Comment mein likhein!').",
        "audio": "Emotional orchestral / flute tension build",
        "ig_audio": "Hai Katha Sangram Ki (Orchestral/Instrumental) OR Krishna Flute Sad — search 'Mahabharat theme flute' (keep at 12–15% under VO)",
    },
    "Untold 'Why' Backstory + Source (265K–1.3M)": {
        "hook_rule": "Frame a lesser-known character or moment as a 'Why?' or 'Kaun tha?' mystery ('[Hero] ne [shocking choice] kyun kiya?').",
        "visual": "Moody painterly 2D or stitched-felt cutout aesthetic. Centered word-by-word gold active highlight. Grounded atmospheric depth.",
        "cta": "End with a reflective personal question + explicitly cite authentic SOURCE (Parva / Adhyaya / Kanda).",
        "audio": "Soft acoustic / reflective Indian instrumental",
        "ig_audio": "Twin Strings - Sufiyana Sham (Instrumental) OR Bansuri Meditation — search 'Indian flute emotional' (keep at 10–14% under VO)",
    },
    "Epic Climax / 'What If' Spectacle (77K–5.7M)": {
        "hook_rule": "Open at peak drama: vow-breaking, cosmic reveal, or 'What if [Deity A] was in [Epic B]?' moment.",
        "visual": "High-contrast cinematic widescreen/vertical scale contrast. Glowing aura, macro eye-reflection shot, zero cluttered UI chrome.",
        "cta": "End with an awe-inspiring comment chant/question ('Comment mein likhein: Jai Shri [Deity]').",
        "audio": "Grand orchestral battle/devotional swell (Hai Katha Sangram Ki vibe)",
        "ig_audio": "Hai Katha Sangram Ki (Star Plus Mahabharat) OR Aarambh Hai Prachand (Instrumental) — search 'Hai Katha Sangram Ki' (keep at 15–18% under VO)",
    },
    "Deity POV / Emotional Confession (58K–1.6M)": {
        "hook_rule": "Open in raw first-person vulnerability addressing the deity directly ('[Deity]... main [sacred truth] bhool gaya hoon.').",
        "visual": "Intimate macro close-up (tears, glowing reflection inside iris, luminous Abhay mudra). Soft ambient dusk-to-gold color arc.",
        "cta": "End with a specific-person share CTA ('Us insaan ko bhejo jise aaj is shanti ki zaroorat hai.').",
        "audio": "Slow ambient flute / soft piano",
        "ig_audio": "Achyutam Keshavam (Slowed/Lofi Flute) OR Krishna Flute Peaceful — search 'Krishna flute lofi' (keep at 10–12% under VO)",
    },
    "Dark Afterlife / Garud Puran Lore (509K)": {
        "hook_rule": "Use a numbered forbidden/unseen lore hook ('[Granth] ke [Number] [shocking secrets]!' — e.g., 16 nagar, 9 dwar, 13th day).",
        "visual": "Dark maroon radial starburst + 2D articulated puppet figures + top pill badge ('Rochak Katha • Garud Puran') + bright gold active word.",
        "cta": "End with a tradition/family poll question ('Kya aapke ghar mein yeh hota hai? Comment mein batayein!').",
        "audio": "Deep temple drone + subtle bell echo",
        "ig_audio": "Om Namah Shivaya (Deep Chanting/Drone) OR Shiv Tandav (Slow Ambient) — search 'temple om drone ambient' (keep at 12–15% under VO)",
    },
    "Counter-Intuitive Philosophy / Myth-Buster (27K+)": {
        "hook_rule": "Challenge a ritual everyone does blindly ('Bhagwan ko kisi cheez ki kami nahi... phir roz puja kyun?').",
        "visual": "Soft pastel devotional 2D illustration on radiant sky/lotus backdrop with top dark-gold diamond pill.",
        "cta": "End with a save reminder + follow nudge ('Save kar lo taaki jab bhi mann bhatke, yaad rahe.').",
        "audio": "Warm calm bansuri / tanpura",
        "ig_audio": "Namo Namo (Instrumental / Flute) OR Tanpura + Bansuri Peaceful — search 'bansuri peaceful morning' (keep at 10–14% under VO)",
    },
    "Serialized Daily Challenge (Day X/365)": {
        "hook_rule": "Frame as a habit/episode anchor ('Day 1/365 of [Text]' or 'Episode 1 — [21-day Sankalp]').",
        "visual": "Minimalist editorial poster layout, crisp white/cream canvas or temple arch, calm lotus/feather peek, clean subtitle spacing.",
        "cta": "End with commitment keyword CTA ('Aaj se shuru kar rahe ho? Comment mein likho: DIN 1').",
        "audio": "Peaceful morning flute instrumental",
        "ig_audio": "Krishna Flute Morning (Hariprasad Chaurasia style) OR Om Dhun Instrumental — search 'morning krishna flute' (keep at 10–12% under VO)",
    },
}

_VIRAL_STORY_BANK: list[dict[str, str]] = [
    {
        "title": "Barbarik Ka Sheesh Daan: Sahi Tha Ya Galat?",
        "deity": "Krishna",
        "archetype": "Moral Dilemma / Karmic Twist (2.6M–3.3M)",
        "source_ref": "Skanda Purana (Kaumarika Khanda) / Folk Mahabharata",
        "hinglish_script": (
            "Mahabharat yuddh se pehle Shri Krishna ne Barbarik se uska sheesh maang liya... diya ya nahi?\n"
            "Barbarik ke paas sirf teen baan the jo ek pal mein poora yuddh khatam kar sakte the.\n"
            "Par uska vachan tha — woh hamesha haarne wale ki taraf se ladega.\n"
            "Agar woh kauravon ki taraf se ladta, toh dharma haar jaata.\n"
            "Isliye yuddh rokne ke liye Shri Krishna ne Brahmin bankar uska sheesh daan maang liya.\n"
            "Barbarik ne bina ek sawaal kiye apna sar arpit kar diya — aur aaj duniya unhe Khatu Shyam ke roop mein poojti hai.\n"
            "Batao: Kya yeh sacrifice sahi tha? Comment mein apni raay likho!"
        ),
        "tts_script_hindi": (
            "महाभारत युद्ध से पहले श्री कृष्ण ने बर्बरीक से उसका शीश माँग लिया... दिया या नहीं?\n"
            "बर्बरीक के पास सिर्फ़ तीन बाण थे जो एक पल में पूरा युद्ध ख़त्म कर सकते थे।\n"
            "पर उसका वचन था — वह हमेशा हारने वाले की तरफ़ से लड़ेगा।\n"
            "अगर वह कौरवों की तरफ़ से लड़ता, तो धर्म हार जाता।\n"
            "इसलिए युद्ध रोकने के लिए श्री कृष्ण ने ब्राह्मण बनकर उसका शीश दान माँग लिया।\n"
            "बर्बरीक ने बिना एक सवाल किए अपना सर अर्पित कर दिया — और आज दुनिया उन्हें खाटू श्याम के रूप में पूजती है।\n"
            "बताओ: क्या यह बलिदान सही था? कमेंट में अपनी राय लिखो!"
        ),
        "cta_word": "Jai Khatu Shyam",
    },
    {
        "title": "Yudhishthir Ne Kutte Ke Liye Swarg Kyun Thukraya?",
        "deity": "Yudhishthir",
        "archetype": "Untold 'Why' Backstory + Source (265K–1.3M)",
        "source_ref": "Mahabharata: Mahaprasthanika Parva, Book 17",
        "hinglish_script": (
            "Yudhishthir ne ek kutte ke liye swarg ka darwaza kyun thukra diya?\n"
            "Himalaya ki barf mein ek-ek karke Draupadi aur chaaron bhai girte gaye.\n"
            "Aakhir mein Yudhishthir ke saath sirf ek bejubaan kutta bacha.\n"
            "Jab Indra Dev rath lekar aaye, unhone kaha — tum swarg aa sakte ho, par yeh kutta nahi.\n"
            "Yudhishthir ne turant mana kar diya: jo mera saath akhiri saans tak de, use chhod kar main swarg bhi nahi lunga.\n"
            "Tabhi woh kutta swayam Dharma Dev mein badal gaya — unhone bas Yudhishthir ki wafadari ki pariksha li thi.\n"
            "Aapki zindagi mein woh kaun hai jo aakhir tak saath chalega? Comment mein naam ya Jai Dharma Dev likho."
        ),
        "tts_script_hindi": (
            "युधिष्ठिर ने एक कुत्ते के लिए स्वर्ग का दरवाज़ा क्यों ठुकरा दिया?\n"
            "हिमालय की बर्फ़ में एक-एक करके द्रौपदी और चारों भाई गिरते गए।\n"
            "आख़िर में युधिष्ठिर के साथ सिर्फ़ एक बेज़ुबान कुत्ता बचा।\n"
            "जब इंद्र देव रथ लेकर आए, उन्होंने कहा — तुम स्वर्ग आ सकते हो, पर यह कुत्ता नहीं।\n"
            "युधिष्ठिर ने तुरंत मना कर दिया: जो मेरा साथ आख़िरी साँस तक दे, उसे छोड़ कर मैं स्वर्ग भी नहीं लूँगा।\n"
            "तभी वह कुत्ता स्वयं धर्म देव में बदल गया — उन्होंने बस युधिष्ठिर की वफ़ादारी की परीक्षा ली थी।\n"
            "आपकी ज़िंदगी में वह कौन है जो आख़िर तक साथ चलेगा? कमेंट में नाम या जय धर्म देव लिखो।"
        ),
        "cta_word": "Jai Dharma Dev",
    },
    {
        "title": "Jatayu Ka Bhai Sampati: Suraj Ne Pankh Kyun Jalaye?",
        "deity": "Rama",
        "archetype": "Untold 'Why' Backstory + Source (265K–1.3M)",
        "source_ref": "Valmiki Ramayana: Kishkindha Kanda, Sarga 58",
        "hinglish_script": (
            "Jatayu ka bhai kaun tha, jiske pankh swayam Suraj ne jala diye?\n"
            "Jawaani mein dono bhaiyon ne Suraj tak udne ki shart lagayi.\n"
            "Jab Jatayu Suraj ki tej garmi se jalne laga, tab bade bhai Sampati ne apne pankh phaila kar use dhaanp liya.\n"
            "Chhota bhai bach gaya, par Sampati ke dono pankh hamesha ke liye rakh ho gaye.\n"
            "Saalon baad, jab Sita Mata ki khoj mein vanar sena haar chuki thi, tabhi andhe-laachar Sampati ne apni tez nazron se Lanka ki disha batayi.\n"
            "Ek sache bhai ke tyaag ne hi Shri Ram ko Sita tak pahunchaya.\n"
            "Us bhai ya behen ko bhejo jo hamesha aapke liye dhaal ban kar khada raha!"
        ),
        "tts_script_hindi": (
            "जटायु का भाई कौन था, जिसके पंख स्वयं सूरज ने जला दिए?\n"
            "जवानी में दोनों भाइयों ने सूरज तक उड़ने की शर्त लगाई।\n"
            "जब जटायु सूरज की तेज़ गर्मी से जलने लगा, तब बड़े भाई सम्पाती ने अपने पंख फैला कर उसे ढाँप लिया।\n"
            "छोटा भाई बच गया, पर सम्पाती के दोनों पंख हमेशा के लिए राख हो गए।\n"
            "सालों बाद, जब सीता माता की खोज में वानर सेना हार चुकी थी, तभी असहाय सम्पाती ने अपनी तेज़ नज़रों से लंका की दिशा बताई।\n"
            "एक सच्चे भाई के त्याग ने ही श्री राम को सीता तक पहुँचाया।\n"
            "उस भाई या बहन को भेजो जो हमेशा आपके लिए ढाल बन कर खड़ा रहा!"
        ),
        "cta_word": "Jai Shri Ram",
    },
    {
        "title": "Jab Shri Krishna Ne Tod Di Apni Sabse Badi Pratigya",
        "deity": "Krishna",
        "archetype": "Epic Climax / 'What If' Spectacle (77K–5.7M)",
        "source_ref": "Mahabharata: Bhishma Parva, Adhyaya 59",
        "hinglish_script": (
            "Shri Krishna ne apni hi kasam kyun tod di?\n"
            "Kurukshetra ke maidan mein Krishna ne vachan liya tha — main yuddh mein shastra nahi uthaunga.\n"
            "Par jab Bhishma Pitamah ke baanon ne Arjun ko lahu-luhan kar diya, aur Arjun ek pal ke liye hichkichaye...\n"
            "Tab bhakt ki raksha ke liye Bhagwan ko apni pratigya yaad nahi rahi.\n"
            "Toota hua rath ka pahiya Sudarshan Chakra ki tarah uthakar woh Bhishma ki taraf daud pade.\n"
            "Us din Krishna ne duniya ko sikhaya — mere vachan se bhi bada mere bhakt ka bharosa hai.\n"
            "Bhagwan par vishwas hai toh comment mein likho: Jai Shri Krishna!"
        ),
        "tts_script_hindi": (
            "श्री कृष्ण ने अपनी ही क़सम क्यों तोड़ दी?\n"
            "कुरुक्षेत्र के मैदान में कृष्ण ने वचन लिया था — मैं युद्ध में शस्त्र नहीं उठाऊँगा।\n"
            "पर जब भीष्म पितामह के बाणों ने अर्जुन को लहूलुहान कर दिया, और अर्जुन एक पल के लिए हिचकिचाए...\n"
            "तब भक्त की रक्षा के लिए भगवान को अपनी प्रतिज्ञा याद नहीं रही।\n"
            "टूटा हुआ रथ का पहिया सुदर्शन चक्र की तरह उठाकर वे भीष्म की तरफ़ दौड़ पड़े।\n"
            "उस दिन कृष्ण ने दुनिया को सिखाया — मेरे वचन से भी बड़ा मेरे भक्त का भरोसा है।\n"
            "भगवान पर विश्वास है तो कमेंट में लिखो: जय श्री कृष्ण!"
        ),
        "cta_word": "Jai Shri Krishna",
    },
    {
        "title": "Keshav... Main Gita Bhool Gaya Hoon",
        "deity": "Krishna",
        "archetype": "Deity POV / Emotional Confession (58K–1.6M)",
        "source_ref": "Mahabharata: Ashvamedhika Parva (Anugita), Book 14",
        "hinglish_script": (
            "Keshav... main Gita bhool gaya hoon.\n"
            "Yuddh khatam hone ke baad ek din Arjun ne dheemi aawaaz mein Krishna se yeh kaha.\n"
            "Jis gyaan ke liye Bhagwan ne apna Viraat Roop dikhaya, Arjun ko laga woh shabd uske mann se phisal gaye hain.\n"
            "Krishna muskuraye aur bole — chinta mat kar, Parth. Jab mann darr mein hota hai, tab har gyaan bhool jaata hai.\n"
            "Zindagi mein hum bhi sab jaante hue bhi musibat ke waqt toot jaate hain.\n"
            "Tab khud ko koso mat — bas ek pal ruk kar apni saans ko shaant karo aur phir se utho.\n"
            "Us dost ko bhejo jo aaj sab samajhte hue bhi andar se thaka hua hai."
        ),
        "tts_script_hindi": (
            "केशव... मैं गीता भूल गया हूँ।\n"
            "युद्ध ख़त्म होने के बाद एक दिन अर्जुन ने धीमी आवाज़ में कृष्ण से यह कहा।\n"
            "जिस ज्ञान के लिए भगवान ने अपना विराट रूप दिखाया, अर्जुन को लगा वे शब्द उसके मन से फिसल गए हैं।\n"
            "कृष्ण मुस्कुराए और बोले — चिंता मत कर, पार्थ। जब मन डर में होता है, तब हर ज्ञान भूल जाता है।\n"
            "ज़िंदगी में हम भी सब जानते हुए भी मुसीबत के वक़्त टूट जाते हैं।\n"
            "तब ख़ुद को कोसो मत — बस एक पल रुक कर अपनी साँस को शांत करो और फिर से उठो।\n"
            "उस दोस्त को भेजो जो आज सब समझते हुए भी अंदर से थका हुआ है।"
        ),
        "cta_word": "Radhe Radhe",
    },
    {
        "title": "Marne Ke Baad Aatma Ke 16 Nagar: Garud Puran Rahasya",
        "deity": "Vishnu",
        "archetype": "Dark Afterlife / Garud Puran Lore (509K)",
        "source_ref": "Garuda Purana: Preta Kalpa (Saroddhara), Adhyaya 2",
        "hinglish_script": (
            "Marne ke baad aatma kin 16 nagaron se guzarti hai?\n"
            "Garud Puran ke anusaar, mrityu ke 13 din baad aatma ek saal ki lambi yatra par nikalti hai.\n"
            "Is raaste mein uske ache aur bure karmon ka hisaab 16 alag-alag nagaron mein hota hai.\n"
            "Sabse pehla nagar hai Yamya, jahan jhoot aur ahankar ko chhupaya nahi ja sakta.\n"
            "Koi sona-chandi ya naam-shohrat wahan kaam nahi aata — sirf aapke daan, daya aur sacchai saath chalti hai.\n"
            "Isliye Garud Puran darrane ke liye nahi, balki aaj ka jeevan sudharne ke liye likha gaya hai.\n"
            "Kya aapke ghar mein masik shradh ya daan hota hai? Comment mein batayein!"
        ),
        "tts_script_hindi": (
            "मरने के बाद आत्मा किन 16 नगरों से गुज़रती है?\n"
            "गरुड़ पुराण के अनुसार, मृत्यु के 13 दिन बाद आत्मा एक साल की लंबी यात्रा पर निकलती है।\n"
            "इस रास्ते में उसके अच्छे और बुरे कर्मों का हिसाब 16 अलग-अलग नगरों में होता है।\n"
            "सबसे पहला नगर है याम्य, जहाँ झूठ और अहंकार को छुपाया नहीं जा सकता।\n"
            "कोई सोना-चाँदी या नाम-शोहरत वहाँ काम नहीं आता — सिर्फ़ आपके दान, दया और सच्चाई साथ चलती है।\n"
            "इसलिए गरुड़ पुराण डराने के लिए नहीं, बल्कि आज का जीवन सुधारने के लिए लिखा गया है।\n"
            "क्या आपके घर में मासिक श्राद्ध या दान होता है? कमेंट में बताइए!"
        ),
        "cta_word": "Om Namo Narayanaya",
    },
    {
        "title": "Bhagwan Ko Kisi Cheez Ki Kami Nahi... Phir Roz Puja Kyun?",
        "deity": "Vishnu",
        "archetype": "Counter-Intuitive Philosophy / Myth-Buster (27K+)",
        "source_ref": "Bhagavad Gita: Chapter 9, Shloka 26",
        "hinglish_script": (
            "Bhagwan ko kisi cheez ki kami nahi... phir hum roz puja kyun karte hain?\n"
            "Kya ek diya jalane se suraj ki roshni badhti hai? Nahi.\n"
            "Kya ek phool chadhane se srishti ke maalik ameer hote hain? Bilkul nahi.\n"
            "Asal mein Gita ke nauvein adhyaya mein Krishna kehte hain — mujhe bas ek patta, phool ya prem bhara jal chahiye.\n"
            "Puja Bhagwan ko khush karne ke liye nahi, balki apne bikhre hue mann ko shant aur ahankar se mukt karne ke liye hoti hai.\n"
            "Jab aap haath jodte ho, tab aap duniya ko nahi — apni chintaon ko unke hawale kar dete ho.\n"
            "Save kar lo taaki jab bhi mann bhatke, yeh sach yaad rahe!"
        ),
        "tts_script_hindi": (
            "भगवान को किसी चीज़ की कमी नहीं... फिर हम रोज़ पूजा क्यों करते हैं?\n"
            "क्या एक दिया जलाने से सूरज की रोशनी बढ़ती है? नहीं।\n"
            "क्या एक फूल चढ़ाने से सृष्टि के मालिक अमीर होते हैं? बिल्कुल नहीं।\n"
            "असल में गीता के नौवें अध्याय में कृष्ण कहते हैं — मुझे बस एक पत्ता, फूल या प्रेम भरा जल चाहिए।\n"
            "पूजा भगवान को ख़ुश करने के लिए नहीं, बल्कि अपने बिखरे हुए मन को शांत और अहंकार से मुक्त करने के लिए होती है।\n"
            "जब आप हाथ जोड़ते हो, तब आप दुनिया को नहीं — अपनी चिंताओं को उनके हवाले कर देते हो।\n"
            "सेव कर लो ताकि जब भी मन भटके, यह सच याद रहे!"
        ),
        "cta_word": "Har Har Mahadev",
    },
    {
        "title": "Day 1/365 of Bhagavad Gita: Karm Par Adhikaar",
        "deity": "Krishna",
        "archetype": "Serialized Daily Challenge (Day X/365)",
        "source_ref": "Bhagavad Gita: Chapter 2, Shloka 47",
        "hinglish_script": (
            "Day 1 of 365 — Bhagavad Gita ka ek shloka jo aapka stress khatam kar dega.\n"
            "Karmanye vadhikaraste ma phaleshu kadachana.\n"
            "Hum din bhar isi baat se pareshan rehte hain — mera kya hoga, log kya kahenge, result aayega ya nahi.\n"
            "Par Shri Krishna seedha kehte hain — sirf apna aaj ka kaam poori imaandari se karo.\n"
            "Result ke baare mein zyada sochna aapke haath mein nahi, par aapki mehnat aapke haath mein hai.\n"
            "Aaj sirf itna sankalp lo: main result ka bojh chhod kar apne kaam par focus karunga.\n"
            "Agar kal Day 2 dekhna chahte ho, toh comment mein likho: DIN 1!"
        ),
        "tts_script_hindi": (
            "डे 1 ऑफ़ 365 — भगवद गीता का एक श्लोक जो आपका तनाव ख़त्म कर देगा।\n"
            "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।\n"
            "हम दिन भर इसी बात से परेशान रहते हैं — मेरा क्या होगा, लोग क्या कहेंगे, रिज़ल्ट आएगा या नहीं।\n"
            "पर श्री कृष्ण सीधा कहते हैं — सिर्फ़ अपना आज का काम पूरी ईमानदारी से करो।\n"
            "रिज़ल्ट के बारे में ज़्यादा सोचना आपके हाथ में नहीं, पर आपकी मेहनत आपके हाथ में है।\n"
            "आज सिर्फ़ इतना संकल्प लो: मैं रिज़ल्ट का बोझ छोड़ कर अपने काम पर फ़ोकस करूँगा।\n"
            "अगर कल डे 2 देखना चाहते हो, तो कमेंट में लिखो: दिन 1!"
        ),
        "cta_word": "DIN 1",
    },
    {
        "title": "Jab Yamraj Bhi Hanuman Ji Ke Aage Chup Ho Gaye",
        "deity": "Hanuman",
        "archetype": "Moral Dilemma / Karmic Twist (2.6M–3.3M)",
        "source_ref": "Uttara Kanda (Regional / Folk Ramayana Tradition)",
        "hinglish_script": (
            "Mrityu bhi Shri Ram tak nahi pahunch paayi — kyunki darwaze par Hanuman Ji khade the.\n"
            "Jab Shri Ram ka dharti par samay poora hua, toh Kala Dev ko andar aane se darr lag raha tha.\n"
            "Tab Shri Ram ne jaan-bujh kar apni anguthi farsh ki ek darar mein gira di aur Hanuman Ji se use laane ko kaha.\n"
            "Hanuman Ji sookshma roop lekar Patal Lok pahunche, jahan unhe anguthiyon ka ek poora pahaad mila.\n"
            "Vasuki Naag muskuraye — har yug mein ek Ram aate hain, unki anguthi girti hai, aur ek Hanuman use dhoondhne aate hain.\n"
            "Ussi pal samay ne apna kaam kiya — par bhakti amar ho gayi.\n"
            "Batao: kya yeh Ram Ji ki sabse gehri leela thi? Comment mein likhein: Jai Shri Ram!"
        ),
        "tts_script_hindi": (
            "मृत्यु भी श्री राम तक नहीं पहुँच पाई — क्योंकि दरवाज़े पर हनुमान जी खड़े थे।\n"
            "जब श्री राम का धरती पर समय पूरा हुआ, तो काल देव को अंदर आने से डर लग रहा था।\n"
            "तब श्री राम ने जान-बूझकर अपनी अंगूठी फ़र्श की एक दरार में गिरा दी और हनुमान जी से उसे लाने को कहा।\n"
            "हनुमान जी सूक्ष्म रूप लेकर पाताल लोक पहुँचे, जहाँ उन्हें अंगूठियों का एक पूरा पहाड़ मिला।\n"
            "वासुकी नाग मुस्कुराए — हर युग में एक राम आते हैं, उनकी अंगूठी गिरती है, और एक हनुमान उसे ढूँढ़ने आते हैं।\n"
            "उसी पल समय ने अपना काम किया — पर भक्ति अमर हो गई।\n"
            "बताओ: क्या यह राम जी की सबसे गहरी लीला थी? कमेंट में लिखें: जय श्री राम!"
        ),
        "cta_word": "Jai Shri Ram",
    },
    {
        "title": "Karna Ka Antim Sanskar Krishna Ki Hatheli Par Kyun Hua?",
        "deity": "Krishna",
        "archetype": "Untold 'Why' Backstory + Source (265K–1.3M)",
        "source_ref": "Folk Mahabharata Tradition (Daanveer Karna)",
        "hinglish_script": (
            "Jis Karna ko poori zindagi kisi ne apnaya nahi, uski chita Bhagwan ki hatheli par kyun jali?\n"
            "Yuddh ke baad jab Shri Krishna ne Karna se uski antim iccha poochi, toh woh bola — mujhe sirf aisi jagah jalana jahan koi paap na hua ho.\n"
            "Bhagwan ne dharti ke kone-kone mein dekha, par aisi koi jagah nahi mili jo shuddh aur nishpaap ho.\n"
            "Tab swayam Shri Krishna ne Karna ko apni hatheli par rakha aur uska antim sanskar karwaya.\n"
            "Duniya ne Karna ko sirf jaat aur galti se tola, par Bhagwan ne uske daan aur dil ko dekha.\n"
            "Jab sab aapka saath chhod dein, tab yaad rakhna — sahi insaaf upar wala karta hai.\n"
            "Comment mein likhein: Jai Shri Krishna!"
        ),
        "tts_script_hindi": (
            "जिस कर्ण को पूरी ज़िंदगी किसी ने अपनाया नहीं, उसकी चिता भगवान की हथेली पर क्यों जली?\n"
            "युद्ध के बाद जब श्री कृष्ण ने कर्ण से उसकी अंतिम इच्छा पूछी, तो वह बोला — मुझे सिर्फ़ ऐसी जगह जलाना जहाँ कोई पाप न हुआ हो।\n"
            "भगवान ने धरती के कोने-कोने में देखा, पर ऐसी कोई जगह नहीं मिली जो शुद्ध और निष्पाप हो।\n"
            "तब स्वयं श्री कृष्ण ने कर्ण को अपनी हथेली पर रखा और उसका अंतिम संस्कार करवाया।\n"
            "दुनिया ने कर्ण को सिर्फ़ जात और ग़लती से तौला, पर भगवान ने उसके दान और दिल को देखा।\n"
            "जब सब आपका साथ छोड़ दें, तब याद रखना — सही इंसाफ़ ऊपर वाला करता है।\n"
            "कमेंट में लिखें: जय श्री कृष्ण!"
        ),
        "cta_word": "Jai Shri Krishna",
    },
    {
        "title": "Narasimha Avatar Ka Rahasya: Na Din Na Raat",
        "deity": "Narasimha",
        "archetype": "Epic Climax / 'What If' Spectacle (77K–5.7M)",
        "source_ref": "Srimad Bhagavatam: Canto 7, Chapter 8",
        "hinglish_script": (
            "Hiranyakashipu ne socha — maine bhagwan se bhi bachne ka vardaan le liya!\n"
            "Na din mein marunga na raat mein, na ghar ke andar na bahar, na insaan se na jaanwar se, na astra se na shastra se.\n"
            "Par jab usne chhote se Prahlad se poochha — kahan hai tera Bhagwan?\n"
            "Tab sandhya ke samay, darwaze ki dehleez par, patthar ke khambhe se swayam Shri Narasimha Dev pragat hue.\n"
            "Aadha manushya, aadha singh — apni jangh par rakh kar, apne nakhon se unhone ahankar ka ant kar diya.\n"
            "Yaad rakhna: jahan vishwas sacha hota hai, wahan har vardaan chhota pad jaata hai.\n"
            "Comment mein likhein: Jai Shri Narasimha!"
        ),
        "tts_script_hindi": (
            "हिरण्यकशिपु ने सोचा — मैंने भगवान से भी बचने का वरदान ले लिया!\n"
            "न दिन में मरूँगा न रात में, न घर के अंदर न बाहर, न इंसान से न जानवर से, न अस्त्र से न शस्त्र से।\n"
            "पर जब उसने छोटे से प्रह्लाद से पूछा — कहाँ है तेरा भगवान?\n"
            "तब संध्या के समय, दरवाज़े की दहलीज़ पर, पत्थर के खंभे से स्वयं श्री नृसिंह देव प्रकट हुए।\n"
            "आधा मनुष्य, आधा सिंह — अपनी जाँघ पर रख कर, अपने नाखूनों से उन्होंने अहंकार का अंत कर दिया।\n"
            "याद रखना: जहाँ विश्वास सच्चा होता है, वहाँ हर वरदान छोटा पड़ जाता है।\n"
            "कमेंट में लिखें: जय श्री नृसिंह!"
        ),
        "cta_word": "Jai Shri Narasimha",
    },
    {
        "title": "Mahadev... Mera Mann Itna Ashant Kyun Hai?",
        "deity": "Shiva",
        "archetype": "Deity POV / Emotional Confession (58K–1.6M)",
        "source_ref": "Shiva Purana (Vairagya & Dhyana Tradition)",
        "hinglish_script": (
            "Mahadev... sab kuch hone ke baad bhi mera mann itna ashant kyun hai?\n"
            "Jab aapka dhyan bhatakta hai, tab aap sochte ho ki zindagi mein kuch kami hai.\n"
            "Par zara Kailash par baithe Shiva ko dekho — unke paas na sona hai, na mahal, na koi shohrat.\n"
            "Phir bhi unke chehre par poori duniya ki sabse gehri shanti hai.\n"
            "Kyunki shanti kisi cheez ke milne se nahi, balki bewajah ki daud rokne se aati hai.\n"
            "Aaj bas teen gehri saansein lo aur bol do — Har Har Mahadev.\n"
            "Us insaan ko bhejo jo aaj chupchaap bahut stress utha raha hai."
        ),
        "tts_script_hindi": (
            "महादेव... सब कुछ होने के बाद भी मेरा मन इतना अशांत क्यों है?\n"
            "जब आपका ध्यान भटकता है, तब आप सोचते हो कि ज़िंदगी में कुछ कमी है।\n"
            "पर ज़रा कैलाश पर बैठे शिव को देखो — उनके पास न सोना है, न महल, न कोई शोहरत।\n"
            "फिर भी उनके चेहरे पर पूरी दुनिया की सबसे गहरी शांति है।\n"
            "क्योंकि शांति किसी चीज़ के मिलने से नहीं, बल्कि बेवजह की दौड़ रोकने से आती है।\n"
            "आज बस तीन गहरी साँसें लो और बोल दो — हर हर महादेव।\n"
            "उस इंसान को भेजो जो आज चुपचाप बहुत तनाव उठा रहा है।"
        ),
        "cta_word": "Har Har Mahadev",
    },
    {
        "title": "Garud Puran: Mrityu Se Pehle Aatma Ko Kya Dikhta Hai?",
        "deity": "Vishnu",
        "archetype": "Dark Afterlife / Garud Puran Lore (509K)",
        "source_ref": "Garuda Purana: Preta Kalpa, Adhyaya 1",
        "hinglish_script": (
            "Garud Puran ke anusaar, insaan ke antim palon mein kya hota hai?\n"
            "Antim samay mein aawaaz dheemi pad jaati hai, par kano se sunne aur yaadon ka silsila chalta rehta hai.\n"
            "Tab insaan ko apni poori zindagi ek chhote se darpan ki tarah ek pal mein dikhai deti hai.\n"
            "Jo log ahankar mein jeete hain unhe pachhtaawa hota hai, aur jo daya aur dharma se jeete hain unka mann shaant rehta hai.\n"
            "Mrityu humein darane ke liye nahi, balki har din sacchai se jeene ki yaad dilane ke liye hai.\n"
            "Isliye jo bhi pyaar aur maafi deni hai — aaj de do, kal kisne dekha.\n"
            "Kya aapke ghar mein kabhi Garud Puran suna ya padha gaya hai? Comment mein batayein!"
        ),
        "tts_script_hindi": (
            "गरुड़ पुराण के अनुसार, इंसान के अंतिम पलों में क्या होता है?\n"
            "अंतिम समय में आवाज़ धीमी पड़ जाती है, पर कानों से सुनने और यादों का सिलसिला चलता रहता है।\n"
            "तब इंसान को अपनी पूरी ज़िंदगी एक छोटे से दर्पण की तरह एक पल में दिखाई देती है।\n"
            "जो लोग अहंकार में जीते हैं उन्हें पछतावा होता है, और जो दया और धर्म से जीते हैं उनका मन शांत रहता है।\n"
            "मृत्यु हमें डराने के लिए नहीं, बल्कि हर दिन सच्चाई से जीने की याद दिलाने के लिए है।\n"
            "इसलिए जो भी प्यार और माफ़ी देनी है — आज दे दो, कल किसने देखा।\n"
            "क्या आपके घर में कभी गरुड़ पुराण सुना या पढ़ा गया है? कमेंट में बताइए!"
        ),
        "cta_word": "Om Namo Bhagavate Vasudevaya",
    },
    {
        "title": "Shiva Shamshan Mein Kyun Rehte Hain? Asli Sach",
        "deity": "Shiva",
        "archetype": "Counter-Intuitive Philosophy / Myth-Buster (27K+)",
        "source_ref": "Shiva Purana / Advaita Vedanta Symbolism",
        "hinglish_script": (
            "Jahan duniya ke liye sab kuch khatam hota hai, wahin Mahadev kyun rehte hain?\n"
            "Hum duniya mein naam, paisa aur rishte jodte rehte hain, par sabse bade sach — anityata — se darr jaate hain.\n"
            "Shamshan mein bhasm laga kar baithe Shiva humein yahi sikhate hain: sab kuch ek din rakh ho jaana hai.\n"
            "Na tera gussa sthayi hai, na tera dard, na tera aaj ka darr.\n"
            "Jab tum is sach ko sweekar kar lete ho, toh zindagi ka sabse bada bojh halka ho jaata hai.\n"
            "Bhasm sirf rakh nahi — woh har moh se azaadi ka prateek hai.\n"
            "Save kar lo aur comment mein likho: Har Har Mahadev!"
        ),
        "tts_script_hindi": (
            "जहाँ दुनिया के लिए सब कुछ ख़त्म होता है, वहीं महादेव क्यों रहते हैं?\n"
            "हम दुनिया में नाम, पैसा और रिश्ते जोड़ते रहते हैं, पर सबसे बड़े सच — अनित्यता — से डर जाते हैं।\n"
            "श्मशान में भस्म लगा कर बैठे शिव हमें यही सिखाते हैं: सब कुछ एक दिन राख हो जाना है।\n"
            "न तेरा ग़ुस्सा स्थायी है, न तेरा दर्द, न तेरा आज का डर।\n"
            "जब तुम इस सच को स्वीकार कर लेते हो, तो ज़िंदगी का सबसे बड़ा बोझ हल्का हो जाता है।\n"
            "भस्म सिर्फ़ राख नहीं — वह हर मोह से आज़ादी का प्रतीक है।\n"
            "सेव कर लो और कमेंट में लिखो: हर हर महादेव!"
        ),
        "cta_word": "Har Har Mahadev",
    },
    {
        "title": "Day 2/365 of Bhagavad Gita: Mann Ko Kaabu Kaise Karein?",
        "deity": "Krishna",
        "archetype": "Serialized Daily Challenge (Day X/365)",
        "source_ref": "Bhagavad Gita: Chapter 6, Shloka 35",
        "hinglish_script": (
            "Day 2 of 365 — Agar aapka mann ek jagah tikta nahi, toh Shri Krishna ka yeh jawab suno.\n"
            "Arjun ne bhi yahi puchha tha: mann hawa se zyada chanchal hai, ise kaise rokein?\n"
            "Krishna bole — yeh sach hai ki mann chanchal hai, par do cheezon se yeh bas mein aata hai.\n"
            "Pehla: Abhyaas — roz thoda-thoda waapas aana. Doosra: Vairagya — bekaar ki chintaon ko chhod dena.\n"
            "Ek din mein koi yogi nahi banta, par roz 5 minute ki shanti aapka poora saal badal degi.\n"
            "Aaj ka sankalp: jab bhi dhyan bhatke, sirf ek baar waapas saans par aao.\n"
            "Kal Day 3 ke liye comment mein likho: DIN 2!"
        ),
        "tts_script_hindi": (
            "डे 2 ऑफ़ 365 — अगर आपका मन एक जगह टिकता नहीं, तो श्री कृष्ण का यह जवाब सुनो।\n"
            "अर्जुन ने भी यही पूछा था: मन हवा से ज़्यादा चंचल है, इसे कैसे रोकें?\n"
            "कृष्ण बोले — यह सच है कि मन चंचल है, पर दो चीज़ों से यह बस में आता है।\n"
            "पहला: अभ्यास — रोज़ थोड़ा-थोड़ा वापस आना। दूसरा: वैराग्य — बेकार की चिंताओं को छोड़ देना।\n"
            "एक दिन में कोई योगी नहीं बनता, पर रोज़ 5 मिनट की शांति आपका पूरा साल बदल देगी।\n"
            "आज का संकल्प: जब भी ध्यान भटके, सिर्फ़ एक बार वापस साँस पर आओ।\n"
            "कल डे 3 के लिए कमेंट में लिखो: दिन 2!"
        ),
        "cta_word": "DIN 2",
    },
]


def load_used_viral_stories() -> dict[str, list[str]]:
    if not USED_VIRAL_STORIES_PATH.exists():
        return {"keys": [], "titles": [], "archetypes": []}
    try:
        data = json.loads(USED_VIRAL_STORIES_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {
                "keys": list(data.get("keys", [])),
                "titles": list(data.get("titles", [])),
                "archetypes": list(data.get("archetypes", [])),
            }
    except Exception:
        pass
    return {"keys": [], "titles": [], "archetypes": []}


def save_used_viral_story(story_key: str, title: str = "", archetype: str = "") -> None:
    state = load_used_viral_stories()
    if story_key and story_key not in state["keys"]:
        state["keys"].append(story_key)
    if title and title not in state["titles"]:
        state["titles"].append(title)
    if archetype:
        if archetype in state["archetypes"]:
            state["archetypes"] = []
        state["archetypes"].append(archetype)
    state["keys"] = state["keys"][-500:]
    state["titles"] = state["titles"][-500:]
    state["archetypes"] = state["archetypes"][-20:]
    USED_VIRAL_STORIES_PATH.parent.mkdir(parents=True, exist_ok=True)
    USED_VIRAL_STORIES_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _pick_archetype(selected: str, used_archetypes: list[str] | None = None) -> str:
    if selected and selected != VIRAL_ARCHETYPE_AUTO and selected in _ARCHETYPE_META:
        return selected
    pool = [a for a in _ARCHETYPE_META if a not in (used_archetypes or [])]
    if not pool:
        pool = list(_ARCHETYPE_META.keys())
    return random.choice(pool)


def _build_story_beat_plan(title: str, deity: str, archetype: str, source_ref: str, dur: int = 38) -> str:
    meta = _ARCHETYPE_META.get(archetype, _ARCHETYPE_META["Untold 'Why' Backstory + Source (265K–1.3M)"])
    t1 = round(dur * 0.22, 1)
    t2 = round(dur * 0.55, 1)
    t3 = round(dur * 0.84, 1)
    ig_audio = meta.get(
        "ig_audio",
        "Hai Katha Sangram Ki (Instrumental) OR Krishna Flute Peaceful — keep at 12–15% under VO",
    )
    return (
        f"VIRAL STORY BEAT PLAN — {archetype} ({dur}s)\n"
        f"Visual Packaging: {meta['visual']}\n"
        f"Audio Vibe: {meta['audio']}\n"
        f"🎵 Instagram Audio Suggestion: {ig_audio}\n"
        f"Source Credit: {source_ref}\n\n"
        f"- 0.0–1.5s [SCROLL-STOP FRAME 0]: Bright luminous focal subject ({deity}) + crisp 2-line upper hook matching '{title}' (100% opacity, full crown clearance y>=380px).\n"
        f"- 1.5–{t1}s [SET-UP]: Establish the tension/paradox with smooth push-in (1.00x→1.07x) and atmospheric cloud/mist layers.\n"
        f"- {t1}–{t2}s [CONFLICT / TURN]: Change angle/scale every 2.5–3.5s (3/4 profile, object-only close-up, epic scale contrast). Keep captions in sleek glass pill (y=1350–1435px).\n"
        f"- {t2}–{t3}s [CLIMAX & TRUTH]: Shift color grading to radiant amber/gold, crisp rim-light flare, key emotional reveal.\n"
        f"- {t3}–{dur}.0s [PAYOFF & CTA]: Dim background to 0.28–0.32 opacity over 0.20s, hide running captions, show Save/Share Card + SOURCE line + archetype CTA.\n"
        f"- CTA Rule: {meta['cta']}"
    )


def _build_story_ig_caption(title: str, deity: str, script: str, source_ref: str, cta_word: str) -> str:
    lines = [l.strip() for l in (script or "").splitlines() if l.strip()]
    hook = lines[0] if lines else title
    if len(hook) > 120:
        hook = hook[:117].rstrip() + "..."
    god_slug = "".join(ch for ch in (deity or "Bhakti") if ch.isalnum()) or "Bhakti"
    tags = [f"#{god_slug}", "#PuranicTales", "#SanatanDharma", "#IndianMythology", "#HindiStorytelling"]
    seo = f"{deity} story · {title} · untold Puranic stories · Mahabharata Ramayana facts · Puranic Tales"
    return (
        f"🙏 {hook}\n\n"
        f"📖 Source: {source_ref}\n"
        f"📌 Save kar lo taaki yeh ansuni kahani kabhi na bhoolo\n"
        f"📤 Us dost ya family member ko bhejo jise yeh sunni chahiye\n"
        f"💬 Comment mein likhein: {cta_word}\n\n"
        f"✨ Roz aisi hi ansuni Puranic kahaniyon ke liye follow karein: @puranic._tales\n"
        f"·\n"
        f"·\n"
        f"{' '.join(tags)}\n"
        f"{seo}"
    )


def apply_elevenlabs_v3_tags(tts_text: str, kind: str = "story", archetype: str = "") -> str:
    """Attach expressive English [bracket] ElevenLabs v3 tags per line if not already present."""
    raw = (tts_text or "").strip()
    if not raw:
        return raw
    if re.search(r"\[[a-zA-Z ,'-]{3,32}\]", raw):
        return raw

    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    if not lines:
        return raw

    if kind == "mantra":
        palette = [
            "[urgent, intriguing]",
            "[calm, reverent]",
            "[warm, steady]",
            "[slow, devotional]",
            "[gentle, reassuring]",
            "[warm, hopeful]",
        ]
    elif "Garud" in archetype or "Dark" in archetype:
        palette = [
            "[quiet, mysterious]",
            "[slow, solemn]",
            "[deep, steady]",
            "[serious, reflective]",
            "[calm, wise]",
            "[warm, sincere]",
        ]
    elif "Epic" in archetype or "Moral" in archetype:
        palette = [
            "[urgent, dramatic]",
            "[tense, steady]",
            "[building, intense]",
            "[awe-struck, powerful]",
            "[slow, reverent]",
            "[warm, heartfelt]",
        ]
    elif "POV" in archetype or "Philosophy" in archetype:
        palette = [
            "[soft, vulnerable]",
            "[calm, reflective]",
            "[gentle, understanding]",
            "[warm, steady]",
            "[peaceful, reassuring]",
            "[warm, heartfelt]",
        ]
    else:
        palette = [
            "[curious, intriguing]",
            "[calm, storytelling]",
            "[steady, dramatic]",
            "[slow, emotional]",
            "[reverent, warm]",
            "[warm, inviting]",
        ]

    tagged: list[str] = []
    n = len(lines)
    for i, ln in enumerate(lines):
        if i == 0:
            tag = palette[0]
        elif i == n - 1:
            tag = palette[-1]
        else:
            idx = 1 + min(len(palette) - 3, int((i - 1) * max(1, len(palette) - 2) / max(1, n - 2)))
            tag = palette[idx]
        tagged.append(f"{tag} {ln}")
    return "\n".join(tagged)


def generate_viral_story_package(
    archetype: str = VIRAL_ARCHETYPE_AUTO,
    deity: str = "Auto",
    seen_keys: set[str] | None = None,
    used_archetypes: list[str] | None = None,
    dur: int = 38,
) -> dict[str, str]:
    """Offline fallback bank covering all 7 viral Instagram storytelling archetypes."""
    seen = seen_keys or set()
    chosen_arch = _pick_archetype(archetype, used_archetypes)
    candidates = [s for s in _VIRAL_STORY_BANK if s["title"] not in seen and f"story::{s['title']}" not in seen]
    arch_cands = [s for s in candidates if s["archetype"] == chosen_arch]
    if arch_cands:
        candidates = arch_cands
    elif archetype != VIRAL_ARCHETYPE_AUTO:
        fallback_arch = [s for s in _VIRAL_STORY_BANK if s["archetype"] == archetype]
        if fallback_arch:
            candidates = fallback_arch
    if deity and not deity.startswith("Auto"):
        god_word = deity.split("(", 1)[0].strip().lower()
        god_cands = [s for s in candidates if god_word in s["deity"].lower()]
        if god_cands:
            candidates = god_cands
    if not candidates:
        candidates = list(_VIRAL_STORY_BANK)
    picked = random.choice(candidates)
    key = f"story::{picked['title']}::{int(time.time()) % 10000}" if picked["title"] in seen else f"story::{picked['title']}"
    return {
        "kind": "story",
        "topic": picked["title"],
        "deity": picked["deity"],
        "archetype": picked["archetype"],
        "source_ref": picked["source_ref"],
        "combo_key": key,
        "title": picked["title"],
        "duration_sec": str(dur),
        "hinglish_script": picked["hinglish_script"],
        "tts_script_hindi": apply_elevenlabs_v3_tags(picked["tts_script_hindi"], kind="story", archetype=picked["archetype"]),
        "beat_plan": _build_story_beat_plan(picked["title"], picked["deity"], picked["archetype"], picked["source_ref"], dur),
        "ig_caption": _build_story_ig_caption(
            picked["title"], picked["deity"], picked["hinglish_script"], picked["source_ref"], picked["cta_word"]
        ),
        "source": "local_preset",
    }


_LAST_VIRAL_STORY_ERROR: str = ""


def get_last_viral_story_error() -> str:
    return _LAST_VIRAL_STORY_ERROR


def generate_viral_story_gemini(
    api_key: str,
    archetype: str = VIRAL_ARCHETYPE_AUTO,
    deity: str = "Auto",
    seen_keys: set[str] | None = None,
    seen_titles: set[str] | None = None,
    used_archetypes: list[str] | None = None,
    dur: int = 38,
    model_name: str = "gemini-2.5-flash",
) -> dict[str, Any] | None:
    """Generate a brand-new, unique viral Puranic storytelling Reel via Gemini AI."""
    global _LAST_VIRAL_STORY_ERROR
    _LAST_VIRAL_STORY_ERROR = ""
    key = (api_key or "").strip()
    if not key:
        _LAST_VIRAL_STORY_ERROR = "No Gemini API key configured."
        return None

    chosen_arch = _pick_archetype(archetype, used_archetypes)
    meta = _ARCHETYPE_META[chosen_arch]
    god_rule = (
        f"Focus primarily on {deity.split('(', 1)[0].strip()}."
        if deity and not deity.startswith("Auto")
        else "Pick ANY authentic, less-overused Puranic/Mahabharat/Ramayan/Garud Puran/Upanishad figure (NOT only Krishna/Shiva every time)."
    )
    banned = sorted(list((seen_titles or set())))[-30:]
    banned_str = ", ".join(banned) if banned else "none yet"
    nonce = random.randint(1000, 99999)

    prompt = (
        f"You are writing ONE completely UNIQUE, high-retention {dur}s viral Instagram Reel for '@puranic._tales'.\n"
        f"Storytelling Archetype: {chosen_arch}\n"
        f"Deity / Figure Rule: {god_rule}\n"
        f"Random Creativity Seed: #{nonce}\n"
        f"BANNED PREVIOUS TITLES (NEVER repeat or closely paraphrase): {banned_str}\n\n"
        f"STRICT VIRAL RULES (from Top-27+ Instagram Reels, 58K–5.7M likes):\n"
        f"- Hook Rule: {meta['hook_rule']}\n"
        f"- CTA Rule: {meta['cta']}\n"
        f"- Script Length: ~85–110 spoken words ({dur}s brisk pace, 6–8 punchy short lines, 1 line per beat).\n"
        f"- Grounded Scripture Accuracy: Cite the real Purana/Parva/Kanda/Adhyaya in 'source_ref'. Zero made-up fake quotes.\n"
        f"- ZERO abstract therapy lectures. Tell a real gripping moment with a twist, sacrifice, paradox, or concrete human truth.\n"
        f"- 'hinglish_script': 100% Roman Hinglish ONLY (zero Devanagari!). Simple emotional desi tone.\n"
        f"- 'tts_script_hindi': 100% Devanagari Hindi ONLY outside English [bracket] ElevenLabs v3 emotion tags (e.g. [urgent, intriguing], [slow, solemn], [soft, reverent], [warm, heartfelt], [calm, reassuring]). Put 1 concise [bracket] tag at the start of each line matching the emotional arc, use '...' for breathing pauses, respectful deity honorifics (जी/देव/माँ), and spell '@puranic._tales' as 'पुराणिक टेल्स'.\n"
        f"- Return ONLY valid JSON with these exact keys:\n"
        f'{{"title": "...", "deity": "...", "source_ref": "...", "cta_word": "...", "hinglish_script": "...", "tts_script_hindi": "..."}}'
    )

    try:
        from google import genai
        from analyzer.story_generator import _list_available_gemini_models

        client = genai.Client(api_key=key)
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

        last_err = ""
        for m_name in candidates:
            try:
                resp = client.models.generate_content(model=m_name, contents=prompt)
                raw = (getattr(resp, "text", "") or "").strip()
                if not raw:
                    continue
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE | re.DOTALL).strip()
                m_obj = re.search(r"\{.*\}", raw, flags=re.DOTALL)
                if not m_obj:
                    continue
                data = json.loads(m_obj.group(0))
                if not (data.get("hinglish_script") and data.get("tts_script_hindi")):
                    continue
                title = str(data.get("title") or f"{chosen_arch} Story #{nonce}").strip()
                deity_out = str(data.get("deity") or "Krishna").strip()
                src_ref = str(data.get("source_ref") or "Puranic Lore").strip()
                cta_word = str(data.get("cta_word") or f"Jai {deity_out}").strip()
                hs = str(data["hinglish_script"]).strip()
                ts = str(data["tts_script_hindi"]).strip()
                return {
                    "kind": "story",
                    "topic": title,
                    "deity": deity_out,
                    "archetype": chosen_arch,
                    "source_ref": src_ref,
                    "combo_key": f"story::ai::{title}",
                    "title": title,
                    "duration_sec": str(dur),
                    "hinglish_script": hs,
                    "tts_script_hindi": apply_elevenlabs_v3_tags(ts, kind="story", archetype=chosen_arch),
                    "beat_plan": _build_story_beat_plan(title, deity_out, chosen_arch, src_ref, dur),
                    "ig_caption": _build_story_ig_caption(title, deity_out, hs, src_ref, cta_word),
                    "source": "gemini_ai",
                }
            except Exception as exc:
                last_err = str(exc).splitlines()[0][:120]
                continue
        _LAST_VIRAL_STORY_ERROR = last_err or "All Gemini models failed."
    except Exception as exc:
        _LAST_VIRAL_STORY_ERROR = str(exc).splitlines()[0][:120]
    return None
