from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any, Optional

from sqlalchemy.orm import Session, joinedload

from app.models.entities import (
    AuditLog,
    DocumentChunk,
    EligibilityRule,
    GovernmentDocument,
    Notification,
    Scheme,
    UserProfile,
)


def calculate_profile_completion(profile: UserProfile) -> int:
    fields = [
        profile.age or profile.date_of_birth,
        profile.gender,
        profile.state,
        profile.district,
        profile.residence_type,
        profile.occupation,
        profile.education_level,
        profile.annual_family_income is not None,
        profile.employment_status,
        profile.is_student is not None,
        profile.family_size,
    ]
    filled = sum(1 for f in fields if f not in (None, "", False) or f is True)
    # Fix boolean False counting as filled:
    filled = 0
    for val in [
        profile.age if profile.age is not None else profile.date_of_birth,
        profile.gender,
        profile.state,
        profile.district,
        profile.residence_type,
        profile.occupation,
        profile.education_level,
        profile.annual_family_income,
        profile.employment_status,
        profile.is_student,
        profile.family_size,
    ]:
        if val is not None and val != "":
            filled += 1
    return int(round((filled / 11) * 100))


def profile_model_to_dict(profile: Optional[UserProfile]) -> dict[str, Any]:
    if not profile:
        return {}
    data: dict[str, Any] = {
        "date_of_birth": profile.date_of_birth.isoformat() if profile.date_of_birth else None,
        "age": profile.age,
        "gender": profile.gender,
        "state": profile.state,
        "district": profile.district,
        "residence_type": profile.residence_type,
        "occupation": profile.occupation,
        "education_level": profile.education_level,
        "academic_year": profile.academic_year,
        "education_stream": profile.education_stream,
        "annual_family_income": profile.annual_family_income,
        "annual_household_income": profile.annual_family_income,
        "employment_status": profile.employment_status,
        "is_student": profile.is_student,
        "family_size": profile.family_size,
        "marital_status": profile.marital_status,
        "owns_agricultural_land": profile.owns_agricultural_land,
        "land_area_acres": profile.land_area_acres,
        "owns_business": profile.owns_business,
        "is_shg_member": profile.is_shg_member,
        "first_generation_graduate": profile.first_generation_graduate,
        "owns_house": profile.owns_house,
        "has_bpl_card": profile.has_bpl_card,
        "existing_benefits": list(profile.existing_benefits or []),
        "social_category": profile.social_category,
        "has_disability": profile.has_disability,
        "disability_percentage": profile.disability_percentage,
    }
    if isinstance(profile.extra_attributes, dict):
        for k, v in profile.extra_attributes.items():
            data.setdefault(k, v)
    return data


def load_schemes_for_evaluation(
    db: Session,
    *,
    scheme_ids: Optional[list[str]] = None,
    include_expired: bool = True,
) -> list[dict[str, Any]]:
    query = (
        db.query(Scheme)
        .options(
            joinedload(Scheme.rules),
            joinedload(Scheme.required_documents),
            joinedload(Scheme.categories),
        )
    )
    if scheme_ids:
        query = query.filter(Scheme.id.in_(scheme_ids))
    if not include_expired:
        query = query.filter(Scheme.status == "active")
    schemes = query.all()

    result: list[dict[str, Any]] = []
    for s in schemes:
        active_rules = [r for r in s.rules if r.is_active]
        active_rules.sort(key=lambda r: r.rule_version, reverse=True)
        rule = active_rules[0] if active_rules else None
        result.append({
            "id": s.id,
            "scheme_code": s.scheme_code,
            "name": s.name,
            "name_ta": s.name_ta,
            "name_hi": s.name_hi,
            "short_description": s.short_description,
            "description": s.description,
            "government_level": s.government_level,
            "applicable_state": s.applicable_state,
            "benefit_type": s.benefit_type,
            "financial_benefit_summary": s.financial_benefit_summary,
            "target_beneficiaries": s.target_beneficiaries or [],
            "tags": s.tags or [],
            "mutually_exclusive_with": s.mutually_exclusive_with or [],
            "closing_date": s.closing_date,
            "status": s.status,
            "is_demo": s.is_demo,
            "verification_status": s.verification_status,
            "official_application_url": s.official_application_url,
            "rule_id": rule.id if rule else None,
            "rule_version": rule.rule_version if rule else 1,
            "rule_json": rule.rule_json if rule else None,
            "exclusion_rule_json": rule.exclusion_rule_json if rule else None,
            "effective_from": rule.effective_from if rule else None,
            "effective_to": rule.effective_to if rule else None,
            "source_clause": rule.source_clause if rule else None,
            "required_documents": [
                {"doc_type": d.doc_type, "doc_name": d.doc_name, "is_mandatory": d.is_mandatory}
                for d in s.required_documents
            ],
            "categories": [c.slug for c in s.categories],
        })
    return result


def load_rag_chunks(db: Session) -> list[dict[str, Any]]:
    rows = (
        db.query(DocumentChunk, GovernmentDocument, Scheme)
        .join(GovernmentDocument, DocumentChunk.government_document_id == GovernmentDocument.id)
        .outerjoin(Scheme, DocumentChunk.scheme_id == Scheme.id)
        .filter(GovernmentDocument.status == "published")
        .all()
    )
    chunks: list[dict[str, Any]] = []
    for ch, doc, sch in rows:
        chunks.append({
            "chunk_id": ch.id,
            "document_id": doc.id,
            "title": doc.title,
            "heading": ch.heading,
            "clause_ref": ch.clause_ref,
            "page_number": ch.page_number,
            "jurisdiction": ch.jurisdiction,
            "effective_date": ch.effective_date,
            "content": ch.content,
            "scheme_id": sch.id if sch else None,
            "scheme_code": sch.scheme_code if sch else None,
            "is_demo": doc.is_demo,
        })
    return chunks


def log_audit(
    db: Session,
    *,
    action: str,
    entity_type: str,
    entity_id: Optional[str] = None,
    actor_user_id: Optional[str] = None,
    actor_role: Optional[str] = None,
    details: Optional[dict[str, Any]] = None,
    ip_address: Optional[str] = None,
) -> None:
    entry = AuditLog(
        actor_user_id=actor_user_id,
        actor_role=actor_role,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details_json=details or {},
        ip_address=ip_address,
    )
    db.add(entry)


def create_notification(
    db: Session,
    *,
    user_id: str,
    title: str,
    body: str,
    category: str = "general",
    link_url: Optional[str] = None,
    priority: str = "normal",
) -> Notification:
    n = Notification(
        user_id=user_id,
        category=category,
        title=title,
        body=body,
        link_url=link_url,
        priority=priority,
        is_read=False,
    )
    db.add(n)
    return n


def compute_simple_diff(old_text: str, new_text: str) -> list[dict[str, str]]:
    """Compute line-level textual diff for policy update review."""
    old_lines = [l.strip() for l in (old_text or "").splitlines() if l.strip()]
    new_lines = [l.strip() for l in (new_text or "").splitlines() if l.strip()]
    old_set = set(old_lines)
    new_set = set(new_lines)
    diffs: list[dict[str, str]] = []
    for line in old_lines:
        if line not in new_set:
            diffs.append({"type": "removed", "text": line})
    for line in new_lines:
        if line not in old_set:
            diffs.append({"type": "added", "text": line})
    return diffs
