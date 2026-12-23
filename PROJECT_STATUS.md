# JanMitra AI — Project Status Checklist

**Last Updated:** 2026-12-22

## Completed Features
- [x] Monorepo structure (`frontend/`, `backend/`, `data/`, `research/`, `docs/`, `infrastructure/`, `.github/`)
- [x] `.env.example`, `.gitignore`, `Makefile`, `docker-compose.yml`, backend & frontend `Dockerfile`s, GitHub Actions CI workflow
- [x] Normalized SQLAlchemy 2.0 ORM schema (30+ tables) compatible with both PostgreSQL+pgvector and local SQLite + Alembic config
- [x] Deterministic Explainable Eligibility Engine (`backend/app/eligibility/engine.py`) with 4 canonical outcomes, Kleene 3-valued logic, reference-date age, boundary income, exclusions, mutual exclusivity, conflict detection
- [x] Hybrid Recommendation Engine + Adaptive Questioning (`backend/app/recommendations/engine.py`)
- [x] Hybrid RAG Pipeline (chunking, BM25 + TF-IDF RRF, jurisdiction/date filtering, prompt-injection sanitization, citation allow-list validator)
- [x] 11-component controlled Agentic AI Orchestrator with pluggable LLM adapter (`demo | ollama | openai | gemini`)
- [x] Multilingual NLP & code-mixed extraction (English, Tamil, Hindi, Tanglish, Hinglish)
- [x] Privacy-first Document Intelligence & OCR (`pypdf` + optional Tesseract hook, in-memory processing, raw file auto-discard, profile mismatch checks)
- [x] **58 seeded schemes** strictly separating Official Portal Reference records (`data/verified_schemes/`) from synthetic DEMO records (`data/demo/`)
- [x] Full FastAPI `/api/v1/` REST API with JWT + bcrypt auth, RBAC, PII log redaction, rate limiting, SSE chat streaming, OpenAPI docs
- [x] **30 Next.js 14 (TypeScript + Tailwind CSS) pages** connected to live backend APIs, including dark mode, adjustable text size, low-bandwidth mode, WCAG 2.2 AA focus rings, EN/TA/HI dictionary, original SVG logo, PWA manifest, and browser Web Speech API voice assistant
- [x] **19 / 19 backend Pytest tests passing** (eligibility edge cases, RAG, Tanglish extraction, API auth/RBAC/guest isolation)
- [x] Reproducible 400-profile Model A / B / C research benchmark executed (`research/results/EVALUATION_REPORT.md`)
- [x] All 15 Mermaid diagrams (`docs/diagrams/ALL_DIAGRAMS.md`), academic report guide, IEEE paper draft, Viva Q&A, and README

## External Integrations Requiring Optional Credentials / Binaries
- PostgreSQL 16 + `pgvector` and Redis 7 (ready via `docker compose up --build`; local dev uses zero-config SQLite)
- Local Ollama or hosted OpenAI / Gemini API key (local demo mode runs deterministically without paid API keys)
- `sentence-transformers` (`BGE-M3` / `multilingual-e5`) for dense embeddings
- Tesseract OCR / PaddleOCR binary for scanned-image PDF/JPG OCR
- Authorized BHASHINI API credentials / local Whisper for server-side STT/TTS (live browser Web Speech API works out of the box)
- SMTP credentials for password-reset and email notifications

## Known Limitations
- Reference scheme records link to official portals (`myscheme.gov.in`, `scholarships.gov.in`, `pmkisan.gov.in`, `tn.gov.in`, `tnedistrict.tn.gov.in`) and carry `"reference_unverified"` status until verified by an administrator against official Gazette notifications.
- Research benchmark uses 400 synthetic citizen profiles and heuristic Model A baseline (not a paid proprietary LLM API).
- Playwright browser E2E suite is not yet added; frontend type-checking (`tsc --noEmit`), production build (`next build`), and backend API/unit tests (`pytest`) are verified.
