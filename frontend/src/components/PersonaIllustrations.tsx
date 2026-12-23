import React from "react";

export function FarmerIllustration() {
  return (
    <svg viewBox="0 0 120 84" fill="none" className="w-full h-24" aria-hidden="true">
      <rect width="120" height="84" rx="14" fill="#ECFDF5" />
      <circle cx="96" cy="22" r="10" fill="#F58A24" fillOpacity="0.85" />
      <path d="M0 64 Q30 50 60 62 T120 58 V84 H0 Z" fill="#15803D" fillOpacity="0.18" />
      <path d="M0 72 Q40 58 80 70 T120 66 V84 H0 Z" fill="#15803D" fillOpacity="0.32" />
      <g stroke="#15803D" strokeWidth="2.5" strokeLinecap="round" fill="none">
        <path d="M28 66 V40" />
        <path d="M28 50 Q20 44 18 38" />
        <path d="M28 46 Q36 40 38 34" />
        <path d="M46 68 V45" />
        <path d="M46 54 Q39 48 38 43" />
        <path d="M46 52 Q53 46 54 41" />
      </g>
      <circle cx="76" cy="37" r="7" fill="#123B66" />
      <path d="M64 66 C64 53 70 48 76 48 C82 48 88 53 88 66" fill="#123B66" />
      <path d="M67 34 Q76 26 85 34 Z" fill="#F58A24" />
    </svg>
  );
}

export function StudentIllustration() {
  return (
    <svg viewBox="0 0 120 84" fill="none" className="w-full h-24" aria-hidden="true">
      <rect width="120" height="84" rx="14" fill="#EFF6FF" />
      <circle cx="24" cy="24" r="16" fill="#2563EB" fillOpacity="0.12" />
      <circle cx="96" cy="64" r="18" fill="#F58A24" fillOpacity="0.12" />
      {/* Open Book */}
      <path d="M28 56 C38 51 50 52 60 58 C70 52 82 51 92 56 V70 C82 65 70 66 60 72 C50 66 38 65 28 70 Z" fill="#FFFFFF" stroke="#123B66" strokeWidth="2.5" strokeLinejoin="round" />
      <path d="M60 58 V72" stroke="#123B66" strokeWidth="2" />
      {/* Graduation Cap */}
      <polygon points="60,18 90,30 60,42 30,30" fill="#123B66" />
      <path d="M42 35 V46 C42 46 50 50 60 50 C70 50 78 46 78 46 V35" fill="#2563EB" />
      <path d="M90 30 V44" stroke="#F58A24" strokeWidth="2.5" strokeLinecap="round" />
      <circle cx="90" cy="46" r="3" fill="#F58A24" />
    </svg>
  );
}

export function SeniorIllustration() {
  return (
    <svg viewBox="0 0 120 84" fill="none" className="w-full h-24" aria-hidden="true">
      <rect width="120" height="84" rx="14" fill="#FFF7ED" />
      <circle cx="60" cy="44" r="28" fill="#F58A24" fillOpacity="0.13" />
      {/* Shield + Heart */}
      <path d="M60 18 L86 28 V46 C86 60 74 70 60 75 C46 70 34 60 34 46 V28 Z" fill="#FFFFFF" stroke="#123B66" strokeWidth="2.5" strokeLinejoin="round" />
      <path d="M60 56 C60 56 46 47 46 39 C46 34.5 49.5 31.5 53.5 31.5 C56.5 31.5 59 33.5 60 36 C61 33.5 63.5 31.5 66.5 31.5 C70.5 31.5 74 34.5 74 39 C74 47 60 56 60 56 Z" fill="#F58A24" />
      <circle cx="24" cy="60" r="5" fill="#15803D" fillOpacity="0.5" />
      <circle cx="97" cy="24" r="4" fill="#2563EB" fillOpacity="0.5" />
    </svg>
  );
}

export function WomenEntrepreneurIllustration() {
  return (
    <svg viewBox="0 0 120 84" fill="none" className="w-full h-24" aria-hidden="true">
      <rect width="120" height="84" rx="14" fill="#FDF2F8" />
      <circle cx="92" cy="26" r="14" fill="#EC4899" fillOpacity="0.14" />
      {/* Storefront / Growth Chart */}
      <rect x="24" y="42" width="46" height="30" rx="5" fill="#FFFFFF" stroke="#123B66" strokeWidth="2.5" />
      <path d="M20 42 L28 30 H66 L74 42 Z" fill="#F58A24" />
      <rect x="40" y="54" width="14" height="18" rx="2" fill="#2563EB" fillOpacity="0.25" stroke="#123B66" strokeWidth="1.8" />
      {/* Upward Trend */}
      <path d="M74 62 L84 52 L92 56 L104 38" stroke="#15803D" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M96 38 H104 V46" stroke="#15803D" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
