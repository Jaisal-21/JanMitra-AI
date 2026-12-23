"use client";

import React, { useState } from "react";
import { Globe, Check } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";
import type { LangCode } from "@/types";

const LANGS: { code: LangCode; name: string; native: string; status: string }[] = [
  { code: "en", name: "English", native: "English (India)", status: "Full UI + NLP + Voice" },
  { code: "ta", name: "Tamil", native: "தமிழ்", status: "UI + NLP + Tanglish + Voice" },
  { code: "hi", name: "Hindi", native: "हिन्दी", status: "UI + NLP + Hinglish + Voice" },
];

export default function LanguageSettingsPage() {
  const { lang, setLang, user } = useApp();
  const [msg, setMsg] = useState("");

  const select = async (code: LangCode) => {
    setLang(code);
    if (user) {
      await apiFetch("/users/me/language", { method: "PATCH", body: JSON.stringify({ preferred_language: code }) }).catch(() => {});
    }
    setMsg(`Language preference updated to ${code.toUpperCase()}.`);
  };

  return (
    <AppShell>
      <div className="max-w-2xl space-y-5">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><Globe className="h-6 w-6 text-secondary" /> Language Preferences</h1>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Architecture is designed to expand smoothly to Telugu, Malayalam, Kannada, Bengali, Marathi, Gujarati, and Punjabi.
        </p>
        {msg && <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 text-xs text-emerald-800">{msg}</div>}
        <div className="space-y-3">
          {LANGS.map((l) => (
            <button
              key={l.code}
              onClick={() => select(l.code)}
              className={`card w-full p-5 flex items-center justify-between text-left transition ${lang === l.code ? "border-navy ring-2 ring-navy/20" : "hover:border-secondary"}`}
            >
              <div>
                <div className="font-bold text-base">{l.native} — {l.name}</div>
                <div className="text-xs text-slate-500">{l.status}</div>
              </div>
              {lang === l.code && <Check className="h-5 w-5 text-emeraldBrand" />}
            </button>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
