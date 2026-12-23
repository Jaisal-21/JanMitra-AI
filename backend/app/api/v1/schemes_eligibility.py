from __future__ import annotations

from datetime import date
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user
from app.eligibility.engine import (
    ADDITIONAL_INFORMATION_REQUIRED,
    DOES_NOT_MEET_RECORDED_CRITERIA,
    MANUAL_REVIEW_REQUIRED,
    MEETS_RECORDED_CRITERIA,
    evaluate_scheme_eligibility,
)
from app.models.entities import (
    EligibilityAssessment,
    EligibilityResult,
    FamilyMember,
    SavedScheme,
    Scheme,
    SchemeCategory,
    User,
    UserDocument,
    UserProfile,
)
from app.recommendations.engine import recommend_schemes
from app.schemas.schemas import (
    CategoryOut,
    EligibilityCheckRequest,
    SchemeDetailOut,
    SchemeSummaryOut,
)
from app.services.scheme_loader import load_schemes_for_evaluation, profile_model_to_dict

router = APIRouter()


@router.get("/schemes/categories", response_model=list[CategoryOut], tags=["Schemes"])
def list_categories(db: Session = Depends(get_db)):
    cats = db.query(SchemeCategory).order_by(SchemeCategory.name).all()
    return [CategoryOut.model_validate(c) for c in cats]


@router.get("/schemes/states", tags=["Schemes"])
def list_states(db: Session = Depends(get_db)):
    """Return distinct states that have schemes in the database plus level counts."""
    from sqlalchemy import func
    rows = (
        db.query(Scheme.applicable_state, func.count(Scheme.id))
        .filter(Scheme.applicable_state != "All India")
        .group_by(Scheme.applicable_state)
        .order_by(Scheme.applicable_state.asc())
        .all()
    )
    total = db.query(func.count(Scheme.id)).scalar() or 0
    central_count = db.query(func.count(Scheme.id)).filter(Scheme.government_level == "central").scalar() or 0
    state_count = db.query(func.count(Scheme.id)).filter(Scheme.government_level == "state").scalar() or 0
    return {
        "states": [{"state": st, "count": cnt} for st, cnt in rows],
        "counts": {"all": total, "state": state_count, "central": central_count},
    }


@router.get("/schemes/search", tags=["Schemes"])
@router.get("/schemes/", tags=["Schemes"])
def search_schemes(
    q: Optional[str] = Query(None, description="Keyword or natural language query"),
    state: Optional[str] = Query(None),
    level: Optional[str] = Query(None, pattern="^(central|state)$"),
    category: Optional[str] = Query(None),
    benefit_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    include_demo: bool = Query(True),
    only_demo: bool = Query(False),
    sort: str = Query("relevance", pattern="^(relevance|recent|deadline|alpha)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Scheme).options(joinedload(Scheme.categories))
    if not include_demo:
        query = query.filter(Scheme.is_demo == False)  # noqa: E712
    if only_demo:
        query = query.filter(Scheme.is_demo == True)  # noqa: E712
    if level:
        query = query.filter(Scheme.government_level == level)
    if state and state.lower() != "all":
        if level == "state":
            query = query.filter(Scheme.applicable_state == state)
        else:
            query = query.filter(or_(Scheme.applicable_state == state, Scheme.applicable_state == "All India"))
    if benefit_type and benefit_type.lower() != "all":
        query = query.filter(Scheme.benefit_type == benefit_type)
    if status and status.lower() != "all":
        query = query.filter(Scheme.status == status)
    if category and category.lower() != "all":
        query = query.join(Scheme.categories).filter(SchemeCategory.slug == category)

    if q and q.strip():
        terms = [t.strip() for t in q.strip().split() if len(t.strip()) >= 2]
        for term in terms[:5]:
            like = f"%{term}%"
            query = query.filter(
                or_(
                    Scheme.name.ilike(like),
                    Scheme.short_description.ilike(like),
                    Scheme.description.ilike(like),
                    Scheme.scheme_code.ilike(like),
                    Scheme.ministry.ilike(like),
                    Scheme.department.ilike(like),
                    Scheme.applicable_state.ilike(like),
                )
            )

    if sort == "alpha":
        query = query.order_by(Scheme.name.asc())
    elif sort == "deadline":
        query = query.order_by(Scheme.closing_date.is_(None), Scheme.closing_date.asc())
    elif sort == "recent":
        query = query.order_by(Scheme.updated_at.desc())
    else:
        query = query.order_by(Scheme.is_demo.asc(), Scheme.status.asc(), Scheme.name.asc())

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, (total + page_size - 1) // page_size),
        "items": [SchemeSummaryOut.model_validate(s).model_dump(mode="json") for s in items],
    }


@router.get("/schemes/saved", tags=["Schemes"])
def list_saved_schemes(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    saved = (
        db.query(SavedScheme)
        .options(joinedload(SavedScheme.scheme).joinedload(Scheme.categories))
        .filter(SavedScheme.user_id == current_user.id)
        .order_by(SavedScheme.created_at.desc())
        .all()
    )
    return [
        {
            "id": s.id,
            "scheme_id": s.scheme_id,
            "notes": s.notes,
            "saved_at": s.created_at.isoformat(),
            "scheme": SchemeSummaryOut.model_validate(s.scheme).model_dump(mode="json"),
        }
        for s in saved
    ]


@router.post("/schemes/{scheme_id}/save", tags=["Schemes"])
def save_scheme(scheme_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sch = db.query(Scheme).filter_by(id=scheme_id).first()
    if not sch:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    existing = db.query(SavedScheme).filter_by(user_id=current_user.id, scheme_id=scheme_id).first()
    if existing:
        return {"saved": True, "id": existing.id, "message": "Scheme already saved."}
    s = SavedScheme(user_id=current_user.id, scheme_id=scheme_id)
    db.add(s)
    db.commit()
    db.refresh(s)
    return {"saved": True, "id": s.id}


@router.delete("/schemes/{scheme_id}/save", tags=["Schemes"])
def unsave_scheme(scheme_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(SavedScheme).filter_by(user_id=current_user.id, scheme_id=scheme_id).first()
    if existing:
        db.delete(existing)
        db.commit()
    return {"saved": False}


@router.get("/schemes/{identifier}", response_model=SchemeDetailOut, tags=["Schemes"])
def get_scheme_detail(identifier: str, db: Session = Depends(get_db)):
    sch = (
        db.query(Scheme)
        .options(
            joinedload(Scheme.categories),
            joinedload(Scheme.benefits),
            joinedload(Scheme.required_documents),
            joinedload(Scheme.rules),
        )
        .filter(or_(Scheme.id == identifier, Scheme.scheme_code == identifier))
        .first()
    )
    if not sch:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    active_rules = sorted([r for r in sch.rules if r.is_active], key=lambda r: r.rule_version, reverse=True)
    rule_out = None
    if active_rules:
        r = active_rules[0]
        rule_out = {
            "id": r.id,
            "rule_name": r.rule_name,
            "rule_version": r.rule_version,
            "rule_json": r.rule_json,
            "exclusion_rule_json": r.exclusion_rule_json,
            "source_clause": r.source_clause,
            "effective_from": r.effective_from.isoformat() if r.effective_from else None,
        }
    base = SchemeDetailOut.model_validate(sch)
    base.active_rule = rule_out
    return base


# ------------------------------------------------------------------
# Eligibility Engine Endpoints
# ------------------------------------------------------------------
@router.post("/eligibility/check", tags=["Eligibility"])
def check_eligibility(
    payload: EligibilityCheckRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    merged_profile: dict[str, Any] = {}
    if current_user and payload.use_saved_profile:
        prof = db.query(UserProfile).filter_by(user_id=current_user.id).first()
        merged_profile.update(profile_model_to_dict(prof))
    if current_user and payload.family_member_id:
        fm = db.query(FamilyMember).filter_by(id=payload.family_member_id, owner_user_id=current_user.id).first()
        if fm:
            merged_profile.update({
                "age": fm.age, "gender": fm.gender, "occupation": fm.occupation,
                "education_level": fm.education_level, "is_student": fm.is_student,
                "employment_status": fm.employment_status, "annual_income": fm.annual_income,
                "first_generation_graduate": fm.first_generation_graduate,
                "owns_agricultural_land": fm.owns_agricultural_land, "owns_business": fm.owns_business,
                "is_shg_member": fm.is_shg_member, "social_category": fm.social_category,
                "has_disability": fm.has_disability, "disability_percentage": fm.disability_percentage,
            })
    # Explicit request values override saved profile values
    for k, v in (payload.profile or {}).items():
        if v is not None and v != "":
            merged_profile[k] = v

    schemes_data = load_schemes_for_evaluation(db, scheme_ids=payload.scheme_ids, include_expired=True)
    ref_date = payload.reference_date or date.today()
    outcomes_count = {
        MEETS_RECORDED_CRITERIA: 0,
        DOES_NOT_MEET_RECORDED_CRITERIA: 0,
        ADDITIONAL_INFORMATION_REQUIRED: 0,
        MANUAL_REVIEW_REQUIRED: 0,
    }
    detailed_results = []

    for s in schemes_data:
        res = evaluate_scheme_eligibility(
            scheme_code=s["scheme_code"],
            rule_json=s["rule_json"],
            rule_version=s["rule_version"],
            exclusion_rule_json=s["exclusion_rule_json"],
            mutually_exclusive_with=s["mutually_exclusive_with"],
            scheme_status=s["status"],
            closing_date=s["closing_date"],
            effective_from=s["effective_from"],
            effective_to=s["effective_to"],
            reference_date=ref_date,
            profile=merged_profile,
            source_clause=s["source_clause"],
        )
        outcomes_count[res.outcome] += 1
        detailed_results.append({
            "scheme_id": s["id"],
            "scheme_name": s["name"],
            "government_level": s["government_level"],
            "applicable_state": s["applicable_state"],
            "financial_benefit_summary": s["financial_benefit_summary"],
            "official_application_url": s["official_application_url"],
            "is_demo": s["is_demo"],
            "verification_status": s["verification_status"],
            **res.to_dict(),
        })

    # Order: MEETS -> NEEDS_INFO -> MANUAL_REVIEW -> DOES_NOT_MEET
    order = {
        MEETS_RECORDED_CRITERIA: 0,
        ADDITIONAL_INFORMATION_REQUIRED: 1,
        MANUAL_REVIEW_REQUIRED: 2,
        DOES_NOT_MEET_RECORDED_CRITERIA: 3,
    }
    detailed_results.sort(key=lambda r: (order.get(r["outcome"], 9), r["scheme_name"]))

    assessment_id = None
    # Persist ONLY for authenticated users (guests avoid permanent personal info storage!)
    if current_user and payload.save_assessment:
        asm = EligibilityAssessment(
            user_id=current_user.id,
            family_member_id=payload.family_member_id,
            input_profile_snapshot=merged_profile,
            assessment_mode="citizen",
            total_schemes_evaluated=len(schemes_data),
            meets_criteria_count=outcomes_count[MEETS_RECORDED_CRITERIA],
            additional_info_count=outcomes_count[ADDITIONAL_INFORMATION_REQUIRED],
            does_not_meet_count=outcomes_count[DOES_NOT_MEET_RECORDED_CRITERIA],
            manual_review_count=outcomes_count[MANUAL_REVIEW_REQUIRED],
        )
        db.add(asm)
        db.flush()
        assessment_id = asm.id
        for r in detailed_results[:60]:
            db.add(EligibilityResult(
                assessment_id=asm.id,
                scheme_id=r["scheme_id"],
                rule_version=r["rule_version"],
                outcome=r["outcome"],
                condition_breakdown=r["condition_breakdown"],
                missing_fields=r["missing_fields"],
                explanation=r["explanation"],
                next_action=r["next_action"],
            ))
        db.commit()

    return {
        "assessment_id": assessment_id,
        "persisted": assessment_id is not None,
        "reference_date": ref_date.isoformat(),
        "summary": {
            "total_evaluated": len(schemes_data),
            "meets_recorded_criteria": outcomes_count[MEETS_RECORDED_CRITERIA],
            "additional_information_required": outcomes_count[ADDITIONAL_INFORMATION_REQUIRED],
            "manual_review_required": outcomes_count[MANUAL_REVIEW_REQUIRED],
            "does_not_meet_recorded_criteria": outcomes_count[DOES_NOT_MEET_RECORDED_CRITERIA],
        },
        "results": detailed_results,
        "disclaimer": "Deterministic rule-based assessment. Not guaranteed government approval.",
    }


@router.get("/eligibility/history", tags=["Eligibility"])
def eligibility_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(EligibilityAssessment)
        .filter_by(user_id=current_user.id)
        .order_by(EligibilityAssessment.created_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": a.id,
            "created_at": a.created_at.isoformat(),
            "total_schemes_evaluated": a.total_schemes_evaluated,
            "meets_criteria_count": a.meets_criteria_count,
            "additional_info_count": a.additional_info_count,
            "does_not_meet_count": a.does_not_meet_count,
            "manual_review_count": a.manual_review_count,
        }
        for a in items
    ]


# ------------------------------------------------------------------
# Personalized Recommendations
# ------------------------------------------------------------------
@router.get("/recommendations/", tags=["Recommendations"])
def get_recommendations(
    language: Optional[str] = Query(None),
    include_demo: bool = Query(True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter_by(user_id=current_user.id).first()
    prof_dict = profile_model_to_dict(profile)
    docs = db.query(UserDocument).filter_by(user_id=current_user.id).all()
    doc_types = {d.doc_type for d in docs if d.readiness_status == "available"}
    schemes_data = load_schemes_for_evaluation(db, include_expired=False)
    if not include_demo:
        schemes_data = [s for s in schemes_data if not s["is_demo"]]
    return recommend_schemes(
        profile=prof_dict,
        schemes_data=schemes_data,
        user_doc_types=doc_types,
        language=language or current_user.preferred_language or "en",
    )
