from __future__ import annotations

import json
import os
from typing import Any, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.agents.workflow import JanMitraOrchestrator
from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user
from app.models.entities import (
    Conversation,
    DocumentExtraction,
    Message,
    Scheme,
    User,
    UserDocument,
    UserProfile,
)
from app.ocr.processor import process_uploaded_document
from app.schemas.schemas import ChatRequest, VoiceSynthesizeIn
from app.services.scheme_loader import (
    load_rag_chunks,
    load_schemes_for_evaluation,
    profile_model_to_dict,
)
from app.translations.nlp import detect_language, extract_profile_from_text

router = APIRouter()
orchestrator = JanMitraOrchestrator()


def _run_chat_turn(
    payload: ChatRequest,
    current_user: Optional[User],
    db: Session,
) -> dict[str, Any]:
    prof_dict: dict[str, Any] = {}
    user_docs: set[str] = set()
    conv: Optional[Conversation] = None

    if current_user:
        prof = db.query(UserProfile).filter_by(user_id=current_user.id).first()
        prof_dict = profile_model_to_dict(prof)
        docs = db.query(UserDocument).filter_by(user_id=current_user.id).all()
        user_docs = {d.doc_type for d in docs if d.readiness_status == "available"}
        if payload.conversation_id:
            conv = db.query(Conversation).filter_by(id=payload.conversation_id, user_id=current_user.id).first()
        if not conv:
            conv = Conversation(
                user_id=current_user.id,
                title=payload.message[:60].strip() or "JanMitra Conversation",
                language=payload.language or current_user.preferred_language or "en",
                is_guest=False,
                extracted_profile_state={},
            )
            db.add(conv)
            db.flush()
        # Merge any session-level extracted facts
        if isinstance(conv.extracted_profile_state, dict):
            prof_dict.update(conv.extracted_profile_state)

    if payload.profile_override:
        prof_dict.update({k: v for k, v in payload.profile_override.items() if v is not None})

    schemes_data = load_schemes_for_evaluation(db, include_expired=False)
    rag_chunks = load_rag_chunks(db)

    state = orchestrator.run(
        user_query=payload.message,
        existing_profile=prof_dict,
        schemes_data=schemes_data,
        rag_chunks=rag_chunks,
        user_doc_types=user_docs,
        preferred_language=payload.language or (current_user.preferred_language if current_user else "auto"),
    )

    top_schemes = (
        state.recommendations.get("meets_recorded_criteria", [])[:4]
        + state.recommendations.get("additional_information_required", [])[:2]
    )

    conv_id = None
    if current_user and conv:
        conv_id = conv.id
        conv.language = state.detected_language
        merged_state = dict(conv.extracted_profile_state or {})
        merged_state.update(state.extracted_fields)
        conv.extracted_profile_state = merged_state
        db.add(Message(
            conversation_id=conv.id, role="user", content=payload.message, language=state.detected_language,
        ))
        db.add(Message(
            conversation_id=conv.id,
            role="assistant",
            content=state.response_text,
            language=state.detected_language,
            citations=state.verified_citations,
            recommended_schemes=top_schemes,
            extracted_fields=state.extracted_fields,
            follow_up_questions=state.follow_up_questions,
            agent_trace=state.agent_trace,
            latency_ms=state.latency_ms,
        ))
        db.commit()

    return {
        "conversation_id": conv_id,
        "language": state.detected_language,
        "intent": state.intent,
        "response": state.response_text,
        "extracted_fields": state.extracted_fields,
        "recommended_schemes": top_schemes,
        "citations": state.verified_citations,
        "follow_up_questions": state.follow_up_questions,
        "agent_trace": state.agent_trace,
        "llm_provider": state.llm_provider_used,
        "estimated_tokens": state.estimated_tokens,
        "latency_ms": state.latency_ms,
        "injection_flagged": state.is_injection_flagged,
        "disclaimer": "Responses are grounded in recorded sources. Confirm eligibility on official portals before applying.",
    }


@router.post("/chat/", tags=["AI Assistant"])
def chat(
    payload: ChatRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    return _run_chat_turn(payload, current_user, db)


@router.post("/chat/stream", tags=["AI Assistant"])
def chat_stream(
    payload: ChatRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Server-Sent Events streaming endpoint for responsive AI assistant UX."""
    result = _run_chat_turn(payload, current_user, db)

    def event_generator():
        yield f"event: trace\ndata: {json.dumps(result['agent_trace'])}\n\n"
        text = result["response"]
        words = text.split(" ")
        chunk_size = 4
        for i in range(0, len(words), chunk_size):
            part = " ".join(words[i:i + chunk_size])
            if i + chunk_size < len(words):
                part += " "
            yield f"event: token\ndata: {json.dumps({'text': part})}\n\n"
        yield f"event: done\ndata: {json.dumps(result)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/chat/conversations", tags=["AI Assistant"])
def list_conversations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    convs = (
        db.query(Conversation)
        .filter_by(user_id=current_user.id)
        .order_by(Conversation.updated_at.desc())
        .limit(30)
        .all()
    )
    return [
        {
            "id": c.id,
            "title": c.title,
            "language": c.language,
            "updated_at": c.updated_at.isoformat(),
            "message_count": len(c.messages),
        }
        for c in convs
    ]


@router.get("/chat/conversations/{conv_id}", tags=["AI Assistant"])
def get_conversation(conv_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter_by(id=conv_id, user_id=current_user.id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return {
        "id": conv.id,
        "title": conv.title,
        "language": conv.language,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "language": m.language,
                "citations": m.citations,
                "recommended_schemes": m.recommended_schemes,
                "extracted_fields": m.extracted_fields,
                "follow_up_questions": m.follow_up_questions,
                "agent_trace": m.agent_trace,
                "latency_ms": m.latency_ms,
                "created_at": m.created_at.isoformat(),
            }
            for m in conv.messages
        ],
    }


@router.delete("/chat/conversations/{conv_id}", tags=["AI Assistant"])
def delete_conversation(conv_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter_by(id=conv_id, user_id=current_user.id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"deleted": True}


# ------------------------------------------------------------------
# Voice Endpoints (Whisper / BHASHINI hooks + clean browser fallback)
# ------------------------------------------------------------------
@router.post("/voice/transcribe", tags=["Voice"])
async def voice_transcribe(file: UploadFile = File(...), language_hint: str = Form("auto")):
    raw = await file.read()
    if len(raw) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio file exceeds 10 MB limit.")
    bhashini_ready = bool(settings.BHASHINI_ULCA_API_KEY and settings.BHASHINI_INFERENCE_KEY)
    return {
        "status": "browser_fallback_recommended",
        "bhashini_configured": bhashini_ready,
        "transcript": "",
        "language": language_hint,
        "message": (
            "Server-side Whisper / BHASHINI speech recognition requires optional credentials or local model installation. "
            "Use the built-in browser Speech Recognition microphone on the Voice Assistant page for live zero-cost transcription."
        ),
    }


@router.post("/voice/synthesize", tags=["Voice"])
def voice_synthesize(payload: VoiceSynthesizeIn):
    return {
        "status": "browser_tts_recommended",
        "language": payload.language,
        "text": payload.text,
        "message": "Use the browser SpeechSynthesis API (built into the Voice Assistant page) for zero-cost multilingual voice playback.",
    }


@router.post("/voice/parse-transcript", tags=["Voice"])
def parse_voice_transcript(payload: ChatRequest):
    lang = detect_language(payload.message)
    extracted = extract_profile_from_text(payload.message)
    return {"language": lang, "extracted_fields": extracted, "original_text": payload.message}


# ------------------------------------------------------------------
# Document Intelligence & Readiness Endpoints
# ------------------------------------------------------------------
@router.post("/documents/upload", tags=["Documents"])
@router.post("/documents/extract", tags=["Documents"])
async def upload_and_extract_document(
    file: UploadFile = File(...),
    doc_type_hint: Optional[str] = Form(None),
    save_metadata: bool = Form(True),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    filename = file.filename or "upload.pdf"
    ext = os.path.splitext(filename)[1].lower().lstrip(".")
    if ext not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '.{ext}'. Allowed: {', '.join(settings.allowed_extensions_list)}.",
        )
    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit.")
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    prof_dict: dict[str, Any] = {}
    if current_user:
        prof = db.query(UserProfile).filter_by(user_id=current_user.id).first()
        prof_dict = profile_model_to_dict(prof)

    # Processed strictly in memory — raw file bytes are NOT persisted (privacy by design).
    result = process_uploaded_document(
        content, filename, file.content_type or "", hint_doc_type=doc_type_hint, profile=prof_dict
    )

    doc_id = None
    if current_user and save_metadata:
        udoc = UserDocument(
            user_id=current_user.id,
            doc_type=result["detected_doc_type"],
            original_filename=os.path.basename(filename)[:200],
            file_mime=file.content_type or "application/octet-stream",
            file_size_bytes=len(content),
            storage_deleted=True,
            ocr_status="processed",
            readiness_status=result["readiness_status"],
            expiry_date=result["expiry_date"],
            notes="; ".join(result["notes"]) if result["notes"] else None,
        )
        db.add(udoc)
        db.flush()
        doc_id = udoc.id
        db.add(DocumentExtraction(
            user_document_id=udoc.id,
            engine_used=result["engine_used"],
            detected_doc_type=result["detected_doc_type"],
            raw_text_preview=result["raw_text_preview"],
            extracted_fields=result["extracted_fields"],
            confidence_score=result["confidence_score"],
            consistency_checks=result["consistency_checks"],
            user_confirmed=False,
        ))
        db.commit()

    return {
        "document_id": doc_id,
        "filename": os.path.basename(filename),
        "raw_file_retained": False,
        **result,
        "expiry_date": result["expiry_date"].isoformat() if result["expiry_date"] else None,
    }


@router.get("/documents/", tags=["Documents"])
def list_my_documents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = db.query(UserDocument).filter_by(user_id=current_user.id).order_by(UserDocument.created_at.desc()).all()
    out = []
    for d in docs:
        ext = d.extractions[0] if d.extractions else None
        out.append({
            "id": d.id,
            "doc_type": d.doc_type,
            "original_filename": d.original_filename,
            "file_size_bytes": d.file_size_bytes,
            "storage_deleted": d.storage_deleted,
            "readiness_status": d.readiness_status,
            "expiry_date": d.expiry_date.isoformat() if d.expiry_date else None,
            "created_at": d.created_at.isoformat(),
            "extraction": {
                "engine_used": ext.engine_used,
                "confidence_score": ext.confidence_score,
                "extracted_fields": ext.extracted_fields,
                "consistency_checks": ext.consistency_checks,
                "user_confirmed": ext.user_confirmed,
            } if ext else None,
        })
    return out


@router.post("/documents/{doc_id}/confirm", tags=["Documents"])
def confirm_document_extraction(doc_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(UserDocument).filter_by(id=doc_id, user_id=current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    for e in doc.extractions:
        e.user_confirmed = True
    doc.readiness_status = "available"
    db.commit()
    return {"confirmed": True, "readiness_status": doc.readiness_status}


@router.delete("/documents/{doc_id}", tags=["Documents"])
def delete_document(doc_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(UserDocument).filter_by(id=doc_id, user_id=current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    db.delete(doc)
    db.commit()
    return {"deleted": True}


@router.get("/documents/readiness", tags=["Documents"])
def document_readiness_dashboard(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = db.query(UserDocument).filter_by(user_id=current_user.id).all()
    status_by_type: dict[str, str] = {}
    for d in docs:
        status_by_type[d.doc_type] = d.readiness_status

    schemes = db.query(Scheme).filter(Scheme.status == "active").all()
    scheme_readiness = []
    for s in schemes:
        req = [r for r in s.required_documents if r.is_mandatory]
        if not req:
            continue
        doc_items = []
        avail = 0
        for r in req:
            st = status_by_type.get(r.doc_type, "missing")
            if st == "available":
                avail += 1
            doc_items.append({
                "doc_type": r.doc_type,
                "doc_name": r.doc_name,
                "status": st,
                "issuing_authority": r.issuing_authority,
            })
        pct = int(round((avail / len(req)) * 100))
        scheme_readiness.append({
            "scheme_id": s.id,
            "scheme_code": s.scheme_code,
            "scheme_name": s.name,
            "is_demo": s.is_demo,
            "readiness_pct": pct,
            "available_count": avail,
            "required_count": len(req),
            "documents": doc_items,
        })

    scheme_readiness.sort(key=lambda x: x["readiness_pct"], reverse=True)
    return {
        "uploaded_documents_count": len(docs),
        "available_types": [k for k, v in status_by_type.items() if v == "available"],
        "schemes": scheme_readiness[:25],
    }
