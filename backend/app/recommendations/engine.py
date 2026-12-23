from __future__ import annotations

import math
from collections import Counter
from datetime import date
from typing import Any, Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.eligibility.engine import (
    ADDITIONAL_INFORMATION_REQUIRED,
    DOES_NOT_MEET_RECORDED_CRITERIA,
    FIELD_LABELS,
    MANUAL_REVIEW_REQUIRED,
    MEETS_RECORDED_CRITERIA,
    evaluate_scheme_eligibility,
)

# Configurable ranking weights (must sum to 1.0).
DEFAULT_WEIGHTS = {
    "semantic_similarity": 0.30,
    "geographic_fit": 0.20,
    "beneficiary_fit": 0.20,
    "document_readiness": 0.15,
    "deadline_proximity": 0.10,
    "profile_completeness": 0.05,
}

# Citizen-friendly adaptive question templates.
ADAPTIVE_QUESTIONS: dict[str, dict[str, str]] = {
    "annual_family_income": {
        "en": "What is your approximate annual family income (in INR)?",
        "ta": "உங்கள் குடும்பத்தின் ஆண்டு வருமானம் (ரூபாயில்) சுமார் எவ்வளவு?",
        "hi": "आपकी अनुमानित वार्षिक पारिवारिक आय (रुपये में) कितनी है?",
    },
    "state": {
        "en": "Which Indian state or union territory do you currently reside in?",
        "ta": "நீங்கள் தற்போது எந்த மாநிலத்தில் வசிக்கிறீர்கள்?",
        "hi": "आप वर्तमान में किस राज्य या केंद्र शासित प्रदेश में रहते हैं?",
    },
    "age": {
        "en": "What is your age (or date of birth)?",
        "ta": "உங்கள் வயது (அல்லது பிறந்த தேதி) என்ன?",
        "hi": "आपकी उम्र (या जन्म तिथि) क्या है?",
    },
    "occupation": {
        "en": "What is your primary occupation (e.g., student, farmer, worker, business owner, homemaker, retired)?",
        "ta": "உங்கள் முக்கிய தொழில் என்ன (மாணவர், விவசாயி, தொழிலாளி, தொழில் முனைவோர், இல்லத்தரசி, ஓய்வு பெற்றவர்)?",
        "hi": "आपका मुख्य व्यवसाय क्या है (छात्र, किसान, श्रमिक, व्यवसायी, गृहिणी, सेवानिवृत्त)?",
    },
    "education_level": {
        "en": "What is your current or highest educational qualification?",
        "ta": "உங்கள் தற்போதைய அல்லது உயர்ந்த கல்வித் தகுதி என்ன?",
        "hi": "आपकी वर्तमान या उच्चतम शैक्षणिक योग्यता क्या है?",
    },
    "gender": {
        "en": "Which gender should be used for checking gender-specific schemes? (optional)",
        "ta": "பெண்கள்/குறிப்பிட்ட நலத்திட்டங்களை சரிபார்க்க பாலினத்தை குறிப்பிடுகிறீர்களா? (விருப்பமானது)",
        "hi": "क्या आप योजना पात्रता जाँच के लिए अपना लिंग बताना चाहेंगे? (वैकल्पिक)",
    },
    "residence_type": {
        "en": "Do you live in a rural or urban area?",
        "ta": "நீங்கள் கிராமப்புறத்தில் வசிக்கிறீர்களா அல்லது நகர்ப்புறத்தில் வசிக்கிறீர்களா?",
        "hi": "क्या आप ग्रामीण क्षेत्र में रहते हैं या शहरी क्षेत्र में?",
    },
    "is_student": {
        "en": "Are you currently enrolled as a student in a school or college?",
        "ta": "நீங்கள் தற்போது பள்ளி அல்லது கல்லூரியில் மாணவராகப் படிக்கிறீர்களா?",
        "hi": "क्या आप वर्तमान में किसी स्कूल या कॉलेज में छात्र हैं?",
    },
    "first_generation_graduate": {
        "en": "Are you the first graduate in your family?",
        "ta": "நீங்கள் உங்கள் குடும்பத்தில் முதல் பட்டதாரியா?",
        "hi": "क्या आप अपने परिवार के पहले स्नातक हैं?",
    },
    "owns_agricultural_land": {
        "en": "Does your family own cultivable agricultural land?",
        "ta": "உங்கள் குடும்பத்திற்கு விவசாய நிலம் உள்ளதா?",
        "hi": "क्या आपके परिवार के पास कृषि योग्य भूमि है?",
    },
    "owns_business": {
        "en": "Do you own or plan to start a small business / enterprise?",
        "ta": "நீங்கள் சிறு தொழில் நடத்துகிறீர்களா அல்லது தொடங்க திட்டமிட்டுள்ளீர்களா?",
        "hi": "क्या आप कोई छोटा व्यवसाय चलाते हैं या शुरू करने की योजना बना रहे हैं?",
    },
    "is_shg_member": {
        "en": "Are you a member of a Women's Self-Help Group (SHG)?",
        "ta": "நீங்கள் மகளிர் சுய உதவிக்குழு உறுப்பினரா?",
        "hi": "क्या आप महिला स्वयं सहायता समूह (SHG) की सदस्य हैं?",
    },
    "social_category": {
        "en": "With your consent, what is your social category (General, OBC/BC/MBC, SC, ST, EWS, Minority)? (optional)",
        "ta": "உங்கள் சம்மதத்துடன், சமூகப் பிரிவை குறிப்பிடுகிறீர்களா (General, BC, MBC, SC, ST, EWS)? (விருப்பமானது)",
        "hi": "आपकी सहमति से, आपकी सामाजिक श्रेणी क्या है (General, OBC, SC, ST, EWS)? (वैकल्पिक)",
    },
    "has_disability": {
        "en": "With your consent, are you a person with a benchmark disability? (optional)",
        "ta": "உங்கள் சம்மதத்துடன், நீங்கள் மாற்றுத்திறனாளியா? (விருப்பமானது)",
        "hi": "आपकी सहमति से, क्या आप दिव्यांग व्यक्ति हैं? (वैकल्पिक)",
    },
    "owns_house": {
        "en": "Does your family already own a pucca (permanent) house?",
        "ta": "உங்கள் குடும்பத்திற்கு ஏற்கனவே கான்கிரீட் (புக்கா) வீடு உள்ளதா?",
        "hi": "क्या आपके परिवार के पास पहले से पक्का मकान है?",
    },
    "has_bpl_card": {
        "en": "Does your household hold a BPL / Priority / Antyodaya ration card?",
        "ta": "உங்கள் குடும்பத்தில் முன்னுரிமை / BPL ரேஷன் அட்டை உள்ளதா?",
        "hi": "क्या आपके परिवार के पास BPL / प्राथमिकता राशन कार्ड है?",
    },
}


def _profile_to_query_text(profile: dict[str, Any]) -> str:
    parts: list[str] = []
    if profile.get("occupation"):
        parts.append(str(profile["occupation"]))
    if profile.get("is_student"):
        parts.append("student scholarship education college university")
    if profile.get("education_level"):
        parts.append(str(profile["education_level"]))
    if profile.get("education_stream"):
        parts.append(str(profile["education_stream"]))
    if profile.get("first_generation_graduate"):
        parts.append("first generation graduate scholarship")
    if profile.get("owns_agricultural_land"):
        parts.append("farmer agriculture land kisan crop")
    if profile.get("owns_business"):
        parts.append("entrepreneur business loan msme startup")
    if profile.get("is_shg_member"):
        parts.append("women self help group shg livelihood")
    if profile.get("gender") == "female":
        parts.append("women female girl maternal")
    if profile.get("has_disability"):
        parts.append("disability divyang assistive pension")
    if profile.get("age") is not None and isinstance(profile.get("age"), (int, float)) and profile["age"] >= 60:
        parts.append("senior citizen pension elderly healthcare")
    if profile.get("state"):
        parts.append(str(profile["state"]))
    if profile.get("residence_type"):
        parts.append(str(profile["residence_type"]))
    if profile.get("owns_house") is False:
        parts.append("housing awas house construction")
    if profile.get("employment_status") == "unemployed":
        parts.append("unemployed youth skill training job")
    return " ".join(parts).strip() or "government welfare scheme citizen benefit"


def _compute_deadline_score(closing_date: Optional[date], today: date) -> float:
    if not closing_date:
        return 0.5  # Rolling / open-ended
    days_left = (closing_date - today).days
    if days_left < 0:
        return 0.0
    if days_left <= 15:
        return 1.0
    if days_left <= 45:
        return 0.85
    if days_left <= 90:
        return 0.7
    return 0.55


def _compute_profile_completeness(profile: dict[str, Any]) -> float:
    key_fields = [
        "age", "state", "occupation", "annual_family_income",
        "education_level", "gender", "residence_type", "is_student",
    ]
    present = sum(1 for k in key_fields if profile.get(k) is not None and profile.get(k) != "")
    return present / len(key_fields)


def recommend_schemes(
    *,
    profile: dict[str, Any],
    schemes_data: list[dict[str, Any]],
    user_doc_types: Optional[set[str]] = None,
    weights: Optional[dict[str, float]] = None,
    reference_date: Optional[date] = None,
    language: str = "en",
) -> dict[str, Any]:
    """
    Hybrid recommendation engine:
      1. Evaluates hard deterministic eligibility constraints first.
      2. Computes transparent relevance scores (never labelled as approval probability).
      3. Groups strictly into the 4 canonical outcomes.
      4. Runs adaptive questioning selection (ranks missing fields by uncertainty reduction).
    """
    today = reference_date or date.today()
    w = weights or DEFAULT_WEIGHTS
    docs_have = {d.lower() for d in (user_doc_types or set())}

    # Compute TF-IDF cosine similarity across all candidate schemes.
    query_text = _profile_to_query_text(profile)
    corpus = [
        f"{s.get('name', '')} {s.get('short_description', '')} {s.get('description', '')} "
        f"{' '.join(s.get('target_beneficiaries') or [])} {' '.join(s.get('tags') or [])} "
        f"{s.get('applicable_state', '')}"
        for s in schemes_data
    ]
    if corpus:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=2000)
        tfidf_matrix = vectorizer.fit_transform([query_text] + corpus)
        sims = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    else:
        sims = []

    completeness = _compute_profile_completeness(profile)
    grouped: dict[str, list[dict[str, Any]]] = {
        MEETS_RECORDED_CRITERIA: [],
        ADDITIONAL_INFORMATION_REQUIRED: [],
        MANUAL_REVIEW_REQUIRED: [],
        DOES_NOT_MEET_RECORDED_CRITERIA: [],
    }
    missing_field_counter: Counter[str] = Counter()

    for idx, s in enumerate(schemes_data):
        assessment = evaluate_scheme_eligibility(
            scheme_code=s["scheme_code"],
            rule_json=s.get("rule_json"),
            rule_version=s.get("rule_version", 1),
            exclusion_rule_json=s.get("exclusion_rule_json"),
            mutually_exclusive_with=s.get("mutually_exclusive_with"),
            scheme_status=s.get("status", "active"),
            closing_date=s.get("closing_date"),
            effective_from=s.get("effective_from"),
            effective_to=s.get("effective_to"),
            reference_date=today,
            profile=profile,
            source_clause=s.get("source_clause"),
        )

        # Count missing fields across ADDITIONAL_INFORMATION_REQUIRED schemes for adaptive questioning.
        if assessment.outcome == ADDITIONAL_INFORMATION_REQUIRED:
            for mf in assessment.missing_fields:
                missing_field_counter[mf] += 1

        # Semantic similarity (normalized 0-1).
        sem_score = float(sims[idx]) if idx < len(sims) else 0.0
        sem_score = min(1.0, max(0.0, sem_score * 2.2))  # gentle rescaling

        # Geographic fit.
        user_state = str(profile.get("state") or "").strip().lower()
        sch_state = str(s.get("applicable_state") or "All India").strip().lower()
        if sch_state == "all india":
            geo_score = 0.85
        elif user_state and user_state == sch_state:
            geo_score = 1.0
        elif not user_state:
            geo_score = 0.5
        else:
            geo_score = 0.0

        # Beneficiary fit.
        occ = str(profile.get("occupation") or "").strip().lower()
        targets = [str(t).lower() for t in (s.get("target_beneficiaries") or [])]
        ben_score = 0.4
        if occ and any(occ in t or t in occ for t in targets):
            ben_score = 1.0
        elif profile.get("is_student") and any("student" in t for t in targets):
            ben_score = 1.0
        elif profile.get("owns_agricultural_land") and any("farmer" in t for t in targets):
            ben_score = 1.0
        elif profile.get("gender") == "female" and any("women" in t or "girl" in t for t in targets):
            ben_score = 0.9

        # Document readiness.
        req_docs = s.get("required_documents") or []
        mandatory = [d for d in req_docs if d.get("is_mandatory", True)]
        if not mandatory:
            doc_score = 1.0
        else:
            matched = sum(1 for d in mandatory if str(d.get("doc_type", "")).lower() in docs_have)
            doc_score = matched / len(mandatory)

        deadline_score = _compute_deadline_score(s.get("closing_date"), today)

        raw_score = (
            w["semantic_similarity"] * sem_score
            + w["geographic_fit"] * geo_score
            + w["beneficiary_fit"] * ben_score
            + w["document_readiness"] * doc_score
            + w["deadline_proximity"] * deadline_score
            + w["profile_completeness"] * completeness
        )
        relevance_score = round(min(100.0, max(0.0, raw_score * 100.0)), 1)

        reasons: list[str] = []
        if geo_score >= 1.0:
            reasons.append(f"Applicable in {s.get('applicable_state')}")
        elif sch_state == "all india":
            reasons.append("Central scheme available nationwide")
        if ben_score >= 0.9:
            reasons.append("Matches your occupation or beneficiary group")
        if sem_score >= 0.3:
            reasons.append("Strong topic match to your profile")
        if s.get("closing_date"):
            days_left = (s["closing_date"] - today).days
            if 0 <= days_left <= 30:
                reasons.append(f"Upcoming deadline in {days_left} day(s)")
        if assessment.outcome == ADDITIONAL_INFORMATION_REQUIRED and assessment.missing_fields:
            labels = [FIELD_LABELS.get(f, f) for f in assessment.missing_fields[:3]]
            reasons.append(f"Needs: {', '.join(labels)}")
        if not reasons:
            reasons.append("Included based on recorded scheme metadata")

        entry = {
            "scheme_id": s["id"],
            "scheme_code": s["scheme_code"],
            "name": s["name"],
            "name_ta": s.get("name_ta"),
            "name_hi": s.get("name_hi"),
            "short_description": s.get("short_description"),
            "government_level": s.get("government_level"),
            "applicable_state": s.get("applicable_state"),
            "financial_benefit_summary": s.get("financial_benefit_summary"),
            "benefit_type": s.get("benefit_type"),
            "closing_date": s["closing_date"].isoformat() if s.get("closing_date") else None,
            "is_demo": s.get("is_demo", False),
            "verification_status": s.get("verification_status"),
            "official_application_url": s.get("official_application_url"),
            "eligibility_outcome": assessment.outcome,
            "relevance_score": relevance_score,
            "score_note": "Contextual relevance score (0-100) based on topic match, location, beneficiary fit, doc readiness, and deadlines. Not an approval probability.",
            "score_breakdown": {
                "semantic_similarity": round(sem_score * 100, 1),
                "geographic_fit": round(geo_score * 100, 1),
                "beneficiary_fit": round(ben_score * 100, 1),
                "document_readiness": round(doc_score * 100, 1),
                "deadline_proximity": round(deadline_score * 100, 1),
                "profile_completeness": round(completeness * 100, 1),
            },
            "why_recommended": reasons,
            "missing_fields": assessment.missing_fields,
            "condition_breakdown": assessment.conditions,
            "explanation": assessment.explanation,
            "next_action": assessment.next_action,
            "rule_version": assessment.rule_version,
        }
        grouped[assessment.outcome].append(entry)

    # Sort each bucket by relevance_score descending.
    for key in grouped:
        grouped[key].sort(key=lambda x: x["relevance_score"], reverse=True)

    # Build top adaptive follow-up questions that resolve uncertainty for the most schemes.
    top_questions: list[dict[str, Any]] = []
    lang = language if language in ("en", "ta", "hi") else "en"
    for fname, count in missing_field_counter.most_common(5):
        q_tmpl = ADAPTIVE_QUESTIONS.get(fname, {})
        q_text = q_tmpl.get(lang) or q_tmpl.get("en") or f"Could you please share your {FIELD_LABELS.get(fname, fname)}?"
        top_questions.append({
            "field": fname,
            "label": FIELD_LABELS.get(fname, fname),
            "question": q_text,
            "schemes_unlocked": count,
        })

    return {
        "summary": {
            "total_evaluated": len(schemes_data),
            "meets_recorded_criteria": len(grouped[MEETS_RECORDED_CRITERIA]),
            "additional_information_required": len(grouped[ADDITIONAL_INFORMATION_REQUIRED]),
            "manual_review_required": len(grouped[MANUAL_REVIEW_REQUIRED]),
            "does_not_meet_recorded_criteria": len(grouped[DOES_NOT_MEET_RECORDED_CRITERIA]),
            "profile_completeness_pct": round(completeness * 100),
        },
        "weights_used": w,
        "meets_recorded_criteria": grouped[MEETS_RECORDED_CRITERIA],
        "additional_information_required": grouped[ADDITIONAL_INFORMATION_REQUIRED],
        "manual_review_required": grouped[MANUAL_REVIEW_REQUIRED],
        "does_not_meet_recorded_criteria": grouped[DOES_NOT_MEET_RECORDED_CRITERIA],
        "adaptive_questions": top_questions,
    }
