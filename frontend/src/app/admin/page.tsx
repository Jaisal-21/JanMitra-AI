"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Shield } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function AdminDashboardPage() {
  const { user, loadingAuth } = useApp();
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user || user.role !== "admin") return;
    apiFetch("/admin/analytics").then(setData).catch((e) => setError(e.message));
  }, [user]);

  if (loadingAuth) return <AppShell mode="admin"><div className="card p-6 text-sm">Loading admin portal...</div></AppShell>;
  if (!user || user.role !== "admin") {
    return (
      <AppShell mode="admin">
        <div className="card p-8 text-center space-y-3">
          <Shield className="h-10 w-10 text-navy mx-auto" />
          <h1 className="text-xl font-bold">Administrator Access Required</h1>
          <p className="text-xs text-slate-500">Sign in with the Admin demo account on the Login page (RBAC protected).</p>
          <Link href="/login" className="btn-primary">Go to Login</Link>
        </div>
      </AppShell>
    );
  }

  const k = data?.kpis || {};
  return (
    <AppShell mode="admin">
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-navy dark:text-white">Administrator Dashboard</h1>
          <p className="text-xs text-slate-500">Live aggregated database metrics · System LLM provider: <strong>{data?.system_health?.llm_provider}</strong></p>
        </div>
        {error && <div className="rounded-xl bg-red-50 border border-red-200 p-3 text-xs text-red-700">{error}</div>}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            ["Total Schemes", k.total_schemes ?? 0],
            ["Reference Schemes", k.reference_schemes ?? 0],
            ["Catalog Guide Schemes", k.demo_schemes ?? 0],
            ["Pending Policy Reviews", k.pending_policy_reviews ?? 0],
            ["Registered Users", k.total_users ?? 0],
            ["Assessments Run", k.total_assessments ?? 0],
            ["Chat Messages", k.chat_messages ?? 0],
            ["Open Feedback", k.open_feedback ?? 0],
          ].map(([label, val]) => (
            <div key={String(label)} className="card p-4">
              <div className="text-2xl font-extrabold text-navy dark:text-blue-200">{val}</div>
              <div className="text-xs text-slate-500">{label}</div>
            </div>
          ))}
        </div>

        <div className="card p-5 space-y-3">
          <h2 className="font-bold text-sm">Scheme Distribution by Category</h2>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.category_distribution || []} margin={{ top: 8, right: 16, left: 0, bottom: 40 }}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="category" angle={-25} textAnchor="end" interval={0} tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#123B66" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
