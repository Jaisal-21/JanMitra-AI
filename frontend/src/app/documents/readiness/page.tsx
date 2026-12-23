"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ClipboardCheck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { VerificationBadge } from "@/components/OutcomeBadge";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function DocumentReadinessPage() {
  const { user, loadingAuth } = useApp();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (!user) return;
    apiFetch("/documents/readiness").then(setData).catch(() => {});
  }, [user]);

  if (loadingAuth) return <AppShell><div className="card p-6 text-sm">Loading readiness...</div></AppShell>;
  if (!user) {
    return (
      <AppShell>
        <div className="card p-8 text-center space-y-3">
          <h1 className="text-xl font-bold">Sign in to view Document Readiness</h1>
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
              <ClipboardCheck className="h-6 w-6 text-emeraldBrand" /> Document Readiness Dashboard
            </h1>
            <p className="text-xs text-slate-600 dark:text-slate-400">
              {data?.uploaded_documents_count || 0} processed document(s) compared against active scheme checklists.
            </p>
          </div>
          <Link href="/documents" className="btn-primary !text-xs">Upload Document</Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(data?.schemes || []).map((s: any) => (
            <div key={s.scheme_id} className="card p-4 space-y-3">
              <div className="flex items-center justify-between gap-2">
                <VerificationBadge isDemo={s.is_demo} />
                <span className="text-xs font-bold text-navy dark:text-blue-300">{s.readiness_pct}% Ready</span>
              </div>
              <Link href={`/schemes/${s.scheme_id}`} className="font-bold text-sm hover:text-secondary block">{s.scheme_name}</Link>
              <div className="h-2 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
                <div className={`h-full ${s.readiness_pct === 100 ? "bg-emeraldBrand" : "bg-saffron"}`} style={{ width: `${s.readiness_pct}%` }} />
              </div>
              <ul className="space-y-1 text-xs">
                {s.documents.map((d: any, i: number) => (
                  <li key={i} className="flex justify-between">
                    <span>{d.doc_name}</span>
                    <span className={d.status === "available" ? "text-emeraldBrand font-semibold" : "text-amber-700"}>{d.status}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
