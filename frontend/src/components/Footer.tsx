"use client";

import React from "react";
import Link from "next/link";
import { Logo } from "@/components/Logo";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";

export function Footer() {
  const { lang } = useApp();
  return (
    <footer className="mt-auto bg-navy-900 text-slate-300 border-t border-navy-800">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-12 grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="space-y-3">
          <div className="bg-white/95 rounded-xl inline-block p-2">
            <Logo size={28} />
          </div>
          <p className="text-xs leading-relaxed text-slate-300">
            {tr(lang, "footer_desc")}
          </p>
          <p className="text-[11px] text-saffron-100">
            {tr(lang, "footer_disclaimer")}
          </p>
        </div>

        <div>
          <h3 className="text-sm font-semibold text-white mb-3">{tr(lang, "footer_platform")}</h3>
          <ul className="space-y-2 text-xs">
            <li><Link href="/schemes" className="hover:text-white">{tr(lang, "explore_schemes")}</Link></li>
            <li><Link href="/eligibility" className="hover:text-white">{tr(lang, "eligibility")}</Link></li>
            <li><Link href="/chat" className="hover:text-white">{tr(lang, "chat")}</Link></li>
            <li><Link href="/voice" className="hover:text-white">{tr(lang, "voice")}</Link></li>
            <li><Link href="/documents" className="hover:text-white">{tr(lang, "documents")}</Link></li>
          </ul>
        </div>

        <div>
          <h3 className="text-sm font-semibold text-white mb-3">{tr(lang, "footer_official")}</h3>
          <ul className="space-y-2 text-xs">
            <li><a href="https://www.myscheme.gov.in/" target="_blank" rel="noopener noreferrer" className="hover:text-white">myScheme Portal ↗</a></li>
            <li><a href="https://scholarships.gov.in/" target="_blank" rel="noopener noreferrer" className="hover:text-white">National Scholarship Portal ↗</a></li>
            <li><a href="https://pmkisan.gov.in/" target="_blank" rel="noopener noreferrer" className="hover:text-white">PM-KISAN Portal ↗</a></li>
            <li><a href="https://www.tn.gov.in/" target="_blank" rel="noopener noreferrer" className="hover:text-white">Government of Tamil Nadu ↗</a></li>
            <li><a href="https://www.tnedistrict.tn.gov.in/" target="_blank" rel="noopener noreferrer" className="hover:text-white">TN e-District Portal ↗</a></li>
          </ul>
        </div>

        <div>
          <h3 className="text-sm font-semibold text-white mb-3">{tr(lang, "footer_transparency")}</h3>
          <ul className="space-y-2 text-xs">
            <li><Link href="/about" className="hover:text-white">{tr(lang, "nav_about")}</Link></li>
            <li><Link href="/settings/privacy" className="hover:text-white">{tr(lang, "privacy_a11y")}</Link></li>
            <li><Link href="/help" className="hover:text-white">{tr(lang, "help_support")}</Link></li>
            <li><Link href="/feedback" className="hover:text-white">{tr(lang, "feedback")}</Link></li>
            <li><Link href="/admin" className="hover:text-white">{tr(lang, "admin")}</Link></li>
          </ul>
        </div>
      </div>
      <div className="border-t border-navy-800 py-4 text-center text-[11px] text-slate-400">
        {tr(lang, "footer_copyright")}
      </div>
    </footer>
  );
}
