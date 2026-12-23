# JanMitra AI — All 15 System Architecture & UML Mermaid Diagrams

This file contains all 15 diagrams suitable for the B.Tech final-year project report, review slides, and viva presentation.

---

## 1. Overall System Architecture

```mermaid
flowchart TB
    U["Citizen / Guest / Admin (Web & Mobile PWA)"] --> FE["Next.js 14 Frontend (TypeScript, Tailwind, EN/TA/HI)"]
    FE -->|"REST + SSE + JWT"| API["FastAPI Backend Gateway (/api/v1)"]
    API --> AUTH["Auth & RBAC Module (bcrypt + JWT)"]
    API --> AG["11-Agent Orchestrator (LangGraph-compatible State Machine)"]
    API --> ELIG["Deterministic Eligibility Engine (JSON Rules, 3-Valued Logic)"]
    API --> REC["Hybrid Recommendation Engine (TF-IDF + Rules + Adaptive Qs)"]
    API --> OCR["Document Intelligence & OCR (PyPDF / Tesseract hook, Auto-Delete)"]
    API --> POL["Policy Update & Version Control"]
    AG --> RAG["Hybrid RAG Pipeline (BM25 + TF-IDF/Vector RRF + Injection Guard)"]
    AG --> LLM["Provider-Independent LLM Adapter (Demo / Ollama / OpenAI / Gemini)"]
    ELIG --> DB[("PostgreSQL + pgvector / SQLite Dev")]
    RAG --> DB
    API --> DB
    API --> REDIS[("Redis Cache / Rate Limiter (Optional)")]
```

---

## 2. Use Case Diagram

```mermaid
flowchart LR
    Guest["Guest User"]
    Citizen["Registered Citizen"]
    Admin["Administrator"]

    subgraph Platform["JanMitra AI Platform"]
        UC1["Explore & Search Schemes"]
        UC2["Temporary Eligibility Check"]
        UC3["Chat & Voice Assistant (EN/TA/HI)"]
        UC4["Manage Profile & Consents"]
        UC5["Family Welfare Intelligence"]
        UC6["Upload Document for OCR Check"]
        UC7["Save Schemes & Track Applications"]
        UC8["Manage Schemes & Rules"]
        UC9["Review & Approve Policy Updates"]
        UC10["View Anonymized Analytics & Audit Logs"]
    end

    Guest --> UC1 & UC2 & UC3
    Citizen --> UC1 & UC2 & UC3 & UC4 & UC5 & UC6 & UC7
    Admin --> UC8 & UC9 & UC10
```

---

## 3. Entity Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o| USER_PROFILES : has
    USERS ||--o{ CONSENT_RECORDS : grants
    USERS ||--o{ FAMILY_MEMBERS : manages
    USERS ||--o{ HOUSEHOLDS : owns
    HOUSEHOLDS ||--o{ HOUSEHOLD_MEMBERS : contains
    FAMILY_MEMBERS ||--o{ HOUSEHOLD_MEMBERS : linked
    USERS ||--o{ SAVED_SCHEMES : bookmarks
    USERS ||--o{ APPLICATIONS : tracks
    USERS ||--o{ CONVERSATIONS : starts
    CONVERSATIONS ||--o{ MESSAGES : holds
    USERS ||--o{ USER_DOCUMENTS : uploads
    USER_DOCUMENTS ||--o{ DOCUMENT_EXTRACTIONS : yields
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ ELIGIBILITY_ASSESSMENTS : runs
    ELIGIBILITY_ASSESSMENTS ||--o{ ELIGIBILITY_RESULTS : produces

    SCHEMES ||--o{ ELIGIBILITY_RULES : defines
    SCHEMES ||--o{ REQUIRED_DOCUMENTS : requires
    SCHEMES ||--o{ SCHEME_BENEFITS : offers
    SCHEMES ||--o{ SCHEME_VERSIONS : versions
    SCHEMES ||--o{ POLICY_UPDATES : updates
    SCHEMES }o--o{ SCHEME_CATEGORIES : classified_by
    OFFICIAL_SOURCES ||--o{ SCHEMES : backs
    GOVERNMENT_DOCUMENTS ||--o{ DOCUMENT_CHUNKS : split_into
    DOCUMENT_CHUNKS ||--o| DOCUMENT_EMBEDDINGS : embedded_by
```

---

## 4. Data Flow Diagram — Level 0 (Context Diagram)

```mermaid
flowchart LR
    C["Citizen / Guest"] -->|"Profile, Query, Voice, Synthetic Doc"| JM["JanMitra AI System"]
    JM -->|"Schemes, Explainable Verdict, Citations, Checklist"| C
    A["Administrator"] -->|"Scheme Data, Rules, Policy Revisions"| JM
    JM -->|"Analytics, Diffs, Audit Logs"| A
    P["Official Gov Portals (External)"] -.->|"Verified Reference Links"| JM
```

---

## 5. Data Flow Diagram — Level 1

```mermaid
flowchart TB
    C["Citizen"] --> P1["1.0 Auth & Profiling"]
    P1 --> D1[("D1: Users & Profiles")]
    C --> P2["2.0 Scheme Discovery & Hybrid RAG"]
    P2 <--> D2[("D2: Schemes & Doc Chunks")]
    P2 --> P3["3.0 Deterministic Eligibility Engine"]
    D1 --> P3
    D2 --> P3
    P3 --> P4["4.0 Recommendation & Adaptive Qs"]
    P4 --> C
    C --> P5["5.0 OCR & Readiness Check"]
    P5 --> D3[("D3: Doc Metadata (No Raw File)")]
    P5 --> P4
```

---

## 6. Data Flow Diagram — Level 2 (Eligibility Sub-process)

```mermaid
flowchart LR
    In["Citizen Profile + Reference Date"] --> N["3.1 Normalize & Compute Age"]
    N --> C{"3.2 Conflict Check"}
    C -->|"Conflict Found"| MR["MANUAL_REVIEW_REQUIRED"]
    C -->|"Clean"| S{"3.3 Active / Effective Date?"}
    S -->|"Expired"| FAIL["DOES_NOT_MEET_RECORDED_CRITERIA"]
    S -->|"Active"| E["3.4 Evaluate JSON Rule Tree (Kleene 3-Valued)"]
    E --> X["3.5 Check Exclusions & Mutual Exclusivity"]
    X --> OUT["3.6 Return Breakdown + Missing Fields + Rule Version"]
```

---

## 7. Activity Diagram (Citizen Scheme Discovery Journey)

```mermaid
flowchart TD
    S(["Start"]) --> Q["Citizen Types / Speaks Profile"]
    Q --> L["Detect Language (EN/TA/HI/Code-Mixed)"]
    L --> EX["Extract Structured Fields"]
    EX --> R["Retrieve Relevant Scheme Passages"]
    R --> EL["Run Deterministic Eligibility Rules"]
    EL --> D{"Any Missing Critical Fields?"}
    D -->|"Yes"| AQ["Surface Adaptive Follow-Up Questions"]
    AQ --> U["Citizen Answers (Optional)"]
    U --> EL
    D -->|"No"| V["Validate Citations & Show Results"]
    V --> T["Save Scheme / Check Docs / Visit Official Portal"]
    T --> E(["End"])
```

---

## 8. Sequence Diagram (Chat Request to Verified Response)

```mermaid
sequenceDiagram
    actor Citizen
    participant UI as Next.js Chat UI
    participant API as FastAPI /chat
    participant ORC as Orchestrator
    participant RAG as HybridRetriever
    participant ENG as EligibilityEngine
    participant DB as Database

    Citizen->>UI: Enters multilingual query
    UI->>API: POST /api/v1/chat/
    API->>DB: Load schemes, rules & RAG chunks
    API->>ORC: run(query, profile, schemes, chunks)
    ORC->>ORC: Injection guard + Lang detect + Profile extract
    ORC->>RAG: retrieve(query, jurisdiction)
    RAG-->>ORC: Top-K sanitized passages
    ORC->>ENG: evaluate_scheme_eligibility() per scheme
    ENG-->>ORC: 4-class outcomes + condition breakdown
    ORC-->>API: Verified response + citations + agent trace
    API->>DB: Persist messages (registered user only)
    API-->>UI: JSON response
    UI-->>Citizen: Displays grounded answer & scheme cards
```

---

## 9. Class Diagram (Core Backend Domain)

```mermaid
classDiagram
    class User {
        +String id
        +String email
        +String role
        +String preferred_language
    }
    class Scheme {
        +String scheme_code
        +String name
        +String government_level
        +String applicable_state
        +Boolean is_demo
        +String status
    }
    class EligibilityEngine {
        +normalize_profile(profile, ref_date)
        +evaluate_scheme_eligibility(...) AssessmentOutput
    }
    class HybridRetriever {
        +retrieve(query, chunks, top_k, jurisdiction)
    }
    class JanMitraOrchestrator {
        +HybridRetriever retriever
        +LLMClient llm
        +run(...) AgentState
    }
    User "1" --> "1" UserProfile
    Scheme "1" --> "*" EligibilityRule
    JanMitraOrchestrator --> HybridRetriever
    JanMitraOrchestrator --> EligibilityEngine
```

---

## 10. RAG Pipeline Architecture

```mermaid
flowchart LR
    DOC["Official / Demo Policy Text"] --> CH["Section-Aware Chunking (Heading + Page + Clause)"]
    CH --> SAN["Prompt-Injection Sanitizer"]
    SAN --> IDX["Knowledge Store (BM25 + TF-IDF / pgvector)"]
    Q["User Query + Jurisdiction"] --> RET["Hybrid Retrieval (BM25 + Semantic RRF)"]
    IDX --> RET
    RET --> VAL["Citation Allow-List Validator"]
    VAL --> GEN["Grounded Response or Honest Fallback"]
```

---

## 11. Agentic AI Workflow (11 Specialized Components)

```mermaid
flowchart TB
    IN["User Input"] --> A1["1. Supervisor Agent (Routing + Injection Guard)"]
    A1 --> A2["2. Language Agent (EN/TA/HI/Tanglish/Hinglish)"]
    A2 --> A3["3. Profile Extraction Agent"]
    A3 --> A4["4. Scheme Discovery Agent (Hybrid RAG)"]
    A4 --> A5["5. Eligibility Agent (Deterministic Engine)"]
    A5 --> A6["6. Recommendation Agent (Hybrid Score + Adaptive Qs)"]
    A6 --> A7["7. Document Intelligence Agent"]
    A7 --> A8["8. Evidence Verification Agent"]
    A8 --> A9["9. Application Guidance Agent"]
    A8 --> A10["10. Family Welfare Agent"]
    A8 --> A11["11. Notification Agent"]
    A9 & A10 & A11 --> OUT["Grounded Citizen Response + Trace"]
```

---

## 12. Eligibility Decision Workflow

```mermaid
flowchart TD
    A["Receive Rule JSON + Profile"] --> B{"Scheme Expired?"}
    B -->|Yes| F["DOES_NOT_MEET_RECORDED_CRITERIA"]
    B -->|No| C{"Conflict or No Rule?"}
    C -->|Yes| M["MANUAL_REVIEW_REQUIRED"]
    C -->|No| D["Evaluate AND/OR/NOT Tree"]
    D --> E{"Exclusion or Mutual Exclusivity Hit?"}
    E -->|Yes| F
    E -->|No| G{"Any Required Leaf UNKNOWN?"}
    G -->|Yes| U["ADDITIONAL_INFORMATION_REQUIRED"]
    G -->|No| H{"All Criteria PASS?"}
    H -->|Yes| P["MEETS_RECORDED_CRITERIA"]
    H -->|No| F
```

---

## 13. Document Processing (OCR) Workflow

```mermaid
flowchart LR
    UP["Upload PDF/JPG/PNG (<=5MB)"] --> VAL["Validate Type & Size"]
    VAL --> MEM["Read Strictly in Memory"]
    MEM --> EXT["PyPDF / Tesseract OCR Extraction"]
    EXT --> CLS["Detect Document Type"]
    CLS --> FLD["Extract Fields + Confidence Score"]
    FLD --> CHK["Compare vs Citizen Profile"]
    CHK --> DEL["Discard Raw File Bytes (Privacy-by-Design)"]
    DEL --> RPT["Return Metadata + Readiness + Disclaimer"]
```

---

## 14. Deployment Architecture

```mermaid
flowchart TB
    Browser["Citizen Browser / Mobile PWA"] -->|HTTPS| FE["Frontend Container (Next.js 14)"]
    FE -->|"REST / SSE"| BE["Backend Container (FastAPI + Uvicorn)"]
    BE --> PG[("PostgreSQL 16 + pgvector")]
    BE --> RD[("Redis 7 Cache / Rate Limiter")]
    BE -.->|"Optional"| OL["Local Ollama / Hosted LLM API"]
```

---

## 15. Policy Update Workflow

```mermaid
flowchart LR
    A["Admin Uploads Revised Notification"] --> B["Line-Level Diff Generator"]
    B --> C["Pending Review Queue"]
    C --> D{"Admin Human Approval"}
    D -->|Reject| R["Logged as Rejected"]
    D -->|Approve| S["Save Previous Version Snapshot"]
    S --> U["Increment Scheme Version"]
    U --> N["Notify Opted-In Citizens"]
```
