# 4. Architecture: today and next

## Today (v1, live)
```mermaid
flowchart LR
  A[Clinic receives plain-text email] -->|replies "yes"| B[Landing page + 15-question quiz]
  B --> C[Weighted score + top 5 fixes, computed in the browser]
  C --> D[Contact form / WhatsApp]
  D --> E[Intake Google Form]
  E --> F[Drafts from 6 verified templates, AI-assisted]
  F --> G[Human review against PP 33/2026 text]
  G --> H[Watermarked PDF draft -> revision -> final Word]
```
- Static single-file site, no backend, no build step. Quiz answers never leave the device (a privacy promise that is also a selling point).
- Scoring is a pure module (`src/scoring.js`) with unit tests.

## Next (v2, planned): retrieval-grounded document drafting
```mermaid
flowchart LR
  I[Intake form JSON] --> R[Retriever over PP 33/2026 articles + template clauses]
  R --> L[LLM drafts each document section with article citations]
  L --> V[Validator: every cited article exists and supports the clause]
  V --> H[Human review queue]
  H --> O[Final documents]
```
Planned evaluation: citation accuracy on a hand-labelled set of fictional clinics, and reviewer edit distance per section, to measure how much human time the pipeline actually saves.
