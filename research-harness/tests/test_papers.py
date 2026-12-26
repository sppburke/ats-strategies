"""Chronology and citation checks against a disposable local library."""
from contextlib import closing, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import build_pre2024_papers_db as builder
import query_papers_ro as papers


def stage_synthetic_papers(root: Path, inputs: Path):
    rag = root / "rag"
    rag.mkdir(parents=True)
    with closing(sqlite3.connect(rag / "academic.db")) as db, (root / "catalog.jsonl").open("w") as catalog:
        db.executescript("""
            CREATE TABLE documents(id INTEGER PRIMARY KEY, title, category, path, content_sha256);
            CREATE TABLE chunks(id INTEGER PRIMARY KEY, doc_id, page_start, page_end, heading, text, chunk_idx);
            CREATE VIRTUAL TABLE chunks_fts USING fts5(text);
        """)

        def add(i, *, year=2021, stamp=None, category="markets", pages="sample text", extra=None, **metadata):
            stem = f"{stamp or year}_study_{i}"
            path = rag / (stem + ".txt")
            if pages is not None:
                path.write_text(pages)
            catalog.write(json.dumps(dict(file=stem + ".pdf", year=str(year),
                                          rag_text=str(path.relative_to(root)), **metadata)) + "\n")
            title = "Futures Slippage Study" if i == 1 else f"Study {i}"
            db.execute("INSERT INTO documents VALUES (?,?,?,?,?)", (i, title, category, str(path), "a" * 64))
            body = {1: "futures slippage adverse selection", 2: "laterstudy"}.get(i, "chronologytrap")
            for index, chunk in ((3, body), (91, extra)):
                if chunk:
                    db.execute("INSERT INTO chunks VALUES (?,?,?,?,?,?,?)", (100*i+index, i, 1, 2, "", chunk, index))
                    db.execute("INSERT INTO chunks_fts(rowid,text) VALUES (?,?)", (100*i+index, chunk))

        add(1, pages="Revision: 12/31/21", doi="10.48550/arXiv.2101.01234")
        add(2, year=2023)
        add(3, pages="Page one\f" + "x"*4100 + "\fThird page, revised in 2025")
        add(4, extra="Appended bibliography (2024)")
        add(5, category="repo-notes")
        add(6, stamp=2018)
        add(7, year=2024)
        add(8, pages=None)
        add(9, pages="Revised: undated")
        add(10, url="https://arxiv.org/abs/2401.01234")
        add(11, extra="Online edition submitted 2025")
        add(12, extra="References: https://arxiv.org/abs/2507.12345")
        add(13, pages="Published 2020\fRevised 20240213")
        add(14, pages="Publication 2019. Revision date unknown")
        add(15, extra="See https://arxiv.org/pdf/2402.09123.pdf")
        add(16, arxiv_id="2401.01234")
        add(17, revision_date="12/31/24")
        add(18, extra="Revised version")
        add(19, url="https://doi.org/10.48550%2FarXiv.2401%2E01234")
        add(20, url="https://arxiv.org/pdf/2101.01234v2.pdf")
        for i, (field, marker) in enumerate((
            ("id", "arXiv:2401.01234"),
            ("doi", "doi:10.48550/arXiv.2401.01234"),
            ("notes", "Revision: 12/31/24"),
            ("version", "Revised version (undated)"),
        ), 20):
            add(3*i, **{field: marker})
            add(3*i+1, pages=f"Published 2021\fAppendix\f{marker}")
            add(3*i+2, extra=marker)
        db.commit()
    return builder.build_snapshots(root, inputs)


class PapersTests(unittest.TestCase):
    def test_identifier_and_revision_years(self):
        for marker, year in (
            ("arXiv:2101.01234v1", 2021),
            ("10.2139/ssrn.3211624", 0),
            ("10.2099/journal.2019", 2019),
            ("Revised version (December 31, 2021)", 2021),
            ("Revision: 1/1/22", 2022),
            ("doi:10.48550/arXiv.2312.01234", 2023),
            ("Revised in 2021, revision dated 12/31/24", 2024),
            ("Revised in 2021, revision date pending", 9999),
        ):
            with self.subTest(marker=marker):
                self.assertEqual(builder._latest_year(marker), year)

    def test_rebuild_uses_all_pages_and_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = stage_synthetic_papers(Path(tmp) / "library", Path(tmp) / "inputs")
            for n, path in enumerate(paths, 1):
                self.assertEqual(path.name, f"academic_pre{2020 + 2*n}.db")
                self.assertEqual(path.stat().st_mode & 0o222, 0)
                checksum = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(path.with_suffix(".db.sha256").read_text(), f"{checksum}  {path.name}\n")
                self.assertEqual(papers.db_stats(path)["documents"], n)
                self.assertEqual(papers.db_stats(path)["chunks"], n)
                self.assertEqual(len(papers.search_db(path, "laterstudy")), n-1)
                self.assertEqual(papers.search_db(path, "chronologytrap"), [])
                self.assertNotIn(b"chronologytrap", path.read_bytes())
                for cmd in ("research-brief", "query"):
                    args = ["--db", str(path), cmd, "--query", "futures slippage"]
                    with redirect_stdout(io.StringIO()) as output:
                        papers.main(args)
                    self.assertIn("sha256=" + "a"*64, output.getvalue())
                    self.assertIn("chunk_index=3", output.getvalue())
                    with redirect_stdout(io.StringIO()) as output:
                        papers.main(args + ["--json"])
                    hit, = json.loads(output.getvalue())["hits"]
                    self.assertEqual((hit["sha256"], hit["chunk_index"]), ("a"*64, 3))

    def test_minimal_schema_and_alternate_citations(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "academic.db"
            with closing(sqlite3.connect(path)) as db:
                db.executescript("""
                    CREATE TABLE documents(id, title, category, path);
                    CREATE TABLE chunks(id, doc_id, page_start, page_end, heading, text);
                    CREATE VIRTUAL TABLE chunks_fts USING fts5(text);
                    INSERT INTO documents VALUES (1,'Title','topic','file');
                    INSERT INTO chunks VALUES (1,1,2,3,NULL,'paper');
                    INSERT INTO chunks_fts VALUES ('paper');
                """)
                original, = papers.search_db(path, "paper")
                self.assertNotIn("sha256", original)
                self.assertNotIn("chunk_index", original)
                db.executescript("""
                    ALTER TABLE documents ADD COLUMN content_sha256 DEFAULT 'hash';
                    ALTER TABLE chunks ADD COLUMN content_sha256 DEFAULT 'chunk-hash';
                    ALTER TABLE chunks ADD COLUMN chunk_idx DEFAULT 0;
                """)
                self.assertEqual(papers.search_db(path, "paper"), [dict(original, sha256="hash", chunk_index=0)])
