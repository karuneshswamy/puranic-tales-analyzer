"""Fresh Content Generator (Stories, Mantras & Sacred Names) with persistent 'Mark as Done' tracker."""

from __future__ import annotations

import json
import os
import random
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STORIES_BANK_PATH = DATA_DIR / "stories_bank.json"
USED_STORIES_PATH = DATA_DIR / "used_stories.json"
_RNG = random.SystemRandom()

CONTENT_TYPES = ["All", "Stories", "Mantras", "Sacred Names"]

MANTRA_BANK: list[dict[str, Any]] = [
    {
        "title": "Mantra: Mahamrityunjaya — Fear & Healing",
        "epic": "Shiva",
        "content_type": "Mantras",
        "source_reference": "Rigveda 7.59.12",
        "hinglish_script": (
            "Dil mein ajeeb darr aur bechaini hai? Toh Mahadev ka yeh sabse shaktishali mantra roz 3 baar bolo.\n\n"
            "Om Tryambakam Yajamahe Sugandhim Pushtivardhanam. Urvarukamiva Bandhanan Mrityor Mukshiya Maamritat.\n\n"
            "Yeh mantra har anjaan darr, bimari ki chinta aur man ke bhaari-pan se bahar nikalta hai.\n\n"
            "Ise abhi save karo aur aise hi pavitra mantras ke liye puranic tales ko follow karo. Comment mein likho: Har Har Mahadev."
        ),
    },
    {
        "title": "Mantra: Gayatri Mantra — Sharp Focus & Clarity",
        "epic": "Gayatri / Surya",
        "content_type": "Mantras",
        "source_reference": "Rigveda 3.62.10",
        "hinglish_script": (
            "Dimag bhatak raha hai aur focus nahi lagta? Subah sirf 1 minute yeh ek mantra padh kar dekho.\n\n"
            "Om Bhur Bhuvah Svah, Tat Savitur Varenyam, Bhargo Devasya Dhimahi, Dhiyo Yo Nah Prachodayat.\n\n"
            "Gayatri Mantra buddhi ko tez karta hai aur uljhanon ke beech sahi raasta dikhata hai.\n\n"
            "Ise abhi save karo aur apne kisi student ya dost ko bhejo. Follow puranic tales. Comment mein likho: Om."
        ),
    },
    {
        "title": "Mantra: Om Gam Ganapataye Namah — Removing Obstacles",
        "epic": "Ganesha",
        "content_type": "Mantras",
        "source_reference": "Ganapati Atharvashirsha",
        "hinglish_script": (
            "Har kaam shuru hone se pehle ruk jaata hai? Naye kaam se pehle Ganpati Bappa ka yeh chhota mantra zaroor bolo.\n\n"
            "Om Gam Ganapataye Namah.\n\n"
            "Yeh mantra aalas, rukawat aur naye faislon ka darr door karta hai aur shubh shuruat deta hai.\n\n"
            "Ise save karo aur comment mein likho: Ganpati Bappa Morya. Follow puranic tales."
        ),
    },
    {
        "title": "Mantra: Om Dum Durgayei Namah — Protection Shield",
        "epic": "Durga / Shakti",
        "content_type": "Mantras",
        "source_reference": "Durga Saptashati",
        "hinglish_script": (
            "Aas-paas negative log ya bhaari mahol lag raha hai? Maa Durga ka yeh raksha mantra man mein dohrao.\n\n"
            "Om Dum Durgayei Namah.\n\n"
            "Yeh mantra man ko atoot sahas aur buri nazar se majboot kavach deta hai.\n\n"
            "Ise abhi save karo aur follow karo puranic tales ko. Comment mein likho: Jai Mata Di."
        ),
    },
    {
        "title": "Mantra: Om Namo Bhagavate Vasudevaya — Letting Go",
        "epic": "Krishna / Vishnu",
        "content_type": "Mantras",
        "source_reference": "Bhagavata Purana",
        "hinglish_script": (
            "Jo haath mein nahi hai, uski chinta chhod nahi paa rahe? Shri Krishna ka yeh 12-akshar wala mantra bolo.\n\n"
            "Om Namo Bhagavate Vasudevaya.\n\n"
            "Yeh mantra sab kuch ishwar par chhod kar gehri mental peace aur bharosa deta hai.\n\n"
            "Ise save karo aur aise hi mantras ke liye puranic tales ko follow karo. Comment mein likho: Radhe Radhe."
        ),
    },
    {
        "title": "Mantra: Om Hanumate Namah — Courage & Strength",
        "epic": "Hanuman",
        "content_type": "Mantras",
        "source_reference": "Hanuman Stuti",
        "hinglish_script": (
            "Jab himmat tootne lage aur akela mehsoos ho, sirf gehri saans lo aur yeh mantra bolo.\n\n"
            "Om Hanumate Namah.\n\n"
            "Yeh mantra kamzori, thakan aur ghabrahat ko turant nidar taqat mein badal deta hai.\n\n"
            "Ise abhi save karo aur us dost ko bhejo jise aaj himmat chahiye. Comment mein likho: Jai Bajrangbali."
        ),
    },
    {
        "title": "Mantra: Om Aim Saraswatyai Namah — Wisdom & Speech",
        "epic": "Saraswati",
        "content_type": "Mantras",
        "source_reference": "Saraswati Beej Mantra",
        "hinglish_script": (
            "Interview, exam ya zaroori baat se pehle nervous ho rahe ho? Maa Saraswati ka yeh chhota beej mantra bolo.\n\n"
            "Om Aim Saraswatyai Namah.\n\n"
            "Yeh mantra yaad-shakti, spasht boli aur shant aatmavishwas deta hai.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Maa Saraswati."
        ),
    },
    {
        "title": "Mantra: Om Sham Shanaishcharaya Namah — Patience & Karma",
        "epic": "Shani Dev",
        "content_type": "Mantras",
        "source_reference": "Navagraha Stotra",
        "hinglish_script": (
            "Mehnat ke baad bhi result deri se aa raha hai? Shanivar ko Shani Dev ka yeh mantra shanti se bolo.\n\n"
            "Om Sham Shanaishcharaya Namah.\n\n"
            "Yeh mantra dhairya, karm-shakti aur sahi waqt ka intezaar karne ki taqat deta hai.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Shani Dev."
        ),
    },
]

SACRED_NAMES_BANK: list[dict[str, Any]] = [
    {
        "title": "3 Sacred Names of Krishna for Overthinking",
        "epic": "Krishna / Vishnu",
        "content_type": "Sacred Names",
        "source_reference": "Vishnu Sahasranama",
        "hinglish_script": (
            "Overthinking ruk nahi rahi? Shri Krishna ke yeh 3 pavitra naam yaad rakhna — teesra sabse khaas hai.\n\n"
            "Pehla: Achyuta — jo kabhi girne nahi dete aur man ko sthir rakhte hain.\n\n"
            "Doosra: Ananta — jinki kripa ki koi seema nahi hoti.\n\n"
            "Teesra: Govinda — jo bhatke hue vicharon ko pyar aur shanti ki raah dikhate hain.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Radhe Radhe."
        ),
    },
    {
        "title": "3 Sacred Names of Shiva for Inner Peace",
        "epic": "Shiva",
        "content_type": "Sacred Names",
        "source_reference": "Shiva Sahasranama",
        "hinglish_script": (
            "Man bahut bhaari aur thaka hua lag raha hai? Mahadev ke yeh 3 naam sone se pehle zaroor yaad karo.\n\n"
            "Pehla: Ashutosh — jo bas ek sacchi pukaar par turant prasann hote hain.\n\n"
            "Doosra: Neelkanth — jo saari kadwahat aur dard khud pee kar shanti dete hain.\n\n"
            "Teesra: Bholenath — jo bina shart apne bhakt ka har bojh utha lete hain.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Har Har Mahadev."
        ),
    },
    {
        "title": "3 Sacred Names of Hanuman for Fearlessness",
        "epic": "Hanuman",
        "content_type": "Sacred Names",
        "source_reference": "Hanuman Ashtottara",
        "hinglish_script": (
            "Kisi mushkil ka darr sataye toh Hanuman Ji ke yeh 3 shaktishali naam roz bolo.\n\n"
            "Pehla: Sankatmochan — jo har bade se bada sankat pal mein taal dete hain.\n\n"
            "Doosra: Bajrangbali — jinki taqat ke aage har mushkil chhoti pad jaati hai.\n\n"
            "Teesra: Pavanputra — jo vishwas ke saath turant madad ke liye daude chale aate hain.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Bajrangbali."
        ),
    },
    {
        "title": "3 Sacred Names of Vishnu for Letting Go of Past Hurt",
        "epic": "Krishna / Vishnu",
        "content_type": "Sacred Names",
        "source_reference": "Vishnu Sahasranama",
        "hinglish_script": (
            "Purani baatein baar-baar dil dukhati hain? Shri Hari ke yeh 3 naam aaj se yaad rakhna.\n\n"
            "Pehla: Narayana — jo har toote hue dil mein shanti ka nivaas banate hain.\n\n"
            "Doosra: Hari — jo purane gham aur mann ka bojh dheere-dheere har lete hain.\n\n"
            "Teesra: Jagannatha — jo poore sansaar aur tumhari zindagi ko sahi disha mein chala rahe hain.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Shri Hari."
        ),
    },
    {
        "title": "3 Sacred Names of Maa Durga for Mental Strength",
        "epic": "Durga / Shakti",
        "content_type": "Sacred Names",
        "source_reference": "Durga Ashtottara",
        "hinglish_script": (
            "Jab zindagi ki jung akeli lage, Maa Durga ke yeh 3 pavitra naam yaad rakhna.\n\n"
            "Pehla: Aparajita — jise koi bhi musibat kabhi hara nahi sakti.\n\n"
            "Doosra: Katyayani — jo kathin faislon mein spasht taqat aur sahas deti hain.\n\n"
            "Teesra: Bhavani — jo ek maa ki tarah har toofan mein tumhari raksha karti hain.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Mata Di."
        ),
    },
    {
        "title": "3 Sacred Names of Ganesha for New Beginnings",
        "epic": "Ganesha",
        "content_type": "Sacred Names",
        "source_reference": "Ganesha Ashtottara",
        "hinglish_script": (
            "Naya kaam ya nayi zindagi shuru kar rahe ho? Ganpati Ji ke yeh 3 naam saath rakhna.\n\n"
            "Pehla: Vighnaharta — jo har aane wali rukawat pehle hi hata dete hain.\n\n"
            "Doosra: Siddhidata — jo sahi mehnat ko safalta aur vijay mein badalte hain.\n\n"
            "Teesra: Sumukha — jo har chehre aur ghar mein mangal aur muskaan laate hain.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Ganpati Bappa Morya."
        ),
    },
    {
        "title": "God's POV — Shiva: Raat Ko Akele Rona",
        "epic": "Shiva",
        "content_type": "Stories",
        "storytelling_style": "God's POV (The Silent Witness)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Tumne sabke saamne smile kiya, par maine dekha hai — raat ko akele toot kar bhi tum subah phir khade ho gaye.\n\n"
            "Duniya ko lagta hai tum pathar ke ho, kyunki tum kisi ko apna dard nahi dikhate. Par main sab dekhta hoon.\n\n"
            "Jab tumne chup-chaap aansu ponchhe aur phir bhi sabki zimmedari uthayi, tab main wahin tumhare paas baitha tha.\n\n"
            "Aaj bas ek gehri saans lo aur apna bojh mujh par chhod do. Main Mahadev hoon — tumhari khamoshi ki har dua maine suni hai.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Har Har Mahadev."
        ),
    },
    {
        "title": "God's POV — Krishna: Tumhari Chuppi",
        "epic": "Krishna",
        "content_type": "Stories",
        "storytelling_style": "God's POV (The Silent Witness)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Sabko lagta hai tum chup ho kyunki tum haar gaye — par mujhe pata hai, tum bas ab shor nahi chahte.\n\n"
            "Bahut samjha liya tumne sabko, bahut safaiyan de li. Ab tumhara mann sirf sukoon aur sachchai dhoondh raha hai.\n\n"
            "Yaad rakhna, meri bansuri ki asli dhun bhi sirf khamoshi mein sunai deti hai. Tum kamzor nahi hue ho, tum samajhdaar hue ho.\n\n"
            "Apni is shanti ko bacha kar rakhna. Main Shri Krishna hoon, har kadam par tumhare saath hoon.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Radhe Radhe."
        ),
    },
    {
        "title": "God's POV — Hanuman: Bina Shikayat Ke Bojh",
        "epic": "Hanuman",
        "content_type": "Stories",
        "storytelling_style": "God's POV (The Silent Witness)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Ghar ki zimmedari tumne bina kisi se kahe utha li... bilkul waise hi, jaise maine Sanjeevani ka pahad uthaya tha.\n\n"
            "Kisi ne nahi poochha ki tumhare kandhe thake hain ya nahi. Phir bhi tumne apna farz poore vishwas se nibhaya.\n\n"
            "Yaad rakhna, jo bina dikhawe ke apnon ke liye khada rehta hai, uski taqat kabhi kam nahi hoti.\n\n"
            "Jab bhi thak jao, bas mujhe yaad karna. Main Hanuman hoon — tumhari himmat ka kabhi ant nahi hoga.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Bajrangbali."
        ),
    },
    {
        "title": "God's POV — Shani Dev: Dheema Waqt",
        "epic": "Shani Dev",
        "content_type": "Stories",
        "storytelling_style": "God's POV (Why I Delayed It)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Tum mujhse darte ho kyunki main cheezein slow karta hoon... par main sirf unhe hata raha hoon jo tumhare layak nahi hain.\n\n"
            "Jaldbaazi mein tum un raaston par bhaag jaate jahan sirf pachtawa tha. Maine tumhe saza nahi, suraksha di hai.\n\n"
            "Jo dheere banta hai, woh kabhi nahi toot-ta. Apni mehnat aur imaandari mat chhodna.\n\n"
            "Sahi waqt par jo main dunga, woh tumhari soch se kahin zyada mazboot aur sthayi hoga.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Shani Dev."
        ),
    },
    {
        "title": "God's POV — Vishnu: Jo Darwaza Band Hua",
        "epic": "Vishnu",
        "content_type": "Stories",
        "storytelling_style": "God's POV (Why I Delayed It)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Woh mauka isliye chhoota kyunki wahan sirf thakaan thi — jo maine tumhare liye rakha hai, woh usse kahin bada hai.\n\n"
            "Tum aaj band darwaze ko dekh kar ro rahe ho, par mujhe poori kahani dikhti hai.\n\n"
            "Agar main woh rasta khula rakhta, toh tum apni asli manzil tak kabhi nahi pahunch pate.\n\n"
            "Mujh par bharosa rakho. Main Vishnu hoon — tumhari zindagi ki dor bilkul sahi haathon mein hai.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Shri Hari."
        ),
    },
    {
        "title": "God's POV — Krishna: Jo Log Chhod Gaye",
        "epic": "Krishna",
        "content_type": "Stories",
        "storytelling_style": "God's POV (Why I Delayed It)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Maine un logon ko door kiya jinke aage jaane par tumhe rona padta... abhi samajh nahi aa raha, par kal shukriya kahoge.\n\n"
            "Tumne apna poora dil diya, phir bhi log badal gaye. Tumhe laga tumne kuch kho diya.\n\n"
            "Par maine sirf jhoothe saharon ko hataya hai, taaki sachche log aur sahi shanti tumhari zindagi mein aa sakein.\n\n"
            "Muskurate raho — jo tumhara hai, woh koi nahi chheen sakta.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Radhe Radhe."
        ),
    },
    {
        "title": "God's POV — Maa Durga: Bheed Mein Akela",
        "epic": "Durga / Shakti",
        "content_type": "Stories",
        "storytelling_style": "God's POV (The Unseen Shield)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Jab har taraf se sirf darr aa raha tha aur koi saath nahi tha, uss raat maine hi tumhare kandhe par haath rakha tha.\n\n"
            "Tumhe laga tum uss toofan se akele guzar gaye. Par agar main dhaal bankar na khadi hoti, toh kya tum aaj yahan hote?\n\n"
            "Har mushkil ne tumhe toda nahi, tumhe andar se aur mazboot banaya hai.\n\n"
            "Kabhi khud ko akela mat samajhna. Main Maa Durga hoon — meri santaan kabhi haar nahi sakti.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Mata Di."
        ),
    },
    {
        "title": "God's POV — Narasimha: Haan Se Pehle Dhaal",
        "epic": "Narasimha",
        "content_type": "Stories",
        "storytelling_style": "God's POV (The Unseen Shield)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Jab log tumhari shaanti ko kamzori samajh kar had paar karte hain, tab main zyada door nahi hota.\n\n"
            "Prahlad ke liye bhi maine intezaar kiya tha — aur jab waqt aaya, toh main khambe se prakat ho gaya.\n\n"
            "Tumhara sabr aur sachchai kabhi bekaar nahi jaati. Anyaay ki umr bahut chhoti hoti hai.\n\n"
            "Apne dil ko nidar rakho. Main Narasimha hoon — sachche vishwas ki raksha main khud karta hoon.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Narasimha Dev."
        ),
    },
    {
        "title": "God's POV — Rama: Sahi Waqt Tak Raha",
        "epic": "Rama",
        "content_type": "Stories",
        "storytelling_style": "God's POV (The Unseen Shield)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Chauda saal mujhe bhi intezaar karna pada tha — agar aaj tumhara safar lamba hai, toh iska matlab haar nahi hai.\n\n"
            "Mujhe bhi rajya chhod kar jungle jaana pada tha, par maine apna dhairya aur maryada nahi chhodi.\n\n"
            "Andhera chahe kitna hi gehra ho, suraj ugne se koi nahi rok sakta.\n\n"
            "Bas sahi raah par chalte raho. Main Shri Ram hoon — tumhara vanvaas bhi ek din zaroor khatam hoga.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Shri Ram."
        ),
    },
    {
        "title": "God's POV — Ganesha: Sabse Pehle Pooja",
        "epic": "Ganesha",
        "content_type": "Stories",
        "storytelling_style": "God's POV (Puranic Memory)",
        "source_reference": "Shiva Purana",
        "hinglish_script": (
            "Log mere chhote kad ko dekh kar hase the... par maine duniya nahi, apne maa-baap ko parikrama di — aur aaj sabse pehle mera naam liya jaata hai.\n\n"
            "Agar duniya tumhari raftaar ya tareeke ka mazaak udaye, toh chup reh kar apna kaam karna.\n\n"
            "Asli jeet shor machane se nahi, sahi soch aur sacche dil se milti hai.\n\n"
            "Main Ganpati hoon — har badi shuruat mein main tumhare saath hoon.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Ganpati Bappa Morya."
        ),
    },
    {
        "title": "God's POV — Krishna: Jab Maine Haath Nahi Uthaya",
        "epic": "Krishna",
        "content_type": "Stories",
        "storytelling_style": "God's POV (Puranic Memory)",
        "source_reference": "Mahabharata",
        "hinglish_script": (
            "Kurukshetra mein maine shastra nahi uthaya, sirf saarthi bana... kyunki kabhi-kabhi asli jeet khud ladne se nahi, sahi disha dene se milti hai.\n\n"
            "Zindagi mein har ladai aawaz utha kar nahi jeeti jaati. Kabhi shaant reh kar sahi faisla lena hi sabse badi taqat hoti hai.\n\n"
            "Jab tumhara mann ghabraye, toh bas rath ki baagdor mere haath mein de dena.\n\n"
            "Main tumhe har jung mein sahi raasta dikhaunga.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Radhe Radhe."
        ),
    },
    {
        "title": "God's POV — Hanuman: Jab Shakti Bhool Gayi Thi",
        "epic": "Hanuman",
        "content_type": "Stories",
        "storytelling_style": "God's POV (Puranic Memory)",
        "source_reference": "Ramayana, Kishkindha Kanda",
        "hinglish_script": (
            "Samundar ke kinaare main bhi bhool gaya tha ki main ud sakta hoon... tum kamzor nahi ho, bas tumhe koi yaad dilane wala nahi mila.\n\n"
            "Logon ke taane aur darr ne tumhe chhota mehsoos karwaya hai. Par tumhare andar woh taqat pehle se maujood hai.\n\n"
            "Ek chhalang ki deri hai — bas apni asli pehchan ko yaad karo.\n\n"
            "Main Hanuman hoon, aaj main tumhe yaad dila raha hoon: tum yeh kar sakte ho.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Bajrangbali."
        ),
    },
    {
        "title": "God's POV — Maa Lakshmi: Ghar Ki Barkat",
        "epic": "Lakshmi",
        "content_type": "Mantras",
        "storytelling_style": "God's POV (Direct Mantra Whisper)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Mehnat karke thak gaye ho aur barkat nahi tik rahi? Agli baar chinta karne se pehle bas mujhe in 3 naamon se yaad karna.\n\n"
            "Pehla: Shri — jo ghar mein shubh aur pavitra urja laati hoon.\n\n"
            "Doosra: Kamala — jo dil mein santosh aur sthirta bhar deti hoon.\n\n"
            "Teesra: Padmavati — jo sahi mehnat ko lambi samriddhi mein badalti hoon.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Maa Lakshmi."
        ),
    },
    {
        "title": "God's POV — Shiva: Dimaag Ka Shor",
        "epic": "Shiva",
        "content_type": "Mantras",
        "storytelling_style": "God's POV (Direct Mantra Whisper)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Jab neend na aaye aur dimaag mein sau sawaal chalein, toh ladna chhod do — bas mere yeh 3 naam dheere se bol lena.\n\n"
            "Pehla: Ashutosh — main ek sacchi pukaar par turant sunta hoon.\n\n"
            "Doosra: Neelkanth — apna saara bojh aur dard mujhe de do.\n\n"
            "Teesra: Bholenath — ab gehri saans lo aur bina chinta so jao.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Har Har Mahadev."
        ),
    },
    {
        "title": "God's POV — Maa Saraswati: Bhatka Hua Focus",
        "epic": "Saraswati",
        "content_type": "Mantras",
        "storytelling_style": "God's POV (Direct Mantra Whisper)",
        "source_reference": "Original @puranic._tales POV",
        "hinglish_script": (
            "Padhne ya kaam karne baithte ho aur dimaag bhaag jaata hai? Kal se shuru karne se pehle bas mujhse yeh 3 baatein keh dena.\n\n"
            "Pehla: Om Aim Saraswatyai Namah — man ka shor shant karne ke liye.\n\n"
            "Doosra: Maa, meri buddhi ko spasht aur sthir kar do.\n\n"
            "Teesra: Main apna kaam poore dhyaan aur vishwas se karunga.\n\n"
            "Ise save karo aur puranic tales ko follow karo. Comment mein likho: Jai Maa Saraswati."
        ),
    },
]


def load_story_bank(content_type: str = "All") -> list[dict[str, Any]]:
    stories: list[dict[str, Any]] = []
    if STORIES_BANK_PATH.exists():
        try:
            data = json.loads(STORIES_BANK_PATH.read_text(encoding="utf-8"))
            if isinstance(data, list):
                for s in data:
                    if isinstance(s, dict):
                        stories.append({**s, "content_type": s.get("content_type", "Stories")})
        except Exception:
            pass
    stories.extend(MANTRA_BANK)
    stories.extend(SACRED_NAMES_BANK)
    if content_type == "All":
        return stories
    return [s for s in stories if str(s.get("content_type", "Stories")) == content_type]


def load_done_titles() -> list[str]:
    if not USED_STORIES_PATH.exists():
        return []
    try:
        data = json.loads(USED_STORIES_PATH.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [str(x).strip() for x in data if str(x).strip()]
        return []
    except Exception:
        return []


def _save_done_titles(titles: list[str]) -> None:
    USED_STORIES_PATH.parent.mkdir(parents=True, exist_ok=True)
    USED_STORIES_PATH.write_text(json.dumps(titles, indent=2, ensure_ascii=False), encoding="utf-8")


def mark_story_done(title: str) -> list[str]:
    t = (title or "").strip()
    done = load_done_titles()
    if t and t.lower() not in {x.lower() for x in done}:
        done.append(t)
        _save_done_titles(done)
    return done


def unmark_story_done(title: str) -> list[str]:
    t_low = (title or "").strip().lower()
    done = [x for x in load_done_titles() if x.lower() != t_low]
    _save_done_titles(done)
    return done


def list_epics(content_type: str = "All") -> list[str]:
    epics = sorted({str(s.get("epic", "")).strip() for s in load_story_bank(content_type) if str(s.get("epic", "")).strip()})
    return ["All"] + epics


def pick_fresh_story(
    epic_filter: str = "All",
    exclude_titles: set[str] | None = None,
    content_type: str = "All",
) -> dict[str, Any] | None:
    """Pick a random Story, Mantra, or Sacred Names entry NOT marked done and NOT in exclude_titles."""
    done_low = {x.lower() for x in load_done_titles()}
    excl_low = {x.lower() for x in (exclude_titles or set())}
    blocked = done_low | excl_low

    pool = []
    for s in load_story_bank(content_type):
        title = str(s.get("title", "")).strip()
        if not title or title.lower() in blocked:
            continue
        if epic_filter and epic_filter != "All" and str(s.get("epic", "")).strip() != epic_filter:
            continue
        pool.append(s)

    if not pool:
        return None
    return _RNG.choice(pool)


def format_story_to_hinglish_draft(story: dict[str, Any]) -> str:
    """Build a concise Roman Hinglish draft from a story/mantra/names bank entry."""
    if story.get("hinglish_script"):
        return str(story["hinglish_script"]).strip()
    hooks = story.get("hook_options") or []
    hook = hooks[0] if hooks else str(story.get("title", "")).strip()
    beats = story.get("direction_beats") or {}
    beat_lines = [str(v).strip() for v in beats.values() if str(v).strip()]
    body = " ".join(beat_lines)
    if not body:
        body = f"Yeh kahani hai {story.get('title', 'ek pavitra ghatna')} ki."
    return (
        f"{hook}\n\n"
        f"{body}\n\n"
        "Ise abhi save karo aur aisi hi ansuni kahaniyon ke liye puranic tales ko follow karo."
    ).strip()


def generate_fresh_story_gemini(
    epic: str,
    done_titles: list[str],
    api_key: str,
    content_type: str = "All",
    style_dict: dict[str, str] | None = None,
    model_name: str = "gemini-2.5-flash",
) -> dict[str, Any] | None:
    """Optional live Gemini generator for unlimited brand-new Stories, Mantras, or Sacred Names."""
    key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not key:
        return None
    try:
        from google import genai

        client = genai.Client(api_key=key)
        kind_desc = {
            "Stories": "a lesser-known authentic Indian mythology STORY (45-60s)",
            "Mantras": "a powerful authentic Hindu MANTRA reel (25-35s) with simple real-life benefit",
            "Sacred Names": "a 3 SACRED NAMES (3 Naam) devotional reel (25-35s) tied to a daily emotion",
        }.get(content_type, "a fresh Story, Mantra, or 3 Sacred Names devotional Reel")
        epic_line = f"Deity/Epic: {epic}" if epic and epic != "All" else "Any authentic Indian mythology deity/epic"
        style_line = (
            f"MANDATORY Storytelling Style: {style_dict['name']} — {style_dict['hook_rule']} (Tone: {style_dict['tone']})."
            if style_dict
            else "Use a fresh, scroll-stopping storytelling style."
        )
        if style_dict and style_dict.get("id") == "gods_pov_5":
            from analyzer.story_styles import GODS_POV_ARCHETYPES
            import random as _r
            arch = _r.SystemRandom().choice(GODS_POV_ARCHETYPES)
            style_line += (
                f"\nPick ONLY ONE deity and write strictly in first-person God's POV using archetype "
                f"'{arch['name']}' (cue feel: '{arch['cue']}'). Rule: {arch['rule']} "
                "Address the viewer intimately as 'tum' with deep compassion and quiet divine authority."
            )
        avoid = ", ".join(done_titles[-50:]) if done_titles else "None yet"
        prompt = (
            f"Generate ONE completely new {kind_desc} for @puranic._tales.\n"
            f"{epic_line}\n"
            f"{style_line}\n"
            f"NEVER repeat or overlap with these already-done items: {avoid}\n"
            "Return STRICT JSON with keys: title, epic, content_type, storytelling_style, "
            "hook_options (list of 2 Roman Hinglish hooks), "
            "hinglish_script (70-105 words Roman Hinglish with zero bracket tags, spell handle as 'puranic tales', "
            "ending with 'Comment mein likho: <deity chant>'), source_reference."
        )
        resp = client.models.generate_content(model=model_name, contents=prompt)
        raw = (resp.text or "").strip().strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
        data = json.loads(raw)
        if isinstance(data, dict) and data.get("title") and data.get("hinglish_script"):
            if style_dict and not data.get("storytelling_style"):
                data["storytelling_style"] = style_dict["name"]
            return data
    except Exception:
        return None
    return None
