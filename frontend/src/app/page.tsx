"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight, CheckCircle2, FileText, Globe2, GraduationCap, HeartPulse,
  Home, Mic, Search, ShieldCheck, Sparkles, Sprout, Store, Users, Wallet,
  HelpCircle, ChevronDown, Zap, Layers,
} from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { VerificationBadge } from "@/components/OutcomeBadge";
import {
  FarmerIllustration,
  StudentIllustration,
  SeniorIllustration,
  WomenEntrepreneurIllustration,
} from "@/components/PersonaIllustrations";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";
import { apiFetch } from "@/lib/api";
import type { SchemeSummary } from "@/types";

const CATEGORIES = [
  { slug: "education", key: "cat_education", icon: GraduationCap, color: "bg-blue-50 text-blue-700" },
  { slug: "agriculture", key: "cat_agriculture", icon: Sprout, color: "bg-emerald-50 text-emerald-700" },
  { slug: "healthcare", key: "cat_healthcare", icon: HeartPulse, color: "bg-rose-50 text-rose-700" },
  { slug: "housing", key: "cat_housing", icon: Home, color: "bg-amber-50 text-amber-700" },
  { slug: "entrepreneurship", key: "cat_business", icon: Store, color: "bg-indigo-50 text-indigo-700" },
  { slug: "women-and-child-development", key: "cat_women", icon: Users, color: "bg-pink-50 text-pink-700" },
  { slug: "pension", key: "cat_pension", icon: Wallet, color: "bg-slate-100 text-slate-700" },
  { slug: "skill-development", key: "cat_skills", icon: Sparkles, color: "bg-orange-50 text-orange-700" },
];

export default function LandingPage() {
  const { lang } = useApp();
  const router = useRouter();
  const [search, setSearch] = useState("");
  const [featured, setFeatured] = useState<SchemeSummary[]>([]);
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  useEffect(() => {
    apiFetch<{ items: SchemeSummary[] }>("/schemes/search?include_demo=false&page_size=6")
      .then((res) => setFeatured(res.items || []))
      .catch(() => {});
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    router.push(`/schemes?q=${encodeURIComponent(search.trim())}`);
  };

  const personas = [
    {
      title: tr(lang, "persona_farmer_t"),
      desc: tr(lang, "persona_farmer_d"),
      href: "/eligibility?occupation=farmer",
      accent: "hover:border-emerald-400",
      Illustration: FarmerIllustration,
    },
    {
      title: tr(lang, "persona_student_t"),
      desc: tr(lang, "persona_student_d"),
      href: "/eligibility?occupation=student",
      accent: "hover:border-blue-400",
      Illustration: StudentIllustration,
    },
    {
      title: tr(lang, "persona_senior_t"),
      desc: tr(lang, "persona_senior_d"),
      href: "/eligibility?occupation=retired",
      accent: "hover:border-amber-400",
      Illustration: SeniorIllustration,
    },
    {
      title: tr(lang, "persona_women_t"),
      desc: tr(lang, "persona_women_d"),
      href: "/eligibility?occupation=entrepreneur",
      accent: "hover:border-pink-400",
      Illustration: WomenEntrepreneurIllustration,
    },
  ];

  const faqs = [
    { q: tr(lang, "faq_1_q"), a: tr(lang, "faq_1_a") },
    { q: tr(lang, "faq_2_q"), a: tr(lang, "faq_2_a") },
    { q: tr(lang, "faq_3_q"), a: tr(lang, "faq_3_a") },
    { q: tr(lang, "faq_4_q"), a: tr(lang, "faq_4_a") },
  ];

  const previewTags =
    lang === "ta"
      ? ["மாணவர் · பொறியியல்", "3-ஆம் ஆண்டு", "தமிழ்நாடு", "வருமானம் ₹2,00,000", "முதல் பட்டதாரி"]
      : lang === "hi"
      ? ["छात्र · इंजीनियरिंग", "तृतीय वर्ष", "तमिलनाडु", "आय ₹2,00,000", "प्रथम स्नातक"]
      : ["Student · Engineering", "Year 3", "Tamil Nadu", "Income ₹2,00,000", "First Graduate"];

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main id="main-content" className="flex-1">
        {/* Hero */}
        <section className="relative overflow-hidden bg-gradient-to-br from-navy-900 via-navy to-[#16497F] text-white">
          <div className="absolute inset-0 opacity-20 bg-[radial-gradient(circle_at_15%_20%,#F58A24,transparent_38%),radial-gradient(circle_at_85%_75%,#2563EB,transparent_45%),radial-gradient(circle_at_55%_10%,#15803D,transparent_30%)]" />
          <div className="absolute inset-0 opacity-[0.04] bg-[linear-gradient(to_right,#ffffff_1px,transparent_1px),linear-gradient(to_bottom,#ffffff_1px,transparent_1px)] bg-[size:44px_44px]" />
          <div className="relative mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-16 lg:py-24 grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
            <div className="lg:col-span-7 space-y-6">
              <span className="inline-flex items-center gap-2 rounded-full bg-white/10 border border-white/20 px-3.5 py-1.5 text-xs font-medium text-saffron-100 backdrop-blur-sm">
                <Sparkles className="h-3.5 w-3.5 text-saffron" />
                {tr(lang, "hero_badge")}
              </span>
              <h1 className="text-3xl sm:text-5xl font-extrabold leading-tight tracking-tight">
                {tr(lang, "hero_title")}
              </h1>
              <p className="text-base sm:text-lg text-blue-100 max-w-2xl leading-relaxed">
                {tr(lang, "hero_subtitle")}
              </p>

              {/* Highlight Stat Badges */}
              <div className="flex flex-wrap gap-2.5 pt-1">
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-white/10 border border-white/15 px-3 py-1.5 text-xs font-semibold text-white">
                  <Layers className="h-3.5 w-3.5 text-saffron" /> {tr(lang, "stat_central_state")}
                </span>
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-white/10 border border-white/15 px-3 py-1.5 text-xs font-semibold text-white">
                  <Globe2 className="h-3.5 w-3.5 text-emerald-300" /> {tr(lang, "stat_languages")}
                </span>
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-white/10 border border-white/15 px-3 py-1.5 text-xs font-semibold text-white">
                  <Zap className="h-3.5 w-3.5 text-amber-300" /> {tr(lang, "stat_instant")}
                </span>
              </div>

              <div className="flex flex-wrap gap-3 pt-2">
                <Link href="/eligibility" className="btn-accent !px-6 !py-3 !text-sm shadow-elevated">
                  {tr(lang, "hero_cta_primary")}
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  href="/chat"
                  className="inline-flex items-center gap-2 rounded-xl bg-white/10 hover:bg-white/20 border border-white/25 px-5 py-3 text-sm font-semibold text-white transition"
                >
                  {tr(lang, "hero_cta_secondary")}
                </Link>
                <Link
                  href="/voice"
                  aria-label={tr(lang, "voice")}
                  className="inline-flex items-center justify-center rounded-xl bg-emeraldBrand hover:bg-emerald-700 px-4 py-3 text-white shadow-elevated transition"
                  title={tr(lang, "voice")}
                >
                  <Mic className="h-5 w-5" />
                </Link>
              </div>
              <form onSubmit={handleSearch} className="pt-2 max-w-xl flex gap-2">
                <div className="relative flex-1">
                  <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" aria-hidden="true" />
                  <input
                    type="search"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    placeholder={tr(lang, "search_placeholder")}
                    className="w-full rounded-xl bg-white text-ink pl-10 pr-4 py-3 text-sm shadow-lg focus:outline-none focus:ring-2 focus:ring-saffron"
                  />
                </div>
                <button type="submit" className="rounded-xl bg-secondary hover:bg-blue-700 px-5 py-3 text-sm font-semibold text-white shrink-0 shadow-lg">
                  {tr(lang, "search_btn")}
                </button>
              </form>
            </div>

            {/* Interactive Preview Card */}
            <div className="lg:col-span-5">
              <div className="rounded-2xl bg-white dark:bg-slate-900 text-ink dark:text-slate-100 p-5 shadow-elevated border border-white/20 space-y-4">
                <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                  <span className="text-xs font-bold text-navy dark:text-blue-300 flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full bg-emeraldBrand" />
                    {tr(lang, "preview_title")}
                  </span>
                  <span className="text-[11px] text-slate-400">{tr(lang, "preview_sample_label")}</span>
                </div>
                <div className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3 text-xs leading-relaxed">
                  &ldquo;{tr(lang, "preview_sample_text")}&rdquo;
                </div>
                <div className="rounded-xl bg-navy-50 dark:bg-navy-900/60 border border-navy-100 dark:border-navy-800 p-3 space-y-2 text-xs">
                  <p className="font-semibold text-navy dark:text-blue-200">{tr(lang, "preview_extracted")}</p>
                  <div className="flex flex-wrap gap-1.5">
                    {previewTags.map((tag) => (
                      <span key={tag} className="rounded-full bg-white dark:bg-slate-800 px-2 py-0.5 text-[11px] font-medium border border-slate-200 dark:border-slate-700">
                        {tag}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between gap-2 rounded-lg border border-emerald-200 bg-emerald-50/70 dark:bg-emerald-950/40 dark:border-emerald-800 px-3 py-2">
                    <span className="font-medium">TN First-Gen Graduate Concession</span>
                    <span className="badge-pass shrink-0 !text-[10px] !py-0.5">
                      <CheckCircle2 className="h-3 w-3" /> {tr(lang, "preview_eligible")}
                    </span>
                  </div>
                  <div className="flex items-center justify-between gap-2 rounded-lg border border-emerald-200 bg-emerald-50/70 dark:bg-emerald-950/40 dark:border-emerald-800 px-3 py-2">
                    <span className="font-medium">Tamil Nadu First-Gen Engineering Merit Stipend</span>
                    <span className="badge-pass shrink-0 !text-[10px] !py-0.5">
                      <CheckCircle2 className="h-3 w-3" /> {tr(lang, "preview_eligible")}
                    </span>
                  </div>
                  <div className="flex items-center justify-between gap-2 rounded-lg border border-amber-200 bg-amber-50/70 dark:bg-amber-950/40 dark:border-amber-800 px-3 py-2">
                    <span className="font-medium">AICTE / NSP Scholarships</span>
                    <span className="badge-unknown shrink-0 !text-[10px] !py-0.5">{tr(lang, "preview_info_needed")}</span>
                  </div>
                </div>
                <Link href="/chat" className="btn-primary w-full !text-xs">
                  {tr(lang, "preview_cta")} <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            </div>
          </div>
        </section>

        {/* Citizen Personas Section */}
        <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-14">
          <div className="text-center max-w-2xl mx-auto mb-10 space-y-2">
            <h2 className="text-2xl sm:text-3xl font-extrabold text-navy dark:text-white">
              {tr(lang, "personas_title")}
            </h2>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              {tr(lang, "personas_sub")}
            </p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {personas.map((p) => {
              const Illustration = p.Illustration;
              return (
                <div
                  key={p.title}
                  className={`card p-4 flex flex-col gap-3 transition duration-200 hover:-translate-y-1 hover:shadow-elevated ${p.accent}`}
                >
                  <Illustration />
                  <div className="space-y-1 flex-1 px-1">
                    <h3 className="font-bold text-base text-navy dark:text-white">{p.title}</h3>
                    <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{p.desc}</p>
                  </div>
                  <Link
                    href={p.href}
                    className="mt-1 inline-flex items-center justify-center gap-1.5 rounded-xl bg-navy-50 dark:bg-navy-900/70 hover:bg-navy hover:text-white text-navy dark:text-blue-200 px-3.5 py-2.5 text-xs font-semibold transition"
                  >
                    {tr(lang, "persona_cta")}
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              );
            })}
          </div>
        </section>

        {/* Browse Categories */}
        <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 pb-14">
          <div className="flex flex-wrap items-end justify-between gap-4 mb-6">
            <div>
              <h2 className="text-2xl font-bold">{tr(lang, "browse_title")}</h2>
              <p className="text-sm text-slate-600 dark:text-slate-400">{tr(lang, "browse_sub")}</p>
            </div>
            <Link href="/schemes" className="text-sm font-semibold text-secondary hover:underline flex items-center gap-1">
              {tr(lang, "view_all_schemes")} <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {CATEGORIES.map((c) => {
              const Icon = c.icon;
              return (
                <Link
                  key={c.slug}
                  href={`/schemes?category=${c.slug}`}
                  className="card p-4 flex items-center gap-3 hover:border-secondary transition group"
                >
                  <div className={`p-2.5 rounded-xl ${c.color}`}>
                    <Icon className="h-5 w-5" aria-hidden="true" />
                  </div>
                  <span className="text-sm font-semibold group-hover:text-secondary transition">{tr(lang, c.key)}</span>
                </Link>
              );
            })}
          </div>
        </section>

        {/* How it works */}
        <section className="bg-white dark:bg-slate-900 border-y border-slate-200 dark:border-slate-800 py-14">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <h2 className="text-2xl font-bold text-center mb-2">{tr(lang, "how_title")}</h2>
            <p className="text-sm text-slate-600 dark:text-slate-400 text-center max-w-2xl mx-auto mb-10">
              {tr(lang, "how_sub")}
            </p>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              {[
                { icon: Globe2, title: tr(lang, "how_1_t"), desc: tr(lang, "how_1_d") },
                { icon: ShieldCheck, title: tr(lang, "how_2_t"), desc: tr(lang, "how_2_d") },
                { icon: FileText, title: tr(lang, "how_3_t"), desc: tr(lang, "how_3_d") },
                { icon: Users, title: tr(lang, "how_4_t"), desc: tr(lang, "how_4_d") },
              ].map((s) => {
                const Icon = s.icon;
                return (
                  <div key={s.title} className="card p-5 space-y-3 bg-surface dark:bg-slate-950">
                    <div className="h-10 w-10 rounded-xl bg-navy text-white flex items-center justify-center">
                      <Icon className="h-5 w-5" aria-hidden="true" />
                    </div>
                    <h3 className="font-bold text-sm">{s.title}</h3>
                    <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{s.desc}</p>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* Reference Schemes */}
        <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-14">
          <div className="flex flex-wrap items-end justify-between gap-4 mb-6">
            <div>
              <h2 className="text-2xl font-bold">{tr(lang, "featured_title")}</h2>
              <p className="text-sm text-slate-600 dark:text-slate-400">{tr(lang, "featured_sub")}</p>
            </div>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {featured.map((s) => (
              <Link key={s.id} href={`/schemes/${s.id}`} className="card p-5 flex flex-col gap-3 hover:border-secondary transition">
                <div className="flex items-center justify-between gap-2">
                  <VerificationBadge isDemo={s.is_demo} status={s.verification_status} />
                  <span className="text-[11px] font-semibold uppercase text-slate-500">
                    {s.government_level === "central" ? tr(lang, "central") : s.applicable_state}
                  </span>
                </div>
                <h3 className="font-bold text-sm leading-snug text-navy dark:text-blue-200">
                  {lang === "ta" && s.name_ta ? s.name_ta : lang === "hi" && s.name_hi ? s.name_hi : s.name}
                </h3>
                <p className="text-xs text-slate-600 dark:text-slate-400 line-clamp-2 flex-1">{s.short_description}</p>
                <div className="text-xs font-semibold text-secondary flex items-center gap-1">
                  {tr(lang, "view_details")} <ArrowRight className="h-3.5 w-3.5" />
                </div>
              </Link>
            ))}
          </div>
        </section>

        {/* Trust & FAQ */}
        <section className="bg-slate-100/70 dark:bg-slate-900/60 border-t border-slate-200 dark:border-slate-800 py-14">
          <div className="mx-auto max-w-4xl px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-center gap-2 mb-6">
              <HelpCircle className="h-5 w-5 text-navy dark:text-blue-300" />
              <h2 className="text-2xl font-bold">{tr(lang, "faq_title")}</h2>
            </div>
            <div className="space-y-3">
              {faqs.map((f, idx) => (
                <div key={idx} className="card overflow-hidden">
                  <button
                    onClick={() => setOpenFaq(openFaq === idx ? null : idx)}
                    className="w-full px-5 py-4 flex items-center justify-between text-left text-sm font-semibold"
                    aria-expanded={openFaq === idx}
                  >
                    {f.q}
                    <ChevronDown className={`h-4 w-4 transition ${openFaq === idx ? "rotate-180" : ""}`} />
                  </button>
                  {openFaq === idx && (
                    <div className="px-5 pb-4 text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{f.a}</div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>
      <Footer />
    </div>
  );
}
