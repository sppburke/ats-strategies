"""Query the index: BM25 + dense retrieval fused with reciprocal-rank fusion, optional rerank."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import threading
from dataclasses import asdict, dataclass, field, replace
from functools import cached_property
from pathlib import Path

import numpy as np

from ..paths import Layout
from ..strategy_ids import bare_id_pattern, find_strategy_ids, normalize_id, sort_ids
from . import DEFAULT_RERANK_MODEL, INDEX_FILENAME, QUERY_PREFIXES, SCHEMA_VERSION

RRF_K = 60
CANDIDATES = 60          # per retriever, before fusion
RERANK_POOL = 30
MAX_PER_DOC = 3
# BM25 column weights: title, heading, body, aux (strategy tags, split identifiers, kind, section, year).
BM25_WEIGHTS = (4.0, 2.0, 1.0, 1.0)     # chosen on rag/eval/questions.jsonl (see the README)
# Sections that are folders at the top of the repository rather than under content/.
TOP_LEVEL_SECTIONS = ("forwardtest", "strategies", "downloads")
STALE_NOTE = "this file has changed since the index was built, so the line numbers may be off; run `ats index`"
KEYWORD_ONLY_NOTE = ("semantic search is unavailable (the embedding model could not be loaded: {reason}); "
                     "these are keyword results only")

_STOPWORDS = frozenset("""a an and are as at be but by do does for from had has have how i if in into is it its me my
of on or our s so t than that the their them then there these they this to up was we were what when where which who
whom why will with would you your about can could did tell show give find list any all""".split())
# Unicode word characters, so "Doré" stays one term; the index tokenizer folds the accent on both sides.
_TOKEN = re.compile(r"\w+(?:[.'’]\w+)*")


class IndexMissing(RuntimeError):
    pass


@dataclass
class Hit:
    chunk_id: int
    score: float
    path: str
    kind: str
    title: str
    heading: str
    text: str
    start_line: int
    end_line: int
    section: str | None = None
    date: str | None = None
    url: str | None = None
    slug: str | None = None
    also_at: list[str] = field(default_factory=list)
    strategies: list[str] = field(default_factory=list)
    ranks: dict[str, int] = field(default_factory=dict)
    stale: bool = False      # the file is not the one that was indexed: its line numbers may have moved

    @property
    def citation(self) -> str:
        return f"{self.path}:{self.start_line}-{self.end_line}"

    def to_dict(self) -> dict:
        data = asdict(self)
        data["citation"] = self.citation
        data["score"] = round(self.score, 5)
        return data


def fts_query(query: str) -> str:
    """A forgiving FTS5 expression: every meaningful term, OR-ed; exact identifiers kept whole."""
    terms: list[str] = []
    for token in _TOKEN.findall(query):
        low = token.lower().strip("._'’")
        if not low or (low in _STOPWORDS and not low.isdigit()):
            continue
        for part in dict.fromkeys([low] + re.split(r"[.'’]", low)):
            if part and part not in terms and part not in _STOPWORDS:
                terms.append(part)
    if not terms:
        terms = [t.lower() for t in _TOKEN.findall(query)][:8]
    return " OR ".join('"' + t.replace('"', '""') + '"' for t in terms[:40])


def interleave(rankings: list[list[int]], limit: int) -> list[int]:
    """Merge ranked lists by taking turns, best first, so no list crowds out another."""
    merged: list[int] = []
    seen: set[int] = set()
    if limit <= 0:
        return merged
    for rank in range(max((len(ranking) for ranking in rankings), default=0)):
        for ranking in rankings:
            if rank < len(ranking) and ranking[rank] not in seen:
                seen.add(ranking[rank])
                merged.append(ranking[rank])
                if len(merged) >= limit:
                    return merged
    return merged


class Retriever:
    def __init__(self, layout: Layout, index_path: Path | None = None) -> None:
        self.layout = layout
        self.path = index_path or (layout.rag_index / INDEX_FILENAME)
        if not self.path.is_file():
            raise IndexMissing(f"no index at {self.path}; run `ats index` first")
        self.con = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True, check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        self.meta = {row["key"]: json.loads(row["value"]) for row in self.con.execute("SELECT key, value FROM meta")}
        if self.meta.get("schema_version") != SCHEMA_VERSION:
            self.con.close()
            raise IndexMissing(f"the index at {self.path} was built by a different version of this tool "
                               f"(schema {self.meta.get('schema_version')}, expected {SCHEMA_VERSION}); run `ats index`")
        self._embedder = None
        self._reranker = None
        self._loading = threading.Lock()
        # Why the model could not be loaded (no copy in the cache and no way to fetch one), if so.
        self.dense_unavailable: str | None = None
        self.rerank_unavailable: str | None = None
        self._query_vector: tuple[str, np.ndarray] | None = None
        self._changed: dict[str, tuple[tuple[int, ...], bool]] = {}

    # ------------------------------------------------------------------ lazily loaded pieces
    @cached_property
    def _matrix(self) -> tuple[np.ndarray, np.ndarray]:
        rows = self.con.execute("SELECT chunk_id, vec FROM vectors ORDER BY chunk_id").fetchall()
        if not rows:
            return np.zeros((0,), dtype=np.int64), np.zeros((0, 0), dtype=np.float32)
        dtype = np.dtype(self.meta.get("vector_dtype") or "float16")
        ids = np.fromiter((r["chunk_id"] for r in rows), dtype=np.int64, count=len(rows))
        matrix = np.frombuffer(b"".join(r["vec"] for r in rows), dtype=dtype).reshape(len(rows), -1).astype(np.float32)
        return ids, matrix

    @cached_property
    def _chunk_filter_columns(self) -> dict[int, tuple[str, str, str]]:
        rows = self.con.execute(
            "SELECT c.id, d.kind, d.path, c.strategies FROM chunks c JOIN docs d ON d.id = c.doc_id").fetchall()
        return {r["id"]: (r["kind"], r["path"], r["strategies"]) for r in rows}

    @cached_property
    def known_ids(self) -> set[str]:
        ids: set[str] = set()
        for (raw,) in self.con.execute("SELECT DISTINCT strategies FROM docs WHERE strategies != '[]'"):
            ids.update(json.loads(raw))
        return ids

    def embedder(self):
        """The query embedder, or None when it cannot be had (searches then use keywords only)."""
        with self._loading:
            if self._embedder is None and self.dense_unavailable is None:
                from .build import load_embedder, model_cache_dir

                try:
                    self._embedder = load_embedder(self.meta["embedding_model"], model_cache_dir(self.layout))
                except Exception as exc:  # noqa: BLE001 - offline without a cached model: keywords still work
                    self.dense_unavailable = f"{type(exc).__name__}: {exc}"[:240]
            return self._embedder

    def reranker(self):
        """The cross-encoder, or None when it cannot be had (results are then left in fused order)."""
        with self._loading:
            if self._reranker is None and self.rerank_unavailable is None:
                from fastembed.rerank.cross_encoder import TextCrossEncoder

                from .build import load_model, model_cache_dir

                try:
                    self._reranker = load_model(TextCrossEncoder, DEFAULT_RERANK_MODEL, model_cache_dir(self.layout))
                except Exception as exc:  # noqa: BLE001
                    self.rerank_unavailable = f"{type(exc).__name__}: {exc}"[:240]
            return self._reranker

    @property
    def notes(self) -> list[str]:
        """What a caller should tell the user about the results it got (models that were missing)."""
        out = []
        if self.dense_unavailable:
            out.append(KEYWORD_ONLY_NOTE.format(reason=self.dense_unavailable))
        if self.rerank_unavailable:
            out.append(f"reranking was skipped (the rerank model could not be loaded: {self.rerank_unavailable})")
        return out

    @property
    def has_vectors(self) -> bool:
        return bool(self.meta.get("embedding_model")) and bool(self.meta.get("embedding_dim"))

    # ------------------------------------------------------------------ filters
    def _allowed(self, section: str | None, kind: str | None, strategy: str | None) -> set[int] | None:
        if not (section or kind or strategy):
            return None
        wanted = normalize_id(strategy) if strategy else None
        kinds = {k.strip() for k in kind.split(",")} if kind else None
        prefix = None
        if section:
            name = section.strip("/")
            prefix = f"{name}/" if name in TOP_LEVEL_SECTIONS else f"content/{name}/"
        allowed: set[int] = set()
        for chunk_id, (chunk_kind, path, strategies) in self._chunk_filter_columns.items():
            if kinds and chunk_kind not in kinds:
                continue
            if prefix and not path.startswith(prefix):
                continue
            if wanted and wanted not in json.loads(strategies):
                continue
            allowed.add(chunk_id)
        return allowed

    # ------------------------------------------------------------------ retrievers
    def bm25(self, query: str, limit: int, allowed: set[int] | None = None) -> list[int]:
        expression = fts_query(query)
        if not expression or limit <= 0:
            return []
        sql = "SELECT rowid FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts, ?, ?, ?, ?)"
        try:
            if allowed is None:
                return [row[0] for row in self.con.execute(sql + " LIMIT ?", (expression, *BM25_WEIGHTS, limit))]
            ids: list[int] = []
            # A filter is applied to the whole ranking, not to its first few thousand rows: the
            # passages that pass it may all rank low among everything that matches.
            for row in self.con.execute(sql, (expression, *BM25_WEIGHTS)):
                if row[0] in allowed:
                    ids.append(row[0])
                    if len(ids) >= limit:
                        break
            return ids
        except sqlite3.OperationalError:
            return []

    def _embed_query(self, query: str) -> np.ndarray | None:
        cached = self._query_vector       # read once: another thread may replace it meanwhile
        if cached is not None and cached[0] == query:
            return cached[1]
        embedder = self.embedder()
        if embedder is None:
            return None
        prefix = QUERY_PREFIXES.get(self.meta["embedding_model"], "")
        vector = np.asarray(list(embedder.embed([prefix + query]))[0], dtype=np.float32)
        vector /= (np.linalg.norm(vector) or 1.0)
        self._query_vector = (query, vector)
        return vector

    def dense(self, query: str, limit: int, allowed: set[int] | None = None) -> list[int]:
        if not self.has_vectors or limit <= 0:
            return []
        ids, matrix = self._matrix
        if matrix.size == 0:
            return []
        vector = self._embed_query(query)
        if vector is None:
            return []
        scores = matrix @ vector
        if allowed is not None:
            mask = np.fromiter((int(i) in allowed for i in ids), dtype=bool, count=len(ids))
            scores = np.where(mask, scores, -np.inf)
        take = min(limit, len(ids))
        top = np.argpartition(-scores, take - 1)[:take]
        top = top[np.argsort(-scores[top])]
        return [int(ids[i]) for i in top if np.isfinite(scores[i])]

    def _strategy_candidates(self, query: str, only: set[int]) -> list[int]:
        """The best passages among those tagged with one strategy: keyword and meaning matches in turn."""
        return interleave([self.bm25(query, CANDIDATES, only), self.dense(query, CANDIDATES, only)], CANDIDATES)

    def strategy_ids_in(self, query: str) -> list[str]:
        ids = [i for i in find_strategy_ids(query, allow_x=False) if i in self.known_ids]
        bare = bare_id_pattern(self.known_ids)
        if bare:
            ids += [m.group(0).lower() for m in bare.finditer(query)]
        return sort_ids(ids)

    # ------------------------------------------------------------------ search
    def search(self, query: str, *, k: int = 8, mode: str = "hybrid", section: str | None = None,
               kind: str | None = None, strategy: str | None = None, rerank: bool = False,
               max_per_doc: int = MAX_PER_DOC) -> list[Hit]:
        query = (query or "").strip()
        if not query or k <= 0:
            return []
        allowed = self._allowed(section, kind, strategy)
        if allowed is not None and not allowed:
            return []
        hybrid = mode == "hybrid"      # stays true when a keyword-only index has to stand in for it
        if mode in ("hybrid", "dense") and not self.has_vectors:
            mode = "bm25"
        rankings: dict[str, list[int]] = {}
        if mode in ("hybrid", "bm25"):
            rankings["bm25"] = self.bm25(query, CANDIDATES, allowed)
        if mode in ("hybrid", "dense"):
            rankings["dense"] = self.dense(query, CANDIDATES, allowed)
            if self.dense_unavailable and "bm25" not in rankings:
                rankings["bm25"] = self.bm25(query, CANDIDATES, allowed)    # the keyword results the note promises
        if hybrid and not strategy:
            # A question that names a strategy should surface that strategy's own documents.
            mentioned = self.strategy_ids_in(query)
            if mentioned:
                tagged = self._allowed(section, kind, None)
                per_strategy: list[list[int]] = []
                for sid in mentioned:
                    only = {cid for cid, (_, _, s) in self._chunk_filter_columns.items()
                            if sid in json.loads(s) and (tagged is None or cid in tagged)}
                    if only:
                        per_strategy.append(self._strategy_candidates(query, only))
                # Taking turns keeps every strategy the question names in the running ("compare 1 and 2").
                rankings["strategy"] = interleave(per_strategy, CANDIDATES)

        fused: dict[int, float] = {}
        ranks: dict[int, dict[str, int]] = {}
        for name, ids in rankings.items():
            for rank, chunk_id in enumerate(ids, 1):
                fused[chunk_id] = fused.get(chunk_id, 0.0) + 1.0 / (RRF_K + rank)
                ranks.setdefault(chunk_id, {})[name] = rank
        ordered = sorted(fused, key=lambda cid: (-fused[cid], cid))
        if not ordered:
            return []

        hits = self._load(ordered[: max(RERANK_POOL if rerank else 0, k * 6, 40)], fused, ranks)
        if rerank and hits and self.reranker() is not None:
            hits = self._rerank(query, hits[:RERANK_POOL]) + hits[RERANK_POOL:]
        picked: list[Hit] = []
        per_doc: dict[str, int] = {}
        for hit in hits:
            if per_doc.get(hit.path, 0) >= max_per_doc:
                continue
            per_doc[hit.path] = per_doc.get(hit.path, 0) + 1
            picked.append(hit)
            if len(picked) >= k:
                break
        return picked

    def _load(self, chunk_ids: list[int], scores: dict[int, float], ranks: dict[int, dict[str, int]]) -> list[Hit]:
        if not chunk_ids:
            return []
        marks = ",".join("?" * len(chunk_ids))
        rows = self.con.execute(
            f"SELECT c.id, c.heading, c.text, c.start_line, c.end_line, c.strategies, d.path, d.kind, d.title, "
            f"d.section, d.date, d.url, d.slug, d.also_at, d.sha256 FROM chunks c JOIN docs d ON d.id = c.doc_id "
            f"WHERE c.id IN ({marks})", chunk_ids).fetchall()
        by_id = {r["id"]: r for r in rows}
        hits = []
        for chunk_id in chunk_ids:
            r = by_id.get(chunk_id)
            if r is None:
                continue
            hits.append(Hit(chunk_id=chunk_id, score=scores.get(chunk_id, 0.0), path=r["path"], kind=r["kind"],
                            title=r["title"], heading=r["heading"], text=r["text"], start_line=r["start_line"],
                            end_line=r["end_line"], section=r["section"], date=r["date"], url=r["url"], slug=r["slug"],
                            also_at=json.loads(r["also_at"]),
                            strategies=json.loads(r["strategies"]), ranks=ranks.get(chunk_id, {}),
                            stale=self.file_changed(r["path"], r["sha256"])))
        return hits

    # ------------------------------------------------------------------ is the index still true?
    def file_changed(self, path: str, sha256: str) -> bool:
        """True when the file on disk is not the one that was indexed (or is gone).

        The answer is a content hash, remembered until the file's status changes. The status includes
        the inode change time, which every write moves and which no tool can set back (unlike the
        modification time), so a rewrite is noticed even when it keeps the size and the mtime.
        """
        target = self.layout.root / path
        try:
            stat = target.stat()
        except OSError:
            return True
        stamp = (stat.st_mtime_ns, stat.st_size, stat.st_ctime_ns, stat.st_ino)
        known = self._changed.get(path)
        if known is None or known[0] != stamp:
            try:
                known = (stamp, hashlib.sha256(target.read_bytes()).hexdigest() != sha256)
            except OSError:
                known = (stamp, True)
            self._changed[path] = known
        return known[1]

    def changed_documents(self) -> list[str]:
        """Indexed files that have changed or disappeared since the index was built."""
        return [row["path"] for row in self.con.execute("SELECT path, sha256 FROM docs ORDER BY path")
                if self.file_changed(row["path"], row["sha256"])]

    def indexed_files(self) -> dict[str, str]:
        """path -> sha256 of every file the index covers, identical copies included."""
        files: dict[str, str] = {}
        for row in self.con.execute("SELECT path, sha256, also_at FROM docs"):
            files[row["path"]] = row["sha256"]
            for other in json.loads(row["also_at"]):
                files[other] = row["sha256"]
        return files

    def _rerank(self, query: str, hits: list[Hit]) -> list[Hit]:
        documents = [f"{h.title}. {h.heading}\n{h.text}"[:2000] for h in hits]
        scores = list(self.reranker().rerank(query, documents))
        order = sorted(range(len(hits)), key=lambda i: -scores[i])
        out = []
        for position, i in enumerate(order, 1):
            hit = hits[i]
            hit.ranks["rerank"] = position
            hit.score = float(scores[i])
            out.append(hit)
        return out

    # ------------------------------------------------------------------ helpers for callers
    def neighbours(self, hit: Hit, before: int = 1, after: int = 1) -> str:
        """The hit's text together with the chunks around it in the same document."""
        row = self.con.execute("SELECT doc_id, ord FROM chunks WHERE id = ?", (hit.chunk_id,)).fetchone()
        if row is None:
            return hit.text
        rows = self.con.execute(
            "SELECT text FROM chunks WHERE doc_id = ? AND ord BETWEEN ? AND ? ORDER BY ord",
            (row["doc_id"], row["ord"] - before, row["ord"] + after)).fetchall()
        return "\n\n".join(r["text"] for r in rows)

    def with_following(self, hits: list[Hit], kinds: tuple[str, ...] = ("post", "page", "transcript")) -> list[Hit]:
        """Each prose hit joined with the chunk after it, the cited lines widened to match.

        A hit whose next chunk is a hit in its own right is left alone, so no text is given twice.
        """
        if not hits:
            return []
        marks = ",".join("?" * len(hits))
        place = {row["id"]: (row["doc_id"], row["ord"]) for row in self.con.execute(
            f"SELECT id, doc_id, ord FROM chunks WHERE id IN ({marks})", [hit.chunk_id for hit in hits])}
        taken = set(place.values())
        out: list[Hit] = []
        for hit in hits:
            where = place.get(hit.chunk_id)
            following = None
            if hit.kind in kinds and where is not None and (where[0], where[1] + 1) not in taken:
                following = self.con.execute(
                    "SELECT text, start_line, end_line FROM chunks WHERE doc_id = ? AND ord = ?",
                    (where[0], where[1] + 1)).fetchone()
            if following is None:
                out.append(hit)
            else:
                out.append(replace(hit, text=hit.text + "\n\n" + following["text"],
                                   start_line=min(hit.start_line, following["start_line"]),
                                   end_line=max(hit.end_line, following["end_line"])))
        return out

    def stats(self) -> dict:
        return dict(self.meta)

    def close(self) -> None:
        self.con.close()


def format_hits(hits: list[Hit], full: bool = False, width: int = 320) -> str:
    if not hits:
        return "no results"
    out = []
    for n, hit in enumerate(hits, 1):
        where = " · ".join(x for x in (hit.kind, hit.section, hit.date) if x)
        ranks = " ".join(f"{name}#{rank}" for name, rank in sorted(hit.ranks.items()))
        out.append(f"[{n}] {hit.title}" + (f" — {hit.heading}" if hit.heading and hit.heading != hit.title else ""))
        out.append(f"    {where}  ({ranks})")
        out.append(f"    {hit.citation}")
        if hit.stale:
            out.append(f"    note: {STALE_NOTE}")
        body = hit.text if full else re.sub(r"\s+", " ", hit.text)[:width] + ("…" if len(hit.text) > width else "")
        out.extend("    " + line for line in body.splitlines())
        out.append("")
    return "\n".join(out).rstrip() + "\n"
