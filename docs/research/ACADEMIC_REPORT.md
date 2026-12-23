# JanMitra AI — Academic Project Report Guide (B.Tech IT Final-Year Major Project)

## Title
**JanMitra AI – An Agentic AI-Based Multilingual Decision Support System for Personalized Government Welfare Scheme Discovery, Eligibility Assessment and Application Assistance**

---

## Abstract
Citizens in India frequently miss central and state government welfare benefits due to fragmented portals, complex eligibility conditions, language barriers, and missing documentation. JanMitra AI is an independent, privacy-first, multilingual web platform that combines natural language conversational profiling (English, Tamil, Hindi, and code-mixed Tanglish/Hinglish), hybrid Retrieval-Augmented Generation (BM25 + TF-IDF/vector RRF), an 11-component controlled agentic workflow, and a deterministic Python JSON rule engine. Unlike pure LLM chatbots that can hallucinate eligibility decisions, JanMitra AI strictly delegates final pass/fail/unknown evaluation to deterministic three-valued logic so that missing data is never silently treated as ineligible. The platform also offers privacy-by-design in-memory document OCR parsing, household-level family welfare analysis, self-reported application tracking, and an RBAC-protected administrator policy review portal.

---

## Objectives
1. Unify discovery across Central and Tamil Nadu welfare scheme references (extensible to all Indian states/UTs).
2. Extract structured citizen profiles from natural and code-mixed language without inferring sensitive attributes.
3. Enforce deterministic, explainable four-outcome eligibility assessment (`MEETS_RECORDED_CRITERIA`, `DOES_NOT_MEET_RECORDED_CRITERIA`, `ADDITIONAL_INFORMATION_REQUIRED`, `MANUAL_REVIEW_REQUIRED`).
4. Reduce hallucination risk via hybrid retrieval, prompt-injection sanitization, and citation allow-list verification.
5. Support multilingual voice/text access, WCAG 2.2 AA controls, low-bandwidth mode, and family-level welfare discovery.
6. Benchmark the proposed hybrid architecture against baseline approaches on a reproducible 400-profile synthetic dataset.

---

## Research Question
*Can a hybrid architecture combining multilingual retrieval, deterministic eligibility reasoning, and adaptive conversational profiling improve the accuracy, reliability, and accessibility of government welfare recommendations?*

---

## Genuine, Verifiable Literature & Standards References
1. Lewis, P., et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. Advances in Neural Information Processing Systems (NeurIPS), 33. arXiv:2005.11401.
2. Robertson, S., & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond*. Foundations and Trends in Information Retrieval, 3(4), 333–389.
3. Cormack, G. V., Clarke, C. L., & Buettcher, S. (2009). *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods*. Proceedings of the 32nd International ACM SIGIR Conference.
4. Kleene, S. C. (1952). *Introduction to Metamathematics* (strong three-valued logic for unknown propositions).
5. Government of India (2023). *The Digital Personal Data Protection Act, 2023* (Act No. 22 of 2023).
6. W3C (2023). *Web Content Accessibility Guidelines (WCAG) 2.2*.
7. National e-Governance Division (NeGD), MeitY. *myScheme — National Platform for Government Schemes*. https://www.myscheme.gov.in/
8. AI4Bharat (IIT Madras). *IndicTrans2 / Indic NLP Research*. https://ai4bharat.iitm.ac.in/
9. Digital India BHASHINI Division, MeitY. *National Language Translation Mission*. https://bhashini.gov.in/

---

## System Modules Summary
- **Frontend (`frontend/`)**: Next.js 14 App Router, TypeScript, Tailwind CSS, Recharts, TanStack Query, 30 functional pages, PWA manifest, dark mode, adjustable text size, low-bandwidth mode, Web Speech API fallback.
- **Backend (`backend/`)**: FastAPI, SQLAlchemy 2.0, Alembic, bcrypt + JWT RBAC, 30+ normalized relational tables, rate limiting, PII log redaction.
- **Eligibility Engine**: Deterministic Python recursive evaluator supporting `equals`, `not_equals`, `greater_than`, `greater_than_or_equal`, `less_than`, `less_than_or_equal`, `between`, `in`, `not_in`, `exists`, `contains`, `AND`, `OR`, `NOT`, reference-date age derivation, exclusion rules, and mutual exclusivity checks.
- **RAG & Agents**: Section-aware chunking, prompt-injection sanitization, BM25 + TF-IDF RRF hybrid retrieval, 11-agent trace-logged workflow, pluggable LLM adapter (`demo | ollama | openai | gemini`).
- **Document Intelligence**: In-memory PDF/image extraction (`pypdf` + optional Tesseract hook), field confidence scoring, profile mismatch check, explicit disclaimer that OCR ≠ authenticity verification.

---

## Limitations & Future Work
- Demo mode uses deterministic response synthesis and BM25+TF-IDF retrieval so the app works offline with zero paid API keys. Plugging in `sentence-transformers` (`BGE-M3` / `multilingual-e5`), PostgreSQL `pgvector`, Ollama/Gemini/OpenAI, PaddleOCR, and authorized BHASHINI credentials upgrades accuracy further.
- Reference scheme records link to official portals and carry `"reference_unverified"` status until verified by an administrator against official Gazette orders.
- Future enhancements: full Telugu/Malayalam/Kannada/Bengali/Marathi UI packs, multi-state scheme onboarding, DigiLocker/UMANG authorized APIs (if ever permitted), and human-in-the-loop field evaluation with real community partners.
