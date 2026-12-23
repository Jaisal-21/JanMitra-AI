"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Bookmark, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { VerificationBadge } from "@/components/OutcomeBadge";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function SavedSchemesPage() {
  const { user, loadingAuth } = useApp();
  const [items, setItems] = useState<any[]>([]);

  const load = () => {
    if (!user) return;
    apiFetch("/schemes/saved").then(setItems).catch(() => {});
  };
  useEffect(load, [user]);

  const unsave = async (schemeId: string) => {
    await apiFetch(`/schemes/${schemeId}/save`, { method: "DELETE" });
    load();
  };

  if (loadingAuth) return <AppShell><div className="card p-6 text-sm">Loading saved schemes...</div></AppShell>;
  if (!user) return <AppShell><div className="card p-8 text-center space-y-3"><h1 className="text-xl font-bold">Sign in to view Saved Schemes</h1><Link href="/login" className="btn-primary">Sign In</Link></div></AppShell>;

  return (
    <AppShell>
      <div className="space-y-5">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2">
          <Bookmark className="h-6 w-6 text-secondary" /> Saved Schemes ({items.length})
        </h1>
        {items.length === 0 ? (
          <div className="card p-8 text-center text-sm text-slate-500">
            No schemes saved yet. <Link href="/schemes" className="text-secondary underline">Explore schemes</Link> to bookmark them here.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {items.map((it) => (
              <div key={it.id} className="card p-5 space-y-2">
                <div className="flex items-center justify-between">
                  <VerificationBadge isDemo={it.scheme.is_demo} />
                  <button onClick={() => unsave(it.scheme_id)} className="text-slate-400 hover:text-red-600" aria-label="Remove saved scheme"><Trash2 className="h-4 w-4" /></button>
                </div>
                <Link href={`/schemes/${it.scheme_id}`} className="font-bold text-sm hover:text-secondary block">{it.scheme.name}</Link>
                <p className="text-xs text-slate-600 dark:text-slate-400">{it.scheme.short_description}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
