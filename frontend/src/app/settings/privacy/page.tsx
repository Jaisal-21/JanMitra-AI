"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { Download, Shield, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function PrivacySettingsPage() {
  const { user, logout, textScale, setTextScale, lowBandwidth, setLowBandwidth, dark, toggleDark } = useApp();
  const router = useRouter();
  const [msg, setMsg] = useState("");

  const exportData = async () => {
    const data = await apiFetch("/users/me/export");
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "janmitra-my-data.json";
    a.click();
    URL.revokeObjectURL(url);
    setMsg("Exported your personal data as JSON.");
  };

  const deleteAccount = async () => {
    if (!confirm("Permanently delete your account and all stored personal data? This cannot be undone.")) return;
    await apiFetch("/users/me", { method: "DELETE" });
    logout();
    router.push("/");
  };

  return (
    <AppShell>
      <div className="max-w-3xl space-y-6">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><Shield className="h-6 w-6 text-emeraldBrand" /> Privacy, Security & Accessibility</h1>
        {msg && <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 text-xs text-emerald-800">{msg}</div>}

        <div className="card p-5 space-y-4">
          <h2 className="font-bold text-sm">Accessibility Controls (WCAG 2.2 AA)</h2>
          <div className="space-y-2 text-xs">
            <label className="font-semibold block">Text Size: {Math.round(textScale * 100)}%</label>
            <input type="range" min={0.9} max={1.3} step={0.05} value={textScale} onChange={(e) => setTextScale(Number(e.target.value))} className="w-full max-w-xs" />
          </div>
          <label className="flex items-center gap-2.5 text-xs cursor-pointer">
            <input type="checkbox" checked={lowBandwidth} onChange={(e) => setLowBandwidth(e.target.checked)} />
            <span>Enable Low-Bandwidth Mode (disables shadows, blur, and animations)</span>
          </label>
          <label className="flex items-center gap-2.5 text-xs cursor-pointer">
            <input type="checkbox" checked={dark} onChange={toggleDark} />
            <span>Accessible Dark Mode</span>
          </label>
        </div>

        <div className="card p-5 space-y-2 text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
          <h2 className="font-bold text-sm text-ink dark:text-white">Privacy-by-Design Commitments</h2>
          <p>• JanMitra AI does <strong>not</strong> collect Aadhaar numbers, banking passwords, payment PINs, or OTPs.</p>
          <p>• Uploaded documents are processed in memory for OCR and raw bytes are discarded automatically.</p>
          <p>• PII redaction filters sensitive numbers/emails before any optional external LLM call.</p>
          <p>• Designed with reference to India&apos;s Digital Personal Data Protection Act, 2023 (not a claim of formal legal certification).</p>
        </div>

        {user && (
          <div className="card p-5 space-y-3">
            <h2 className="font-bold text-sm">Your Data Controls</h2>
            <div className="flex flex-wrap gap-3">
              <button onClick={exportData} className="btn-outline !text-xs"><Download className="h-4 w-4" /> Export My Data (JSON)</button>
              <button onClick={deleteAccount} className="inline-flex items-center gap-2 rounded-xl bg-red-600 hover:bg-red-700 px-4 py-2 text-xs font-semibold text-white">
                <Trash2 className="h-4 w-4" /> Delete Account & Data
              </button>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
