"""Build ``rag/index/ats.db`` from the files in this repository.

Indexed sources (each becomes a ``doc`` with one or more ``chunks``):

  post / page   content/**/index.md            (text recognised inside images is inlined)
  comments      content/**/comments.md
  transcript    content/**/media/*.transcript.md
  catalog       strategies/**/*.md, downloads/README.md
  code          downloads/**/src/**            (NinjaScript and other source files from archives)
  sheet         downloads/**/sheets/*.csv      (Google Sheets / Excel exports)
  document      downloads/**/*.txt             (text of PDFs / Google Docs)

Two things keep the index small and the results varied: NinjaTrader's machine-written regions are
left out of source files (Strategy Builder appends its whole project as XML, often 95 % of a file),
and a file shipped in several downloads is indexed once, with the other locations recorded.

The build is deterministic for a given tree: documents and chunks are visited in sorted order.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

import numpy as np

from ..paths import Layout
from ..strategy_ids import bare_id_pattern, find_strategy_ids, sort_ids
from . import DEFAULT_EMBED_MODEL, INDEX_FILENAME, SCHEMA_VERSION
from .chunk import Chunk, chunk_csv, chunk_lines, chunk_markdown, split_front_matter
from .textio import decode_text, looks_binary

CODE_EXTS = {".cs", ".py", ".pine", ".mq4", ".mq5", ".mqh", ".el", ".eld", ".afl", ".js", ".ts", ".sql", ".r", ".m",
             ".ps1", ".bat", ".sh", ".ipynb"}
TEXT_DOC_EXTS = {".txt", ".md", ".log", ".rtf"}
DATA_EXTS = {".csv", ".tsv"}
CONFIG_EXTS = {".xml", ".json", ".ini", ".cfg", ".yaml", ".yml", ".toml", ".config", ".xaml", ".csproj", ".sln",
               ".properties", ".template", ".html", ".htm", ".css"}
MAX_FILE_BYTES = 3 * 1024 * 1024
MAX_CODE_CHUNKS_PER_FILE = 80
# Every archived spreadsheet fits whole (the largest, a list of 72 equities, needs 71 chunks).
MAX_SHEET_CHUNKS_PER_FILE = 100
MAX_OCR_CHARS = 1500

SCHEMA = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE docs (
    id INTEGER PRIMARY KEY,
    path TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL,
    title TEXT NOT NULL,
    section TEXT,
    date TEXT,
    url TEXT,
    slug TEXT,
    audience TEXT,
    entitlement TEXT,
    strategies TEXT NOT NULL DEFAULT '[]',
    sha256 TEXT NOT NULL,
    n_chunks INTEGER NOT NULL DEFAULT 0,
    also_at TEXT NOT NULL DEFAULT '[]'      -- other paths holding a byte-identical copy
);
CREATE TABLE chunks (
    id INTEGER PRIMARY KEY,
    doc_id INTEGER NOT NULL REFERENCES docs(id),
    ord INTEGER NOT NULL,
    heading TEXT NOT NULL DEFAULT '',
    text TEXT NOT NULL,
    start_line INTEGER NOT NULL,
    end_line INTEGER NOT NULL,
    strategies TEXT NOT NULL DEFAULT '[]'
);
CREATE INDEX chunks_doc ON chunks(doc_id, ord);
-- Contentless: the text lives once, in chunks.text; this table only holds the word index.
CREATE VIRTUAL TABLE chunks_fts USING fts5(
    title, heading, body, aux,
    content = '',
    tokenize = "porter unicode61 remove_diacritics 2 tokenchars '_'"
);
-- embed_hash: digest of the text that was embedded; an unchanged passage keeps its vector on rebuild.
CREATE TABLE vectors (chunk_id INTEGER PRIMARY KEY, vec BLOB NOT NULL, embed_hash TEXT NOT NULL);
"""

_CAMEL = re.compile(r"\b[A-Za-z]+(?:[A-Z][a-z0-9]+|[0-9]+[A-Za-z]*|[A-Z]{2,})+[A-Za-z0-9]*\b")
_CAMEL_SPLIT = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|(?<=[A-Za-z])(?=[0-9])|(?<=[0-9])(?=[A-Za-z])")


@dataclass
class Doc:
    path: str
    kind: str
    title: str
    chunks: list[Chunk]
    section: str | None = None
    date: str | None = None
    url: str | None = None
    slug: str | None = None
    audience: str | None = None
    entitlement: str | None = None
    strategies: list[str] = field(default_factory=list)
    sha256: str = ""
    context: str = ""     # one line describing where this document sits, prepended for embedding
    also_at: list[str] = field(default_factory=list)


_GENERATED_REGION = re.compile(r"^[ \t]*#region\s+(?:Wizard settings|NinjaScript generated code)", re.I)


def strip_generated_regions(text: str) -> tuple[str, int]:
    """Blank NinjaTrader's machine-written regions. Line numbers of everything else stay valid.

    Returns (text, lines blanked). ``#region Wizard settings, neither change nor remove`` holds the
    Strategy Builder project as XML inside a comment; ``#region NinjaScript generated code`` is the
    wrapper boilerplate at the end of every indicator. Both restate what the code above already says.
    """
    out: list[str] = []
    depth = blanked = 0
    for line in text.split("\n"):
        head = line.lstrip()
        if depth == 0 and _GENERATED_REGION.match(line):
            depth = 1
        elif depth and head.startswith("#region"):
            depth += 1
        elif depth and head.startswith("#endregion"):
            depth -= 1
            out.append("")
            blanked += 1
            continue
        if depth:
            out.append("")
            blanked += 1
        else:
            out.append(line)
    if not blanked:
        return text, 0
    return "\n".join(out).rstrip("\n") + "\n", blanked


def identifier_expansions(text: str, limit: int = 60) -> str:
    """'ThorpHotSpotNQ' -> 'Thorp Hot Spot NQ' so a search for the words finds the identifier."""
    seen: list[str] = []
    for m in _CAMEL.finditer(text):
        token = m.group(0)
        parts = [p for p in _CAMEL_SPLIT.split(token) if p]
        if len(parts) > 1:
            expanded = " ".join(parts)
            if expanded not in seen:
                seen.append(expanded)
                if len(seen) >= limit:
                    break
    return " ".join(seen)


def embedding_text(doc: Doc, chunk: Chunk) -> str:
    head = doc.context or doc.title
    if chunk.heading and chunk.heading.lower() not in head.lower():
        head += f" — {chunk.heading}"
    return f"{head}\n\n{searchable_text(chunk)}"


def searchable_text(chunk: Chunk) -> str:
    """What is matched and embedded for a chunk: its text behind the tail of the passage before it."""
    return f"{chunk.lead}\n\n{chunk.text}" if chunk.lead else chunk.text


class OcrText:
    """Text recognised in images, keyed by the image's sha256 (see ``ats ocr``)."""

    def __init__(self, layout: Layout) -> None:
        self.layout = layout
        manifest = _read_json(layout.manifests / "images.json", {}).get("images", {})
        self.by_post_file: dict[tuple[str, str], str] = {}
        for entry in manifest.values():
            if entry.get("file") and entry.get("sha256"):
                for post_dir in entry.get("posts") or []:
                    self.by_post_file[(post_dir, entry["file"])] = entry["sha256"]
        self.quality = _read_json(layout.manifests / "ocr.json", {}).get("images", {})
        self.used = 0

    def lookup(self, post_dir: str):
        def image_text(target: str, alt: str) -> str:
            name = re.sub(r"%([0-9A-Fa-f]{2})", lambda h: chr(int(h.group(1), 16)), target.rsplit("/", 1)[-1])
            sha = self.by_post_file.get((post_dir, name))
            if not sha or not (self.quality.get(sha) or {}).get("useful"):
                return ""
            path = self.layout.data / "ocr" / f"{sha}.txt"
            if not path.is_file():
                return ""
            text = re.sub(r"[ \t]+", " ", path.read_text(encoding="utf-8", errors="replace")).strip()
            text = re.sub(r"\n{2,}", "\n", text)
            if not text:
                return ""
            self.used += 1
            if len(text) > MAX_OCR_CHARS:
                text = text[:MAX_OCR_CHARS].rsplit(" ", 1)[0] + " …"
            return f"(text in image) {text}"

        return image_text


def _read_json(path: Path, default):
    if not path.is_file():
        return default
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_text(path: Path) -> tuple[str, str] | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) > MAX_FILE_BYTES or looks_binary(data):
        return None
    return decode_text(data), _sha256(data)


class Corpus:
    """Walks the repository and yields the documents to index."""

    def __init__(self, layout: Layout) -> None:
        self.layout = layout
        self.root = layout.root
        self.ocr = OcrText(layout)
        self.stats: dict[str, int] = {}
        self.dropped: list[dict] = []
        self.generated_lines_skipped = 0
        self.duplicate_files = 0
        downloads = _read_json(layout.manifests / "downloads.json", {}).get("downloads", {})
        posts = {row["slug"]: row for row in _read_json(layout.manifests / "posts.json", [])}
        strategies = _read_json(layout.manifests / "strategies.json", {})
        self.post_strategies: dict[str, list[str]] = strategies.get("posts", {})
        self.known_ids: set[str] = set(strategies.get("known_ids", []))
        self.bare = bare_id_pattern(self.known_ids)
        self.download_by_dir: dict[str, dict] = {}
        for key, entry in downloads.items():
            if entry.get("dir"):
                linked = []
                for link in entry.get("linked_from") or []:
                    row = posts.get(link.get("slug"))
                    if row and row["title"] not in [t for t, _ in linked]:
                        linked.append((row["title"], (row.get("post_date") or "")[:10]))
                self.download_by_dir[entry["dir"].rstrip("/")] = {
                    "key": key, "filename": entry.get("filename"), "linked": linked,
                    "slugs": [l.get("slug") for l in entry.get("linked_from") or []],
                    "strategies": entry.get("strategies") or [],
                }

    def _count(self, kind: str) -> None:
        self.stats[kind] = self.stats.get(kind, 0) + 1

    def chunk_strategies(self, doc_ids: list[str], text: str) -> list[str]:
        ids = set(doc_ids)
        for sid in find_strategy_ids(text, strict_case=True):
            if sid in self.known_ids:
                ids.add(sid)
        if self.bare:
            ids.update(m.group(0).lower() for m in self.bare.finditer(text))
        return sort_ids(ids)

    # ------------------------------------------------------------------ markdown documents
    def _markdown(self, path: Path, kind: str) -> Doc | None:
        read = _read_text(path)
        if read is None:
            return None
        raw, sha = read
        meta, body, offset = split_front_matter(raw)
        rel = self.layout.rel(path)
        post_dir = path.parent.name if kind in ("post", "page", "comments") else path.parent.parent.name
        image_text = self.ocr.lookup(post_dir) if kind in ("post", "page") else None
        chunks = chunk_markdown(body, line_offset=offset, image_text=image_text)
        if not chunks:
            return None
        title = str(meta.get("title") or meta.get("post_title") or path.stem)
        section = meta.get("section")
        date = str(meta.get("date") or "") or None
        slug = meta.get("slug")
        strategies = [str(s) for s in (meta.get("strategies") or self.post_strategies.get(slug or "", []))]
        label = {"comments": "Reader comments on", "transcript": "Transcript of"}.get(kind)
        base_title = str(meta.get("post_title") or title)
        context = f"{label} “{base_title}”" if label else f"“{title}”"
        bits = [b for b in (section, date) if b]
        if bits:
            context += f" ({', '.join(bits)})"
        return Doc(path=rel, kind=kind, title=title, chunks=chunks, section=section, date=date,
                   url=meta.get("url"), slug=slug, audience=meta.get("audience"),
                   entitlement=meta.get("entitlement"), strategies=strategies, sha256=sha, context=context)

    # ------------------------------------------------------------------ downloaded files
    def _download_context(self, path: Path) -> tuple[str, list[str], str | None, str | None]:
        rel_parts = path.relative_to(self.root).parts
        info = None
        for depth in range(len(rel_parts) - 1, 1, -1):
            info = self.download_by_dir.get("/".join(rel_parts[:depth]))
            if info:
                break
        if not info:
            return "", [], None, None
        linked = info["linked"]
        where = "; ".join(f"“{t}” ({d})" for t, d in linked[:3])
        context = f"from download “{info.get('filename')}”" + (f", linked in {where}" if where else "")
        date = max((d for _, d in linked), default=None)
        ids: set[str] = set(info["strategies"])
        for slug in info["slugs"]:
            ids.update(self.post_strategies.get(slug or "", []))
        return context, sort_ids(ids), date, (info["slugs"][0] if info["slugs"] else None)

    def _download_file(self, path: Path) -> Doc | None:
        ext = path.suffix.lower()
        rel = self.layout.rel(path)
        if ext in CODE_EXTS:
            kind = "code"
        elif ext in DATA_EXTS:
            kind = "sheet"
        elif ext in TEXT_DOC_EXTS:
            kind = "document"
        elif ext in CONFIG_EXTS:
            return None   # manifests, templates and build metadata: kept on disk, not worth retrieving
        else:
            return None
        read = _read_text(path)
        if read is None:
            self.dropped.append({"path": rel, "reason": "binary or larger than 3 MB"})
            return None
        text, sha = read
        if not text.strip():
            return None
        context, strategies, date, slug = self._download_context(path)
        name = path.name
        if kind == "code":
            if ext == ".cs":
                text, blanked = strip_generated_regions(text)
                self.generated_lines_skipped += blanked
            chunks = chunk_lines(text, heading=name)
            if len(chunks) > MAX_CODE_CHUNKS_PER_FILE:
                self.dropped.append({"path": rel, "reason": f"kept first {MAX_CODE_CHUNKS_PER_FILE} of {len(chunks)} code chunks"})
                chunks = chunks[:MAX_CODE_CHUNKS_PER_FILE]
            title = f"{name} (source code)"
        elif kind == "sheet":
            chunks, left_out = chunk_csv(text, heading=name, max_chunks=MAX_SHEET_CHUNKS_PER_FILE)
            if left_out:
                self.dropped.append({"path": rel, "reason": f"{left_out} spreadsheet rows beyond the first {len(chunks)} chunks"})
            title = f"{path.parent.parent.name.split('__')[0]} / {name} (spreadsheet)"
        else:
            chunks = chunk_markdown(text)
            title = f"{name} (document text)"
        if not chunks:
            return None
        full_context = f"{title}" + (f" — {context}" if context else "")
        return Doc(path=rel, kind=kind, title=title, chunks=chunks, section="Downloads", date=date, slug=slug,
                   strategies=strategies, sha256=sha, context=full_context)

    def _forward_table(self, path: Path) -> Doc | None:
        """forwardtest/book.csv and strategies.csv: rows of measures under their header."""
        read = _read_text(path)
        if read is None:
            return None
        text, sha = read
        chunks, left_out = chunk_csv(text, heading=path.name, max_chunks=MAX_SHEET_CHUNKS_PER_FILE)
        if left_out:
            self.dropped.append({"path": self.layout.rel(path), "reason": f"{left_out} rows beyond the first {len(chunks)} chunks"})
        if not chunks:
            return None
        title = {"book.csv": "Every deployment in the forward test (members' table)",
                 "strategies.csv": "Forward-test strategy pages, every measure"}.get(path.name, path.name)
        return Doc(path=self.layout.rel(path), kind="forwardtest", title=f"{title} ({path.name})", chunks=chunks,
                   section="Forward test", url="https://atsforwardtest.com/", strategies=[], sha256=sha,
                   context=f"{title} — atsforwardtest.com, simulated forward test")

    # ------------------------------------------------------------------ walk
    def __iter__(self) -> Iterator[Doc]:
        content = self.layout.content
        if content.is_dir():
            for path in sorted(content.rglob("*.md")):
                rel = path.relative_to(content).parts
                if path.name == "README.md":
                    continue
                if path.name == "index.md":
                    kind = "page" if rel[0] == "pages" else "post"
                elif path.name == "comments.md":
                    kind = "comments"
                elif path.name.endswith(".transcript.md"):
                    kind = "transcript"
                else:
                    continue
                doc = self._markdown(path, kind)
                if doc:
                    self._count(kind)
                    yield doc
        strategies_dir = self.layout.strategies
        if strategies_dir.is_dir():
            for path in sorted(strategies_dir.rglob("*.md")):
                doc = self._markdown(path, "catalog")
                if doc:
                    doc.section = "Strategy catalog"
                    self._count("catalog")
                    yield doc
        forward = self.layout.forwardtest
        if forward.is_dir():
            for path in sorted(forward.rglob("*.md")):
                doc = self._markdown(path, "forwardtest")
                if doc:
                    doc.section = "Forward test"
                    self._count("forwardtest")
                    yield doc
            for path in sorted(forward.glob("*.csv")):
                doc = self._forward_table(path)
                if doc:
                    self._count("forwardtest")
                    yield doc
        downloads = self.layout.downloads
        if downloads.is_dir():
            readme = downloads / "README.md"
            if readme.is_file():
                doc = self._markdown(readme, "catalog")
                if doc:
                    doc.section = "Downloads"
                    self._count("catalog")
                    yield doc
            unique: dict[tuple[str, str], Doc] = {}
            for path in sorted(p for p in downloads.rglob("*") if p.is_file()):
                if path.name == "README.md" and path.parent == downloads:
                    continue
                parts = path.relative_to(downloads).parts
                if len(parts) < 3:
                    continue   # the original binary sits at downloads/<kind>/<name>__<id>/<file>
                if len(parts) == 3 and path.suffix.lower() not in TEXT_DOC_EXTS | DATA_EXTS | CODE_EXTS:
                    continue
                doc = self._download_file(path)
                if not doc:
                    continue
                first = unique.get((doc.kind, doc.sha256))
                if first is not None:   # the same file shipped in another download
                    first.also_at.append(doc.path)
                    first.strategies = sort_ids(set(first.strategies) | set(doc.strategies))
                    self.duplicate_files += 1
                    continue
                unique[(doc.kind, doc.sha256)] = doc
            for doc in unique.values():
                self._count(doc.kind)
                yield doc


# --------------------------------------------------------------------------- embeddings
def model_cache_dir(layout: Layout) -> Path:
    """Where the embedding and rerank models are kept: ``$FASTEMBED_CACHE_PATH`` when set, else
    ``.cache/models`` in the repository (git-ignored). fastembed's own default is the system's temp
    folder, which a reboot empties: the model would be downloaded again, or be missing offline."""
    env = os.environ.get("FASTEMBED_CACHE_PATH")
    return Path(env).expanduser() if env else layout.root / ".cache" / "models"


def load_model(cls, model: str, cache_dir: Path | None = None, **kwargs):
    """A fastembed model, from the cache when it is there; fetched from the Internet only when not."""
    if cache_dir is not None:
        cache_dir.mkdir(parents=True, exist_ok=True)
        kwargs["cache_dir"] = str(cache_dir)
    try:
        return cls(model_name=model, local_files_only=True, **kwargs)
    except Exception:  # noqa: BLE001 - not cached yet (fastembed raises ValueError): download it once
        return cls(model_name=model, **kwargs)


def load_embedder(model: str, cache_dir: Path | None = None):
    from fastembed import TextEmbedding

    threads = max(1, min(16, (os.cpu_count() or 4) - 2))
    return load_model(TextEmbedding, model, cache_dir, threads=threads)


def embed_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]


def previous_vectors(index: Path, model: str) -> dict[str, bytes]:
    """embed_hash -> vector, from the index about to be replaced, when it was made with ``model``."""
    if not index.is_file():
        return {}
    try:
        con = sqlite3.connect(f"file:{index}?mode=ro", uri=True)
        try:
            meta = {key: json.loads(value) for key, value in con.execute("SELECT key, value FROM meta")}
            if (meta.get("schema_version") != SCHEMA_VERSION or meta.get("embedding_model") != model
                    or meta.get("vector_dtype") != "float16"):
                return {}
            return {h: bytes(vec) for h, vec in con.execute("SELECT embed_hash, vec FROM vectors")}
        finally:
            con.close()
    except (sqlite3.Error, ValueError):
        return {}


def embed_texts(embedder, texts: list[str], batch_size: int = 64) -> np.ndarray:
    vectors = np.asarray(list(embedder.embed(texts, batch_size=batch_size)), dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return vectors / norms


# --------------------------------------------------------------------------- build
def build_index(layout: Layout, *, embed: bool = True, model: str | None = None, log=print) -> dict:
    started = time.time()
    model = model or DEFAULT_EMBED_MODEL
    index_dir = layout.rag_index
    index_dir.mkdir(parents=True, exist_ok=True)
    final = index_dir / INDEX_FILENAME
    tmp = index_dir / (INDEX_FILENAME + ".building")
    for stale in (tmp, Path(str(tmp) + "-wal"), Path(str(tmp) + "-shm"), Path(str(tmp) + "-journal")):
        stale.unlink(missing_ok=True)

    corpus = Corpus(layout)
    con = sqlite3.connect(tmp)
    con.executescript(SCHEMA)
    texts: list[str] = []
    chunk_ids: list[int] = []
    n_docs = n_chunks = n_chars = 0
    for doc in corpus:
        cur = con.execute(
            "INSERT INTO docs (path, kind, title, section, date, url, slug, audience, entitlement, strategies, sha256,"
            " n_chunks, also_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (doc.path, doc.kind, doc.title, doc.section, doc.date, doc.url, doc.slug, doc.audience, doc.entitlement,
             json.dumps(doc.strategies), doc.sha256, len(doc.chunks), json.dumps(doc.also_at)))
        doc_id = cur.lastrowid
        n_docs += 1
        for chunk in doc.chunks:
            strategies = corpus.chunk_strategies(doc.strategies, chunk.text)
            cur = con.execute(
                "INSERT INTO chunks (doc_id, ord, heading, text, start_line, end_line, strategies) VALUES (?,?,?,?,?,?,?)",
                (doc_id, chunk.ord, chunk.heading, chunk.text, chunk.start_line, chunk.end_line, json.dumps(strategies)))
            chunk_id = cur.lastrowid
            aux = " ".join(filter(None, [
                " ".join(f"strategy{s} strategy {s}" for s in strategies),
                identifier_expansions(chunk.text),
                doc.kind, doc.section or "", (doc.date or "")[:4],
            ]))
            con.execute("INSERT INTO chunks_fts (rowid, title, heading, body, aux) VALUES (?,?,?,?,?)",
                        (chunk_id, doc.title, chunk.heading, searchable_text(chunk), aux))
            texts.append(embedding_text(doc, chunk))
            chunk_ids.append(chunk_id)
            n_chunks += 1
            n_chars += len(chunk.text)
    con.commit()
    log(f"indexed {n_docs} documents / {n_chunks} chunks ({n_chars / 1e6:.1f} M chars) in {time.time() - started:.0f}s")

    dim = 0
    reused = computed = 0
    if embed and texts:
        t0 = time.time()
        hashes = [embed_hash(text) for text in texts]
        # A passage whose embedded text is unchanged keeps the vector it already has.
        previous = previous_vectors(final, model)
        known = [i for i, h in enumerate(hashes) if h in previous]
        con.executemany("INSERT INTO vectors (chunk_id, vec, embed_hash) VALUES (?,?,?)",
                        [(chunk_ids[i], previous[hashes[i]], hashes[i]) for i in known])
        reused = len(known)
        if known:
            dim = len(previous[hashes[known[0]]]) // np.dtype(np.float16).itemsize
        todo = [i for i, h in enumerate(hashes) if h not in previous]
        del previous
        if todo:
            embedder = load_embedder(model, model_cache_dir(layout))
            step = 512
            for start in range(0, len(todo), step):
                batch = todo[start:start + step]
                vectors = embed_texts(embedder, [texts[i] for i in batch])
                dim = int(vectors.shape[1])
                con.executemany("INSERT INTO vectors (chunk_id, vec, embed_hash) VALUES (?,?,?)",
                                [(chunk_ids[i], vec.astype(np.float16).tobytes(), hashes[i])
                                 for i, vec in zip(batch, vectors)])
                if (start // step) % 4 == 0:
                    log(f"  embedded {min(start + step, len(todo))}/{len(todo)} chunks ({time.time() - t0:.0f}s)")
            computed = len(todo)
        con.commit()
        log(f"vectors for {len(texts)} chunks with {model} (dim {dim}): {reused} kept from the previous index, "
            f"{computed} computed, in {time.time() - t0:.0f}s")

    kinds = dict(con.execute("SELECT kind, COUNT(*) FROM docs GROUP BY kind ORDER BY kind").fetchall())
    chunk_kinds = dict(con.execute(
        "SELECT d.kind, COUNT(*) FROM chunks c JOIN docs d ON d.id = c.doc_id GROUP BY d.kind ORDER BY d.kind").fetchall())
    meta = {
        "schema_version": SCHEMA_VERSION,
        "embedding_model": model if (embed and texts) else "",
        "embedding_dim": dim,
        "vector_dtype": "float16",
        "docs": n_docs,
        "chunks": n_chunks,
        "docs_by_kind": kinds,
        "chunks_by_kind": chunk_kinds,
        "ocr_images_inlined": corpus.ocr.used,
        "duplicate_files_folded": corpus.duplicate_files,
        "generated_code_lines_skipped": corpus.generated_lines_skipped,
        "not_fully_indexed": corpus.dropped,
    }
    con.executemany("INSERT INTO meta (key, value) VALUES (?,?)", [(k, json.dumps(v)) for k, v in meta.items()])
    con.execute("INSERT INTO chunks_fts (chunks_fts) VALUES ('optimize')")
    con.commit()
    con.execute("VACUUM")
    con.close()
    os.replace(tmp, final)
    meta["index"] = layout.rel(final)
    meta["index_bytes"] = final.stat().st_size
    meta["seconds"] = round(time.time() - started, 1)
    summary = dict(meta)
    summary["not_fully_indexed"] = len(corpus.dropped)
    summary["embeddings_reused"] = reused
    summary["embeddings_computed"] = computed
    return summary
