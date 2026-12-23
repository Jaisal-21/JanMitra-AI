from __future__ import annotations

from datetime import date, datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ------------------------------------------------------------------
# Auth & User Schemas
# ------------------------------------------------------------------
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)
    full_name: str = Field(..., min_length=2, max_length=200)
    preferred_language: str = Field(default="en", pattern="^(en|ta|hi)$")
    consent_accepted: bool = Field(default=True)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class LanguagePreferenceUpdate(BaseModel):
    preferred_language: str = Field(..., pattern="^(en|ta|hi)$")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: str
    full_name: str
    role: str
    preferred_language: str
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=200)
    preferred_language: Optional[str] = Field(None, pattern="^(en|ta|hi)$")


# ------------------------------------------------------------------
# Profile & Consent Schemas
# ------------------------------------------------------------------
class ProfileBase(BaseModel):
    date_of_birth: Optional[date] = None
    age: Optional[int] = Field(None, ge=0, le=125)
    gender: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    residence_type: Optional[str] = None  # rural | urban
    occupation: Optional[str] = None
    education_level: Optional[str] = None
    academic_year: Optional[int] = Field(None, ge=1, le=10)
    education_stream: Optional[str] = None
    annual_family_income: Optional[int] = Field(None, ge=0)
    employment_status: Optional[str] = None
    is_student: Optional[bool] = None
    family_size: Optional[int] = Field(None, ge=1, le=50)
    marital_status: Optional[str] = None
    owns_agricultural_land: Optional[bool] = None
    land_area_acres: Optional[float] = Field(None, ge=0)
    owns_business: Optional[bool] = None
    is_shg_member: Optional[bool] = None
    first_generation_graduate: Optional[bool] = None
    owns_house: Optional[bool] = None
    has_bpl_card: Optional[bool] = None
    existing_benefits: list[str] = Field(default_factory=list)
    social_category: Optional[str] = None
    has_disability: Optional[bool] = None
    disability_percentage: Optional[int] = Field(None, ge=0, le=100)
    extra_attributes: dict[str, Any] = Field(default_factory=dict)


class ProfileOut(ProfileBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    user_id: str
    profile_completion_pct: int
    updated_at: datetime


class ConsentUpdate(BaseModel):
    consent_type: str
    granted: bool
    purpose_text: str = "Citizen consent for processing requested information in JanMitra AI."


class ConsentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    consent_type: str
    granted: bool
    purpose_text: str
    policy_version: str
    granted_at: Optional[datetime] = None
    revoked_at: Optional[datetime] = None


# ------------------------------------------------------------------
# Family & Household Schemas
# ------------------------------------------------------------------
class FamilyMemberIn(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=200)
    relationship_type: str
    age: Optional[int] = Field(None, ge=0, le=125)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    occupation: Optional[str] = None
    education_level: Optional[str] = None
    is_student: Optional[bool] = None
    employment_status: Optional[str] = None
    annual_income: Optional[int] = Field(None, ge=0)
    first_generation_graduate: Optional[bool] = None
    owns_agricultural_land: Optional[bool] = None
    owns_business: Optional[bool] = None
    is_shg_member: Optional[bool] = None
    social_category: Optional[str] = None
    has_disability: Optional[bool] = None
    disability_percentage: Optional[int] = Field(None, ge=0, le=100)
    consent_confirmed: bool = True
    attributes: dict[str, Any] = Field(default_factory=dict)


class FamilyMemberOut(FamilyMemberIn):
    model_config = ConfigDict(from_attributes=True)
    id: str
    owner_user_id: str
    created_at: datetime


# ------------------------------------------------------------------
# Scheme Schemas
# ------------------------------------------------------------------
class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    slug: str
    name: str
    name_ta: Optional[str] = None
    name_hi: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None


class SchemeBenefitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    benefit_title: str
    benefit_type: str
    amount_inr: Optional[int] = None
    frequency: Optional[str] = None
    description: str


class RequiredDocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    doc_type: str
    doc_name: str
    is_mandatory: bool
    issuing_authority: Optional[str] = None
    notes: Optional[str] = None


class SchemeSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    scheme_code: str
    name: str
    name_ta: Optional[str] = None
    name_hi: Optional[str] = None
    short_description: str
    government_level: str
    applicable_state: str
    ministry: Optional[str] = None
    department: Optional[str] = None
    benefit_type: str
    financial_benefit_summary: Optional[str] = None
    target_beneficiaries: list[str] = Field(default_factory=list)
    application_mode: str
    official_application_url: Optional[str] = None
    closing_date: Optional[date] = None
    status: str
    verification_status: str
    is_demo: bool
    last_verified_date: Optional[date] = None
    version_number: int
    categories: list[CategoryOut] = Field(default_factory=list)


class SchemeDetailOut(SchemeSummaryOut):
    description: str
    applicable_districts: list[str] = Field(default_factory=list)
    non_financial_benefits: list[str] = Field(default_factory=list)
    eligibility_summary: Optional[str] = None
    exclusions: list[str] = Field(default_factory=list)
    mutually_exclusive_with: list[str] = Field(default_factory=list)
    application_procedure: list[str] = Field(default_factory=list)
    official_reference_url: Optional[str] = None
    official_contact: Optional[str] = None
    faqs: list[dict[str, Any]] = Field(default_factory=list)
    opening_date: Optional[date] = None
    effective_date: Optional[date] = None
    source_citations: list[dict[str, Any]] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    benefits: list[SchemeBenefitOut] = Field(default_factory=list)
    required_documents: list[RequiredDocumentOut] = Field(default_factory=list)
    active_rule: Optional[dict[str, Any]] = None


class SchemeCreateIn(BaseModel):
    scheme_code: str
    name: str
    name_ta: Optional[str] = None
    name_hi: Optional[str] = None
    short_description: str
    description: str
    government_level: str = Field(..., pattern="^(central|state)$")
    applicable_state: str = "All India"
    ministry: Optional[str] = None
    department: Optional[str] = None
    benefit_type: str = "financial"
    financial_benefit_summary: Optional[str] = None
    target_beneficiaries: list[str] = Field(default_factory=list)
    eligibility_summary: Optional[str] = None
    exclusions: list[str] = Field(default_factory=list)
    application_procedure: list[str] = Field(default_factory=list)
    application_mode: str = "online"
    official_application_url: Optional[str] = None
    official_reference_url: Optional[str] = None
    official_contact: Optional[str] = None
    closing_date: Optional[date] = None
    status: str = "active"
    verification_status: str = "pending_review"
    is_demo: bool = False
    category_slugs: list[str] = Field(default_factory=list)
    required_documents: list[dict[str, Any]] = Field(default_factory=list)


class SchemeRuleIn(BaseModel):
    rule_name: str
    rule_json: dict[str, Any]
    exclusion_rule_json: Optional[dict[str, Any]] = None
    reference_date: Optional[date] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    source_clause: Optional[str] = None
    notes: Optional[str] = None


# ------------------------------------------------------------------
# Eligibility & Recommendations
# ------------------------------------------------------------------
class EligibilityCheckRequest(BaseModel):
    profile: dict[str, Any] = Field(default_factory=dict)
    scheme_ids: Optional[list[str]] = None
    save_assessment: bool = True
    use_saved_profile: bool = True
    family_member_id: Optional[str] = None
    reference_date: Optional[date] = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: Optional[str] = None
    language: Optional[str] = None  # en | ta | hi | auto
    profile_override: Optional[dict[str, Any]] = None


class ApplicationIn(BaseModel):
    scheme_id: str
    family_member_id: Optional[str] = None
    status: str = "interested"
    reference_number: Optional[str] = None
    deadline_date: Optional[date] = None
    notes: Optional[str] = None


class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    reference_number: Optional[str] = None
    deadline_date: Optional[date] = None
    checklist_json: Optional[list[dict[str, Any]]] = None
    notes: Optional[str] = None


class NotificationPreferenceIn(BaseModel):
    in_app_enabled: bool = True
    email_enabled: bool = False
    browser_push_enabled: bool = False
    deadline_alerts: bool = True
    policy_change_alerts: bool = True
    new_scheme_alerts: bool = True
    document_alerts: bool = True


class FeedbackIn(BaseModel):
    scheme_id: Optional[str] = None
    feedback_type: str = "general"
    subject: str = Field(..., min_length=2, max_length=255)
    description: str = Field(..., min_length=5, max_length=4000)
    rating: Optional[int] = Field(None, ge=1, le=5)


class PolicyUpdateIn(BaseModel):
    scheme_id: str
    source_document_title: str
    proposed_text: str
    proposed_changes_json: dict[str, Any] = Field(default_factory=dict)
    effective_date: Optional[date] = None


class PolicyReviewIn(BaseModel):
    decision: str = Field(..., pattern="^(approved|rejected|rolled_back)$")
    review_notes: Optional[str] = None


class VoiceSynthesizeIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    language: str = Field(default="en", pattern="^(en|ta|hi)$")
