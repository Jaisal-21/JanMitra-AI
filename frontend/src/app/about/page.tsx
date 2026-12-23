import React from "react";
import Link from "next/link";
import { ShieldCheck, Cpu, Globe2, Scale, Lock, ArrowRight } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";

export default function AboutPage() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main id="main-content" className="flex-1 mx-auto max-w-5xl px-4 sm:px-6 lg:px-8 py-12 space-y-8">
        <div className="space-y-3">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-navy-50 dark:bg-navy-900/60 border border-navy-200 dark:border-navy-700 px-3 py-1 text-xs font-semibold text-navy dark:text-blue-200">
            <ShieldCheck className="h-3.5 w-3.5 text-emeraldBrand" /> Independent Citizen Assistance Platform
          </span>
          <h1 className="text-3xl font-extrabold text-navy dark:text-white">About Us &amp; Transparency</h1>
          <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed max-w-3xl">
            JanMitra AI helps citizens across India discover Central and State government welfare schemes, understand eligibility requirements in plain language, prepare required documents, and navigate directly to official government portals. We are not affiliated with, endorsed by, or operating on behalf of any government agency.
          </p>
        </div>

        {/* Mission */}
        <div className="card p-6 bg-gradient-to-br from-navy-50 to-white dark:from-slate-900 dark:to-slate-950 border-navy-100 dark:border-slate-800 space-y-2">
          <h2 className="font-bold text-base text-navy dark:text-white">Our Mission</h2>
          <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
            Public welfare benefits should be simple to understand and accessible to everyone — regardless of technical literacy, education, or preferred language. JanMitra AI removes jargon and fragmented portal searches by pairing conversational guidance with clear, verifiable eligibility checklists.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {[
            {
              icon: Scale,
              title: "How Eligibility Matching Works",
              desc: "AI models can misread income caps or age cutoffs. JanMitra AI strictly separates language understanding from eligibility decisions: structured, versioned rules evaluate every criterion deterministically, and missing details are marked 'Additional Info Required' instead of automatically failing.",
            },
            {
              icon: Cpu,
              title: "Transparent Multi-Step Guidance",
              desc: "Every query flows through coordinated steps: language detection, profile extraction, hybrid policy retrieval, deterministic rule evaluation, document checklist checks, and source-citation verification before producing a citizen-friendly response.",
            },
            {
              icon: Globe2,
              title: "Multilingual & Accessible by Design",
              desc: "Available in English, Tamil (தமிழ்), and Hindi (हिन्दी), including mixed-language queries (Tanglish and Hinglish). Built with adjustable text size, dark mode, low-bandwidth mode, keyboard navigation, and voice support.",
            },
            {
              icon: Lock,
              title: "Privacy & DPDP Act Alignment",
              desc: "Designed with reference to India's Digital Personal Data Protection (DPDP) Act, 2023. We never collect Aadhaar numbers, OTPs, banking passwords, or payment PINs. Uploaded documents for OCR are processed in memory and raw files are discarded immediately.",
            },
          ].map((c) => {
            const Icon = c.icon;
            return (
              <div key={c.title} className="card p-5 space-y-2">
                <Icon className="h-6 w-6 text-saffron" />
                <h2 className="font-bold text-base text-navy dark:text-blue-200">{c.title}</h2>
                <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{c.desc}</p>
              </div>
            );
          })}
        </div>

        <div className="card p-6 bg-navy-50 dark:bg-slate-900 space-y-3 text-xs">
          <h2 className="font-bold text-sm text-navy dark:text-white">Independent Platform &amp; Data Integrity</h2>
          <p className="leading-relaxed text-slate-700 dark:text-slate-300">
            All official scheme references link directly to government portals such as <strong>myscheme.gov.in</strong>, <strong>scholarships.gov.in</strong>, <strong>pmkisan.gov.in</strong>, and <strong>tn.gov.in</strong>. Sample test entries used to illustrate platform capabilities are clearly labeled and kept strictly isolated from official scheme references. Always verify final deadlines, benefits, and eligibility criteria on the concerned official portal before applying.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <Link href="/analytics" className="btn-primary !text-xs">
              View System Analytics <ArrowRight className="h-3.5 w-3.5" />
            </Link>
            <Link href="/eligibility" className="btn-outline !text-xs">Check Eligibility</Link>
            <Link href="/settings/privacy" className="btn-outline !text-xs">Privacy Controls</Link>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}
