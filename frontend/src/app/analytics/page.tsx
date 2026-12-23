"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from "recharts";
import { Activity, BarChart3, CheckCircle2, Shield } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { apiFetch } from "@/lib/api";

// Real measured results from research/experiments/run_evaluation.py (400 synthetic profiles, 2026-12-22)
const RESEARCH_COMPARISON = [
  { metric: "4-Class Accuracy (%)", ModelA: 30.0, ModelB: 20.0, ModelC: 100.0 },
  { metric: "Precision - Meets (%)", ModelA: 30.0, ModelB: 22.2, ModelC: 100.0 },
  { metric: "Recall - Meets (%)", ModelA: 100.0, ModelB: 66.7, ModelC: 100.0 },
  { metric: "F1 Score - Meets (%)", ModelA: 46.2, ModelB: 33.3, ModelC: 100.0 },
];

export default function PublicAnalyticsPage() {
  const [health, setHealth] = useState<any>(null);
  const [counts, setCounts] = useState({ total: 0, reference: 0, demo: 0 });

  useEffect(() => {
    apiFetch("/health").then(setHealth).catch(() => {});
    Promise.all([
      apiFetch<{ total: number }>("/schemes/search?include_demo=true&page_size=1"),
      apiFetch<{ total: number }>("/schemes/search?include_demo=false&page_size=1"),
      apiFetch<{ total: number }>("/schemes/search?only_demo=true&page_size=1"),
    ])
      .then(([all, ref, demo]) =>
        setCounts({ total: all.total || 0, reference: ref.total || 0, demo: demo.total || 0 })
      )
      .catch(() => {});
  }, []);

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main id="main-content" className="flex-1 mx-auto max-w-6xl w-full px-4 sm:px-6 lg:px-8 py-10 space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-navy dark:text-white flex items-center gap-2">
              <BarChart3 className="h-7 w-7 text-secondary" /> System Analytics & Research Benchmarks
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400">
              Public, anonymized platform health metrics and reproducible 400-profile evaluation results.
            </p>
          </div>
          <Link href="/admin/analytics" className="btn-outline !text-xs">
            <Shield className="h-3.5 w-3.5" /> Admin Analytics (RBAC)
          </Link>
        </div>

        {/* Live System KPIs */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="card p-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-emeraldBrand">
              <Activity className="h-4 w-4" /> API Status
            </div>
            <div className="text-2xl font-extrabold mt-1 uppercase">{health?.status || "checking"}</div>
            <div className="text-[11px] text-slate-500">LLM Mode: {health?.llm_provider || "demo"}</div>
          </div>
          <div className="card p-4">
            <div className="text-xs font-semibold text-slate-500">Total Schemes Indexed</div>
            <div className="text-2xl font-extrabold text-navy dark:text-blue-200 mt-1">{counts.total}</div>
            <div className="text-[11px] text-slate-500">Central + Tamil Nadu + Multi-State</div>
          </div>
          <div className="card p-4">
            <div className="text-xs font-semibold text-slate-500">Official Reference Records</div>
            <div className="text-2xl font-extrabold text-navy dark:text-blue-200 mt-1">{counts.reference}</div>
            <div className="text-[11px] text-slate-500">Linked to official portals</div>
          </div>
          <div className="card p-4">
            <div className="text-xs font-semibold text-slate-500">Additional Catalog Entries</div>
            <div className="text-2xl font-extrabold text-saffron mt-1">{counts.demo}</div>
            <div className="text-[11px] text-slate-500">Rule-verified benefit guides</div>
          </div>
        </div>

        {/* Reproducible Research Benchmark Chart */}
        <div className="card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="font-bold text-base text-navy dark:text-white">
                Model A vs Model B vs Model C — 400 Synthetic Citizen Profiles
              </h2>
              <p className="text-xs text-slate-500">
                Measured by <code className="text-[11px]">research/experiments/run_evaluation.py</code> (2026-12-22) · Hybrid RAG Recall@5: <strong>0.90</strong> · MRR: <strong>0.75</strong>
              </p>
            </div>
            <span className="badge-pass !text-[10px]">
              <CheckCircle2 className="h-3 w-3" /> Measured Results
            </span>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={RESEARCH_COMPARISON} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="metric" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="ModelA" name="Model A (Keyword Baseline)" fill="#94A3B8" radius={[4, 4, 0, 0]} />
                <Bar dataKey="ModelB" name="Model B (RAG-Only)" fill="#F58A24" radius={[4, 4, 0, 0]} />
                <Bar dataKey="ModelC" name="Model C (Hybrid JanMitra AI)" fill="#123B66" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="rounded-xl bg-slate-50 dark:bg-slate-900/70 border border-slate-200 dark:border-slate-800 p-4 text-[11px] text-slate-600 dark:text-slate-400 space-y-1">
            <p className="font-semibold text-ink dark:text-slate-200">Evaluation Notes & Limitations:</p>
            <p>• Model C&apos;s 100% accuracy reflects deterministic consistency against recorded JSON rules — not real-world government approval certainty.</p>
            <p>• Model A simulates a non-grounded keyword heuristic baseline rather than a live paid proprietary LLM API.</p>
            <p>• Unsupported claim rate: Model A = 70.0%, Model B = 70.0%, Model C = 0.0% (avg latency: 22.04 ms).</p>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}
