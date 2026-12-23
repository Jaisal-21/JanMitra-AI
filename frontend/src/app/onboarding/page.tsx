"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, CheckCircle2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function OnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState<any>({
    age: 20,
    gender: "",
    state: "Tamil Nadu",
    district: "Chennai",
    residence_type: "urban",
    occupation: "student",
    education_level: "undergraduate",
    education_stream: "engineering",
    is_student: true,
    annual_family_income: 200000,
    employment_status: "student",
    first_generation_graduate: false,
    owns_agricultural_land: false,
    owns_business: false,
    owns_house: false,
    has_bpl_card: false,
    is_shg_member: false,
  });

  const set = (k: string, v: any) => setForm((prev: any) => ({ ...prev, [k]: v }));

  const finish = async () => {
    setSaving(true);
    try {
      await apiFetch("/profiles/me", { method: "PUT", body: JSON.stringify(form) });
      await apiFetch("/eligibility/check", { method: "POST", body: JSON.stringify({ use_saved_profile: true, save_assessment: true }) });
      router.push("/dashboard");
    } catch {
      router.push("/dashboard");
    } finally {
      setSaving(false);
    }
  };

  return (
    <AppShell>
      <div className="max-w-2xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-navy dark:text-white">Citizen Onboarding</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Step {step} of 3 — Only share what is relevant. Sensitive fields remain optional.
          </p>
          <div className="mt-3 h-2 w-full rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
            <div className="h-full bg-saffron transition-all" style={{ width: `${(step / 3) * 100}%` }} />
          </div>
        </div>

        <div className="card p-6 space-y-4">
          {step === 1 && (
            <>
              <h2 className="font-bold text-base">Basic Location & Age</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold mb-1">Age</label>
                  <input type="number" min={1} max={120} value={form.age} onChange={(e) => set("age", Number(e.target.value))} className="input-field" />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">Gender (optional)</label>
                  <select value={form.gender} onChange={(e) => set("gender", e.target.value)} className="input-field">
                    <option value="">Prefer not to say</option>
                    <option value="female">Female</option>
                    <option value="male">Male</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">State</label>
                  <select value={form.state} onChange={(e) => set("state", e.target.value)} className="input-field">
                    <option value="Tamil Nadu">Tamil Nadu</option>
                    <option value="Karnataka">Karnataka</option>
                    <option value="Kerala">Kerala</option>
                    <option value="Andhra Pradesh">Andhra Pradesh</option>
                    <option value="Maharashtra">Maharashtra</option>
                    <option value="Delhi">Delhi</option>
                    <option value="Uttar Pradesh">Uttar Pradesh</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">Residence Area</label>
                  <select value={form.residence_type} onChange={(e) => set("residence_type", e.target.value)} className="input-field">
                    <option value="urban">Urban</option>
                    <option value="rural">Rural</option>
                  </select>
                </div>
              </div>
            </>
          )}

          {step === 2 && (
            <>
              <h2 className="font-bold text-base">Education, Occupation & Income</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold mb-1">Primary Occupation</label>
                  <select value={form.occupation} onChange={(e) => { set("occupation", e.target.value); set("is_student", e.target.value === "student"); }} className="input-field">
                    <option value="student">Student</option>
                    <option value="farmer">Farmer</option>
                    <option value="daily_wage_worker">Daily Wage Worker</option>
                    <option value="entrepreneur">Entrepreneur / Small Business</option>
                    <option value="unemployed">Unemployed Graduate</option>
                    <option value="homemaker">Homemaker</option>
                    <option value="retired">Senior Citizen / Retired</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">Annual Family Income (INR)</label>
                  <input type="number" min={0} value={form.annual_family_income} onChange={(e) => set("annual_family_income", Number(e.target.value))} className="input-field" />
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">Education Level</label>
                  <select value={form.education_level} onChange={(e) => set("education_level", e.target.value)} className="input-field">
                    <option value="secondary">10th / Secondary</option>
                    <option value="higher_secondary">12th / Higher Secondary</option>
                    <option value="diploma">Diploma / ITI</option>
                    <option value="undergraduate">Undergraduate / Degree</option>
                    <option value="postgraduate">Postgraduate</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold mb-1">Stream (if applicable)</label>
                  <select value={form.education_stream} onChange={(e) => set("education_stream", e.target.value)} className="input-field">
                    <option value="engineering">Engineering / Technical</option>
                    <option value="medical">Medical / Health</option>
                    <option value="arts_science">Arts / Science / Commerce</option>
                    <option value="general">General / Not applicable</option>
                  </select>
                </div>
              </div>
            </>
          )}

          {step === 3 && (
            <>
              <h2 className="font-bold text-base">Additional Household Flags</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
                {[
                  ["first_generation_graduate", "First-generation graduate in family"],
                  ["owns_agricultural_land", "Family owns agricultural land"],
                  ["owns_business", "Own or plan to start a small business"],
                  ["is_shg_member", "Member of a Self-Help Group (SHG)"],
                  ["has_bpl_card", "Hold BPL / Priority ration card"],
                  ["owns_house", "Already own a pucca house"],
                ].map(([k, label]) => (
                  <label key={k} className="flex items-center gap-2.5 rounded-xl border border-slate-200 dark:border-slate-700 p-3 cursor-pointer">
                    <input type="checkbox" checked={Boolean(form[k])} onChange={(e) => set(k, e.target.checked)} className="rounded" />
                    <span className="text-xs font-medium">{label}</span>
                  </label>
                ))}
              </div>
            </>
          )}

          <div className="flex justify-between pt-4 border-t border-slate-100 dark:border-slate-800">
            <button type="button" onClick={() => setStep((s) => Math.max(1, s - 1))} disabled={step === 1} className="btn-outline disabled:opacity-40">
              Back
            </button>
            {step < 3 ? (
              <button type="button" onClick={() => setStep((s) => s + 1)} className="btn-primary">
                Next <ArrowRight className="h-4 w-4" />
              </button>
            ) : (
              <button type="button" onClick={finish} disabled={saving} className="btn-accent">
                <CheckCircle2 className="h-4 w-4" />
                {saving ? "Saving..." : "Save & Find My Schemes"}
              </button>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
