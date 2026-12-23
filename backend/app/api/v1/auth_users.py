from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.models.entities import (
    ConsentRecord,
    FamilyMember,
    Household,
    HouseholdMember,
    NotificationPreference,
    User,
    UserProfile,
)
from app.schemas.schemas import (
    ConsentOut,
    ConsentUpdate,
    FamilyMemberIn,
    FamilyMemberOut,
    ForgotPasswordRequest,
    LanguagePreferenceUpdate,
    LoginRequest,
    ProfileBase,
    ProfileOut,
    RegisterRequest,
    TokenResponse,
    UserOut,
    UserUpdate,
)
from app.services.scheme_loader import (
    calculate_profile_completion,
    load_schemes_for_evaluation,
    log_audit,
)
from app.recommendations.engine import recommend_schemes

router = APIRouter()


# ------------------------------------------------------------------
# Auth
# ------------------------------------------------------------------
@router.post("/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED, tags=["Auth"])
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    if not payload.consent_accepted:
        raise HTTPException(status_code=400, detail="Please accept the privacy notice to create an account.")

    user = User(
        email=email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role="citizen",
        preferred_language=payload.preferred_language,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    db.flush()
    db.add(UserProfile(user_id=user.id, profile_completion_pct=0))
    db.add(NotificationPreference(user_id=user.id))
    db.add(ConsentRecord(
        user_id=user.id,
        consent_type="profile_processing",
        granted=True,
        purpose_text="Consent to store voluntary profile attributes for scheme eligibility checks.",
        granted_at=datetime.now(timezone.utc),
    ))
    log_audit(db, action="user.register", entity_type="user", entity_id=user.id, actor_user_id=user.id, actor_role="citizen")
    db.commit()
    db.refresh(user)

    return TokenResponse(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
        user=UserOut.model_validate(user),
    )


@router.post("/auth/login", response_model=TokenResponse, tags=["Auth"])
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated.")
    user.last_login_at = datetime.now(timezone.utc)
    log_audit(db, action="user.login", entity_type="user", entity_id=user.id, actor_user_id=user.id, actor_role=user.role)
    db.commit()
    db.refresh(user)
    return TokenResponse(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id, user.role),
        user=UserOut.model_validate(user),
    )


@router.post("/auth/forgot-password", tags=["Auth"])
def forgot_password(payload: ForgotPasswordRequest):
    # Safe non-enumerating response; SMTP reset delivery requires configured SMTP credentials.
    return {
        "message": (
            "If an account exists for that email address, password reset instructions will be sent. "
            "If SMTP is not yet configured in your environment, please contact your platform administrator."
        ),
        "smtp_configured": False,
    }


@router.get("/auth/me", response_model=UserOut, tags=["Auth"])
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


# ------------------------------------------------------------------
# Users, Preferences, Consents & Account Deletion
# ------------------------------------------------------------------
@router.patch("/users/me", response_model=UserOut, tags=["Users"])
def update_me(payload: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.preferred_language is not None:
        current_user.preferred_language = payload.preferred_language
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)


@router.patch("/users/me/language", response_model=UserOut, tags=["Users"])
def update_language(payload: LanguagePreferenceUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    current_user.preferred_language = payload.preferred_language
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)


@router.get("/users/me/consents", response_model=list[ConsentOut], tags=["Privacy"])
def list_consents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    records = db.query(ConsentRecord).filter(ConsentRecord.user_id == current_user.id).all()
    return [ConsentOut.model_validate(r) for r in records]


@router.put("/users/me/consents", response_model=ConsentOut, tags=["Privacy"])
def upsert_consent(payload: ConsentUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = (
        db.query(ConsentRecord)
        .filter(ConsentRecord.user_id == current_user.id, ConsentRecord.consent_type == payload.consent_type)
        .first()
    )
    now = datetime.now(timezone.utc)
    if not rec:
        rec = ConsentRecord(
            user_id=current_user.id,
            consent_type=payload.consent_type,
            granted=payload.granted,
            purpose_text=payload.purpose_text,
            granted_at=now if payload.granted else None,
            revoked_at=None if payload.granted else now,
        )
        db.add(rec)
    else:
        rec.granted = payload.granted
        rec.purpose_text = payload.purpose_text
        if payload.granted:
            rec.granted_at = now
            rec.revoked_at = None
        else:
            rec.revoked_at = now
    log_audit(db, action="consent.update", entity_type="consent", entity_id=payload.consent_type, actor_user_id=current_user.id, actor_role=current_user.role, details={"granted": payload.granted})
    db.commit()
    db.refresh(rec)
    return ConsentOut.model_validate(rec)


@router.get("/users/me/export", tags=["Privacy"])
def export_my_data(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter_by(user_id=current_user.id).first()
    family = db.query(FamilyMember).filter_by(owner_user_id=current_user.id).all()
    consents = db.query(ConsentRecord).filter_by(user_id=current_user.id).all()
    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "user": UserOut.model_validate(current_user).model_dump(mode="json"),
        "profile": ProfileOut.model_validate(profile).model_dump(mode="json") if profile else None,
        "family_members": [FamilyMemberOut.model_validate(f).model_dump(mode="json") for f in family],
        "consents": [ConsentOut.model_validate(c).model_dump(mode="json") for c in consents],
    }


@router.delete("/users/me", tags=["Privacy"])
def delete_my_account(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    uid = current_user.id
    log_audit(db, action="user.delete_account", entity_type="user", entity_id=uid, actor_user_id=uid, actor_role=current_user.role)
    db.delete(current_user)
    db.commit()
    return {"deleted": True, "message": "Your account and personal data have been permanently deleted."}


# ------------------------------------------------------------------
# Profiles
# ------------------------------------------------------------------
@router.get("/profiles/me", response_model=ProfileOut, tags=["Profiles"])
def get_my_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter_by(user_id=current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return ProfileOut.model_validate(profile)


@router.put("/profiles/me", response_model=ProfileOut, tags=["Profiles"])
def update_my_profile(payload: ProfileBase, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter_by(user_id=current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(profile, k, v)
    profile.profile_completion_pct = calculate_profile_completion(profile)
    log_audit(db, action="profile.update", entity_type="user_profile", entity_id=profile.id, actor_user_id=current_user.id, actor_role=current_user.role)
    db.commit()
    db.refresh(profile)
    return ProfileOut.model_validate(profile)


# ------------------------------------------------------------------
# Families & Household Intelligence
# ------------------------------------------------------------------
@router.get("/families/members", response_model=list[FamilyMemberOut], tags=["Family"])
def list_family_members(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    members = db.query(FamilyMember).filter_by(owner_user_id=current_user.id).all()
    return [FamilyMemberOut.model_validate(m) for m in members]


@router.post("/families/members", response_model=FamilyMemberOut, status_code=201, tags=["Family"])
def add_family_member(payload: FamilyMemberIn, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not payload.consent_confirmed:
        raise HTTPException(status_code=400, detail="Please confirm you have authorization/consent to add this family member.")
    member = FamilyMember(owner_user_id=current_user.id, **payload.model_dump())
    db.add(member)
    db.flush()
    hh = db.query(Household).filter_by(owner_user_id=current_user.id).first()
    if not hh:
        profile = db.query(UserProfile).filter_by(user_id=current_user.id).first()
        hh = Household(
            owner_user_id=current_user.id,
            household_name="My Household",
            state=profile.state if profile else "Tamil Nadu",
            district=profile.district if profile else None,
            residence_type=profile.residence_type if profile else None,
            annual_household_income=profile.annual_family_income if profile else None,
        )
        db.add(hh)
        db.flush()
    db.add(HouseholdMember(household_id=hh.id, family_member_id=member.id, is_head=False))
    db.commit()
    db.refresh(member)
    return FamilyMemberOut.model_validate(member)


@router.delete("/families/members/{member_id}", tags=["Family"])
def delete_family_member(member_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    member = db.query(FamilyMember).filter_by(id=member_id, owner_user_id=current_user.id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Family member not found.")
    db.delete(member)
    db.commit()
    return {"deleted": True}


@router.get("/families/welfare-summary", tags=["Family"])
def family_welfare_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Evaluate every family member + household-level overlaps, duplicates, and shared docs."""
    profile = db.query(UserProfile).filter_by(user_id=current_user.id).first()
    hh = db.query(Household).filter_by(owner_user_id=current_user.id).first()
    members = db.query(FamilyMember).filter_by(owner_user_id=current_user.id).all()
    schemes_data = load_schemes_for_evaluation(db, include_expired=False)

    hh_income = (hh.annual_household_income if hh and hh.annual_household_income is not None else (profile.annual_family_income if profile else None))
    hh_state = (hh.state if hh and hh.state else (profile.state if profile else "Tamil Nadu"))
    hh_res = (hh.residence_type if hh and hh.residence_type else (profile.residence_type if profile else None))
    hh_bpl = hh.has_bpl_card if hh else None
    hh_house = hh.owns_house if hh else None

    member_reports: list[dict[str, Any]] = []
    scheme_to_members: dict[str, list[str]] = {}
    common_docs: dict[str, int] = {}
    scheme_lookup = {s["scheme_code"]: s for s in schemes_data}

    for m in members:
        m_profile = {
            "age": m.age,
            "gender": m.gender,
            "state": hh_state,
            "residence_type": hh_res,
            "occupation": m.occupation,
            "education_level": m.education_level,
            "is_student": m.is_student,
            "employment_status": m.employment_status,
            "annual_family_income": hh_income if hh_income is not None else m.annual_income,
            "annual_income": m.annual_income,
            "first_generation_graduate": m.first_generation_graduate,
            "owns_agricultural_land": m.owns_agricultural_land,
            "owns_business": m.owns_business,
            "is_shg_member": m.is_shg_member,
            "social_category": m.social_category,
            "has_disability": m.has_disability,
            "disability_percentage": m.disability_percentage,
            "has_bpl_card": hh_bpl,
            "owns_house": hh_house,
        }
        rec = recommend_schemes(profile=m_profile, schemes_data=schemes_data, language=current_user.preferred_language)
        matched = rec["meets_recorded_criteria"]
        needs = rec["additional_information_required"][:4]
        for s in matched:
            scheme_to_members.setdefault(s["scheme_code"], []).append(m.full_name)
            sch_obj = scheme_lookup.get(s["scheme_code"], {})
            for d in sch_obj.get("required_documents", []):
                if d.get("is_mandatory", True):
                    common_docs[d["doc_name"]] = common_docs.get(d["doc_name"], 0) + 1
        member_reports.append({
            "member": FamilyMemberOut.model_validate(m).model_dump(mode="json"),
            "meets_count": len(matched),
            "needs_info_count": len(rec["additional_information_required"]),
            "top_matches": matched[:5],
            "needs_info": needs,
            "adaptive_questions": rec["adaptive_questions"][:2],
        })

    # Detect shared/duplicate scheme matches & mutually exclusive warnings
    shared_opportunities = [
        {"scheme_code": code, "scheme_name": scheme_lookup[code]["name"], "matched_members": names}
        for code, names in scheme_to_members.items()
        if len(names) > 1 and code in scheme_lookup
    ]
    mutual_warnings = []
    seen_pairs = set()
    for code in scheme_to_members:
        sch = scheme_lookup.get(code, {})
        for other in sch.get("mutually_exclusive_with", []):
            if other in scheme_to_members:
                pair = tuple(sorted([code, other]))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    mutual_warnings.append({
                        "scheme_a": code,
                        "scheme_b": other,
                        "note": "Recorded as mutually exclusive — confirm with the department before assuming combined benefits.",
                    })

    prioritized_docs = [
        {"doc_name": name, "needed_for_count": cnt}
        for name, cnt in sorted(common_docs.items(), key=lambda x: x[1], reverse=True)
    ]

    return {
        "household": {
            "name": hh.household_name if hh else "My Household",
            "state": hh_state,
            "residence_type": hh_res,
            "annual_household_income": hh_income,
            "has_bpl_card": hh_bpl,
            "owns_house": hh_house,
            "member_count": len(members),
        },
        "members": member_reports,
        "shared_opportunities": shared_opportunities,
        "mutually_exclusive_warnings": mutual_warnings,
        "common_documents": prioritized_docs[:8],
        "disclaimer": "Household results are based on recorded rules and are not guaranteed combined financial assistance.",
    }
