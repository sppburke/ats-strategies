"""Does ``rag/index/ats.db`` still describe the files in this repository? (part of ``ats verify``)

The index stores a line range for every passage. Those ranges are only right for the exact files
that were indexed, so this compares the index with the tree as it is now:

* every file the index covers is still there with the same content, and nothing indexable is new;
* splitting the files again gives the same passages (headings, text and line ranges), so a change
  of the chunker or of the text read from images is noticed even when the files are unchanged;
* every stored range lies inside its file.
"""

from __future__ import annotations

import hashlib
import json

from ..paths import Layout
from .build import Corpus
from .search import IndexMissing, Retriever
from .textio import decode_text, split_lines

SHOWN = 20


def _passages_digest(title: str, kind: str, chunks) -> str:
    """One fingerprint for a document's passages, in order: (heading, text, first line, last line)."""
    digest = hashlib.sha256(json.dumps([title, kind]).encode("utf-8"))
    for heading, text, start, end in chunks:
        digest.update(json.dumps([heading, text, start, end], ensure_ascii=False).encode("utf-8"))
    return digest.hexdigest()


def check_index(layout: Layout) -> dict:
    try:
        retriever = Retriever(layout)
    except IndexMissing as exc:
        return {"built": False, "problems": [str(exc)]}
    try:
        meta = retriever.stats()
        indexed = retriever.indexed_files()
        stored: dict[str, dict] = {}
        for row in retriever.con.execute("SELECT id, path, title, kind FROM docs"):
            chunks = retriever.con.execute(
                "SELECT heading, text, start_line, end_line FROM chunks WHERE doc_id = ? ORDER BY ord",
                (row["id"],)).fetchall()
            stored[row["path"]] = {
                "digest": _passages_digest(row["title"], row["kind"], [tuple(c) for c in chunks]),
                "first": min((c["start_line"] for c in chunks), default=1),
                "last": max((c["end_line"] for c in chunks), default=0),
                "reversed": any(c["start_line"] > c["end_line"] for c in chunks),
            }
    finally:
        retriever.close()

    current: dict[str, str] = {}
    passages: dict[str, str] = {}
    for doc in Corpus(layout):
        passages[doc.path] = _passages_digest(
            doc.title, doc.kind, [(c.heading, c.text, c.start_line, c.end_line) for c in doc.chunks])
        for path in (doc.path, *doc.also_at):
            current[path] = doc.sha256

    gone: list[str] = []
    changed: list[str] = []
    no_passages: list[str] = []     # still there, unchanged, but no longer split into any passage
    for path, sha in sorted(indexed.items()):
        target = layout.root / path
        if not target.is_file():
            gone.append(path)
        elif path in current:
            if current[path] != sha:
                changed.append(path)
        elif hashlib.sha256(target.read_bytes()).hexdigest() != sha:
            changed.append(path)
        else:
            no_passages.append(path)
    not_indexed = sorted(p for p in current if p not in indexed)
    rechunked = sorted(p for p, digest in passages.items()
                       if p in stored and stored[p]["digest"] != digest and p not in changed)
    out_of_range = []
    for path, info in sorted(stored.items()):
        target = layout.root / path
        if not target.is_file():
            continue
        lines = len(split_lines(decode_text(target.read_bytes())))
        if info["reversed"] or info["first"] < 1 or info["last"] > lines:
            out_of_range.append(path)

    problems = []
    for label, paths in (("indexed files have changed", changed), ("files are not in the index", not_indexed),
                         ("indexed files no longer exist", gone),
                         ("indexed files no longer yield any passage", no_passages),
                         ("files would be split into passages differently now", rechunked),
                         ("files have passages cited outside the file", out_of_range)):
        if paths:
            problems.append(f"{len(paths)} {label} (e.g. {paths[0]}); run `ats index`")
    return {
        "built": True,
        "docs": meta.get("docs"),
        "chunks": meta.get("chunks"),
        "embedding_model": meta.get("embedding_model") or None,
        "files_covered": len(indexed),
        "changed": changed[:SHOWN],
        "not_indexed": not_indexed[:SHOWN],
        "gone": gone[:SHOWN],
        "no_passages": no_passages[:SHOWN],
        "rechunked": rechunked[:SHOWN],
        "citations_out_of_range": out_of_range[:SHOWN],
        "problems": problems,
    }
