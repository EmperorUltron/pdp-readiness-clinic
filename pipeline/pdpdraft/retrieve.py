"""BM25 retrieval over PP 33/2026 articles.

Dependency-free on purpose: the corpus is 225 articles, so a transparent implementation is
easier to inspect and evaluate than an embedding service. Options exist so the evaluation can
measure what each choice is worth (light stemming, indexing the official elucidation).
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .corpus import Article

STOPWORDS = set("""
yang dan atau dari untuk dalam pada dengan oleh sebagai adalah ini itu tersebut ke di
akan dapat harus wajib paling sedikit sebagaimana dimaksud ayat huruf pasal angka hal
tidak juga serta bagi atas setiap secara lain lainnya terhadap melalui antara sesuai
ketentuan peraturan perundang undangan data pribadi pemrosesan pengendali subjek
""".split())
# "data", "pribadi", "pemrosesan", "pengendali", "subjek" appear in almost every article of this
# regulation, so they carry no signal for ranking within it.

_SUFFIXES = ("nya", "kan", "an", "i")
_PREFIXES = ("mem", "men", "meng", "me", "pem", "pen", "peng", "pe", "di", "ber", "ter", "ke")


def stem(word: str) -> str:
    """Very light Indonesian affix stripping; deliberately conservative to avoid collisions."""
    for s in _SUFFIXES:
        if word.endswith(s) and len(word) - len(s) >= 5:
            word = word[: -len(s)]
            break
    for p in sorted(_PREFIXES, key=len, reverse=True):
        if word.startswith(p) and len(word) - len(p) >= 5:
            return word[len(p):]
    return word


def tokenize(text: str, use_stem: bool = True) -> list[str]:
    toks = [t for t in re.findall(r"[a-z]+", text.lower()) if len(t) > 2 and t not in STOPWORDS]
    return [stem(t) for t in toks] if use_stem else toks


@dataclass
class Hit:
    article: Article
    score: float


class BM25Index:
    def __init__(self, articles: dict[int, Article], *, use_stem: bool = True,
                 with_explanation: bool = True, k1: float = 1.5, b: float = 0.75):
        self.articles = articles
        self.use_stem, self.k1, self.b = use_stem, k1, b
        self.docs: dict[int, Counter] = {}
        for n, a in articles.items():
            text = f"{a.heading} {a.text}"
            if with_explanation and a.explanation.lower() != "cukup jelas.":
                text += " " + a.explanation
            self.docs[n] = Counter(tokenize(text, use_stem))
        self.lens = {n: sum(c.values()) for n, c in self.docs.items()}
        self.avg = sum(self.lens.values()) / len(self.lens)
        df = Counter(t for c in self.docs.values() for t in c)
        N = len(self.docs)
        self.idf = {t: math.log(1 + (N - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query: str, k: int = 8) -> list[Hit]:
        q = tokenize(query, self.use_stem)
        scores = {}
        for n, tf in self.docs.items():
            s = 0.0
            for t in q:
                f = tf.get(t, 0)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.lens[n] / self.avg))
            if s:
                scores[n] = s
        top = sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:k]
        return [Hit(self.articles[n], s) for n, s in top]
