"""What a citation promises: ``path:start-end`` names real lines, and the passage came from them."""

from __future__ import annotations

import re

from ats.rag.chunk import chunk_csv, chunk_lines, chunk_markdown, clean_inline, split_front_matter
from ats.rag.textio import decode_text, split_lines


def _norm(text: str) -> str:
    return " ".join(text.split())


def _explained(chunk, source_lines: list[str]) -> list[str]:
    """Lines of the chunk that the cited source lines do not account for."""
    window = " \n ".join(_norm(clean_inline(line)) for line in source_lines[chunk.start_line - 1:chunk.end_line])
    missing = []
    for line in chunk.text.split("\n"):
        probe = _norm(line.lstrip("#")) if line.startswith("#") else _norm(line)
        if probe and probe not in window:
            missing.append(line)
    return missing


def test_text_read_from_an_image_is_cited_at_the_image():
    body = "Intro paragraph.\n\n![Results table](images/results.png)\n\nClosing paragraph.\n"
    ocr = "\n".join(f"Row {n}: net profit {n * 1000} profit factor 1.{n:02d} trades {n * 7}" for n in range(1, 120))

    chunks = chunk_markdown(body, image_text=lambda target, alt: f"(text in image) {ocr}")

    lines = body.split("\n")
    assert len(chunks) > 2                      # the recognised text is long enough to be split
    for chunk in chunks:
        assert 1 <= chunk.start_line <= chunk.end_line <= len(lines)
    of_image = [c for c in chunks if "net profit" in c.text]
    assert of_image and {(c.start_line, c.end_line) for c in of_image if "Intro" not in c.text and "Closing" not in c.text} == {(3, 3)}
    assert "Row 119:" in chunks[-1].text and chunks[-1].end_line == 5


def test_the_overlap_is_context_not_part_of_the_cited_text():
    paragraphs = [f"Paragraph {n} opens here. " + f"Sentence about setup {n}. " * 28 for n in range(12)]
    body = "\n\n".join(paragraphs) + "\n"
    lines = body.split("\n")

    chunks = chunk_markdown(body)

    assert len(chunks) > 4
    for before, chunk in zip(chunks, chunks[1:]):
        assert chunk.lead and before.text.endswith(chunk.lead.lstrip("…"))
        assert not _explained(chunk, lines)
        assert chunk.start_line > before.end_line        # ranges do not reach back into the passage before


def test_a_long_table_repeats_its_header_and_cites_the_rows():
    header = "| # | Strategy | Introduced |\n|---|---|---|\n"
    rows = [f"| {n} | Strategy {n} with a fairly long descriptive name to fill the row | 2023-01-{n % 28 + 1:02d} |" for n in range(1, 90)]
    body = "# Catalog\n\nAll strategies.\n\n" + header + "\n".join(rows) + "\n\nFooter text.\n"
    lines = body.split("\n")

    parts = [c for c in chunk_markdown(body) if "| Strategy" in c.text]

    assert len(parts) > 2
    assert all("| # | Strategy | Introduced |\n|---|---|---|" in c.text for c in parts)
    assert parts[0].start_line <= 5 <= parts[0].end_line  # the header's own line: it is adjacent to the first rows
    assert lines[4] == "| # | Strategy | Introduced |"
    assert len(parts) > 3
    for part in parts[1:-1]:                              # the last part also takes in the footer paragraph
        cited = lines[part.start_line - 1:part.end_line]
        assert all(line.startswith("| ") and "Strategy" in line for line in cited) and "---" not in cited[0]
        data = [l for l in part.text.split("\n")[2:] if l.startswith("|")]
        assert data == cited                             # exactly the rows the range names


def test_spreadsheet_rows_keep_their_line_numbers_across_blank_lines():
    text = "date,net\r\n\r\n2024-01-01,10\r\n\r\n\r\n2024-01-02,20\r\n2024-01-03,30\r\n"
    chunks, left_out = chunk_csv(text, rows_per_chunk=1)
    assert left_out == 0
    assert [(c.start_line, c.end_line) for c in chunks] == [(1, 3), (6, 6), (7, 7)]
    assert chunks[1].text == "date,net\n2024-01-02,20" and "\r" not in "".join(c.text for c in chunks)


def test_an_enormous_spreadsheet_row_is_split_not_cut_off():
    text = "id,blob\n1," + "x" * 9000 + "TAIL_SENTINEL\n2,short\n"
    chunks, left_out = chunk_csv(text, max_chars=2600)
    assert left_out == 0 and any("TAIL_SENTINEL" in c.text for c in chunks) and any("2,short" in c.text for c in chunks)


def test_a_short_section_keeps_its_heading_inside_the_passage():
    body = "# A\n\nshort\n\n## B\n\nbody B\n\n## C\n\nbody C\n"
    (chunk,) = chunk_markdown(body)
    assert chunk.heading == "A"
    assert chunk.text == "short\n\n## B\n\nbody B\n\n## C\n\nbody C"
    assert (chunk.start_line, chunk.end_line) == (3, 11)


def test_a_heading_is_never_left_dangling_at_the_end_of_a_passage():
    big = "Sentence about the range bars. " * 70
    body = f"# Post\n\nshort lead-in\n\n## Renko Vs. Range\n\n{big}\n\n## Next\n\nmore text here\n"
    chunks = chunk_markdown(body)
    assert not any(c.text.rstrip().endswith("Renko Vs. Range") for c in chunks)
    renko = next(c for c in chunks if "range bars" in c.text)
    assert renko.heading == "Post > Renko Vs. Range" and not renko.lead     # nothing carried across a section start
    assert all(c.start_line <= c.end_line for c in chunks)


def test_code_fences_are_indexed_exactly_as_written():
    body = "Use this:\n\n```csharp\nvar v = funcs[0](x); // see [docs](http://example.com)\n<!-- kept -->\n```\n"
    (chunk,) = chunk_markdown(body)
    assert "funcs[0](x); // see [docs](http://example.com)" in chunk.text and "<!-- kept -->" in chunk.text


def test_a_link_wrapped_over_two_lines_cites_its_whole_block():
    items = [f"- item {n} " + "word " * 30 for n in range(1, 9)]
    items[3] = "- see the post: [Mudder Report\\\n  Analysis](https://example.com/p/x) for more " + "word " * 30
    body = "Before.\n\n" + "\n".join(items) + "\n"
    chunks = chunk_markdown(body, target=300, max_chars=400, min_chars=50)
    text = "\n".join(c.text for c in chunks)
    assert "Analysis for more" in text and "https://example.com" not in text and "[Mudder" not in text
    # the list could only be cleaned as one piece of text, so each part of it cites the whole list
    assert len(chunks) > 2 and {(c.start_line, c.end_line) for c in chunks[1:]} == {(3, 11)}


def test_list_items_after_blank_lines_keep_their_own_line_numbers():
    items = [f"- item {n} " + "word " * 60 for n in range(1, 13)]
    body = "\n\n".join(items) + "\n"          # a loose list: a blank line between items
    lines = body.split("\n")
    chunks = chunk_markdown(body)
    assert len(chunks) > 1
    for chunk in chunks:
        assert not _explained(chunk, lines)
        assert lines[chunk.start_line - 1].startswith("- item") and lines[chunk.end_line - 1].startswith("- item")


def test_windows_line_endings_do_not_change_text_or_numbering():
    raw = "---\r\ntitle: Test\r\ndate: 2024-01-02\r\n---\r\n# H\r\n\r\nbody line\r\n"
    meta, body, offset = split_front_matter(raw)
    assert meta["title"] == "Test" and offset == 4
    (chunk,) = chunk_markdown(body, line_offset=offset)
    assert chunk.text == "body line" and (chunk.start_line, chunk.end_line) == (7, 7)
    assert split_lines(raw)[6] == "body line"

    code = chunk_lines("int a = 1;\r\nint b = 2;\r\n")
    assert code[0].text == "int a = 1;\nint b = 2;" and (code[0].start_line, code[0].end_line) == (1, 2)


def test_form_feeds_do_not_start_new_lines():
    text = "page one\n\x0cpage two\nlast\n"
    assert split_lines(text) == ["page one", "\x0cpage two", "last"]      # three lines, as an editor shows them
    assert len(text.splitlines()) == 4                                     # what must not be used for numbering


def test_utf16_text_is_decoded_like_any_other():
    data = "// Strategy\nSetStopLoss(40);\n".encode("utf-16")
    assert split_lines(decode_text(data)) == ["// Strategy", "SetStopLoss(40);"]


def test_one_enormous_line_is_indexed_whole():
    chunks = chunk_lines("first\n" + "x" * 7000 + "TAIL_SENTINEL\nlast\n", max_chars=3200)
    assert any("TAIL_SENTINEL" in c.text for c in chunks)
    assert {(c.start_line, c.end_line) for c in chunks if "x" * 50 in c.text} == {(2, 2)}
    assert chunks[0].text == "first" and chunks[-1].text == "last" and chunks[-1].start_line == 3
    assert all(len(c.text) <= 3200 for c in chunks)


def test_long_lines_do_not_multiply_into_overlapping_windows():
    lines = [f"// line {n} " + "y" * 1000 for n in range(1, 41)]       # three such lines fill a window
    chunks = chunk_lines("\n".join(lines) + "\n", max_chars=3200)
    covered = set()
    for chunk in chunks:
        covered.update(range(chunk.start_line, chunk.end_line + 1))
        assert chunk.text == "\n".join(lines[chunk.start_line - 1:chunk.end_line])
    assert covered == set(range(1, 41))
    assert len(chunks) <= 20                                           # not one window per line


def test_every_passage_of_a_mixed_document_is_accounted_for():
    table = "| a | b |\n|---|---|\n" + "\n".join(f"| {n} | value {n} |" for n in range(40))
    body = "\n\n".join([
        "# Title", "Opening paragraph with a [link](https://example.com/x) and *emphasis*.",
        "## Lists", "\n".join(f"{n}. step number {n} of the setup" for n in range(1, 30)),
        "## Quote", "> quoted line one\n> quoted line two",
        "## Table", table,
        "## Long", " ".join(f"Sentence number {n} of a very long paragraph." for n in range(200)),
        "### Deep", "final words",
    ]) + "\n"
    lines = body.split("\n")
    chunks = chunk_markdown(body)
    assert [c.ord for c in chunks] == list(range(len(chunks)))
    for chunk in chunks:
        assert 1 <= chunk.start_line <= chunk.end_line <= len(lines)
        unexplained = [l for l in _explained(chunk, lines) if not re.match(r"^\|( a \| b |---)", l)]   # repeated table header
        assert not unexplained, (chunk.ord, unexplained[:2])
    text = "\n".join(c.text for c in chunks)
    assert "Sentence number 199 of" in text and "final words" in text and "| 39 | value 39 |" in text
