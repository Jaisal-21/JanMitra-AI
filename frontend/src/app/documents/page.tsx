"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { CheckCircle2, FileText, ShieldCheck, Trash2, UploadCloud } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function DocumentsPage() {
  const { user } = useApp();
  const [docs, setDocs] = useState<any[]>([]);
  const [hint, setHint] = useState("income_certificate");
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");
  const [uploading, setUploading] = useState(false);

  const load = () => {
    if (!user) return;
    apiFetch("/documents/").then(setDocs).catch(() => {});
  };
  useEffect(load, [user]);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("doc_type_hint", hint);
      fd.append("save_metadata", user ? "true" : "false");
      const res = await apiFetch("/documents/upload", { method: "POST", body: fd });
      setResult(res);
      load();
    } catch (err: any) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  const confirm = async (id: string) => {
    await apiFetch(`/documents/${id}/confirm`, { method: "POST" });
    load();
  };
  const remove = async (id: string) => {
    await apiFetch(`/documents/${id}`, { method: "DELETE" });
    load();
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2">
              <FileText className="h-6 w-6 text-secondary" /> Document Intelligence & OCR
            </h1>
            <p className="text-xs text-slate-600 dark:text-slate-400">
              Extracts structured fields from PDF/JPG/PNG in memory and checks consistency against your profile. OCR does NOT verify official government authenticity.
            </p>
          </div>
          <Link href="/documents/readiness" className="btn-outline !text-xs">View Readiness Dashboard</Link>
        </div>

        <div className="card p-6 space-y-4">
          <div className="flex flex-wrap items-center gap-3">
            <label className="text-xs font-semibold">Document Type Hint:</label>
            <select value={hint} onChange={(e) => setHint(e.target.value)} className="input-field !w-auto">
              <option value="income_certificate">Income Certificate</option>
              <option value="bonafide_certificate">Bonafide Certificate</option>
              <option value="community_certificate">Community Certificate</option>
              <option value="first_graduate_certificate">First Graduate Certificate</option>
              <option value="residence_certificate">Residence / Nativity Certificate</option>
              <option value="marksheet">Educational Marksheet</option>
              <option value="land_ownership">Land Ownership (Patta/Chitta)</option>
              <option value="disability_certificate">Disability Certificate (consent)</option>
              <option value="ration_card">Ration / Smart Family Card</option>
            </select>
          </div>

          <label className="flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-slate-300 dark:border-slate-700 p-8 cursor-pointer hover:border-secondary transition text-center space-y-2">
            <UploadCloud className="h-10 w-10 text-secondary" />
            <span className="text-sm font-semibold">{uploading ? "Processing document in memory..." : "Upload synthetic PDF, JPG, or PNG (max 5 MB)"}</span>
            <span className="text-[11px] text-slate-500 flex items-center gap-1">
              <ShieldCheck className="h-3.5 w-3.5 text-emeraldBrand" /> Raw uploaded bytes are deleted immediately after processing.
            </span>
            <input type="file" accept=".pdf,.jpg,.jpeg,.png" className="sr-only" onChange={handleUpload} disabled={uploading} />
          </label>
          {error && <div className="rounded-xl bg-red-50 border border-red-200 p-3 text-xs text-red-700">{error}</div>}
        </div>

        {result && (
          <div className="card p-5 space-y-3 border-emerald-200">
            <div className="flex items-center justify-between flex-wrap gap-2">
              <h2 className="font-bold text-sm">Extraction Result: {result.filename}</h2>
              <span className="badge-review">Engine: {result.engine_used} · Confidence: {Math.round((result.confidence_score || 0) * 100)}%</span>
            </div>
            <p className="text-[11px] text-amber-700">{result.authenticity_disclaimer}</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div className="rounded-xl bg-slate-50 dark:bg-slate-800 p-3">
                <p className="font-bold mb-1">Extracted Fields</p>
                {Object.keys(result.extracted_fields || {}).length === 0 ? (
                  <p className="text-slate-500">No structured fields detected automatically.</p>
                ) : (
                  <ul className="space-y-1">
                    {Object.entries(result.extracted_fields).map(([k, v]) => (
                      <li key={k}><strong>{k}:</strong> {String(v)}</li>
                    ))}
                  </ul>
                )}
              </div>
              <div className="rounded-xl bg-slate-50 dark:bg-slate-800 p-3">
                <p className="font-bold mb-1">Profile Consistency Checks</p>
                {(result.consistency_checks || []).length === 0 ? (
                  <p className="text-slate-500">No overlapping profile fields to cross-check.</p>
                ) : (
                  <ul className="space-y-1">
                    {result.consistency_checks.map((c: any, i: number) => (
                      <li key={i}><strong>{c.field}:</strong> {c.status} — {c.note}</li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
            {(result.notes || []).map((n: string, i: number) => (
              <p key={i} className="text-[11px] text-slate-500">• {n}</p>
            ))}
          </div>
        )}

        {user && (
          <div className="card p-5 space-y-3">
            <h2 className="font-bold text-sm">Processed Document Metadata ({docs.length})</h2>
            {docs.length === 0 ? (
              <p className="text-xs text-slate-500">No documents processed yet.</p>
            ) : (
              <div className="space-y-2">
                {docs.map((d) => (
                  <div key={d.id} className="rounded-xl border border-slate-200 dark:border-slate-800 p-3 flex flex-wrap items-center justify-between gap-2 text-xs">
                    <div>
                      <div className="font-semibold">{d.original_filename} <span className="text-slate-400">({d.doc_type})</span></div>
                      <div className="text-[11px] text-slate-500">Status: {d.readiness_status} · Raw file retained: No</div>
                    </div>
                    <div className="flex gap-2">
                      {!d.extraction?.user_confirmed && (
                        <button onClick={() => confirm(d.id)} className="btn-outline !py-1 !px-2.5 !text-[11px]">
                          <CheckCircle2 className="h-3.5 w-3.5 text-emeraldBrand" /> Confirm
                        </button>
                      )}
                      <button onClick={() => remove(d.id)} className="p-1.5 rounded-lg text-red-600 hover:bg-red-50" aria-label="Delete document metadata">
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
}
