from __future__ import annotations

import re
from typing import Any

# Tamil Unicode block: U+0B80..U+0BFF; Devanagari (Hindi): U+0900..U+097F
_TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
_HINDI_RE = re.compile(r"[\u0900-\u097F]")

# Common romanized Tanglish / Hinglish keywords for code-mixed language detection.
_TANGLISH_TOKENS = {"naan", "enakku", "ennaku", "enna", "thittam", "uthaavi", "uthavi", "maadhiri", "varumanam", "padikkiren", "vivasayi", "veedu", "irukku", "venum", "sollunga"}
_HINGLISH_TOKENS = {"mujhe", "mera", "meri", "yojana", "chahiye", "hai", "hain", "kisan", "chhatra", "aay", "parivar", "batao", "patra", "milega", "mahila", "garib"}

# Supported states map (aliases -> canonical name)
_STATE_ALIASES: dict[str, str] = {
    "tamil nadu": "Tamil Nadu",
    "tamilnadu": "Tamil Nadu",
    "tn": "Tamil Nadu",
    "தமிழ்நாடு": "Tamil Nadu",
    "तमिलनाडु": "Tamil Nadu",
    "kerala": "Kerala",
    "karnataka": "Karnataka",
    "andhra pradesh": "Andhra Pradesh",
    "telangana": "Telangana",
    "maharashtra": "Maharashtra",
    "uttar pradesh": "Uttar Pradesh",
    "delhi": "Delhi",
    "gujarat": "Gujarat",
    "west bengal": "West Bengal",
    "rajasthan": "Rajasthan",
    "bihar": "Bihar",
    "odisha": "Odisha",
    "punjab": "Punjab",
    "madhya pradesh": "Madhya Pradesh",
}

_TN_DISTRICTS = [
    "chennai", "coimbatore", "madurai", "tiruchirappalli", "trichy", "salem",
    "tirunelveli", "erode", "vellore", "thoothukudi", "thanjavur", "dindigul",
    "kanchipuram", "chengalpattu", "virudhunagar", "karur", "namakkal", "cuddalore",
    "nagapattinam", "villupuram", "krishnagiri", "dharmapuri", "nilgiris", "ooty",
]


def detect_language(text: str) -> str:
    """Detect English ('en'), Tamil ('ta'), or Hindi ('hi'), including code-mixed hints."""
    if not text:
        return "en"
    tamil_chars = len(_TAMIL_RE.findall(text))
    hindi_chars = len(_HINDI_RE.findall(text))
    if tamil_chars >= 2 and tamil_chars >= hindi_chars:
        return "ta"
    if hindi_chars >= 2:
        return "hi"
    words = set(re.findall(r"[a-z]+", text.lower()))
    if len(words & _TANGLISH_TOKENS) >= 1:
        return "ta"
    if len(words & _HINGLISH_TOKENS) >= 1:
        return "hi"
    return "en"


def _parse_indian_income(text: str) -> int | None:
    low = text.lower().replace(",", "")
    # e.g., "2 lakh", "2.5 lakhs", "1.5 lac", "two lakh", "2 லட்சம்", "2 लाख"
    word_nums = {
        "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    }
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:lakh|lakhs|lac|lacs|லட்சம்|लाख)", low)
    if m:
        return int(float(m.group(1)) * 100000)
    for w, n in word_nums.items():
        if re.search(rf"\b{w}\s*(?:lakh|lakhs|lac|lacs)\b", low):
            return n * 100000
    m_k = re.search(r"(?:income|salary|earn|earning|varumanam|aay|வருமானம்|आय)[^\d]{0,20}(\d{4,7})", low)
    if m_k:
        return int(m_k.group(1))
    m_rs = re.search(r"(?:rs\.?|inr|₹)\s*(\d{4,7})", low)
    if m_rs:
        return int(m_rs.group(1))
    m_thousand = re.search(r"(\d+(?:\.\d+)?)\s*(?:thousand|k)\b", low)
    if m_thousand:
        val = int(float(m_thousand.group(1)) * 1000)
        if 1000 <= val <= 5000000:
            return val
    return None


def extract_profile_from_text(text: str) -> dict[str, Any]:
    """
    Extract structured citizen profile fields from natural English, Tamil, Hindi,
    or code-mixed (Tanglish/Hinglish) text.
    Never infers sensitive fields (caste/religion/disability) from names or location!
    """
    extracted: dict[str, Any] = {}
    if not text:
        return extracted
    low = text.lower()

    # Student / Occupation
    if any(k in low for k in ["student", "studying", "padikkiren", "scholarship", "college", "school", "மாணவர்", "மாணவி", "छात्र", "छात्रा", "chhatra"]):
        extracted["occupation"] = "student"
        extracted["is_student"] = True
    elif any(k in low for k in ["farmer", "farming", "agriculture", "vivasayi", "kisan", "விவசாயி", "किसान"]):
        extracted["occupation"] = "farmer"
        extracted["owns_agricultural_land"] = True
    elif any(k in low for k in ["business", "entrepreneur", "startup", "shop", "msme", "தொழில்", "व्यवसाय", "उद्यमी"]):
        extracted["occupation"] = "entrepreneur"
        extracted["owns_business"] = True
    elif any(k in low for k in ["unemployed", "jobless", "looking for job", "வேலையில்லா", "बेरोजगार"]):
        extracted["occupation"] = "unemployed"
        extracted["employment_status"] = "unemployed"
    elif any(k in low for k in ["daily wage", "labour", "labor", "worker", "mason", "coolie", "தொழிலாளி", "मजदूर"]):
        extracted["occupation"] = "daily_wage_worker"
    elif any(k in low for k in ["senior citizen", "retired", "pensioner", "elderly", "முதியோர்", "वरिष्ठ नागरिक"]):
        extracted["occupation"] = "retired"

    # Education stream & year
    if any(k in low for k in ["engineering", "b.tech", "btech", "b.e", "be ", "பொறியியல்", "इंजीनियरिंग"]):
        extracted["education_level"] = "undergraduate"
        extracted["education_stream"] = "engineering"
    elif any(k in low for k in ["medical", "mbbs", "nursing", "pharmacy"]):
        extracted["education_level"] = "undergraduate"
        extracted["education_stream"] = "medical"
    elif any(k in low for k in ["postgraduate", "m.tech", "mba", "msc", "ma ", "masters"]):
        extracted["education_level"] = "postgraduate"
    elif any(k in low for k in ["diploma", "iti", "polytechnic"]):
        extracted["education_level"] = "diploma"
    elif any(k in low for k in ["graduate", "degree", "b.sc", "b.com", "b.a", "college"]):
        extracted["education_level"] = "undergraduate"
    elif any(k in low for k in ["12th", "hsc", "higher secondary", "plus two"]):
        extracted["education_level"] = "higher_secondary"
    elif any(k in low for k in ["10th", "sslc", "matric"]):
        extracted["education_level"] = "secondary"

    year_words = {"first": 1, "1st": 1, "second": 2, "2nd": 2, "third": 3, "3rd": 3, "fourth": 4, "4th": 4, "final": 4}
    for w, yr in year_words.items():
        if re.search(rf"\b{w}\s*[- ]?year\b", low):
            extracted["academic_year"] = yr
            break

    # First generation graduate
    if any(k in low for k in ["first graduate", "first-generation graduate", "first generation graduate", "முதல் பட்டதாரி", "पहला स्नातक"]):
        extracted["first_generation_graduate"] = True

    # Self-help group
    if any(k in low for k in ["self-help group", "self help group", "shg", "சுய உதவிக்குழு", "स्वयं सहायता समूह"]):
        extracted["is_shg_member"] = True

    # Gender — ONLY if explicitly self-stated.
    if re.search(r"\b(i am a woman|i am female|woman entrepreneur|girl student|female|widow|pregnant|பெண்|மகளிர்|महिला)\b", low):
        extracted["gender"] = "female"
    elif re.search(r"\b(i am a man|i am male|male)\b", low):
        extracted["gender"] = "male"

    # Age — explicit pattern only.
    age_match = re.search(r"\b(?:age|aged|i am|i'm|வயது|उम्र)\s*(\d{1,3})\s*(?:years?|yrs?|old)?\b", low)
    if not age_match:
        age_match = re.search(r"\b(\d{1,3})\s*(?:years?\s+old|yrs?\s+old)\b", low)
    if age_match:
        age_val = int(age_match.group(1))
        if 1 <= age_val <= 115:
            extracted["age"] = age_val

    # Annual family income
    income = _parse_indian_income(text)
    if income is not None:
        extracted["annual_family_income"] = income

    # State & district
    for alias, canonical in _STATE_ALIASES.items():
        if alias in low:
            extracted["state"] = canonical
            break
    for d in _TN_DISTRICTS:
        if re.search(rf"\b{re.escape(d)}\b", low):
            extracted["district"] = "Tiruchirappalli" if d == "trichy" else d.title()
            extracted.setdefault("state", "Tamil Nadu")
            break

    # Rural / urban
    if any(k in low for k in ["rural", "village", "panchayat", "கிராமம்", "கிராமப்புற", "ग्रामीण", "गांव"]):
        extracted["residence_type"] = "rural"
    elif any(k in low for k in ["urban", "city", "town", "chennai", "நகரம்", "நகர்ப்புற", "शहरी"]):
        extracted["residence_type"] = "urban"

    # Housing status
    if any(k in low for k in ["no house", "don't own a house", "do not own a house", "rented house", "kutcha house", "homeless", "வீடு இல்லை"]):
        extracted["owns_house"] = False

    # Land ownership (explicit) — English, Tamil, Hindi
    land_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:acres?|acre|ஏக்கர்|एकड़)", low)
    if land_m:
        extracted["owns_agricultural_land"] = True
        extracted["land_area_acres"] = float(land_m.group(1))

    # Disability ONLY if explicitly stated by user.
    if any(k in low for k in ["i have a disability", "person with disability", "disabled", "differently abled", "divyang", "மாற்றுத்திறனாளி", "दिव्यांग"]):
        extracted["has_disability"] = True
        pct_m = re.search(r"(\d{1,3})\s*%\s*(?:disability|disabled)", low)
        if pct_m and int(pct_m.group(1)) <= 100:
            extracted["disability_percentage"] = int(pct_m.group(1))

    # Social category ONLY if explicitly self-declared.
    for cat_pat, cat_val in [
        (r"\b(sc category|scheduled caste|\bsc\b student|\bsc\b)\b", "SC"),
        (r"\b(st category|scheduled tribe|\bst\b student|\bst\b)\b", "ST"),
        (r"\b(\bmbc\b)\b", "MBC"),
        (r"\b(\bobc\b)\b", "OBC"),
        (r"\b(\bbc\b category|\bbc\b student)\b", "BC"),
        (r"\b(\bews\b)\b", "EWS"),
    ]:
        if re.search(cat_pat, low):
            extracted["social_category"] = cat_val
            break

    return extracted


# Concise UI & assistant phrases in English, Tamil, and Hindi.
MESSAGES: dict[str, dict[str, str]] = {
    "disclaimer": {
        "en": "Note: Eligibility checks are informational based on recorded rules and do not guarantee government approval.",
        "ta": "குறிப்பு: இந்தத் தகுதிச் சரிபார்ப்பு பதிவுசெய்யப்பட்ட விதிகளின் அடிப்படையில் மட்டுமே; இது அரசு ஒப்புதலை உறுதிப்படுத்தாது.",
        "hi": "नोट: यह पात्रता जाँच केवल दर्ज नियमों पर आधारित सूचनात्मक परिणाम है; यह सरकारी स्वीकृति की गारंटी नहीं है।",
    },
    "greeting": {
        "en": "Hello! I am JanMitra, your AI guide to Central and Tamil Nadu government welfare schemes.",
        "ta": "வணக்கம்! நான் ஜன்மித்ரா, மத்திய மற்றும் தமிழ்நாடு அரசு நலத்திட்டங்களுக்கான உங்கள் AI வழிகாட்டி.",
        "hi": "नमस्ते! मैं जनमित्र हूँ, केंद्र और तमिलनाडु सरकार की कल्याणकारी योजनाओं के लिए आपका AI मार्गदर्शक।",
    },
    "found_schemes": {
        "en": "Based on your details, here are the most relevant schemes I checked against our recorded eligibility rules:",
        "ta": "நீங்கள் வழங்கிய விவரங்களின் அடிப்படையில், பதிவுசெய்யப்பட்ட விதிகளுடன் ஒப்பிட்டு கண்டறிந்த முக்கிய நலத்திட்டங்கள்:",
        "hi": "आपके विवरण के आधार पर, दर्ज पात्रता नियमों से जाँची गई सबसे प्रासंगिक योजनाएँ यहाँ हैं:",
    },
    "unverified": {
        "en": "I could not verify this information from the available official sources. Please consult the relevant government department or official portal.",
        "ta": "கிடைக்கும் அதிகாரப்பூர்வ ஆதாரங்களிலிருந்து இந்தத் தகவலை என்னால் உறுதிப்படுத்த முடியவில்லை. தயவுசெய்து சம்பந்தப்பட்ட அரசுத் துறை அல்லது அதிகாரப்பூர்வ இணையதளத்தைத் தொடர்பு கொள்ளவும்.",
        "hi": "मैं उपलब्ध आधिकारिक स्रोतों से इस जानकारी की पुष्टि नहीं कर सका। कृपया संबंधित सरकारी विभाग या आधिकारिक पोर्टल से संपर्क करें।",
    },
}
