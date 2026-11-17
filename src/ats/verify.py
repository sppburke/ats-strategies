"""Check that the archive is complete and that nothing private leaked into it.

Integrity (offline): every post has its raw payload and Markdown, every image / media file /
download recorded in a manifest exists with the recorded size and hash, every relative link in the
generated Markdown points at a file that exists, nothing is too large for git.

Privacy: the tree is scanned for session material. Generic patterns (cookies, signed URLs, bearer
tokens) are always checked. With ``--har`` the scan also looks for the literal values belonging to
the reader whose session was used (cookie values, account id, e-mail, payment ids), which are read
from the HAR at run time and never written anywhere.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .paths import Layout
from .sync import MAX_GIT_BYTES, post_image_refs, read_json, safe_filename, write_json

SCAN_DIRS = ("content", "data", "strategies", "downloads", "forwardtest", "rag", "src", "tests")
SCAN_ROOT_FILES = ("README.md", "CLAUDE.md", ".mcp.json", "pyproject.toml", "uv.lock", ".gitignore", ".python-version")
TEXT_SUFFIXES = {".md", ".json", ".txt", ".csv", ".tsv", ".py", ".toml", ".yml", ".yaml", ".cs", ".xml", ".html",
                 ".htm", ".js", ".ts", ".ini", ".cfg", ".sql", ".log", ".vtt", ".pine", ".config", ".xaml", ""}
MAX_TEXT_SCAN_BYTES = 40 * 1024 * 1024

GENERIC_PATTERNS = {
    "session cookie": re.compile(r"(?:substack\.sid|substack\.lli|cf_clearance|__cf_bm|connect\.sid|ats_member)[\"']?\s*[=:]\s*[\"']?[A-Za-z0-9%._-]{16,}"),
    "session cookie (name/value record)": re.compile(
        r"[\"']name[\"']\s*:\s*[\"'](?:substack\.sid|substack\.lli|cf_clearance|__cf_bm|connect\.sid|ats_member)[\"']\s*,\s*"
        r"[\"']value[\"']\s*:\s*[\"'][^\"']{16,}"),
    "per-reader token in URL": re.compile(r"[?&;]token=(?!REDACTED)[A-Za-z0-9._~%-]{40,}"),
    "signed URL (AWS)": re.compile(r"X-Amz-(?:Signature|Credential|Security-Token)=[A-Za-z0-9%/+=_-]{16,}", re.I),
    "signed URL (CloudFront)": re.compile(r"(?:Key-Pair-Id=[A-Z0-9]{10,}|[?&]Signature=[A-Za-z0-9~_-]{40,})"),
    "bearer token": re.compile(r"Authorization[\"']?\s*[:=]\s*[\"']?Bearer\s+[A-Za-z0-9._~+/-]{20,}", re.I),
    "API key": re.compile(r"\b(?:sk-ant-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9]{32,}|ghp_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16})\b"),
    "podcast feed token": re.compile(r"podcast_rss_token[\"']?\s*[:=]\s*[\"'][A-Za-z0-9-]{8,}"),
}
_MD_LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


def _to_base36(number: int) -> str:
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while number:
        number, rem = divmod(number, 36)
        out = digits[rem] + out
    return out or "0"


def reader_secrets(har_path: Path) -> dict[str, list[str]]:
    """Literal values that identify the reader, taken from the HAR. Returned in memory only."""
    from .session import SESSION_HOSTS, Session

    secrets: dict[str, set[str]] = {"cookie value": set(Session.from_har(har_path).secret_values())}

    def add(label: str, value) -> None:
        if value is None or isinstance(value, bool):
            return
        text = str(value).strip()
        if len(text) >= 5:
            secrets.setdefault(label, set()).add(text)

    def from_user(user: dict) -> None:
        add("reader account id", user.get("id"))
        add("reader e-mail", user.get("email"))
        if isinstance(user.get("id"), int):
            add("reader referral code", f"r={_to_base36(user['id'])}")

    def from_subscription(sub: dict) -> None:
        add("reader account id", sub.get("user_id"))
        add("subscription id", sub.get("id"))
        add("reader e-mail", sub.get("email"))
        for key, value in sub.items():
            if isinstance(value, str) and ("stripe" in key or key.endswith("_token") or key in ("token", "rss_token")):
                add("payment or feed token", value)

    with Path(har_path).expanduser().open("r", encoding="utf-8") as fh:
        entries = json.load(fh)["log"]["entries"]
    for entry in entries:
        url = entry["request"]["url"]
        if urlsplit(url).netloc not in SESSION_HOSTS:
            continue
        body = (entry["response"].get("content") or {}).get("text") or ""
        if not body:
            continue
        if "/api/v1/subscription" in url:
            try:
                data = json.loads(body)
            except ValueError:
                continue
            for sub in ([data] if isinstance(data, dict) else data if isinstance(data, list) else []):
                if isinstance(sub, dict):
                    from_subscription(sub)
                    for nested in ("subscription", "user"):
                        if isinstance(sub.get(nested), dict):
                            (from_user if nested == "user" else from_subscription)(sub[nested])
        m = re.search(r'<script type="application/json" id="preloads-json">(.*?)</script>', body, re.S)
        if m:
            try:
                preloads = json.loads(m.group(1))
            except ValueError:
                continue
            if isinstance(preloads.get("user"), dict):
                from_user(preloads["user"])
            if isinstance(preloads.get("subscription"), dict):
                from_subscription(preloads["subscription"])
    return {label: sorted(values) for label, values in secrets.items() if values}


def har_secrets(har_path: Path) -> dict[str, list[str]]:
    """Values from one HAR export that must never appear in the repository: the Substack session's
    cookies with the reader's account ids and e-mail, the atsforwardtest.com session's cookies, and
    every other long cookie value the HAR records (one export can hold both sessions). Kept in memory."""
    from .forwardtest import session_from_har as forwardtest_session
    from .session import SessionError

    found: dict[str, set[str]] = {}

    def merge(more: dict) -> None:
        for label, values in more.items():
            found.setdefault(label, set()).update(values)

    for extract in (reader_secrets, lambda path: {"cookie value": forwardtest_session(path).secret_values()}):
        try:
            merge(extract(har_path))
        except SessionError:
            pass
    values: set[str] = set()
    with Path(har_path).expanduser().open("r", encoding="utf-8") as fh:
        entries = json.load(fh)["log"]["entries"]
    for entry in entries:
        recorded = list(entry["request"].get("cookies") or []) + list((entry.get("response") or {}).get("cookies") or [])
        for header in entry["request"].get("headers") or []:
            if str(header.get("name", "")).lower() == "cookie":
                recorded += [{"value": pair.strip().partition("=")[2]} for pair in str(header.get("value", "")).split(";")]
        for cookie in recorded:
            value = str(cookie.get("value") or "")
            if len(value) >= 16:
                values.add(value)
    merge({"cookie value": values})
    return {label: sorted(values) for label, values in found.items() if values}


def _iter_scan_files(layout: Layout):
    for name in SCAN_ROOT_FILES:
        path = layout.root / name
        if path.is_file():
            yield path
    for top in SCAN_DIRS:
        base = layout.root / top
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and not path.name.endswith((".db-wal", ".db-shm")):
                yield path


def scan_for_secrets(layout: Layout, har: Path | list[Path] | None) -> dict:
    hars = [har] if isinstance(har, (str, Path)) else list(har or [])
    literal: dict[str, list[bytes]] = {}
    numeric: dict[str, list[re.Pattern[bytes]]] = {}
    for one in hars:
        for label, values in har_secrets(one).items():
            for value in values:
                if value.isdigit():
                    numeric.setdefault(label, []).append(re.compile(rb"(?<![0-9.])" + value.encode() + rb"(?![0-9])"))
                elif value.startswith("r="):
                    numeric.setdefault(label, []).append(re.compile(rb"[?&]" + re.escape(value.encode()) + rb"(?![A-Za-z0-9])"))
                else:
                    literal.setdefault(label, []).append(value.encode())
    # Absolute paths of this checkout or home directory would tie the repository to one machine and user.
    for local in {str(Path.home()), str(layout.root.resolve())}:
        if len(local) >= 6 and local.count("/") >= 2:
            literal.setdefault("path on this machine", []).append(local.encode())
    generic = {label: re.compile(p.pattern.encode(), p.flags & ~re.UNICODE) for label, p in GENERIC_PATTERNS.items()}

    findings: list[dict] = []
    scanned = skipped_large = 0
    for path in _iter_scan_files(layout):
        size = path.stat().st_size
        is_text = path.suffix.lower() in TEXT_SUFFIXES
        if is_text and size > MAX_TEXT_SCAN_BYTES:
            skipped_large += 1
            continue
        data = path.read_bytes()
        scanned += 1
        rel = layout.rel(path)
        for label, needles in literal.items():
            for needle in needles:
                count = data.count(needle)
                if count:
                    findings.append({"file": rel, "kind": label, "count": count})
        for label, patterns in numeric.items():
            for pattern in patterns:
                # Account ids are short numbers: only meaningful in text, where digit boundaries exist.
                if not is_text and path.suffix.lower() != ".db":
                    continue
                count = len(pattern.findall(data))
                if count:
                    findings.append({"file": rel, "kind": label, "count": count})
        if is_text or path.suffix.lower() == ".db":
            for label, pattern in generic.items():
                count = len(pattern.findall(data))
                if count:
                    findings.append({"file": rel, "kind": label, "count": count})
    return {"files_scanned": scanned, "text_files_skipped_over_40MB": skipped_large,
            "reader_values_checked": bool(hars), "hars_checked": len(hars), "findings": findings}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check_links(layout: Layout) -> dict:
    broken: list[dict] = []
    checked = 0
    roots = [layout.content, layout.strategies, layout.forwardtest, layout.downloads / "README.md",
             layout.root / "README.md"]
    files: list[Path] = []
    for root in roots:
        if root.is_dir():
            files += sorted(root.rglob("*.md"))
        elif root.is_file():
            files.append(root)
    for path in files:
        in_fence = False
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
            if in_fence:
                continue
            for m in _MD_LINK.finditer(line):
                target = m.group(1)
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith(("#", "//")):
                    continue
                checked += 1
                local = unquote(target.split("#", 1)[0].split("?", 1)[0])
                if not local:
                    continue
                if not (path.parent / local).exists():
                    broken.append({"file": layout.rel(path), "line": line_no, "target": target[:160]})
    return {"relative_links_checked": checked, "broken": len(broken), "examples": broken[:25]}


def verify(layout: Layout, har: Path | list[Path] | None = None, deep: bool = True) -> dict:
    problems: list[str] = []
    report: dict = {}

    # ---- posts
    rows = read_json(layout.manifests / "posts.json", []) or []
    sitemap = read_json(layout.raw_site / "sitemap.json", {}) or {}
    slugs = {r["slug"] for r in rows}
    not_rendered = [r["slug"] for r in rows if not (layout.root / r["dir"] / "index.md").is_file()]
    no_raw = [r["slug"] for r in rows if not (layout.raw_posts / f"{safe_filename(r['slug'])}.json").is_file()]
    missing_from_sitemap = sorted(set(sitemap.get("post_slugs", [])) - slugs)
    empty = [r["slug"] for r in rows if r.get("entitlement") == "empty"]
    preview = [r["slug"] for r in rows if r.get("entitlement") == "preview"]
    report["posts"] = {
        "total": len(rows),
        "by_entitlement": dict(Counter(r.get("entitlement") for r in rows)),
        "by_audience": dict(Counter(r.get("audience") for r in rows)),
        "by_folder": dict(Counter(Path(r["dir"]).parts[1] for r in rows)),
        "unlisted": sorted(r["slug"] for r in rows if not r.get("listed", True) and r.get("source") != "wayback"),
        "recovered_from_internet_archive": sorted(r["slug"] for r in rows if r.get("source") == "wayback"),
        "preview_only": preview,
        "removed_upstream": sorted(r["slug"] for r in rows if r.get("removed_upstream") and r.get("source") != "wayback"),
        "sitemap_posts_not_archived": missing_from_sitemap,
        "not_rendered": not_rendered, "raw_missing": no_raw, "empty_body": empty,
    }
    if not_rendered or no_raw or missing_from_sitemap:
        problems.append("posts: missing raw payloads, Markdown, or sitemap posts not archived")
    missing_posts = read_json(layout.manifests / "missing-posts.json", {}) or {}
    report["linked_posts_gone_upstream"] = sorted((missing_posts.get("missing") or {}).keys())

    # ---- comments
    short: list[dict] = []
    lost: list[dict] = []
    total_comments = threads = 0
    for row in rows:
        thread = read_json(layout.raw_comments / f"{safe_filename(row['slug'])}.json")
        if thread:
            threads += 1
            total_comments += thread.get("total", 0)
        if row.get("source") == "wayback":
            if row.get("comment_count"):   # the thread went with the post; nothing left to fetch
                lost.append({"slug": row["slug"], "comments": row["comment_count"]})
        elif (row.get("comment_count") or 0) > ((thread or {}).get("total", 0)):
            short.append({"slug": row["slug"], "listed": row.get("comment_count"), "archived": (thread or {}).get("total", 0)})
    report["comments"] = {"threads": threads, "comments": total_comments, "posts_with_fewer_than_listed": short,
                          "lost_with_deleted_posts": lost}
    if short:
        problems.append("comments: some threads hold fewer comments than the post reports")

    # ---- images: every image every post shows must be on disk next to that post, intact
    images = (read_json(layout.manifests / "images.json", {}) or {}).get("images", {})
    image_errors = {k: v for k, v in images.items() if "error" in v}
    bad_images: list[str] = []
    files_checked = 0
    unreferenced = 0
    dir_by_slug = {r["slug"]: layout.root / r["dir"] for r in rows}
    required: dict[tuple[str, Path], None] = {}       # (image, post folder), in order
    for path in sorted(layout.raw_posts.glob("*.json")):
        post = read_json(path)
        post_dir = dir_by_slug.get(post.get("slug"))
        for ref in post_image_refs(post):
            if ref.src not in images:
                unreferenced += 1
            elif post_dir is not None:
                required[(ref.src, post_dir)] = None
    for src, post_dir in required:
        entry = images[src]
        if "error" in entry:
            continue
        if not entry.get("file") or not isinstance(entry.get("bytes"), int) or not entry.get("sha256"):
            bad_images.append(f"{src[:120]} (manifest entry incomplete)")
            continue
        target = post_dir / "images" / entry["file"]
        files_checked += 1
        if not target.is_file() or target.stat().st_size != entry["bytes"]:
            bad_images.append(layout.rel(target))
        elif deep and _sha256(target) != entry["sha256"]:
            bad_images.append(layout.rel(target) + " (hash mismatch)")
    report["images"] = {"unique": len(images), "files_checked": files_checked, "download_errors": len(image_errors),
                        "missing_or_damaged": bad_images[:20], "missing_or_damaged_count": len(bad_images),
                        "referenced_but_not_in_manifest": unreferenced,
                        "bytes_unique": sum(v.get("bytes", 0) for v in images.values())}
    if image_errors or bad_images or unreferenced:
        problems.append("images: download errors, damaged files, or references missing from the manifest")

    # ---- media
    media = (read_json(layout.manifests / "media.json", {}) or {}).get("media", {})
    bad_media: list[str] = []
    for uid, e in media.items():
        target = layout.root / e["path"] if e.get("path") else None
        if target is None or not e.get("sha256") or not isinstance(e.get("bytes"), int):
            bad_media.append(f"{uid} (manifest entry incomplete)")
        elif not target.is_file() or target.stat().st_size != e["bytes"]:
            bad_media.append(uid)
        elif deep and _sha256(target) != e["sha256"]:
            bad_media.append(f"{uid} (hash mismatch)")
    transcripts = len(list(layout.raw_media.glob("*.transcript.json"))) if layout.raw_media.is_dir() else 0
    report["media"] = {"files": len(media), "missing_or_damaged": bad_media, "transcripts": transcripts,
                       "outside_git": [e["path"] for e in media.values() if not e.get("tracked_in_git", True)],
                       "bytes": sum(e.get("bytes", 0) for e in media.values())}
    if bad_media:
        problems.append("media: files missing, of the wrong size, or changed")

    # ---- downloads
    downloads = (read_json(layout.manifests / "downloads.json", {}) or {}).get("downloads", {})
    bad_downloads: list[str] = []
    for key, entry in downloads.items():
        if entry.get("status") != "ok":
            continue
        if not entry.get("path") or not entry.get("sha256") or not isinstance(entry.get("bytes"), int):
            bad_downloads.append(key + " (manifest entry incomplete)")
            continue
        target = layout.root / entry["path"]
        if not target.is_file() or target.stat().st_size != entry["bytes"]:
            bad_downloads.append(key)
        elif deep and _sha256(target) != entry["sha256"]:
            bad_downloads.append(key + " (hash mismatch)")
    failed = {k: (v.get("reason") or v.get("status")) for k, v in downloads.items() if v.get("status") != "ok"}
    report["downloads"] = {"total": len(downloads), "ok": len(downloads) - len(failed), "failed": failed,
                           "missing_or_damaged": bad_downloads, "by_kind": dict(Counter(k.split(":")[0] for k in downloads)),
                           "bytes": sum(v.get("bytes") or 0 for v in downloads.values())}
    if bad_downloads:
        problems.append("downloads: files missing or damaged")

    # ---- atsforwardtest.com pages
    from .forwardtest import local_name

    forward = (read_json(layout.manifests / "forwardtest.json", {}) or {}).get("pages", {})
    bad_pages: list[str] = []
    for path, entry in forward.items():
        target = layout.raw_forwardtest / (entry.get("file") or "")
        if not entry.get("file") or not entry.get("sha256"):
            bad_pages.append(f"{path} (manifest entry incomplete)")
        elif entry["file"] != local_name(path):
            bad_pages.append(f"{path} (manifest names an unexpected file)")
        elif not target.is_file() or target.stat().st_size != entry.get("bytes"):
            bad_pages.append(path)
        elif deep and _sha256(target) != entry["sha256"]:
            bad_pages.append(f"{path} (hash mismatch)")
    report["forwardtest"] = {"pages": len(forward), "missing_or_damaged": bad_pages,
                             "gone_upstream": sorted(p for p, e in forward.items() if e.get("gone_since"))}
    if bad_pages:
        problems.append("forwardtest: stored pages missing or damaged")

    # ---- retrieval index: does it describe the files as they are now?
    from .rag.check import check_index

    report["index"] = check_index(layout)
    problems.extend(f"index: {problem}" for problem in report["index"]["problems"])

    # ---- links, sizes, secrets
    report["links"] = check_links(layout)
    if report["links"]["broken"]:
        problems.append("links: relative links in generated Markdown point at missing files")
    too_big = [layout.rel(p) for p in _iter_scan_files(layout) if p.stat().st_size > MAX_GIT_BYTES]
    report["files_too_large_for_git"] = too_big
    if too_big:
        problems.append("size: files above 95 MB are inside tracked folders")
    report["secrets"] = scan_for_secrets(layout, har)
    if report["secrets"]["findings"]:
        problems.append("secrets: session or reader-identifying material found")

    report["problems"] = problems
    report["ok"] = not problems
    stored = json.loads(json.dumps(report))
    write_json(layout.manifests / "verify-report.json", stored)
    return report
