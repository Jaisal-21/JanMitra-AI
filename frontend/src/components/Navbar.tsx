"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Globe, Menu, Moon, Sun, X, LogOut, LayoutDashboard, Shield } from "lucide-react";
import { Logo } from "@/components/Logo";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";
import type { LangCode } from "@/types";

export function Navbar() {
  const { user, lang, setLang, dark, toggleDark, logout } = useApp();
  const [open, setOpen] = useState(false);
  const pathname = usePathname();

  const links = [
    { href: "/", label: tr(lang, "nav_home") },
    { href: "/schemes", label: tr(lang, "nav_schemes") },
    { href: "/eligibility", label: tr(lang, "nav_eligibility") },
    { href: "/chat", label: tr(lang, "nav_assistant") },
    { href: "/about", label: tr(lang, "nav_about") },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 dark:border-slate-800 bg-white/95 dark:bg-slate-950/95 backdrop-blur">
      <div className="bg-navy text-white text-[11px] py-1.5 px-4 text-center">
        {tr(lang, "disclaimer_short")}
      </div>
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        <Link href="/" className="shrink-0" aria-label="JanMitra AI Home">
          <Logo size={34} />
        </Link>

        <nav className="hidden lg:flex items-center gap-1" aria-label="Main navigation">
          {links.map((l) => {
            const active = pathname === l.href;
            return (
              <Link
                key={l.href}
                href={l.href}
                className={`px-3 py-2 rounded-lg text-sm font-medium transition ${
                  active
                    ? "bg-navy-50 text-navy dark:bg-navy-900 dark:text-blue-200"
                    : "text-slate-600 hover:text-navy hover:bg-slate-50 dark:text-slate-300 dark:hover:bg-slate-900"
                }`}
              >
                {l.label}
              </Link>
            );
          })}
        </nav>

        <div className="hidden md:flex items-center gap-2">
          <div className="relative flex items-center">
            <Globe className="h-4 w-4 text-slate-500 absolute left-2.5 pointer-events-none" aria-hidden="true" />
            <select
              aria-label="Select Language"
              value={lang}
              onChange={(e) => setLang(e.target.value as LangCode)}
              className="rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 pl-8 pr-2.5 py-1.5 text-xs font-semibold text-ink dark:text-slate-100"
            >
              <option value="en">English</option>
              <option value="ta">தமிழ்</option>
              <option value="hi">हिन्दी</option>
            </select>
          </div>
          <button
            onClick={toggleDark}
            aria-label={dark ? "Switch to light mode" : "Switch to dark mode"}
            className="p-2 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800"
          >
            {dark ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-slate-600" />}
          </button>

          {user ? (
            <div className="flex items-center gap-2">
              <Link href={user.role === "admin" ? "/admin" : "/dashboard"} className="btn-primary !py-2 !px-3.5 !text-xs">
                {user.role === "admin" ? <Shield className="h-3.5 w-3.5" /> : <LayoutDashboard className="h-3.5 w-3.5" />}
                {user.role === "admin" ? tr(lang, "admin") : tr(lang, "dashboard")}
              </Link>
              <button
                onClick={logout}
                aria-label={tr(lang, "nav_logout")}
                className="p-2 rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-red-50 hover:text-red-700 dark:hover:bg-red-950/40"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </div>
          ) : (
            <>
              <Link href="/login" className="btn-outline !py-2 !px-3.5 !text-xs">
                {tr(lang, "nav_login")}
              </Link>
              <Link href="/register" className="btn-accent !py-2 !px-3.5 !text-xs">
                {tr(lang, "nav_start")}
              </Link>
            </>
          )}
        </div>

        <button
          onClick={() => setOpen((v) => !v)}
          className="lg:hidden p-2 rounded-lg border border-slate-200 dark:border-slate-700"
          aria-label="Toggle navigation menu"
          aria-expanded={open}
        >
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {open && (
        <div className="lg:hidden border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 px-4 py-4 space-y-2">
          {links.map((l) => (
            <Link
              key={l.href}
              href={l.href}
              onClick={() => setOpen(false)}
              className="block rounded-lg px-3 py-2 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800"
            >
              {l.label}
            </Link>
          ))}
          <div className="pt-2 flex flex-wrap gap-2 border-t border-slate-200 dark:border-slate-800">
            <select
              aria-label="Select Language"
              value={lang}
              onChange={(e) => setLang(e.target.value as LangCode)}
              className="rounded-lg border border-slate-300 dark:border-slate-700 px-3 py-2 text-xs bg-white dark:bg-slate-900"
            >
              <option value="en">English</option>
              <option value="ta">தமிழ்</option>
              <option value="hi">हिन्दी</option>
            </select>
            {user ? (
              <Link href={user.role === "admin" ? "/admin" : "/dashboard"} onClick={() => setOpen(false)} className="btn-primary !text-xs">
                {user.role === "admin" ? tr(lang, "admin") : tr(lang, "dashboard")}
              </Link>
            ) : (
              <>
                <Link href="/login" onClick={() => setOpen(false)} className="btn-outline !text-xs">{tr(lang, "nav_login")}</Link>
                <Link href="/register" onClick={() => setOpen(false)} className="btn-accent !text-xs">{tr(lang, "nav_start")}</Link>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  );
}
