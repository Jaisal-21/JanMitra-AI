"use client";

import React from "react";
import { CheckCircle2, AlertCircle, XCircle, HelpCircle } from "lucide-react";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";

export function OutcomeBadge({ outcome }: { outcome: string }) {
  const { lang } = useApp();
  if (outcome === "MEETS_RECORDED_CRITERIA" || outcome === "PASS") {
    return (
      <span className="badge-pass">
        <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
        {outcome === "PASS" ? tr(lang, "badge_pass") : tr(lang, "badge_meets")}
      </span>
    );
  }
  if (outcome === "ADDITIONAL_INFORMATION_REQUIRED" || outcome === "UNKNOWN") {
    return (
      <span className="badge-unknown">
        <HelpCircle className="h-3.5 w-3.5" aria-hidden="true" />
        {outcome === "UNKNOWN" ? tr(lang, "badge_unknown") : tr(lang, "badge_info")}
      </span>
    );
  }
  if (outcome === "MANUAL_REVIEW_REQUIRED" || outcome === "REVIEW") {
    return (
      <span className="badge-review">
        <AlertCircle className="h-3.5 w-3.5" aria-hidden="true" />
        {tr(lang, "badge_review")}
      </span>
    );
  }
  return (
    <span className="badge-fail">
      <XCircle className="h-3.5 w-3.5" aria-hidden="true" />
      {outcome === "FAIL" ? tr(lang, "badge_not_met") : tr(lang, "badge_fail")}
    </span>
  );
}

export function VerificationBadge({ isDemo }: { isDemo?: boolean; status?: string }) {
  const { lang } = useApp();
  if (isDemo) {
    return (
      <span className="inline-flex items-center rounded-full bg-emerald-50 dark:bg-emerald-950/50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-800 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
        {tr(lang, "badge_demo")}
      </span>
    );
  }
  return (
    <span className="inline-flex items-center rounded-full bg-navy-50 dark:bg-navy-900/60 px-2.5 py-0.5 text-[11px] font-semibold text-navy dark:text-blue-200 border border-navy-200 dark:border-navy-700">
      {tr(lang, "badge_ref")}
    </span>
  );
}
