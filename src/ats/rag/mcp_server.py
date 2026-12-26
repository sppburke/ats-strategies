"""MCP server (stdio) that lets Claude Code and other MCP clients search this archive.

Registered for this repository in ``.mcp.json``. All tools are read-only and local.
"""

from __future__ import annotations

import json
import re
import threading
from pathlib import Path

from ..paths import Layout, layout as find_layout
from ..strategy_ids import base_id, normalize_id
from . import DEFAULT_RERANK
from .search import STALE_NOTE, IndexMissing, Retriever
from .textio import decode_text, split_lines

MAX_READ_LINES = 400
MAX_READ_CHARS = 60_000              # one answer from `read`, whatever the lines hold
MAX_LINE_CHARS = 2_000               # a longer line (minified JSON) is shown cut, and says so
MAX_READ_BYTES = 16 * 1024 * 1024
TEXT_SUFFIXES = {".md", ".txt", ".cs", ".csv", ".tsv", ".json", ".xml", ".py", ".yml", ".yaml", ".toml", ".ini",
                 ".cfg", ".html", ".htm", ".js", ".ts", ".sql", ".log", ".pine", ".mq4", ".mq5", ".mqh", ".ps1",
                 ".bat", ".sh", ".config", ".xaml", ".template"}
ALLOWED_TOP_LEVEL = ("content", "strategies", "downloads", "forwardtest", "data", "README.md", "AGENTS.md", "CLAUDE.md")

INSTRUCTIONS = """Search tools over a local archive of the "Automated Trading Strategies" (ATS) Substack: \
every post, reader comment and podcast transcript, plus the NinjaTrader strategy files (source code, \
spreadsheets) linked from the posts, and a catalog that maps strategy numbers to posts and files.

Start with `search` for any question about a strategy, indicator, test result or concept. Use \
`strategy` when you know the strategy number, `read` to open a cited file around the cited lines, and \
`list_strategies` for the overview. Cite results as path:start-end. Performance figures are the \
author's backtest / simulated forward-test numbers unless a source says otherwise."""


def _safe_path(layout: Layout, raw: str) -> Path:
    candidate = (layout.root / raw.strip().lstrip("/")).resolve()
    root = layout.root.resolve()
    if root != candidate and root not in candidate.parents:
        raise ValueError("path is outside the archive")
    rel = candidate.relative_to(root)
    if not rel.parts or rel.parts[0] not in ALLOWED_TOP_LEVEL:
        raise ValueError(f"only files under {', '.join(ALLOWED_TOP_LEVEL)} can be read")
    return candidate


def format_results(hits, full: bool = True, max_chars: int = 2400) -> str:
    if not hits:
        return "No results."
    blocks = []
    for n, hit in enumerate(hits, 1):
        heading = f" — {hit.heading}" if hit.heading and hit.heading != hit.title else ""
        meta = " · ".join(x for x in (hit.kind, hit.section, hit.date) if x)
        tags = f" · strategies: {', '.join(hit.strategies[:12])}" if hit.strategies else ""
        text = hit.text if full else re.sub(r"\s+", " ", hit.text)[:300]
        if len(text) > max_chars:
            text = text[:max_chars] + " …"
        url = f"\nurl: {hit.url}" if hit.url else ""
        copies = f"\nidentical copy in {len(hit.also_at)} other download(s), e.g. {hit.also_at[0]}" if hit.also_at else ""
        stale = f"\nnote: {STALE_NOTE}" if hit.stale else ""
        blocks.append(f"[{n}] {hit.title}{heading}\n{meta}{tags}\ncite: {hit.citation}{url}{copies}{stale}\n\n{text}")
    return "\n\n---\n\n".join(blocks)


def read_lines(target: Path, shown_as: str, start_line: int = 1, end_line: int = 0, start_char: int = 0) -> str:
    """Numbered lines of a text file, bounded in lines and in characters.

    Lines are numbered exactly as the index numbers them, so a ``cite:`` range can be read back.
    A line longer than ``MAX_LINE_CHARS`` is shown in pieces: the answer says which ``start_char``
    shows the next piece, and ``start_char`` applies to the first line shown (``start_line``).
    """
    size = target.stat().st_size
    if size > MAX_READ_BYTES:
        return f"{shown_as} is {size} bytes, too large to show through this tool."
    lines = split_lines(decode_text(target.read_bytes()))
    start = max(1, int(start_line))
    if start > len(lines):
        return f"{shown_as} has {len(lines)} lines; there is nothing at line {start}."
    offset = max(0, int(start_char or 0))
    if offset and offset >= len(lines[start - 1]):
        return f"line {start} of {shown_as} has {len(lines[start - 1])} characters; there is nothing at character {offset}."
    end = int(end_line) if end_line and int(end_line) >= start else start + MAX_READ_LINES - 1
    end = min(end, start + MAX_READ_LINES - 1, len(lines))
    shown: list[str] = []
    used = 0
    last = start - 1
    for number in range(start, end + 1):
        line = lines[number - 1]
        skip = offset if number == start else 0
        if skip or len(line) > MAX_LINE_CHARS:
            piece = line[skip:skip + MAX_LINE_CHARS]
            rest = len(line) - skip - len(piece)
            line = (f"[from character {skip}] " if skip else "") + piece + (
                f" … [{rest} more characters on this line: call again with start_line={number}, "
                f"start_char={skip + len(piece)}]" if rest else "")
        if shown and used + len(line) > MAX_READ_CHARS:
            break
        shown.append(f"{number:>5}  {line}")
        used += len(line) + 8
        last = number
    more = f"\n… {len(lines) - last} more lines (call again with start_line={last + 1})" if last < len(lines) else ""
    return f"{shown_as} lines {start}-{last} of {len(lines)}\n" + "\n".join(shown) + more


def build_server(layout: Layout | None = None):
    from mcp.server.mcpserver import MCPServer

    layout = layout or find_layout()
    server = MCPServer("ats-archive", instructions=INSTRUCTIONS)
    state: dict = {}
    lock = threading.Lock()        # one search at a time on the shared index connection

    def retriever() -> Retriever:
        """The open index; opened again when ``ats index`` has replaced the file since."""
        from . import INDEX_FILENAME

        path = layout.rag_index / INDEX_FILENAME
        try:
            info = path.stat()
            stamp = (info.st_mtime_ns, info.st_size, info.st_ino)
        except OSError:
            stamp = None
        if "retriever" in state and state.get("index_stamp") != stamp:
            state.pop("retriever").close()
        if "retriever" not in state:
            state["retriever"] = Retriever(layout)
            state["index_stamp"] = stamp
        return state["retriever"]

    def catalog() -> dict:
        path = layout.manifests / "strategies.json"
        if not path.is_file():
            return {}
        if state.get("catalog_mtime") != path.stat().st_mtime:
            state["catalog"] = json.loads(path.read_text(encoding="utf-8"))
            state["catalog_mtime"] = path.stat().st_mtime
        return state["catalog"]

    @server.tool()
    def search(query: str, k: int = 8, section: str = "", kind: str = "", strategy: str = "",
               mode: str = "hybrid", brief: bool = False, rerank: bool = DEFAULT_RERANK) -> str:
        """Search the ATS archive (hybrid keyword + semantic). Returns passages with file:line citations.

        query: a natural-language question or keywords ("strategy 83c stop loss", "what bar type does the Thorp strategy use").
        k: number of passages (1-25).
        section: restrict to one section folder: strategy-descriptions, ats-research, the-mudder-report, newsletter, podcast, pages,
            or forwardtest (the saved atsforwardtest.com results), strategies (the catalog), downloads.
        kind: restrict to passage kinds, comma separated: post, page, comments, transcript, catalog, code, sheet, document, forwardtest.
        strategy: restrict to passages tagged with a strategy id such as "83c", "101v2" or "40_rev".
        mode: hybrid (default), bm25 (exact keywords) or dense (meaning only).
        brief: return 300-character snippets instead of full passages.
        rerank: re-order the best candidates with a cross-encoder. Off by default: on this archive's
            test questions it ranked worse than the default and took about 20 times as long.
        """
        if mode not in ("hybrid", "bm25", "dense"):
            return "mode must be hybrid, bm25 or dense"
        try:
            with lock:
                found = retriever()
                hits = found.search(query, k=max(1, min(int(k), 25)), mode=mode, section=section or None,
                                    kind=kind or None, strategy=strategy or None, rerank=bool(rerank))
                notes = found.notes
        except IndexMissing as exc:
            return f"The index has not been built: {exc}"
        return "".join(f"note: {note}\n\n" for note in notes) + format_results(hits, full=not brief)

    @server.tool()
    def read(path: str, start_line: int = 1, end_line: int = 0, start_char: int = 0) -> str:
        """Read a text file from the archive by repository-relative path (as given in a `cite:` line).

        Returns up to 400 lines (and at most about 60,000 characters) starting at start_line, prefixed
        with line numbers; it says how to continue when there is more. Use this to see the full context
        around a search hit, a whole post (content/.../index.md), or a strategy source file.
        start_char: where to start inside start_line, for lines too long to show at once (the answer
        gives the value to use next).
        """
        try:
            target = _safe_path(layout, path)
        except ValueError as exc:
            return f"error: {exc}"
        if target.is_dir():
            names = sorted(p.name + ("/" if p.is_dir() else "") for p in target.iterdir())
            return f"{path} is a directory containing:\n" + "\n".join(names[:300])
        if not target.is_file():
            return f"error: no such file: {path}"
        if target.suffix.lower() not in TEXT_SUFFIXES:
            return f"{path} is a binary file ({target.stat().st_size} bytes); it cannot be shown as text."
        return read_lines(target, path, start_line, end_line, start_char)

    @server.tool()
    def strategy(strategy_id: str) -> str:
        """Everything the catalog knows about one strategy number: the posts that describe it, its
        download files and extracted source code, and later posts that mention it.

        strategy_id: e.g. "63", "83c", "101v2", "40_rev", "00".
        """
        data = catalog()
        if not data:
            return "The strategy catalog has not been built (run `ats catalog`)."
        sid = normalize_id(strategy_id.lower().replace("strategy", "").strip())
        pages = data.get("pages", {})
        page = pages.get(sid) or pages.get(base_id(sid))
        if not page:
            known = ", ".join(data.get("known_ids", [])[:400])
            return f"No strategy '{strategy_id}' in the catalog. Known ids: {known}"
        target = layout.root / page
        return target.read_text(encoding="utf-8") if target.is_file() else f"catalog page missing: {page}"

    @server.tool()
    def list_strategies() -> str:
        """The strategy catalog index: every strategy number with its title, date, post and files."""
        target = layout.strategies / "README.md"
        if not target.is_file():
            return "The strategy catalog has not been built (run `ats catalog`)."
        return target.read_text(encoding="utf-8")

    @server.tool()
    def archive_overview() -> str:
        """What this archive contains: sections, document counts, date range and index details."""
        lines = []
        posts_path = layout.manifests / "posts.json"
        if posts_path.is_file():
            posts = json.loads(posts_path.read_text(encoding="utf-8"))
            dates = sorted((p.get("post_date") or "")[:10] for p in posts if p.get("post_date"))
            by_section: dict[str, int] = {}
            for p in posts:
                name = Path(p["dir"]).parts[1]
                by_section[name] = by_section.get(name, 0) + 1
            lines.append(f"{len(posts)} posts and pages" + (f", {dates[0]} to {dates[-1]}." if dates else "."))
            lines += [f"  content/{name}/: {count}" for name, count in sorted(by_section.items(), key=lambda kv: -kv[1])]
        try:
            with lock:
                meta = retriever().stats()
            lines.append(f"Index: {meta.get('docs')} documents, {meta.get('chunks')} passages; "
                         f"embedding model {meta.get('embedding_model') or 'none (keyword only)'}.")
            lines.append("Passages by kind: " + ", ".join(f"{k} {v}" for k, v in (meta.get("chunks_by_kind") or {}).items()))
        except IndexMissing as exc:
            lines.append(f"Index: not built ({exc}).")
        data = catalog()
        if data:
            pages = {p for p in (data.get("pages") or {}).values()}
            lines.append(f"Strategy catalog: {len(pages)} strategy pages (strategies/README.md); downloads that need "
                         "a license key: strategies/license-keys.md.")
            forward = data.get("forwardtest") or {}
            if forward.get("numbers"):
                lines.append(f"Forward test (atsforwardtest.com, simulated, saved {forward.get('saved')}): "
                             f"{len(forward['numbers'])} strategy numbers (forwardtest/README.md, forwardtest/book.csv).")
        return "\n".join(lines)

    return server


def run() -> None:
    build_server().run("stdio")
