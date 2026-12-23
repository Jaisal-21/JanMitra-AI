"use client";

import React from "react";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";

export function Logo({ size = 34, showText = true }: { size?: number; showText?: boolean }) {
  const { lang } = useApp();
  return (
    <span className="inline-flex items-center gap-2.5 select-none">
      <svg
        width={size}
        height={size}
        viewBox="0 0 64 64"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
      >
        <rect width="64" height="64" rx="16" fill="#123B66" />
        <path
          d="M16 42C16 30.954 24.954 22 36 22H48V28C48 39.046 39.046 48 28 48H16V42Z"
          fill="#2563EB"
          fillOpacity="0.4"
        />
        <circle cx="32" cy="24" r="8.5" fill="#F58A24" />
        <path
          d="M18 46C20.5 37.5 26 33.5 32 33.5C38 33.5 43.5 37.5 46 46"
          stroke="#FFFFFF"
          strokeWidth="4.2"
          strokeLinecap="round"
        />
        <circle cx="32" cy="24" r="3" fill="#FFFFFF" />
      </svg>
      {showText && (
        <span className="flex flex-col leading-none">
          <span className="text-lg font-extrabold tracking-tight text-navy dark:text-white">
            {lang === "en" ? (
              <>
                JanMitra <span className="text-saffron">AI</span>
              </>
            ) : (
              tr(lang, "brand")
            )}
          </span>
          <span className="text-[10px] font-medium text-slate-500 dark:text-slate-400">
            {tr(lang, "brand_sub")}
          </span>
        </span>
      )}
    </span>
  );
}
