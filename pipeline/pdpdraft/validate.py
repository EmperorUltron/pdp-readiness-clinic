"""Check every citation before a human sees the draft.

Checks, from hard to soft:
  exists      the cited pasal (and ayat) exists in PP 33/2026            -> error
  grounded    the cited pasal was in the context given to the model       -> error
  inline      an article named in the text is in context (error) and cited (warning)
  coverage    the section cites every article a reviewer expects          -> warning
  support     the clause shares enough words with what it cites, and no other
              article in context fits it clearly better                    -> warning
  risky       wording a human must look at (guarantees, legal advice)     -> warning
Errors block the draft; warnings go to the reviewer's checklist.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .corpus import Article
from .draft import DraftSection
from .retrieve import tokenize
from .specs import Section

RISKY = [r"\bdijamin\b", r"\bpasti patuh\b", r"\bbebas sanksi\b", r"\bnasihat hukum\b(?! )",
         r"\bwajib menunjuk ppdp\b", r"\btidak wajib menunjuk ppdp\b"]
SUPPORT_MIN = 0.2
MISATTRIBUTION_MARGIN = 0.15


@dataclass
class Flag:
    level: str      # "error" | "warning"
    check: str
    clause: int | None
    message: str


@dataclass
class Report:
    section_id: str
    flags: list[Flag] = field(default_factory=list)
    n_citations: int = 0

    @property
    def errors(self) -> list[Flag]:
        return [f for f in self.flags if f.level == "error"]

    @property
    def passed(self) -> bool:
        return not self.errors


def support_score(text: str, article: Article) -> float:
    words = set(tokenize(text))
    if not words:
        return 1.0
    art = set(tokenize(f"{article.heading} {article.text}"))
    return len(words & art) / len(words)


def validate(draft: DraftSection, section: Section, corpus: dict[int, Article],
             context_ids: set[int]) -> Report:
    rep = Report(draft.section_id)
    cited_all: set[int] = set()
    for i, c in enumerate(draft.clauses):
        cited = {x.pasal for x in c.citations}
        cited_all |= cited
        rep.n_citations += len(c.citations)
        if not c.citations:
            rep.flags.append(Flag("error", "exists", i, "clause has no citation"))
        for x in c.citations:
            art = corpus.get(x.pasal)
            if art is None:
                rep.flags.append(Flag("error", "exists", i, f"Pasal {x.pasal} does not exist"))
                continue
            if x.ayat is not None and x.ayat not in art.ayat:
                rep.flags.append(Flag("error", "exists", i, f"Pasal {x.pasal} has no ayat ({x.ayat})"))
            if x.pasal not in context_ids:
                rep.flags.append(Flag("error", "grounded", i, f"Pasal {x.pasal} was not in the retrieved context"))
        for n in map(int, re.findall(r"Pasal\s+(\d+)", c.text)):
            if n in cited:
                continue
            if n not in corpus or n not in context_ids:
                rep.flags.append(Flag("error", "inline", i, f"text mentions Pasal {n}, which is not in the context"))
            else:
                rep.flags.append(Flag("warning", "inline", i, f"text mentions Pasal {n} without citing it"))
        known = [corpus[p] for p in cited if p in corpus]
        if known:
            best = max(support_score(c.text, a) for a in known)
            alt = max(((support_score(c.text, corpus[n]), n) for n in context_ids - cited if n in corpus), default=(0.0, None))
            if best < SUPPORT_MIN:
                rep.flags.append(Flag("warning", "support", i, f"weak overlap with cited text ({best:.2f})"))
            elif alt[0] - best > MISATTRIBUTION_MARGIN:
                rep.flags.append(Flag("warning", "support", i,
                                      f"Pasal {alt[1]} in context fits this clause better ({alt[0]:.2f} vs {best:.2f})"))
        for pat in RISKY:
            if re.search(pat, c.text.lower()):
                rep.flags.append(Flag("warning", "risky", i, f"check wording: /{pat}/"))
    missing = [g for g in section.gold if g not in cited_all]
    if missing:
        rep.flags.append(Flag("warning", "coverage", None, f"expected articles not cited: {missing}"))
    return rep
