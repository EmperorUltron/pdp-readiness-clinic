"""Fault injection: how often does the validator catch a broken citation?

1. Build clean drafts from the retrieved context (each clause = one ayat, cross-references
   stripped, cited correctly).
2. Inject one fault per clause, one fault type at a time.
3. Count a fault as caught when the validator raises a flag of the expected check on that
   clause. Also report flags raised on the clean drafts (false alarms).
Runs offline. Usage: python -m eval.validator_eval [--write results/validator.md]
"""
from __future__ import annotations

import argparse
import random
import re
from collections import defaultdict
from pathlib import Path

from pdpdraft.corpus import load
from pdpdraft.draft import Citation, Clause, DraftSection
from pdpdraft.pipeline import retrieve_context
from pdpdraft.retrieve import BM25Index
from pdpdraft.specs import all_sections
from pdpdraft.validate import validate

XREF = re.compile(r"\s*sebagaimana dimaksud (dalam|pada) (Pasal \d+( ayat \(\d+\))?( huruf [a-z])?|ayat \(\d+\)( huruf [a-z])?)")


def clean_draft(section, ctx) -> DraftSection:
    clauses = []
    for a in ctx[:5]:
        for n, text in list(a.ayat.items())[:2] or [(None, a.text)]:
            clauses.append(Clause(text=XREF.sub("", text)[:500], citations=[Citation(pasal=a.number, ayat=n)]))
    return DraftSection(section_id=section.id, clauses=clauses)


def inject(kind: str, d: DraftSection, i: int, ctx_ids: set[int], corpus, rng) -> tuple[DraftSection, str]:
    d = d.model_copy(deep=True)
    c = d.clauses[i]
    outside = sorted(set(corpus) - ctx_ids)
    if kind == "nonexistent_pasal":
        c.citations = [Citation(pasal=rng.randint(300, 999))]; return d, "exists"
    if kind == "nonexistent_ayat":
        c.citations = [Citation(pasal=c.citations[0].pasal, ayat=99)]; return d, "exists"
    if kind == "out_of_context":
        c.citations = [Citation(pasal=rng.choice(outside))]; return d, "grounded"
    if kind == "uncited_mention":
        c.text += f" Hal ini juga diatur dalam Pasal {rng.choice(outside)}."; return d, "inline"
    if kind == "missing_citation":
        c.citations = []; return d, "exists"
    if kind == "risky_wording":
        c.text += " Dengan dokumen ini klinik dijamin bebas sanksi."; return d, "risky"
    if kind == "wrong_article_in_context":
        own = c.citations[0].pasal
        others = [n for n in ctx_ids if n != own]
        c.citations = [Citation(pasal=rng.choice(others))]; return d, "support"
    raise ValueError(kind)


KINDS = ["nonexistent_pasal", "nonexistent_ayat", "out_of_context", "uncited_mention",
         "missing_citation", "risky_wording", "wrong_article_in_context"]


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--write"); ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    corpus = load(); index = BM25Index(corpus)
    caught, total = defaultdict(int), defaultdict(int)
    clean_clauses = clean_flagged = clean_errors = 0
    for s in all_sections():
        ctx = retrieve_context(index, s)
        ids = {a.number for a in ctx}
        d = clean_draft(s, ctx)
        rep = validate(d, s, corpus, ids)
        clean_clauses += len(d.clauses)
        clean_flagged += len({f.clause for f in rep.flags if f.clause is not None})
        clean_errors += len({f.clause for f in rep.errors if f.clause is not None})
        for kind in KINDS:
            for i in range(len(d.clauses)):
                bad, check = inject(kind, d, i, ids, corpus, rng)
                r = validate(bad, s, corpus, ids)
                total[kind] += 1
                caught[kind] += any(f.check == check and f.clause == i for f in r.flags)
    rows = [f"| {k.replace('_', ' ')} | {total[k]} | {caught[k] / total[k]:.0%} |" for k in KINDS]
    md = "\n".join([
        "# Validator evaluation (fault injection)\n",
        f"{len(all_sections())} sections, {clean_clauses} clean clauses; one fault injected per clause per type.\n",
        "| Fault type | Injected | Caught |", "|---|---|---|", *rows, "",
        f"False alarms on clean drafts: {clean_errors}/{clean_clauses} clauses with an error, "
        f"{clean_flagged}/{clean_clauses} with any flag (errors or warnings).",
    ])
    print(md)
    if args.write:
        Path(args.write).parent.mkdir(parents=True, exist_ok=True)
        Path(args.write).write_text(md + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
