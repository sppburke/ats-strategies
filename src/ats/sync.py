"""Download everything the recorded session is entitled to read.

Steps (each is idempotent and resumable; ``--force`` re-fetches):

  site       publication metadata, sections, navigation, About page, sitemap
  posts      every post + standalone page, as sanitised raw JSON
  wayback    posts the site no longer lists or has deleted, via the Internet Archive
  comments   full comment trees
  extras     polls, media-upload metadata, podcast/audio/video transcripts
  images     every image referenced by a post (original bytes where reachable)
  media      podcast audio, embedded audio and video files
  downloads  Google Drive files / Sheets / Slides / Docs linked from posts and comments

Raw API payloads land in ``data/raw``; binary assets land next to the post they belong
to (``content/<section>/<date>-<slug>/…``) or in ``downloads/``. ``ats render`` then turns
the raw payloads into Markdown without touching the network.
"""

from __future__ import annotations

import concurrent.futures as cf
import csv
from glob import escape as glob_escape
import gzip
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import threading
import zipfile
import zlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable
from urllib.parse import quote, unquote, urlencode, urlsplit

from .htmlutil import (
    IMAGE_CT_EXT,
    GoogleRef,
    ImageRef,
    data_attrs,
    image_basename,
    image_key,
    iter_image_refs,
    iter_links,
    not_a_device_name,
    parse_google_ref,
    slugify,
    soup_of,
    visible_word_count,
)
from .http import Client, HttpError, NetworkDown, strip_url_queries
from .paths import PUBLICATION_HOST, Layout
from .session import Session
from .substack import NotEntitled, Substack, count_comments, sanitize_comment, scrub

ALL_STEPS = ("site", "posts", "wayback", "comments", "extras", "images", "media", "downloads")
MAX_DELISTED_AT_ONCE = 12   # more held posts than this missing from the listings at once is not believed

# Files above this are kept out of git (GitHub rejects blobs over 100 MB).
MAX_GIT_BYTES = 95 * 1024 * 1024
MAX_IMAGE_BYTES = 80 * 1024 * 1024
MAX_DOWNLOAD_BYTES = 2 * 1024 * 1024 * 1024

PUB_KEYS = (
    "id", "name", "subdomain", "custom_domain", "base_url", "hero_text", "author_id", "author_name",
    "author_bio", "author_handle", "author_photo_url", "copyright", "created_at", "language",
    "logo_url", "cover_photo_url", "podcast_enabled", "community_enabled", "type",
)
SECTION_KEYS = ("id", "name", "slug", "description", "logo_url", "is_podcast", "created_at")
PEOPLE_KEYS = ("id", "name", "bio", "handle", "photo_url", "role")
POLL_KEYS = ("id", "question", "description", "audience", "options", "published_at", "total_votes", "votes_hidden")

LISTING_CHANGE_KEYS = ("title", "subtitle", "wordcount", "audience", "section_id", "post_date")

# Text-like members worth extracting from strategy archives so they are searchable.
TEXT_EXTS = {
    ".cs", ".xml", ".txt", ".md", ".json", ".csv", ".tsv", ".py", ".ipynb", ".sql", ".ini", ".cfg",
    ".yaml", ".yml", ".toml", ".js", ".ts", ".html", ".htm", ".css", ".sh", ".bat", ".ps1", ".xaml",
    ".config", ".csproj", ".sln", ".mq4", ".mq5", ".mqh", ".pine", ".el", ".eld", ".afl", ".r", ".m",
    ".log", ".rtf", ".properties", ".template",
}
MAX_MEMBER_BYTES = 25 * 1024 * 1024
MAX_EXTRACT_TOTAL = 400 * 1024 * 1024
MAX_EXTRACT_MEMBERS = 5000

_IMAGE_MAGIC = (
    (b"\x89PNG\r\n\x1a\n", "image/png"), (b"\xff\xd8\xff", "image/jpeg"), (b"GIF87a", "image/gif"),
    (b"GIF89a", "image/gif"), (b"BM", "image/bmp"), (b"<svg", "image/svg+xml"), (b"<?xml", "image/svg+xml"),
)


# --------------------------------------------------------------------------- small utilities
def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path, default=None):
    if not path.is_file():
        return default
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1, sort_keys=False)
        fh.write("\n")
    os.replace(tmp, path)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_filename(name: str, fallback: str = "file") -> str:
    name = unquote(name or "").replace("\\", "/").rsplit("/", 1)[-1]
    name = re.sub(r"[\x00-\x1f\x7f<>:\"|?*]+", "_", name).strip(" .")
    if len(name) > 150:
        stem, dot, ext = name.rpartition(".")
        name = (stem[: 150 - len(ext) - 1] + "." + ext) if dot and len(ext) <= 8 else name[:150]
    return not_a_device_name(name) or fallback


def is_safe_component(name) -> bool:
    """True for a string that can only ever name one entry directly inside a directory.

    It must also be its own file name: two addresses that ``safe_filename`` would turn into the
    same name ("a?b" and "a*b") could otherwise overwrite one another.
    """
    return (isinstance(name, str) and 0 < len(name) <= 200 and name not in (".", "..")
            and not name.startswith(".") and not re.search(r"[\x00-\x1f\x7f/\\:]", name)
            and safe_filename(name) == name)


def resolve_alias(slug: str, aliases: dict[str, str]) -> str:
    """The current address of a post renamed once or several times (a loop of renames stops)."""
    seen = {slug}
    while slug in aliases and aliases[slug] not in seen:
        slug = aliases[slug]
        seen.add(slug)
    return slug


def keeps_more(stored: dict | None, new_entitlement: str) -> bool:
    """True when the copy already held is the whole post and the one just received is not.

    A post can be moved to a tier this subscription does not include, and a session can expire
    in the middle of a run; in both cases the site answers with the public preview only. The
    complete copy is what the archive is for, so it is never replaced by less.
    """
    return ((stored or {}).get("_archive") or {}).get("entitlement") == "full" and new_entitlement != "full"


def content_disposition_filename(header: str | None) -> str | None:
    if not header:
        return None
    m = re.search(r"filename\*\s*=\s*(?:UTF-8|utf-8)''([^;]+)", header)
    if m:
        return unquote(m.group(1).strip().strip('"'))
    m = re.search(r'filename\s*=\s*"((?:[^"\\]|\\.)*)"', header)
    if m:
        raw = m.group(1).replace('\\"', '"')
        try:  # servers send UTF-8 bytes that the stdlib decodes as latin-1
            return raw.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return raw
    m = re.search(r"filename\s*=\s*([^;]+)", header)
    return m.group(1).strip() if m else None


def sniff_image(path: Path) -> str | None:
    with path.open("rb") as fh:
        head = fh.read(16)
    for magic, ctype in _IMAGE_MAGIC:
        if head.startswith(magic):
            return ctype
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "image/webp"
    if head[4:12] in (b"ftypavif", b"ftypavis"):
        return "image/avif"
    return None


def sniff_media(path: Path) -> str | None:
    """File extension judged from the first bytes of an audio/video file."""
    with path.open("rb") as fh:
        head = fh.read(16)
    if head[:3] == b"ID3" or head[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return ".mp3"
    if head[4:8] == b"ftyp":
        return ".m4a" if head[8:12] in (b"M4A ", b"M4B ") else ".mp4"
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return ".wav"
    if head[:4] == b"OggS":
        return ".ogg"
    if head[:4] == b"\x1aE\xdf\xa3":
        return ".webm"
    return None


def post_dirname(post: dict) -> str:
    slug = post["slug"]
    if not is_safe_component(slug):
        raise ValueError(f"post address is not usable as a folder name: {slug!r}")
    date = (post.get("post_date") or "")[:10]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        date = "0000-00-00"
    return f"{date}-{slug}"


def section_dirname(post: dict, sections_by_id: dict[int, dict]) -> str:
    if post.get("type") == "page":
        return "pages"
    section = sections_by_id.get(post.get("section_id"))
    if section:
        return slugify(section["name"])
    if post.get("type") == "podcast":
        return "podcast"
    return "newsletter"


WAYBACK_HOST = "web.archive.org"
MAX_SNAPSHOTS_PER_POST = 6
_SNAPSHOT_PAYLOADS = (
    (re.compile(r'<script type="application/json" id="preloads-json">(.*?)</script>', re.S), False),
    (re.compile(r'window\._preloads\s*=\s*JSON\.parse\((".*?")\)\s*;?\s*</script>', re.S), True),
    (re.compile(r'window\._preloads\s*=\s*(\{.*?\})\s*;?\s*</script>', re.S), False),
)


def post_from_snapshot(page: str) -> dict | None:
    """The post payload embedded in a saved copy of a post page (all three page generations)."""
    for pattern, double_encoded in _SNAPSHOT_PAYLOADS:
        m = pattern.search(page)
        if not m:
            continue
        data = None
        for text in (m.group(1), html.unescape(m.group(1))):   # some generations HTML-escape the JSON
            try:
                data = json.loads(text)
                if double_encoded:
                    data = json.loads(data)
                break
            except (ValueError, TypeError):
                data = None
        post = data.get("post") if isinstance(data, dict) else None
        if isinstance(post, dict) and post.get("slug") and post.get("id"):
            return post
    return None


def spread(items: list, limit: int) -> list:
    """At most ``limit`` items: both ends plus evenly spaced ones in between, order kept."""
    if len(items) <= limit:
        return list(items)
    picks = sorted({round(i * (len(items) - 1) / (limit - 1)) for i in range(limit)})
    return [items[i] for i in picks]


def entitlement(post: dict) -> str:
    """full | preview | empty — judged from how much of the advertised word count came back."""
    body = post.get("body_html") or ""
    wordcount = post.get("wordcount") or 0
    if not body.strip():
        return "empty" if wordcount <= 5 else "preview"
    if post.get("audience") == "everyone":
        return "full"
    # Whole posts come back with 94% or more of the advertised words (measured over this archive),
    # previews with far fewer; below 20 words the two counts are too coarse to compare.
    if wordcount >= 20 and visible_word_count(body) < 0.7 * wordcount:
        return "preview"
    return "full"


def post_changed(stored: dict | None, brief: dict | None, lastmod: str | None) -> bool:
    """Does the stored copy of a post have to be fetched again?

    The archive listing shows a change of title, length, audience, section or date. The sitemap's
    ``lastmod`` (the day of the last edit; it equals ``updated_at`` in the post payload) shows the
    edits the listing cannot. An edit made on the day the copy was fetched cannot be told apart
    from the copy, so such a post is read once more.
    """
    if stored is None:
        return True
    arch = stored.get("_archive") or {}
    if arch.get("unlisted") or arch.get("source") == "wayback":
        return True   # it is listed now: replace the unlisted or recovered copy
    if arch.get("entitlement") in ("preview", "empty"):
        return True   # one request: the subscription may cover the whole post by now
    if brief is not None and any(stored.get(k) != brief.get(k) for k in LISTING_CHANGE_KEYS):
        return True
    if lastmod:
        have = (stored.get("updated_at") or "")[:10]
        if (have and lastmod > have) or lastmod >= (arch.get("fetched_at") or "")[:10]:
            return True
    return False


# --------------------------------------------------------------------------- post-processing of downloads
def extract_text_sources(zip_path: Path, out_dir: Path, skipped: list[str] | None = None) -> list[str]:
    """Extract only text-like members, defensively (no absolute paths, no traversal, size caps).

    ``skipped`` collects the names of members that could not be unpacked (damaged, encrypted).
    """
    extracted: list[str] = []
    total = 0
    try:
        zf = zipfile.ZipFile(zip_path)
    except (zipfile.BadZipFile, OSError):
        return extracted
    with zf:
        taken: set[str] = set()
        for i, info in enumerate(zf.infolist()):
            if i >= MAX_EXTRACT_MEMBERS:
                break
            if info.is_dir():
                continue
            name = info.filename.replace("\\", "/")
            parts = [p for p in name.split("/") if p not in ("", ".")]
            if not parts or name.startswith("/") or any(p == ".." for p in parts) or ":" in parts[0]:
                continue
            ext = os.path.splitext(parts[-1])[1].lower()
            if ext not in TEXT_EXTS or info.file_size > MAX_MEMBER_BYTES:
                continue
            total += info.file_size
            if total > MAX_EXTRACT_TOTAL:
                break
            target = out_dir.joinpath(*[safe_filename(p) for p in parts])
            if out_dir.resolve() not in target.resolve().parents:
                continue
            rel = target.relative_to(out_dir).as_posix()
            plain = target
            for attempt in range(1, 1000):
                if rel.lower() not in taken:
                    break
                # Two members whose names differ only in characters (or case) a filesystem cannot keep
                # apart, or one name used twice: a digest of the name, then a count, tells them apart.
                digest = hashlib.sha1(name.encode("utf-8", "replace")).hexdigest()[:8]
                suffix = f"-{digest}" if attempt == 1 else f"-{digest}-{attempt}"
                target = plain.with_name(f"{plain.stem}{suffix}{plain.suffix}")
                rel = target.relative_to(out_dir).as_posix()
            if rel.lower() in taken:          # every alternative name is in use as well
                if skipped is not None:
                    skipped.append(name)
                continue
            part = target.with_name(target.name + ".part")
            try:
                # A member can need a folder where an earlier member left a file ("a.cs", then "a.cs/b.cs").
                target.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info) as src, part.open("wb") as dst:
                    shutil.copyfileobj(src, dst, length=1 << 16)
                os.replace(part, target)
            except (zipfile.BadZipFile, RuntimeError, NotImplementedError, zlib.error, EOFError, OSError):
                if part.parent.is_dir():
                    part.unlink(missing_ok=True)   # damaged or encrypted member; the zip itself is kept
                if skipped is not None:
                    skipped.append(name)
                continue
            taken.add(rel.lower())
            extracted.append(rel)
    return sorted(extracted)


def zip_listing(zip_path: Path) -> list[dict]:
    try:
        with zipfile.ZipFile(zip_path) as zf:
            return [{"name": i.filename.replace("\\", "/"), "bytes": i.file_size}
                    for i in zf.infolist() if not i.is_dir()][:MAX_EXTRACT_MEMBERS]
    except (zipfile.BadZipFile, OSError):
        return []


def xlsx_to_csv(xlsx_path: Path, out_dir: Path) -> list[str]:
    from openpyxl import load_workbook

    written: list[str] = []
    try:
        wb = load_workbook(xlsx_path, read_only=True, data_only=True)
    except Exception:  # noqa: BLE001 - corrupt/unsupported workbook: keep the original, skip conversion
        return written
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        for index, ws in enumerate(wb.worksheets, 1):
            target = out_dir / f"{index:02d}-{slugify(ws.title, 60)}.csv"
            rows = 0
            try:
                with target.open("w", encoding="utf-8", newline="") as fh:
                    writer = csv.writer(fh)
                    for row in ws.iter_rows(values_only=True):
                        cells = ["" if c is None else c for c in row]
                        while cells and cells[-1] == "":
                            cells.pop()
                        if not cells:
                            continue
                        writer.writerow(cells)
                        rows += 1
            except Exception:  # noqa: BLE001 - a sheet that cannot be read is left out; the workbook is kept
                rows = 0
            if rows:
                written.append(target.relative_to(out_dir.parent).as_posix())
            else:
                target.unlink(missing_ok=True)
    finally:
        wb.close()
    return written


def pdf_to_text(pdf_path: Path, out_path: Path) -> bool:
    if not shutil.which("pdftotext"):
        return False
    try:
        subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf_path), str(out_path)],
                       check=True, timeout=180, capture_output=True)
    except (subprocess.SubprocessError, OSError):
        return False
    return out_path.is_file() and out_path.stat().st_size > 0


def rescrub_raw(layout: Layout) -> int:
    """Re-apply the current sanitiser to every stored raw payload; returns how many files changed.

    Raw JSON written by an older version of the scrub rules is brought up to date here, so a rule
    added later (for example redacting per-reader share tokens) also covers what is already on disk.
    """
    changed = 0
    if not layout.raw.is_dir():
        return changed
    for path in sorted(layout.raw.rglob("*.json")):
        stored = read_json(path)
        clean = scrub(stored)
        if clean != stored:
            write_json(path, clean)
            changed += 1
    return changed


# --------------------------------------------------------------------------- the syncer
class Syncer:
    def __init__(
        self,
        layout: Layout,
        session: Session,
        *,
        force: bool = False,
        limit: int | None = None,
        workers: int = 8,
        all_comments: bool = False,
        probe_hidden: bool = False,
        log: Callable[[str], None] | None = None,
    ) -> None:
        self.layout = layout
        self.force = force
        self.limit = limit
        self.workers = workers
        self.all_comments = all_comments
        self.probe_hidden = probe_hidden
        self.log = log or (lambda msg: print(msg, flush=True))
        self.client = Client(
            session,
            intervals={
                PUBLICATION_HOST: 0.6,
                "substack.com": 0.6,
                "drive.usercontent.google.com": 1.0,
                "drive.google.com": 1.0,
                "docs.google.com": 1.0,
                WAYBACK_HOST: 1.2,
            },
            default_interval=0.03,
        )
        self.api = Substack(self.client)
        self.report: dict = {"started_at": now_iso(), "steps": {}, "errors": []}
        self._lock = threading.Lock()

    # ----------------------------------------------------------------- helpers
    def _error(self, step: str, what: str, reason: str) -> None:
        what, reason = strip_url_queries(str(what)), strip_url_queries(str(reason))
        with self._lock:
            self.report["errors"].append({"step": step, "item": what, "reason": reason})
        self.log(f"  ! [{step}] {what}: {reason}")

    def _sections_by_id(self) -> dict[int, dict]:
        pub = read_json(self.layout.raw_site / "publication.json", {}) or {}
        return {s["id"]: s for s in pub.get("sections") or []}

    def _raw_posts(self) -> list[dict]:
        posts = [read_json(p) for p in sorted(self.layout.raw_posts.glob("*.json"))]
        posts.sort(key=lambda p: (p.get("post_date") or "", p["slug"]), reverse=True)
        return posts[: self.limit] if self.limit else posts

    def post_dir(self, post: dict, sections: dict[int, dict] | None = None) -> Path:
        sections = self._sections_by_id() if sections is None else sections
        return self.layout.content / section_dirname(post, sections) / post_dirname(post)

    # ----------------------------------------------------------------- driver
    def run(self, steps: Iterable[str] = ALL_STEPS) -> dict:
        steps = [s for s in ALL_STEPS if s in set(steps)]
        started: list[str] = []
        try:
            ent = self.api.subscription()
            self.report["entitlement"] = ent
            self.log(f"session ok: membership_state={ent['membership_state']} is_subscribed={ent['is_subscribed']} "
                     f"is_founding={ent['is_founding']}")
            if not ent["is_subscribed"]:
                raise NotEntitled("This session is not a paid subscriber; refusing to archive previews as if complete.")
            rescrubbed = rescrub_raw(self.layout)
            if rescrubbed:
                self.log(f"re-sanitised {rescrubbed} stored raw file(s) with the current scrub rules")
            self.report["rescrubbed_raw_files"] = rescrubbed
            for step in steps:
                self.log(f"== {step}")
                started.append(step)
                getattr(self, f"sync_{step}")()
        except (HttpError, NetworkDown) as exc:
            # A request that kept failing after every retry, or no answer from anywhere several times
            # in a row. Stop here rather than grind through the remaining steps without a connection;
            # everything stored so far was written atomically.
            self._error(started[-1] if started else "session", "run aborted", str(exc))
            raise
        finally:
            self.report["finished_at"] = now_iso()
            self.report["http_requests"] = self.client.request_count
            write_json(self.layout.manifests / "sync-report.json", self._merged_report(started))
        return self.report

    def _merged_report(self, ran: list[str]) -> dict:
        """The stored report describes the archive, not just the last invocation: results and errors
        of steps that were not re-run this time are carried over from the previous report."""
        previous = read_json(self.layout.manifests / "sync-report.json", {}) or {}
        merged = dict(self.report)
        stamp = {"ran_at": self.report["finished_at"]}
        steps = {name: info for name, info in (previous.get("steps") or {}).items() if name not in ran}
        steps.update({name: {**info, **stamp} for name, info in self.report["steps"].items()})
        merged["steps"] = {name: steps[name] for name in ALL_STEPS if name in steps}
        merged["errors"] = [e for e in previous.get("errors") or [] if e.get("step") not in ran] + self.report["errors"]
        return merged

    # ----------------------------------------------------------------- site
    def sync_site(self) -> None:
        home = self.api.page_preloads("/")
        about = self.api.page_preloads("/about")
        pub = home.get("pub") or {}
        publication = {k: pub.get(k) for k in PUB_KEYS if k in pub}
        publication["sections"] = [{k: s.get(k) for k in SECTION_KEYS} for s in pub.get("sections") or []]
        navigation = []
        for item in home.get("navigationBarItems") or []:
            section = item.get("section") or {}
            navigation.append({
                "rank": item.get("sibling_rank"),
                "standard_key": item.get("standard_key"),
                "link_title": item.get("link_title"),
                "link_url": item.get("link_url"),
                "section_slug": section.get("slug"),
                "section_name": section.get("name"),
                "post_id": item.get("post_id"),
                "hidden": bool(item.get("is_hidden")),
            })
        publication["navigation"] = navigation
        write_json(self.layout.raw_site / "publication.json", scrub(publication))
        write_json(self.layout.raw_site / "about.json", scrub({
            "title": f"About - {pub.get('name')}",
            "url": f"{self.api.base}/about",
            "body_html": about.get("subscribeContent") or "",
            "people": [{k: p.get(k) for k in PEOPLE_KEYS} for p in about.get("people") or []],
        }))
        sitemap = self.api.sitemap()
        write_json(self.layout.raw_site / "sitemap.json", sitemap)
        slugs, others = sitemap["post_slugs"], sitemap["other_paths"]
        self.report["steps"]["site"] = {"sections": len(publication["sections"]), "sitemap_posts": len(slugs),
                                        "sitemap_other_paths": others}
        self.log(f"  sections={len(publication['sections'])} sitemap_posts={len(slugs)} other_paths={others}")

    # ----------------------------------------------------------------- posts
    def sync_posts(self) -> None:
        listing = list(self.api.iter_archive("new"))
        listed = {p["slug"]: p for p in listing}
        sitemap = self.api.sitemap()   # read now, not from disk: its dates are how edits are noticed
        write_json(self.layout.raw_site / "sitemap.json", sitemap)
        lastmod = sitemap.get("lastmod") or {}
        extra = [s for s in sitemap.get("post_slugs", []) if s not in listed]
        slugs = list(listed) + extra
        if self.limit:
            slugs = slugs[: self.limit]
        fetched = skipped = failed = 0
        kept_full: list[str] = []
        for index, slug in enumerate(slugs, 1):
            if not is_safe_component(slug):
                failed += 1
                self._error("posts", repr(slug)[:80], "address is not usable as a file name; skipped")
                continue
            path = self.layout.raw_posts / f"{safe_filename(slug)}.json"
            stored = read_json(path)
            brief = listed.get(slug)
            if not self.force and not post_changed(stored, brief, lastmod.get(slug)):
                skipped += 1
                # Cheap counters move without the post changing; keep them current so the
                # comments step knows when a thread needs re-fetching.
                if brief is not None:
                    counters = {k: brief[k] for k in ("comment_count", "child_comment_count", "reaction_count")
                                if k in brief and stored.get(k) != brief[k]}
                    if counters:
                        stored.update(counters)
                        write_json(path, stored)
                continue
            try:
                post = self.api.post(slug)
            except (HttpError, ValueError) as exc:
                failed += 1
                self._error("posts", slug, str(exc))
                continue
            if not isinstance(post, dict) or post.get("slug") != slug:
                failed += 1
                self._error("posts", slug, "the site answered with a different post; skipped")
                continue
            if keeps_more(stored, entitlement(post)):
                self._keep_full_copy(path, stored, post)
                kept_full.append(slug)
                continue
            clean = scrub(post)
            clean.pop("comments", None)
            clean["_archive"] = {"fetched_at": now_iso(), "entitlement": entitlement(post),
                                 "body_words": visible_word_count(post.get("body_html") or "")}
            write_json(path, clean)
            fetched += 1
            if index % 25 == 0:
                self.log(f"  posts {index}/{len(slugs)} (fetched={fetched} skipped={skipped})")
        self.report["steps"]["posts"] = {
            "listed_by_api": len(listing), "sitemap_only": extra, "fetched": fetched,
            "skipped_unchanged": skipped, "failed": failed, "kept_complete_copy_over_preview": kept_full,
        }
        self.log(f"  api_listed={len(listing)} sitemap_only={extra} fetched={fetched} skipped={skipped} failed={failed}"
                 + (f" kept_complete_copy={kept_full}" if kept_full else ""))
        trusted = True
        if not self.limit:
            found = self.discover_unlisted(set(slugs))
            trusted = found.get("listing_trusted", True)
            self.report["steps"]["posts"].update(found)
        # A listing too incomplete to be believed does not mark posts as removed either.
        self.write_posts_manifest(set(listed) | set(sitemap.get("post_slugs", [])) if not self.limit and trusted else None)

    def _keep_full_copy(self, path: Path, stored: dict, post: dict) -> None:
        """The site now shows only a preview of a post held in full: keep the held copy, note the fact."""
        arch = stored.setdefault("_archive", {})
        seen = arch.get("restricted") or {}
        arch["restricted"] = {"since": seen.get("since") or now_iso()[:10], "checked_at": now_iso(),
                              "audience": post.get("audience")}
        # The counters are still the site's: the comments step goes by them.
        stored.update({k: post[k] for k in ("comment_count", "child_comment_count", "reaction_count") if k in post})
        write_json(path, stored)
        self._error("posts", stored.get("slug") or path.stem,
                    "the site returned only a preview of a post held in full; kept the stored copy")

    # ----------------------------------------------------------------- unlisted posts
    def _referenced_slugs(self) -> dict[str, set[str]]:
        """Every /p/<slug> of this publication mentioned anywhere in the stored payloads."""
        refs: dict[str, set[str]] = {}
        pub = re.escape(PUBLICATION_HOST)
        sub = re.escape(PUBLICATION_HOST.split(".")[0])
        absolute = re.compile(rf"(?:{pub}|open\.substack\.com/pub/{sub})/p/([A-Za-z0-9_-]+)")
        relative = re.compile(r'href=\\?"/p/([A-Za-z0-9_-]+)')
        sources = [(p, "post") for p in sorted(self.layout.raw_posts.glob("*.json"))]
        sources += [(p, "comments") for p in sorted(self.layout.raw_comments.glob("*.json"))]
        sources += [(p, "site") for p in sorted(self.layout.raw_site.glob("*.json"))]
        for path, kind in sources:
            text = path.read_text(encoding="utf-8")
            origin = path.stem if kind == "post" else f"{kind}:{path.stem}"
            for pattern in (absolute, relative):
                for m in pattern.finditer(text):
                    refs.setdefault(m.group(1), set()).add(origin)
        return refs

    def _known_slugs(self) -> set[str]:
        return {p.stem for p in self.layout.raw_posts.glob("*.json")}

    def _load_missing(self) -> dict:
        state = read_json(self.layout.manifests / "missing-posts.json", {}) or {}
        return {"missing": state.get("missing") or {}, "aliases": state.get("aliases") or {},
                "probed_absent": state.get("probed_absent") or {}}

    def _save_missing(self, state: dict) -> None:
        have = self._known_slugs()
        for slug in [s for s in state["missing"] if s in have]:
            del state["missing"][slug]
        write_json(self.layout.manifests / "missing-posts.json",
                   {"missing": dict(sorted(state["missing"].items())), "aliases": dict(sorted(state["aliases"].items())),
                    "probed_absent": dict(sorted(state["probed_absent"].items())), "updated_at": now_iso()})

    def _fetch_unlisted(self, slug: str, via: str, referrers: list[str], state: dict, found: list[str]) -> bool:
        """Ask the site for a post that no listing mentions. True when it was stored just now.

        Also used to look again at a copy already held: an unlisted post that was edited is replaced,
        a recovered snapshot gives way to the post itself if it is back, and a held post the site no
        longer has is kept and marked ``gone_since``.
        """
        held_path = self.layout.raw_posts / f"{safe_filename(slug)}.json"
        held = read_json(held_path)
        try:
            resp = self.client.get(f"{self.api.base}/api/v1/posts/{quote(slug, safe='')}")
        except HttpError as exc:
            self._error("posts", slug, f"while looking for an unlisted post: {exc}")
            return False
        if resp.status == 404:
            if held is not None:
                arch = held.setdefault("_archive", {})
                if arch.get("source") != "wayback" and not arch.get("gone_since"):
                    arch["gone_since"] = now_iso()[:10]
                    write_json(held_path, held)
            elif via == "pattern":
                state["probed_absent"][slug] = now_iso()[:10]
            else:   # somebody linked to it, or the Internet Archive saw it: it existed once
                entry = state["missing"].setdefault(slug, {})
                entry.update({"status": 404, "referenced_from": referrers or entry.get("referenced_from", []),
                              "checked_at": now_iso()})
            return False
        if not resp.ok:
            self._error("posts", slug, f"HTTP {resp.status} while looking for an unlisted post")
            return False
        try:
            post = resp.json()
        except ValueError:
            self._error("posts", slug, "unreadable answer while looking for an unlisted post")
            return False
        actual = post.get("slug") if isinstance(post, dict) else None
        if not is_safe_component(actual) or not post.get("id"):
            self._error("posts", slug, "the site answered with something that is not a post; skipped")
            return False
        if actual != slug:
            state["aliases"][slug] = actual
        state["missing"].pop(slug, None)
        path = self.layout.raw_posts / f"{safe_filename(actual)}.json"
        stored = read_json(path)
        arch = (stored or {}).get("_archive") or {}
        from_snapshot = arch.get("source") == "wayback"
        # A post that was in the listings when it was stored and has since been taken out of them.
        delisted = via == "delisted" and stored is not None and not arch.get("unlisted") and not from_snapshot
        if stored is not None and not from_snapshot and not self.force:
            upgraded = arch.get("entitlement") != "full" and entitlement(post) == "full"
            edited = ((bool(arch.get("unlisted")) or delisted) and stored.get("updated_at") != post.get("updated_at")
                      or upgraded)
            if not edited:
                # Counters move without an edit; the comments step goes by them.
                moved = {k: post[k] for k in ("comment_count", "child_comment_count", "reaction_count")
                         if k in post and stored.get(k) != post[k]}
                stored.update(moved)
                if arch.get("gone_since"):   # it is back
                    del stored["_archive"]["gone_since"]
                    moved["back"] = True
                if delisted:
                    stored["_archive"].update({"unlisted": True, "discovered_via": "delisted"})
                    moved["delisted"] = True
                if moved:
                    write_json(path, stored)
                return False
        if keeps_more(stored, entitlement(post)):
            if delisted:
                stored["_archive"].update({"unlisted": True, "discovered_via": "delisted"})
            self._keep_full_copy(path, stored, post)
            return False
        clean = scrub(post)
        clean.pop("comments", None)
        clean["_archive"] = {"fetched_at": now_iso(), "entitlement": entitlement(post),
                             "body_words": visible_word_count(post.get("body_html") or ""),
                             "unlisted": True, "discovered_via": arch.get("discovered_via") or via}
        write_json(path, clean)
        if stored is None or from_snapshot:
            found.append(actual)
        return True

    def discover_unlisted(self, upstream: set[str] | None = None) -> dict:
        """Fetch posts that exist but are absent from the archive listing and the sitemap.

        The publication keeps some posts out of every listing (for example the free-tier "public"
        twins of early paid strategy posts). They are found by following links from archived posts
        and comments; ``--probe-hidden`` additionally tries the slug patterns those twins use.
        Slugs that are linked but no longer exist are recorded in ``missing-posts.json``.
        """
        state = self._load_missing()
        missing, aliases = state["missing"], state["aliases"]
        found: list[str] = []

        # No listing reports an edit to these, so each one is read again (a handful of requests).
        reread = changed = 0
        absent: list[str] = []          # held as listed posts, in no listing now
        for path in sorted(self.layout.raw_posts.glob("*.json")):
            arch = (read_json(path) or {}).get("_archive") or {}
            if arch.get("source") == "wayback":
                continue
            if arch.get("unlisted"):
                reread += 1
                changed += bool(self._fetch_unlisted(path.stem, arch.get("discovered_via") or "link", [], state, found))
            elif upstream is not None and path.stem not in upstream:
                absent.append(path.stem)
        # A listed post can be taken out of the listings, or deleted. Ask for each one: it is then
        # either marked unlisted (and read again on later runs) or marked gone. A listing that
        # suddenly lacks many held posts is more likely a faulty answer than a mass removal.
        if len(absent) > MAX_DELISTED_AT_ONCE:
            self._error("posts", f"{len(absent)} held posts", "are in no listing now; too many to be believed, "
                                                              "not re-classified (run again)")
        else:
            for slug in absent:
                self._fetch_unlisted(slug, "delisted", [], state, found)

        for _ in range(6):   # newly found posts can link to further unlisted posts
            have = self._known_slugs()
            refs = self._referenced_slugs()
            todo = sorted(slug for slug in refs if slug not in have and slug not in aliases
                          and (self.force or slug not in missing))
            for slug, info in missing.items():   # keep the referrer lists current
                if slug in refs:
                    info["referenced_from"] = sorted(refs[slug])
            if not todo:
                break
            before = len(found)
            for slug in todo:
                self._fetch_unlisted(slug, "link", sorted(refs[slug]), state, found)
            if len(found) == before:
                break

        probed = 0
        if self.probe_hidden:
            have = self._known_slugs()
            numbers: set[int] = set()
            for slug in have:
                m = re.match(r"^(?:automated-trading-)?strateg(?:y|ies)-(\d{1,3})(?:-|$)", slug)
                if m:
                    numbers.add(int(m.group(1)))
            candidates: list[str] = []
            for n in range(0, min(max(numbers, default=0), 130) + 1):
                candidates += [f"automated-trading-strategy-{n}", f"automated-trading-strategy-{n}-public",
                               f"automated-trading-strategies-{n}"]
            for slug in sorted(have):
                m = re.match(r"^(.+)-[0-9a-f]{3}$", slug)
                if m:   # Substack appends "-abc" when the plain slug was already taken by another post
                    candidates.append(m.group(1))
                candidates.append(slug[: -len("-public")] if slug.endswith("-public") else f"{slug}-public")
            for slug in dict.fromkeys(candidates):
                if slug in have or slug in missing or slug in aliases:
                    continue
                if slug in state["probed_absent"] and not self.force:
                    continue
                probed += 1
                if self._fetch_unlisted(slug, "pattern", [], state, found):
                    have.add(slug)
        self._save_missing(state)
        self.log(f"  unlisted posts found={len(found)} {found} linked-but-gone={len(missing)} patterns_probed={probed}")
        return {"unlisted_found_now": found, "unlisted_read_again": reread, "unlisted_changed": changed,
                "no_longer_listed": absent, "listing_trusted": len(absent) <= MAX_DELISTED_AT_ONCE,
                "linked_but_missing": len(missing), "patterns_probed": probed}

    # ----------------------------------------------------------------- Internet Archive
    def _wayback_captures(self) -> dict[str, list[str]]:
        """slug -> timestamps of the saved copies (HTTP 200) of that post page, oldest first."""
        query = urlencode([("url", f"{PUBLICATION_HOST}/p/"), ("matchType", "prefix"), ("output", "json"),
                           ("fl", "original,timestamp"), ("filter", "statuscode:200"),
                           ("filter", "mimetype:text/html"), ("collapse", "digest"), ("limit", "100000")])
        resp = self.client.get(f"https://{WAYBACK_HOST}/cdx/search/cdx?{query}").raise_for_status()
        rows = resp.json() if resp.body.strip() else []
        exact = re.compile(rf"^https?://{re.escape(PUBLICATION_HOST)}(?::\d+)?/p/([A-Za-z0-9_-]+)/?(?:\?.*)?$", re.I)
        captures: dict[str, set[str]] = {}
        for row in rows[1:]:
            m = exact.match(row[0])
            if m:
                captures.setdefault(m.group(1), set()).add(row[1])
        return {slug: sorted(stamps) for slug, stamps in captures.items()}

    def _best_snapshot(self, slug: str, stamps: list[str]) -> tuple[dict, str, bool] | None:
        """The newest saved copy that shows the whole post; failing that, the longest preview.

        Returns (post, timestamp, complete)."""
        best: tuple[int, str, dict] | None = None
        for stamp in reversed(spread(stamps, MAX_SNAPSHOTS_PER_POST)):
            url = f"https://{WAYBACK_HOST}/web/{stamp}id_/https://{PUBLICATION_HOST}/p/{quote(slug, safe='')}"
            try:
                resp = self.client.get(url)
            except HttpError as exc:
                self._error("wayback", slug, f"snapshot {stamp}: {exc}")
                continue
            if not resp.ok:
                continue
            body = resp.body
            if body[:2] == b"\x1f\x8b":   # stored compressed and replayed as-is
                try:
                    body = gzip.decompress(body)
                except (OSError, EOFError):
                    continue
            post = post_from_snapshot(body.decode("utf-8", "replace"))
            if not post or post.get("slug") != slug:
                continue
            truncated = False
            if not post.get("body_html") and post.get("truncated_body_html"):
                post["body_html"] = post["truncated_body_html"]   # the page only carried the excerpt
                truncated = True
            words = visible_word_count(post.get("body_html") or "")
            if post.get("audience") == "everyone" and words and not truncated:
                return post, stamp, True
            if best is None or words > best[0]:
                best = (words, stamp, post)
        return (best[2], best[1], False) if best and best[0] else None

    def sync_wayback(self) -> None:
        """Use the Internet Archive as a second opinion on what the publication has published.

        1. Its index lists post addresses the site itself no longer lists. Any that still exist are
           fetched from the site, like the other unlisted posts.
        2. Posts the publisher has deleted (HTTP 404 today) are recovered from the best saved copy.
           A saved copy holds what an anonymous visitor saw: the whole post while it was free, only
           the public preview once it was for paid subscribers.

        Only the publication's public address is sent to the Internet Archive; no cookies.
        """
        state = self._load_missing()
        missing, aliases = state["missing"], state["aliases"]
        found: list[str] = []
        # A deleted post can be published again: ask the site before trusting a saved copy for good.
        for slug in sorted(p["slug"] for p in self._raw_posts() if (p.get("_archive") or {}).get("source") == "wayback"):
            self._fetch_unlisted(slug, "wayback", [], state, found)
        try:
            captures = self._wayback_captures()
        except (HttpError, ValueError) as exc:
            self._error("wayback", "index", f"could not read the Internet Archive index: {exc}")
            self._save_missing(state)
            self.write_posts_manifest()
            self.report["steps"]["wayback"] = {"index_read": False, "unlisted_found_now": found}
            return
        have = self._known_slugs()
        unknown = sorted(slug for slug in captures if slug not in have and slug not in aliases
                         and (self.force or slug not in missing))
        for slug in unknown[: self.limit] if self.limit else unknown:
            self._fetch_unlisted(slug, "wayback", [], state, found)

        targets = set(missing)
        if self.force:
            targets |= {p["slug"] for p in self._raw_posts() if (p.get("_archive") or {}).get("source") == "wayback"}
        recovered: list[str] = []
        unusable: list[str] = []
        for slug in sorted(targets):
            stamps = captures.get(slug) or []
            if slug in missing:
                missing[slug]["wayback_captures"] = len(stamps)
            if not stamps:
                continue
            best = self._best_snapshot(slug, stamps)
            if best is None:
                unusable.append(slug)
                continue
            post, stamp, complete = best
            words = visible_word_count(post.get("body_html") or "")
            held = (read_json(self.layout.raw_posts / f"{safe_filename(slug)}.json") or {}).get("_archive") or {}
            if held and not complete and (held.get("entitlement") == "full" or (held.get("body_words") or 0) > words):
                continue   # the copy already held says more than the best one on offer today
            clean = scrub(post)
            clean.pop("comments", None)
            clean["_archive"] = {
                "fetched_at": now_iso(),
                "entitlement": "full" if complete else "preview",
                "body_words": words,
                "source": "wayback",
                "snapshot": {"timestamp": stamp,
                             "url": f"https://{WAYBACK_HOST}/web/{stamp}/https://{PUBLICATION_HOST}/p/{slug}"},
                "referenced_from": (missing.get(slug) or {}).get("referenced_from", []),
            }
            write_json(self.layout.raw_posts / f"{safe_filename(slug)}.json", clean)
            recovered.append(slug)
        self._save_missing(state)
        self.write_posts_manifest()
        self.report["steps"]["wayback"] = {
            "index_read": True, "post_addresses_in_index": len(captures), "unlisted_found_now": found,
            "deleted_recovered_now": recovered, "deleted_without_usable_copy": unusable,
            "deleted_not_recovered": len(state["missing"]),
        }
        self.log(f"  index_slugs={len(captures)} unlisted_found={found} recovered={recovered} "
                 f"no_usable_copy={unusable} still_missing={len(state['missing'])}")

    def write_posts_manifest(self, upstream_slugs: set[str] | None = None) -> list[dict]:
        """``upstream_slugs``: what the site lists right now. Without it the removed flags are kept."""
        sections = self._sections_by_id()
        manifest_path = self.layout.manifests / "posts.json"
        previous = {r["slug"]: r for r in read_json(manifest_path, []) or []}
        rows = []
        for path in sorted(self.layout.raw_posts.glob("*.json")):
            post = read_json(path)
            arch = post.get("_archive") or {}
            section = sections.get(post.get("section_id")) or {}
            from_snapshot = arch.get("source") == "wayback"
            if from_snapshot:
                removed = True
            elif arch.get("unlisted"):
                removed = bool(arch.get("gone_since"))
            elif upstream_slugs is not None:
                removed = post["slug"] not in upstream_slugs
            else:
                removed = bool((previous.get(post["slug"]) or {}).get("removed_upstream"))
            rows.append({
                "id": post["id"], "slug": post["slug"], "title": post.get("title"), "subtitle": post.get("subtitle"),
                "post_date": post.get("post_date"), "updated_at": post.get("updated_at"), "type": post.get("type"),
                "audience": post.get("audience"), "section_id": post.get("section_id"),
                "section_slug": section.get("slug"), "section_name": section.get("name"),
                "wordcount": post.get("wordcount"), "body_words": arch.get("body_words"),
                "entitlement": arch.get("entitlement"), "comment_count": post.get("comment_count"),
                "reaction_count": post.get("reaction_count"),
                "tags": [t.get("name") for t in post.get("postTags") or []],
                "url": post.get("canonical_url"),
                "dir": self.layout.rel(self.post_dir(post, sections)),
                "listed": not arch.get("unlisted", False) and not from_snapshot,
                "removed_upstream": removed,
                "deleted_since": arch.get("gone_since"),
                "source": "wayback" if from_snapshot else "substack",
                "snapshot": (arch.get("snapshot") or {}).get("url"),
            })
        rows.sort(key=lambda r: (r["post_date"] or "", r["slug"]), reverse=True)
        write_json(manifest_path, rows)
        return rows

    # ----------------------------------------------------------------- comments
    def sync_comments(self) -> None:
        pub = read_json(self.layout.raw_site / "publication.json", {}) or {}
        author_id = pub.get("author_id")
        fetched = skipped = total = 0
        for post in self._raw_posts():
            if (post.get("_archive") or {}).get("source") == "wayback":
                continue   # deleted upstream: the comment API has nothing for it
            expected = (post.get("comment_count") or 0) + 0
            path = self.layout.raw_comments / f"{safe_filename(post['slug'])}.json"
            stored = read_json(path)
            if expected == 0 and not (post.get("child_comment_count") or 0) and not self.all_comments and stored is None:
                continue
            if stored is not None and stored.get("listed_comment_count") == expected and not self.force:
                skipped += 1
                total += stored.get("total", 0)
                continue
            try:
                tree = self.api.comments(post["id"])
            except (HttpError, ValueError) as exc:
                self._error("comments", post["slug"], str(exc))
                continue
            kept = (stored or {}).get("total", 0)
            if tree is None:   # the site has no such thread any more (post deleted): keep what is stored
                total += kept
                continue
            clean = [sanitize_comment(c, author_id) for c in tree]
            n = count_comments(clean)
            if n == 0 and stored is None:
                continue
            if n == 0 and kept:
                # A held thread is never replaced by an empty one.
                listed = expected + (post.get("child_comment_count") or 0)
                if listed:
                    self._error("comments", post["slug"], f"the site lists {listed} comment(s) but returned none; "
                                                          "kept the stored thread")
                else:   # the comments were removed upstream: say so once, and stop asking
                    stored["removed_upstream_since"] = stored.get("removed_upstream_since") or now_iso()[:10]
                    stored["listed_comment_count"] = expected
                    write_json(path, stored)
                total += kept
                continue
            write_json(path, {"post_id": post["id"], "slug": post["slug"], "listed_comment_count": expected,
                              "total": n, "fetched_at": now_iso(), "comments": clean})
            fetched += 1
            total += n
        self.report["steps"]["comments"] = {"threads_fetched": fetched, "threads_unchanged": skipped,
                                            "comments_total": total}
        self.log(f"  threads_fetched={fetched} unchanged={skipped} comments_total={total}")

    # ----------------------------------------------------------------- embeds discovery
    def collect_embeds(self) -> tuple[dict[int, list[str]], dict[str, dict]]:
        polls: dict[int, list[str]] = {}
        media: dict[str, dict] = {}

        def usable(uid) -> bool:   # upload ids become file names
            return isinstance(uid, str) and bool(re.fullmatch(r"[A-Za-z0-9_-]{1,80}", uid))

        for post in self._raw_posts():
            slug = post["slug"]
            if (post.get("_archive") or {}).get("source") == "wayback":
                continue
            if usable(post.get("podcast_upload_id")):
                media.setdefault(post["podcast_upload_id"], {"type": "audio", "role": "podcast", "slugs": []})["slugs"].append(slug)
            if usable(post.get("video_upload_id")):
                media.setdefault(post["video_upload_id"], {"type": "video", "role": "post-video", "slugs": []})["slugs"].append(slug)
            soup = soup_of(post.get("body_html") or "")
            for node in soup.select("div.poll-embed"):
                pid = data_attrs(node).get("id")
                if isinstance(pid, int):
                    polls.setdefault(pid, []).append(slug)
            for kind in ("audio", "video"):
                for node in soup.select(f"div.native-{kind}-embed"):
                    uid = data_attrs(node).get("mediaUploadId")
                    if usable(uid):
                        entry = media.setdefault(uid, {"type": kind, "role": "embed", "slugs": []})
                        if slug not in entry["slugs"]:
                            entry["slugs"].append(slug)
        return polls, media

    # ----------------------------------------------------------------- extras
    def sync_extras(self) -> None:
        polls, media = self.collect_embeds()
        got_polls = got_meta = got_transcripts = 0
        for pid in sorted(polls):
            path = self.layout.raw_polls / f"{pid}.json"
            if path.exists() and not self.force:
                continue
            try:
                data = self.api.poll(pid)
            except (HttpError, ValueError) as exc:
                self._error("extras", f"poll {pid}", str(exc))
                continue
            if not data:
                self._error("extras", f"poll {pid}", "poll endpoint returned no data")
                continue
            keep = {k: data.get(k) for k in POLL_KEYS if k in data}
            keep["posts"] = polls[pid]
            write_json(path, scrub(keep))
            got_polls += 1
        for uid in sorted(media):
            meta_path = self.layout.raw_media / f"{uid}.json"
            transcript_path = self.layout.raw_media / f"{uid}.transcript.json"
            if meta_path.exists() and not self.force and (
                    transcript_path.exists() or not self._stored_transcription(uid, media[uid]["slugs"])):
                continue
            try:
                live = self.api.media_upload(uid)
            except (HttpError, ValueError) as exc:
                self._error("extras", f"media {uid}", str(exc))
                continue
            if not live:
                self._error("extras", f"media {uid}", "upload metadata unavailable")
                continue
            # The signed transcript URL is used once and never stored. It is served on the post
            # payload (podcastUpload.transcription); the upload metadata usually has none.
            signed_transcript_url = (live.get("transcription") or {}).get("cdn_url")
            if not signed_transcript_url and not transcript_path.exists():
                signed_transcript_url = self._transcript_url_from_posts(uid, media[uid]["slugs"])
            stored = scrub({k: v for k, v in live.items() if k not in ("user_id",)})
            stored["_archive"] = {"posts": media[uid]["slugs"], "role": media[uid]["role"], "fetched_at": now_iso()}
            write_json(meta_path, stored)
            got_meta += 1
            if signed_transcript_url and (not transcript_path.exists() or self.force):
                try:
                    resp = self.client.get(signed_transcript_url)
                except HttpError as exc:   # the message carries the address without its signed query
                    self._error("extras", f"transcript {uid}", str(exc))
                    continue
                if resp.ok:
                    try:
                        segments = compact_transcript(resp.json())
                    except (ValueError, TypeError, KeyError) as exc:
                        self._error("extras", f"transcript {uid}", f"unparseable transcript: {exc}")
                    else:
                        write_json(transcript_path, scrub({"media_upload_id": uid, "segments": segments}))
                        got_transcripts += 1
                else:
                    self._error("extras", f"transcript {uid}", f"HTTP {resp.status}")
        self.report["steps"]["extras"] = {"polls_found": len(polls), "polls_fetched": got_polls,
                                          "media_found": len(media), "media_metadata_fetched": got_meta,
                                          "transcripts_fetched": got_transcripts}
        self.log(f"  polls={len(polls)} (+{got_polls}) media={len(media)} (+{got_meta}) transcripts=+{got_transcripts}")

    def _stored_transcription(self, uid: str, slugs: list[str]) -> str | None:
        """Slug of a stored post whose own audio/video upload ``uid`` has a finished transcription."""
        for slug in slugs:
            post = read_json(self.layout.raw_posts / f"{safe_filename(slug)}.json") or {}
            for key in ("podcastUpload", "videoUpload", "voiceoverUpload"):
                upload = post.get(key) or {}
                if upload.get("id") == uid and (upload.get("transcription") or {}).get("status") == "transcribed":
                    return slug
        return None

    def _transcript_url_from_posts(self, uid: str, slugs: list[str]) -> str | None:
        slug = self._stored_transcription(uid, slugs)
        if not slug:
            return None
        try:
            live = self.api.post(slug)
        except (HttpError, ValueError) as exc:
            self._error("extras", f"transcript {uid}", f"could not re-read post {slug}: {exc}")
            return None
        for key in ("podcastUpload", "videoUpload", "voiceoverUpload"):
            upload = live.get(key) or {}
            if upload.get("id") == uid:
                return (upload.get("transcription") or {}).get("cdn_url")
        return None

    # ----------------------------------------------------------------- images
    def sync_images(self) -> None:
        manifest_path = self.layout.manifests / "images.json"
        manifest = read_json(manifest_path, {"images": {}}) or {"images": {}}
        images: dict[str, dict] = manifest.setdefault("images", {})
        sections = self._sections_by_id()

        jobs: dict[str, tuple[ImageRef, list[Path]]] = {}
        snapshot_of: dict[str, str] = {}   # image -> timestamp of the saved page it came from
        for post in self._raw_posts():
            pdir = self.post_dir(post, sections)
            stamp = ((post.get("_archive") or {}).get("snapshot") or {}).get("timestamp")
            for ref in post_image_refs(post):
                slot = jobs.setdefault(ref.src, (ref, []))
                if pdir not in slot[1]:
                    slot[1].append(pdir)
                if stamp:
                    snapshot_of.setdefault(ref.src, stamp)

        # Two different images of one post can end in the same file name (…/a/chart.png and
        # …/b/chart.png). Those get a digest of their address in the name; all others keep the plain one.
        claims: dict[tuple[Path, str], set[str]] = {}
        for src, (_, dirs) in jobs.items():
            stem = os.path.splitext(image_basename(src))[0].lower()
            for d in dirs:
                claims.setdefault((d, stem), set()).add(src)
        ambiguous = {src for srcs in claims.values() if len(srcs) > 1 for src in srcs}

        counters = {"downloaded": 0, "reused": 0, "failed": 0}
        done = 0
        halt: list[NetworkDown] = []

        def work(src: str) -> None:
            nonlocal done
            if halt:
                return
            ref, dirs = jobs[src]
            previous = images.get(src)
            try:
                outcome = self._ensure_image(ref, dirs, previous, snapshot_of.get(src), src in ambiguous)
            except NetworkDown as exc:
                halt.append(exc)
                return
            except Exception as exc:  # noqa: BLE001 - one bad image must not stop the run
                outcome = {"error": f"{type(exc).__name__}: {exc}"}
            with self._lock:
                if "error" in outcome:
                    counters["failed"] += 1
                    if previous and previous.get("file"):
                        # What is held stays in the manifest, and so on disk: a failure is no reason to lose it.
                        images[src] = {**previous, "refresh_error": outcome["error"]}
                    else:
                        images[src] = {"error": outcome["error"], "posts": sorted({d.name for d in dirs})}
                else:
                    counters["downloaded" if outcome.pop("_fresh") else "reused"] += 1
                    images[src] = outcome
                done += 1
                if done % 200 == 0:
                    self.log(f"  images {done}/{len(jobs)} {counters}")
                    write_json(manifest_path, manifest)
            if "error" in outcome:
                self._error("images", src, outcome["error"])

        with cf.ThreadPoolExecutor(max_workers=self.workers) as pool:
            list(pool.map(work, sorted(jobs)))
        if halt:
            write_json(manifest_path, manifest)   # what was done so far; nothing is pruned
            raise halt[0]

        pruned = removed_files = 0
        if not self.limit:
            # Entries for images no post references any more, and files no entry accounts for.
            for src in [k for k in images if k not in jobs]:
                del images[src]
                pruned += 1
            wanted: dict[Path, set[str]] = {}
            for src, (_, dirs) in jobs.items():
                name = (images.get(src) or {}).get("file")
                for d in dirs:
                    wanted.setdefault(d / "images", set()).update([name] if name else [])
            for image_dir in self.layout.content.glob("*/*/images"):
                keep = wanted.get(image_dir, set())
                for child in image_dir.iterdir():
                    if child.is_file() and child.name not in keep:
                        child.unlink()
                        removed_files += 1
        manifest["updated_at"] = now_iso()
        write_json(manifest_path, manifest)
        self.report["steps"]["images"] = {"unique_images": len(jobs), **counters, "stale_entries_pruned": pruned,
                                          "orphan_files_removed": removed_files}
        self.log(f"  unique={len(jobs)} {counters} pruned={pruned} orphans_removed={removed_files}")

    @staticmethod
    def _image_name(src: str, ctype: str | None, unique: bool) -> str:
        name = image_basename(src, ctype, unique=unique)
        if os.path.splitext(name)[1] == ".img":
            name = os.path.splitext(name)[0] + IMAGE_CT_EXT.get(ctype or "", ".img")
        return name

    def _ensure_image(self, ref: ImageRef, dirs: list[Path], entry: dict | None, snapshot: str | None = None,
                      unique: bool = False) -> dict:
        held: Path | None = None   # a copy on disk that holds exactly the bytes the manifest describes
        if entry and entry.get("file"):
            # Also where the post was before it moved to another section or was renamed: that copy
            # is copied to the new place below, before the image step prunes the old folder.
            earlier = [where for name in entry.get("posts") or [] if is_safe_component(name)
                       for where in sorted(self.layout.content.glob(f"*/{glob_escape(name)}")) if where not in dirs]
            for d in list(dirs) + earlier:
                cand = d / "images" / entry["file"]
                if (cand.is_file() and cand.stat().st_size == entry.get("bytes")
                        and sha256_file(cand) == entry.get("sha256")):
                    held = cand
                    break
        if unique and entry and entry.get("file"):
            name = self._image_name(ref.src, entry.get("content_type"), True)
            if name != entry["file"]:
                # Stored under a name it shares with another image of the same post. With the right
                # bytes in hand the copy only needs its own name; otherwise it is fetched again.
                entry = {**entry, "file": name} if held is not None else None
        if entry is None:
            held = None
        existing = None if self.force else held
        fresh = False
        if existing is None:
            first = dirs[0] / "images"
            first.mkdir(parents=True, exist_ok=True)
            tmp = first / f".dl-{hashlib.sha1(ref.src.encode()).hexdigest()[:16]}"
            candidates = [("origin", ref.src)]
            if urlsplit(ref.src).netloc != "substackcdn.com":
                candidates.append(("cdn", "https://substackcdn.com/image/fetch/" + quote(ref.src, safe="")))
            if ref.fallback and ref.fallback != ref.src:
                candidates.append(("html-src", ref.fallback))
            if snapshot:   # the image as the Internet Archive saved it alongside the page
                candidates.append(("wayback", f"https://{WAYBACK_HOST}/web/{snapshot}im_/{ref.src}"))
            last = "no candidate URL"
            chosen = None
            for via, url in candidates:
                try:
                    resp = self.client.get(url, dest=tmp, max_bytes=MAX_IMAGE_BYTES,
                                           headers={"accept": "image/png,image/jpeg,image/gif,image/webp,image/*;q=0.8"})
                except HttpError as exc:
                    last = str(exc)
                    continue
                if not resp.ok:
                    last = f"HTTP {resp.status} via {via}"
                    continue
                ctype = sniff_image(tmp) or (resp.content_type if resp.content_type.startswith("image/") else None)
                if not ctype or resp.size == 0:
                    last = f"not an image via {via} ({resp.content_type}, {resp.size} bytes)"
                    tmp.unlink(missing_ok=True)
                    continue
                chosen = (via, ctype, resp)
                break
            if chosen is None:
                tmp.unlink(missing_ok=True)
                if held is None:
                    return {"error": last}
                # A forced refresh that failed must not cost the copy we already have.
                self._error("images", ref.src, f"refresh failed, kept the stored copy: {last}")
                existing = held
            else:
                via, ctype, resp = chosen
                name = self._image_name(ref.src, ctype, unique)
                existing = first / name
                os.replace(tmp, existing)
                entry = {"file": name, "bytes": resp.size, "sha256": resp.sha256, "content_type": ctype, "via": via}
                fresh = True
        assert entry is not None
        for d in dirs:
            target = d / "images" / entry["file"]
            if target == existing:
                continue
            # Every copy is compared by content: a stale copy of the same length is still stale.
            if (not target.is_file() or target.stat().st_size != entry["bytes"]
                    or sha256_file(target) != entry["sha256"]):
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(existing, target)
        out = dict(entry)
        out.pop("refresh_error", None)
        out["posts"] = sorted({d.name for d in dirs})
        out["_fresh"] = fresh
        return out

    # ----------------------------------------------------------------- media
    def sync_media(self) -> None:
        manifest_path = self.layout.manifests / "media.json"
        manifest = read_json(manifest_path, {"media": {}}) or {"media": {}}
        entries: dict[str, dict] = manifest.setdefault("media", {})
        _, media = self.collect_embeds()
        by_slug = {p["slug"]: p for p in self._raw_posts()}
        sections = self._sections_by_id()
        downloaded = reused = failed = 0
        for uid, info in sorted(media.items()):
            owner = next((by_slug[s] for s in info["slugs"] if s in by_slug), None)
            if owner is None:
                continue
            entry = entries.get(uid)
            if entry and entry.get("path") and (self.layout.root / entry["path"]).is_file() and not self.force:
                reused += 1
                continue
            meta = read_json(self.layout.raw_media / f"{uid}.json", {}) or {}
            media_type = meta.get("media_type") or info["type"]
            media_dir = self.post_dir(owner, sections) / "media"
            tmp = media_dir / f".dl-{uid}"
            resp = None
            problem = "no endpoint tried"
            # Paid podcast audio answers 401 on /audio/upload/<id>/src yet is served by the
            # /video/upload/<id>/src endpoint, so both are tried, preferred kind first.
            for endpoint in dict.fromkeys([media_type, "video", "audio"]):
                try:
                    attempt = self.client.get(self.api.media_src_url(uid, endpoint), dest=tmp,
                                              max_bytes=MAX_DOWNLOAD_BYTES)
                except HttpError as exc:
                    problem = str(exc)
                    continue
                if attempt.ok and attempt.size > 0:
                    resp = attempt
                    break
                problem = f"HTTP {attempt.status} from the {endpoint} endpoint"
                tmp.unlink(missing_ok=True)
            if resp is None:
                failed += 1
                self._error("media", uid, problem)
                continue
            ext = sniff_media(tmp) or os.path.splitext(urlsplit(resp.url).path)[1].lower()
            if ext not in (".mp3", ".m4a", ".mp4", ".wav", ".aac", ".ogg", ".webm", ".mov"):
                ext = ".mp4" if media_type == "video" else ".mp3"
            stem = slugify(os.path.splitext(meta.get("name") or uid)[0], 70)
            too_big = resp.size > MAX_GIT_BYTES
            target_dir = (self.layout.large_media / owner["slug"]) if too_big else media_dir
            taken = {e.get("path") for k, e in entries.items() if k != uid}
            # Another upload of the same post can carry the same name; the upload id tells them apart.
            for name in (f"{stem}{ext}", f"{stem}-{uid[:8]}{ext}", f"{stem}-{uid}{ext}"):
                name = not_a_device_name(name)
                if self.layout.rel(target_dir / name) not in taken:
                    break
            target = target_dir / name
            target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(tmp, target)
            entries[uid] = {
                "path": self.layout.rel(target), "bytes": resp.size, "sha256": resp.sha256,
                "media_type": media_type, "role": info["role"], "posts": info["slugs"],
                "original_name": meta.get("name"), "duration": meta.get("duration"),
                "tracked_in_git": not too_big,
            }
            downloaded += 1
            self.log(f"  media {name} {resp.size / 1e6:.1f} MB{' (too large for git -> large-media/)' if too_big else ''}")
            write_json(manifest_path, manifest)
        manifest["updated_at"] = now_iso()
        write_json(manifest_path, manifest)
        self.report["steps"]["media"] = {"found": len(media), "downloaded": downloaded, "reused": reused, "failed": failed}
        self.log(f"  found={len(media)} downloaded={downloaded} reused={reused} failed={failed}")

    # ----------------------------------------------------------------- downloads (Google)
    def collect_google_refs(self) -> dict[str, dict]:
        found: dict[str, dict] = {}

        def note(ref: GoogleRef, slug: str, text: str, where: str) -> None:
            entry = found.setdefault(ref.key, {"ref": ref, "linked_from": []})
            link = {"slug": slug, "text": (text or "")[:200], "where": where}
            if link not in entry["linked_from"]:
                entry["linked_from"].append(link)

        for post in self._raw_posts():
            for href, text in iter_links(soup_of(post.get("body_html") or "")):
                ref = parse_google_ref(href)
                if ref:
                    note(ref, post["slug"], text, "post")
            thread = read_json(self.layout.raw_comments / f"{safe_filename(post['slug'])}.json")
            if thread:
                stack = list(thread.get("comments") or [])
                while stack:
                    c = stack.pop()
                    stack.extend(c.get("children") or [])
                    for url in re.findall(r"https?://[^\s<>\")\]]+", c.get("body") or ""):
                        ref = parse_google_ref(url.rstrip(".,;"))
                        if ref:
                            note(ref, post["slug"], "", "comment")
        return found

    def sync_downloads(self) -> None:
        manifest_path = self.layout.manifests / "downloads.json"
        manifest = read_json(manifest_path, {"downloads": {}}) or {"downloads": {}}
        entries: dict[str, dict] = manifest.setdefault("downloads", {})
        found = self.collect_google_refs()
        counters = {"downloaded": 0, "reused": 0, "failed": 0}
        try:
            self._sync_download_items(found, entries, counters, manifest, manifest_path)
        except NetworkDown:
            write_json(manifest_path, manifest)   # what was done before the network went away
            raise
        manifest["updated_at"] = now_iso()
        write_json(manifest_path, manifest)
        self.report["steps"]["downloads"] = {"unique_links": len(found), **counters}
        self.log(f"  unique_links={len(found)} {counters}")

    def _sync_download_items(self, found: dict, entries: dict, counters: dict, manifest: dict, manifest_path: Path) -> None:
        for index, (key, item) in enumerate(sorted(found.items()), 1):
            ref: GoogleRef = item["ref"]
            entry = entries.get(key) or {}
            self._recover_interrupted_swap(entry, ref)
            have = entry.get("status") == "ok" and entry.get("path") and (self.layout.root / entry["path"]).is_file()
            if have and not self.force:
                entry["linked_from"] = item["linked_from"]
                counters["reused"] += 1
            else:
                try:
                    fresh = self._fetch_google(ref, held=entry if have else None)
                except NetworkDown:
                    raise
                except HttpError as exc:
                    fresh = {"status": "error", "reason": str(exc)}
                except Exception as exc:  # noqa: BLE001 - one bad file must not stop the run
                    fresh = {"status": "error", "reason": f"{type(exc).__name__}: {strip_url_queries(str(exc))[:200]}"}
                if fresh["status"] != "ok" and have:
                    # A refresh that failed must not cost the record of the copy already held.
                    entry = {**entry, "linked_from": item["linked_from"], "refresh_error": fresh.get("reason", "unknown")}
                    counters["failed"] += 1
                    self._error("downloads", key, f"refresh failed, kept the stored copy: {fresh.get('reason', 'unknown')}")
                else:
                    superseded = entry.get("dir")
                    retired = fresh.pop("_retired", None)
                    entry = fresh
                    entry.update({"kind": ref.kind, "id": ref.id, "source_url": ref.url,
                                  "linked_from": item["linked_from"]})
                    if entry["status"] == "ok":
                        counters["downloaded"] += 1
                        # Recorded first: the copy it replaces goes only once the manifest names the new one.
                        entries[key] = entry
                        write_json(manifest_path, manifest)
                        if retired:
                            shutil.rmtree(retired, ignore_errors=True)
                        if superseded and superseded != entry["dir"]:
                            self._remove_superseded_download(superseded, ref)
                        if entry.get("not_extracted"):
                            self._error("downloads", key, f"{len(entry['not_extracted'])} member(s) of the archive could "
                                                          "not be unpacked (damaged or encrypted); the archive is kept")
                    else:
                        counters["failed"] += 1
                        self._error("downloads", key, entry.get("reason", "unknown"))
            entries[key] = entry
            if index % 20 == 0:
                self.log(f"  downloads {index}/{len(found)} {counters}")
                write_json(manifest_path, manifest)

    def _recover_interrupted_swap(self, entry: dict, ref: GoogleRef) -> None:
        """A run stopped between moving a download's folder aside and moving its replacement in:
        the folder set aside is the stored copy, so it is put back."""
        if entry.get("status") != "ok" or not entry.get("dir"):
            return
        home = self.layout.root / entry["dir"]
        retired = home.parent / f".old-{ref.id}"
        if retired.is_dir() and not home.exists():
            os.replace(retired, home)

    def _remove_superseded_download(self, rel_dir: str, ref: GoogleRef) -> None:
        """The same file was fetched again under another name (renamed upstream, or now too large for
        git): its former folder is no longer described by the manifest, so it goes."""
        old = self.layout.root / rel_dir
        homes = (self.layout.downloads / ref.kind, self.layout.large_media / "downloads" / ref.kind)
        if old.parent in homes and old.name.endswith(f"__{ref.id}") and old.is_dir() and not old.is_symlink():
            shutil.rmtree(old, ignore_errors=True)

    def _fetch_google(self, ref: GoogleRef, held: dict | None = None) -> dict:
        """Download one linked file into its folder. ``held``: the entry of the copy already stored, if
        any; it is not replaced by a copy that cannot be unpacked or converted where it could."""
        kind_dir = self.layout.downloads / ref.kind
        kind_dir.mkdir(parents=True, exist_ok=True)
        tmp = kind_dir / f".dl-{ref.id}"
        if ref.kind == "gdrive":
            urls = [(f"https://drive.usercontent.google.com/download?id={ref.id}&export=download&confirm=t", None)]
        elif ref.kind == "gsheet":
            urls = [(f"https://docs.google.com/spreadsheets/d/{ref.id}/export?format=xlsx", ".xlsx")]
        elif ref.kind == "gslides":
            urls = [(f"https://docs.google.com/presentation/d/{ref.id}/export/pdf", ".pdf")]
        elif ref.kind == "gdoc":
            urls = [(f"https://docs.google.com/document/d/{ref.id}/export?format=docx", ".docx")]
        else:
            return {"status": "error", "reason": f"{ref.kind} links cannot be downloaded without the Drive API"}

        url, default_ext = urls[0]
        resp = self.client.get(url, dest=tmp, max_bytes=MAX_DOWNLOAD_BYTES)
        if resp.ok and resp.content_type == "text/html" and ref.kind == "gdrive":
            # Either the large-file interstitial (has a confirm form) or an access/quota page.
            page = _read_start(tmp)
            tmp.unlink(missing_ok=True)
            form = dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', page))
            if form.get("uuid"):
                retry = ("https://drive.usercontent.google.com/download?" +
                         "&".join(f"{k}={quote(v, safe='')}" for k, v in form.items()))
                resp = self.client.get(retry, dest=tmp, max_bytes=MAX_DOWNLOAD_BYTES)
            else:
                return {"status": "error", "reason": classify_google_html(page, resp.url)}
        if not resp.ok:
            tmp.unlink(missing_ok=True)
            reason = {401: "requires Google sign-in (file is not link-shared)", 403: "access denied by Google",
                      404: "file no longer exists", 429: "Google rate limit"}.get(resp.status, f"HTTP {resp.status}")
            return {"status": "error", "reason": reason}
        if resp.content_type == "text/html" or urlsplit(resp.url).netloc == "accounts.google.com":
            page = _read_start(tmp)
            tmp.unlink(missing_ok=True)
            return {"status": "error", "reason": classify_google_html(page, resp.url)}

        filename = safe_filename(content_disposition_filename(resp.headers.get("Content-Disposition")) or "",
                                 fallback=f"{ref.id}{default_ext or '.bin'}")
        if default_ext and not filename.lower().endswith(default_ext):
            filename += default_ext
        problem = not_intact(tmp, os.path.splitext(filename)[1])
        if problem:
            # Never stored, so never swapped in for a good copy held from an earlier run.
            tmp.unlink(missing_ok=True)
            return {"status": "error", "reason": f"download rejected: {problem}"}
        stem = os.path.splitext(filename)[0]
        too_big = resp.size > MAX_GIT_BYTES
        base = (self.layout.large_media / "downloads" / ref.kind) if too_big else kind_dir
        target_dir = base / f"{slugify(stem, 70)}__{ref.id}"
        # Built next to its final place and swapped in whole: the folder already held is given up
        # only when its replacement, unpacked files included, is complete.
        staging = base / f".new-{ref.id}"
        retired = base / f".old-{ref.id}"
        for leftover in (staging, retired):
            if leftover.exists():
                shutil.rmtree(leftover)
        base.mkdir(parents=True, exist_ok=True)
        staging.mkdir()
        try:
            os.replace(tmp, staging / filename)
            extra = postprocess_download(staging / filename, staging)
            if held and held.get("extracted") and not extra.get("extracted"):
                raise ValueError("the new copy could not be unpacked or converted, the stored one could")
            if target_dir.exists():
                os.replace(target_dir, retired)
            try:
                os.replace(staging, target_dir)
            except OSError:
                if retired.exists():
                    os.replace(retired, target_dir)
                raise
        except BaseException:
            tmp.unlink(missing_ok=True)
            shutil.rmtree(staging, ignore_errors=True)
            raise
        target = target_dir / filename
        entry = {
            "status": "ok", "filename": filename, "path": self.layout.rel(target), "dir": self.layout.rel(target_dir),
            "bytes": resp.size, "sha256": resp.sha256, "content_type": resp.content_type,
            "fetched_at": now_iso(), "tracked_in_git": not too_big,
        }
        entry.update(extra)
        if retired.exists():
            entry["_retired"] = str(retired)    # removed by the caller once the manifest is written
        return entry


def post_image_refs(post: dict) -> list[ImageRef]:
    """The images a post shows: those in its body, then its cover image."""
    refs = iter_image_refs(soup_of(post.get("body_html") or ""))
    cover = post.get("cover_image")
    if cover and not any(r.src == image_key(cover) for r in refs):
        refs.append(ImageRef(src=image_key(cover), fallback=cover, alt="cover image"))
    return refs


def not_intact(path: Path, ext: str) -> str | None:
    """Why a downloaded file cannot be what its name says it is (None when it can be)."""
    if path.stat().st_size == 0:
        return "the file is empty"
    ext = ext.lower()
    if ext in (".zip", ".xlsx", ".docx", ".pptx") and not zipfile.is_zipfile(path):
        return f"the {ext} file is not a readable archive"
    if ext == ".pdf":
        with path.open("rb") as fh:
            if fh.read(5) != b"%PDF-":
                return "the .pdf file does not start like a PDF"
    return None


def _read_start(path: Path, chars: int = 60000) -> str:
    """The beginning of a text file, without reading the rest of it."""
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        return fh.read(chars)


def classify_google_html(page: str, final_url: str) -> str:
    low = page.lower()
    if "accounts.google.com" in final_url or "servicelogin" in low or "sign in" in low and "google account" in low:
        return "requires Google sign-in (file is not link-shared)"
    if "quota" in low or "too many users have viewed or downloaded" in low:
        return "Google download quota exceeded for this file (retry later)"
    if "file does not exist" in low or "error 404" in low or "not found" in low:
        return "file no longer exists"
    if "you need access" in low or "request access" in low or "access denied" in low:
        return "requires Google sign-in (file is not link-shared)"
    title = re.search(r"<title>(.*?)</title>", page, re.S | re.I)
    shown = strip_url_queries(" ".join(title.group(1).split()))[:80] if title else "no title"
    return f"unexpected HTML page from Google ({shown})"


def postprocess_download(target: Path, target_dir: Path) -> dict:
    """Make the payload searchable: unzip sources, flatten workbooks to CSV, extract PDF text."""
    extra: dict = {}
    lower = target.name.lower()
    if zipfile.is_zipfile(target) and not lower.endswith((".xlsx", ".docx", ".pptx")):
        extra["zip_members"] = zip_listing(target)
        unreadable: list[str] = []
        extracted = extract_text_sources(target, target_dir / "src", unreadable)
        if extracted:
            extra["extracted"] = [f"src/{name}" for name in extracted]
        if unreadable:
            extra["not_extracted"] = unreadable[:50]
    elif lower.endswith(".xlsx"):
        sheets = xlsx_to_csv(target, target_dir / "sheets")
        if sheets:
            extra["extracted"] = sheets
    elif lower.endswith(".pdf"):
        text_path = target_dir / (os.path.splitext(target.name)[0] + ".txt")
        if pdf_to_text(target, text_path):
            extra["extracted"] = [text_path.name]
    return extra


def compact_transcript(raw) -> list[dict]:
    """Substack transcripts are word-level; keep segment text, timing and the dominant speaker."""
    segments = []
    for seg in raw if isinstance(raw, list) else raw.get("segments", []):
        speakers: dict[str, int] = {}
        for word in seg.get("words") or []:
            if word.get("speaker"):
                speakers[word["speaker"]] = speakers.get(word["speaker"], 0) + 1
        speaker = max(speakers, key=speakers.get) if speakers else seg.get("speaker")
        text = (seg.get("text") or "").strip()
        if text:
            segments.append({"start": round(float(seg.get("start") or 0), 2), "end": round(float(seg.get("end") or 0), 2),
                             "speaker": speaker, "text": text})
    return segments
