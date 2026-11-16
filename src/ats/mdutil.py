"""Small Markdown helpers shared by the renderer and the catalog."""

from __future__ import annotations

from urllib.parse import quote

import yaml


def md_path(path: str) -> str:
    """Relative link destination that is safe in any Markdown renderer (spaces, commas, parentheses)."""
    return quote(path, safe="/._-~")


def front_matter(data: dict) -> str:
    clean = {k: v for k, v in data.items() if v not in (None, "", [], {})}
    return "---\n" + yaml.safe_dump(clean, sort_keys=False, allow_unicode=True, width=10000).strip() + "\n---\n"
