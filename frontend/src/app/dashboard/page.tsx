"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight, Bell, Bookmark, CheckCircle2, Clock, FileText,
  HelpCircle, ListChecks, Mic, Sparkles, Users,
} from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";

export default function DashboardPage() {
  const { user, loadingAuth, lang } = useApp();
  const [summary, setSummary] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user) return;
    apiFetch("/dashboard/summary")
      .then(setSummary)
      .catch((e) => setError(e.message));
  }, [user]);

  if (loadingAuth) {
    return <AppShell><div className="card p-8 text-sm text-slate-500">{tr(lang, "dash_loading")}</div></AppShell>;
  }
  if (!user) {
    return (
      <AppShell>
        <div className="card p-8 text-center space-y-4">
          <h1 className="text-xl font-bold">{tr(lang, "dash_signin_title")}</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">{tr(lang, "dash_signin_sub")}</p>
          <div className="flex justify-center gap-3">
            <Link href="/login" className="btn-primary">{tr(lang, "nav_login")}</Link>
            <Link href="/register" className="btn-accent">{tr(lang, "nav_start")}</Link>
          </div>
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-navy dark:text-white">
              {tr(lang, "dash_welcome")}, {user.full_name}
            </h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">{tr(lang, "dash_sub")}</p>
          </div>
          <div className="flex gap-2">
            <Link href="/voice" className="btn-outline !text-xs">
              <Mic className="h-4 w-4 text-emeraldBrand" /> {tr(lang, "dash_voice_btn")}
            </Link>
            <Link href="/chat" className="btn-accent !text-xs">
              <Sparkles className="h-4 w-4" /> {tr(lang, "dash_ask_btn")}
            </Link>
          </div>
        </div>

        {error && <div className="rounded-xl bg-red-50 border border-red-200 p-3 text-xs text-red-700">{error}</div>}

        {/* Profile Completion Bar */}
        <div className="card p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex-1 space-y-1.5">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span>{tr(lang, "dash_profile_comp")}</span>
              <span className="text-navy dark:text-blue-300">{summary?.profile_completion_pct ?? 0}%</span>
            </div>
            <div className="h-2.5 w-full rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
              <div className="h-full bg-emeraldBrand transition-all" style={{ width: `${summary?.profile_completion_pct ?? 0}%` }} />
            </div>
          </div>
          <Link href="/profile" className="btn-outline !text-xs shrink-0">{tr(lang, "dash_update_profile")}</Link>
        </div>

        {/* KPI Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: tr(lang, "dash_kpi_meets"), val: summary?.meets_criteria_count ?? 0, icon: CheckCircle2, color: "text-emeraldBrand", href: "/recommendations" },
            { label: tr(lang, "dash_kpi_info"), val: summary?.additional_info_count ?? 0, icon: HelpCircle, color: "text-amber-600", href: "/eligibility" },
            { label: tr(lang, "dash_kpi_saved"), val: summary?.saved_schemes_count ?? 0, icon: Bookmark, color: "text-secondary", href: "/saved" },
            { label: tr(lang, "dash_kpi_apps"), val: summary?.applications_count ?? 0, icon: ListChecks, color: "text-navy dark:text-blue-300", href: "/applications" },
            { label: tr(lang, "dash_kpi_notifs"), val: summary?.unread_notifications_count ?? 0, icon: Bell, color: "text-saffron", href: "/notifications" },
            { label: tr(lang, "dash_kpi_docs"), val: summary?.uploaded_documents_count ?? 0, icon: FileText, color: "text-indigo-600", href: "/documents" },
            { label: tr(lang, "dash_kpi_family"), val: summary?.family_members_count ?? 0, icon: Users, color: "text-pink-600", href: "/family" },
            { label: tr(lang, "dash_kpi_quick"), val: tr(lang, "dash_go"), icon: Sparkles, color: "text-emeraldBrand", href: "/eligibility" },
          ].map((k) => {
            const Icon = k.icon;
            return (
              <Link key={k.label} href={k.href} className="card p-4 hover:border-secondary transition space-y-2">
                <Icon className={`h-5 w-5 ${k.color}`} aria-hidden="true" />
                <div className="text-2xl font-extrabold">{k.val}</div>
                <div className="text-xs text-slate-600 dark:text-slate-400">{k.label}</div>
              </Link>
            );
          })}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Upcoming Deadlines */}
          <div className="card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="font-bold text-sm flex items-center gap-2">
                <Clock className="h-4 w-4 text-saffron" /> {tr(lang, "dash_deadlines")}
              </h2>
              <Link href="/schemes?sort=deadline" className="text-xs text-secondary hover:underline">{tr(lang, "dash_see_all")}</Link>
            </div>
            {(summary?.upcoming_deadlines || []).length === 0 ? (
              <p className="text-xs text-slate-500">{tr(lang, "dash_no_deadlines")}</p>
            ) : (
              <ul className="space-y-2">
                {summary.upcoming_deadlines.map((d: any) => (
                  <li key={d.id} className="flex items-center justify-between rounded-xl border border-slate-100 dark:border-slate-800 px-3 py-2 text-xs">
                    <Link href={`/schemes/${d.id}`} className="font-medium hover:text-secondary truncate pr-2">{d.name}</Link>
                    <span className="shrink-0 font-semibold text-amber-700 dark:text-amber-300">{d.days_left}{tr(lang, "dash_days_left")}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Recent Conversations */}
          <div className="card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="font-bold text-sm flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-secondary" /> {tr(lang, "dash_recent_chats")}
              </h2>
              <Link href="/chat" className="text-xs text-secondary hover:underline flex items-center gap-1">
                {tr(lang, "dash_open_chat")} <ArrowRight className="h-3 w-3" />
              </Link>
            </div>
            {(summary?.recent_conversations || []).length === 0 ? (
              <p className="text-xs text-slate-500">{tr(lang, "dash_no_chats")}</p>
            ) : (
              <ul className="space-y-2">
                {summary.recent_conversations.map((c: any) => (
                  <li key={c.id} className="flex items-center justify-between rounded-xl border border-slate-100 dark:border-slate-800 px-3 py-2 text-xs">
                    <Link href="/chat" className="font-medium truncate pr-2 hover:text-secondary">{c.title}</Link>
                    <span className="uppercase text-[10px] font-bold text-slate-400">{c.language}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
