import React from "react";
import Link from "next/link";
import { HelpCircle, ExternalLink } from "lucide-react";
import { AppShell } from "@/components/AppShell";

export default function HelpPage() {
  return (
    <AppShell>
      <div className="max-w-3xl space-y-6">
        <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2"><HelpCircle className="h-6 w-6 text-secondary" /> Help & Support</h1>
        <div className="card p-6 space-y-4 text-sm">
          <div>
            <h2 className="font-bold text-navy dark:text-blue-200">Getting Started</h2>
            <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
              You can search schemes and run eligibility checks as a Guest without creating an account. To save schemes, add family members, track applications, or keep chat history, sign up for a citizen account.
            </p>
          </div>
          <div>
            <h2 className="font-bold text-navy dark:text-blue-200">Understanding Eligibility Outcomes</h2>
            <ul className="text-xs text-slate-600 dark:text-slate-400 list-disc list-inside space-y-1 mt-1">
              <li><strong>Meets Recorded Criteria:</strong> All recorded JSON rules passed (not guaranteed government approval).</li>
              <li><strong>Additional Information Required:</strong> No condition failed, but one or more fields were left blank.</li>
              <li><strong>Manual Review Required:</strong> Conflicting data or unstructured rule needs human check.</li>
              <li><strong>Does Not Meet Recorded Criteria:</strong> One or more criteria or exclusions were triggered, or the scheme is expired.</li>
            </ul>
          </div>
          <div>
            <h2 className="font-bold text-navy dark:text-blue-200">Official Government Portals</h2>
            <div className="flex flex-wrap gap-3 pt-2 text-xs">
              <a href="https://www.myscheme.gov.in/" target="_blank" rel="noopener noreferrer" className="btn-outline !text-xs">myScheme <ExternalLink className="h-3.5 w-3.5" /></a>
              <a href="https://scholarships.gov.in/" target="_blank" rel="noopener noreferrer" className="btn-outline !text-xs">NSP <ExternalLink className="h-3.5 w-3.5" /></a>
              <a href="https://www.tn.gov.in/" target="_blank" rel="noopener noreferrer" className="btn-outline !text-xs">Tamil Nadu Portal <ExternalLink className="h-3.5 w-3.5" /></a>
            </div>
          </div>
          <Link href="/feedback" className="btn-primary !text-xs inline-flex">Report Misinformation or Bug</Link>
        </div>
      </div>
    </AppShell>
  );
}
