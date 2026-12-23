"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { FileSearch, Plus } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function AdminDocumentsPage() {
  const { user } = useApp();
  const [docs, setDocs] = useState<any[]>([]);
  const [title, setTitle] = useState("");
  const [text, setText] = useState("");
  const [jur, setJur] = useState("Tamil Nadu");

  const load = () => {
    if (!user || user.role !== "admin") return;
    apiFetch("/admin/documents").then(setDocs).catch(() => {});
  };
  useEffect(load, [user]);

  const ingest = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/admin/documents", { method: "POST", body: JSON.stringify({ title, content_text: text, jurisdiction: jur, is_demo: true }) });
    setTitle(""); setText(""); load();
  };

  if (!user || user.role !== "admin") return <AppShell mode="admin"><div className="card p-6 text-sm">Admin login required. <Link href="/login" className="text-secondary underline">Login</Link></div></AppShell>;

  return (
    <AppShell mode="admin">
      <div className="space-y-5">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><FileSearch className="h-6 w-6 text-secondary" /> Government Document RAG Store</h1>
        <form onSubmit={ingest} className="card p-5 space-y-3 text-xs">
          <p className="font-bold">Ingest New Policy Document (automatically chunked & sanitized)</p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <input required placeholder="Document title" value={title} onChange={(e) => setTitle(e.target.value)} className="input-field md:col-span-2" />
            <input value={jur} onChange={(e) => setJur(e.target.value)} className="input-field" placeholder="Jurisdiction" />
          </div>
          <textarea required rows={3} placeholder="Paste policy text (use # Headings for section tracking)..." value={text} onChange={(e) => setText(e.target.value)} className="input-field" />
          <button type="submit" className="btn-primary !text-xs"><Plus className="h-4 w-4" /> Chunk & Publish to RAG</button>
        </form>
        <div className="card overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900">
              <tr><th className="p-3">Title</th><th className="p-3">Jurisdiction</th><th className="p-3">Chunks</th><th className="p-3">Hash</th></tr>
            </thead>
            <tbody>
              {docs.slice(0, 30).map((d) => (
                <tr key={d.id} className="border-b border-slate-100 dark:border-slate-800">
                  <td className="p-3 font-medium">{d.title}</td>
                  <td className="p-3">{d.jurisdiction}</td>
                  <td className="p-3">{d.chunk_count}</td>
                  <td className="p-3 font-mono text-slate-400">{d.content_hash}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </AppShell>
  );
}
