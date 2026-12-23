"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ShieldCheck, UserPlus } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";

export default function RegisterPage() {
  const router = useRouter();
  const { loginWithToken } = useApp();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [preferredLanguage, setPreferredLanguage] = useState("en");
  const [consent, setConsent] = useState(true);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await apiFetch("/auth/register", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName.trim(),
          email: email.trim().toLowerCase(),
          password,
          preferred_language: preferredLanguage,
          consent_accepted: consent,
        }),
      });
      loginWithToken(data.access_token, data.user);
      router.push("/onboarding");
    } catch (err: any) {
      setError(err.message || "Registration failed. Please check your details.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main id="main-content" className="flex-1 flex items-center justify-center px-4 py-12">
        <div className="card w-full max-w-md p-7 space-y-6">
          <div>
            <h1 className="text-2xl font-bold text-navy dark:text-white">Create Citizen Account</h1>
            <p className="text-sm text-slate-600 dark:text-slate-400">
              Sign up with your email and password to save schemes, manage family profiles, and track deadlines.
            </p>
          </div>
          {error && (
            <div role="alert" className="rounded-xl border border-red-200 bg-red-50 dark:bg-red-950/50 px-4 py-3 text-xs text-red-700 dark:text-red-300">
              {error}
            </div>
          )}
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label htmlFor="name" className="block text-xs font-semibold mb-1.5">Full Name</label>
              <input id="name" required autoComplete="name" value={fullName} onChange={(e) => setFullName(e.target.value)} className="input-field" placeholder="e.g., Priya Natarajan" />
            </div>
            <div>
              <label htmlFor="reg-email" className="block text-xs font-semibold mb-1.5">Email Address</label>
              <input id="reg-email" type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} className="input-field" placeholder="you@gmail.com" />
            </div>
            <div>
              <label htmlFor="reg-pw" className="block text-xs font-semibold mb-1.5">Password (min 8 characters)</label>
              <input id="reg-pw" type="password" minLength={8} required autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} className="input-field" placeholder="At least 8 characters" />
            </div>
            <div>
              <label htmlFor="reg-lang" className="block text-xs font-semibold mb-1.5">Preferred Language</label>
              <select id="reg-lang" value={preferredLanguage} onChange={(e) => setPreferredLanguage(e.target.value)} className="input-field">
                <option value="en">English</option>
                <option value="ta">தமிழ் (Tamil)</option>
                <option value="hi">हिन्दी (Hindi)</option>
              </select>
            </div>
            <label className="flex items-start gap-2.5 text-xs text-slate-600 dark:text-slate-400">
              <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} className="mt-0.5 rounded" />
              <span>
                I consent to JanMitra AI storing my voluntary profile fields to evaluate scheme eligibility. No Aadhaar, OTP, or banking passwords are requested.
              </span>
            </label>
            <button type="submit" disabled={loading} className="btn-accent w-full">
              <UserPlus className="h-4 w-4" />
              {loading ? "Creating Account..." : "Create Account & Start"}
            </button>
          </form>

          <p className="flex items-center justify-center gap-1.5 text-[11px] text-slate-500">
            <ShieldCheck className="h-3.5 w-3.5 text-emeraldBrand" />
            Secured with encrypted password hashing &amp; private sessions.
          </p>

          <p className="text-center text-xs text-slate-600 dark:text-slate-400">
            Already registered? <Link href="/login" className="font-semibold text-secondary hover:underline">Sign in</Link>
          </p>
        </div>
      </main>
      <Footer />
    </div>
  );
}
