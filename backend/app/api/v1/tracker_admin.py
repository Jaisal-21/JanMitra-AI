from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user, require_admin
from app.models.entities import (
    Application,
    ApplicationStatusHistory,
    AuditLog,
    Conversation,
    EligibilityAssessment,
    EligibilityRule,
    Feedback,
    GovernmentDocument,
    Message,
    Notification,
    NotificationPreference,
    PolicyUpdate,
    RequiredDocument,
    Scheme,
    SchemeCategory,
    SchemeVersion,
    User,
    UserDocument,
    UserProfile,
)
from app.rag.pipeline import chunk_document, content_hash
from app.schemas.schemas import (
    ApplicationIn,
    ApplicationUpdate,
    FeedbackIn,
    NotificationPreferenceIn,
    PolicyReviewIn,
    PolicyUpdateIn,
    SchemeCreateIn,
    SchemeRuleIn,
)
from app.services.scheme_loader import compute_simple_diff, create_notification, log_audit

router = APIRouter()

VALID_APP_STATUSES = [
    "interested", "checking_eligibility", "collecting_documents",
    "ready_to_apply", "applied", "under_review", "approved", "rejected", "closed",
]


# ------------------------------------------------------------------
# Health
# ------------------------------------------------------------------
@router.get("/health", tags=["System"])
def health_check(db: Session = Depends(get_db)):
    scheme_count = db.query(func.count(Scheme.id)).scalar() or 0
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "demo_mode": settings.DEMO_MODE,
        "llm_provider": settings.LLM_PROVIDER,
        "database_dialect": db.bind.dialect.name if db.bind else "unknown",
        "schemes_loaded": scheme_count,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ------------------------------------------------------------------
# Dashboard Summary (100% computed from actual DB records)
# ------------------------------------------------------------------
@router.get("/dashboard/summary", tags=["Dashboard"])
def citizen_dashboard_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter_by(user_id=current_user.id).first()
    from app.models.entities import SavedScheme
    saved_count = db.query(func.count(SavedScheme.id)).filter_by(user_id=current_user.id).scalar() or 0
    apps = db.query(Application).options(joinedload(Application.scheme)).filter_by(user_id=current_user.id).all()
    unread_notif = db.query(func.count(Notification.id)).filter_by(user_id=current_user.id, is_read=False).scalar() or 0
    convs = db.query(Conversation).filter_by(user_id=current_user.id).order_by(Conversation.updated_at.desc()).limit(4).all()
    latest_asm = db.query(EligibilityAssessment).filter_by(user_id=current_user.id).order_by(EligibilityAssessment.created_at.desc()).first()
    docs = db.query(UserDocument).filter_by(user_id=current_user.id).all()
    upcoming = (
        db.query(Scheme)
        .filter(Scheme.status == "active", Scheme.closing_date != None, Scheme.closing_date >= date.today())  # noqa: E711
        .order_by(Scheme.closing_date.asc())
        .limit(5)
        .all()
    )
    from app.models.entities import FamilyMember
    family_count = db.query(func.count(FamilyMember.id)).filter_by(owner_user_id=current_user.id).scalar() or 0

    return {
        "user": {"id": current_user.id, "full_name": current_user.full_name, "role": current_user.role, "preferred_language": current_user.preferred_language},
        "profile_completion_pct": profile.profile_completion_pct if profile else 0,
        "meets_criteria_count": latest_asm.meets_criteria_count if latest_asm else 0,
        "additional_info_count": latest_asm.additional_info_count if latest_asm else 0,
        "saved_schemes_count": saved_count,
        "applications_count": len(apps),
        "unread_notifications_count": unread_notif,
        "uploaded_documents_count": len(docs),
        "family_members_count": family_count,
        "upcoming_deadlines": [
            {
                "id": s.id, "scheme_code": s.scheme_code, "name": s.name,
                "closing_date": s.closing_date.isoformat() if s.closing_date else None,
                "days_left": (s.closing_date - date.today()).days if s.closing_date else None,
                "is_demo": s.is_demo,
            }
            for s in upcoming
        ],
        "recent_applications": [
            {
                "id": a.id, "scheme_name": a.scheme.name if a.scheme else "",
                "status": a.status, "is_self_reported": a.is_self_reported,
                "updated_at": a.updated_at.isoformat(),
            }
            for a in apps[:4]
        ],
        "recent_conversations": [
            {"id": c.id, "title": c.title, "language": c.language, "updated_at": c.updated_at.isoformat()}
            for c in convs
        ],
    }


# ------------------------------------------------------------------
# Applications Tracker
# ------------------------------------------------------------------
@router.get("/applications/", tags=["Applications"])
def list_applications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    apps = (
        db.query(Application)
        .options(joinedload(Application.scheme), joinedload(Application.history))
        .filter_by(user_id=current_user.id)
        .order_by(Application.updated_at.desc())
        .all()
    )
    return [
        {
            "id": a.id,
            "scheme_id": a.scheme_id,
            "scheme_code": a.scheme.scheme_code if a.scheme else "",
            "scheme_name": a.scheme.name if a.scheme else "",
            "official_application_url": a.scheme.official_application_url if a.scheme else None,
            "is_demo": a.scheme.is_demo if a.scheme else False,
            "status": a.status,
            "is_self_reported": a.is_self_reported,
            "reference_number": a.reference_number,
            "deadline_date": a.deadline_date.isoformat() if a.deadline_date else None,
            "checklist_json": a.checklist_json or [],
            "notes": a.notes,
            "history": [
                {"from_status": h.from_status, "to_status": h.to_status, "note": h.note, "at": h.created_at.isoformat()}
                for h in sorted(a.history, key=lambda x: x.created_at, reverse=True)
            ],
            "updated_at": a.updated_at.isoformat(),
        }
        for a in apps
    ]


@router.post("/applications/", status_code=201, tags=["Applications"])
def create_application(payload: ApplicationIn, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sch = db.query(Scheme).options(joinedload(Scheme.required_documents)).filter_by(id=payload.scheme_id).first()
    if not sch:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    if payload.status not in VALID_APP_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status. Allowed: {VALID_APP_STATUSES}")
    checklist = [{"item": d.doc_name, "done": False} for d in sch.required_documents]
    app_rec = Application(
        user_id=current_user.id,
        scheme_id=sch.id,
        family_member_id=payload.family_member_id,
        status=payload.status,
        is_self_reported=True,
        reference_number=payload.reference_number,
        deadline_date=payload.deadline_date or sch.closing_date,
        checklist_json=checklist,
        notes=payload.notes,
    )
    db.add(app_rec)
    db.flush()
    db.add(ApplicationStatusHistory(application_id=app_rec.id, from_status=None, to_status=payload.status, note="Created by citizen (self-reported)"))
    db.commit()
    db.refresh(app_rec)
    return {"id": app_rec.id, "status": app_rec.status, "is_self_reported": True}


@router.patch("/applications/{app_id}", tags=["Applications"])
def update_application(app_id: str, payload: ApplicationUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(Application).filter_by(id=app_id, user_id=current_user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Application not found.")
    if payload.status and payload.status != rec.status:
        if payload.status not in VALID_APP_STATUSES:
            raise HTTPException(status_code=400, detail="Invalid application status.")
        old_s = rec.status
        rec.status = payload.status
        db.add(ApplicationStatusHistory(application_id=rec.id, from_status=old_s, to_status=payload.status, note="Updated by citizen (self-reported)"))
    if payload.reference_number is not None:
        rec.reference_number = payload.reference_number
    if payload.deadline_date is not None:
        rec.deadline_date = payload.deadline_date
    if payload.checklist_json is not None:
        rec.checklist_json = payload.checklist_json
    if payload.notes is not None:
        rec.notes = payload.notes
    db.commit()
    return {"updated": True, "id": rec.id, "status": rec.status}


@router.delete("/applications/{app_id}", tags=["Applications"])
def delete_application(app_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(Application).filter_by(id=app_id, user_id=current_user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Application not found.")
    db.delete(rec)
    db.commit()
    return {"deleted": True}


# ------------------------------------------------------------------
# Notifications
# ------------------------------------------------------------------
@router.get("/notifications/", tags=["Notifications"])
def list_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(Notification).filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(50).all()
    return [
        {
            "id": n.id, "category": n.category, "title": n.title, "body": n.body,
            "link_url": n.link_url, "is_read": n.is_read, "priority": n.priority,
            "created_at": n.created_at.isoformat(),
        }
        for n in items
    ]


@router.post("/notifications/{notif_id}/read", tags=["Notifications"])
def mark_read(notif_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.query(Notification).filter_by(id=notif_id, user_id=current_user.id).first()
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found.")
    n.is_read = True
    db.commit()
    return {"read": True}


@router.post("/notifications/read-all", tags=["Notifications"])
def mark_all_read(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(Notification).filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.commit()
    return {"done": True}


@router.get("/notifications/preferences", tags=["Notifications"])
def get_notif_prefs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = db.query(NotificationPreference).filter_by(user_id=current_user.id).first()
    if not pref:
        pref = NotificationPreference(user_id=current_user.id)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return {
        "in_app_enabled": pref.in_app_enabled,
        "email_enabled": pref.email_enabled,
        "browser_push_enabled": pref.browser_push_enabled,
        "deadline_alerts": pref.deadline_alerts,
        "policy_change_alerts": pref.policy_change_alerts,
        "new_scheme_alerts": pref.new_scheme_alerts,
        "document_alerts": pref.document_alerts,
    }


@router.put("/notifications/preferences", tags=["Notifications"])
def update_notif_prefs(payload: NotificationPreferenceIn, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = db.query(NotificationPreference).filter_by(user_id=current_user.id).first()
    if not pref:
        pref = NotificationPreference(user_id=current_user.id)
        db.add(pref)
    for k, v in payload.model_dump().items():
        setattr(pref, k, v)
    db.commit()
    return payload.model_dump()


# ------------------------------------------------------------------
# Feedback & Error Reporting
# ------------------------------------------------------------------
@router.post("/feedback/", status_code=201, tags=["Feedback"])
def submit_feedback(
    payload: FeedbackIn,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    fb = Feedback(
        user_id=current_user.id if current_user else None,
        scheme_id=payload.scheme_id,
        feedback_type=payload.feedback_type,
        subject=payload.subject,
        description=payload.description,
        rating=payload.rating,
        status="open",
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return {"id": fb.id, "status": fb.status, "message": "Thank you! Your feedback has been logged for review."}


# ------------------------------------------------------------------
# Administrator Endpoints (RBAC Protected)
# ------------------------------------------------------------------
@router.get("/admin/analytics", tags=["Admin"])
def admin_analytics(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_schemes = db.query(func.count(Scheme.id)).scalar() or 0
    active_schemes = db.query(func.count(Scheme.id)).filter_by(status="active").scalar() or 0
    expired_schemes = db.query(func.count(Scheme.id)).filter_by(status="expired").scalar() or 0
    demo_schemes = db.query(func.count(Scheme.id)).filter_by(is_demo=True).scalar() or 0
    pending_policies = db.query(func.count(PolicyUpdate.id)).filter_by(status="pending_review").scalar() or 0
    total_assessments = db.query(func.count(EligibilityAssessment.id)).scalar() or 0
    total_docs = db.query(func.count(UserDocument.id)).scalar() or 0
    total_messages = db.query(func.count(Message.id)).scalar() or 0
    open_feedback = db.query(func.count(Feedback.id)).filter_by(status="open").scalar() or 0

    cat_dist = []
    for c in db.query(SchemeCategory).all():
        cnt = db.query(func.count(Scheme.id)).join(Scheme.categories).filter(SchemeCategory.id == c.id).scalar() or 0
        if cnt > 0:
            cat_dist.append({"category": c.name, "count": cnt})
    cat_dist.sort(key=lambda x: x["count"], reverse=True)

    lang_rows = db.query(User.preferred_language, func.count(User.id)).group_by(User.preferred_language).all()
    lang_dist = [{"language": l, "count": c} for l, c in lang_rows]

    avg_latency = db.query(func.avg(Message.latency_ms)).filter(Message.role == "assistant", Message.latency_ms != None).scalar()  # noqa: E711

    return {
        "kpis": {
            "total_users": total_users,
            "total_schemes": total_schemes,
            "active_schemes": active_schemes,
            "expired_schemes": expired_schemes,
            "demo_schemes": demo_schemes,
            "reference_schemes": total_schemes - demo_schemes,
            "pending_policy_reviews": pending_policies,
            "total_assessments": total_assessments,
            "documents_processed": total_docs,
            "chat_messages": total_messages,
            "open_feedback": open_feedback,
            "avg_ai_latency_ms": round(float(avg_latency), 1) if avg_latency else 0.0,
        },
        "category_distribution": cat_dist[:12],
        "language_distribution": lang_dist,
        "system_health": {
            "database": "connected",
            "llm_provider": settings.LLM_PROVIDER,
            "demo_mode": settings.DEMO_MODE,
        },
    }


@router.post("/admin/schemes/", status_code=201, tags=["Admin"])
def admin_create_scheme(payload: SchemeCreateIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    if db.query(Scheme).filter_by(scheme_code=payload.scheme_code).first():
        raise HTTPException(status_code=409, detail="Scheme code already exists.")
    sch = Scheme(
        scheme_code=payload.scheme_code.strip().upper(),
        name=payload.name,
        name_ta=payload.name_ta,
        name_hi=payload.name_hi,
        short_description=payload.short_description,
        description=payload.description,
        government_level=payload.government_level,
        applicable_state=payload.applicable_state,
        ministry=payload.ministry,
        department=payload.department,
        benefit_type=payload.benefit_type,
        financial_benefit_summary=payload.financial_benefit_summary,
        target_beneficiaries=payload.target_beneficiaries,
        eligibility_summary=payload.eligibility_summary,
        exclusions=payload.exclusions,
        application_procedure=payload.application_procedure,
        application_mode=payload.application_mode,
        official_application_url=payload.official_application_url,
        official_reference_url=payload.official_reference_url,
        official_contact=payload.official_contact,
        closing_date=payload.closing_date,
        status=payload.status,
        verification_status=payload.verification_status,
        is_demo=payload.is_demo,
    )
    for slug in payload.category_slugs:
        cat = db.query(SchemeCategory).filter_by(slug=slug).first()
        if cat:
            sch.categories.append(cat)
    db.add(sch)
    db.flush()
    for d in payload.required_documents:
        db.add(RequiredDocument(
            scheme_id=sch.id,
            doc_type=d.get("doc_type", "other"),
            doc_name=d.get("doc_name", "Supporting Document"),
            is_mandatory=d.get("is_mandatory", True),
        ))
    log_audit(db, action="scheme.create", entity_type="scheme", entity_id=sch.id, actor_user_id=admin.id, actor_role="admin", details={"code": sch.scheme_code})
    db.commit()
    return {"id": sch.id, "scheme_code": sch.scheme_code}


@router.delete("/admin/schemes/{scheme_id}", tags=["Admin"])
def admin_delete_scheme(scheme_id: str, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    sch = db.query(Scheme).filter_by(id=scheme_id).first()
    if not sch:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    code = sch.scheme_code
    db.delete(sch)
    log_audit(db, action="scheme.delete", entity_type="scheme", entity_id=scheme_id, actor_user_id=admin.id, actor_role="admin", details={"code": code})
    db.commit()
    return {"deleted": True}


@router.post("/admin/schemes/{scheme_id}/rules", status_code=201, tags=["Admin"])
def admin_add_rule(scheme_id: str, payload: SchemeRuleIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    sch = db.query(Scheme).filter_by(id=scheme_id).first()
    if not sch:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    existing = db.query(EligibilityRule).filter_by(scheme_id=scheme_id).all()
    next_ver = max([r.rule_version for r in existing], default=0) + 1
    for r in existing:
        r.is_active = False
    rule = EligibilityRule(
        scheme_id=scheme_id,
        rule_version=next_ver,
        rule_name=payload.rule_name,
        rule_json=payload.rule_json,
        exclusion_rule_json=payload.exclusion_rule_json,
        reference_date=payload.reference_date,
        effective_from=payload.effective_from,
        effective_to=payload.effective_to,
        is_active=True,
        source_clause=payload.source_clause,
        notes=payload.notes,
        created_by=admin.id,
    )
    db.add(rule)
    sch.version_number = next_ver
    log_audit(db, action="rule.version_create", entity_type="eligibility_rule", entity_id=sch.id, actor_user_id=admin.id, actor_role="admin", details={"rule_version": next_ver})
    db.commit()
    db.refresh(rule)
    return {"id": rule.id, "rule_version": rule.rule_version}


@router.get("/admin/rules", tags=["Admin"])
def admin_list_rules(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rules = db.query(EligibilityRule).options(joinedload(EligibilityRule.scheme)).order_by(EligibilityRule.updated_at.desc()).limit(100).all()
    return [
        {
            "id": r.id,
            "scheme_id": r.scheme_id,
            "scheme_code": r.scheme.scheme_code if r.scheme else "",
            "scheme_name": r.scheme.name if r.scheme else "",
            "rule_name": r.rule_name,
            "rule_version": r.rule_version,
            "is_active": r.is_active,
            "rule_json": r.rule_json,
            "exclusion_rule_json": r.exclusion_rule_json,
            "updated_at": r.updated_at.isoformat(),
        }
        for r in rules
    ]


@router.get("/admin/documents", tags=["Admin"])
def admin_list_gov_documents(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    docs = db.query(GovernmentDocument).order_by(GovernmentDocument.updated_at.desc()).limit(100).all()
    return [
        {
            "id": d.id, "title": d.title, "doc_number": d.doc_number,
            "jurisdiction": d.jurisdiction, "version_tag": d.version_tag,
            "status": d.status, "is_demo": d.is_demo, "chunk_count": len(d.chunks),
            "content_hash": d.content_hash[:12],
        }
        for d in docs
    ]


@router.post("/admin/documents", status_code=201, tags=["Admin"])
def admin_ingest_gov_document(payload: dict[str, Any], admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    title = str(payload.get("title", "")).strip()
    content_text = str(payload.get("content_text", "")).strip()
    if not title or not content_text:
        raise HTTPException(status_code=400, detail="title and content_text are required.")
    doc = GovernmentDocument(
        scheme_id=payload.get("scheme_id"),
        title=title,
        doc_number=payload.get("doc_number"),
        jurisdiction=payload.get("jurisdiction", "All India"),
        version_tag=payload.get("version_tag", "v1.0"),
        content_text=content_text,
        content_hash=content_hash(content_text),
        is_demo=bool(payload.get("is_demo", False)),
        status="published",
    )
    db.add(doc)
    db.flush()
    from app.models.entities import DocumentChunk
    for ch in chunk_document(content_text, default_heading=title):
        db.add(DocumentChunk(
            government_document_id=doc.id,
            scheme_id=doc.scheme_id,
            chunk_index=ch["chunk_index"],
            heading=ch["heading"],
            page_number=ch["page_number"],
            clause_ref=ch["clause_ref"],
            jurisdiction=doc.jurisdiction,
            content=ch["content"],
        ))
    log_audit(db, action="gov_document.ingest", entity_type="government_document", entity_id=doc.id, actor_user_id=admin.id, actor_role="admin")
    db.commit()
    return {"id": doc.id, "title": doc.title, "chunks_created": len(doc.chunks)}


@router.get("/admin/policies", tags=["Admin"])
def admin_list_policies(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    items = db.query(PolicyUpdate).options(joinedload(PolicyUpdate.scheme)).order_by(PolicyUpdate.created_at.desc()).all()
    return [
        {
            "id": p.id, "scheme_id": p.scheme_id,
            "scheme_name": p.scheme.name if p.scheme else "",
            "scheme_code": p.scheme.scheme_code if p.scheme else "",
            "previous_version": p.previous_version, "proposed_version": p.proposed_version,
            "source_document_title": p.source_document_title,
            "diff_summary": p.diff_summary,
            "proposed_changes_json": p.proposed_changes_json,
            "effective_date": p.effective_date.isoformat() if p.effective_date else None,
            "status": p.status, "review_notes": p.review_notes,
            "created_at": p.created_at.isoformat(),
        }
        for p in items
    ]


@router.post("/admin/policies", status_code=201, tags=["Admin"])
def admin_create_policy_update(payload: PolicyUpdateIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    sch = db.query(Scheme).filter_by(id=payload.scheme_id).first()
    if not sch:
        raise HTTPException(status_code=404, detail="Scheme not found.")
    prev_text = f"Name: {sch.name}\nSummary: {sch.eligibility_summary or ''}\nBenefit: {sch.financial_benefit_summary or ''}"
    diffs = compute_simple_diff(prev_text, payload.proposed_text)
    pu = PolicyUpdate(
        scheme_id=sch.id,
        previous_version=sch.version_number,
        proposed_version=sch.version_number + 1,
        source_document_title=payload.source_document_title,
        previous_text=prev_text,
        proposed_text=payload.proposed_text,
        diff_summary=diffs,
        proposed_changes_json=payload.proposed_changes_json,
        effective_date=payload.effective_date,
        status="pending_review",
    )
    db.add(pu)
    db.commit()
    db.refresh(pu)
    return {"id": pu.id, "status": pu.status, "diff_summary": diffs}


@router.post("/admin/policies/{policy_id}/review", tags=["Admin"])
def admin_review_policy(policy_id: str, payload: PolicyReviewIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    pu = db.query(PolicyUpdate).filter_by(id=policy_id).first()
    if not pu:
        raise HTTPException(status_code=404, detail="Policy update not found.")
    sch = db.query(Scheme).filter_by(id=pu.scheme_id).first()
    pu.status = payload.decision
    pu.review_notes = payload.review_notes
    pu.reviewed_by = admin.id
    pu.reviewed_at = datetime.now(timezone.utc)
    if payload.decision == "approved" and sch:
        db.add(SchemeVersion(
            scheme_id=sch.id,
            version_number=sch.version_number,
            snapshot_json={"name": sch.name, "financial_benefit_summary": sch.financial_benefit_summary, "eligibility_summary": sch.eligibility_summary},
            change_summary=f"Pre-update snapshot before approving policy update {pu.id}",
            created_by=admin.id,
        ))
        sch.version_number = pu.proposed_version
        for k, v in (pu.proposed_changes_json or {}).items():
            if hasattr(sch, k) and k not in ("id", "scheme_code"):
                setattr(sch, k, v)
        # Notify opted-in citizens
        prefs = db.query(NotificationPreference).filter_by(policy_change_alerts=True).all()
        for pref in prefs:
            create_notification(
                db, user_id=pref.user_id, category="policy_change",
                title=f"Scheme Updated: {sch.name}",
                body=f"An administrator approved policy update v{sch.version_number} ({pu.source_document_title}).",
                link_url=f"/schemes/{sch.id}",
            )
    log_audit(db, action=f"policy.{payload.decision}", entity_type="policy_update", entity_id=pu.id, actor_user_id=admin.id, actor_role="admin")
    db.commit()
    return {"id": pu.id, "status": pu.status}


@router.get("/admin/feedback", tags=["Admin"])
def admin_list_feedback(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(Feedback).order_by(Feedback.created_at.desc()).limit(100).all()
    return [
        {
            "id": f.id, "feedback_type": f.feedback_type, "subject": f.subject,
            "description": f.description, "rating": f.rating, "status": f.status,
            "created_at": f.created_at.isoformat(),
        }
        for f in rows
    ]


@router.get("/admin/audit-logs", tags=["Admin"])
def admin_audit_logs(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    return [
        {
            "id": l.id, "actor_role": l.actor_role, "action": l.action,
            "entity_type": l.entity_type, "entity_id": l.entity_id,
            "details_json": l.details_json, "created_at": l.created_at.isoformat(),
        }
        for l in logs
    ]
