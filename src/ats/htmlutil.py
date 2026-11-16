"""Shared helpers for reading Substack post HTML (used by both sync and render)."""

from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from dataclasses import dataclass
from urllib.parse import parse_qs, unquote, urlsplit

from bs4 import BeautifulSoup, Tag

IMAGE_CT_EXT = {
    "image/png": ".png", "image/jpeg": ".jpg", "image/jpg": ".jpg", "image/gif": ".gif",
    "image/webp": ".webp", "image/bmp": ".bmp", "image/svg+xml": ".svg", "image/avif": ".avif",
    "image/tiff": ".tiff", "image/x-icon": ".ico",
}
_KNOWN_IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".avif", ".tiff", ".ico"}


def soup_of(body_html: str) -> BeautifulSoup:
    return BeautifulSoup(body_html or "", "lxml")


def slugify(text: str, max_len: int = 80) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()
    return text[:max_len].strip("-") or "untitled"


def data_attrs(tag: Tag) -> dict:
    raw = tag.get("data-attrs")
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except (TypeError, ValueError):
        try:
            value = json.loads(html.unescape(raw))
        except (TypeError, ValueError):
            return {}
    return value if isinstance(value, dict) else {}


def unwrap_cdn(url: str) -> str:
    """substackcdn.com/image/fetch/<transforms>/<percent-encoded original> -> original URL."""
    if not url:
        return url
    parts = urlsplit(url)
    if parts.netloc in ("substackcdn.com", "cdn.substack.com") and parts.path.startswith("/image/fetch/"):
        m = re.search(r"/(https?%3A%2F%2F.+)$", parts.path, re.I)
        if m:
            return unquote(m.group(1))
        m = re.search(r"/(https?://.+)$", url)
        if m:
            return m.group(1)
    return url


def image_key(url: str | None) -> str:
    """Identity of an image across the archive: its original URL with any CDN wrapper removed.

    The same picture is referenced as a bare S3 URL in ``data-attrs`` and as a
    ``substackcdn.com/image/fetch/...`` wrapper in ``cover_image``; both must map to one file.
    """
    return unwrap_cdn((url or "").strip())


@dataclass(frozen=True)
class ImageRef:
    src: str          # canonical original URL (S3 / unsplash / …)
    fallback: str     # URL as it appeared in the HTML (usually the CDN wrapper)
    alt: str = ""
    title: str = ""


def iter_image_refs(soup: BeautifulSoup) -> list[ImageRef]:
    refs: list[ImageRef] = []
    seen: set[str] = set()

    def add(src: str, fallback: str, alt: str = "", title: str = "") -> None:
        src = (src or "").strip()
        if not src or src.startswith("data:") or src in seen:
            return
        seen.add(src)
        refs.append(ImageRef(src=src, fallback=fallback or src, alt=alt or "", title=title or ""))

    for img in soup.find_all("img"):
        attrs = data_attrs(img)
        raw_src = img.get("src") or ""
        add(image_key(attrs.get("src") or raw_src), raw_src, attrs.get("alt") or img.get("alt") or "",
            attrs.get("title") or img.get("title") or "")
    for gal in soup.select("div.image-gallery-embed"):
        for item in (data_attrs(gal).get("gallery") or {}).get("images") or []:
            add(image_key(item.get("src") or ""), item.get("src") or "")
    return refs


_WINDOWS_DEVICES = re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?$", re.I)


def not_a_device_name(name: str) -> str:
    """``name``, changed if Windows reserves it (CON.png, NUL.cs …): such a file cannot be created there."""
    return "_" + name if _WINDOWS_DEVICES.match(name) else name


def image_basename(src: str, content_type: str | None = None, unique: bool = False) -> str:
    """Stable local filename for an image URL. ``unique`` adds a digest of the whole address, for the
    rare post that shows two different images with the same file name."""
    src = image_key(src)
    parts = urlsplit(src)
    name = unquote(parts.path.rsplit("/", 1)[-1])
    stem, dot, ext = name.rpartition(".")
    ext = ("." + ext.lower()) if dot else ""
    if not dot:
        stem = name
    if ext not in _KNOWN_IMAGE_EXT:
        stem, ext = name, ""
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-.")[:90]
    if not stem or parts.query or unique:
        # Query-addressed images (unsplash crops) need the query in the identity.
        digest = hashlib.sha1(src.encode("utf-8")).hexdigest()[:10]
        stem = f"{stem or 'image'}-{digest}"
    if not ext:
        ext = IMAGE_CT_EXT.get((content_type or "").lower(), ".img")
    if ext == ".jpeg":
        ext = ".jpg"
    return not_a_device_name(stem + ext)


# ----------------------------------------------------------------------------- links
@dataclass(frozen=True)
class GoogleRef:
    kind: str   # gdrive | gsheet | gslides | gdoc | gfolder
    id: str
    url: str

    @property
    def key(self) -> str:
        return f"{self.kind}:{self.id}"


_ID = r"([A-Za-z0-9_-]{20,})"


def parse_google_ref(url: str) -> GoogleRef | None:
    url = html.unescape(url or "")
    parts = urlsplit(url)
    host, path = parts.netloc.lower(), parts.path
    if host in ("drive.google.com", "drive.usercontent.google.com"):
        m = re.search(rf"/file/d/{_ID}", path)
        if m:
            return GoogleRef("gdrive", m.group(1), url)
        m = re.search(rf"/folders/{_ID}", path)
        if m:
            return GoogleRef("gfolder", m.group(1), url)
        qid = parse_qs(parts.query).get("id")
        if qid and re.fullmatch(_ID, qid[0]):
            return GoogleRef("gdrive", qid[0], url)
    if host == "docs.google.com":
        for seg, kind in (("spreadsheets", "gsheet"), ("presentation", "gslides"), ("document", "gdoc")):
            m = re.search(rf"/{seg}/d/{_ID}", path)
            if m:
                return GoogleRef(kind, m.group(1), url)
    return None


def iter_links(soup: BeautifulSoup) -> list[tuple[str, str]]:
    """(href, link text) for every anchor, plus Substack button widgets."""
    out: list[tuple[str, str]] = []
    for a in soup.find_all("a", href=True):
        out.append((a["href"], a.get_text(" ", strip=True)))
    for btn in soup.select("p.button-wrapper"):
        attrs = data_attrs(btn)
        if attrs.get("url"):
            out.append((attrs["url"], attrs.get("text") or ""))
    return out


def visible_word_count(body_html: str) -> int:
    text = re.sub(r"<[^>]+>", " ", body_html or "")
    return len(html.unescape(text).split())
