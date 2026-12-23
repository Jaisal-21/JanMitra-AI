"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Save, UserCircle } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function ProfilePage() {
  const { user, loadingAuth } = useApp();
  const [form, setForm] = useState<any>({});
  const [msg, setMsg] = useState("");

  useEffect(() => {
    if (!user) return;
    apiFetch("/profiles/me").then(setForm).catch(() => {});
  }, [user]);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    const updated = await apiFetch("/profiles/me", { method: "PUT", body: JSON.stringify(form) });
    setForm(updated);
    setMsg(`Profile saved! Completion: ${updated.profile_completion_pct}%`);
  };

  if (loadingAuth) return <AppShell><div className="card p-6 text-sm">Loading profile...</div></AppShell>;
  if (!user) return <AppShell><div className="card p-8 text-center space-y-3"><h1 className="text-xl font-bold">Sign in to manage your Profile</h1><Link href="/login" className="btn-primary">Sign In</Link></div></AppShell>;

  return (
    <AppShell>
      <div className="max-w-3xl space-y-5">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><UserCircle className="h-6 w-6 text-secondary" /> Profile Management</h1>
          <span className="badge-pass">{form.profile_completion_pct ?? 0}% Complete</span>
        </div>
        {msg && <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 text-xs text-emerald-800">{msg}</div>}
        <form onSubmit={save} className="card p-6 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div><label className="font-semibold block mb-1">Age</label><input type="number" value={form.age ?? ""} onChange={(e) => setForm({ ...form, age: e.target.value ? Number(e.target.value) : null })} className="input-field" /></div>
            <div><label className="font-semibold block mb-1">Gender</label><select value={form.gender ?? ""} onChange={(e) => setForm({ ...form, gender: e.target.value || null })} className="input-field"><option value="">Prefer not to say</option><option value="female">Female</option><option value="male">Male</option><option value="other">Other</option></select></div>
            <div><label className="font-semibold block mb-1">State</label><input value={form.state ?? ""} onChange={(e) => setForm({ ...form, state: e.target.value })} className="input-field" /></div>
            <div><label className="font-semibold block mb-1">District</label><input value={form.district ?? ""} onChange={(e) => setForm({ ...form, district: e.target.value })} className="input-field" /></div>
            <div><label className="font-semibold block mb-1">Occupation</label><input value={form.occupation ?? ""} onChange={(e) => setForm({ ...form, occupation: e.target.value })} className="input-field" /></div>
            <div><label className="font-semibold block mb-1">Annual Family Income (INR)</label><input type="number" value={form.annual_family_income ?? ""} onChange={(e) => setForm({ ...form, annual_family_income: e.target.value ? Number(e.target.value) : null })} className="input-field" /></div>
            <div><label className="font-semibold block mb-1">Education Level</label><input value={form.education_level ?? ""} onChange={(e) => setForm({ ...form, education_level: e.target.value })} className="input-field" /></div>
            <div><label className="font-semibold block mb-1">Social Category (with consent)</label><input value={form.social_category ?? ""} onChange={(e) => setForm({ ...form, social_category: e.target.value || null })} className="input-field" placeholder="Optional" /></div>
          </div>
          <div className="flex flex-wrap gap-3 text-xs pt-2">
            {[
              ["is_student", "Student"],
              ["first_generation_graduate", "First Graduate"],
              ["owns_agricultural_land", "Agricultural Land"],
              ["owns_business", "Business Owner"],
              ["is_shg_member", "SHG Member"],
              ["has_bpl_card", "BPL Card"],
              ["owns_house", "Owns Pucca House"],
              ["has_disability", "Disability (consent)"],
            ].map(([k, lbl]) => (
              <label key={k} className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 dark:border-slate-700 px-3 py-1.5">
                <input type="checkbox" checked={Boolean(form[k])} onChange={(e) => setForm({ ...form, [k]: e.target.checked })} />
                {lbl}
              </label>
            ))}
          </div>
          <button type="submit" className="btn-primary"><Save className="h-4 w-4" /> Save Profile Changes</button>
        </form>
      </div>
    </AppShell>
  );
}
