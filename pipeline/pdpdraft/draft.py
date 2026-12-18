"""Draft one document section from retrieved articles, with a citation on every clause."""
from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel, Field

from .corpus import Article
from .intake import ClinicIntake
from .specs import Section


class Citation(BaseModel):
    pasal: int = Field(description="Article number in PP 33/2026")
    ayat: int | None = Field(default=None, description="Clause number, if the article has clauses")


class Clause(BaseModel):
    text: str = Field(description="One clause of the document, in plain Indonesian for clinic staff and patients")
    citations: list[Citation] = Field(description="Articles from the provided context that support this clause")


class DraftSection(BaseModel):
    section_id: str
    clauses: list[Clause]
    open_questions: list[str] = Field(default=[], description="Facts missing from the intake that a human must confirm")


SYSTEM = """You draft compliance documents for small Indonesian clinics under PP 33/2026 \
(Government Regulation on Personal Data Protection). Write in plain Indonesian that clinic \
staff and patients understand.

Rules:
- Use only the articles given in <context>. Every clause cites at least one of them by pasal \
and, where the clause relies on a specific clause, ayat.
- Do not mention any article number in the clause text that you do not also cite.
- Where the intake does not say something you need, write a bracketed placeholder such as \
[MASA RETENSI CCTV] and add a question to open_questions. Never invent facts about the clinic.
- This is administrative help, not legal advice. Do not promise compliance. Where the law is \
uncertain for small clinics (for example whether a formal PPDP must be appointed), say so.
- Never ask for or include patient data."""


def render_context(articles: list[Article]) -> str:
    parts = []
    for a in articles:
        ayat = "\n".join(f"  ({k}) {v}" for k, v in a.ayat.items()) or f"  {a.text}"
        parts.append(f'<article pasal="{a.number}" heading="{a.heading}">\n{ayat}\n</article>')
    return "<context>\n" + "\n".join(parts) + "\n</context>"


def build_prompt(section: Section, intake: ClinicIntake, articles: list[Article]) -> str:
    return (f"{render_context(articles)}\n\n<clinic>\n{intake.summary()}\n</clinic>\n\n"
            f"<task>\nDraft the section \"{section.title}\" (id {section.id}). {section.instructions} "
            f"Write 3 to 8 clauses.\n</task>")


class Drafter(Protocol):
    def draft(self, section: Section, intake: ClinicIntake, articles: list[Article]) -> DraftSection: ...


class DraftRefused(RuntimeError):
    pass


class ClaudeDrafter:
    """Structured-output drafting with Claude. Needs credentials: `ant auth login` or ANTHROPIC_API_KEY."""

    def __init__(self, model: str = "claude-opus-5-5", effort: str = "medium", client=None):
        if client is None:
            import anthropic
            client = anthropic.Anthropic()
        self.client, self.model, self.effort = client, model, effort
        self.usage: list[dict] = []

    def draft(self, section: Section, intake: ClinicIntake, articles: list[Article]) -> DraftSection:
        resp = self.client.beta.messages.parse(
            model=self.model,
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": self.effort},
            system=SYSTEM,
            messages=[{"role": "user", "content": build_prompt(section, intake, articles)}],
            output_format=DraftSection,
        )
        if resp.stop_reason == "refusal":
            raise DraftRefused(f"{section.id}: {getattr(resp.stop_details, 'category', None)}")
        self.usage.append({"section": section.id, "input": resp.usage.input_tokens, "output": resp.usage.output_tokens})
        out = resp.parsed_output
        out.section_id = section.id
        return out
