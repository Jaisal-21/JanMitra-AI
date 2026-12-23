"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { CheckSquare, ChevronDown, ShieldCheck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { OutcomeBadge, VerificationBadge } from "@/components/OutcomeBadge";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";
import type { EligibilityResultItem } from "@/types";

function EligibilityInner() {
  const { user, lang } = useApp();
  const searchParams = useSearchParams();
  const [form, setForm] = useState<any>({
    age: 20,
    gender: "female",
    state: "Tamil Nadu",
    residence_type: "urban",
    occupation: "student",
    education_level: "undergraduate",
    education_stream: "engineering",
    is_student: true,
    annual_family_income: "200000",
    first_generation_graduate: true,
    owns_agricultural_land: false,
    owns_business: false,
    owns_house: false,
    has_bpl_card: false,
    is_shg_member: false,
    has_disability: false,
    social_category: "",
  });

  useEffect(() => {
    const occ = searchParams.get("occupation");
    if (!occ) return;
    if (occ === "farmer") {
      setForm((p: any) => ({ ...p, occupation: "farmer", is_student: false, age: 42, owns_agricultural_land: true, residence_type: "rural", education_stream: "" }));
    } else if (occ === "student") {
      setForm((p: any) => ({ ...p, occupation: "student", is_student: true, age: 20, education_stream: "engineering", first_generation_graduate: true }));
    } else if (occ === "retired") {
      setForm((p: any) => ({ ...p, occupation: "retired", is_student: false, age: 65, education_stream: "", first_generation_graduate: false }));
    } else if (occ === "entrepreneur") {
      setForm((p: any) => ({ ...p, occupation: "entrepreneur", is_student: false, age: 32, gender: "female", owns_business: true, education_stream: "" }));
    }
  }, [searchParams]);
  const [res, setRes] = useState<any>(null);
  const [filterOutcome, setFilterOutcome] = useState("ALL");
  const [expanded, setExpanded] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const runCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload: Record<string, any> = { ...form };
      payload.age = form.age === "" ? null : Number(form.age);
      payload.annual_family_income = form.annual_family_income === "" ? null : Number(form.annual_family_income);
      if (!payload.social_category) delete payload.social_category;
      const data = await apiFetch("/eligibility/check", {
        method: "POST",
        body: JSON.stringify({
          profile: payload,
          use_saved_profile: false,
          save_assessment: Boolean(user),
        }),
      });
      setRes(data);
    } finally {
      setLoading(false);
    }
  };

  const results: EligibilityResultItem[] = (res?.results || []).filter(
    (r: EligibilityResultItem) => filterOutcome === "ALL" || r.outcome === filterOutcome
  );

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2">
            <CheckSquare className="h-6 w-6 text-emeraldBrand" /> {tr(lang, "elig_title")}
          </h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">{tr(lang, "elig_sub")}</p>
        </div>

        <form onSubmit={runCheck} className="card p-5 space-y-4">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, "lbl_age_blank")}</label>
              <input type="number" min={0} max={120} value={form.age} onChange={(e) => setForm({ ...form, age: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, "lbl_income")}</label>
              <input type="number" min={0} value={form.annual_family_income} onChange={(e) => setForm({ ...form, annual_family_income: e.target.value })} className="input-field" placeholder={tr(lang, "ph_income")} />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, "lbl_state")}</label>
              <select value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} className="input-field">
                <option value="Tamil Nadu">Tamil Nadu</option>
                <option value="Karnataka">Karnataka</option>
                <option value="Kerala">Kerala</option>
                <option value="Maharashtra">Maharashtra</option>
                <option value="Uttar Pradesh">Uttar Pradesh</option>
                <option value="Punjab">Punjab</option>
                <option value="Andhra Pradesh">Andhra Pradesh</option>
                <option value="Telangana">Telangana</option>
                <option value="Delhi">Delhi</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, "lbl_occupation")}</label>
              <select value={form.occupation} onChange={(e) => setForm({ ...form, occupation: e.target.value, is_student: e.target.value === "student" })} className="input-field">
                <option value="student">Student</option>
                <option value="farmer">Farmer</option>
                <option value="daily_wage_worker">Daily Wage Worker</option>
                <option value="entrepreneur">Entrepreneur</option>
                <option value="unemployed">Unemployed</option>
                <option value="retired">Senior / Retired</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, "lbl_gender_opt")}</label>
              <select value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })} className="input-field">
                <option value="">{tr(lang, "opt_not_specified")}</option>
                <option value="female">{tr(lang, "opt_female")}</option>
                <option value="male">{tr(lang, "opt_male")}</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, "lbl_residence")}</label>
              <select value={form.residence_type} onChange={(e) => setForm({ ...form, residence_type: e.target.value })} className="input-field">
                <option value="urban">{tr(lang, "opt_urban")}</option>
                <option value="rural">{tr(lang, "opt_rural")}</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, "lbl_edu_stream")}</label>
              <select value={form.education_stream} onChange={(e) => setForm({ ...form, education_stream: e.target.value })} className="input-field">
                <option value="engineering">Engineering</option>
                <option value="diploma">Diploma</option>
                <option value="arts_science">Arts / Science</option>
                <option value="">None / Other</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, "lbl_social_cat")}</label>
              <select value={form.social_category} onChange={(e) => setForm({ ...form, social_category: e.target.value })} className="input-field">
                <option value="">{tr(lang, "opt_prefer_not")}</option>
                <option value="General">General</option>
                <option value="BC">BC</option>
                <option value="MBC">MBC</option>
                <option value="OBC">OBC</option>
                <option value="SC">SC</option>
                <option value="ST">ST</option>
                <option value="EWS">EWS</option>
              </select>
            </div>
          </div>

          <div className="flex flex-wrap gap-3 text-xs">
            {[
              ["first_generation_graduate", tr(lang, "chk_first_grad")],
              ["owns_agricultural_land", tr(lang, "chk_farm_land")],
              ["owns_business", tr(lang, "chk_business")],
              ["has_bpl_card", tr(lang, "chk_bpl")],
              ["owns_house", tr(lang, "chk_house")],
              ["is_shg_member", tr(lang, "chk_shg")],
              ["has_disability", tr(lang, "chk_disability")],
            ].map(([k, lbl]) => (
              <label key={k} className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-slate-700 px-2.5 py-1.5 cursor-pointer">
                <input type="checkbox" checked={Boolean(form[k])} onChange={(e) => setForm({ ...form, [k]: e.target.checked })} />
                {lbl}
              </label>
            ))}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-slate-100 dark:border-slate-800">
            <span className="text-[11px] text-slate-500 flex items-center gap-1">
              <ShieldCheck className="h-3.5 w-3.5 text-emeraldBrand" />
              {user ? tr(lang, "user_persist") : tr(lang, "guest_no_persist")}
            </span>
            <button type="submit" disabled={loading} className="btn-primary">
              {loading ? tr(lang, "btn_evaluating") : tr(lang, "btn_run_elig")}
            </button>
          </div>
        </form>

        {res && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[
                ["MEETS_RECORDED_CRITERIA", tr(lang, "kpi_meets"), res.summary.meets_recorded_criteria, "border-emerald-300 bg-emerald-50/70 text-emerald-900"],
                ["ADDITIONAL_INFORMATION_REQUIRED", tr(lang, "kpi_info"), res.summary.additional_information_required, "border-amber-300 bg-amber-50/70 text-amber-900"],
                ["MANUAL_REVIEW_REQUIRED", tr(lang, "kpi_review"), res.summary.manual_review_required, "border-blue-300 bg-blue-50/70 text-blue-900"],
                ["DOES_NOT_MEET_RECORDED_CRITERIA", tr(lang, "kpi_not_met"), res.summary.does_not_meet_recorded_criteria, "border-red-300 bg-red-50/70 text-red-900"],
              ].map(([key, label, count, cls]) => (
                <button
                  key={String(key)}
                  onClick={() => setFilterOutcome(filterOutcome === key ? "ALL" : String(key))}
                  className={`rounded-2xl border p-4 text-left transition ${cls} ${filterOutcome === key ? "ring-2 ring-navy" : ""}`}
                >
                  <div className="text-2xl font-extrabold">{count as number}</div>
                  <div className="text-xs font-semibold">{label}</div>
                </button>
              ))}
            </div>

            <div className="space-y-3">
              {results.map((r) => (
                <div key={r.scheme_id} className="card overflow-hidden">
                  <button
                    onClick={() => setExpanded(expanded === r.scheme_id ? null : r.scheme_id)}
                    className="w-full p-4 flex flex-wrap items-center justify-between gap-3 text-left"
                  >
                    <div className="space-y-1 min-w-0 flex-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <VerificationBadge isDemo={r.is_demo} />
                        <OutcomeBadge outcome={r.outcome} />
                        <span className="text-[11px] text-slate-400 font-mono">rule v{r.rule_version}</span>
                      </div>
                      <h3 className="font-bold text-sm text-navy dark:text-blue-200">{r.scheme_name}</h3>
                      <p className="text-xs text-slate-600 dark:text-slate-400">{r.explanation}</p>
                    </div>
                    <ChevronDown className={`h-4 w-4 shrink-0 transition ${expanded === r.scheme_id ? "rotate-180" : ""}`} />
                  </button>
                  {expanded === r.scheme_id && (
                    <div className="border-t border-slate-100 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-950 p-4 space-y-3 text-xs">
                      <div className="overflow-x-auto">
                        <table className="w-full text-left border-collapse">
                          <thead>
                            <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500">
                              <th className="py-1.5 pr-3">{tr(lang, "th_condition")}</th>
                              <th className="py-1.5 pr-3">{tr(lang, "th_required")}</th>
                              <th className="py-1.5 pr-3">{tr(lang, "th_your_value")}</th>
                              <th className="py-1.5">{tr(lang, "th_status")}</th>
                            </tr>
                          </thead>
                          <tbody>
                            {r.condition_breakdown.map((c, idx) => (
                              <tr key={idx} className="border-b border-slate-100 dark:border-slate-800/60">
                                <td className="py-2 pr-3 font-medium">{c.label}</td>
                                <td className="py-2 pr-3 text-slate-600 dark:text-slate-400">{c.expected_text}</td>
                                <td className="py-2 pr-3 font-mono">{c.actual === null || c.actual === undefined ? "— missing —" : String(c.actual)}</td>
                                <td className="py-2"><OutcomeBadge outcome={c.status} /></td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                      <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                        <span className="text-slate-600 dark:text-slate-400"><strong>{tr(lang, "next_action")}</strong> {r.next_action}</span>
                        <Link href={`/schemes/${r.scheme_id}`} className="font-semibold text-secondary hover:underline">{tr(lang, "open_scheme_details")}</Link>
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}

export default function EligibilityPage() {
  return (
    <Suspense fallback={<AppShell><div className="card p-8 text-sm">Loading...</div></AppShell>}>
      <EligibilityInner />
    </Suspense>
  );
}
