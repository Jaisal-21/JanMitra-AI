from __future__ import annotations

import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from app.core.database import SessionLocal, init_db
from app.core.privacy import logger
from app.core.security import hash_password
from app.models.entities import (
    Application,
    ConsentRecord,
    DocumentChunk,
    EligibilityRule,
    FamilyMember,
    Feedback,
    GovernmentDocument,
    Household,
    HouseholdMember,
    Notification,
    NotificationPreference,
    OfficialSource,
    PolicyUpdate,
    RequiredDocument,
    SavedScheme,
    Scheme,
    SchemeBenefit,
    SchemeCategory,
    SchemeVersion,
    User,
    UserProfile,
)
from app.rag.pipeline import chunk_document, content_hash
from app.services.scheme_loader import calculate_profile_completion

CATEGORIES = [
    ("education", "Education", "கல்வி", "शिक्षा", "GraduationCap", "Scholarships, fellowships, and student support"),
    ("agriculture", "Agriculture", "விவசாயம்", "कृषि", "Sprout", "Farmer income support, crop insurance, and subsidies"),
    ("healthcare", "Healthcare", "சுகாதாரம்", "स्वास्थ्य", "HeartPulse", "Health insurance, maternal care, and medical support"),
    ("employment", "Employment", "வேலைவாய்ப்பு", "रोजगार", "Briefcase", "Jobs, apprenticeships, and unorganized worker welfare"),
    ("housing", "Housing", "வீட்டு வசதி", "आवास", "Home", "Affordable urban and rural housing assistance"),
    ("women-and-child-development", "Women & Child", "பெண்கள் மற்றும் குழந்தைகள்", "महिला एवं बाल", "Users", "Support for women, mothers, and girl children"),
    ("entrepreneurship", "Entrepreneurship", "தொழில்முனைவோர்", "उद्यमिता", "Store", "Micro-business loans, seed grants, and MSME support"),
    ("financial-assistance", "Financial Assistance", "நிதி உதவி", "वित्तीय सहायता", "IndianRupee", "Direct transfers, stipends, and fee concessions"),
    ("social-security", "Social Security", "சமூக பாதுகாப்பு", "सामाजिक सुरक्षा", "ShieldCheck", "Safety nets for vulnerable households"),
    ("senior-citizen-welfare", "Senior Citizen Welfare", "முதியோர் நலன்", "वरिष्ठ नागरिक", "HeartHandshake", "Old-age pensions and elderly healthcare"),
    ("disability-welfare", "Disability Welfare", "மாற்றுத்திறனாளி நலன்", "दिव्यांग कल्याण", "Accessibility", "Assistive devices, pensions, and scholarships"),
    ("skill-development", "Skill Development", "திறன் மேம்பாடு", "कौशल विकास", "Award", "Vocational training, coding, and certification"),
    ("food-security", "Food Security", "உணவுப் பாதுகாப்பு", "खाद्य सुरक्षा", "Wheat", "Ration cards and nutrition assistance"),
    ("rural-development", "Rural Development", "கிராமப்புற மேம்பாடு", "ग्रामीण विकास", "Trees", "Rural infrastructure, SHGs, and livelihoods"),
    ("insurance", "Insurance", "காப்பீடு", "बीमा", "Umbrella", "Life, accident, health, and crop insurance"),
    ("pension", "Pension", "ஓய்வூதியம்", "पेंशन", "Wallet", "Contributory and non-contributory pension plans"),
    ("environment", "Environment", "சுற்றுச்சூழல்", "पर्यावरण", "Sun", "Solar, water conservation, and sustainable farming"),
    ("subsidy", "Subsidy", "மானியம்", "सब्सिडी", "BadgePercent", "Targeted utility and input subsidies"),
]


def _resolve_data_dir() -> Path:
    here = Path(__file__).resolve()
    candidates = [
        here.parents[2] / "data",   # repo_root/data
        here.parents[1] / "data",   # /app/data in Docker
        Path.cwd().parent / "data",
        Path.cwd() / "data",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError("Could not locate JanMitra AI 'data/' directory.")


def _load_json_list(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def seed_database() -> None:
    init_db()
    db = SessionLocal()
    try:
        # 1. Categories
        cat_map: dict[str, SchemeCategory] = {}
        for slug, name, name_ta, name_hi, icon, desc in CATEGORIES:
            cat = db.query(SchemeCategory).filter_by(slug=slug).first()
            if not cat:
                cat = SchemeCategory(slug=slug, name=name, name_ta=name_ta, name_hi=name_hi, icon=icon, description=desc)
                db.add(cat)
                db.flush()
            cat_map[slug] = cat

        # 2. Official Sources
        def get_source(name: str, url: str, stype: str, auth: str, jur: str, is_demo: bool) -> OfficialSource:
            src = db.query(OfficialSource).filter_by(name=name).first()
            if not src:
                src = OfficialSource(name=name, url=url, source_type=stype, authority=auth, jurisdiction=jur, is_demo=is_demo)
                db.add(src)
                db.flush()
            return src

        src_myscheme = get_source("myScheme National Portal", "https://www.myscheme.gov.in/", "government_portal", "Government of India", "All India", False)
        src_tn = get_source("Government of Tamil Nadu Portal", "https://www.tn.gov.in/", "government_portal", "Government of Tamil Nadu", "Tamil Nadu", False)
        src_demo = get_source("JanMitra Sample Test Dataset", "https://localhost/demo-dataset", "demo", "Sample Test Data", "All India", True)

        # 3. Load Scheme JSON datasets (verified-reference & catalog records)
        data_dir = _resolve_data_dir()
        ref_schemes = _load_json_list(data_dir / "verified_schemes" / "central_and_tn_schemes.json")
        state_flagship_path = data_dir / "verified_schemes" / "state_flagship_schemes.json"
        state_flagships = _load_json_list(state_flagship_path) if state_flagship_path.exists() else []
        demo_schemes = _load_json_list(data_dir / "demo" / "demo_schemes.json")
        all_items = ref_schemes + state_flagships + demo_schemes

        today = date.today()
        created_schemes = 0
        for item in all_items:
            code = item["scheme_code"]
            if db.query(Scheme).filter_by(scheme_code=code).first():
                continue

            is_demo = bool(item.get("is_demo", False))
            closing_date = None
            if item.get("closing_date_offset_days") is not None:
                closing_date = today + timedelta(days=int(item["closing_date_offset_days"]))

            source = src_demo if is_demo else (src_tn if item.get("government_level") == "state" else src_myscheme)

            sch = Scheme(
                scheme_code=code,
                name=item["name"],
                name_ta=item.get("name_ta"),
                name_hi=item.get("name_hi"),
                short_description=item["short_description"],
                description=item["description"],
                government_level=item["government_level"],
                applicable_state=item.get("applicable_state", "All India"),
                applicable_districts=item.get("applicable_districts", []),
                ministry=item.get("ministry"),
                department=item.get("department"),
                target_beneficiaries=item.get("target_beneficiaries", []),
                benefit_type=item.get("benefit_type", "financial"),
                financial_benefit_summary=item.get("financial_benefit_summary"),
                non_financial_benefits=item.get("non_financial_benefits", []),
                eligibility_summary=item.get("eligibility_summary"),
                exclusions=item.get("exclusions", []),
                mutually_exclusive_with=item.get("mutually_exclusive_with", []),
                application_procedure=item.get("application_procedure", []),
                application_mode=item.get("application_mode", "online"),
                official_application_url=item.get("official_application_url"),
                official_reference_url=item.get("official_reference_url"),
                official_contact=item.get("official_contact"),
                faqs=item.get("faqs", []),
                effective_date=today - timedelta(days=90),
                closing_date=closing_date,
                status=item.get("status", "active"),
                verification_status=item.get("verification_status", "demo_synthetic" if is_demo else "reference_unverified"),
                is_demo=is_demo,
                last_verified_date=None if not is_demo else today,
                version_number=1,
                source_id=source.id,
                source_citations=[{
                    "title": source.name,
                    "url": item.get("official_application_url") or source.url,
                    "label": "Synthetic Demo Dataset" if is_demo else "Official Portal Reference — Verify Before Applying",
                }],
                tags=item.get("tags", []),
            )
            for slug in item.get("categories", []):
                if slug in cat_map:
                    sch.categories.append(cat_map[slug])
            db.add(sch)
            db.flush()

            # Benefits
            if item.get("financial_benefit_summary"):
                db.add(SchemeBenefit(
                    scheme_id=sch.id,
                    benefit_title="Primary Scheme Benefit",
                    benefit_type=item.get("benefit_type", "financial"),
                    description=item["financial_benefit_summary"],
                ))

            # Required documents
            for d in item.get("required_documents", []):
                db.add(RequiredDocument(
                    scheme_id=sch.id,
                    doc_type=d["doc_type"],
                    doc_name=d["doc_name"],
                    is_mandatory=d.get("is_mandatory", True),
                    issuing_authority=d.get("issuing_authority"),
                    notes=d.get("notes"),
                ))

            # Eligibility rule
            if item.get("rule_json") is not None:
                db.add(EligibilityRule(
                    scheme_id=sch.id,
                    rule_version=1,
                    rule_name=f"{code} v1 Recorded Rule",
                    rule_json=item["rule_json"],
                    exclusion_rule_json=item.get("exclusion_rule_json"),
                    effective_from=today - timedelta(days=90),
                    is_active=True,
                    source_clause=f"{code} — Section 1 (Recorded Rules)",
                    notes="Synthetic test rule" if is_demo else "Reference rule pending official gazette verification by admin.",
                ))

            # Version snapshot
            db.add(SchemeVersion(
                scheme_id=sch.id,
                version_number=1,
                snapshot_json={"name": sch.name, "status": sch.status, "eligibility_summary": sch.eligibility_summary},
                change_summary="Initial seed record",
                effective_date=sch.effective_date,
            ))

            # Index RAG GovernmentDocument + Chunks
            doc_text = (
                f"# {sch.name}\n"
                f"Scheme Code: {sch.scheme_code} | Level: {sch.government_level} | State: {sch.applicable_state}\n"
                f"Record Type: {'SYNTHETIC DEMO DATA' if is_demo else 'Official Reference (verify current norms on official portal)'}\n\n"
                f"# Overview\n{sch.description}\n\n"
                f"# Eligibility Summary\n{sch.eligibility_summary or 'See recorded JSON rules.'}\n\n"
                f"# Benefits\n{sch.financial_benefit_summary or sch.short_description}\n\n"
                f"# Required Documents\n" +
                ("\n".join(f"- {d['doc_name']} ({'Mandatory' if d.get('is_mandatory', True) else 'Optional'})" for d in item.get("required_documents", [])) or "None recorded.") +
                "\n\n# Application Steps\n" +
                ("\n".join(f"{i+1}. {step}" for i, step in enumerate(item.get("application_procedure", []))) or "Visit official portal.") +
                (f"\nOfficial Link: {sch.official_application_url}" if sch.official_application_url else "")
            )
            gov_doc = GovernmentDocument(
                scheme_id=sch.id,
                source_id=source.id,
                title=f"{sch.name} — Knowledge Record v1",
                doc_number=sch.scheme_code,
                jurisdiction=sch.applicable_state,
                version_tag="v1.0",
                effective_date=sch.effective_date,
                content_text=doc_text,
                content_hash=content_hash(doc_text),
                is_demo=is_demo,
                status="published",
            )
            db.add(gov_doc)
            db.flush()
            for ch in chunk_document(doc_text, default_heading=sch.name):
                db.add(DocumentChunk(
                    government_document_id=gov_doc.id,
                    scheme_id=sch.id,
                    chunk_index=ch["chunk_index"],
                    heading=ch["heading"],
                    page_number=ch["page_number"],
                    clause_ref=f"{sch.scheme_code} · {ch['clause_ref']}",
                    jurisdiction=sch.applicable_state,
                    effective_date=sch.effective_date,
                    content=ch["content"],
                ))
            created_schemes += 1

        # 4. Seeded Test Accounts (zero real PII)
        citizen = db.query(User).filter_by(email="citizen.demo@janmitra.org").first()
        if not citizen:
            citizen = User(
                email="citizen.demo@janmitra.org",
                hashed_password=hash_password("Citizen@123"),
                full_name="Ananya Kumar (Demo)",
                role="citizen",
                preferred_language="en",
                is_verified=True,
            )
            db.add(citizen)
            db.flush()
            profile = UserProfile(
                user_id=citizen.id,
                age=20,
                gender="female",
                state="Tamil Nadu",
                district="Chennai",
                residence_type="urban",
                occupation="student",
                education_level="undergraduate",
                academic_year=3,
                education_stream="engineering",
                annual_family_income=200000,
                employment_status="student",
                is_student=True,
                family_size=4,
                marital_status="single",
                owns_agricultural_land=False,
                owns_business=False,
                first_generation_graduate=True,
                owns_house=False,
                existing_benefits=[],
            )
            profile.profile_completion_pct = calculate_profile_completion(profile)
            db.add(profile)
            db.add(NotificationPreference(user_id=citizen.id))
            db.add(ConsentRecord(
                user_id=citizen.id,
                consent_type="profile_processing",
                granted=True,
                purpose_text="Consent to evaluate eligibility rules against voluntary profile fields.",
                granted_at=datetime.now(timezone.utc),
            ))

            # Household & synthetic family members
            hh = Household(
                owner_user_id=citizen.id,
                household_name="Kumar Demo Household",
                state="Tamil Nadu",
                district="Chennai",
                residence_type="urban",
                annual_household_income=200000,
                has_bpl_card=True,
                owns_house=False,
            )
            db.add(hh)
            db.flush()
            fam_members = [
                FamilyMember(
                    owner_user_id=citizen.id, full_name="Ananya Kumar", relationship_type="self",
                    age=20, gender="female", occupation="student", education_level="undergraduate",
                    is_student=True, annual_income=0, first_generation_graduate=True, consent_confirmed=True,
                ),
                FamilyMember(
                    owner_user_id=citizen.id, full_name="Murugan Kumar", relationship_type="father",
                    age=52, gender="male", occupation="daily_wage_worker", education_level="secondary",
                    is_student=False, annual_income=160000, consent_confirmed=True,
                ),
                FamilyMember(
                    owner_user_id=citizen.id, full_name="Lakshmi Kumar", relationship_type="mother",
                    age=47, gender="female", occupation="homemaker", is_student=False,
                    annual_income=40000, is_shg_member=True, consent_confirmed=True,
                ),
                FamilyMember(
                    owner_user_id=citizen.id, full_name="Subramani K.", relationship_type="grandparent",
                    age=71, gender="male", occupation="retired", is_student=False,
                    annual_income=0, consent_confirmed=True,
                ),
            ]
            for idx, fm in enumerate(fam_members):
                db.add(fm)
                db.flush()
                db.add(HouseholdMember(household_id=hh.id, family_member_id=fm.id, is_head=(idx == 1)))

            # Sample saved scheme, tracked application & notification
            demo_edu = db.query(Scheme).filter_by(scheme_code="DEMO_EDU_001").first()
            tn_fg = db.query(Scheme).filter_by(scheme_code="TN_FIRST_GRADUATE").first()
            if demo_edu:
                db.add(SavedScheme(user_id=citizen.id, scheme_id=demo_edu.id, notes="Matches my engineering profile"))
                db.add(Application(
                    user_id=citizen.id,
                    scheme_id=demo_edu.id,
                    status="collecting_documents",
                    is_self_reported=True,
                    deadline_date=demo_edu.closing_date,
                    checklist_json=[
                        {"item": "Income Certificate", "done": True},
                        {"item": "Bonafide Certificate", "done": False},
                        {"item": "First Graduate Certificate", "done": True},
                    ],
                    notes="Demo tracker entry — preparing college bonafide certificate.",
                ))
            if tn_fg:
                db.add(SavedScheme(user_id=citizen.id, scheme_id=tn_fg.id, notes="Verify via TN e-District"))
            db.add(Notification(
                user_id=citizen.id,
                category="deadline",
                title="Upcoming Deadline: First-Gen Engineering Merit Stipend",
                body="First-Gen Engineering Merit Stipend closes in 22 days. Review your required documents checklist.",
                link_url="/applications",
                priority="high",
            ))
            db.add(Notification(
                user_id=citizen.id,
                category="missing_document",
                title="Document Needed: Bonafide Certificate",
                body="Upload or confirm your College Bonafide Certificate to reach 100% readiness for your tracked scholarship.",
                link_url="/documents",
                priority="normal",
            ))

        admin = db.query(User).filter_by(email="admin.demo@janmitra.org").first()
        if not admin:
            admin = User(
                email="admin.demo@janmitra.org",
                hashed_password=hash_password("Admin@123"),
                full_name="JanMitra Admin (Demo)",
                role="admin",
                preferred_language="en",
                is_verified=True,
            )
            db.add(admin)
            db.flush()
            db.add(UserProfile(user_id=admin.id, state="Tamil Nadu", district="Chennai"))
            db.add(NotificationPreference(user_id=admin.id))

        # 5. Sample Pending Policy Update for Admin Review demo
        demo_edu = db.query(Scheme).filter_by(scheme_code="DEMO_EDU_001").first()
        if demo_edu and not db.query(PolicyUpdate).filter_by(scheme_id=demo_edu.id).first():
            db.add(PolicyUpdate(
                scheme_id=demo_edu.id,
                previous_version=1,
                proposed_version=2,
                source_document_title="[DEMO] Revised 2026 Stipend Notification",
                previous_text="Annual family income limit: INR 2,50,000\nEligible age band: 18 to 25 years\nIllustrative stipend: INR 15,000/year",
                proposed_text="Annual family income limit: INR 3,00,000\nEligible age band: 18 to 26 years\nIllustrative stipend: INR 18,000/year",
                diff_summary=[
                    {"type": "removed", "text": "Annual family income limit: INR 2,50,000"},
                    {"type": "added", "text": "Annual family income limit: INR 3,00,000"},
                    {"type": "removed", "text": "Eligible age band: 18 to 25 years"},
                    {"type": "added", "text": "Eligible age band: 18 to 26 years"},
                    {"type": "removed", "text": "Illustrative stipend: INR 15,000/year"},
                    {"type": "added", "text": "Illustrative stipend: INR 18,000/year"},
                ],
                proposed_changes_json={"financial_benefit_summary": "[DEMO] Illustrative ₹18,000/year stipend (updated v2)"},
                effective_date=today + timedelta(days=30),
                status="pending_review",
            ))

        # Sample feedback item
        if not db.query(Feedback).first():
            db.add(Feedback(
                user_id=citizen.id if citizen else None,
                scheme_id=demo_edu.id if demo_edu else None,
                feedback_type="general",
                subject="Helpful eligibility breakdown",
                description="Seeing exact pass/fail/unknown status for each condition made understanding scholarship criteria much clearer.",
                rating=5,
                status="open",
            ))

        db.commit()
        logger.info(f"Seed complete. Newly created schemes: {created_schemes}. Total schemes in DB: {db.query(Scheme).count()}.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
