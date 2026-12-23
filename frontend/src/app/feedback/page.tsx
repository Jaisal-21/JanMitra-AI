"use client";

import React, { useState } from "react";
import { MessageCircle, Send } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

export default function FeedbackPage() {
  const [form, setForm] = useState({ feedback_type: "general", subject: "", description: "", rating: 5 });
  const [msg, setMsg] = useState("");

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch("/feedback/", { method: "POST", body: JSON.stringify(form) });
    setMsg(res.message);
    setForm({ feedback_type: "general", subject: "", description: "", rating: 5 });
  };

  return (
    <AppShell>
      <div className="max-w-2xl space-y-5">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><MessageCircle className="h-6 w-6 text-saffron" /> Feedback & Error Reporting</h1>
        <p className="text-xs text-slate-600 dark:text-slate-400">Report outdated scheme information, eligibility discrepancies, bugs, or feature ideas.</p>
        {msg && <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 text-xs text-emerald-800">{msg}</div>}
        <form onSubmit={submit} className="card p-6 space-y-4">
          <div className="grid grid-cols-2 gap-3 text-xs">
            <div>
              <label className="font-semibold block mb-1">Type</label>
              <select value={form.feedback_type} onChange={(e) => setForm({ ...form, feedback_type: e.target.value })} className="input-field">
                <option value="general">General Feedback</option>
                <option value="misinformation">Report Misinformation</option>
                <option value="outdated_scheme">Outdated Scheme Info</option>
                <option value="bug">Technical Bug</option>
                <option value="feature">Feature Suggestion</option>
              </select>
            </div>
            <div>
              <label className="font-semibold block mb-1">Rating (1–5)</label>
              <input type="number" min={1} max={5} value={form.rating} onChange={(e) => setForm({ ...form, rating: Number(e.target.value) })} className="input-field" />
            </div>
          </div>
          <input required placeholder="Subject" value={form.subject} onChange={(e) => setForm({ ...form, subject: e.target.value })} className="input-field" />
          <textarea required rows={4} placeholder="Describe the issue or suggestion..." value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field" />
          <button type="submit" className="btn-primary"><Send className="h-4 w-4" /> Submit Feedback</button>
        </form>
      </div>
    </AppShell>
  );
}
