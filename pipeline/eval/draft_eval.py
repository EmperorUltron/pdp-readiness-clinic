"""End-to-end drafting evaluation over the fictional clinics in data/eval/clinics/.

For every clinic x document x section: retrieve, draft, validate. Reports the share of
citations that are valid and grounded, expected-article coverage, sections that pass with no
error, warnings per section, and (for Claude) tokens and estimated cost.

  python -m eval.draft_eval --baseline          # no credentials; extractive reference
  python -m eval.draft_eval                     # Claude (ant auth login, or ANTHROPIC_API_KEY)

Cost guard: Claude runs 3 clinics x 24 sections = 72 calls. Measured cost is printed at the end.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from pdpdraft.corpus import load
from pdpdraft.intake import ClinicIntake
from pdpdraft.pipeline import run
from pdpdraft.retrieve import BM25Index
from pdpdraft.specs import DOCUMENTS

CLINICS = Path(__file__).resolve().parent.parent / "data" / "eval" / "clinics"
PRICE_IN, PRICE_OUT = 4.0, 20.0   # US$ per million tokens, claude-opus-5-5 list price (Nov 2026)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", action="store_true")
    ap.add_argument("--write")
    ap.add_argument("--packets", help="folder to save review packets")
    a = ap.parse_args()
    if a.baseline:
        from pdpdraft.baseline import ExtractiveDrafter
        drafter, label = ExtractiveDrafter(), "extractive baseline (no LLM)"
    else:
        from pdpdraft.draft import ClaudeDrafter
        drafter = ClaudeDrafter(); label = f"Claude ({drafter.model}, effort {drafter.effort})"
    corpus = load(); index = BM25Index(corpus)
    n_cit = n_err_cit = sections = passed = warnings = gold_hit = gold_total = 0
    for f in sorted(CLINICS.glob("*.json")):
        intake = ClinicIntake.model_validate(json.loads(f.read_text(encoding="utf-8")))
        for doc in DOCUMENTS:
            results = run(doc, intake, drafter, index)
            if a.packets:
                from pdpdraft.pipeline import review_packet
                p = Path(a.packets) / f"{f.stem}-{doc}.md"; p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(review_packet(doc, intake, results), encoding="utf-8")
            for r in results:
                sections += 1
                passed += r.report.passed
                warnings += sum(fl.level == "warning" for fl in r.report.flags)
                n_cit += r.report.n_citations
                n_err_cit += sum(fl.check in ("exists", "grounded") for fl in r.report.errors)
                cited = {c.pasal for cl in r.draft.clauses for c in cl.citations}
                gold_hit += len(cited & set(r.section.gold)); gold_total += len(r.section.gold)
    lines = [f"# Drafting evaluation: {label}\n",
             f"{len(list(CLINICS.glob('*.json')))} fictional clinics, {sections} sections.\n",
             "| Metric | Value |", "|---|---|",
             f"| Citations | {n_cit} |",
             f"| Citations valid and grounded | {1 - n_err_cit / max(n_cit, 1):.1%} |",
             f"| Expected articles cited | {gold_hit / gold_total:.1%} |",
             f"| Sections with no validator error | {passed}/{sections} |",
             f"| Warnings per section | {warnings / sections:.2f} |"]
    if not a.baseline:
        tin = sum(u["input"] for u in drafter.usage); tout = sum(u["output"] for u in drafter.usage)
        lines += [f"| Tokens in / out | {tin:,} / {tout:,} |",
                  f"| Estimated cost | US${tin / 1e6 * PRICE_IN + tout / 1e6 * PRICE_OUT:.2f} |"]
    md = "\n".join(lines)
    print(md)
    if a.write:
        Path(a.write).parent.mkdir(parents=True, exist_ok=True); Path(a.write).write_text(md + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
