"use client";

import React, { useEffect, useRef, useState } from "react";
import { Mic, MicOff, Send, Square, Volume2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { useApp } from "@/lib/providers";
import { tr } from "@/lib/i18n";

export default function VoiceAssistantPage() {
  const { lang } = useApp();
  const [language, setLanguage] = useState<"en-IN" | "ta-IN" | "hi-IN">("en-IN");
  const [listening, setListening] = useState(false);
  const [transcript, setTranscript] = useState("");
  const [reply, setReply] = useState("");
  const [extracted, setExtracted] = useState<Record<string, any>>({});
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(false);
  const recRef = useRef<any>(null);

  useEffect(() => {
    setLanguage(lang === "ta" ? "ta-IN" : lang === "hi" ? "hi-IN" : "en-IN");
  }, [lang]);

  const startListening = () => {
    setNotice("");
    const SpeechRec = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRec) {
      setNotice("Browser Speech Recognition is unavailable in this browser. Type your message below — full text fallback is active.");
      return;
    }
    const rec = new SpeechRec();
    rec.lang = language;
    rec.interimResults = true;
    rec.continuous = false;
    rec.onresult = (event: any) => {
      let text = "";
      for (let i = 0; i < event.results.length; i++) {
        text += event.results[i][0].transcript;
      }
      setTranscript(text);
    };
    rec.onerror = () => {
      setListening(false);
      setNotice("Microphone capture stopped or denied. You can edit or type the transcript below.");
    };
    rec.onend = () => setListening(false);
    recRef.current = rec;
    rec.start();
    setListening(true);
  };

  const stopListening = () => {
    recRef.current?.stop();
    setListening(false);
  };

  const speak = (text: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text.replace(/[*_#]/g, ""));
    u.lang = language;
    window.speechSynthesis.speak(u);
  };

  const stopSpeaking = () => {
    if (typeof window !== "undefined" && "speechSynthesis" in window) window.speechSynthesis.cancel();
  };

  const askAssistant = async () => {
    if (!transcript.trim()) return;
    setLoading(true);
    try {
      const langCode = language.startsWith("ta") ? "ta" : language.startsWith("hi") ? "hi" : "en";
      const res = await apiFetch("/chat/", {
        method: "POST",
        body: JSON.stringify({ message: transcript, language: langCode }),
      });
      setReply(res.response);
      setExtracted(res.extracted_fields || {});
      speak(res.response);
    } catch (err: any) {
      setNotice(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell>
      <div className="max-w-3xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-navy dark:text-white">{tr(lang, "voice_title")}</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400">{tr(lang, "voice_sub")}</p>
        </div>

        <div className="card p-6 text-center space-y-5">
          <div className="flex flex-wrap justify-center gap-2">
            {[
              ["en-IN", "English (India)"],
              ["ta-IN", "தமிழ் (Tamil)"],
              ["hi-IN", "हिन्दी (Hindi)"],
            ].map(([code, label]) => (
              <button
                key={code}
                onClick={() => setLanguage(code as any)}
                className={`rounded-xl px-4 py-2 text-xs font-semibold border transition ${
                  language === code ? "bg-navy text-white border-navy" : "bg-white dark:bg-slate-900 border-slate-300 dark:border-slate-700"
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          <button
            onClick={listening ? stopListening : startListening}
            aria-label={listening ? tr(lang, "voice_stop") : tr(lang, "voice_tap_to_speak")}
            className={`mx-auto h-24 w-24 rounded-full flex items-center justify-center text-white shadow-elevated transition ${
              listening ? "bg-red-600 animate-pulse" : "bg-emeraldBrand hover:bg-emerald-700"
            }`}
          >
            {listening ? <MicOff className="h-10 w-10" /> : <Mic className="h-10 w-10" />}
          </button>
          <p className="text-xs font-semibold text-slate-500">
            {listening ? tr(lang, "voice_listening") : tr(lang, "voice_tap_to_speak")}
          </p>

          {notice && (
            <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-800">{notice}</div>
          )}

          <div className="text-left space-y-2">
            <label htmlFor="voice-transcript" className="text-xs font-semibold">{tr(lang, "voice_transcript_label")}</label>
            <textarea
              id="voice-transcript"
              rows={3}
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder={tr(lang, "voice_placeholder")}
              className="input-field"
            />
            <button onClick={askAssistant} disabled={loading || !transcript.trim()} className="btn-primary w-full">
              <Send className="h-4 w-4" />
              {loading ? tr(lang, "voice_analyzing") : tr(lang, "voice_submit")}
            </button>
          </div>
        </div>

        {Object.keys(extracted).length > 0 && (
          <div className="card p-4 space-y-2">
            <h2 className="text-xs font-bold text-navy dark:text-blue-300">{tr(lang, "voice_extracted")}</h2>
            <div className="flex flex-wrap gap-2">
              {Object.entries(extracted).map(([k, v]) => (
                <span key={k} className="rounded-full bg-navy-50 dark:bg-navy-900 px-3 py-1 text-xs">
                  <strong>{k}:</strong> {String(v)}
                </span>
              ))}
            </div>
          </div>
        )}

        {reply && (
          <div className="card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-navy dark:text-blue-200">{tr(lang, "voice_response")}</h2>
              <div className="flex gap-2">
                <button onClick={() => speak(reply)} className="btn-outline !py-1.5 !px-3 !text-xs"><Volume2 className="h-3.5 w-3.5" /> {tr(lang, "voice_repeat")}</button>
                <button onClick={stopSpeaking} className="btn-outline !py-1.5 !px-3 !text-xs"><Square className="h-3.5 w-3.5" /> {tr(lang, "voice_stop")}</button>
              </div>
            </div>
            <div className="text-sm whitespace-pre-wrap leading-relaxed">{reply}</div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
