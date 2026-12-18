"""No-LLM baseline drafter: quotes the first clause of each retrieved article.

Useful to run the whole pipeline without credentials and as the clean input for fault
injection in eval/validator_eval.py. It is correct by construction and unreadable for a
clinic, which is exactly why the LLM step exists.
"""
from __future__ import annotations

from .corpus import Article
from .draft import Citation, Clause, DraftSection
from .intake import ClinicIntake
from .specs import Section


class ExtractiveDrafter:
    def draft(self, section: Section, intake: ClinicIntake, articles: list[Article]) -> DraftSection:
        clauses = []
        for a in articles[:5]:
            if a.ayat:
                n, text = next(iter(a.ayat.items()))
                clauses.append(Clause(text=text, citations=[Citation(pasal=a.number, ayat=n)]))
            else:
                clauses.append(Clause(text=a.text[:400], citations=[Citation(pasal=a.number)]))
        return DraftSection(section_id=section.id, clauses=clauses)
