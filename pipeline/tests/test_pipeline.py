import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from pdpdraft.baseline import ExtractiveDrafter
from pdpdraft.corpus import load
from pdpdraft.draft import Citation, Clause, ClaudeDrafter, DraftRefused, DraftSection
from pdpdraft.glossary import expand
from pdpdraft.intake import ClinicIntake
from pdpdraft.pipeline import retrieve_context, review_packet, run
from pdpdraft.retrieve import BM25Index
from pdpdraft.specs import DOCUMENTS, all_sections
from pdpdraft.validate import validate

ROOT = Path(__file__).resolve().parent.parent
CORPUS = load()
INDEX = BM25Index(CORPUS)
INTAKE = ClinicIntake.model_validate(json.loads((ROOT / "data/eval/clinics/klinik-contoh-sehat.json").read_text()))
SECTION = next(s for s in all_sections() if s.id == "breach.notif")


def test_corpus_has_all_225_articles_with_clauses_and_elucidation():
    assert sorted(CORPUS) == list(range(1, 226))
    assert "3 x 24" in CORPUS[114].ayat[1]
    assert "spesifik" in CORPUS[120].ayat[2]
    assert CORPUS[74].explanation.startswith("Ayat (1)")
    assert "PENJELASAN" not in CORPUS[224].text


def test_specs_only_reference_real_articles():
    for s in all_sections():
        assert s.gold and all(g in CORPUS for g in s.gold)


def test_glossary_bridges_lay_wording():
    lay = "data pasien bocor siapa yang harus diberi tahu"
    assert 114 not in [h.article.number for h in INDEX.search(lay, 5)]
    assert 114 in [h.article.number for h in INDEX.search(expand(lay), 5)]


def test_context_puts_curated_articles_first():
    ctx = retrieve_context(INDEX, SECTION)
    assert [a.number for a in ctx[:2]] == [114, 115]
    assert len(ctx) <= 10


def _draft(*clauses):
    return DraftSection(section_id=SECTION.id, clauses=list(clauses))


def _ok():
    return Clause(text=CORPUS[114].ayat[1], citations=[Citation(pasal=114, ayat=1)])


CTX = {114, 115, 116}


def test_clean_clause_passes():
    assert validate(_draft(_ok()), SECTION, CORPUS, CTX).passed


@pytest.mark.parametrize("clause,check", [
    (Clause(text="x", citations=[Citation(pasal=999)]), "exists"),
    (Clause(text="x", citations=[Citation(pasal=114, ayat=42)]), "exists"),
    (Clause(text="x", citations=[]), "exists"),
    (Clause(text=CORPUS[30].text, citations=[Citation(pasal=30)]), "grounded"),
    (Clause(text="Lihat juga Pasal 185.", citations=[Citation(pasal=114, ayat=1)]), "inline"),
])
def test_validator_errors(clause, check):
    rep = validate(_draft(clause), SECTION, CORPUS, CTX)
    assert not rep.passed and any(f.check == check for f in rep.errors)


def test_risky_wording_and_coverage_are_warnings():
    c = Clause(text=CORPUS[114].ayat[1] + " Klinik dijamin bebas sanksi.", citations=[Citation(pasal=114, ayat=1)])
    rep = validate(_draft(c), SECTION, CORPUS, CTX)
    assert rep.passed
    assert {f.check for f in rep.flags} >= {"risky", "coverage"}


def test_misattributed_citation_is_flagged():
    c = Clause(text=CORPUS[116].ayat[1], citations=[Citation(pasal=114, ayat=1)])
    rep = validate(_draft(c), SECTION, CORPUS, CTX)
    assert any(f.check == "support" for f in rep.flags)


def test_baseline_pipeline_produces_review_packet():
    results = run("breach", INTAKE, ExtractiveDrafter(), INDEX)
    md = review_packet("breach", INTAKE, results)
    assert md.startswith("# DRAF:") and "Status validasi" in md and "Reviewer" in md


class FakeMessages:
    def __init__(self, resp):
        self.resp, self.kwargs = resp, None

    def parse(self, **kw):
        self.kwargs = kw
        return self.resp


def _client(resp):
    return SimpleNamespace(beta=SimpleNamespace(messages=FakeMessages(resp)))


def test_claude_drafter_sends_structured_request_and_returns_parsed():
    parsed = DraftSection(section_id="?", clauses=[_ok()])
    resp = SimpleNamespace(stop_reason="end_turn", parsed_output=parsed, usage=SimpleNamespace(input_tokens=10, output_tokens=5))
    client = _client(resp)
    out = ClaudeDrafter(client=client).draft(SECTION, INTAKE, [CORPUS[114]])
    kw = client.beta.messages.kwargs
    assert kw["model"] == "claude-opus-5-5" and kw["output_format"] is DraftSection
    assert kw["fallbacks"] == "default" and "server-side-fallback-2026-07-01" in kw["betas"]
    assert '<article pasal="114"' in kw["messages"][0]["content"]
    assert out.section_id == SECTION.id


def test_claude_drafter_raises_on_refusal():
    resp = SimpleNamespace(stop_reason="refusal", stop_details=SimpleNamespace(category=None))
    with pytest.raises(DraftRefused):
        ClaudeDrafter(client=_client(resp)).draft(SECTION, INTAKE, [CORPUS[114]])


def test_every_document_has_sections():
    assert set(DOCUMENTS) == {"ropa", "notice", "consent", "vendor", "breach", "dpia", "security"}
