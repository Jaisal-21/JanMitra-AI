"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { AlertTriangle, Plus, Trash2, Users } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function FamilyWelfarePage() {
  const { user, loadingAuth } = useApp();
  const [summary, setSummary] = useState<any>(null);
  const [showAdd, setShowAdd] = useState(false);
  const [form, setForm] = useState<any>({
    full_name: "",
    relationship_type: "mother",
    age: 45,
    gender: "female",
    occupation: "homemaker",
    is_student: false,
    is_shg_member: false,
    owns_agricultural_land: false,
    consent_confirmed: true,
  });

  const load = () => {
    if (!user) return;
    apiFetch("/families/welfare-summary").then(setSummary).catch(() => {});
  };
  useEffect(load, [user]);

  const addMember = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/families/members", { method: "POST", body: JSON.stringify({ ...form, age: Number(form.age) }) });
    setShowAdd(false);
    setForm({ ...form, full_name: "" });
    load();
  };

  const remove = async (id: string) => {
    await apiFetch(`/families/members/${id}`, { method: "DELETE" });
    load();
  };

  if (loadingAuth) return <AppShell><div className="card p-6 text-sm">Loading household...</div></AppShell>;
  if (!user) {
    return (
      <AppShell>
        <div className="card p-8 text-center space-y-3">
          <h1 className="text-xl font-bold">Sign in for Family Welfare Intelligence</h1>
          <Link href="/login" className="btn-primary">Sign In</Link>
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2">
              <Users className="h-6 w-6 text-pink-600" /> Family Welfare Dashboard
            </h1>
            <p className="text-xs text-slate-600 dark:text-slate-400">
              Household: <strong>{summary?.household?.name}</strong> · {summary?.household?.member_count || 0} member(s) · {summary?.household?.state}
            </p>
          </div>
          <button onClick={() => setShowAdd((v) => !v)} className="btn-primary !text-xs"><Plus className="h-4 w-4" /> Add Family Member</button>
        </div>

        {showAdd && (
          <form onSubmit={addMember} className="card p-5 space-y-3">
            <h2 className="font-bold text-sm">Add Family Member (with consent)</h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs">
              <input required placeholder="Full name" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className="input-field" />
              <select value={form.relationship_type} onChange={(e) => setForm({ ...form, relationship_type: e.target.value })} className="input-field">
                <option value="father">Father</option>
                <option value="mother">Mother</option>
                <option value="spouse">Spouse</option>
                <option value="son">Son</option>
                <option value="daughter">Daughter</option>
                <option value="grandparent">Grandparent</option>
                <option value="dependent">Other Dependent</option>
              </select>
              <input type="number" min={0} max={120} value={form.age} onChange={(e) => setForm({ ...form, age: e.target.value })} className="input-field" />
              <select value={form.occupation} onChange={(e) => setForm({ ...form, occupation: e.target.value, is_student: e.target.value === "student" })} className="input-field">
                <option value="student">Student</option>
                <option value="farmer">Farmer</option>
                <option value="daily_wage_worker">Daily Wage Worker</option>
                <option value="homemaker">Homemaker</option>
                <option value="entrepreneur">Entrepreneur</option>
                <option value="retired">Senior / Retired</option>
              </select>
            </div>
            <div className="flex flex-wrap gap-3 text-xs">
              <label className="flex items-center gap-1.5"><input type="checkbox" checked={form.is_shg_member} onChange={(e) => setForm({ ...form, is_shg_member: e.target.checked })} /> SHG Member</label>
              <label className="flex items-center gap-1.5"><input type="checkbox" checked={form.owns_agricultural_land} onChange={(e) => setForm({ ...form, owns_agricultural_land: e.target.checked })} /> Owns Farm Land</label>
              <label className="flex items-center gap-1.5"><input type="checkbox" checked={form.consent_confirmed} onChange={(e) => setForm({ ...form, consent_confirmed: e.target.checked })} /> Authorized consent confirmed</label>
            </div>
            <button type="submit" className="btn-accent !text-xs">Save Member</button>
          </form>
        )}

        {summary?.mutually_exclusive_warnings?.length > 0 && (
          <div className="card p-4 bg-amber-50 border-amber-300 text-xs text-amber-900 space-y-1">
            <p className="font-bold flex items-center gap-1.5"><AlertTriangle className="h-4 w-4" /> Mutual Exclusivity Alerts</p>
            {summary.mutually_exclusive_warnings.map((w: any, i: number) => (
              <p key={i}>• {w.scheme_a} and {w.scheme_b}: {w.note}</p>
            ))}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(summary?.members || []).map((mr: any) => (
            <div key={mr.member.id} className="card p-5 space-y-3">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-bold text-base">{mr.member.full_name}</h3>
                  <p className="text-xs text-slate-500 capitalize">
                    {mr.member.relationship_type} · Age {mr.member.age ?? "—"} · {mr.member.occupation || "—"}
                  </p>
                </div>
                <button onClick={() => remove(mr.member.id)} className="text-slate-400 hover:text-red-600" aria-label="Remove family member">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
              <div className="flex gap-2 text-xs">
                <span className="badge-pass">{mr.meets_count} Meet Criteria</span>
                <span className="badge-unknown">{mr.needs_info_count} Need Info</span>
              </div>
              <ul className="space-y-1 text-xs">
                {mr.top_matches.map((s: any) => (
                  <li key={s.scheme_id}>
                    <Link href={`/schemes/${s.scheme_id}`} className="text-navy dark:text-blue-300 hover:underline font-medium">• {s.name}</Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {summary?.common_documents?.length > 0 && (
          <div className="card p-5 space-y-2">
            <h2 className="font-bold text-sm">Shared Documents Across Household Opportunities</h2>
            <div className="flex flex-wrap gap-2">
              {summary.common_documents.map((d: any) => (
                <span key={d.doc_name} className="rounded-full bg-navy-50 dark:bg-navy-900 px-3 py-1 text-xs font-medium">
                  {d.doc_name} ({d.needed_for_count} schemes)
                </span>
              ))}
            </div>
            <p className="text-[11px] text-slate-500 pt-1">{summary.disclaimer}</p>
          </div>
        )}
      </div>
    </AppShell>
  );
}
