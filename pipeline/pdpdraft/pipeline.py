"""Intake -> retrieve -> draft -> validate -> review packet."""
from __future__ import annotations

from dataclasses import dataclass

from .corpus import Article, load
from .draft import DraftSection, Drafter
from .glossary import expand
from .intake import ClinicIntake
from .retrieve import BM25Index
from .specs import DOCUMENTS, Section
from .validate import Report, validate


@dataclass
class SectionResult:
    section: Section
    context: list[Article]
    draft: DraftSection
    report: Report


def retrieve_context(index: BM25Index, section: Section, k: int = 6, max_articles: int = 10) -> list[Article]:
    """Curated articles first (reviewed per section), then BM25 hits for anything else relevant."""
    ids = list(section.gold)
    for h in index.search(expand(section.query), k):
        if h.article.number not in ids:
            ids.append(h.article.number)
    return [index.articles[n] for n in ids[:max_articles]]


def run(doc: str, intake: ClinicIntake, drafter: Drafter, index: BM25Index | None = None) -> list[SectionResult]:
    corpus = load()
    index = index or BM25Index(corpus)
    out = []
    for section in DOCUMENTS[doc][1]:
        ctx = retrieve_context(index, section)
        draft = drafter.draft(section, intake, ctx)
        rep = validate(draft, section, corpus, {a.number for a in ctx})
        out.append(SectionResult(section, ctx, draft, rep))
    return out


def review_packet(doc: str, intake: ClinicIntake, results: list[SectionResult]) -> str:
    title = DOCUMENTS[doc][0]
    lines = [f"# DRAF: {title}", f"_{intake.clinic_name}. Draf otomatis untuk ditinjau manusia; bukan nasihat hukum._", ""]
    blocked = sum(not r.report.passed for r in results)
    lines += [f"**Status validasi:** {len(results) - blocked}/{len(results)} bagian lolos tanpa error.", ""]
    for r in results:
        lines.append(f"## {r.section.title}")
        for i, c in enumerate(r.draft.clauses, 1):
            refs = ", ".join(f"Ps {x.pasal}" + (f" ayat ({x.ayat})" if x.ayat else "") for x in c.citations)
            lines.append(f"{i}. {c.text} _[{refs}]_")
        if r.draft.open_questions:
            lines += ["", "**Perlu dikonfirmasi ke klinik:**", *[f"- {q}" for q in r.draft.open_questions]]
        if r.report.flags:
            lines += ["", "**Catatan validator:**"]
            lines += [f"- [{f.level}] {f.check}" + (f" (klausul {f.clause + 1})" if f.clause is not None else "") + f": {f.message}"
                      for f in r.report.flags]
        lines += ["", "- [ ] Reviewer sudah membaca pasal yang dikutip", ""]
    return "\n".join(lines)
