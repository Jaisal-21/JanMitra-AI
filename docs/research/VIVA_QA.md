# JanMitra AI — Viva Preparation Questions & Answers

1. **Why not let an LLM directly decide whether a citizen is eligible for a scheme?**
   LLMs are probabilistic and can hallucinate numeric thresholds (e.g., treating ₹2,50,000 as `< 2,50,000`), miss exclusion clauses, or silently guess missing facts. JanMitra AI separates *language understanding* (NLP/RAG/LLM) from *eligibility decisioning* (deterministic Python JSON rule engine using Kleene 3-valued logic).

2. **How do you handle missing citizen information?**
   Missing values evaluate to `UNKNOWN`, never `FALSE`. Using 3-valued logic, an `AND` containing `PASS` and `UNKNOWN` yields `ADDITIONAL_INFORMATION_REQUIRED`, while an `AND` containing `FAIL` and `UNKNOWN` yields `DOES_NOT_MEET_RECORDED_CRITERIA`.

3. **How does adaptive questioning work?**
   Across all schemes categorized as `ADDITIONAL_INFORMATION_REQUIRED`, the recommendation engine counts how many schemes each missing attribute unlocks and prioritizes the highest-impact questions first.

4. **How do you prevent prompt injection inside retrieved government documents?**
   Retrieved text is treated as untrusted reference content, sanitized through regex filtering of instruction-like directives before formatting, and citations are validated against a strict allow-list of retrieved chunk/scheme IDs.

5. **How does JanMitra AI protect citizen privacy?**
   It never requests Aadhaar, OTPs, banking passwords, or PINs; redacts ID/phone/email patterns from logs and external LLM calls; avoids permanent persistence for guests; discards raw OCR upload bytes in memory; and supports full JSON export and account deletion.

6. **How is the platform ready to run without paid API keys AND scale to production?**
   Local mode uses SQLite + BM25/TF-IDF RRF + deterministic synthesis + Web Speech API. Production `docker-compose.yml` deploys PostgreSQL 16 + `pgvector`, Redis 7, FastAPI, and Next.js with optional Ollama, Gemini, or OpenAI providers.
