"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { VerificationBadge } from "@/components/OutcomeBadge";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function AdminSchemesPage() {
  const { user } = useApp();
  const [schemes, setSchemes] = useState<any[]>([]);
  const [showAdd, setShowAdd] = useState(false);
  const [form, setForm] = useState({
    scheme_code: "", name: "", short_description: "", description: "",
    government_level: "state", applicable_state: "Tamil Nadu", is_demo: true,
  });

  const load = () => {
    apiFetch("/schemes/search?page_size=100").then((d) => setSchemes(d.items || [])).catch(() => {});
  };
  useEffect(load, []);

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/admin/schemes/", { method: "POST", body: JSON.stringify(form) });
    setShowAdd(false);
    setForm({ scheme_code: "", name: "", short_description: "", description: "", government_level: "state", applicable_state: "Tamil Nadu", is_demo: true });
    load();
  };

  const remove = async (id: string) => {
    if (!confirm("Delete this scheme?")) return;
    await apiFetch(`/admin/schemes/${id}`, { method: "DELETE" });
    load();
  };

  if (!user || user.role !== "admin") return <AppShell mode="admin"><div className="card p-6 text-sm">Admin login required. <Link href="/login" className="text-secondary underline">Login</Link></div></AppShell>;

  return (
    <AppShell mode="admin">
      <div className="space-y-5">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-navy dark:text-white">Scheme Management ({schemes.length})</h1>
          <button onClick={() => setShowAdd((v) => !v)} className="btn-primary !text-xs"><Plus className="h-4 w-4" /> Add Scheme</button>
        </div>
        {showAdd && (
          <form onSubmit={create} className="card p-5 space-y-3 text-xs">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <input required placeholder="Scheme Code (e.g. DEMO_NEW_01)" value={form.scheme_code} onChange={(e) => setForm({ ...form, scheme_code: e.target.value })} className="input-field" />
              <input required placeholder="Scheme Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="input-field md:col-span-2" />
            </div>
            <input required placeholder="Short description" value={form.short_description} onChange={(e) => setForm({ ...form, short_description: e.target.value })} className="input-field" />
            <textarea required placeholder="Full description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field" rows={2} />
            <button type="submit" className="btn-accent !text-xs">Create Scheme</button>
          </form>
        )}
        <div className="card overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900">
              <tr><th className="p-3">Code</th><th className="p-3">Name</th><th className="p-3">Type</th><th className="p-3">State</th><th className="p-3">Status</th><th className="p-3" /></tr>
            </thead>
            <tbody>
              {schemes.map((s) => (
                <tr key={s.id} className="border-b border-slate-100 dark:border-slate-800">
                  <td className="p-3 font-mono">{s.scheme_code}</td>
                  <td className="p-3 font-medium"><Link href={`/schemes/${s.id}`} className="hover:underline">{s.name}</Link></td>
                  <td className="p-3"><VerificationBadge isDemo={s.is_demo} /></td>
                  <td className="p-3">{s.applicable_state}</td>
                  <td className="p-3 uppercase">{s.status}</td>
                  <td className="p-3 text-right"><button onClick={() => remove(s.id)} className="text-red-600" aria-label="Delete scheme"><Trash2 className="h-4 w-4" /></button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </AppShell>
  );
}
