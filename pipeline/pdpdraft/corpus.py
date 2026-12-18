"""Parse the official PP 33/2026 text into articles (pasal) with their clauses (ayat).

The source is a plain-text copy of the State Secretariat's certified copy. It has two parts:
the operative body ("batang tubuh") and the official elucidation ("PENJELASAN"). The
elucidation repeats "Pasal N" headings, so it is attached to each article as `explanation`
instead of being parsed as duplicate articles.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

DEFAULT_SOURCE = Path(__file__).resolve().parent.parent / "data" / "pp-33-2026.txt"

_ARTICLE_RE = re.compile(r"^Pasal (\d+)$")
_AYAT_RE = re.compile(r"^\((\d+)\)\s*(.*)")
_HEADING_RE = re.compile(r"^(BAB [IVXLC]+|Bagian \w+|Paragraf \d+)\b")


@dataclass
class Article:
    number: int
    text: str                                   # operative text, whitespace-normalised
    ayat: dict[int, str] = field(default_factory=dict)
    heading: str = ""                           # nearest BAB / Bagian / Paragraf title
    explanation: str = ""                       # official elucidation, may be "Cukup jelas."

    @property
    def ref(self) -> str:
        return f"Pasal {self.number}"


def _clean(raw: str) -> list[str]:
    lines = []
    for line in raw.replace("\f", "").splitlines():
        if re.fullmatch(r"\s*-\s*\d+\s*-\s*", line):    # page numbers like "- 61 -"
            continue
        lines.append(line)
    return lines


def parse(raw: str) -> dict[int, Article]:
    lines = _clean(raw)
    split = next(i for i, l in enumerate(lines) if l.strip() == "PENJELASAN")
    body, expl = lines[:split], lines[split:]

    articles: dict[int, Article] = {}
    heading, title_next = "", False
    current: int | None = None
    buf: list[str] = []

    def flush() -> None:
        if current is None:
            return
        text = " ".join(" ".join(buf).split())
        art = Article(current, text, heading=heading_for[current])
        ayat_no, parts = None, {}
        for l in buf:
            m = _AYAT_RE.match(l.strip())
            if m:
                ayat_no = int(m.group(1))
                parts[ayat_no] = [m.group(2)]
            elif ayat_no is not None:
                parts[ayat_no].append(l.strip())
        art.ayat = {k: " ".join(" ".join(v).split()) for k, v in parts.items()}
        articles[current] = art

    heading_for: dict[int, str] = {}
    for line in body:
        s = line.strip()
        m = _ARTICLE_RE.match(s)
        if m:
            flush()
            current, buf = int(m.group(1)), []
            heading_for[current] = heading
            continue
        if line.startswith(" " * 20) and s:      # centred headings in the source layout
            if _HEADING_RE.match(s):
                heading, title_next = s, True
            elif title_next:
                heading, title_next = f"{heading} {s}", False
            continue
        if current is not None and s:
            buf.append(line)
    flush()

    # Attach the elucidation to each article.
    current, buf = None, []
    for line in expl:
        s = line.strip()
        m = _ARTICLE_RE.match(s)
        if m:
            if current in articles:
                articles[current].explanation = " ".join(" ".join(buf).split())
            current, buf = int(m.group(1)), []
        elif current is not None and s and not line.startswith(" " * 20):
            buf.append(s)
    if current in articles:
        tail = " ".join(" ".join(buf).split())
        articles[current].explanation = tail.split(" TAMBAHAN LEMBARAN NEGARA")[0]
    return articles


@lru_cache(maxsize=2)
def load(path: str | Path = DEFAULT_SOURCE) -> dict[int, Article]:
    return parse(Path(path).read_text(encoding="utf-8"))
