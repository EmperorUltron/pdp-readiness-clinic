"""Retrieval evaluation: does BM25 surface the articles a reviewer expects for each section?

Runs offline (no API key). Labels: `gold` in pdpdraft/specs.py, checked by hand against the
official text. Ablations: light stemming on/off, official elucidation indexed or not.
Usage: python -m eval.retrieval_eval [--write results/retrieval.md]
"""
from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path

from pdpdraft.corpus import load
from pdpdraft.retrieve import BM25Index
from pdpdraft.glossary import expand
from pdpdraft.specs import all_sections

from .heldout import HELDOUT

KS = (3, 5, 8)


def _query(s, heldout: bool, use_glossary: bool) -> str:
    q = HELDOUT[s.id] if heldout else s.query
    return expand(q) if use_glossary else q


def evaluate(index: BM25Index, heldout: bool = False, use_glossary: bool = False) -> dict[str, float]:
    secs = all_sections()
    out: dict[str, float] = {}
    ranks = []
    for k in KS:
        rec = hit = 0.0
        for s in secs:
            got = [h.article.number for h in index.search(_query(s, heldout, use_glossary), k)]
            rec += len(set(got) & set(s.gold)) / len(s.gold)
            hit += any(g in got for g in s.gold)
        out[f"recall@{k}"] = rec / len(secs)
        out[f"hit@{k}"] = hit / len(secs)
    for s in secs:
        got = [h.article.number for h in index.search(_query(s, heldout, use_glossary), 50)]
        r = next((i + 1 for i, n in enumerate(got) if n in s.gold), None)
        ranks.append(1 / r if r else 0.0)
    out["MRR"] = sum(ranks) / len(ranks)
    return out


def misses(index: BM25Index, k: int = 5) -> list[str]:
    lines = []
    for s in all_sections():
        got = [h.article.number for h in index.search(expand(s.query), k)]
        lost = [g for g in s.gold if g not in got]
        if lost:
            lines.append(f"- `{s.id}` missed {lost}; got {got}")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write")
    args = ap.parse_args()
    arts = load()
    rows, best = [], None
    for stem, expl in product((False, True), (False, True)):
        idx = BM25Index(arts, use_stem=stem, with_explanation=expl)
        name = f"stem {'on' if stem else 'off'}, elucidation {'on' if expl else 'off'}"
        rows.append((name, evaluate(idx)))
        if stem and expl:
            best = idx
    rows.append(("stem on, elucidation on, **+ glossary**", evaluate(best, use_glossary=True)))
    rows.append(("held-out queries, no glossary", evaluate(best, heldout=True)))
    rows.append(("held-out queries, **+ glossary**", evaluate(best, heldout=True, use_glossary=True)))
    head = "| Variant | " + " | ".join(rows[0][1]) + " |"
    sep = "|" + "---|" * (len(rows[0][1]) + 1)
    body = ["| " + n + " | " + " | ".join(f"{v:.2f}" for v in m.values()) + " |" for n, m in rows]
    n_secs = len(all_sections()); n_gold = sum(len(s.gold) for s in all_sections())
    md = "\n".join([f"# Retrieval evaluation\n\n{n_secs} section queries, {n_gold} gold articles, corpus of {len(arts)} articles.\n",
                    head, sep, *body, "\n## Remaining misses at k=5 (stem + elucidation + glossary, main queries)\n", *(misses(best) or ["- none"])])
    print(md)
    if args.write:
        Path(args.write).parent.mkdir(parents=True, exist_ok=True)
        Path(args.write).write_text(md + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
