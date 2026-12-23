"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ArrowRight, Filter, Layers, Landmark, MapPin, Search } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { VerificationBadge } from "@/components/OutcomeBadge";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";
import type { Category, SchemeSummary } from "@/types";

interface StateOption {
  state: string;
  count: number;
}

function SchemesInner() {
  const { lang } = useApp();
  const params = useSearchParams();
  const [q, setQ] = useState(params.get("q") || "");
  const [category, setCategory] = useState(params.get("category") || "all");
  const [level, setLevel] = useState<"" | "state" | "central">((params.get("level") as any) || "");
  const [stateFilter, setStateFilter] = useState(params.get("state") || "all");
  const [sort, setSort] = useState(params.get("sort") || "relevance");
  const [page, setPage] = useState(1);
  const [categories, setCategories] = useState<Category[]>([]);
  const [stateOptions, setStateOptions] = useState<StateOption[]>([]);
  const [levelCounts, setLevelCounts] = useState<{ all: number; state: number; central: number }>({
    all: 0,
    state: 0,
    central: 0,
  });
  const [data, setData] = useState<{ total: number; total_pages: number; items: SchemeSummary[] }>({
    total: 0,
    total_pages: 1,
    items: [],
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<Category[]>("/schemes/categories").then(setCategories).catch(() => {});
    apiFetch<{ states: StateOption[]; counts: { all: number; state: number; central: number } }>("/schemes/states")
      .then((res) => {
        setStateOptions(res.states || []);
        if (res.counts) setLevelCounts(res.counts);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    const sp = new URLSearchParams();
    if (q.trim()) sp.set("q", q.trim());
    if (category && category !== "all") sp.set("category", category);
    if (level) sp.set("level", level);
    if (stateFilter !== "all") sp.set("state", stateFilter);
    sp.set("include_demo", "true");
    sp.set("sort", sort);
    sp.set("page", String(page));
    sp.set("page_size", "12");
    apiFetch(`/schemes/search?${sp.toString()}`)
      .then((res) => setData(res))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [q, category, level, stateFilter, sort, page]);

  const catLabel = (c: Category) =>
    lang === "ta" && c.name_ta ? c.name_ta : lang === "hi" && c.name_hi ? c.name_hi : c.name;

  const selectTab = (nextLevel: "" | "state" | "central") => {
    setLevel(nextLevel);
    if (nextLevel === "central") setStateFilter("all");
    setPage(1);
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-bold text-navy dark:text-white">{tr(lang, "schemes_title")}</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            {tr(lang, "schemes_sub")} ({data.total} {tr(lang, "schemes_matches")}).
          </p>
        </div>

        {/* Filters */}
        <div className="card p-4 space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-12 gap-3">
            <div className="md:col-span-5 relative">
              <Search className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="search"
                value={q}
                onChange={(e) => { setQ(e.target.value); setPage(1); }}
                placeholder={tr(lang, "schemes_search_ph")}
                className="input-field pl-9"
              />
            </div>
            <select value={category} onChange={(e) => { setCategory(e.target.value); setPage(1); }} className="input-field md:col-span-3" aria-label={tr(lang, "schemes_all_cats")}>
              <option value="all">{tr(lang, "schemes_all_cats")}</option>
              {categories.map((c) => <option key={c.id} value={c.slug}>{catLabel(c)}</option>)}
            </select>
            <select
              value={level}
              onChange={(e) => selectTab(e.target.value as "" | "state" | "central")}
              className="input-field md:col-span-2"
              aria-label={tr(lang, "schemes_all_levels")}
            >
              <option value="">{tr(lang, "schemes_all_levels")}</option>
              <option value="central">{tr(lang, "schemes_central_only")}</option>
              <option value="state">{tr(lang, "schemes_state_only")}</option>
            </select>
            <select value={sort} onChange={(e) => setSort(e.target.value)} className="input-field md:col-span-2" aria-label="Sort schemes">
              <option value="relevance">{tr(lang, "schemes_sort_rel")}</option>
              <option value="deadline">{tr(lang, "schemes_sort_deadline")}</option>
              <option value="recent">{tr(lang, "schemes_sort_recent")}</option>
              <option value="alpha">{tr(lang, "schemes_sort_alpha")}</option>
            </select>
          </div>
          <div className="flex flex-wrap items-center gap-3 text-xs pt-1">
            <span className="inline-flex items-center gap-1 text-slate-500">
              <Filter className="h-3.5 w-3.5" /> {tr(lang, "schemes_state_lbl")}
            </span>
            <select
              value={stateFilter}
              onChange={(e) => {
                const val = e.target.value;
                setStateFilter(val);
                if (val !== "all" && level === "central") setLevel("");
                setPage(1);
              }}
              aria-label="Filter by state"
              className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-1.5 font-medium"
            >
              <option value="all">{tr(lang, "schemes_all_states")}</option>
              {stateOptions.map((s) => (
                <option key={s.state} value={s.state}>
                  {s.state} ({s.count})
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* One-Click Quick Filter Tabs */}
        <div className="flex flex-wrap items-center gap-2" role="tablist" aria-label="Scheme level quick filters">
          {[
            { id: "" as const, label: tr(lang, "schemes_tab_all"), count: levelCounts.all, icon: Layers },
            { id: "state" as const, label: tr(lang, "schemes_tab_state"), count: levelCounts.state, icon: MapPin },
            { id: "central" as const, label: tr(lang, "schemes_tab_central"), count: levelCounts.central, icon: Landmark },
          ].map((tab) => {
            const Icon = tab.icon;
            const active = level === tab.id;
            return (
              <button
                key={tab.id || "all"}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => selectTab(tab.id)}
                className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold border transition ${
                  active
                    ? "bg-navy text-white border-navy shadow-sm"
                    : "bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-700 hover:border-secondary hover:text-navy dark:hover:text-white"
                }`}
              >
                <Icon className="h-3.5 w-3.5" aria-hidden="true" />
                {tab.label}
                {tab.count > 0 && (
                  <span
                    className={`rounded-full px-1.5 py-0.5 text-[10px] font-bold ${
                      active ? "bg-white/20 text-white" : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300"
                    }`}
                  >
                    {tab.count}
                  </span>
                )}
              </button>
            );
          })}
        </div>

        {/* Results */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1, 2, 3, 4, 5, 6].map((i) => <div key={i} className="card h-44 animate-pulse bg-slate-100 dark:bg-slate-800" />)}
          </div>
        ) : data.items.length === 0 ? (
          <div className="card p-10 text-center text-sm text-slate-500">{tr(lang, "schemes_empty")}</div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {data.items.map((s) => (
              <Link key={s.id} href={`/schemes/${s.id}`} className="card p-5 flex flex-col gap-2.5 hover:border-secondary transition">
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <VerificationBadge isDemo={s.is_demo} status={s.verification_status} />
                  <span className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded-full ${s.status === "expired" ? "bg-red-100 text-red-700" : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300"}`}>
                    {s.status === "expired" ? tr(lang, "schemes_status_expired") : tr(lang, "schemes_status_active")}
                  </span>
                </div>
                <h2 className="font-bold text-sm text-navy dark:text-blue-200 leading-snug">
                  {lang === "ta" && s.name_ta ? s.name_ta : lang === "hi" && s.name_hi ? s.name_hi : s.name}
                </h2>
                <p className="text-xs text-slate-600 dark:text-slate-400 line-clamp-2 flex-1">{s.short_description}</p>
                <div className="flex items-center justify-between pt-2 border-t border-slate-100 dark:border-slate-800 text-[11px]">
                  <span className="text-slate-500">{s.government_level === "central" ? tr(lang, "schemes_central_all_india") : s.applicable_state}</span>
                  <span className="font-semibold text-secondary flex items-center gap-0.5">
                    {tr(lang, "schemes_details")} <ArrowRight className="h-3 w-3" />
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}

        {/* Pagination */}
        {data.total_pages > 1 && (
          <div className="flex items-center justify-center gap-3 pt-2">
            <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="btn-outline !py-1.5 !text-xs disabled:opacity-40">{tr(lang, "schemes_prev")}</button>
            <span className="text-xs font-medium">
              {tr(lang, "schemes_page")} {page} {tr(lang, "schemes_of")} {data.total_pages}
            </span>
            <button disabled={page >= data.total_pages} onClick={() => setPage((p) => p + 1)} className="btn-outline !py-1.5 !text-xs disabled:opacity-40">{tr(lang, "schemes_next")}</button>
          </div>
        )}
      </div>
    </AppShell>
  );
}

export default function SchemesPage() {
  return (
    <Suspense fallback={<AppShell><div className="card p-8 text-sm">Loading...</div></AppShell>}>
      <SchemesInner />
    </Suspense>
  );
}
