"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell } from "recharts";
import { BarChart3 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

const COLORS = ["#123B66", "#2563EB", "#F58A24", "#15803D"];

export default function AdminAnalyticsPage() {
  const { user } = useApp();
  const [data, setData] = useState<any>(null);
  const [logs, setLogs] = useState<any[]>([]);
  const [feedback, setFeedback] = useState<any[]>([]);

  useEffect(() => {
    if (!user || user.role !== "admin") return;
    apiFetch("/admin/analytics").then(setData).catch(() => {});
    apiFetch("/admin/audit-logs").then(setLogs).catch(() => {});
    apiFetch("/admin/feedback").then(setFeedback).catch(() => {});
  }, [user]);

  if (!user || user.role !== "admin") return <AppShell mode="admin"><div className="card p-6 text-sm">Admin login required. <Link href="/login" className="text-secondary underline">Login</Link></div></AppShell>;

  return (
    <AppShell mode="admin">
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><BarChart3 className="h-6 w-6 text-secondary" /> Analytics, Feedback & Audit Logs</h1>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card p-5 space-y-2">
            <h2 className="font-bold text-sm">Schemes by Category</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.category_distribution || []}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="category" hide />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2563EB" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className="card p-5 space-y-2">
            <h2 className="font-bold text-sm">Language Preference Share</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={data?.language_distribution || []} dataKey="count" nameKey="language" outerRadius={80} label>
                    {(data?.language_distribution || []).map((_: any, idx: number) => (
                      <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card p-5 space-y-2">
            <h2 className="font-bold text-sm">Recent User Feedback ({feedback.length})</h2>
            <ul className="space-y-2 text-xs">
              {feedback.slice(0, 6).map((f) => (
                <li key={f.id} className="rounded-lg border border-slate-100 dark:border-slate-800 p-2.5">
                  <div className="font-semibold">{f.subject} <span className="text-slate-400">({f.feedback_type})</span></div>
                  <div className="text-slate-600 dark:text-slate-400">{f.description}</div>
                </li>
              ))}
            </ul>
          </div>
          <div className="card p-5 space-y-2">
            <h2 className="font-bold text-sm">Audit Trail ({logs.length})</h2>
            <ul className="space-y-1.5 text-[11px] font-mono">
              {logs.slice(0, 8).map((l) => (
                <li key={l.id} className="rounded bg-slate-50 dark:bg-slate-800 px-2.5 py-1.5">
                  <span className="text-navy dark:text-blue-300 font-bold">{l.action}</span> · {l.entity_type} · {l.actor_role}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
