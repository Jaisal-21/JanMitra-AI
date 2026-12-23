from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


# ------------------------------------------------------------------
# 1. Users, Profiles & Consent
# ------------------------------------------------------------------
class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(200), nullable=False)
    role = Column(String(32), nullable=False, default="citizen", index=True)  # guest | citizen | admin
    preferred_language = Column(String(16), nullable=False, default="en")  # en | ta | hi
    is_active = Column(Boolean, nullable=False, default=True)
    is_verified = Column(Boolean, nullable=False, default=False)
    last_login_at = Column(DateTime(timezone=True), nullable=True)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    consents = relationship("ConsentRecord", back_populates="user", cascade="all, delete-orphan")
    notification_preferences = relationship(
        "NotificationPreference", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    saved_schemes = relationship("SavedScheme", back_populates="user", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    documents = relationship("UserDocument", back_populates="user", cascade="all, delete-orphan")


class UserProfile(Base, TimestampMixin):
    __tablename__ = "user_profiles"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    date_of_birth = Column(Date, nullable=True)
    age = Column(Integer, nullable=True)
    gender = Column(String(32), nullable=True)  # male | female | other | prefer_not_to_say
    state = Column(String(100), nullable=True, index=True)
    district = Column(String(100), nullable=True, index=True)
    residence_type = Column(String(32), nullable=True)  # rural | urban
    occupation = Column(String(100), nullable=True, index=True)
    education_level = Column(String(100), nullable=True)
    academic_year = Column(Integer, nullable=True)
    education_stream = Column(String(100), nullable=True)
    annual_family_income = Column(Integer, nullable=True, index=True)
    employment_status = Column(String(64), nullable=True)
    is_student = Column(Boolean, nullable=True)
    family_size = Column(Integer, nullable=True)
    marital_status = Column(String(32), nullable=True)
    owns_agricultural_land = Column(Boolean, nullable=True)
    land_area_acres = Column(Float, nullable=True)
    owns_business = Column(Boolean, nullable=True)
    is_shg_member = Column(Boolean, nullable=True)
    first_generation_graduate = Column(Boolean, nullable=True)
    owns_house = Column(Boolean, nullable=True)
    has_bpl_card = Column(Boolean, nullable=True)
    existing_benefits = Column(JSON, nullable=False, default=list)
    # Sensitive fields — collected ONLY with explicit consent
    social_category = Column(String(32), nullable=True)  # General | OBC | BC | MBC | SC | ST | Minority | EWS
    has_disability = Column(Boolean, nullable=True)
    disability_percentage = Column(Integer, nullable=True)
    extra_attributes = Column(JSON, nullable=False, default=dict)
    profile_completion_pct = Column(Integer, nullable=False, default=0)

    user = relationship("User", back_populates="profile")


class ConsentRecord(Base, TimestampMixin):
    __tablename__ = "consent_records"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    consent_type = Column(String(64), nullable=False)  # sensitive_data | family_data | external_ai | notifications | document_ocr
    granted = Column(Boolean, nullable=False, default=False)
    purpose_text = Column(Text, nullable=False)
    policy_version = Column(String(32), nullable=False, default="1.0")
    granted_at = Column(DateTime(timezone=True), nullable=True)
    revoked_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="consents")


class EmailVerificationOTP(Base, TimestampMixin):
    __tablename__ = "email_verification_otps"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    email = Column(String(255), nullable=False, index=True)
    otp_hash = Column(String(128), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    attempts = Column(Integer, nullable=False, default=0)
    used = Column(Boolean, nullable=False, default=False)


# ------------------------------------------------------------------
# 2. Households & Family Members
# ------------------------------------------------------------------
class Household(Base, TimestampMixin):
    __tablename__ = "households"

    id = Column(String(36), primary_key=True, default=_uuid)
    owner_user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    household_name = Column(String(200), nullable=False, default="My Household")
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    residence_type = Column(String(32), nullable=True)
    annual_household_income = Column(Integer, nullable=True)
    has_bpl_card = Column(Boolean, nullable=True)
    owns_house = Column(Boolean, nullable=True)

    members = relationship("HouseholdMember", back_populates="household", cascade="all, delete-orphan")


class FamilyMember(Base, TimestampMixin):
    __tablename__ = "family_members"

    id = Column(String(36), primary_key=True, default=_uuid)
    owner_user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    full_name = Column(String(200), nullable=False)
    relationship_type = Column(String(64), nullable=False)  # self | father | mother | spouse | son | daughter | grandparent | dependent
    age = Column(Integer, nullable=True)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(32), nullable=True)
    occupation = Column(String(100), nullable=True)
    education_level = Column(String(100), nullable=True)
    is_student = Column(Boolean, nullable=True)
    employment_status = Column(String(64), nullable=True)
    annual_income = Column(Integer, nullable=True)
    first_generation_graduate = Column(Boolean, nullable=True)
    owns_agricultural_land = Column(Boolean, nullable=True)
    owns_business = Column(Boolean, nullable=True)
    is_shg_member = Column(Boolean, nullable=True)
    social_category = Column(String(32), nullable=True)
    has_disability = Column(Boolean, nullable=True)
    disability_percentage = Column(Integer, nullable=True)
    consent_confirmed = Column(Boolean, nullable=False, default=True)
    attributes = Column(JSON, nullable=False, default=dict)


class HouseholdMember(Base, TimestampMixin):
    __tablename__ = "household_members"

    id = Column(String(36), primary_key=True, default=_uuid)
    household_id = Column(String(36), ForeignKey("households.id", ondelete="CASCADE"), nullable=False, index=True)
    family_member_id = Column(String(36), ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False, index=True)
    is_head = Column(Boolean, nullable=False, default=False)

    household = relationship("Household", back_populates="members")
    family_member = relationship("FamilyMember")

    __table_args__ = (UniqueConstraint("household_id", "family_member_id", name="uq_household_member"),)


# ------------------------------------------------------------------
# 3. Government Schemes & Knowledge Base
# ------------------------------------------------------------------
class OfficialSource(Base, TimestampMixin):
    __tablename__ = "official_sources"

    id = Column(String(36), primary_key=True, default=_uuid)
    name = Column(String(255), nullable=False)
    url = Column(String(1000), nullable=False)
    source_type = Column(String(64), nullable=False, default="government_portal")  # government_portal | gazette | notification | demo
    authority = Column(String(255), nullable=True)
    jurisdiction = Column(String(100), nullable=True)
    is_demo = Column(Boolean, nullable=False, default=False)
    last_checked_at = Column(DateTime(timezone=True), nullable=True)


class SchemeCategory(Base, TimestampMixin):
    __tablename__ = "scheme_categories"

    id = Column(String(36), primary_key=True, default=_uuid)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    name_ta = Column(String(200), nullable=True)
    name_hi = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    icon = Column(String(64), nullable=True)


class Scheme(Base, TimestampMixin):
    __tablename__ = "schemes"

    id = Column(String(36), primary_key=True, default=_uuid)
    scheme_code = Column(String(64), unique=True, nullable=False, index=True)
    name = Column(String(300), nullable=False, index=True)
    name_ta = Column(String(400), nullable=True)
    name_hi = Column(String(400), nullable=True)
    short_description = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    government_level = Column(String(32), nullable=False, index=True)  # central | state
    applicable_state = Column(String(100), nullable=False, default="All India", index=True)
    applicable_districts = Column(JSON, nullable=False, default=list)
    ministry = Column(String(255), nullable=True)
    department = Column(String(255), nullable=True)
    target_beneficiaries = Column(JSON, nullable=False, default=list)
    benefit_type = Column(String(64), nullable=False, default="financial")  # financial | subsidy | scholarship | insurance | pension | service | housing
    financial_benefit_summary = Column(Text, nullable=True)
    non_financial_benefits = Column(JSON, nullable=False, default=list)
    eligibility_summary = Column(Text, nullable=True)
    exclusions = Column(JSON, nullable=False, default=list)
    mutually_exclusive_with = Column(JSON, nullable=False, default=list)
    application_procedure = Column(JSON, nullable=False, default=list)
    application_mode = Column(String(64), nullable=False, default="online")  # online | offline | hybrid
    official_application_url = Column(String(1000), nullable=True)
    official_reference_url = Column(String(1000), nullable=True)
    official_contact = Column(Text, nullable=True)
    faqs = Column(JSON, nullable=False, default=list)
    opening_date = Column(Date, nullable=True)
    closing_date = Column(Date, nullable=True, index=True)
    effective_date = Column(Date, nullable=True)
    status = Column(String(32), nullable=False, default="active", index=True)  # active | upcoming | expired | draft | archived
    verification_status = Column(String(40), nullable=False, default="pending_review")  # verified | reference_unverified | demo_synthetic | pending_review
    is_demo = Column(Boolean, nullable=False, default=False, index=True)
    last_verified_date = Column(Date, nullable=True)
    version_number = Column(Integer, nullable=False, default=1)
    source_id = Column(String(36), ForeignKey("official_sources.id", ondelete="SET NULL"), nullable=True)
    source_citations = Column(JSON, nullable=False, default=list)
    tags = Column(JSON, nullable=False, default=list)

    source = relationship("OfficialSource")
    categories = relationship("SchemeCategory", secondary="scheme_category_mapping")
    benefits = relationship("SchemeBenefit", back_populates="scheme", cascade="all, delete-orphan")
    required_documents = relationship("RequiredDocument", back_populates="scheme", cascade="all, delete-orphan")
    rules = relationship("EligibilityRule", back_populates="scheme", cascade="all, delete-orphan")
    versions = relationship("SchemeVersion", back_populates="scheme", cascade="all, delete-orphan")


class SchemeCategoryMapping(Base):
    __tablename__ = "scheme_category_mapping"

    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), primary_key=True)
    category_id = Column(String(36), ForeignKey("scheme_categories.id", ondelete="CASCADE"), primary_key=True)


class SchemeVersion(Base, TimestampMixin):
    __tablename__ = "scheme_versions"

    id = Column(String(36), primary_key=True, default=_uuid)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    snapshot_json = Column(JSON, nullable=False)
    change_summary = Column(Text, nullable=True)
    effective_date = Column(Date, nullable=True)
    created_by = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    scheme = relationship("Scheme", back_populates="versions")


class SchemeBenefit(Base, TimestampMixin):
    __tablename__ = "scheme_benefits"

    id = Column(String(36), primary_key=True, default=_uuid)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    benefit_title = Column(String(255), nullable=False)
    benefit_type = Column(String(64), nullable=False, default="financial")
    amount_inr = Column(Integer, nullable=True)
    frequency = Column(String(64), nullable=True)  # annual | monthly | one_time | per_semester
    description = Column(Text, nullable=False)


    scheme = relationship("Scheme", back_populates="benefits")


class RequiredDocument(Base, TimestampMixin):
    __tablename__ = "required_documents"

    id = Column(String(36), primary_key=True, default=_uuid)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    doc_type = Column(String(80), nullable=False)
    doc_name = Column(String(200), nullable=False)
    is_mandatory = Column(Boolean, nullable=False, default=True)
    issuing_authority = Column(String(200), nullable=True)
    notes = Column(Text, nullable=True)

    scheme = relationship("Scheme", back_populates="required_documents")


# ------------------------------------------------------------------
# 4. Eligibility Engine Tables
# ------------------------------------------------------------------
class EligibilityRule(Base, TimestampMixin):
    __tablename__ = "eligibility_rules"

    id = Column(String(36), primary_key=True, default=_uuid)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    rule_version = Column(Integer, nullable=False, default=1)
    rule_name = Column(String(200), nullable=False)
    rule_json = Column(JSON, nullable=False)
    exclusion_rule_json = Column(JSON, nullable=True)
    reference_date = Column(Date, nullable=True)
    effective_from = Column(Date, nullable=True)
    effective_to = Column(Date, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    source_clause = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    created_by = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    scheme = relationship("Scheme", back_populates="rules")


class EligibilityAssessment(Base, TimestampMixin):
    __tablename__ = "eligibility_assessments"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    family_member_id = Column(String(36), ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    input_profile_snapshot = Column(JSON, nullable=False)
    assessment_mode = Column(String(32), nullable=False, default="citizen")  # guest | citizen | family | api
    total_schemes_evaluated = Column(Integer, nullable=False, default=0)
    meets_criteria_count = Column(Integer, nullable=False, default=0)
    additional_info_count = Column(Integer, nullable=False, default=0)
    does_not_meet_count = Column(Integer, nullable=False, default=0)
    manual_review_count = Column(Integer, nullable=False, default=0)

    results = relationship("EligibilityResult", back_populates="assessment", cascade="all, delete-orphan")


class EligibilityResult(Base, TimestampMixin):
    __tablename__ = "eligibility_results"

    id = Column(String(36), primary_key=True, default=_uuid)
    assessment_id = Column(String(36), ForeignKey("eligibility_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    rule_id = Column(String(36), ForeignKey("eligibility_rules.id", ondelete="SET NULL"), nullable=True)
    rule_version = Column(Integer, nullable=False, default=1)
    outcome = Column(String(64), nullable=False, index=True)
    # MEETS_RECORDED_CRITERIA | DOES_NOT_MEET_RECORDED_CRITERIA | ADDITIONAL_INFORMATION_REQUIRED | MANUAL_REVIEW_REQUIRED
    condition_breakdown = Column(JSON, nullable=False, default=list)
    missing_fields = Column(JSON, nullable=False, default=list)
    explanation = Column(Text, nullable=False)
    next_action = Column(Text, nullable=True)

    assessment = relationship("EligibilityAssessment", back_populates="results")
    scheme = relationship("Scheme")


# ------------------------------------------------------------------
# 5. Documents, OCR & RAG Knowledge Store
# ------------------------------------------------------------------
class UserDocument(Base, TimestampMixin):
    __tablename__ = "user_documents"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    family_member_id = Column(String(36), ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    doc_type = Column(String(80), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    file_mime = Column(String(100), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    storage_deleted = Column(Boolean, nullable=False, default=True)  # Auto-deleted after OCR by default
    ocr_status = Column(String(32), nullable=False, default="processed")
    readiness_status = Column(String(40), nullable=False, default="available")
    # available | missing | expired | information_mismatch | unreadable | requires_manual_review
    expiry_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)

    user = relationship("User", back_populates="documents")
    extractions = relationship("DocumentExtraction", back_populates="document", cascade="all, delete-orphan")


class DocumentExtraction(Base, TimestampMixin):
    __tablename__ = "document_extractions"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_document_id = Column(String(36), ForeignKey("user_documents.id", ondelete="CASCADE"), nullable=False, index=True)
    engine_used = Column(String(64), nullable=False)  # pypdf | tesseract | paddleocr | heuristic_fallback
    detected_doc_type = Column(String(80), nullable=True)
    raw_text_preview = Column(Text, nullable=True)
    extracted_fields = Column(JSON, nullable=False, default=dict)
    confidence_score = Column(Float, nullable=False, default=0.0)
    consistency_checks = Column(JSON, nullable=False, default=list)
    user_confirmed = Column(Boolean, nullable=False, default=False)

    document = relationship("UserDocument", back_populates="extractions")


class DocumentReadiness(Base, TimestampMixin):
    __tablename__ = "document_readiness"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    readiness_pct = Column(Integer, nullable=False, default=0)
    status_summary = Column(JSON, nullable=False, default=list)
    missing_documents = Column(JSON, nullable=False, default=list)


class GovernmentDocument(Base, TimestampMixin):
    __tablename__ = "government_documents"

    id = Column(String(36), primary_key=True, default=_uuid)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True)
    source_id = Column(String(36), ForeignKey("official_sources.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(300), nullable=False)
    doc_number = Column(String(120), nullable=True)
    jurisdiction = Column(String(100), nullable=False, default="All India")
    version_tag = Column(String(32), nullable=False, default="v1.0")
    effective_date = Column(Date, nullable=True)
    content_text = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=False, index=True)
    is_demo = Column(Boolean, nullable=False, default=False)
    status = Column(String(32), nullable=False, default="published")  # draft | pending_review | published | superseded

    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")


class DocumentChunk(Base, TimestampMixin):
    __tablename__ = "document_chunks"

    id = Column(String(36), primary_key=True, default=_uuid)
    government_document_id = Column(String(36), ForeignKey("government_documents.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True)
    chunk_index = Column(Integer, nullable=False)
    heading = Column(String(300), nullable=True)
    page_number = Column(Integer, nullable=True)
    clause_ref = Column(String(120), nullable=True)
    jurisdiction = Column(String(100), nullable=False, default="All India")
    effective_date = Column(Date, nullable=True)
    content = Column(Text, nullable=False)
    metadata_json = Column(JSON, nullable=False, default=dict)

    document = relationship("GovernmentDocument", back_populates="chunks")
    embedding = relationship("DocumentEmbedding", back_populates="chunk", uselist=False, cascade="all, delete-orphan")


class DocumentEmbedding(Base, TimestampMixin):
    __tablename__ = "document_embeddings"

    id = Column(String(36), primary_key=True, default=_uuid)
    chunk_id = Column(String(36), ForeignKey("document_chunks.id", ondelete="CASCADE"), unique=True, nullable=False)
    model_name = Column(String(120), nullable=False)
    dimensions = Column(Integer, nullable=False, default=0)
    vector_json = Column(JSON, nullable=True)  # Portable storage; PostgreSQL deployments also mirror into pgvector column

    chunk = relationship("DocumentChunk", back_populates="embedding")


# ------------------------------------------------------------------
# 6. Recommendations, Saved Schemes & Applications
# ------------------------------------------------------------------
class Recommendation(Base, TimestampMixin):
    __tablename__ = "recommendations"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    eligibility_outcome = Column(String(64), nullable=False)
    relevance_score = Column(Float, nullable=False, default=0.0)
    score_breakdown = Column(JSON, nullable=False, default=dict)
    explanation = Column(Text, nullable=False)

    scheme = relationship("Scheme")


class SavedScheme(Base, TimestampMixin):
    __tablename__ = "saved_schemes"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    notes = Column(Text, nullable=True)

    user = relationship("User", back_populates="saved_schemes")
    scheme = relationship("Scheme")

    __table_args__ = (UniqueConstraint("user_id", "scheme_id", name="uq_saved_scheme"),)


class Application(Base, TimestampMixin):
    __tablename__ = "applications"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    family_member_id = Column(String(36), ForeignKey("family_members.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(40), nullable=False, default="interested", index=True)
    # interested | checking_eligibility | collecting_documents | ready_to_apply | applied | under_review | approved | rejected | closed
    is_self_reported = Column(Boolean, nullable=False, default=True)
    reference_number = Column(String(120), nullable=True)
    deadline_date = Column(Date, nullable=True)
    checklist_json = Column(JSON, nullable=False, default=list)
    notes = Column(Text, nullable=True)

    user = relationship("User", back_populates="applications")
    scheme = relationship("Scheme")
    history = relationship("ApplicationStatusHistory", back_populates="application", cascade="all, delete-orphan")


class ApplicationStatusHistory(Base, TimestampMixin):
    __tablename__ = "application_status_history"

    id = Column(String(36), primary_key=True, default=_uuid)
    application_id = Column(String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    from_status = Column(String(40), nullable=True)
    to_status = Column(String(40), nullable=False)
    note = Column(Text, nullable=True)

    application = relationship("Application", back_populates="history")


# ------------------------------------------------------------------
# 7. Conversations, Notifications, Policy Updates & Governance
# ------------------------------------------------------------------
class Conversation(Base, TimestampMixin):
    __tablename__ = "conversations"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(255), nullable=False, default="New JanMitra Chat")
    language = Column(String(16), nullable=False, default="en")
    is_guest = Column(Boolean, nullable=False, default=False)
    extracted_profile_state = Column(JSON, nullable=False, default=dict)

    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at")


class Message(Base, TimestampMixin):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=_uuid)
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(24), nullable=False)  # user | assistant | system
    content = Column(Text, nullable=False)
    language = Column(String(16), nullable=False, default="en")
    citations = Column(JSON, nullable=False, default=list)
    recommended_schemes = Column(JSON, nullable=False, default=list)
    extracted_fields = Column(JSON, nullable=False, default=dict)
    follow_up_questions = Column(JSON, nullable=False, default=list)
    agent_trace = Column(JSON, nullable=False, default=list)
    latency_ms = Column(Integer, nullable=True)

    conversation = relationship("Conversation", back_populates="messages")


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(64), nullable=False, default="general")
    # deadline | new_match | policy_change | missing_document | document_expiry | reminder | info_request
    title = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    link_url = Column(String(500), nullable=True)
    is_read = Column(Boolean, nullable=False, default=False, index=True)
    priority = Column(String(24), nullable=False, default="normal")

    user = relationship("User", back_populates="notifications")


class NotificationPreference(Base, TimestampMixin):
    __tablename__ = "notification_preferences"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    in_app_enabled = Column(Boolean, nullable=False, default=True)
    email_enabled = Column(Boolean, nullable=False, default=False)
    browser_push_enabled = Column(Boolean, nullable=False, default=False)
    deadline_alerts = Column(Boolean, nullable=False, default=True)
    policy_change_alerts = Column(Boolean, nullable=False, default=True)
    new_scheme_alerts = Column(Boolean, nullable=False, default=True)
    document_alerts = Column(Boolean, nullable=False, default=True)

    user = relationship("User", back_populates="notification_preferences")


class PolicyUpdate(Base, TimestampMixin):
    __tablename__ = "policy_updates"

    id = Column(String(36), primary_key=True, default=_uuid)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    previous_version = Column(Integer, nullable=False, default=1)
    proposed_version = Column(Integer, nullable=False, default=2)
    source_document_title = Column(String(300), nullable=False)
    previous_text = Column(Text, nullable=True)
    proposed_text = Column(Text, nullable=False)
    diff_summary = Column(JSON, nullable=False, default=list)
    proposed_changes_json = Column(JSON, nullable=False, default=dict)
    effective_date = Column(Date, nullable=True)
    status = Column(String(32), nullable=False, default="pending_review", index=True)  # pending_review | approved | rejected | rolled_back
    reviewed_by = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    review_notes = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

    scheme = relationship("Scheme")


class Feedback(Base, TimestampMixin):
    __tablename__ = "feedback"

    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    scheme_id = Column(String(36), ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True)
    feedback_type = Column(String(40), nullable=False, default="general")  # general | misinformation | bug | outdated_scheme | feature
    subject = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    rating = Column(Integer, nullable=True)
    status = Column(String(32), nullable=False, default="open", index=True)  # open | investigating | resolved | dismissed
    admin_response = Column(Text, nullable=True)


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=_uuid)
    actor_user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    actor_role = Column(String(32), nullable=True)
    action = Column(String(120), nullable=False, index=True)
    entity_type = Column(String(80), nullable=False, index=True)
    entity_id = Column(String(64), nullable=True)
    details_json = Column(JSON, nullable=False, default=dict)
    ip_address = Column(String(64), nullable=True)


Index("ix_schemes_level_state_status", Scheme.government_level, Scheme.applicable_state, Scheme.status)
Index("ix_notifications_user_unread", Notification.user_id, Notification.is_read)
