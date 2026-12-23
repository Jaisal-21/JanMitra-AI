"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Sparkles, HelpCircle } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { OutcomeBadge, VerificationBadge } from "@/components/OutcomeBadge";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function RecommendationsPage() {
  const { user, loadingAuth } = useApp();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    if (!user) return;
    apiFetch("/recommendations/").then(setData).catch(() => {});
  }, [user]);

  if (loadingAuth) return <AppShell><div className="card p-6 text-sm">Loading recommendations...</div></AppShell>;
  if (!user) {
    return (
      <AppShell>
        <div className="card p-8 text-center space-y-3">
          <h1 className="text-xl font-bold">Sign in for Personalized Recommendations</h1>
          <p className="text-sm text-slate-500">Use your saved profile to rank eligible schemes and surface adaptive questions.</p>
          <Link href="/login" className="btn-primary">Sign In</Link>
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2">
            <Sparkles className="h-6 w-6 text-saffron" /> Personalized Recommendations
          </h1>
          <p className="text-xs text-slate-600 dark:text-slate-400">
            Hard eligibility rules applied first, then ranked by contextual relevance (topic match, location, beneficiary fit, document readiness, and deadlines).
          </p>
        </div>

        {data?.adaptive_questions?.length > 0 && (
          <div className="card p-5 bg-amber-50/60 dark:bg-amber-950/30 border-amber-200 dark:border-amber-800 space-y-2">
            <h2 className="font-bold text-sm text-amber-900 dark:text-amber-200 flex items-center gap-1.5">
              <HelpCircle className="h-4 w-4" /> Adaptive Questions — Unlock More Matches
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {data.adaptive_questions.map((q: any) => (
                <Link key={q.field} href="/profile" className="rounded-xl bg-white dark:bg-slate-900 border border-amber-200 dark:border-amber-800 p-3 text-xs hover:border-amber-500">
                  <div className="font-semibold">{q.question}</div>
                  <div className="text-[11px] text-amber-700 mt-1">Resolves uncertainty for {q.schemes_unlocked} scheme(s)</div>
                </Link>
              ))}
            </div>
          </div>
        )}

        <div className="space-y-4">
          <h2 className="font-bold text-base text-emeraldBrand">Meets Recorded Criteria ({data?.meets_recorded_criteria?.length || 0})</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {(data?.meets_recorded_criteria || []).map((s: any) => (
              <Link key={s.scheme_id} href={`/schemes/${s.scheme_id}`} className="card p-5 space-y-2 hover:border-secondary transition">
                <div className="flex items-center justify-between gap-2">
                  <VerificationBadge isDemo={s.is_demo} />
                  <span className="text-xs font-bold text-navy dark:text-blue-300">Relevance: {s.relevance_score}/100</span>
                </div>
                <h3 className="font-bold text-sm">{s.name}</h3>
                <p className="text-xs text-slate-600 dark:text-slate-400">{s.financial_benefit_summary || s.short_description}</p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {(s.why_recommended || []).map((w: string, i: number) => (
                    <span key={i} className="rounded-full bg-slate-100 dark:bg-slate-800 px-2 py-0.5 text-[10px]">{w}</span>
                  ))}
                </div>
                <OutcomeBadge outcome={s.eligibility_outcome} />
              </Link>
            ))}
          </div>
        </div>

        <div className="space-y-3">
          <h2 className="font-bold text-base text-amber-700">Additional Information Required ({data?.additional_information_required?.length || 0})</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {(data?.additional_information_required || []).slice(0, 6).map((s: any) => (
              <Link key={s.scheme_id} href={`/schemes/${s.scheme_id}`} className="card p-4 space-y-1.5 hover:border-amber-400 transition">
                <div className="flex items-center justify-between"><VerificationBadge isDemo={s.is_demo} /><span className="text-[11px] font-semibold">Relevance {s.relevance_score}</span></div>
                <div className="font-bold text-sm">{s.name}</div>
                <div className="text-xs text-amber-800 dark:text-amber-300">Needs: {(s.missing_fields || []).join(", ")}</div>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
