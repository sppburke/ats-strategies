"""Measure retrieval quality against a fixed question set (``rag/eval/questions.jsonl``).

One JSON object per line::

    {"id": "s83c-stop", "question": "...", "expect": [{"path": "content/.../index.md", "contains": "..."}]}

``path`` names a file that answers the question (several entries = any of them will do).
``contains`` is optional: a phrase copied from the answering passage. With it the question is also
scored at passage level, i.e. the retrieved chunk itself (or its direct neighbours) must hold the
phrase, not merely come from the right file.

Reported per search mode: recall@1/3/5/10 and MRR@10, at document and at passage level.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from ..paths import Layout
from .search import Retriever

MODES = ("bm25", "dense", "hybrid", "hybrid+rerank")
CUTOFFS = (1, 3, 5, 10)


def default_question_file(layout: Layout) -> Path:
    return layout.root / "rag" / "eval" / "questions.jsonl"


def _norm(text: str) -> str:
    """Letters and digits of any script, case-folded, with every other run of characters as one space."""
    return re.sub(r"[\W_]+", " ", text.casefold()).strip()


def load_questions(path: Path) -> list[dict]:
    questions = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        item = json.loads(line)
        if not item.get("question") or not item.get("expect"):
            raise ValueError(f"{path}:{number}: every question needs 'question' and 'expect'")
        questions.append(item)
    return questions


def check_questions(layout: Layout, questions: list[dict]) -> list[str]:
    """Problems with the question set itself: expected files that are missing, phrases not in them."""
    problems = []
    for item in questions:
        for want in item["expect"]:
            target = layout.root / want["path"]
            if not target.is_file():
                problems.append(f"{item.get('id')}: expected file does not exist: {want['path']}")
            elif want.get("contains") and not _norm(want["contains"]):
                problems.append(f"{item.get('id')}: phrase has no letters or digits to look for: {want['contains'][:60]!r}")
            elif want.get("contains") and _norm(want["contains"]) not in _norm(target.read_text(encoding="utf-8", errors="replace")):
                problems.append(f"{item.get('id')}: phrase not found in {want['path']}: {want['contains'][:60]!r}")
    return problems


def _first_ranks(retriever: Retriever, item: dict, hits) -> tuple[int | None, int | None]:
    """(rank of the first hit from an expected file, rank of the first hit holding an expected phrase)."""
    doc_rank = passage_rank = None
    phrases_wanted = any(w.get("contains") for w in item["expect"])
    for rank, hit in enumerate(hits, 1):
        places = {hit.path, *hit.also_at}
        wants = [w for w in item["expect"] if w["path"] in places]
        if not wants:
            continue
        if doc_rank is None:
            doc_rank = rank
        if passage_rank is None and phrases_wanted:
            context = None
            for want in wants:
                phrase = want.get("contains")
                if not phrase:
                    continue
                if context is None:
                    context = _norm(retriever.neighbours(hit, before=1, after=1))
                wanted = _norm(phrase)
                if wanted and wanted in context:
                    passage_rank = rank
                    break
        if doc_rank is not None and (passage_rank is not None or not phrases_wanted):
            break
    return doc_rank, passage_rank


def _summarise(ranks: list[int | None]) -> dict:
    total = len(ranks) or 1
    out = {f"recall@{k}": round(sum(1 for r in ranks if r is not None and r <= k) / total, 3) for k in CUTOFFS}
    out["mrr@10"] = round(sum(1.0 / r for r in ranks if r is not None and r <= 10) / total, 3)
    return out


def evaluate(layout: Layout, *, question_file: Path | None = None, modes: tuple[str, ...] = MODES,
             k: int = 10, log=print) -> dict:
    path = question_file or default_question_file(layout)
    questions = load_questions(path)
    retriever = Retriever(layout)
    problems = check_questions(layout, questions)
    with_phrase = [q for q in questions if any(w.get("contains") for w in q["expect"])]
    report: dict = {"questions": len(questions), "with_passage_phrase": len(with_phrase), "k": k,
                    "question_set_problems": problems, "index": retriever.stats().get("embedding_model") or "keyword only",
                    "modes": {}, "misses": {}}
    try:
        for mode in modes:
            if mode != "bm25" and not retriever.has_vectors:
                continue
            base, rerank = (mode.split("+")[0], mode.endswith("+rerank"))
            started = time.time()
            doc_ranks: list[int | None] = []
            passage_ranks: list[int | None] = []
            misses = []
            for item in questions:
                hits = retriever.search(item["question"], k=k, mode=base, rerank=rerank)
                doc_rank, passage_rank = _first_ranks(retriever, item, hits)
                doc_ranks.append(doc_rank)
                if item in with_phrase:
                    passage_ranks.append(passage_rank)
                if doc_rank is None:
                    misses.append(item.get("id") or item["question"][:60])
            report["modes"][mode] = {"document": _summarise(doc_ranks), "passage": _summarise(passage_ranks),
                                     "seconds_per_query": round((time.time() - started) / max(1, len(questions)), 3)}
            report["misses"][mode] = misses
            log(f"{mode:14s} doc {report['modes'][mode]['document']}  passage {report['modes'][mode]['passage']}")
    finally:
        retriever.close()
    return report
