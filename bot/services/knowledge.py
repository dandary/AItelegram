from __future__ import annotations

import re
from dataclasses import dataclass

from rank_bm25 import BM25Okapi

from bot.config import KNOWLEDGE_PATH, TOP_K_CHUNKS

_STOPWORDS = frozenset(
    "и в на с по для что как где это не о от до из к у же ли бы а то все".split()
)


@dataclass
class Chunk:
    title: str
    text: str


class KnowledgeBase:
    def __init__(self) -> None:
        self._chunks: list[Chunk] = []
        self._bm25: BM25Okapi | None = None
        self._corpus: list[list[str]] = []

    @property
    def chunk_count(self) -> int:
        return len(self._chunks)

    def load(self) -> None:
        raw = KNOWLEDGE_PATH.read_text(encoding="utf-8")
        sections = re.split(r"\n(?=## )", raw.strip())
        self._chunks = []
        for section in sections:
            section = section.strip()
            if not section.startswith("## "):
                continue
            lines = section.split("\n", 1)
            title = lines[0].removeprefix("## ").strip()
            body = lines[1].strip() if len(lines) > 1 else ""
            if body:
                self._chunks.append(Chunk(title=title, text=body))

        self._corpus = [_tokenize_list(f"{c.title} {c.text}") for c in self._chunks]
        self._bm25 = BM25Okapi(self._corpus) if self._corpus else None

    def search(self, query: str, top_k: int = TOP_K_CHUNKS) -> list[Chunk]:
        if not self._chunks:
            self.load()
        if not self._bm25:
            return []

        tokens = _tokenize_list(query)
        if not tokens:
            return self._chunks[:top_k]

        scores = self._bm25.get_scores(tokens)
        ranked = sorted(
            zip(scores, self._chunks, strict=True),
            key=lambda x: x[0],
            reverse=True,
        )
        result = [chunk for score, chunk in ranked if score > 0][:top_k]
        return result if result else self._chunks[:top_k]


def _tokenize_list(text: str) -> list[str]:
    words = re.findall(r"[\wа-яё]+", text.lower(), flags=re.IGNORECASE)
    return [w for w in words if len(w) > 2 and w not in _STOPWORDS]


def format_context(chunks: list[Chunk]) -> str:
    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(f"### [{chunk.title}] (фрагмент {i})\n{chunk.text}")
    return "\n\n".join(parts)


def source_labels(chunks: list[Chunk]) -> str:
    titles = [c.title for c in chunks]
    return ", ".join(dict.fromkeys(titles))
