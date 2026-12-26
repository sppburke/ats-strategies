#!/usr/bin/env python3
"""Read-only, immutable SQLite FTS5 query tool for ~/git/academic-papers/rag/academic.db.

Works cleanly inside strictly read-only bubblewrap mounts without attempting WAL creation.
Supports `query` and `research-brief` workflows with full document citations.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

DEFAULT_DB = Path.home() / "git" / "academic-papers" / "rag" / "academic.db"
TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")
STOPWORDS = frozenset({
    "the", "and", "for", "with", "that", "this", "from", "into", "over", "under",
    "are", "was", "were", "can", "how", "what", "when", "where", "which", "using",
})


def _fts_queries(raw: str) -> list[str]:
    tokens = [t.lower() for t in TOKEN_RE.findall(raw) if len(t) >= 2 and t.lower() not in STOPWORDS]
    if not tokens:
        tokens = [t.lower() for t in TOKEN_RE.findall(raw) if t]
    if not tokens:
        raise ValueError("Query must contain at least one alphanumeric term")
    uniq = list(dict.fromkeys(tokens))[:8]
    exprs = [" AND ".join(f'"{t}"' for t in uniq)]
    if len(uniq) > 2:
        exprs.append(" AND ".join(f'"{t}"' for t in uniq[:3]))
    if len(uniq) > 1:
        exprs.append(" OR ".join(f'"{t}"' for t in uniq[:4]))
    return list(dict.fromkeys(exprs))


def connect_ro(db_path: Path) -> sqlite3.Connection:
    if not db_path.is_file():
        raise FileNotFoundError(f"Academic database not found: {db_path}")
    uri = db_path.resolve().as_uri() + "?mode=ro&immutable=1"
    conn = sqlite3.connect(uri, uri=True)
    conn.execute("PRAGMA temp_store = MEMORY")
    return conn


def citation_columns(conn: sqlite3.Connection) -> tuple[str, str]:
    def column(table, names):
        available = {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}
        return next((f"{table[0]}.{name}" for name in names if name in available), "NULL")

    return column("documents", ("sha256", "content_sha256")), column("chunks", ("chunk_idx", "chunk_index"))


def _citation(hit: dict) -> str:
    return "".join(f", {key}={hit[key]}" for key in ("sha256", "chunk_index") if key in hit)


def search_db(db_path: Path, query: str, *, category: str | None = None, top_k: int = 8) -> list[dict]:
    limit = max(1, int(top_k))
    conn = connect_ro(db_path)
    rows: list[tuple] = []
    seen: set[tuple[str, int]] = set()
    try:
        checksum, index = citation_columns(conn)
        for expr in _fts_queries(query):
            sql = f"""
                SELECT d.title, d.category, d.path, c.page_start, c.page_end, c.heading,
                       bm25(chunks_fts) AS rank, substr(c.text, 1, 420) AS snippet,
                       {checksum}, {index}
                FROM chunks_fts
                JOIN chunks c ON c.id = chunks_fts.rowid
                JOIN documents d ON d.id = c.doc_id
                WHERE chunks_fts MATCH ?
            """
            params: list[object] = [expr]
            if category:
                sql += " AND d.category = ?"
                params.append(category)
            sql += " ORDER BY rank LIMIT ?"
            params.append(limit)
            for r in conn.execute(sql, params).fetchall():
                key = (r[2], int(r[3]))
                if key not in seen:
                    seen.add(key)
                    rows.append(r)
                    if len(rows) >= limit:
                        break
            if len(rows) >= limit:
                break
    finally:
        conn.close()
    return [
        {
            "title": r[0],
            "category": r[1],
            "path": r[2],
            "page_start": int(r[3]),
            "page_end": int(r[4]),
            "heading": r[5] or "",
            "bm25": float(r[6]),
            "snippet": " ".join(str(r[7]).split()),
            **({"sha256": r[8]} if r[8] else {}),
            **({"chunk_index": int(r[9])} if r[9] is not None else {}),
        }
        for r in rows
    ]


def db_stats(db_path: Path) -> dict:
    conn = connect_ro(db_path)
    try:
        docs = int(conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0])
        chunks = int(conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0])
        cats = int(conn.execute("SELECT COUNT(DISTINCT category) FROM documents").fetchone()[0])
    finally:
        conn.close()
    return {"db": str(db_path), "documents": docs, "chunks": chunks, "categories": cats}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only FTS5 search over ~/git/academic-papers/rag/academic.db")
    parser.add_argument("--db", type=Path, default=Path(os.environ.get("ACADEMIC_PAPERS_DB", DEFAULT_DB)))
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name, default_k in (("query", 8), ("research-brief", 12)):
        p = sub.add_parser(name)
        p.add_argument("--query", required=True)
        p.add_argument("--category", default=None)
        p.add_argument("--top-k", type=int, default=default_k)
        p.add_argument("--json", action="store_true", dest="as_json")

    sub.add_parser("stats")
    args = parser.parse_args(argv)

    if args.cmd == "stats":
        print(json.dumps(db_stats(args.db), indent=2))
        return 0

    hits = search_db(args.db, args.query, category=args.category, top_k=args.top_k)
    if args.as_json:
        print(json.dumps({"cmd": args.cmd, "query": args.query, "hits": hits}, indent=2))
        return 0

    if args.cmd == "research-brief":
        by_cat: dict[str, list[dict]] = {}
        for h in hits:
            by_cat.setdefault(h["category"], []).append(h)
        print(f"# Literature Brief: {args.query}\n")
        if not hits:
            print("No matching documents found.")
            return 0
        for cat, items in by_cat.items():
            print(f"## Category: {cat} ({len(items)} hits)")
            for idx, h in enumerate(items, 1):
                print(f"{idx}. **{h['title']}** (`{h['path']}`, p.{h['page_start']}-{h['page_end']}{_citation(h)})")
                print(f"   > {h['snippet']}")
            print()
        return 0

    if not hits:
        print("No matching documents found.")
        return 0
    for idx, h in enumerate(hits, 1):
        print(f"[{idx}] {h['title']} | {h['category']} | {h['path']} | p.{h['page_start']}-{h['page_end']}{_citation(h)}")
        print(f"    {h['snippet']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
