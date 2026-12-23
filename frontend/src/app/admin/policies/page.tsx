"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Check, GitCompare, X } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function AdminPoliciesPage() {
  const { user } = useApp();
  const [items, setItems] = useState<any[]>([]);

  const load = () => {
    if (!user || user.role !== "admin") return;
    apiFetch("/admin/policies").then(setItems).catch(() => {});
  };
  useEffect(load, [user]);

  const review = async (id: string, decision: "approved" | "rejected" | "rolled_back") => {
    await apiFetch(`/admin/policies/${id}/review`, { method: "POST", body: JSON.stringify({ decision, review_notes: `Reviewed by ${user?.full_name}` }) });
    load();
  };

  if (!user || user.role !== "admin") return <AppShell mode="admin"><div className="card p-6 text-sm">Admin login required. <Link href="/login" className="text-secondary underline">Login</Link></div></AppShell>;

  return (
    <AppShell mode="admin">
      <div className="space-y-5">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><GitCompare className="h-6 w-6 text-saffron" /> Policy Update Review</h1>
        <p className="text-xs text-slate-500">Every extracted rule or benefit change requires explicit administrator approval before publication.</p>
        {items.map((p) => (
          <div key={p.id} className="card p-5 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="font-bold text-sm">{p.source_document_title}</h2>
                <p className="text-xs text-slate-500">{p.scheme_name} · v{p.previous_version} → v{p.proposed_version}</p>
              </div>
              <span className={p.status === "approved" ? "badge-pass" : p.status === "rejected" ? "badge-fail" : "badge-unknown"}>{p.status}</span>
            </div>
            <div className="rounded-xl bg-slate-950 p-3 font-mono text-[11px] space-y-1">
              {(p.diff_summary || []).map((d: any, i: number) => (
                <div key={i} className={d.type === "added" ? "text-emerald-400" : "text-red-400"}>
                  {d.type === "added" ? "+ " : "- "}{d.text}
                </div>
              ))}
            </div>
            {p.status === "pending_review" && (
              <div className="flex gap-2">
                <button onClick={() => review(p.id, "approved")} className="btn-primary !text-xs"><Check className="h-3.5 w-3.5" /> Approve & Publish</button>
                <button onClick={() => review(p.id, "rejected")} className="btn-outline !text-xs text-red-600"><X className="h-3.5 w-3.5" /> Reject</button>
              </div>
            )}
          </div>
        ))}
      </div>
    </AppShell>
  );
}
