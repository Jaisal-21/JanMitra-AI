"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Mail } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { apiFetch } from "@/lib/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState("");

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch("/auth/forgot-password", {
      method: "POST",
      body: JSON.stringify({ email }),
    });
    setMsg(res.message);
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main id="main-content" className="flex-1 flex items-center justify-center px-4 py-12">
        <div className="card w-full max-w-md p-7 space-y-5">
          <h1 className="text-2xl font-bold text-navy dark:text-white">Reset Password</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">Enter your registered email address.</p>
          {msg && <div className="rounded-xl bg-blue-50 border border-blue-200 p-3 text-xs text-blue-800">{msg}</div>}
          <form onSubmit={submit} className="space-y-4">
            <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="input-field" placeholder="you@gmail.com" />
            <button type="submit" className="btn-primary w-full"><Mail className="h-4 w-4" /> Request Reset Link</button>
          </form>
          <Link href="/login" className="block text-center text-xs font-semibold text-secondary hover:underline">Back to Login</Link>
        </div>
      </main>
      <Footer />
    </div>
  );
}
