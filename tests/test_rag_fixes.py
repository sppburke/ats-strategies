"""Retrieval: regressions from the second review, and the model cache / embedding reuse."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import time

import numpy as np
import pytest

from ats.paths import Layout
from ats.rag import build as build_module
from ats.rag.build import build_index, load_model, model_cache_dir
from ats.rag.check import check_index
from ats.rag.chunk import MAX_CHARS, chunk_csv, chunk_lines, chunk_markdown
from ats.rag.evaluate import _norm, check_questions
from ats.rag.search import KEYWORD_ONLY_NOTE, Retriever, interleave
from ats.rag.textio import decode_text


def _page(title: str, slug: str, body: str) -> str:
    return f"---\ntitle: {json.dumps(title)}\ndate: 2022-02-02\nslug: {slug}\nsection: Newsletter\n---\n\n# {title}\n\n{body}\n"


def _archive(root) -> Layout:
    layout = Layout(root)
    for slug, title, body in (("essay", "Volatility essay", "Volatility regimes change. " * 30),
                              ("turtle", "Turtle soup", "The turtle soup pattern fades false breakouts."),
                              ("orb", "Opening range", "An opening range breakout on NQ with a 40 tick stop.")):
        folder = layout.content / "newsletter" / f"2022-02-02-{slug}"
        folder.mkdir(parents=True)
        (folder / "index.md").write_text(_page(title, slug, body))
    return layout


class FakeEmbedder:
    """Deterministic vectors from the text's digest; counts what it was asked to embed."""

    def __init__(self):
        self.calls = 0

    def embed(self, texts, batch_size=64):
        for text in texts:
            self.calls += 1
            seed = int.from_bytes(hashlib.sha256(text.encode()).digest()[:4], "little")
            yield np.random.default_rng(seed).standard_normal(16).astype(np.float32)


# --------------------------------------------------------------------------- decoding
def test_text_without_a_byte_order_mark_is_never_read_as_utf16():
    assert decode_text(b"caf\xe9") == "café"                       # cp1252, an even number of bytes
    assert decode_text("café\r\n".encode("utf-16")) == "café\r\n"  # UTF-16 announces itself
    assert decode_text("﻿café".encode("utf-8")) == "café"     # a UTF-8 mark is dropped
    assert decode_text(b"\x81ok") == "�ok"                     # a byte cp1252 leaves undefined


# --------------------------------------------------------------------------- chunk limits
def test_a_header_only_sheet_is_indexed_whole():
    header = "H" * 4996 + "TAIL"
    chunks, left = chunk_csv(header + "\n")
    assert "".join(c.text for c in chunks) == header and left == 0
    assert all(len(c.text) <= 2600 for c in chunks)


def test_the_chunk_cap_holds_for_an_enormous_row():
    chunks, left = chunk_csv("h\n" + "x" * 1_000_000 + "\nlast", max_chunks=1)
    assert len(chunks) == 1 and left == 2                             # the cut row counts as left out
    chunks, left = chunk_csv("h\n" + "x" * 10_000 + "\nlast")
    assert left == 0 and all(len(c.text) <= 2600 for c in chunks)
    assert "".join(c.text.split("\n", 1)[1] for c in chunks[:-1]) == "x" * 10_000 and chunks[-1].text == "h\nlast"


def test_markdown_chunks_never_exceed_the_limit():
    for body in ("| " + "H" * 5000 + " |\n|---|\n| data |",                     # a header too long to repeat
                 "x" * 1800 + "\n\n" + "y" * 100,                               # merging a small tail
                 "| h |\n|---|\n" + "\n".join(f"| row {n} " + "z" * 300 + " |" for n in range(40))):
        chunks = chunk_markdown(body)
        assert chunks and all(len(c.text) <= MAX_CHARS for c in chunks), [len(c.text) for c in chunks]
    words = "".join(c.text for c in chunk_markdown("| " + "H" * 5000 + " |\n|---|\n| data |"))
    assert words.count("H") == 5000 and "data" in words


def test_long_code_is_cut_exactly():
    line = 'var s = "First.   Second.   Third"; // ' + "x" * 4000
    chunks = chunk_markdown("```csharp\n" + line + "\n```")
    assert all(len(c.text) <= MAX_CHARS for c in chunks)
    assert line in "".join(c.text for c in chunks).replace("```csharp\n", "").replace("\n```", "")
    assert chunks[0].text.startswith('```csharp\nvar s = "First.   Second.   Third"')    # spacing kept


def test_impossible_window_sizes_are_refused():
    with pytest.raises(ValueError):
        chunk_lines("one\ntwo", lines_per_chunk=0)
    with pytest.raises(ValueError):
        chunk_csv("a\nb", max_chunks=0)


# --------------------------------------------------------------------------- search
def test_a_limit_of_zero_returns_nothing(tmp_path):
    layout = _archive(tmp_path)
    build_index(layout, embed=False, log=lambda _m: None)
    retriever = Retriever(layout)
    try:
        assert retriever.search("turtle soup", k=1, mode="bm25")
        assert retriever.search("turtle soup", k=0, mode="bm25") == []
        assert retriever.bm25("turtle", 0) == [] and interleave([[1, 2]], 0) == []
    finally:
        retriever.close()


def test_a_query_gets_its_own_vector_even_when_another_replaces_the_cache(tmp_path, monkeypatch):
    layout = _archive(tmp_path)
    monkeypatch.setattr(build_module, "load_embedder", lambda model, cache_dir=None: FakeEmbedder())
    build_index(layout, model="fake/model", log=lambda _m: None)

    class Racing(Retriever):
        def __setattr__(self, name, value):
            super().__setattr__(name, value)
            if name == "_query_vector" and value and value[0] == "A":
                # another thread stores its own query right after this one
                super().__setattr__(name, ("B", np.zeros(16, dtype=np.float32)))

    retriever = Racing(layout)
    try:
        vector = retriever._embed_query("A")
        assert np.linalg.norm(vector) == pytest.approx(1.0)              # not B's zero vector
    finally:
        retriever.close()


def test_a_rewrite_that_keeps_size_and_mtime_is_still_noticed(tmp_path):
    layout = _archive(tmp_path)
    build_index(layout, embed=False, log=lambda _m: None)
    retriever = Retriever(layout)
    try:
        hit = retriever.search("turtle soup", k=1, mode="bm25")[0]
        assert hit.stale is False
        target = layout.root / hit.path
        info = target.stat()
        time.sleep(0.05)
        target.write_text(target.read_text().replace("turtle", "TURTLE"))
        os.utime(target, ns=(info.st_atime_ns, info.st_mtime_ns))
        assert target.stat().st_size == info.st_size and target.stat().st_mtime_ns == info.st_mtime_ns
        assert retriever.search("turtle soup", k=1, mode="bm25")[0].stale is True
    finally:
        retriever.close()


# --------------------------------------------------------------------------- the index check
def test_changed_passages_are_noticed_when_the_count_stays_the_same(mini):
    from ats.render import render_all

    render_all(mini)
    build_index(mini, embed=False, log=lambda _m: None)
    assert check_index(mini)["problems"] == []
    ocr = next((mini.data / "ocr").glob("*.txt"))
    ocr.write_text("Total net profit 99,999 Profit factor 3.10 Max drawdown 1,000")   # same files, new image text
    report = check_index(mini)
    assert any(p.endswith("strategy-descriptions/2021-03-01-automated-trading-strategy-7/index.md")
               for p in report["rechunked"])
    assert report["changed"] == [] and any("split into passages differently" in p for p in report["problems"])


def test_a_file_that_no_longer_yields_passages_is_not_called_gone(tmp_path, monkeypatch):
    layout = _archive(tmp_path)
    build_index(layout, embed=False, log=lambda _m: None)
    from ats.rag import check as check_module

    original = check_module.Corpus

    def without_turtle(lay):
        return (doc for doc in original(lay) if "turtle" not in doc.path)

    monkeypatch.setattr(check_module, "Corpus", without_turtle)
    report = check_index(layout)
    assert report["gone"] == [] and report["no_passages"] == ["content/newsletter/2022-02-02-turtle/index.md"]


# --------------------------------------------------------------------------- evaluation
def test_phrases_in_any_script_are_compared_and_empty_ones_refused(tmp_path):
    assert _norm("策略 Doré’s") == "策略 doré s" and _norm("!!!") == ""
    target = tmp_path / "content" / "a.md"
    target.parent.mkdir(parents=True)
    target.write_text("An English page.")
    questions = [{"id": "q1", "question": "?", "expect": [{"path": "content/a.md", "contains": "策略"}]},
                 {"id": "q2", "question": "?", "expect": [{"path": "content/a.md", "contains": "…!"}]}]
    problems = check_questions(Layout(tmp_path), questions)
    assert any(p.startswith("q1: phrase not found") for p in problems)
    assert any(p.startswith("q2: phrase has no letters or digits") for p in problems)


# --------------------------------------------------------------------------- models and vectors
def test_models_are_kept_in_the_repository_cache_unless_told_otherwise(tmp_path, monkeypatch):
    monkeypatch.delenv("FASTEMBED_CACHE_PATH", raising=False)
    assert model_cache_dir(Layout(tmp_path)) == tmp_path / ".cache" / "models"
    monkeypatch.setenv("FASTEMBED_CACHE_PATH", str(tmp_path / "elsewhere"))
    assert model_cache_dir(Layout(tmp_path)) == tmp_path / "elsewhere"


def test_a_model_is_loaded_from_the_cache_first_and_fetched_only_when_missing(tmp_path):
    calls = []

    class Model:
        def __init__(self, model_name, cache_dir=None, local_files_only=False, **kw):
            calls.append(local_files_only)
            if local_files_only and not cached:
                raise ValueError("Could not load model from any source.")

    cached = True
    load_model(Model, "m", tmp_path / "cache")
    assert calls == [True] and (tmp_path / "cache").is_dir()
    calls.clear()
    cached = False
    load_model(Model, "m", tmp_path / "cache")
    assert calls == [True, False]


def test_unchanged_passages_keep_their_vectors_on_rebuild(tmp_path, monkeypatch):
    layout = _archive(tmp_path)
    fake = FakeEmbedder()
    monkeypatch.setattr(build_module, "load_embedder", lambda model, cache_dir=None: fake)
    first = build_index(layout, model="fake/model", log=lambda _m: None)
    assert first["embeddings_computed"] == first["chunks"] and first["embeddings_reused"] == 0

    again = build_index(layout, model="fake/model", log=lambda _m: None)
    assert again["embeddings_reused"] == again["chunks"] and again["embeddings_computed"] == 0

    page = layout.content / "newsletter" / "2022-02-02-orb" / "index.md"
    page.write_text(page.read_text().replace("40 tick", "60 tick"))
    edited = build_index(layout, model="fake/model", log=lambda _m: None)
    assert edited["embeddings_computed"] == 1 and edited["embeddings_reused"] == edited["chunks"] - 1

    other = build_index(layout, model="fake/other-model", log=lambda _m: None)
    assert other["embeddings_reused"] == 0                          # another model: nothing is reused

    # the vectors written are those a fresh build computes
    fresh_root = tmp_path / "fresh"
    fresh = _archive(fresh_root)
    (fresh.content / "newsletter" / "2022-02-02-orb" / "index.md").write_text(page.read_text())
    build_index(fresh, model="fake/model", log=lambda _m: None)
    build_index(layout, model="fake/model", log=lambda _m: None)
    def vectors(lay):
        import sqlite3

        con = sqlite3.connect(lay.rag_index / "ats.db")
        try:
            return sorted(bytes(v) for (v,) in con.execute("SELECT vec FROM vectors"))
        finally:
            con.close()
    assert vectors(layout) == vectors(fresh)


def test_search_falls_back_to_keywords_when_the_model_cannot_be_loaded(tmp_path, monkeypatch):
    layout = _archive(tmp_path)
    monkeypatch.setattr(build_module, "load_embedder", lambda model, cache_dir=None: FakeEmbedder())
    build_index(layout, model="fake/model", log=lambda _m: None)

    def offline(model, cache_dir=None):
        raise ValueError("Could not load model fake/model from any source.")

    monkeypatch.setattr(build_module, "load_embedder", offline)
    retriever = Retriever(layout)
    try:
        hits = retriever.search("turtle soup pattern", k=3)
        assert hits and hits[0].slug == "turtle"
        assert retriever.notes and retriever.notes[0].startswith(KEYWORD_ONLY_NOTE.split("{")[0])
    finally:
        retriever.close()


def test_the_overview_tool_copes_with_an_empty_manifest(tmp_path):
    from ats.rag.mcp_server import build_server

    layout = Layout(tmp_path)
    layout.manifests.mkdir(parents=True)
    (layout.manifests / "posts.json").write_text("[]")
    result = asyncio.run(build_server(layout).call_tool("archive_overview", {}))
    text = "\n".join(getattr(block, "text", "") for block in result.content)
    assert text.startswith("0 posts and pages.") and "Index: not built" in text


def test_code_cut_inside_a_run_of_spaces_keeps_every_space():
    line = 'var s = "' + "X" * 1880 + " " * 20 + "Y" * 100 + '";'
    chunks = chunk_markdown("```text\n" + line + "\n```")
    assert "".join(c.text for c in chunks).replace("```text\n", "").replace("\n```", "") == line
    indented = "```cs\n" + "\n".join("    statement(" + str(n) + ");" + " " * 40 for n in range(120)) + "\n```"
    for chunk in chunk_markdown(indented):
        body = chunk.text.removeprefix("```cs\n")
        assert body.startswith("    ") or body.startswith("```"), body[:20]


def test_a_quoted_cell_with_a_line_break_stays_one_record():
    from ats.rag.chunk import csv_records

    text = '"Entry\nsignal",Result\nabove VWAP,win\n"multi\n\nline",loss\n'
    assert [(a, b) for a, b, _ in csv_records(text)] == [(1, 2), (3, 3), (4, 6)]
    chunks, left = chunk_csv(text, rows_per_chunk=1)
    assert left == 0 and all(c.text.startswith('"Entry\nsignal",Result\n') for c in chunks)
    assert [(c.start_line, c.end_line) for c in chunks] == [(1, 3), (4, 6)]
    assert csv_records("a,b\n\x00,c\n") == [(1, 1, "a,b"), (2, 2, "\x00,c")]    # unreadable: line by line


def test_dense_mode_without_its_model_still_returns_keyword_results(tmp_path, monkeypatch):
    layout = _archive(tmp_path)
    monkeypatch.setattr(build_module, "load_embedder", lambda model, cache_dir=None: FakeEmbedder())
    build_index(layout, model="fake/model", log=lambda _m: None)

    def offline(model, cache_dir=None):
        raise ValueError("Could not load model")

    monkeypatch.setattr(build_module, "load_embedder", offline)
    retriever = Retriever(layout)
    try:
        hits = retriever.search("turtle soup", k=2, mode="dense")
        assert hits and hits[0].slug == "turtle" and retriever.notes
    finally:
        retriever.close()
