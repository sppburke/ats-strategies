"""A small, polite HTTP client built on urllib.

Why not requests/httpx: the standard library's TLS stack is what the recorded
session was verified against, and this keeps the downloader dependency-free.

Guarantees:
  * session cookies are attached only to the exact hosts the Session owns, and are
    re-evaluated on every redirect hop (urllib's default would forward them); a caller
    cannot add credentials of its own;
  * per-host spacing between requests;
  * bounded retries with backoff on 429/5xx/network errors, and a stop (``NetworkDown``)
    when several requests in a row get no answer at all;
  * downloads stream to ``<name>.part`` and are renamed atomically; answers kept in memory
    are bounded after decompression.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import random
import re
import socket
import threading
import time
import urllib.error
import urllib.request
import zlib
from dataclasses import dataclass
from email.message import Message
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from .session import Session

GENERIC_UA = "Mozilla/5.0 (X11; Linux x86_64) ats-archive/0.1"
RETRY_STATUS = frozenset({408, 425, 429, 500, 502, 503, 504, 520, 521, 522, 523, 524})
REDIRECT_STATUS = frozenset({301, 302, 303, 307, 308})
MAX_REDIRECTS = 8
MAX_MEMORY_BYTES = 256 * 1024 * 1024     # an answer held in memory (API payloads are a few MB at most)
MAX_FAILURES_IN_A_ROW = 3                # requests that got no answer after every retry
# The session is the only source of credentials: these are never taken from a caller.
CREDENTIAL_HEADERS = frozenset({"cookie", "authorization", "proxy-authorization"})


class HttpError(RuntimeError):
    def __init__(self, status: int, url: str, detail: str = ""):
        self.status = status
        self.url = url
        self.detail = detail
        super().__init__(f"HTTP {status} for {_redact(url)}{(': ' + detail) if detail else ''}")


class NetworkDown(RuntimeError):
    """Several requests in a row got no answer. Not an ``HttpError``: the handlers that record one
    failed item and move on must not swallow it."""


def _redact(url: str) -> str:
    """Drop the query string from URLs in messages: signed URLs carry tokens there."""
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}{parts.path}" + ("?…" if parts.query else "")


_URL_QUERY = re.compile(r"(https?://[^\s\"'<>?#]+)\?[^\s\"'<>]*")
_OPAQUE_RUN = re.compile(r"[A-Za-z0-9._~%+/=-]{40,}")


def strip_url_queries(text: str) -> str:
    """``text`` with the query string of every address in it removed: that is where tokens travel."""
    return _URL_QUERY.sub(lambda m: m.group(1) + "?…", text)


def safe_detail(body: bytes) -> str:
    """The start of an error body, fit for a log or a stored report: one line, URL queries and
    long opaque runs (tokens, signatures) removed."""
    text = strip_url_queries(" ".join(body[:400].decode("utf-8", "replace").split()))
    return _OPAQUE_RUN.sub("…", text)[:200]


def _inflate(body: bytes, encoding: str, limit: int) -> bytes:
    """Undo gzip/deflate without ever holding more than ``limit`` decoded bytes.

    ``ValueError`` when the decoded body is larger; ``EOFError`` when the stream stops early
    (the caller retries that, as it does any other broken transfer).
    """
    if encoding not in ("gzip", "deflate"):
        return body
    wbits = 16 + zlib.MAX_WBITS if encoding == "gzip" else zlib.MAX_WBITS
    out, rest = b"", body
    while rest:                       # a gzip body may consist of several members
        unpacker = zlib.decompressobj(wbits)
        out += unpacker.decompress(rest, limit + 1 - len(out))
        if len(out) > limit or unpacker.unconsumed_tail:
            raise ValueError(f"decoded body exceeds {limit} bytes")
        if not unpacker.eof:
            raise EOFError("compressed body ended before its end-of-stream marker")
        rest = unpacker.unused_data.lstrip(b"\x00")
    return out


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None  # surface 3xx to the caller so each hop gets fresh, host-scoped headers


@dataclass
class Response:
    status: int
    url: str
    headers: Message
    body: bytes = b""
    path: Path | None = None
    sha256: str | None = None
    size: int = 0

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300

    @property
    def content_type(self) -> str:
        return (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()

    def json(self):
        return json.loads(self.body)

    def text(self) -> str:
        return self.body.decode("utf-8", "replace")

    def raise_for_status(self) -> "Response":
        if not self.ok:
            raise HttpError(self.status, self.url, safe_detail(self.body))
        return self


class Client:
    def __init__(
        self,
        session: Session | None = None,
        *,
        intervals: dict[str, float] | None = None,
        default_interval: float = 0.2,
        timeout: float = 60.0,
        max_retries: int = 5,
    ) -> None:
        self.session = session
        self.intervals = dict(intervals or {})
        self.default_interval = default_interval
        self.timeout = timeout
        self.max_retries = max_retries
        self._opener = urllib.request.build_opener(_NoRedirect())
        self._guard = threading.Lock()
        self._host_locks: dict[str, threading.Lock] = {}
        self._last: dict[str, float] = {}
        self.request_count = 0
        self._failures_in_a_row = 0

    # ------------------------------------------------------------------ plumbing
    def _throttle(self, host: str) -> None:
        with self._guard:
            lock = self._host_locks.setdefault(host, threading.Lock())
        interval = self.intervals.get(host, self.default_interval)
        with lock:
            wait = self._last.get(host, 0.0) + interval - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self._last[host] = time.monotonic()

    def _headers_for(self, host: str, extra: dict[str, str] | None, binary: bool,
                     secure: bool = True) -> dict[str, str]:
        headers: dict[str, str] = {"accept": "*/*"}
        # The session is presented over TLS only: a plain-http address of a session host gets
        # the same anonymous request as any other site.
        if secure and self.session is not None and self.session.allows(host):
            headers.update(self.session.browser_headers)
            cookie = self.session.cookie_header(host)
            if cookie:
                headers["cookie"] = cookie
        else:
            headers["user-agent"] = GENERIC_UA
        headers["accept-encoding"] = "identity" if binary else "gzip"
        if extra:
            headers.update({k.lower(): v for k, v in extra.items() if k.lower() not in CREDENTIAL_HEADERS})
        return headers

    def _open_once(self, url: str, headers: dict[str, str]):
        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            return self._opener.open(req, timeout=self.timeout)
        except urllib.error.HTTPError as err:  # 3xx/4xx/5xx arrive here; it is also a response object
            return err

    # ------------------------------------------------------------------ public
    def get(
        self,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        dest: Path | None = None,
        max_bytes: int | None = None,
    ) -> Response:
        """GET ``url``. With ``dest`` the body is streamed to disk; otherwise it is returned in memory."""
        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                resp = self._get_following_redirects(url, headers, dest, max_bytes)
            except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError,
                    http.client.HTTPException, zlib.error, EOFError, OSError) as exc:
                last_exc = exc
                self._sleep_backoff(attempt, None)
                continue
            if resp.status in RETRY_STATUS and attempt < self.max_retries:
                self._sleep_backoff(attempt, resp.headers.get("Retry-After"))
                continue
            with self._guard:
                self._failures_in_a_row = 0
            return resp
        detail = strip_url_queries(f"network failure after {self.max_retries + 1} attempts: {last_exc!r}")[:300]
        with self._guard:
            self._failures_in_a_row += 1
            down = self._failures_in_a_row >= MAX_FAILURES_IN_A_ROW
        if down:
            raise NetworkDown(f"{MAX_FAILURES_IN_A_ROW} requests in a row got no answer "
                              f"(last: {_redact(url)}: {detail}); is the network down?")
        raise HttpError(0, url, detail)

    def get_json(self, url: str, **kw):
        return self.get(url, **kw).raise_for_status().json()

    # ------------------------------------------------------------------ internals
    @staticmethod
    def _sleep_backoff(attempt: int, retry_after: str | None) -> None:
        delay = min(60.0, 1.5 * (2 ** attempt)) + random.uniform(0, 0.5)
        if retry_after:
            try:
                delay = max(delay, min(180.0, float(retry_after)))
            except ValueError:
                pass
        time.sleep(delay)

    def _get_following_redirects(self, url, extra_headers, dest, max_bytes) -> Response:
        current = url
        for _ in range(MAX_REDIRECTS + 1):
            parts = urlsplit(current)
            if parts.scheme not in ("http", "https") or not parts.netloc:
                # urllib would also open file:, ftp: and data: addresses found in a page.
                raise HttpError(0, current, "not an http(s) address")
            host, secure = parts.netloc, parts.scheme == "https"
            self._throttle(host)
            with self._guard:
                self.request_count += 1
            raw = self._open_once(current, self._headers_for(host, extra_headers, dest is not None, secure))
            try:
                status = raw.status if hasattr(raw, "status") else raw.code
                hdrs: Message = raw.headers
                if self.session is not None and secure:
                    self.session.absorb_set_cookie(host, hdrs.get_all("Set-Cookie") or [])
                if status in REDIRECT_STATUS and hdrs.get("Location"):
                    current = urljoin(current, hdrs["Location"])
                    continue
                if dest is not None and 200 <= status < 300:
                    return self._stream_to_disk(raw, status, current, hdrs, dest, max_bytes)
                limit = MAX_MEMORY_BYTES if max_bytes is None else max_bytes
                body = raw.read(limit + 1)
                encoding = (hdrs.get("Content-Encoding") or "").strip().lower()
                if not body and encoding in ("gzip", "deflate") and 200 <= status < 300 and status != 204:
                    raise EOFError("a compressed answer arrived without any body")   # retried like any broken transfer
                try:
                    body = _inflate(body, encoding, limit)
                except ValueError as exc:
                    raise HttpError(status, current, str(exc)) from None
                if len(body) > limit:
                    raise HttpError(status, current, f"body exceeds {limit} bytes")
                return Response(status=status, url=current, headers=hdrs, body=body, size=len(body))
            finally:
                raw.close()
        raise HttpError(0, url, "too many redirects")

    @staticmethod
    def _stream_to_disk(raw, status, url, hdrs, dest: Path, max_bytes) -> Response:
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_name(dest.name + ".part")
        digest = hashlib.sha256()
        size = 0
        try:
            with part.open("wb") as fh:
                while True:
                    chunk = raw.read(1 << 16)
                    if not chunk:
                        break
                    size += len(chunk)
                    if max_bytes is not None and size > max_bytes:
                        raise HttpError(status, url, f"body exceeds {max_bytes} bytes")
                    digest.update(chunk)
                    fh.write(chunk)
            expected = hdrs.get("Content-Length")
            if expected and expected.isdigit() and int(expected) != size:
                raise http.client.IncompleteRead(b"", int(expected) - size)
            os.replace(part, dest)
        finally:
            if part.exists():
                part.unlink()
        return Response(status=status, url=url, headers=hdrs, path=dest, sha256=digest.hexdigest(), size=size)
