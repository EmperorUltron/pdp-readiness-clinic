# pdpdraft: retrieval-grounded drafting with citation checks

Turns a clinic's intake form into draft compliance documents under **PP 33/2026**, where every clause cites the article it rests on, and every citation is checked before a human reviewer sees it.

```mermaid
flowchart LR
  I[Intake form JSON] --> R[BM25 over 225 articles + glossary expansion<br/>+ curated articles per section]
  R --> L[Claude drafts each section<br/>structured output, citation per clause]
  L --> V[Validator: exists · grounded · inline · coverage · support · risky wording]
  V --> H[Review packet: draft + flags + checklist]
```

## Results (offline, reproducible)

**Retrieval** ([full table](results/retrieval.md)): 24 section queries, 41 hand-checked gold articles.

| Variant | recall@5 | hit@5 | MRR |
|---|---|---|---|
| BM25, no stemming | 0.51 | 0.67 | 0.44 |
| + light stemming + official elucidation | 0.54 | 0.75 | 0.58 |
| **+ lay-to-legal glossary** | **0.83** | **0.96** | **0.75** |
| Held-out paraphrases, no glossary | 0.38 | 0.54 | 0.43 |
| Held-out paraphrases, **+ glossary** | **0.67** | **0.79** | **0.54** |

The main failure was vocabulary: staff say *vendor*, *bocor*, *CCTV*; the law says *Prosesor Data Pribadi*, *Kegagalan Pelindungan*, *alat pemroses data visual*. A 30-entry glossary fixed most of it. The gap between the main and held-out rows (0.83 vs 0.67) is the honest size of the overfit, since the glossary and main queries were written by the same person.

**Validator** ([full table](results/validator.md)): 212 clean clauses, one fault injected per clause per type.

| Fault | Caught |
|---|---|
| Non-existent article / clause, missing citation, article outside the context, uncited mention, risky wording | 100% |
| Real article from the context, but the wrong one | 97% |
| False alarms on clean clauses | 1 error, 4 flags of 212 |

Caveat: the clean clauses are verbatim law, so word overlap with the right article is high. LLM paraphrases will overlap less, and the misattribution check will be weaker on them. Measuring that needs the Claude run below.

**Drafting**: the extractive baseline ([results](results/draft-baseline.md), [example packet](examples/baseline-breach-packet.md)) cites validly by construction but is unreadable for a clinic. The Claude run is wired and tested with a mocked client; real numbers will be added after the first run (3 fictional clinics × 24 sections = 72 calls, cost printed at the end).

## Design choices
- **BM25, not embeddings.** 225 articles; a transparent, dependency-free ranker is easier to evaluate and debug. The eval shows where it fails (vocabulary), and that failure has a cheap fix.
- **Curated + retrieved context.** Each section pins the articles a reviewer expects, then adds BM25 hits. The retrieval eval measures the retriever alone, so it stays honest about what happens for new sections.
- **Structured output.** Claude returns `{clauses: [{text, citations: [{pasal, ayat}]}], open_questions}` validated by Pydantic, so citations are data, not free text to regex.
- **Validator separates errors from warnings.** Errors (fabricated or ungrounded citations) block a section; warnings (coverage, weak support, risky wording) become the reviewer's checklist.
- **Human in the loop by design.** The output is a review packet, not a final document. This is administrative help, not legal advice.
- **Server-side refusal fallback** enabled; refusals raise instead of returning empty drafts.

## Run
```bash
pip install -e ".[dev]"
pytest                                       # 16 tests, no credentials needed
python -m eval.retrieval_eval                # retrieval table
python -m eval.validator_eval                # fault injection table
python -m pdpdraft breach data/eval/clinics/klinik-contoh-sehat.json --baseline
ant auth login   # or set ANTHROPIC_API_KEY
python -m pdpdraft breach data/eval/clinics/klinik-contoh-sehat.json   # Claude
python -m eval.draft_eval --write results/draft-claude.md             # 72 calls
```

## Data
- `data/pp-33-2026.txt`: text of PP 33/2026 (State Gazette 2026/88). Indonesian statutes are not subject to copyright (Law 28/2014 Art. 42).
- `data/eval/clinics/`: three **fictional** clinics. No real clinic or patient data is used anywhere.
- The paid document templates are not in this repository.
