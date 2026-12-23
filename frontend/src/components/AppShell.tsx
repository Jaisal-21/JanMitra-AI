"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard, MessageSquare, Mic, Search, CheckSquare, Sparkles,
  FileText, ClipboardCheck, Users, Bookmark, ListChecks, Bell,
  UserCircle, Globe, Shield, HelpCircle, MessageCircle, BarChart3,
  Database, Scale, FileSearch, GitCompare, Settings,
} from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";

const CITIZEN_NAV = [
  { href: "/dashboard", key: "dashboard", icon: LayoutDashboard },
  { href: "/chat", key: "chat", icon: MessageSquare },
  { href: "/voice", key: "voice", icon: Mic },
  { href: "/schemes", key: "explore_schemes", icon: Search },
  { href: "/eligibility", key: "eligibility", icon: CheckSquare },
  { href: "/recommendations", key: "recommendations", icon: Sparkles },
  { href: "/documents", key: "documents", icon: FileText },
  { href: "/documents/readiness", key: "doc_readiness", icon: ClipboardCheck },
  { href: "/family", key: "family", icon: Users },
  { href: "/saved", key: "saved", icon: Bookmark },
  { href: "/applications", key: "tracker", icon: ListChecks },
  { href: "/notifications", key: "notifications", icon: Bell },
  { href: "/profile", key: "profile", icon: UserCircle },
  { href: "/settings/language", key: "language_pref", icon: Globe },
  { href: "/settings/privacy", key: "privacy_a11y", icon: Shield },
  { href: "/help", key: "help_support", icon: HelpCircle },
  { href: "/feedback", key: "feedback", icon: MessageCircle },
];

const ADMIN_NAV = [
  { href: "/admin", key: "admin_overview", icon: LayoutDashboard },
  { href: "/admin/schemes", key: "admin_schemes", icon: Database },
  { href: "/admin/rules", key: "admin_rules", icon: Scale },
  { href: "/admin/documents", key: "admin_docs", icon: FileSearch },
  { href: "/admin/policies", key: "admin_policies", icon: GitCompare },
  { href: "/admin/analytics", key: "admin_analytics", icon: BarChart3 },
  { href: "/dashboard", key: "citizen_view", icon: Settings },
];

export function AppShell({
  children,
  mode = "citizen",
  hideSidebarWhenGuest = false,
}: {
  children: React.ReactNode;
  mode?: "citizen" | "admin";
  hideSidebarWhenGuest?: boolean;
}) {
  const pathname = usePathname();
  const { user, loadingAuth, lang } = useApp();
  const items = mode === "admin" ? ADMIN_NAV : CITIZEN_NAV;
  const showSidebar = !(hideSidebarWhenGuest && !loadingAuth && !user);

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <div className={`flex-1 mx-auto w-full ${showSidebar ? "max-w-7xl" : "max-w-5xl"} px-4 sm:px-6 lg:px-8 py-6 flex flex-col lg:flex-row gap-6`}>
        {showSidebar && (
          <aside className="lg:w-60 shrink-0" aria-label="Sidebar navigation">
            <div className="card p-3 lg:sticky lg:top-28">
              <p className="px-3 pb-2 text-[11px] font-bold uppercase tracking-wider text-slate-400">
                {mode === "admin" ? tr(lang, "sidebar_admin") : tr(lang, "sidebar_citizen")}
              </p>
              <nav className="flex lg:flex-col gap-1 overflow-x-auto pb-1 lg:pb-0">
                {items.map((item) => {
                  const Icon = item.icon;
                  const active = pathname === item.href;
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={`flex items-center gap-2.5 whitespace-nowrap rounded-xl px-3 py-2 text-xs font-medium transition ${
                        active
                          ? "bg-navy text-white shadow-sm"
                          : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
                      }`}
                    >
                      <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                      {tr(lang, item.key)}
                    </Link>
                  );
                })}
              </nav>
            </div>
          </aside>
        )}
        <main id="main-content" className="flex-1 min-w-0">
          {children}
        </main>
      </div>
      <Footer />
    </div>
  );
}
