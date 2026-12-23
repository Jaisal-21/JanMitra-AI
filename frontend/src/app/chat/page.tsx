"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { Bot, Mic, Send, Sparkles, Square, User, Volume2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { OutcomeBadge, VerificationBadge } from "@/components/OutcomeBadge";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";
import type { LangCode } from "@/types";

interface ChatMsg {
  role: "user" | "assistant";
  content: string;
  isWelcome?: boolean;
  extracted_fields?: Record<string, any>;
  recommended_schemes?: any[];
  follow_up_questions?: any[];
}

const SAMPLE_PROMPTS: Record<LangCode, string[]> = {
  en: [
    "I am a third-year engineering student from Tamil Nadu, income 2 lakh, first graduate.",
    "I am a small farmer in Tamil Nadu owning 3 acres of land.",
    "I am a woman entrepreneur running a small business in Tamil Nadu.",
  ],
  ta: [
    "நான் தமிழ்நாட்டில் 3 ஏக்கர் நிலம் கொண்ட சிறு விவசாயி.",
    "நான் தமிழ்நாட்டைச் சேர்ந்த பொறியியல் மாணவர், குடும்ப வருமானம் 2 லட்சம், முதல் பட்டதாரி.",
    "நான் சிறு தொழில் நடத்தும் பெண் தொழில்முனைவோர்.",
  ],
  hi: [
    "मैं तमिलनाडु में 3 एकड़ जमीन वाला छोटा किसान हूँ।",
    "मैं तमिलनाडु का इंजीनियरिंग छात्र हूँ, पारिवारिक आय 2 लाख, प्रथम स्नातक।",
    "मैं एक महिला उद्यमी हूँ और छोटा व्यवसाय चला रही हूँ।",
  ],
};

const FIELD_NAMES: Record<string, Record<LangCode, string>> = {
  occupation: { en: "Occupation", ta: "தொழில்", hi: "व्यवसाय" },
  is_student: { en: "Student", ta: "மாணவர்", hi: "छात्र" },
  state: { en: "State", ta: "மாநிலம்", hi: "राज्य" },
  district: { en: "District", ta: "மாவட்டம்", hi: "ज़िला" },
  residence_type: { en: "Area", ta: "பகுதி", hi: "क्षेत्र" },
  annual_family_income: { en: "Annual Income", ta: "ஆண்டு வருமானம்", hi: "वार्षिक आय" },
  education_level: { en: "Education", ta: "கல்வி", hi: "शिक्षा" },
  education_stream: { en: "Stream", ta: "பிரிவு", hi: "संकाय" },
  academic_year: { en: "Year", ta: "ஆண்டு", hi: "वर्ष" },
  first_generation_graduate: { en: "First Graduate", ta: "முதல் பட்டதாரி", hi: "प्रथम स्नातक" },
  owns_agricultural_land: { en: "Farm Land", ta: "விவசாய நிலம்", hi: "कृषि भूमि" },
  land_area_acres: { en: "Land Area", ta: "நிலப்பரப்பு", hi: "भूमि क्षेत्र" },
  owns_business: { en: "Business Owner", ta: "தொழில் உரிமையாளர்", hi: "व्यवसाय स्वामी" },
  is_shg_member: { en: "SHG Member", ta: "சுய உதவிக்குழு", hi: "SHG सदस्य" },
  gender: { en: "Gender", ta: "பாலினம்", hi: "लिंग" },
  age: { en: "Age", ta: "வயது", hi: "आयु" },
  employment_status: { en: "Employment", ta: "வேலை நிலை", hi: "रोजगार स्थिति" },
  has_disability: { en: "Disability", ta: "மாற்றுத்திறனாளி", hi: "दिव्यांग" },
  social_category: { en: "Category", ta: "பிரிவு", hi: "श्रेणी" },
  owns_house: { en: "Owns House", ta: "வீடு உள்ளதா", hi: "मकान" },
};

const VALUE_LABELS: Record<string, Record<LangCode, string>> = {
  farmer: { en: "Farmer", ta: "விவசாயி", hi: "किसान" },
  student: { en: "Student", ta: "மாணவர்", hi: "छात्र" },
  entrepreneur: { en: "Entrepreneur", ta: "தொழில்முனைவோர்", hi: "उद्यमी" },
  daily_wage_worker: { en: "Daily Wage Worker", ta: "தினக்கூலித் தொழிலாளி", hi: "दैनिक श्रमिक" },
  retired: { en: "Senior / Retired", ta: "மூத்த குடிமகன்", hi: "वरिष्ठ नागरिक" },
  unemployed: { en: "Unemployed", ta: "வேலையில்லாதவர்", hi: "बेरोजगार" },
  female: { en: "Female", ta: "பெண்", hi: "महिला" },
  male: { en: "Male", ta: "ஆண்", hi: "पुरुष" },
  rural: { en: "Rural", ta: "கிராமப்புறம்", hi: "ग्रामीण" },
  urban: { en: "Urban", ta: "நகர்ப்புறம்", hi: "शहरी" },
  engineering: { en: "Engineering", ta: "பொறியியல்", hi: "इंजीनियरिंग" },
  undergraduate: { en: "Undergraduate", ta: "இளங்கலை", hi: "स्नातक" },
  postgraduate: { en: "Postgraduate", ta: "முதுகலை", hi: "स्नातकोत्तर" },
  "Tamil Nadu": { en: "Tamil Nadu", ta: "தமிழ்நாடு", hi: "तमिलनाडु" },
  Karnataka: { en: "Karnataka", ta: "கர்நாடகா", hi: "कर्नाटक" },
  Kerala: { en: "Kerala", ta: "கேரளா", hi: "केरल" },
  Maharashtra: { en: "Maharashtra", ta: "மகாராஷ்டிரா", hi: "महाराष्ट्र" },
};

function formatFieldVal(key: string, val: any, lang: LangCode): string {
  if (typeof val === "boolean") {
    if (lang === "ta") return val ? "ஆம்" : "இல்லை";
    if (lang === "hi") return val ? "हाँ" : "नहीं";
    return val ? "Yes" : "No";
  }
  if (key === "annual_family_income" && typeof val === "number") {
    return `₹${val.toLocaleString("en-IN")}`;
  }
  if (key === "land_area_acres") {
    if (lang === "ta") return `${val} ஏக்கர்`;
    if (lang === "hi") return `${val} एकड़`;
    return `${val} acres`;
  }
  const str = String(val);
  return VALUE_LABELS[str]?.[lang] || VALUE_LABELS[str.toLowerCase()]?.[lang] || str;
}

/**
 * Cleanly render markdown bold (**text**) and italic (*text* / _text_)
 * so raw markdown markers never leak into chat bubbles.
 */
function renderFormattedText(raw: string): React.ReactNode {
  const paragraphs = raw.split(/\n{2,}/).filter((p) => p.trim().length > 0);
  return paragraphs.map((para, pIdx) => {
    const tokens = para.split(/(\*\*[^*]+\*\*|\*[^*]+\*|_[^_]+_)/g);
    return (
      <p key={pIdx} className={pIdx > 0 ? "mt-2" : ""}>
        {tokens.map((tok, tIdx) => {
          if (tok.startsWith("**") && tok.endsWith("**")) {
            return <strong key={tIdx} className="font-semibold">{tok.slice(2, -2)}</strong>;
          }
          if ((tok.startsWith("*") && tok.endsWith("*")) || (tok.startsWith("_") && tok.endsWith("_"))) {
            return <em key={tIdx} className="text-slate-600 dark:text-slate-300">{tok.slice(1, -1)}</em>;
          }
          return <React.Fragment key={tIdx}>{tok.replace(/\*\*/g, "")}</React.Fragment>;
        })}
      </p>
    );
  });
}

function stripMarkdown(text: string): string {
  return text.replace(/\*\*/g, "").replace(/[*_#`]/g, "").replace(/\s+/g, " ").trim();
}

export default function ChatPage() {
  const { lang } = useApp();
  const [messages, setMessages] = useState<ChatMsg[]>([
    { role: "assistant", isWelcome: true, content: tr("en", "chat_welcome") },
  ]);
  const [input, setInput] = useState("");
  const [convId, setConvId] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const [speakingIdx, setSpeakingIdx] = useState<number | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  useEffect(() => {
    return () => {
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const toggleSpeak = (idx: number, rawText: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;

    // Clicking the currently speaking message stops playback immediately.
    if (speakingIdx === idx) {
      window.speechSynthesis.cancel();
      setSpeakingIdx(null);
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(stripMarkdown(rawText));
    utterance.lang = lang === "ta" ? "ta-IN" : lang === "hi" ? "hi-IN" : "en-IN";

    const voices = window.speechSynthesis.getVoices();
    const match = voices.find((v) => v.lang.toLowerCase().startsWith(lang));
    if (match) utterance.voice = match;

    utterance.onend = () => setSpeakingIdx((curr) => (curr === idx ? null : curr));
    utterance.onerror = () => setSpeakingIdx((curr) => (curr === idx ? null : curr));

    setSpeakingIdx(idx);
    window.speechSynthesis.speak(utterance);
  };

  const sendMessage = async (textOverride?: string) => {
    const msg = (textOverride ?? input).trim();
    if (!msg || sending) return;
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: msg }]);
    setSending(true);
    try {
      const res = await apiFetch("/chat/", {
        method: "POST",
        body: JSON.stringify({
          message: msg,
          conversation_id: convId,
          language: lang,
        }),
      });
      if (res.conversation_id) setConvId(res.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.response,
          extracted_fields: res.extracted_fields,
          recommended_schemes: res.recommended_schemes,
          follow_up_questions: res.follow_up_questions,
        },
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: err.message || "Could not reach assistant service." },
      ]);
    } finally {
      setSending(false);
    }
  };

  const extractedLabel =
    lang === "ta" ? "பிரித்தெடுக்கப்பட்ட விவரங்கள்:" : lang === "hi" ? "समझी गई जानकारी:" : "Details understood:";
  const matchedLabel =
    lang === "ta" ? "பொருந்தும் நலத்திட்டங்கள்:" : lang === "hi" ? "उपयुक्त योजनाएँ:" : "Matching Schemes:";
  const stopLabel =
    lang === "ta" ? "நிறுத்து" : lang === "hi" ? "रोकें" : "Stop";
  const readLabel = tr(lang, "chat_read_aloud");
  const subtitle =
    lang === "ta"
      ? "தமிழ், ஆங்கிலம் அல்லது இந்தியில் உங்கள் விவரங்களைக் கூறி பொருத்தமான அரசு நலத்திட்டங்களை உடனடியாகக் கண்டறியுங்கள்."
      : lang === "hi"
      ? "हिंदी, तमिल या अंग्रेज़ी में अपना विवरण बताएँ और उपयुक्त सरकारी योजनाएँ तुरंत खोजें।"
      : "Describe yourself in English, Tamil, or Hindi to get personalized scheme recommendations with clear eligibility guidance.";

  return (
    <AppShell>
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-navy dark:text-white flex items-center gap-2">
              <Sparkles className="h-6 w-6 text-saffron" /> {tr(lang, "chat_title")}
            </h1>
            <p className="text-xs text-slate-600 dark:text-slate-400">{subtitle}</p>
          </div>
          <Link href="/voice" className="btn-outline !text-xs shrink-0">
            <Mic className="h-4 w-4 text-emeraldBrand" /> {tr(lang, "chat_switch_voice")}
          </Link>
        </div>

        {/* Sample Prompts */}
        <div className="flex flex-wrap gap-2">
          {SAMPLE_PROMPTS[lang].map((p) => (
            <button
              key={p}
              type="button"
              onClick={() => sendMessage(p)}
              className="text-xs rounded-full border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3.5 py-1.5 hover:border-secondary hover:text-navy dark:hover:text-white transition text-left"
            >
              {p}
            </button>
          ))}
        </div>

        {/* Chat Messages */}
        <div className="card p-4 sm:p-5 space-y-5 max-h-[62vh] overflow-y-auto">
          {messages.map((m, idx) => {
            const textToShow = m.isWelcome ? tr(lang, "chat_welcome") : m.content;
            const isSpeaking = speakingIdx === idx;
            const topSchemes = (m.recommended_schemes || []).slice(0, 4);
            const hasExtracted = m.extracted_fields && Object.keys(m.extracted_fields).length > 0;

            return (
              <div key={idx} className={`flex gap-3 ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                {m.role === "assistant" && (
                  <div className="h-8 w-8 rounded-xl bg-navy text-white flex items-center justify-center shrink-0 mt-0.5">
                    <Bot className="h-4 w-4" />
                  </div>
                )}
                <div
                  className={`max-w-[88%] sm:max-w-[82%] rounded-2xl px-4 py-3.5 text-sm space-y-3.5 ${
                    m.role === "user"
                      ? "bg-navy text-white"
                      : "bg-slate-50 dark:bg-slate-800/80 border border-slate-200/80 dark:border-slate-700"
                  }`}
                >
                  {/* Clean rendered message text */}
                  <div className="leading-relaxed text-xs sm:text-sm">
                    {m.role === "user" ? textToShow : renderFormattedText(textToShow)}
                  </div>

                  {/* Compact Extracted Profile Pills */}
                  {m.role === "assistant" && hasExtracted && (
                    <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
                      <span className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 mr-1">
                        {extractedLabel}
                      </span>
                      {Object.entries(m.extracted_fields!).map(([k, v]) => (
                        <span
                          key={k}
                          className="rounded-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 px-2.5 py-0.5 text-[11px] text-slate-700 dark:text-slate-200"
                        >
                          <strong>{FIELD_NAMES[k]?.[lang] || k}:</strong> {formatFieldVal(k, v, lang)}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Top 3–4 Scheme Cards (no duplicate bullet list) */}
                  {topSchemes.length > 0 && (
                    <div className="space-y-2 pt-1">
                      <p className="text-[11px] font-bold text-slate-500 dark:text-slate-400">{matchedLabel}</p>
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                        {topSchemes.map((s: any) => {
                          const displayName =
                            lang === "ta" && s.name_ta
                              ? s.name_ta
                              : lang === "hi" && s.name_hi
                              ? s.name_hi
                              : s.name;
                          return (
                            <Link
                              key={s.scheme_id}
                              href={`/schemes/${s.scheme_id}`}
                              className="rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 p-3 hover:border-secondary transition flex flex-col gap-1.5"
                            >
                              <div className="flex items-center justify-between gap-2">
                                <VerificationBadge isDemo={s.is_demo} />
                              </div>
                              <div className="text-xs font-bold text-navy dark:text-blue-200 line-clamp-2 leading-snug">
                                {displayName}
                              </div>
                              <div className="pt-0.5">
                                <OutcomeBadge outcome={s.eligibility_outcome} />
                              </div>
                            </Link>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Clean Read Aloud / Stop Toggle Button (no trace, no debug ms/demo text) */}
                  {m.role === "assistant" && (
                    <div className="pt-2 border-t border-slate-200/70 dark:border-slate-700 flex items-center">
                      <button
                        type="button"
                        onClick={() => toggleSpeak(idx, textToShow)}
                        className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                          isSpeaking
                            ? "bg-red-50 text-red-700 border border-red-200 hover:bg-red-100 dark:bg-red-950/50 dark:text-red-300 dark:border-red-800"
                            : "text-slate-600 dark:text-slate-300 hover:bg-slate-200/60 dark:hover:bg-slate-700/60"
                        }`}
                      >
                        {isSpeaking ? (
                          <>
                            <Square className="h-3.5 w-3.5 fill-current" aria-hidden="true" />
                            {stopLabel}
                          </>
                        ) : (
                          <>
                            <Volume2 className="h-3.5 w-3.5" aria-hidden="true" />
                            {readLabel}
                          </>
                        )}
                      </button>
                    </div>
                  )}
                </div>
                {m.role === "user" && (
                  <div className="h-8 w-8 rounded-xl bg-saffron text-white flex items-center justify-center shrink-0 mt-0.5">
                    <User className="h-4 w-4" />
                  </div>
                )}
              </div>
            );
          })}
          {sending && (
            <div className="text-xs text-slate-500 animate-pulse pl-11">
              {lang === "ta"
                ? "உங்களுக்கு ஏற்ற திட்டங்களைத் தேடுகிறேன்..."
                : lang === "hi"
                ? "आपके लिए उपयुक्त योजनाएँ खोजी जा रही हैं..."
                : "Finding the most relevant schemes for you..."}
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendMessage();
          }}
          className="flex gap-2"
        >
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={tr(lang, "chat_placeholder")}
            className="input-field flex-1"
            aria-label={tr(lang, "chat_placeholder")}
          />
          <button type="submit" disabled={sending || !input.trim()} className="btn-primary shrink-0">
            <Send className="h-4 w-4" /> {tr(lang, "chat_send")}
          </button>
        </form>
      </div>
    </AppShell>
  );
}
