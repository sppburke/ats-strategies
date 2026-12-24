"""Split documents into retrieval chunks.

Markdown is split along its own structure (headings, paragraphs, lists, tables, code fences)
instead of at fixed character counts, so a chunk is a coherent passage and carries the heading
path it sits under. Every chunk keeps the source lines it came from, so a hit can be cited as
``path:start-end``:

* the range lies inside the file and covers every line the chunk's own text came from;
* text recognised in an image (OCR) is cited at the line of that image;
* the header rows repeated on each part of a long table or spreadsheet are context: the range
  names the data rows (the first part, where the header really is adjacent, includes it);
* ``lead``, the tail of the passage before, is searched and embedded with the chunk but is
  neither shown as its text nor part of its range.

Lines are counted the way an editor counts them: split on LF, with the CR of a CRLF pair
dropped (``textio.split_lines``). Everything that shows or cites line numbers uses that function.
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from typing import Callable

import yaml

from .textio import split_lines

TARGET_CHARS = 1400     # ~350 tokens: fits a 512-token embedding window with its header
MAX_CHARS = 1900
MIN_CHARS = 350
OVERLAP_CHARS = 220

_FRONT_MATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_FENCE = re.compile(r"^\s*(```+|~~~+)")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_TABLE_RULE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_IMAGE = re.compile(r"!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
_LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(\s*<?([^)\s>]+)>?(?:\s+\"([^\"]*)\")?\s*\)")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(\[])")


@dataclass
class Chunk:
    ord: int
    heading: str
    text: str
    start_line: int
    end_line: int
    lead: str = ""     # tail of the passage before this one; see the module docstring


@dataclass
class _Block:
    kind: str                        # heading | para | list | table | code | quote
    rows: list[tuple[int, str]]      # (source line number, that line's text)
    level: int = 0

    @property
    def text(self) -> str:
        return "\n".join(text for _, text in self.rows)

    @property
    def start(self) -> int:
        return self.rows[0][0]

    @property
    def end(self) -> int:
        return self.rows[-1][0]


@dataclass
class _Piece:
    kind: str
    text: str
    start: int
    end: int


def split_front_matter(raw: str) -> tuple[dict, str, int]:
    """(metadata, body, number of lines the front matter occupied)."""
    m = _FRONT_MATTER.match(raw)
    if not m:
        return {}, raw, 0
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        meta = {}
    return (meta if isinstance(meta, dict) else {}), raw[m.end():], raw[: m.end()].count("\n")


def clean_inline(text: str, image_text: Callable[[str, str], str] | None = None) -> str:
    """Make Markdown readable as plain text for indexing: drop link targets, describe images."""

    def image(m: re.Match) -> str:
        alt, target = m.group(1).strip(), m.group(2)
        extra = image_text(target, alt) if image_text else ""
        label = f"[Image: {alt}]" if alt else "[Image]"
        return f"{label}\n{extra}\n" if extra else label

    def link(m: re.Match) -> str:
        label, target = m.group(1).strip(), m.group(2)
        if "downloads/" in target and not target.startswith("http"):
            name = re.sub(r"%([0-9A-Fa-f]{2})", lambda h: chr(int(h.group(1), 16)), target.rsplit("/", 1)[-1])
            return f"{label} (file: {name})"
        if label.startswith("http") and len(label) > 60:
            return target if target.startswith("http") else label
        return label

    text = _IMAGE.sub(image, text)
    text = _LINK.sub(link, text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"</?mark>", "", text)
    return text


def _blocks(lines: list[str], offset: int) -> list[_Block]:
    blocks: list[_Block] = []
    i, n = 0, len(lines)

    def rows(first: int, stop: int, keep_blank: bool = True) -> list[tuple[int, str]]:
        return [(offset + k + 1, lines[k]) for k in range(first, stop) if keep_blank or lines[k].strip()]

    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        heading = _HEADING.match(line)
        if heading:
            blocks.append(_Block("heading", [(offset + i + 1, heading.group(2).strip())], len(heading.group(1))))
            i += 1
            continue
        fence = _FENCE.match(line)
        if fence:
            marker = fence.group(1)[:3]
            j = i + 1
            while j < n and not lines[j].strip().startswith(marker):
                j += 1
            j = min(j, n - 1)
            blocks.append(_Block("code", rows(i, j + 1)))
            i = j + 1
            continue
        if line.lstrip().startswith("|"):
            j = i
            while j < n and lines[j].lstrip().startswith("|"):
                j += 1
            blocks.append(_Block("table", rows(i, j)))
            i = j
            continue
        if _LIST_ITEM.match(line):
            j = i
            while j < n and (lines[j].strip() == "" and j + 1 < n and (_LIST_ITEM.match(lines[j + 1]) or lines[j + 1].startswith(("  ", "\t")))
                             or lines[j].strip() != "" and (_LIST_ITEM.match(lines[j]) or lines[j].startswith(("  ", "\t")) or j == i)):
                j += 1
            blocks.append(_Block("list", rows(i, j, keep_blank=False)))
            i = j
            continue
        if line.lstrip().startswith(">"):
            j = i
            while j < n and lines[j].lstrip().startswith(">"):
                j += 1
            blocks.append(_Block("quote", rows(i, j)))
            i = j
            continue
        j = i
        while j < n and lines[j].strip() and not _HEADING.match(lines[j]) and not _FENCE.match(lines[j]) \
                and not lines[j].lstrip().startswith("|"):
            j += 1
        j = max(j, i + 1)
        blocks.append(_Block("para", rows(i, j)))
        i = j
    return blocks


def _cleaned_rows(block: _Block, image_text: Callable[[str, str], str] | None) -> list[tuple[int, int, str]]:
    """The block as indexable text lines, each with the source lines it stands for: (first, last, text)."""
    if block.kind == "code":
        rows = [(num, num, line) for num, line in block.rows]      # code is kept exactly as written
    elif "\n".join(clean_inline(line) for _, line in block.rows) == clean_inline(block.text):
        # Cleaning line by line keeps the tie between text and source line. One source line can
        # become several (an image followed by the text read from it): they all cite that line.
        rows = [(num, num, part) for num, line in block.rows for part in clean_inline(line, image_text).split("\n")]
    else:
        # A link, image or comment runs across a line break, so the block has to be cleaned as one
        # piece of text; its lines can then no longer be told apart and each cites the whole block.
        rows = [(block.start, block.end, part) for part in clean_inline(block.text, image_text).split("\n")]
    while rows and not rows[0][2].strip():
        rows.pop(0)
    while rows and not rows[-1][2].strip():
        rows.pop()
    return rows


def _split_long(text: str, limit: int) -> list[str]:
    """One over-long line as parts no longer than ``limit``: whole sentences where they fit."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    parts: list[str] = []
    cur = ""
    for sentence in _SENTENCE_END.split(text):
        while len(sentence) > limit:      # a single unbroken run longer than the limit
            if cur:
                parts.append(cur)
                cur = ""
            parts.append(sentence[:limit])
            sentence = sentence[limit:]
        if not sentence:
            continue
        if cur and len(cur) + 1 + len(sentence) > limit:
            parts.append(cur)
            cur = sentence
        else:
            cur = f"{cur} {sentence}" if cur else sentence
    if cur:
        parts.append(cur)
    return parts


def _pack(kind: str, rows: list[tuple[int, int, str]], limit: int) -> list[_Piece]:
    """Turn a block's rows into pieces no longer than ``limit`` (whole lines first, then sentences)."""
    if sum(len(text) + 1 for _, _, text in rows) - 1 <= limit:
        return [_Piece(kind, "\n".join(text for _, _, text in rows),
                       min(first for first, _, _ in rows), max(last for _, last, _ in rows))]
    header = ""
    header_lines: tuple[int, int] | None = None
    if kind == "table" and len(rows) > 2 and _TABLE_RULE.match(rows[1][2]) \
            and len(rows[0][2]) + len(rows[1][2]) + 2 <= limit // 3:
        # Repeated on every part of the table. A header longer than that stays where it is, as
        # ordinary rows (split like any other long row), so no part can exceed the limit.
        header = rows[0][2] + "\n" + rows[1][2] + "\n"
        header_lines = (rows[0][0], rows[1][1])
        rows = rows[2:]
    budget = limit - len(header)
    pieces: list[_Piece] = []
    buf: list[tuple[int, int, str]] = []
    size = 0          # length of the lines in ``buf`` joined by newlines, plus one

    def emit() -> None:
        nonlocal buf, size
        if buf:
            start = min(first for first, _, _ in buf)
            end = max(last for _, last, _ in buf)
            if header_lines and not pieces:      # the first part of a table really does follow its header
                start = min(start, header_lines[0])
            pieces.append(_Piece(kind, header + "\n".join(text for _, _, text in buf), start, end))
        buf, size = [], 0

    def add(unit: tuple[int, int, str]) -> None:
        nonlocal size
        if buf and size + len(unit[2]) + 1 > budget:
            emit()
        buf.append(unit)
        size += len(unit[2]) + 1

    for first, last, text in rows:
        if len(text) <= budget:
            add((first, last, text))
        elif kind == "code":
            # Code is cut at exact character offsets (re-spacing it would change its string
            # literals); the first cut fills what is left of the current piece.
            at = 0
            while at < len(text):
                room = budget - size - 1 if buf else budget
                if room < 80:
                    emit()
                    room = budget
                add((first, last, text[at:at + room]))
                at += room
        else:
            for part in _split_long(text, budget):
                add((first, last, part))
    emit()
    return pieces


def _tail(text: str) -> str:
    """The end of a paragraph, carried along as the next chunk's ``lead``."""
    text = text.strip()
    if len(text) <= OVERLAP_CHARS:
        return text
    cut = text[-OVERLAP_CHARS:]
    space = cut.find(" ")
    return "…" + cut[space:] if space != -1 else cut


def chunk_markdown(body: str, *, line_offset: int = 0, image_text: Callable[[str, str], str] | None = None,
                   target: int = TARGET_CHARS, max_chars: int = MAX_CHARS, min_chars: int = MIN_CHARS) -> list[Chunk]:
    lines = [line[:-1] if line.endswith("\r") else line for line in body.split("\n")]
    blocks = _blocks(lines, line_offset)
    chunks: list[Chunk] = []
    path: list[tuple[int, str]] = []
    cur: list[_Piece] = []
    cur_size = 0
    cur_heading = ""
    carry = ""

    def heading_path() -> str:
        return " > ".join(text for _, text in path)

    def flush(by_size: bool) -> None:
        nonlocal cur, cur_size, carry
        new_section = False
        while cur and cur[-1].kind == "heading":    # a heading with nothing under it yet opens the next chunk
            cur.pop()
            new_section = True
        if cur:
            # Spaces at either end of code belong to it (indentation, or a string literal cut at the
            # edge of a piece), so code loses only blank lines there; prose is trimmed.
            text = "\n\n".join(piece.text for piece in cur)
            text = text.lstrip("\n") if cur[0].kind == "code" else text.lstrip()
            text = text.rstrip("\n") if cur[-1].kind == "code" else text.rstrip()
            if text.strip():
                chunks.append(Chunk(len(chunks), cur_heading, text, min(p.start for p in cur),
                                    max(p.end for p in cur), carry))
            # Context is carried into the next chunk only when a passage was cut for length.
            carry = _tail(cur[-1].text) if by_size and not new_section and cur[-1].kind == "para" else ""
        cur, cur_size = [], 0

    for block in blocks:
        if block.kind == "heading":
            title = clean_inline(block.text).strip()
            if cur_size >= min_chars:
                flush(False)
            while path and path[-1][0] >= block.level:
                path.pop()
            if title:
                path.append((block.level, title))
            if cur and title:
                # A short passage runs on under this heading: keep the heading where it stood, so
                # the text that follows is not read as part of the section before.
                cur.append(_Piece("heading", "#" * block.level + " " + title, block.start, block.end))
                cur_size += block.level + len(title) + 3
            elif not cur:
                cur_heading = heading_path()
                carry = ""      # context is not carried across the start of a section
            continue
        rows = _cleaned_rows(block, image_text)
        if not rows:
            continue
        for piece in _pack(block.kind, rows, max_chars):
            if cur and cur_size + len(piece.text) > max_chars:
                flush(True)
            if not cur:
                cur_heading = heading_path()
            cur.append(piece)
            cur_size += len(piece.text) + 2
            if cur_size >= target:
                flush(True)
    flush(False)

    # Fold a tiny trailing chunk into its predecessor when they share a heading.
    merged: list[Chunk] = []
    for chunk in chunks:
        if merged and len(chunk.text) < min_chars // 2 and merged[-1].heading == chunk.heading \
                and len(merged[-1].text) + 2 + len(chunk.text) <= max_chars:
            prev = merged[-1]
            merged[-1] = Chunk(prev.ord, prev.heading, prev.text + "\n\n" + chunk.text,
                               min(prev.start_line, chunk.start_line), max(prev.end_line, chunk.end_line), prev.lead)
        else:
            merged.append(Chunk(len(merged), chunk.heading, chunk.text, chunk.start_line, chunk.end_line, chunk.lead))
    return merged


def chunk_lines(text: str, *, lines_per_chunk: int = 90, overlap: int = 8, max_chars: int = 3200,
                heading: str = "") -> list[Chunk]:
    """Source code and other line-oriented text: windows of whole lines with a small overlap.

    A window holds up to ``lines_per_chunk`` lines and ``max_chars`` characters; consecutive windows
    share up to ``overlap`` lines, and never more than a quarter of the window, so that windows cut
    short by long lines still move on by most of their length.
    """
    if lines_per_chunk < 1 or max_chars < 1 or overlap < 0:
        raise ValueError("lines_per_chunk and max_chars must be at least 1, overlap at least 0")
    lines = split_lines(text)
    chunks: list[Chunk] = []
    start = covered = 0      # every line before ``covered`` is already in a chunk
    while start < len(lines):
        if len(lines[start]) > max_chars:
            # One enormous line (minified data): several chunks, all citing that line.
            for at in range(0, len(lines[start]), max_chars):
                part = lines[start][at:at + max_chars]
                if part.strip():
                    chunks.append(Chunk(len(chunks), heading, part, start + 1, start + 1))
            start += 1
            covered = start
            continue
        end = min(len(lines), start + lines_per_chunk)
        while end > start + 1 and sum(len(line) + 1 for line in lines[start:end]) > max_chars:
            end -= 1
        if end <= covered:       # only the overlap fits before the next long line: nothing new to add
            start = covered
            continue
        body = "\n".join(lines[start:end])
        if body.strip():
            chunks.append(Chunk(len(chunks), heading, body, start + 1, end))
        covered = end
        if end >= len(lines):
            break
        start = end - min(overlap, (end - start) // 4)
    return chunks


def csv_records(text: str) -> list[tuple[int, int, str]]:
    """Every non-blank record of a CSV file as (first line, last line, its text as written).

    A quoted cell can hold line breaks, so a record can span several lines. A file the csv module
    cannot read (for example, a field over its size limit) is taken line by line instead.
    """
    lines = split_lines(text)
    records: list[tuple[int, int, str]] = []
    try:
        reader = csv.reader(io.StringIO("\n".join(lines) + "\n", newline="\n"))
        start = 1
        for _ in reader:
            end = reader.line_num
            if end < start:           # a second record on the same line (a bare carriage return)
                continue
            raw = "\n".join(lines[start - 1:end])
            if raw.strip():
                records.append((start, end, raw))
            start = end + 1
    except csv.Error:
        return [(n, n, line) for n, line in enumerate(lines, 1) if line.strip()]
    return records


def chunk_csv(text: str, *, rows_per_chunk: int = 40, max_chunks: int = 30, max_chars: int = 2600,
              heading: str = "") -> tuple[list[Chunk], int]:
    """Spreadsheet exports: header row repeated on every chunk. Returns (chunks, rows left out)."""
    if rows_per_chunk < 1 or max_chunks < 1 or max_chars < 8:
        raise ValueError("rows_per_chunk and max_chunks must be at least 1, max_chars at least 8")
    numbered = csv_records(text)
    if not numbered:
        return [], 0
    (header_line, header_end, header), rows = numbered[0], numbered[1:]
    chunks: list[Chunk] = []

    def add(body: str, first: int, last: int) -> bool:
        if len(chunks) >= max_chunks:
            return False
        chunks.append(Chunk(len(chunks), heading, body, first, last))
        return True

    shown = header
    if len(header) > max_chars // 2 or not rows:
        # A header too long to repeat (or with nothing under it): indexed whole, in parts, once;
        # only its beginning is repeated above the rows.
        for at in range(0, len(header), max_chars):
            if not add(header[at:at + max_chars], header_line, header_end):
                return chunks, len(rows)
        shown = header[: max_chars // 2] + " …"
    room = max_chars - len(shown) - 1      # for the rows of one chunk, below the header
    index = 0
    while index < len(rows):
        end = min(len(rows), index + rows_per_chunk)
        while end > index + 1 and sum(len(row) + 1 for _, _, row in rows[index:end]) - 1 > room:
            end -= 1
        body = "\n".join(row for _, _, row in rows[index:end])
        first = header_line if index == 0 and shown == header else rows[index][0]
        for at in range(0, len(body), room):      # more than one part only for a single enormous row
            if not add(shown + "\n" + body[at:at + room], first, rows[end - 1][1]):
                return chunks, len(rows) - index   # a row only partly indexed counts as left out
        index = end
    return chunks, 0
