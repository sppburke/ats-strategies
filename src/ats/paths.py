"""Repository layout. Every other module asks this one where things live."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PUBLICATION_HOST = "automatedtradingstrategies.substack.com"
PUBLICATION_URL = f"https://{PUBLICATION_HOST}"


def find_root(start: Path | None = None) -> Path:
    """Locate the repo root: $ATS_ROOT, else the nearest ancestor holding pyproject.toml + src/ats."""
    env = os.environ.get("ATS_ROOT")
    if env:
        return Path(env).resolve()
    here = (start or Path.cwd()).resolve()
    for cand in (here, *here.parents):
        if (cand / "pyproject.toml").is_file() and (cand / "src" / "ats").is_dir():
            return cand
    # Fall back to the checkout this file lives in (src/ats/paths.py -> repo root).
    return Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Layout:
    root: Path

    # --- human-readable archive ---
    @property
    def content(self) -> Path:
        return self.root / "content"

    @property
    def downloads(self) -> Path:
        return self.root / "downloads"

    @property
    def strategies(self) -> Path:
        return self.root / "strategies"

    @property
    def forwardtest(self) -> Path:
        return self.root / "forwardtest"

    # --- machine data ---
    @property
    def data(self) -> Path:
        return self.root / "data"

    @property
    def raw(self) -> Path:
        return self.data / "raw"

    @property
    def raw_posts(self) -> Path:
        return self.raw / "posts"

    @property
    def raw_comments(self) -> Path:
        return self.raw / "comments"

    @property
    def raw_site(self) -> Path:
        return self.raw / "site"

    @property
    def raw_media(self) -> Path:
        return self.raw / "media"

    @property
    def raw_polls(self) -> Path:
        return self.raw / "polls"

    @property
    def raw_forwardtest(self) -> Path:
        return self.raw / "forwardtest"

    @property
    def manifests(self) -> Path:
        return self.data / "manifests"

    @property
    def large_media(self) -> Path:
        return self.root / "large-media"

    # --- retrieval index ---
    @property
    def rag_index(self) -> Path:
        return self.root / "rag" / "index"

    def rel(self, path: Path) -> str:
        """Repo-relative POSIX path (used in manifests so they are machine-independent)."""
        return path.resolve().relative_to(self.root.resolve()).as_posix()


def layout(root: Path | None = None) -> Layout:
    return Layout(root or find_root())
