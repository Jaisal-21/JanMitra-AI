from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Optional

# The four canonical outcomes required by JanMitra AI.
MEETS_RECORDED_CRITERIA = "MEETS_RECORDED_CRITERIA"
DOES_NOT_MEET_RECORDED_CRITERIA = "DOES_NOT_MEET_RECORDED_CRITERIA"
ADDITIONAL_INFORMATION_REQUIRED = "ADDITIONAL_INFORMATION_REQUIRED"
MANUAL_REVIEW_REQUIRED = "MANUAL_REVIEW_REQUIRED"

# Human-readable labels for condition explanations.
FIELD_LABELS: dict[str, str] = {
    "age": "Applicant Age",
    "gender": "Gender",
    "state": "State of Residence",
    "district": "District",
    "residence_type": "Residence Area (Rural/Urban)",
    "occupation": "Occupation",
    "education_level": "Educational Qualification",
    "academic_year": "Academic Year",
    "education_stream": "Education Stream",
    "annual_family_income": "Annual Family Income (INR)",
    "annual_household_income": "Annual Household Income (INR)",
    "annual_income": "Individual Annual Income (INR)",
    "employment_status": "Employment Status",
    "is_student": "Student Status",
    "family_size": "Family Size",
    "marital_status": "Marital Status",
    "owns_agricultural_land": "Agricultural Land Ownership",
    "land_area_acres": "Agricultural Land Area (acres)",
    "owns_business": "Business Ownership",
    "is_shg_member": "Self-Help Group Membership",
    "first_generation_graduate": "First-Generation Graduate",
    "social_category": "Social Category",
    "has_disability": "Person with Disability",
    "disability_percentage": "Disability Percentage (%)",
    "has_bpl_card": "BPL / Priority Ration Card",
    "owns_house": "Owns Pucca House",
    "existing_benefits": "Existing Government Benefits",
}


def compute_age(dob_value: Any, reference_date: date) -> Optional[int]:
    if dob_value is None:
        return None
    if isinstance(dob_value, str):
        try:
            dob = datetime.strptime(dob_value[:10], "%Y-%m-%d").date()
        except ValueError:
            return None
    elif isinstance(dob_value, datetime):
        dob = dob_value.date()
    elif isinstance(dob_value, date):
        dob = dob_value
    else:
        return None
    years = reference_date.year - dob.year
    if (reference_date.month, reference_date.day) < (dob.month, dob.day):
        years -= 1
    return years


def normalize_profile(profile: dict[str, Any], reference_date: Optional[date] = None) -> tuple[dict[str, Any], list[str]]:
    """
    Normalize profile fields, derive age on reference_date if DOB is supplied,
    and detect contradictory information (e.g., age vs date_of_birth mismatch,
    student status conflict, negative income).
    """
    ref = reference_date or date.today()
    norm = dict(profile or {})
    conflicts: list[str] = []

    # Derive age from date_of_birth on the official reference date.
    if norm.get("date_of_birth") is not None:
        derived_age = compute_age(norm["date_of_birth"], ref)
        if derived_age is not None:
            if norm.get("age") is not None:
                try:
                    provided_age = int(norm["age"])
                    if abs(provided_age - derived_age) > 1:
                        conflicts.append(
                            f"Provided age ({provided_age}) conflicts with date of birth ({norm['date_of_birth']}, age {derived_age} on {ref.isoformat()})."
                        )
                except (TypeError, ValueError):
                    conflicts.append("Provided age is not a valid number.")
            norm["age"] = derived_age

    # Normalize annual_family_income / household income fallback.
    if norm.get("annual_family_income") is None and norm.get("annual_household_income") is not None:
        norm["annual_family_income"] = norm["annual_household_income"]
    if norm.get("annual_household_income") is None and norm.get("annual_family_income") is not None:
        norm["annual_household_income"] = norm["annual_family_income"]

    # Check income validity.
    for inc_key in ("annual_family_income", "annual_household_income", "annual_income"):
        val = norm.get(inc_key)
        if val is not None:
            try:
                num = float(val)
                if num < 0:
                    conflicts.append(f"{FIELD_LABELS.get(inc_key, inc_key)} cannot be negative ({val}).")
            except (TypeError, ValueError):
                conflicts.append(f"{FIELD_LABELS.get(inc_key, inc_key)} must be a valid number.")

    # Check student consistency.
    occ = str(norm.get("occupation", "")).strip().lower()
    if occ == "student" and norm.get("is_student") is False:
        conflicts.append("Occupation is listed as 'student' but student status is set to false.")
    if occ == "student" and norm.get("is_student") is None:
        norm["is_student"] = True

    # Normalize string casing safely for comparisons without mutating display names.
    if norm.get("state") == "All India":
        pass

    return norm, conflicts


def _norm_cmp(val: Any) -> Any:
    if isinstance(val, str):
        return val.strip().lower()
    return val


def _format_expected(operator: str, value: Any) -> str:
    op_map = {
        "equals": f"must be {value}",
        "not_equals": f"must not be {value}",
        "greater_than": f"must be greater than {value}",
        "greater_than_or_equal": f"must be at least {value}",
        "less_than": f"must be less than {value}",
        "less_than_or_equal": f"must be at most {value}",
        "between": f"must be between {value[0]} and {value[1]}" if isinstance(value, (list, tuple)) and len(value) == 2 else f"between {value}",
        "in": f"must be one of {value}",
        "not_in": f"must not be in {value}",
        "exists": "must be provided",
        "contains": f"must include {value}",
    }
    return op_map.get(operator, f"{operator} {value}")


@dataclass
class LeafResult:
    field: str
    label: str
    operator: str
    expected: Any
    actual: Any
    status: str  # PASS | FAIL | UNKNOWN | REVIEW
    description: str
    explanation: str
    source_clause: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "field": self.field,
            "label": self.label,
            "operator": self.operator,
            "expected": self.expected,
            "expected_text": _format_expected(self.operator, self.expected),
            "actual": self.actual,
            "status": self.status,
            "description": self.description,
            "explanation": self.explanation,
            "source_clause": self.source_clause,
        }


@dataclass
class AssessmentOutput:
    scheme_code: str
    outcome: str
    rule_version: int
    reference_date: str
    conditions: list[dict[str, Any]] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    explanation: str = ""
    next_action: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "scheme_code": self.scheme_code,
            "outcome": self.outcome,
            "rule_version": self.rule_version,
            "reference_date": self.reference_date,
            "condition_breakdown": self.conditions,
            "missing_fields": self.missing_fields,
            "conflicts": self.conflicts,
            "explanation": self.explanation,
            "next_action": self.next_action,
        }


def _eval_leaf(node: dict[str, Any], profile: dict[str, Any], source_clause: Optional[str] = None) -> LeafResult:
    fname = node["field"]
    op = node["operator"]
    expected = node.get("value")
    desc = node.get("description") or f"{FIELD_LABELS.get(fname, fname)} {_format_expected(op, expected)}"
    label = FIELD_LABELS.get(fname, fname.replace("_", " ").title())
    clause = node.get("source_clause") or source_clause

    actual = profile.get(fname)

    # Special operator: exists
    if op == "exists":
        want = bool(expected) if expected is not None else True
        present = actual is not None and actual != ""
        passed = present == want
        return LeafResult(
            field=fname, label=label, operator=op, expected=want, actual=actual,
            status="PASS" if passed else "UNKNOWN" if want else "FAIL",
            description=desc,
            explanation=f"{label} is {'provided' if present else 'not yet provided'}.",
            source_clause=clause,
        )

    # Missing value is NEVER treated as automatically false!
    if actual is None or (isinstance(actual, str) and actual.strip() == ""):
        return LeafResult(
            field=fname, label=label, operator=op, expected=expected, actual=None,
            status="UNKNOWN",
            description=desc,
            explanation=f"{label} is missing. Please provide this information to verify the requirement ({_format_expected(op, expected)}).",
            source_clause=clause,
        )

    try:
        if op == "equals":
            passed = _norm_cmp(actual) == _norm_cmp(expected)
        elif op == "not_equals":
            passed = _norm_cmp(actual) != _norm_cmp(expected)
        elif op == "greater_than":
            passed = float(actual) > float(expected)
        elif op == "greater_than_or_equal":
            passed = float(actual) >= float(expected)
        elif op == "less_than":
            passed = float(actual) < float(expected)
        elif op == "less_than_or_equal":
            passed = float(actual) <= float(expected)
        elif op == "between":
            lo, hi = float(expected[0]), float(expected[1])
            passed = lo <= float(actual) <= hi
        elif op == "in":
            norm_list = [_norm_cmp(x) for x in (expected or [])]
            if isinstance(actual, list):
                passed = any(_norm_cmp(a) in norm_list for a in actual)
            else:
                passed = _norm_cmp(actual) in norm_list
        elif op == "not_in":
            norm_list = [_norm_cmp(x) for x in (expected or [])]
            if isinstance(actual, list):
                passed = all(_norm_cmp(a) not in norm_list for a in actual)
            else:
                passed = _norm_cmp(actual) not in norm_list
        elif op == "contains":
            if isinstance(actual, list):
                passed = _norm_cmp(expected) in [_norm_cmp(a) for a in actual]
            else:
                passed = str(expected).lower() in str(actual).lower()
        else:
            return LeafResult(
                field=fname, label=label, operator=op, expected=expected, actual=actual,
                status="REVIEW",
                description=desc,
                explanation=f"Unsupported rule operator '{op}' requires manual review.",
                source_clause=clause,
            )
    except (TypeError, ValueError, IndexError):
        return LeafResult(
            field=fname, label=label, operator=op, expected=expected, actual=actual,
            status="REVIEW",
            description=desc,
            explanation=f"Could not compare provided value '{actual}' with expected requirement '{expected}'. Manual review required.",
            source_clause=clause,
        )

    status = "PASS" if passed else "FAIL"
    explanation = (
        f"Requirement met: provided {label.lower()} ({actual}) satisfies '{_format_expected(op, expected)}'."
        if passed
        else f"Requirement not met: provided {label.lower()} ({actual}) does not satisfy '{_format_expected(op, expected)}'."
    )
    return LeafResult(
        field=fname, label=label, operator=op, expected=expected, actual=actual,
        status=status, description=desc, explanation=explanation, source_clause=clause,
    )


def _eval_node(
    node: dict[str, Any],
    profile: dict[str, Any],
    leaves: list[LeafResult],
    source_clause: Optional[str] = None,
) -> str:
    """
    Three-valued Kleene logic (+ REVIEW):
    Returns PASS | FAIL | UNKNOWN | REVIEW.
    """
    if not node:
        return "PASS"

    op = str(node.get("operator", "")).upper()

    if op in ("AND", "OR"):
        children = node.get("conditions", [])
        if not children:
            return "PASS"
        sub_results = [_eval_node(c, profile, leaves, node.get("source_clause") or source_clause) for c in children]
        if op == "AND":
            if "FAIL" in sub_results:
                return "FAIL"
            if "REVIEW" in sub_results:
                return "REVIEW"
            if "UNKNOWN" in sub_results:
                return "UNKNOWN"
            return "PASS"
        else:  # OR
            if "PASS" in sub_results:
                return "PASS"
            if "REVIEW" in sub_results:
                return "REVIEW"
            if "UNKNOWN" in sub_results:
                return "UNKNOWN"
            return "FAIL"

    if op == "NOT":
        inner = node.get("condition")
        if inner is None and node.get("conditions"):
            inner = node["conditions"][0]
        if not inner:
            return "PASS"
        inner_res = _eval_node(inner, profile, leaves, node.get("source_clause") or source_clause)
        if inner_res == "PASS":
            return "FAIL"
        if inner_res == "FAIL":
            return "PASS"
        return inner_res

    leaf = _eval_leaf(node, profile, source_clause)
    leaves.append(leaf)
    return leaf.status


def evaluate_scheme_eligibility(
    *,
    scheme_code: str,
    rule_json: Optional[dict[str, Any]],
    profile: dict[str, Any],
    rule_version: int = 1,
    exclusion_rule_json: Optional[dict[str, Any]] = None,
    mutually_exclusive_with: Optional[list[str]] = None,
    scheme_status: str = "active",
    closing_date: Optional[date] = None,
    effective_from: Optional[date] = None,
    effective_to: Optional[date] = None,
    reference_date: Optional[date] = None,
    source_clause: Optional[str] = None,
) -> AssessmentOutput:
    """
    Deterministically evaluate a citizen profile against a scheme's structured JSON rule.
    Guarantees:
      - Missing information NEVER becomes FAIL.
      - Contradictory/invalid data triggers MANUAL_REVIEW_REQUIRED.
      - Expired schemes or out-of-window rules are clearly flagged.
      - Output is never presented as guaranteed government approval.
    """
    ref = reference_date or date.today()
    norm_profile, conflicts = normalize_profile(profile, ref)

    # Check scheme status / expiry first.
    if scheme_status in ("expired", "archived") or (closing_date and closing_date < ref):
        return AssessmentOutput(
            scheme_code=scheme_code,
            outcome=DOES_NOT_MEET_RECORDED_CRITERIA,
            rule_version=rule_version,
            reference_date=ref.isoformat(),
            conditions=[
                LeafResult(
                    field="scheme_status",
                    label="Scheme Application Window",
                    operator="equals",
                    expected="active",
                    actual="expired" if (closing_date and closing_date < ref) else scheme_status,
                    status="FAIL",
                    description="Scheme must currently be open for applications.",
                    explanation=f"This scheme is closed or expired as of {ref.isoformat()}" + (f" (closing date: {closing_date.isoformat()})." if closing_date else "."),
                    source_clause=source_clause,
                ).to_dict()
            ],
            conflicts=conflicts,
            explanation="This scheme is currently closed or expired based on recorded dates.",
            next_action="Check the official portal for the next application cycle or explore active alternatives.",
        )

    if effective_from and ref < effective_from:
        return AssessmentOutput(
            scheme_code=scheme_code,
            outcome=MANUAL_REVIEW_REQUIRED,
            rule_version=rule_version,
            reference_date=ref.isoformat(),
            conflicts=conflicts,
            explanation=f"This rule version is not yet effective until {effective_from.isoformat()}.",
            next_action="Confirm applicable effective dates on the official department notification.",
        )
    if effective_to and ref > effective_to:
        return AssessmentOutput(
            scheme_code=scheme_code,
            outcome=MANUAL_REVIEW_REQUIRED,
            rule_version=rule_version,
            reference_date=ref.isoformat(),
            conflicts=conflicts,
            explanation=f"This rule version ended on {effective_to.isoformat()} and needs updated verification.",
            next_action="Review the latest official government order before applying.",
        )

    if not rule_json:
        return AssessmentOutput(
            scheme_code=scheme_code,
            outcome=MANUAL_REVIEW_REQUIRED,
            rule_version=rule_version,
            reference_date=ref.isoformat(),
            conflicts=conflicts,
            explanation="No structured eligibility rule is published for this scheme yet. Manual verification is required.",
            next_action="Read the official scheme guidelines and confirm eligibility with the concerned department.",
        )

    if conflicts:
        return AssessmentOutput(
            scheme_code=scheme_code,
            outcome=MANUAL_REVIEW_REQUIRED,
            rule_version=rule_version,
            reference_date=ref.isoformat(),
            conflicts=conflicts,
            explanation="Conflicting or invalid information was detected in the profile: " + " ".join(conflicts),
            next_action="Correct the conflicting profile fields and re-run the eligibility check.",
        )

    leaves: list[LeafResult] = []
    main_status = _eval_node(rule_json, norm_profile, leaves, source_clause)

    # Check exclusion rules if main criteria didn't fail outright.
    exclusion_leaves: list[LeafResult] = []
    excluded = False
    if exclusion_rule_json:
        excl_status = _eval_node(exclusion_rule_json, norm_profile, exclusion_leaves, "Exclusion Clause")
        if excl_status == "PASS":
            excluded = True
            for el in exclusion_leaves:
                el.description = f"[EXCLUSION] {el.description}"
                el.explanation = f"Exclusion condition triggered: {el.explanation}"
                el.status = "FAIL"
        elif excl_status == "UNKNOWN":
            for el in exclusion_leaves:
                el.description = f"[EXCLUSION CHECK] {el.description}"
        leaves.extend(exclusion_leaves)

    # Check mutually exclusive benefits.
    existing = norm_profile.get("existing_benefits") or []
    mutual_conflict = False
    if mutually_exclusive_with and existing:
        overlap = set(m.lower() for m in mutually_exclusive_with) & set(str(e).lower() for e in existing)
        if overlap:
            mutual_conflict = True
            leaves.append(
                LeafResult(
                    field="existing_benefits",
                    label="Mutually Exclusive Benefits",
                    operator="not_in",
                    expected=mutually_exclusive_with,
                    actual=list(overlap),
                    status="FAIL",
                    description="Applicant must not already receive a mutually exclusive benefit.",
                    explanation=f"Existing benefit(s) {', '.join(sorted(overlap))} may conflict with this scheme.",
                    source_clause="Mutual Exclusivity Clause",
                )
            )

    missing_fields = list(dict.fromkeys(l.field for l in leaves if l.status == "UNKNOWN"))

    if excluded or mutual_conflict or main_status == "FAIL":
        outcome = DOES_NOT_MEET_RECORDED_CRITERIA
        failed_labels = [l.label for l in leaves if l.status == "FAIL"]
        explanation = (
            f"Based on the recorded rule (v{rule_version}), the profile does not meet one or more criteria: "
            + ", ".join(dict.fromkeys(failed_labels))
            + ". Note: This is an informational assessment, not a final government decision."
        )
        next_action = "Review the failed condition(s) below. If any detail is incorrect, update your profile and re-check."
    elif main_status == "REVIEW":
        outcome = MANUAL_REVIEW_REQUIRED
        explanation = (
            f"Some criteria under rule v{rule_version} require manual verification against official guidelines."
        )
        next_action = "Verify the highlighted criteria directly with the concerned department or official portal."
    elif main_status == "UNKNOWN" or (missing_fields and any(l.status == "UNKNOWN" for l in leaves)):
        outcome = ADDITIONAL_INFORMATION_REQUIRED
        missing_labels = [FIELD_LABELS.get(f, f) for f in missing_fields]
        explanation = (
            f"No recorded conditions failed, but additional information is needed to complete the check: "
            + ", ".join(missing_labels)
            + "."
        )
        next_action = "Provide the missing details above to get a complete eligibility assessment."
    else:
        outcome = MEETS_RECORDED_CRITERIA
        explanation = (
            f"All recorded eligibility criteria (rule v{rule_version}) are satisfied based on your provided details. "
            "Important: This does not guarantee government approval — official verification by the concerned department applies."
        )
        next_action = "Prepare the required documents and verify all details on the official portal before applying."

    return AssessmentOutput(
        scheme_code=scheme_code,
        outcome=outcome,
        rule_version=rule_version,
        reference_date=ref.isoformat(),
        conditions=[l.to_dict() for l in leaves],
        missing_fields=missing_fields,
        conflicts=conflicts,
        explanation=explanation,
        next_action=next_action,
    )
