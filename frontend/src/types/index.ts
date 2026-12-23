export type LangCode = "en" | "ta" | "hi";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "guest" | "citizen" | "admin";
  preferred_language: LangCode;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface Category {
  id: string;
  slug: string;
  name: string;
  name_ta?: string;
  name_hi?: string;
  description?: string;
  icon?: string;
}

export interface SchemeSummary {
  id: string;
  scheme_code: string;
  name: string;
  name_ta?: string;
  name_hi?: string;
  short_description: string;
  government_level: "central" | "state";
  applicable_state: string;
  ministry?: string;
  department?: string;
  benefit_type: string;
  financial_benefit_summary?: string;
  target_beneficiaries: string[];
  application_mode: string;
  official_application_url?: string;
  closing_date?: string | null;
  status: string;
  verification_status: string;
  is_demo: boolean;
  last_verified_date?: string | null;
  version_number: number;
  categories: Category[];
}

export interface ConditionResult {
  field: string;
  label: string;
  operator: string;
  expected: unknown;
  expected_text: string;
  actual: unknown;
  status: "PASS" | "FAIL" | "UNKNOWN" | "REVIEW";
  description: string;
  explanation: string;
  source_clause?: string;
}

export interface EligibilityResultItem {
  scheme_id: string;
  scheme_code: string;
  scheme_name: string;
  government_level: string;
  applicable_state: string;
  financial_benefit_summary?: string;
  official_application_url?: string;
  is_demo: boolean;
  verification_status: string;
  outcome:
    | "MEETS_RECORDED_CRITERIA"
    | "DOES_NOT_MEET_RECORDED_CRITERIA"
    | "ADDITIONAL_INFORMATION_REQUIRED"
    | "MANUAL_REVIEW_REQUIRED";
  rule_version: number;
  reference_date: string;
  condition_breakdown: ConditionResult[];
  missing_fields: string[];
  conflicts: string[];
  explanation: string;
  next_action: string;
}
