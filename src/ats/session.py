"""Browser session recovered from a HAR export.

The HAR is the only place credentials come from. Nothing in this module writes
cookies to disk: the jar lives in memory for the duration of one command.
"""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from .paths import PUBLICATION_HOST

# Only these cookies are ever replayed. Analytics/ads cookies in the HAR are ignored. ``ats_member`` is
# the atsforwardtest.com members' session; a session only ever holds cookies for its own hosts.
SESSION_COOKIE_NAMES = ("substack.sid", "substack.lli", "cf_clearance", "__cf_bm", "ats_member")

# Header names copied from the recorded browser request. Cloudflare's clearance cookie is
# tied to the user agent that earned it, so the session must present the same one.
BROWSER_HEADER_NAMES = (
    "user-agent",
    "accept-language",
    "sec-ch-ua",
    "sec-ch-ua-mobile",
    "sec-ch-ua-platform",
)

SESSION_HOSTS = (PUBLICATION_HOST, "substack.com")


class SessionError(RuntimeError):
    pass


@dataclass
class Session:
    cookies: dict[str, dict[str, str]]
    browser_headers: dict[str, str]
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)

    @classmethod
    def from_har(cls, har_path: str | Path, hosts: tuple[str, ...] = SESSION_HOSTS) -> "Session":
        path = Path(har_path).expanduser()
        if not path.is_file():
            raise SessionError(f"HAR file not found: {path}")
        with path.open("r", encoding="utf-8") as fh:
            entries = json.load(fh)["log"]["entries"]

        cookies: dict[str, dict[str, str]] = {h: {} for h in hosts}
        headers: dict[str, str] = {}
        for entry in entries:
            req, resp = entry["request"], entry["response"]
            address = urlsplit(req["url"])
            host = address.netloc
            if address.scheme != "https" or host not in cookies:
                continue   # the session is only ever taken from, and shown to, the TLS address
            jar = cookies[host]
            # Entries are chronological, so later values overwrite earlier ones.
            for c in req.get("cookies", []):
                if c["name"] in SESSION_COOKIE_NAMES and c.get("value"):
                    jar[c["name"]] = c["value"]
            for c in resp.get("cookies", []):
                if c["name"] in SESSION_COOKIE_NAMES and c.get("value"):
                    jar[c["name"]] = c["value"]
            if host == PUBLICATION_HOST and not headers:
                for h in req.get("headers", []):
                    if h["name"].lower() in BROWSER_HEADER_NAMES:
                        headers[h["name"].lower()] = h["value"]

        if "substack.sid" not in cookies.get(PUBLICATION_HOST, {}):
            raise SessionError(
                f"No substack.sid cookie for {PUBLICATION_HOST} in {path.name}. "
                "Export the HAR from a logged-in tab on the publication (with 'sensitive data' included)."
            )
        if "user-agent" not in headers:
            raise SessionError("HAR has no recorded user-agent header for the publication host.")
        return cls(cookies=cookies, browser_headers=headers)

    def allows(self, host: str) -> bool:
        return host in self.cookies and bool(self.cookies[host])

    def cookie_header(self, host: str) -> str | None:
        """Cookie header for an exact host match. Never falls back to a parent/sibling domain."""
        with self._lock:
            jar = self.cookies.get(host)
            if not jar:
                return None
            return "; ".join(f"{k}={v}" for k, v in jar.items())

    def absorb_set_cookie(self, host: str, set_cookie_headers: list[str]) -> None:
        """Keep rotating cookies (__cf_bm, substack.sid) fresh during a long run."""
        if host not in self.cookies:
            return
        with self._lock:
            for raw in set_cookie_headers:
                first = raw.split(";", 1)[0]
                if "=" not in first:
                    continue
                name, value = first.split("=", 1)
                name = name.strip()
                if name in SESSION_COOKIE_NAMES and value:
                    self.cookies[host][name] = value.strip()

    def secret_values(self) -> list[str]:
        """Cookie values, for the pre-commit leak scan. Never print these."""
        with self._lock:
            return sorted({v for jar in self.cookies.values() for v in jar.values() if len(v) >= 12})
