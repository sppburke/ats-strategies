"""Reading text files the same way everywhere, so a line number means the same line everywhere."""

from __future__ import annotations


def decode_text(data: bytes) -> str:
    """Decode a text file of unknown encoding: UTF-8 (with or without a BOM), UTF-16 when it starts
    with its byte-order mark, else cp1252 (Windows "ANSI", which is what is left in practice).

    UTF-16 is never guessed without the mark: any even number of bytes decodes as UTF-16, so
    "café" in cp1252 would come out as two unrelated characters.
    """
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        try:
            return data.decode("utf-16")
        except UnicodeError:
            pass
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def looks_binary(data: bytes) -> bool:
    """NUL bytes near the start, unless the file announces itself as UTF-16."""
    return b"\x00" in data[:4096] and not data.startswith((b"\xff\xfe", b"\xfe\xff"))


def split_lines(text: str) -> list[str]:
    """The physical lines of a file, as citations number them (line 1 is ``[0]``).

    Split on LF only, with the CR of a CRLF pair dropped. ``str.splitlines`` would also break at
    form feeds and other separators, and then the numbers would not match an editor's.
    """
    lines = text.split("\n")
    if lines and lines[-1] == "":   # a final newline ends the last line, it does not start another
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]
