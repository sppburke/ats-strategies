#!/usr/bin/env python3
"""Build pass-specific paper indexes from the local catalog, page text and searchable chunks."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
from contextlib import ExitStack, closing
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote

from query_papers_ro import citation_columns, connect_ro

CUTOFFS = (2021, 2023)
YEAR = re.compile(r"(?<!\d)((?:19|20)\d{2})(?:[01]\d[0-3]\d)?(?!\d)")
DOI_PREFIX = re.compile(r"(?<!\d)10\.\d{4,5}/")
ARXIV = re.compile(r"(?<!\d)(\d{2})(?:0[1-9]|1[0-2])\.\d{4,5}(?!\d)")
SHORT_DATE = re.compile(r"(?<!\d)\d{1,2}[-./]\d{1,2}[-./](\d{2})(?!\d)")
REVISION = re.compile(
    r"\b(?:revised|revision)\b(?:\s+(?:version|edition|draft))?(?:\s+dated?)?"
    r"|(?<=\d{4})v(?:[2-9]|\d{2,})\b", re.I,
)
REVISION_DATE = re.compile(
    r"[\s(:,\[\-]*(?:(?:in|on|as of)\s+)?"
    r"(?:(?:\d{1,2}|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*)[.,/\s-]+){0,2}"
    + YEAR.pattern, re.I,
)
UNDATED = re.compile(
    r"\b(?:version|edition|submitted|submission|published|publication|updated|attachment)"
    r"(?:\s+date)?\s*[:,-]?\s*[(\[]?\s*"
    r"(?:unknown|undated|forthcoming|n\.?d\.?\b|\?+)", re.I,
)


def _latest_year(text: str) -> int:
    # Normalize arXiv YYMM before removing DOI registrant prefixes (e.g. 10.2139/ssrn).
    text = DOI_PREFIX.sub("", ARXIV.sub(r"20\1", unquote(text)))
    text = SHORT_DATE.sub(r"20\1", text)
    if UNDATED.search(text) or any(not REVISION_DATE.match(text, m.end()) for m in REVISION.finditer(text)):
        return 9999
    return max(map(int, YEAR.findall(text)), default=0)


def _catalog(root: Path) -> dict[Path, int]:
    years = {}
    with (root / "catalog.jsonl").open() as stream:
        for line in stream:
            item = json.loads(line)
            if not item.get("rag_text"):
                continue
            path = (root / item["rag_text"]).resolve()
            year = str(item.get("year", ""))
            filename = Path(item.get("file") or path).name
            stamp = YEAR.match(filename)
            extracted = YEAR.match(path.name)
            if (path in years or not path.is_relative_to(root) or not stamp or stamp[1] != year
                    or (extracted and extracted[1] != year)
                    or "repo-notes" in " ".join(str(item.get(k, "")) for k in
                                                ("topic", "doc_type", "file", "rag_text")).lower()):
                years[path] = 9999
            else:
                years[path] = max(_latest_year(f"{key.replace('_', ' ')}: {value}")
                                  for key, value in item.items() if key not in ("sha256", "pages", "bytes"))
    return years


def _new_db(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE documents(id INTEGER PRIMARY KEY, title TEXT, category TEXT, path TEXT, sha256 TEXT);
        CREATE TABLE chunks(id INTEGER PRIMARY KEY, doc_id INTEGER, page_start INTEGER, page_end INTEGER,
                            heading TEXT, text TEXT, chunk_index INTEGER);
        CREATE VIRTUAL TABLE chunks_fts USING fts5(text, content='chunks', content_rowid='id', tokenize='porter');
    """)
    return db


def build_snapshots(library_root: Path, output_dir: Path) -> list[Path]:
    root = library_root.resolve()
    years = _catalog(root)
    output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output_dir) as tmp:
        paths = {y: Path(tmp) / f"academic_pre{y + 1}.db" for y in CUTOFFS}
        with ExitStack() as stack:
            src = stack.enter_context(closing(connect_ro(root / "rag/academic.db")))
            outputs = {y: stack.enter_context(closing(_new_db(p))) for y, p in paths.items()}
            checksum, index = citation_columns(src)
            docs = src.execute(f"SELECT id, title, category, path, {checksum} FROM documents d ORDER BY id")
            for doc in docs:
                doc_id, title, category, raw, _ = doc
                path = (root / raw).resolve()
                year = years.get(path, 9999)
                if year > max(CUTOFFS) or "repo-notes" in f"{category} {raw}".lower() or not path.is_file():
                    continue
                try:
                    pages = path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    continue
                year = max(year, _latest_year(pages), _latest_year(f"{title} {category} {path.name}"))
                if year > max(CUTOFFS) or not pages.strip():
                    continue
                # A chunk can include an attachment absent from the extracted page file.
                chunks = src.execute(f"""SELECT id, doc_id, page_start, page_end, heading, text, {index}
                                          FROM chunks c WHERE doc_id = ? ORDER BY id""", (doc_id,)).fetchall()
                if not chunks or any(not c[5] for c in chunks):
                    continue
                year = max(year, max(_latest_year(f"{c[4]} {c[5]}") for c in chunks))
                for cutoff, db in outputs.items():
                    if year <= cutoff:
                        db.execute("INSERT INTO documents VALUES (?,?,?,?,?)", doc)
                        db.executemany("INSERT INTO chunks VALUES (?,?,?,?,?,?,?)", chunks)
            for db in outputs.values():
                db.execute("INSERT INTO chunks_fts(chunks_fts) VALUES ('rebuild')")
                db.commit()
        results = []
        for path in paths.values():
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            sidecar = path.with_suffix(".db.sha256")
            sidecar.write_text(f"{digest}  {path.name}\n")
            for artifact in (path, sidecar):
                artifact.chmod(0o444)
                artifact.replace(output_dir / artifact.name)
            results.append(output_dir / path.name)
        return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library-root", type=Path, default=Path("/home/sean/git/academic-papers"))
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    if args.output_dir is None:
        if not os.environ.get("HARNESS_STATE"):
            parser.error("set HARNESS_STATE or pass --output-dir")
        args.output_dir = Path(os.environ["HARNESS_STATE"]) / "inputs"
    for path in build_snapshots(args.library_root, args.output_dir):
        print(path)


if __name__ == "__main__":
    main()
