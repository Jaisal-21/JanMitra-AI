"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Scale } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function AdminRulesPage() {
  const { user } = useApp();
  const [rules, setRules] = useState<any[]>([]);

  useEffect(() => {
    if (!user || user.role !== "admin") return;
    apiFetch("/admin/rules").then(setRules).catch(() => {});
  }, [user]);

  if (!user || user.role !== "admin") return <AppShell mode="admin"><div className="card p-6 text-sm">Admin login required. <Link href="/login" className="text-secondary underline">Login</Link></div></AppShell>;

  return (
    <AppShell mode="admin">
      <div className="space-y-5">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><Scale className="h-6 w-6 text-secondary" /> Eligibility Rule Management ({rules.length})</h1>
        <div className="space-y-3">
          {rules.slice(0, 20).map((r) => (
            <div key={r.id} className="card p-4 space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold text-navy dark:text-blue-200">{r.scheme_name} ({r.scheme_code})</span>
                <span className={r.is_active ? "badge-pass" : "badge-fail"}>v{r.rule_version} · {r.is_active ? "Active" : "Inactive"}</span>
              </div>
              <pre className="rounded-xl bg-slate-900 text-emerald-200 p-3 text-[11px] overflow-x-auto">{JSON.stringify(r.rule_json, null, 2)}</pre>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
