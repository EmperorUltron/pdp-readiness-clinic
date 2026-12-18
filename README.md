# PDP Readiness Check for Clinics

**A solo-built product validating demand for data-protection compliance among small Indonesian clinics, ahead of PP 33/2026 taking effect on 16 January 2027.**

Live tool (Indonesian): **[daffaadsya.com](https://daffaadsya.com)** · English demo: [`demo/`](demo/index.html) · Case study page: [`case-study/`](case-study/index.html)

> Status: in validation. Outreach started 14 Dec 2026; first results checkpoint 8 Jan 2027. This README will be updated with real numbers, including if the hypothesis fails.

---

## The problem
Indonesia's Personal Data Protection Law gets its implementing regulation, **PP 33/2026**, on 16 January 2027. Clinics hold health data, the highest-risk category, so they need a record of processing, a privacy notice, consent forms, vendor agreements, a 3×24-hour breach procedure and a mandatory impact assessment. Law firms serve corporations; small clinics are left with generic templates or nothing.

## What I built

| Piece | What it shows |
| --- | --- |
| [Opportunity research](docs/01-opportunity-research.md) | Weighted rubric across 8 regulation-driven ideas, with hard gates for durability and capital |
| [Regulation analysis](docs/02-regulation-analysis.md) | Claims verified against the 220 KB primary legal text; two facts corrected that secondary sources got wrong |
| Readiness quiz ([live](https://daffaadsya.com), [demo](demo/index.html)) | 15 questions, 5 areas, impact-weighted score /100, top-5 fixes; runs fully client-side |
| [Scoring module + tests](src/scoring.js) | Pure function shared by browser and Node; 8 unit tests for edge cases (incomplete quiz, all "don't know", weights) |
| [Email deliverability](docs/03-email-deliverability.md) | SPF/DKIM/DMARC, blocklist fix, warm-up; mail-tester 9.6/10 on a new domain |
| [Document pack](samples/README.md) | 6 compliance documents mapped to specific articles; structure and fictional sample published |
| [Architecture](docs/04-architecture.md) | Current flow and the planned retrieval-grounded drafting pipeline |

## Key decisions and why
- **Validate before building the AI pipeline.** A static page and a quiz cost almost nothing; a drafting pipeline only makes sense once clinics actually pay.
- **"Don't know" scores zero.** An undocumented control cannot be proven, so the quiz treats it as a gap and labels it as such.
- **Weights by regulatory impact.** Mandatory documents (RoPA, DPIA, vendor agreements, breach procedure, role-based access) weigh 3; hygiene items weigh 1.
- **No data leaves the browser.** For a privacy product, the privacy promise is part of the pitch.
- **Trust over fear.** The supervisory agency did not exist yet, so the pitch is patient trust and proof of compliance, not fines.
- **Honest about limits.** Administrative help, not legal advice; the uncertain DPO obligation is shown as uncertain.

## AI in the workflow
- Research, regulation cross-checking and first drafts were produced with an LLM agent (Claude), then verified by hand against the primary text. Every article cited in the product was checked.
- **Next:** turn the manual "intake form → template → draft → review" loop into a retrieval-grounded pipeline with citation validation and an evaluation set (see [architecture](docs/04-architecture.md)).

## Run it
```bash
npm test                     # 8 unit tests, Node 18+
npx serve .                  # then open /demo/ (ES modules need a local server)
```

## Results
_To be filled after 8 Jan 2027: emails sent, reply rate, quiz completions, paid clients, and what I would change._

---
Built by **M Daffa Adsya Alfawazi**, Information Systems student heading toward Applied AI Engineering. Contact: daffa@daffaadsya.com
Code: MIT. Document templates are not included.
