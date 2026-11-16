"""Thin wrapper over the publication's JSON endpoints, plus sanitisers for what gets stored.

Everything here was verified against the live site with the recorded session:
  /api/v1/archive?sort=new&limit=N[&cursor=…]   -> {"posts": [...], "nextCursor": "..."}
  /api/v1/posts/<slug>                           -> full post (body_html when entitled)
  /api/v1/post/<id>/comments?all_comments=true   -> {"comments": [tree]}
  /api/v1/poll/<id>                              -> poll question/options/totals
  /api/v1/video/upload/<id>                      -> media upload metadata (+ transcription)
  /api/v1/{audio,video}/upload/<id>/src          -> 302 to the media file
  /sitemap.xml                                   -> every public /p/<slug> incl. standalone pages
"""

from __future__ import annotations

import html
import json
import re
from typing import Any, Iterator
from urllib.parse import quote, urlsplit, urlunsplit

from .http import Client, HttpError
from .paths import PUBLICATION_HOST, PUBLICATION_URL

ARCHIVE_PAGE_SIZE = 25

# Reader-specific state returned by an authenticated session. It describes the subscriber,
# not the publication, so it is stripped before anything is written to the repo.
READER_STATE_KEYS = frozenset({
    "is_viewed", "read_progress", "max_read_progress", "audio_progress", "max_audio_progress",
    "video_progress", "max_video_progress", "is_saved", "saved_at", "reaction", "restacked",
    "inboxItem", "unlockedWithIP", "unlockedWithCampaign", "oneOffUnlockOffer", "is_geoblocked",
    "postCountryBlocks", "headlineTest", "top_exclusions", "pins", "section_pins",
    "themeVariables", "coverImagePalette", "sponsorshipEditionBanner", "vg_wort_pixel_url",
})

COMMENT_KEEP_KEYS = (
    "id", "date", "edited_at", "name", "body", "deleted", "type", "ancestor_path",
    "reaction_count", "children_count",
)

_SIGNED_QUERY = re.compile(r"(?i)(token|signature|key-pair-id|expires|x-amz-[a-z-]+|policy)=")


class NotEntitled(RuntimeError):
    pass


def strip_signed_query(value: str) -> str:
    """Remove query strings that carry bearer tokens or expiring signatures from a URL."""
    if not value.startswith(("http://", "https://", "s3://")) or "?" not in value:
        return value
    parts = urlsplit(value)
    if parts.query and _SIGNED_QUERY.search(parts.query):
        return urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
    return value


# Substack personalises share buttons inside body_html with a signed per-reader token
# (payload: {"user_id": <reader>, "sub": "post-reaction", ...}). It identifies and can act for
# the subscriber, so it is redacted wherever it appears in stored HTML or text. Expiring
# signatures of signed addresses that sit inside running text or HTML go the same way.
_READER_TOKEN = re.compile(
    r"(?<=[?&;])(?:(token)=[A-Za-z0-9._~%-]{40,}"
    r"|((?i:signature|x-amz-signature|x-amz-security-token|x-amz-credential|key-pair-id|policy))=[A-Za-z0-9._~%/+=-]{16,})")


def redact_reader_tokens(text: str) -> str:
    return _READER_TOKEN.sub(lambda m: f"{m.group(1) or m.group(2)}=REDACTED", text)


def scrub(obj: Any, drop_keys: frozenset[str] = READER_STATE_KEYS) -> Any:
    """Recursively drop reader-state keys, de-sign URLs and redact per-reader tokens.

    ``body_html`` is otherwise preserved exactly as served.
    """
    if isinstance(obj, dict):
        return {k: (redact_reader_tokens(v) if k == "body_html" and isinstance(v, str) else scrub(v, drop_keys))
                for k, v in obj.items() if k not in drop_keys}
    if isinstance(obj, list):
        return [scrub(v, drop_keys) for v in obj]
    if isinstance(obj, str):
        return redact_reader_tokens(strip_signed_query(obj))
    return obj


def sanitize_comment(c: dict, author_id: int | None) -> dict:
    out = scrub({k: c.get(k) for k in COMMENT_KEEP_KEYS if k in c})
    out["is_author"] = bool(author_id and c.get("user_id") == author_id)
    out["pinned"] = bool(c.get("pinned_by_user_id"))
    out["children"] = [sanitize_comment(ch, author_id) for ch in (c.get("children") or [])]
    return out


def count_comments(tree: list[dict]) -> int:
    return sum(1 + count_comments(c.get("children") or []) for c in tree)


class Substack:
    def __init__(self, client: Client, base_url: str = PUBLICATION_URL) -> None:
        self.client = client
        self.base = base_url.rstrip("/")

    # ---------------------------------------------------------------- identity
    def subscription(self) -> dict:
        """Entitlement check. Returns only non-identifying fields."""
        resp = self.client.get(f"{self.base}/api/v1/subscription")
        if resp.status in (401, 403):
            raise NotEntitled("The recorded session is not logged in (or has expired). Export a fresh HAR.")
        data = resp.raise_for_status().json()
        return {
            "membership_state": data.get("membership_state"),
            "is_subscribed": bool(data.get("is_subscribed")),
            "is_founding": bool(data.get("is_founding")),
            "status": data.get("status"),
        }

    # ---------------------------------------------------------------- listing
    def iter_archive(self, sort: str = "new") -> Iterator[dict]:
        cursor: str | None = None
        seen: set[int] = set()
        while True:
            url = f"{self.base}/api/v1/archive?sort={sort}&search=&limit={ARCHIVE_PAGE_SIZE}"
            if cursor:
                url += "&cursor=" + quote(cursor, safe="")
            data = self.client.get_json(url)
            batch = data.get("posts") if isinstance(data, dict) else data
            fresh = [p for p in (batch or []) if p["id"] not in seen]
            for post in fresh:
                seen.add(post["id"])
                yield post
            cursor = data.get("nextCursor") if isinstance(data, dict) else None
            if not fresh or not cursor:
                return

    def sitemap(self) -> dict:
        """sitemap.xml as {"post_slugs": [...], "other_paths": [...], "lastmod": {slug: "YYYY-MM-DD"}}.

        ``lastmod`` is the day the post was last edited (it equals ``updated_at`` of the post
        payload), which the archive listing does not carry.
        """
        xml = self.client.get(f"{self.base}/sitemap.xml").raise_for_status().text()
        return parse_sitemap(xml)

    def sitemap_slugs(self) -> tuple[list[str], list[str]]:
        """(post slugs, other site paths) from sitemap.xml."""
        data = self.sitemap()
        return data["post_slugs"], data["other_paths"]

    # ---------------------------------------------------------------- one post
    def post(self, slug: str) -> dict:
        return self.client.get_json(f"{self.base}/api/v1/posts/{quote(slug, safe='')}")

    def comments(self, post_id: int) -> list[dict] | None:
        """The comment tree, or None when the site has no such thread any more (post deleted)."""
        url = f"{self.base}/api/v1/post/{post_id}/comments?token=&all_comments=true&sort=oldest_first"
        resp = self.client.get(url)
        if resp.status == 404:
            return None
        return resp.raise_for_status().json().get("comments") or []

    def poll(self, poll_id: int) -> dict | None:
        resp = self.client.get(f"{self.base}/api/v1/poll/{poll_id}")
        return resp.json() if resp.ok else None

    def media_upload(self, upload_id: str) -> dict | None:
        resp = self.client.get(f"{self.base}/api/v1/video/upload/{upload_id}")
        return resp.json() if resp.ok else None

    def media_src_url(self, upload_id: str, media_type: str) -> str:
        kind = "audio" if media_type == "audio" else "video"
        return f"{self.base}/api/v1/{kind}/upload/{upload_id}/src"

    # ---------------------------------------------------------------- site pages
    def page_preloads(self, path: str) -> dict:
        """The JSON blob Substack embeds in every server-rendered page."""
        resp = self.client.get(f"{self.base}{path}", headers={"accept": "text/html"}).raise_for_status()
        m = re.search(r'<script type="application/json" id="preloads-json">(.*?)</script>', resp.text(), re.S)
        if not m:
            raise HttpError(resp.status, resp.url, "no preloads-json block in page")
        raw = m.group(1)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return json.loads(html.unescape(raw))


def parse_sitemap(xml: str) -> dict:
    slugs: list[str] = []
    others: list[str] = []
    lastmod: dict[str, str] = {}
    for block in re.findall(r"<url>(.*?)</url>", xml, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", block)
        if not loc:
            continue
        path = urlsplit(html.unescape(loc.group(1).strip())).path
        if path.startswith("/p/"):
            slug = path[3:].strip("/")
            slugs.append(slug)
            stamp = re.search(r"<lastmod>\s*(\d{4}-\d{2}-\d{2})", block)
            if stamp:
                lastmod[slug] = stamp.group(1)
        elif path.strip("/"):
            others.append(path)
    return {"post_slugs": slugs, "other_paths": others, "lastmod": lastmod}


def is_publication_url(url: str) -> bool:
    return urlsplit(url).netloc == PUBLICATION_HOST
