"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { apiFetch, getToken, setToken } from "@/lib/api";
import type { LangCode, User } from "@/types";

interface AppContextValue {
  user: User | null;
  loadingAuth: boolean;
  lang: LangCode;
  setLang: (l: LangCode) => void;
  dark: boolean;
  toggleDark: () => void;
  textScale: number;
  setTextScale: (s: number) => void;
  lowBandwidth: boolean;
  setLowBandwidth: (v: boolean) => void;
  loginWithToken: (token: string, user: User) => void;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AppContext = createContext<AppContextValue | null>(null);

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside Providers");
  return ctx;
}

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(() => new QueryClient({ defaultOptions: { queries: { staleTime: 30_000, retry: 1 } } }));
  const [user, setUser] = useState<User | null>(null);
  const [loadingAuth, setLoadingAuth] = useState(true);
  const [lang, setLangState] = useState<LangCode>("en");
  const [dark, setDark] = useState(false);
  const [textScale, setTextScaleState] = useState(1);
  const [lowBandwidth, setLowBandwidthState] = useState(false);

  const refreshUser = async () => {
    const token = getToken();
    if (!token) {
      setUser(null);
      setLoadingAuth(false);
      return;
    }
    try {
      const me = await apiFetch<User>("/auth/me");
      setUser(me);
      if (me.preferred_language === "ta" || me.preferred_language === "hi" || me.preferred_language === "en") {
        setLangState(me.preferred_language);
      }
    } catch {
      setToken(null);
      setUser(null);
    } finally {
      setLoadingAuth(false);
    }
  };

  useEffect(() => {
    const savedLang = localStorage.getItem("janmitra_lang") as LangCode | null;
    if (savedLang === "en" || savedLang === "ta" || savedLang === "hi") setLangState(savedLang);
    const savedDark = localStorage.getItem("janmitra_dark") === "1";
    setDark(savedDark);
    document.documentElement.classList.toggle("dark", savedDark);
    const savedScale = Number(localStorage.getItem("janmitra_scale") || "1");
    if (savedScale >= 0.9 && savedScale <= 1.35) {
      setTextScaleState(savedScale);
      document.documentElement.style.setProperty("--text-scale", String(savedScale));
    }
    const savedLb = localStorage.getItem("janmitra_lowbw") === "1";
    setLowBandwidthState(savedLb);
    document.documentElement.classList.toggle("low-bandwidth", savedLb);
    refreshUser();
  }, []);

  const setLang = (l: LangCode) => {
    setLangState(l);
    localStorage.setItem("janmitra_lang", l);
  };

  const toggleDark = () => {
    setDark((prev) => {
      const next = !prev;
      localStorage.setItem("janmitra_dark", next ? "1" : "0");
      document.documentElement.classList.toggle("dark", next);
      return next;
    });
  };

  const setTextScale = (s: number) => {
    setTextScaleState(s);
    localStorage.setItem("janmitra_scale", String(s));
    document.documentElement.style.setProperty("--text-scale", String(s));
  };

  const setLowBandwidth = (v: boolean) => {
    setLowBandwidthState(v);
    localStorage.setItem("janmitra_lowbw", v ? "1" : "0");
    document.documentElement.classList.toggle("low-bandwidth", v);
  };

  const loginWithToken = (token: string, u: User) => {
    setToken(token);
    setUser(u);
    if (u.preferred_language) setLang(u.preferred_language);
  };

  const logout = () => {
    setToken(null);
    setUser(null);
  };

  return (
    <QueryClientProvider client={queryClient}>
      <AppContext.Provider
        value={{
          user,
          loadingAuth,
          lang,
          setLang,
          dark,
          toggleDark,
          textScale,
          setTextScale,
          lowBandwidth,
          setLowBandwidth,
          loginWithToken,
          logout,
          refreshUser,
        }}
      >
        {children}
      </AppContext.Provider>
    </QueryClientProvider>
  );
}
