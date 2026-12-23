# JanMitra AI

> **Your Personal AI Guide to Government Benefits**
> *An independent B.Tech IT Final-Year Major Project — not affiliated with or endorsed by any government authority.*

JanMitra AI is an Agentic AI-based multilingual decision support platform that helps Indian citizens discover Central and Tamil Nadu government welfare schemes, understand explainable eligibility outcomes, check document readiness, evaluate family-level welfare opportunities, and track self-reported application progress.

---

## Key Features Implemented
- **30 Complete Next.js Pages** (Landing, Auth, Onboarding, Citizen Dashboard, AI Chat, Voice Assistant, Explore Schemes, Scheme Details, Eligibility Checker, Recommendations, Document OCR, Readiness Dashboard, Family Welfare, Saved Schemes, Application Tracker, Notifications, Profile, Language, Privacy & Accessibility, Help, About, Feedback, and 6 Admin Portal views).
- **Deterministic Explainable Eligibility Engine** (`backend/app/eligibility/engine.py`) with Kleene 3-valued logic (`MEETS_RECORDED_CRITERIA`, `DOES_NOT_MEET_RECORDED_CRITERIA`, `ADDITIONAL_INFORMATION_REQUIRED`, `MANUAL_REVIEW_REQUIRED`), reference-date age calculation, boundary checks, exclusions, mutual exclusivity, and conflict detection.
- **58 Seeded Schemes** strictly separated between **Official Reference entries** (`data/verified_schemes/central_and_tn_schemes.json`) and **Synthetic Demo test schemes** (`data/demo/demo_schemes.json`).
- **Hybrid RAG + 11-Agent Workflow** with BM25 + TF-IDF RRF retrieval, prompt-injection sanitization, citation validation, Tanglish/Hinglish/Tamil/Hindi profile extraction, and pluggable LLM providers (`demo | ollama | openai | gemini`).
- **Privacy-by-Design**: Zero Aadhaar/OTP/bank-password collection, in-memory OCR processing (raw files discarded), PII log redaction, guest non-persistence, JSON data export, and account deletion.
- **Reproducible Research Benchmark** (`research/experiments/run_evaluation.py`) comparing Model A (Baseline) vs Model B (RAG-Only) vs Model C (Hybrid JanMitra AI) on **400 synthetic citizen profiles**.

---

## Demo Test Accounts (Academic Demo Only)
| Role | Email | Password |
|---|---|---|
| Citizen | `citizen.demo@janmitra.org` | `Citizen@123` |
| Admin | `admin.demo@janmitra.org` | `Admin@123` |

---

## Quick Start (Zero Paid API Keys Required)

### Prerequisites
- Python 3.11+
- Node.js 18+ (tested on Node 24)
- Optional: Docker Desktop (for PostgreSQL + pgvector + Redis stack)

### 1. Backend (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
API docs available at `http://localhost:8000/docs`.

### 1b. Backend (Linux / macOS)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000`.

### 3. Docker Compose (PostgreSQL + pgvector + Redis + Full Stack)
```bash
cp .env.example .env
docker compose up --build
```

### 4. Run Tests & Research Evaluation
```bash
cd backend
pytest -v
python ../research/experiments/run_evaluation.py
```

---

## Optional External Credentials
All core features run locally in `DEMO_MODE=true`. Optionally configure in `.env`:
- `OLLAMA_BASE_URL` / `LLM_PROVIDER=ollama` (local open-source LLM)
- `OPENAI_API_KEY` / `LLM_PROVIDER=openai`
- `GEMINI_API_KEY` / `LLM_PROVIDER=gemini`
- `BHASHINI_USER_ID`, `BHASHINI_ULCA_API_KEY`, `BHASHINI_INFERENCE_KEY` (authorized speech APIs)
- `DATABASE_URL=postgresql+psycopg://...` (PostgreSQL + pgvector)
- `REDIS_URL=redis://...`

---

## Academic Deliverables
- Diagrams (15 Mermaid diagrams): [`docs/diagrams/ALL_DIAGRAMS.md`](docs/diagrams/ALL_DIAGRAMS.md)
- Academic Report Guide & Verified References: [`docs/research/ACADEMIC_REPORT.md`](docs/research/ACADEMIC_REPORT.md)
- Viva Q&A: [`docs/research/VIVA_QA.md`](docs/research/VIVA_QA.md)
- Measured Evaluation Output: [`research/results/EVALUATION_REPORT.md`](research/results/EVALUATION_REPORT.md)
- Project Progress Tracker: [`PROJECT_STATUS.md`](PROJECT_STATUS.md)
