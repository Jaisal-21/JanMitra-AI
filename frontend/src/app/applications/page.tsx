"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Calendar, ListChecks, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

const STATUSES = [
  "interested", "checking_eligibility", "collecting_documents",
  "ready_to_apply", "applied", "under_review", "approved", "rejected", "closed",
];

export default function ApplicationsPage() {
  const { user, loadingAuth } = useApp();
  const [apps, setApps] = useState<any[]>([]);

  const load = () => {
    if (!user) return;
    apiFetch("/applications/").then(setApps).catch(() => {});
  };
  useEffect(load, [user]);

  const updateStatus = async (id: string, status: string) => {
    await apiFetch(`/applications/${id}`, { method: "PATCH", body: JSON.stringify({ status }) });
    load();
  };
  const toggleChecklist = async (app: any, idx: number) => {
    const next = [...(app.checklist_json || [])];
    next[idx] = { ...next[idx], done: !next[idx].done };
    await apiFetch(`/applications/${app.id}`, { method: "PATCH", body: JSON.stringify({ checklist_json: next }) });
    load();
  };
  const remove = async (id: string) => {
    await apiFetch(`/applications/${id}`, { method: "DELETE" });
    load();
  };

  const exportIcs = (a: any) => {
    if (!a.deadline_date) return;
    const d = a.deadline_date.replace(/-/g, "");
    const ics = `BEGIN:VCALENDAR\nVERSION:2.0\nBEGIN:VEVENT\nDTSTART;VALUE=DATE:${d}\nSUMMARY:Deadline - ${a.scheme_name}\nDESCRIPTION:JanMitra AI reminder (self-reported tracker)\nEND:VEVENT\nEND:VCALENDAR`;
    const blob = new Blob([ics], { type: "text/calendar" });
    const url = URL.createObjectURL(blob);
    const el = document.createElement("a");
    el.href = url;
    el.download = `${a.scheme_code}-deadline.ics`;
    el.click();
    URL.revokeObjectURL(url);
  };

  if (loadingAuth) return <AppShell><div className="card p-6 text-sm">Loading tracker...</div></AppShell>;
  if (!user) return <AppShell><div className="card p-8 text-center space-y-3"><h1 className="text-xl font-bold">Sign in to track applications</h1><Link href="/login" className="btn-primary">Sign In</Link></div></AppShell>;

  return (
    <AppShell>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2">
            <ListChecks className="h-6 w-6 text-secondary" /> Application Tracker
          </h1>
          <p className="text-xs text-slate-500">All statuses below are <strong>self-reported</strong> — JanMitra AI does not simulate live government portal status.</p>
        </div>

        {apps.length === 0 ? (
          <div className="card p-8 text-center text-sm text-slate-500">
            No tracked applications yet. Open any scheme and click <strong>Track Application</strong>.
          </div>
        ) : (
          <div className="space-y-4">
            {apps.map((a) => (
              <div key={a.id} className="card p-5 space-y-3">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <Link href={`/schemes/${a.scheme_id}`} className="font-bold text-base text-navy dark:text-blue-200 hover:underline">{a.scheme_name}</Link>
                    <p className="text-[11px] text-slate-500">Self-reported tracker · {a.deadline_date ? `Deadline: ${a.deadline_date}` : "Rolling window"}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <select value={a.status} onChange={(e) => updateStatus(a.id, e.target.value)} className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1.5 text-xs font-semibold">
                      {STATUSES.map((s) => <option key={s} value={s}>{s.replace(/_/g, " ")}</option>)}
                    </select>
                    {a.deadline_date && (
                      <button onClick={() => exportIcs(a)} className="btn-outline !py-1.5 !px-2.5 !text-[11px]" title="Export calendar reminder">
                        <Calendar className="h-3.5 w-3.5" /> .ics
                      </button>
                    )}
                    <button onClick={() => remove(a.id)} className="text-slate-400 hover:text-red-600" aria-label="Remove application"><Trash2 className="h-4 w-4" /></button>
                  </div>
                </div>
                {(a.checklist_json || []).length > 0 && (
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
                    {a.checklist_json.map((it: any, idx: number) => (
                      <label key={idx} className="flex items-center gap-2 text-xs cursor-pointer">
                        <input type="checkbox" checked={Boolean(it.done)} onChange={() => toggleChecklist(a, idx)} />
                        <span className={it.done ? "line-through text-slate-400" : ""}>{it.item}</span>
                      </label>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
