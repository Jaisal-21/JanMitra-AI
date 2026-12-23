"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, Bookmark, CheckCircle2, ExternalLink, FileText, ListPlus, ShieldAlert } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { VerificationBadge } from "@/components/OutcomeBadge";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";

const FIELD_LABELS: Record<string, string> = {
  age: "Applicant age",
  gender: "Gender",
  state: "State of residence",
  district: "District",
  residence_type: "Area of residence",
  occupation: "Primary occupation",
  education_level: "Education level",
  academic_year: "Academic year",
  education_stream: "Education stream",
  annual_family_income: "Annual family income",
  annual_household_income: "Annual household income",
  annual_income: "Individual annual income",
  employment_status: "Employment status",
  is_student: "Currently enrolled student",
  family_size: "Family size",
  marital_status: "Marital status",
  owns_agricultural_land: "Owns cultivable agricultural land",
  land_area_acres: "Agricultural land area",
  owns_business: "Owns or runs a small business",
  is_shg_member: "Member of a Self-Help Group (SHG)",
  first_generation_graduate: "First-generation graduate in family",
  social_category: "Social category (with consent)",
  has_disability: "Person with disability (with consent)",
  disability_percentage: "Disability percentage",
  has_bpl_card: "Holds a BPL / Priority ration card",
  owns_house: "Owns a pucca (permanent) house",
  existing_benefits: "Existing government benefits",
};

function formatCurrencyIfIncome(field: string, val: unknown): string {
  if (typeof val === "number" && field.includes("income")) {
    return `₹${val.toLocaleString("en-IN")}`;
  }
  if (field === "land_area_acres") return `${val} acre(s)`;
  if (field === "disability_percentage") return `${val}%`;
  return String(val);
}

function formatLeafRule(node: any): string {
  if (node.description) return node.description;
  const field = node.field || "";
  const label = FIELD_LABELS[field] || field.replace(/_/g, " ");
  const op = node.operator;
  const val = node.value;

  if (op === "equals") {
    if (val === true) return `${label}: Yes`;
    if (val === false) return `${label}: No`;
    return `${label} must be ${formatCurrencyIfIncome(field, val)}`;
  }
  if (op === "not_equals") return `${label} must not be ${formatCurrencyIfIncome(field, val)}`;
  if (op === "less_than") return `${label} must be below ${formatCurrencyIfIncome(field, val)}`;
  if (op === "less_than_or_equal") return `${label} must be at most ${formatCurrencyIfIncome(field, val)}`;
  if (op === "greater_than") return `${label} must be above ${formatCurrencyIfIncome(field, val)}`;
  if (op === "greater_than_or_equal") return `${label} must be at least ${formatCurrencyIfIncome(field, val)}`;
  if (op === "between" && Array.isArray(val) && val.length === 2) {
    return `${label} must be between ${val[0]} and ${val[1]}${field === "age" ? " years" : ""}`;
  }
  if (op === "in" && Array.isArray(val)) return `${label} must be one of: ${val.join(", ")}`;
  if (op === "not_in" && Array.isArray(val)) return `${label} must not be: ${val.join(", ")}`;
  if (op === "exists") return `${label} must be provided`;
  return `${label} (${op} ${String(val)})`;
}

function RuleChecklist({
  node,
  depth = 0,
  allText,
  anyText,
  notText,
}: {
  node: any;
  depth?: number;
  allText: string;
  anyText: string;
  notText: string;
}) {
  if (!node) return null;
  const op = String(node.operator || "").toUpperCase();

  if (op === "AND" || op === "OR") {
    const conditions: any[] = node.conditions || [];
    return (
      <div className={depth > 0 ? "pl-4 border-l-2 border-slate-200 dark:border-slate-700 mt-1.5 space-y-1.5" : "space-y-2"}>
        <p className="text-[11px] font-bold uppercase tracking-wide text-slate-500">
          {op === "AND" ? allText : anyText}
        </p>
        <ul className="space-y-2">
          {conditions.map((c, idx) => {
            const childOp = String(c.operator || "").toUpperCase();
            if (childOp === "AND" || childOp === "OR" || childOp === "NOT") {
              return (
                <li key={idx}>
                  <RuleChecklist node={c} depth={depth + 1} allText={allText} anyText={anyText} notText={notText} />
                </li>
              );
            }
            return (
              <li key={idx} className="flex items-start gap-2.5 text-xs text-slate-700 dark:text-slate-200">
                <CheckCircle2 className="h-4 w-4 text-emeraldBrand shrink-0 mt-0.5" aria-hidden="true" />
                <span>{formatLeafRule(c)}</span>
              </li>
            );
          })}
        </ul>
      </div>
    );
  }

  if (op === "NOT") {
    const inner = node.condition || (node.conditions && node.conditions[0]);
    return (
      <div className="flex items-start gap-2.5 text-xs text-slate-700 dark:text-slate-200">
        <ShieldAlert className="h-4 w-4 text-amber-600 shrink-0 mt-0.5" aria-hidden="true" />
        <span>{notText} {inner ? formatLeafRule(inner) : ""}</span>
      </div>
    );
  }

  return (
    <div className="flex items-start gap-2.5 text-xs text-slate-700 dark:text-slate-200">
      <CheckCircle2 className="h-4 w-4 text-emeraldBrand shrink-0 mt-0.5" aria-hidden="true" />
      <span>{formatLeafRule(node)}</span>
    </div>
  );
}

export default function SchemeDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { user, lang } = useApp();
  const [scheme, setScheme] = useState<any>(null);
  const [msg, setMsg] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    apiFetch(`/schemes/${id}`)
      .then(setScheme)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [id]);

  const handleSave = async () => {
    if (!user) return setMsg(tr(lang, "signin_save"));
    try {
      await apiFetch(`/schemes/${scheme.id}/save`, { method: "POST" });
      setMsg(tr(lang, "saved_ok"));
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const handleTrack = async () => {
    if (!user) return setMsg(tr(lang, "signin_track"));
    try {
      await apiFetch("/applications/", {
        method: "POST",
        body: JSON.stringify({ scheme_id: scheme.id, status: "collecting_documents" }),
      });
      setMsg(tr(lang, "tracked_ok"));
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  if (loading) {
    return (
      <AppShell hideSidebarWhenGuest>
        <div className="card p-8 text-sm">{tr(lang, "loading_scheme")}</div>
      </AppShell>
    );
  }
  if (!scheme) {
    return (
      <AppShell hideSidebarWhenGuest>
        <div className="card p-8 text-sm">{tr(lang, "scheme_not_found")}</div>
      </AppShell>
    );
  }

  const displayName =
    lang === "ta" && scheme.name_ta ? scheme.name_ta : lang === "hi" && scheme.name_hi ? scheme.name_hi : scheme.name;

  return (
    <AppShell hideSidebarWhenGuest>
      <div className="space-y-6">
        <Link href="/schemes" className="inline-flex items-center gap-1.5 text-xs font-semibold text-secondary hover:underline">
          <ArrowLeft className="h-3.5 w-3.5" /> {tr(lang, "back_to_schemes")}
        </Link>

        <div className="card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 flex-wrap">
              <VerificationBadge isDemo={scheme.is_demo} status={scheme.verification_status} />
              <span className="text-xs font-mono text-slate-500">{scheme.scheme_code} · v{scheme.version_number}</span>
            </div>
            <span className={`text-xs font-bold uppercase px-2.5 py-1 rounded-full ${scheme.status === "expired" ? "bg-red-100 text-red-700" : "bg-emerald-50 text-emerald-800"}`}>
              {scheme.status}
            </span>
          </div>

          <h1 className="text-2xl font-bold text-navy dark:text-white">{displayName}</h1>
          {lang !== "en" && scheme.name !== displayName && (
            <p className="text-sm text-slate-500">{scheme.name}</p>
          )}
          <p className="text-sm leading-relaxed text-slate-700 dark:text-slate-300">{scheme.description}</p>

          {msg && <div className="rounded-xl bg-blue-50 border border-blue-200 px-4 py-2.5 text-xs text-blue-800">{msg}</div>}

          <div className="flex flex-wrap gap-3 pt-2">
            <button onClick={handleSave} className="btn-outline !text-xs"><Bookmark className="h-4 w-4" /> {tr(lang, "save_scheme")}</button>
            <button onClick={handleTrack} className="btn-primary !text-xs"><ListPlus className="h-4 w-4" /> {tr(lang, "track_app")}</button>
            <Link href="/eligibility" className="btn-accent !text-xs"><CheckCircle2 className="h-4 w-4" /> {tr(lang, "check_my_elig")}</Link>
            {scheme.official_application_url && (
              <a href={scheme.official_application_url} target="_blank" rel="noopener noreferrer" className="btn-outline !text-xs">
                {tr(lang, "official_portal")} <ExternalLink className="h-3.5 w-3.5" />
              </a>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card p-5 space-y-3">
            <h2 className="font-bold text-sm">{tr(lang, "benefits_jur")}</h2>
            <p className="text-xs text-slate-600 dark:text-slate-300"><strong>{tr(lang, "benefit_summary")}</strong> {scheme.financial_benefit_summary || "—"}</p>
            <p className="text-xs text-slate-600 dark:text-slate-300"><strong>{tr(lang, "gov_level")}</strong> {scheme.government_level.toUpperCase()} ({scheme.applicable_state})</p>
            <p className="text-xs text-slate-600 dark:text-slate-300"><strong>{tr(lang, "ministry_dept")}</strong> {scheme.ministry || "—"} / {scheme.department || "—"}</p>
            <p className="text-xs text-slate-600 dark:text-slate-300"><strong>{tr(lang, "app_mode")}</strong> {scheme.application_mode}</p>
            {scheme.closing_date && <p className="text-xs text-amber-700 font-semibold">{tr(lang, "closing_date")} {scheme.closing_date}</p>}
          </div>

          <div className="card p-5 space-y-3">
            <h2 className="font-bold text-sm flex items-center gap-1.5"><FileText className="h-4 w-4 text-secondary" /> {tr(lang, "required_docs")}</h2>
            {(scheme.required_documents || []).length === 0 ? (
              <p className="text-xs text-slate-500">{tr(lang, "no_mandatory_docs")}</p>
            ) : (
              <ul className="space-y-2 text-xs">
                {scheme.required_documents.map((d: any) => (
                  <li key={d.id} className="rounded-lg border border-slate-100 dark:border-slate-800 px-3 py-2 flex justify-between gap-2">
                    <span className="font-medium">{d.doc_name}</span>
                    <span className={d.is_mandatory ? "text-red-600 font-semibold" : "text-slate-400"}>
                      {d.is_mandatory ? tr(lang, "mandatory") : tr(lang, "optional")}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        <div className="card p-5 space-y-3">
          <h2 className="font-bold text-sm">{tr(lang, "app_procedure")}</h2>
          <ol className="list-decimal list-inside space-y-1.5 text-xs text-slate-700 dark:text-slate-300">
            {(scheme.application_procedure || ["Visit the official portal for verified application instructions."]).map((step: string, i: number) => (
              <li key={i}>{step}</li>
            ))}
          </ol>
        </div>

        {scheme.active_rule && (
          <div className="card p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="font-bold text-sm text-navy dark:text-blue-200">
                  {tr(lang, "elig_checklist")} (v{scheme.active_rule.rule_version})
                </h2>
                <p className="text-[11px] text-slate-500">{tr(lang, "elig_checklist_sub")}</p>
              </div>
              <span className="badge-pass !text-[10px]">{tr(lang, "verified_format")}</span>
            </div>

            <div className="rounded-xl border border-slate-200/80 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 p-4 space-y-3">
              <RuleChecklist
                node={scheme.active_rule.rule_json}
                allText={tr(lang, "all_must_apply")}
                anyText={tr(lang, "any_must_apply")}
                notText={tr(lang, "must_not_satisfy")}
              />
              {scheme.active_rule.exclusion_rule_json && (
                <div className="pt-3 border-t border-slate-200 dark:border-slate-800 space-y-1.5">
                  <p className="text-[11px] font-bold uppercase tracking-wide text-red-700 dark:text-red-400 flex items-center gap-1">
                    <ShieldAlert className="h-3.5 w-3.5" /> {tr(lang, "exclusions_title")}
                  </p>
                  <RuleChecklist
                    node={scheme.active_rule.exclusion_rule_json}
                    depth={1}
                    allText={tr(lang, "all_must_apply")}
                    anyText={tr(lang, "any_must_apply")}
                    notText={tr(lang, "must_not_satisfy")}
                  />
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
