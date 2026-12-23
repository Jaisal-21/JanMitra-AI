<div align="center">

# JanMitra AI

### Your Personal AI Guide to Government Benefits

**An independent, multilingual citizen assistance platform for discovering Central and State government welfare schemes, checking explainable eligibility rules, and preparing applications with confidence.**

[![Next.js](https://img.shields.io/badge/Next.js-14-000000?style=for-the-badge&logo=next.js&logoColor=white)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL_+_pgvector-Ready-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)

</div>

---

## Overview

Millions of Indian citizens miss out on Central and State government welfare benefits because of fragmented portals, complex eligibility rules, language barriers, and missing documentation.

**JanMitra AI** brings scheme discovery, plain-language multilingual assistance, deterministic eligibility checking, document readiness tracking, and family welfare planning together into a single, accessible web application covering **92 schemes** across **Central Government (33)** and **8 major Indian States (59)**: Tamil Nadu, Karnataka, Kerala, Maharashtra, Uttar Pradesh, Punjab, Andhra Pradesh, and Telangana.

---

## Screenshots

### Home Page & Citizen Personas
Hero overview with quick scheme search, live AI preview card, and tailored persona cards for **Farmers**, **Students**, **Senior Citizens**, and **Women & Entrepreneurs**.

![JanMitra AI Home Page showing hero section and Citizen Persona cards](docs/screenshots/home.png)

### Explore Government Schemes
Fast search, category and sort controls, dynamic state dropdown with live counts across 8 states, and one-click **All Schemes (92)**, **State Schemes (59)**, and **Central Schemes (33)** filter tabs.

![Explore Schemes page showing State and Central quick filter tabs](docs/screenshots/explore.png)

### Multilingual AI Assistant (தமிழ் / Tamil Mode)
Natural, clutter-free Tamil conversation showing localized profile extraction pills, concise Tamil guidance, matching scheme cards, and a **Read Aloud / Stop** (`சத்தமாகப் படி` / `நிறுத்து`) voice toggle.

![JanMitra AI Assistant responding in Tamil to a farmer query with matched scheme cards](docs/screenshots/ai-assistant-tamil.png)

### Explainable Eligibility Checker
Deterministic rule evaluation presenting four clear outcome buckets (**Meets Criteria**, **Info Required**, **Manual Review**, **Not Met**) and an expandable condition-by-condition breakdown table.

![Explainable Eligibility Checker showing four KPI summary cards and expanded condition breakdown table](docs/screenshots/eligibility.png)

---

## Key Features

- **Multilingual Experience (English, தமிழ், हिन्दी):** Complete UI translation across navigation, sidebars, dashboards, scheme filters, eligibility checklists, and AI chat — including natural code-mixed queries (Tanglish & Hinglish).
- **Hybrid AI + Deterministic Eligibility Engine:** Separates language understanding from eligibility decisions. Structured JSON rules evaluate age, income thresholds, location, exclusions, and mutual exclusivity using three-valued logic so missing details are marked **Additional Info Required** instead of silently failing.
- **92 Curated Central & State Schemes:** One-click filtering between State and Central schemes across Education, Agriculture, Healthcare, Housing, Entrepreneurship, Women & Child, Pensions, Skill Development, and more.
- **Voice & Read-Aloud Support:** Built-in multilingual Speech-to-Text voice assistant and one-click Read Aloud / Stop playback toggle using the browser Web Speech API (with optional backend hooks for Whisper / BHASHINI).
- **Privacy-by-Design & Document Intelligence:** Zero collection of Aadhaar numbers, OTPs, banking passwords, or PINs. Uploaded documents for OCR extraction are processed strictly in memory and raw file bytes are discarded immediately. Aligned with principles from India's DPDP Act, 2023.
- **WCAG 2.2 AA Accessibility:** Keyboard navigation, visible focus states, screen-reader labels, adjustable text size, accessible dark mode, and a low-bandwidth mode for slower connections.
- **Family Welfare & Application Tracker:** Evaluate schemes across household members, track shared documents, export calendar reminders (`.ics`), and manage self-reported application checklists.
- **Role-Based Admin Portal:** Manage schemes, versioned eligibility rules, policy update diffs with human approval, government RAG documents, user feedback, and audit logs.

---

## Tech Stack & Architecture

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS, TanStack Query, React Hook Form, Zod, Recharts, Lucide Icons, PWA Manifest |
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic, Uvicorn, bcrypt + JWT RBAC, Server-Sent Events (SSE) |
| **AI & Retrieval** | 11-step controlled agent workflow, Hybrid BM25 + TF-IDF Reciprocal Rank Fusion (RRF), Prompt-Injection Sanitization, Citation Validation, Pluggable LLM Adapter (`demo` / Ollama / OpenAI / Gemini) |
| **Database & Caching** | SQLite (zero-config local development), PostgreSQL 16 + `pgvector` and Redis 7 (production / Docker Compose) |
| **Document OCR & Voice** | `pypdf` PDF extraction (optional Tesseract / PaddleOCR hooks), browser Web Speech API (optional Whisper / BHASHINI hooks) |
| **Testing & CI** | Pytest (backend unit, eligibility edge-case & API tests), TypeScript strict check, Next.js production build, GitHub Actions CI |

```text
JanMitra-AI/
├── frontend/               # Next.js 14 App Router UI (32 routes, EN / TA / HI)
├── backend/                # FastAPI REST API, ORM models, eligibility engine, RAG & agents
│   ├── app/api/v1/         # Versioned endpoints (/auth, /schemes, /eligibility, /chat, /documents, /admin)
│   ├── app/eligibility/    # Deterministic 3-valued JSON rule evaluator
│   ├── app/rag/            # Section-aware chunking, BM25 + TF-IDF RRF & sanitization
│   ├── app/agents/         # Multi-step workflow orchestrator & multilingual response synthesizer
│   └── tests/              # Pytest unit & integration test suite
├── data/                   # Central, Tamil Nadu, multi-state flagship & reference scheme catalogs
├── docs/screenshots/       # Live application screenshots
├── infrastructure/         # PostgreSQL pgvector initialization SQL
├── docker-compose.yml      # Full-stack PostgreSQL + pgvector + Redis + Backend + Frontend
├── .env.example            # Environment variable template (no real secrets)
└── Makefile                # Convenience developer commands
```

---

## Getting Started

### Prerequisites
- **Python 3.11+**
- **Node.js 18+** (with `npm`)
- *Optional:* Docker Desktop (for running PostgreSQL + `pgvector` + Redis via `docker-compose.yml`)

### 1. Clone the Repository & Configure Environment
```bash
git clone https://github.com/Jaisal-21/JanMitra-AI.git
cd JanMitra-AI
cp .env.example .env
```
> **Note:** No paid API keys are required to run locally. By default, JanMitra AI runs in local zero-cost mode (`LLM_PROVIDER=demo`, SQLite database). You can optionally configure `OLLAMA_BASE_URL`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `DATABASE_URL` (PostgreSQL + `pgvector`), `REDIS_URL`, or SMTP credentials in `.env`.

### 2. Backend Setup (FastAPI)

**Windows (PowerShell):**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

**macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload --port 8000
```
Interactive API documentation (Swagger UI) is available at **`http://127.0.0.1:8000/docs`**.

### 3. Frontend Setup (Next.js)
Open a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open **`http://localhost:3000`** in your browser.

### 4. Run with Docker Compose (Optional Full Stack)
```bash
docker compose up --build
```

### 5. Run Tests & Production Build Check
```bash
# Backend tests
cd backend && pytest -v

# Frontend type-check & production build
cd frontend && npx tsc --noEmit && npm run build
```

---

## Security & Privacy Highlights

- Direct email + password registration with `bcrypt` hashing, duplicate-email checks, and JWT role-based access control (`citizen` / `admin`).
- Automatic redaction of sensitive ID/phone/email patterns in application logs and before optional external LLM calls.
- Guest eligibility checks are never permanently stored.
- Registered users can export their data as JSON or permanently delete their account and records at any time from **Privacy & A11y Settings**.

---

## Independent Platform Disclaimer

**JanMitra AI is an independent citizen assistance platform and is not affiliated with, endorsed by, or operated on behalf of the Government of India, the Government of Tamil Nadu, or any other government agency.**

All scheme descriptions, eligibility checklists, and assessment outcomes are provided for informational guidance only and do not constitute guaranteed government approval. Always verify current benefits, deadlines, and application requirements directly on the official government portals (such as [myScheme](https://www.myscheme.gov.in/), [National Scholarship Portal](https://scholarships.gov.in/), [PM-KISAN](https://pmkisan.gov.in/), [Government of Tamil Nadu](https://www.tn.gov.in/), and official state portals) before applying.

---

<div align="center">

© 2026 JanMitra AI — Independent Citizen Assistance Platform.

</div>
