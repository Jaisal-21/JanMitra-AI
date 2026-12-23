"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Bell, CheckCheck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function NotificationsPage() {
  const { user, loadingAuth } = useApp();
  const [items, setItems] = useState<any[]>([]);

  const load = () => {
    if (!user) return;
    apiFetch("/notifications/").then(setItems).catch(() => {});
  };
  useEffect(load, [user]);

  const markRead = async (id: string) => {
    await apiFetch(`/notifications/${id}/read`, { method: "POST" });
    load();
  };
  const readAll = async () => {
    await apiFetch("/notifications/read-all", { method: "POST" });
    load();
  };

  if (loadingAuth) return <AppShell><div className="card p-6 text-sm">Loading...</div></AppShell>;
  if (!user) return <AppShell><div className="card p-8 text-center space-y-3"><h1 className="text-xl font-bold">Sign in to view Notifications</h1><Link href="/login" className="btn-primary">Sign In</Link></div></AppShell>;

  return (
    <AppShell>
      <div className="space-y-5">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><Bell className="h-6 w-6 text-saffron" /> Notifications</h1>
          <button onClick={readAll} className="btn-outline !text-xs"><CheckCheck className="h-4 w-4" /> Mark all read</button>
        </div>
        {items.length === 0 ? (
          <div className="card p-8 text-center text-sm text-slate-500">No notifications yet.</div>
        ) : (
          <div className="space-y-3">
            {items.map((n) => (
              <div key={n.id} className={`card p-4 flex items-start justify-between gap-4 ${n.is_read ? "opacity-75" : "border-l-4 border-l-saffron"}`}>
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-bold uppercase text-slate-500">{n.category.replace("_", " ")}</span>
                    {!n.is_read && <span className="h-2 w-2 rounded-full bg-saffron" />}
                  </div>
                  <h2 className="font-bold text-sm">{n.title}</h2>
                  <p className="text-xs text-slate-600 dark:text-slate-400">{n.body}</p>
                  {n.link_url && <Link href={n.link_url} className="text-xs font-semibold text-secondary hover:underline inline-block pt-1">Open →</Link>}
                </div>
                {!n.is_read && (
                  <button onClick={() => markRead(n.id)} className="btn-outline !py-1 !px-2.5 !text-[11px] shrink-0">Mark read</button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
