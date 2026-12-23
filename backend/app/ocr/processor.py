from __future__ import annotations

import io
import os
import re
from datetime import date, datetime
from typing import Any, Optional

from app.core.privacy import redact_pii

# Optional OCR engines detected gracefully at runtime.
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None  # type: ignore

try:
    from PIL import Image
except ImportError:
    Image = None  # type: ignore

try:
    import pytesseract
except ImportError:
    pytesseract = None  # type: ignore


DOC_TYPE_KEYWORDS: dict[str, list[str]] = {
    "income_certificate": ["income certificate", "annual income", "family income", "வருமான சான்றிதழ்", "आय प्रमाण"],
    "community_certificate": ["community certificate", "caste certificate", "scheduled caste", "backward class", "சாதி சான்றிதழ்", "जाति प्रमाण"],
    "bonafide_certificate": ["bonafide", "bona fide", "enrolled student", "studying in", "academic year"],
    "first_graduate_certificate": ["first graduate", "first-generation", "no graduate in the family", "முதல் பட்டதாரி"],
    "residence_certificate": ["nativity certificate", "residence certificate", "domicile certificate", "resident of"],
    "marksheet": ["marksheet", "mark sheet", "statement of marks", "cgpa", "percentage", "grade sheet"],
    "land_ownership": ["patta", "chitta", "land ownership", "survey no", "agricultural land", "acres", "khasra"],
    "disability_certificate": ["disability certificate", "benchmark disability", "udid", "percentage of disability"],
    "ration_card": ["ration card", "family card", "smart card", "priority household", "bpl"],
    "bank_passbook": ["passbook", "ifsc", "savings account", "account holder"],
}


def detect_document_type(text: str, hint: Optional[str] = None) -> str:
    low = (text or "").lower()
    best_type = hint or "other"
    best_hits = 0
    for dtype, keywords in DOC_TYPE_KEYWORDS.items():
        hits = sum(1 for kw in keywords if kw in low)
        if hits > best_hits:
            best_hits = hits
            best_type = dtype
    return best_type


def extract_structured_fields(text: str, doc_type: str) -> tuple[dict[str, Any], float]:
    """
    Extract structured fields from OCR/PDF text using conservative regex parsers.
    Returns (fields_dict, confidence_score_0_to_1).
    IMPORTANT: Extraction is NOT authenticity verification!
    """
    fields: dict[str, Any] = {}
    if not text or not text.strip():
        return fields, 0.0

    # Applicant name
    name_m = re.search(r"(?:name\s*(?:of\s*(?:the\s*)?(?:applicant|student|holder|certificant))?\s*[:\-]\s*)([A-Za-z][A-Za-z\s\.]{2,50})", text, re.IGNORECASE)
    if name_m:
        fields["holder_name"] = name_m.group(1).strip().splitlines()[0].strip()

    # Certificate number
    cert_m = re.search(r"(?:certificate\s*(?:no|number)\s*[:\-#]?\s*)([A-Z0-9\-\/]{5,30})", text, re.IGNORECASE)
    if cert_m:
        fields["certificate_number"] = cert_m.group(1).strip()

    # Issue / valid until date
    issue_m = re.search(r"(?:date\s*of\s*issue|issued\s*on|issue\s*date)\s*[:\-]\s*(\d{2,4}[\-\/]\d{2}[\-\/]\d{2,4})", text, re.IGNORECASE)
    if issue_m:
        fields["issue_date"] = issue_m.group(1)

    valid_m = re.search(r"(?:valid\s*(?:until|upto|till)|expiry\s*date)\s*[:\-]\s*(\d{2,4}[\-\/]\d{2}[\-\/]\d{2,4})", text, re.IGNORECASE)
    if valid_m:
        fields["expiry_date"] = valid_m.group(1)

    # Income
    inc_m = re.search(r"(?:annual\s*(?:family\s*)?income|total\s*income)\s*[:\-]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+)", text, re.IGNORECASE)
    if inc_m:
        try:
            fields["annual_family_income"] = int(inc_m.group(1).replace(",", ""))
        except ValueError:
            pass

    # State / District
    for st in ["Tamil Nadu", "Kerala", "Karnataka", "Maharashtra", "Delhi", "Uttar Pradesh", "Andhra Pradesh"]:
        if st.lower() in text.lower():
            fields["state"] = st
            break
    dist_m = re.search(r"(?:district)\s*[:\-]\s*([A-Za-z\s]{3,30})", text, re.IGNORECASE)
    if dist_m:
        fields["district"] = dist_m.group(1).strip().splitlines()[0].strip()

    # Community / Category
    if doc_type == "community_certificate" or "community" in text.lower():
        cat_m = re.search(r"\b(SC|ST|MBC|BC|OBC|EWS|General)\b", text)
        if cat_m:
            fields["social_category"] = cat_m.group(1)

    # Disability %
    if doc_type == "disability_certificate" or "disability" in text.lower():
        dis_m = re.search(r"(\d{1,3})\s*%", text)
        if dis_m and int(dis_m.group(1)) <= 100:
            fields["disability_percentage"] = int(dis_m.group(1))

    # Land area
    land_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:acres?|acre|hectares?)", text, re.IGNORECASE)
    if land_m:
        fields["land_area"] = f"{land_m.group(1)} acres"

    # First graduate marker
    if "first graduate" in text.lower() or "no graduate in the family" in text.lower():
        fields["first_generation_graduate"] = True

    # Confidence heuristic based on text length and extracted field count.
    score = 0.0
    if len(text.strip()) >= 40:
        score += 0.35
    if fields:
        score += min(0.55, len(fields) * 0.14)
    if doc_type != "other":
        score += 0.10
    return fields, round(min(0.95, score), 2)


def _parse_any_date(val: Optional[str]) -> Optional[date]:
    if not val:
        return None
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(val.strip(), fmt).date()
        except ValueError:
            continue
    return None


def check_consistency(extracted: dict[str, Any], profile: dict[str, Any]) -> tuple[list[dict[str, Any]], str]:
    """Compare extracted document fields against the citizen profile."""
    checks: list[dict[str, Any]] = []
    has_mismatch = False

    if "annual_family_income" in extracted and profile.get("annual_family_income") is not None:
        doc_inc = int(extracted["annual_family_income"])
        prof_inc = int(profile["annual_family_income"])
        match = abs(doc_inc - prof_inc) <= 5000
        if not match:
            has_mismatch = True
        checks.append({
            "field": "annual_family_income",
            "profile_value": prof_inc,
            "document_value": doc_inc,
            "status": "MATCH" if match else "MISMATCH",
            "note": "Matches profile within tolerance." if match else "Document income differs from profile income — please verify.",
        })

    if "state" in extracted and profile.get("state"):
        match = extracted["state"].strip().lower() == str(profile["state"]).strip().lower()
        if not match:
            has_mismatch = True
        checks.append({
            "field": "state",
            "profile_value": profile["state"],
            "document_value": extracted["state"],
            "status": "MATCH" if match else "MISMATCH",
            "note": "State matches." if match else "State on document does not match your profile.",
        })

    expiry = _parse_any_date(extracted.get("expiry_date"))
    if expiry and expiry < date.today():
        checks.append({
            "field": "expiry_date",
            "profile_value": date.today().isoformat(),
            "document_value": expiry.isoformat(),
            "status": "EXPIRED",
            "note": "This certificate appears to be expired based on extracted expiry date.",
        })
        return checks, "expired"

    if has_mismatch:
        return checks, "information_mismatch"
    return checks, "available"


def process_uploaded_document(
    file_bytes: bytes,
    filename: str,
    mime_type: str,
    *,
    hint_doc_type: Optional[str] = None,
    profile: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Process a PDF or image in memory (never retaining raw bytes unnecessarily).
    Uses PyPDF for text-based PDFs and Tesseract OCR when installed for images.
    """
    ext = os.path.splitext(filename)[1].lower().lstrip(".")
    extracted_text = ""
    engine_used = "unavailable"
    notes: list[str] = []

    if ext == "pdf" or mime_type == "application/pdf":
        if PdfReader is not None:
            try:
                reader = PdfReader(io.BytesIO(file_bytes))
                pages = []
                for p in reader.pages[:10]:
                    pages.append(p.extract_text() or "")
                extracted_text = "\n".join(pages).strip()
                engine_used = "pypdf"
            except Exception as exc:
                notes.append(f"PDF text extraction error: {type(exc).__name__}")
        if not extracted_text:
            notes.append(
                "No embedded text found in PDF (it may be scanned). Install Tesseract OCR or PaddleOCR for scanned-image extraction."
            )
    elif ext in ("jpg", "jpeg", "png"):
        if Image is not None and pytesseract is not None:
            try:
                img = Image.open(io.BytesIO(file_bytes))
                extracted_text = pytesseract.image_to_string(img)
                engine_used = "tesseract"
            except Exception as exc:
                engine_used = "tesseract_unavailable"
                notes.append(f"Tesseract OCR binary not available ({type(exc).__name__}). Manual verification suggested.")
        else:
            engine_used = "ocr_not_installed"
            notes.append(
                "Image OCR engine (Tesseract/PaddleOCR) is not installed in this environment. Upload a text-selectable PDF or enter document details manually."
            )

    doc_type = detect_document_type(extracted_text, hint=hint_doc_type)
    fields, confidence = extract_structured_fields(extracted_text, doc_type)
    checks, readiness_status = check_consistency(fields, profile or {})

    if not extracted_text:
        readiness_status = "requires_manual_review" if engine_used in ("ocr_not_installed", "tesseract_unavailable") else "unreadable"

    preview = redact_pii(extracted_text[:600]) if extracted_text else ""

    return {
        "engine_used": engine_used,
        "detected_doc_type": doc_type,
        "raw_text_preview": preview,
        "extracted_fields": fields,
        "confidence_score": confidence,
        "consistency_checks": checks,
        "readiness_status": readiness_status,
        "expiry_date": _parse_any_date(fields.get("expiry_date")),
        "authenticity_disclaimer": (
            "OCR extraction reads text from the uploaded file only. It does NOT verify official government authenticity."
        ),
        "notes": notes,
    }
