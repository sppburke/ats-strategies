"""atsforwardtest.com: the author's simulated forward test of the ATS strategies, rebuilt hourly.

``ats forwardtest --har <file>`` downloads every page of the site, the members' research lab
included, with the session in a HAR export of a signed-in tab (cookie ``ats_member``: sent only to
atsforwardtest.com, only over HTTPS, and never written anywhere). Pages are kept as served, minus
the analytics script, under ``data/raw/forwardtest/``. ``render_forwardtest`` (part of ``ats
render``) turns them into Markdown under ``forwardtest/`` and gathers the measures of every
strategy page into ``forwardtest/strategies.csv`` and the overview ``forwardtest/README.md``.

Like the Substack download: GET requests only, one at a time with a pause between them, nothing is
deleted when the site drops a page, and a stored page is never replaced by the sign-in page that an
expired session is shown instead of the members' area.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from .http import Client, HttpError, NetworkDown, strip_url_queries
from .mdutil import front_matter, md_path
from .paths import Layout
from .session import BROWSER_HEADER_NAMES, Session, SessionError
from .sync import is_safe_component, now_iso, read_json, write_json
from .strategy_ids import sort_key

FT_HOST = "atsforwardtest.com"
FT_URL = f"https://{FT_HOST}"
SESSION_COOKIES = ("ats_member", "cf_clearance", "__cf_bm")
# The members' area first, so that an expired session is noticed before anything is stored.
SEEDS = ("/members", "/", "/start", "/faq", "/terms")
EXTRAS = ("/robots.txt", "/sitemap.xml")
PUBLIC_RESOURCES = {"/forward-test.json": "application/json", "/llms.txt": "text/plain"}
MAX_PAGES = 1500
REQUEST_INTERVAL = 1.5          # seconds between two requests
ACCEPT = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
# Never requested: what signs in or out, touches an account, or is the CDN's own machinery.
SKIP = re.compile(r"(?:^|/)(?:cdn-cgi|signin|sign-in|signout|sign-out|login|log-in|logout|log-out|unsubscribe"
                  r"|account|billing|checkout|subscribe)(?:/|$)", re.I)
_ANALYTICS = re.compile(r"<script\b[^>]*(?:cloudflareinsights|data-cf-beacon)[^>]*>\s*</script>\s*", re.I | re.S)
_SIGNIN_ACTION = re.compile(r"sign-?in|log-?in", re.I)
# What a page of measures has and an error or maintenance page lacks.
_SUBSTANCE = (b"<table", b'class="grid"', b"class='grid'", b'class="netbig"', b"class='netbig'")
_MINUS = "−"


class SessionExpired(SessionError):
    """The members' area answered with its sign-in page: the HAR's session no longer works."""


# --------------------------------------------------------------------------- session and addresses
def session_from_har(har_path: str | Path) -> Session:
    """The atsforwardtest.com session recorded in a HAR export (cookies and browser headers)."""
    path = Path(har_path).expanduser()
    if not path.is_file():
        raise SessionError(f"HAR file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        entries = json.load(fh)["log"]["entries"]
    jar: dict[str, str] = {}
    headers: dict[str, str] = {}
    for entry in entries:
        req = entry["request"]
        address = urlsplit(req["url"])
        if address.scheme != "https" or address.netloc != FT_HOST:
            continue        # the session is only ever taken from, and shown to, the site's TLS address
        recorded = list(req.get("cookies") or [])
        for header in req.get("headers") or []:
            if header["name"].lower() == "cookie":
                for pair in header["value"].split(";"):
                    name, _, value = pair.strip().partition("=")
                    recorded.append({"name": name, "value": value})
        recorded += list((entry.get("response") or {}).get("cookies") or [])     # set by the answer: newest
        for cookie in recorded:
            if cookie.get("name") in SESSION_COOKIES and cookie.get("value"):
                jar[cookie["name"]] = cookie["value"]
        if not headers:
            headers = {h["name"].lower(): h["value"] for h in req.get("headers") or []
                       if h["name"].lower() in BROWSER_HEADER_NAMES}
    if "ats_member" not in jar:
        raise SessionError(f"No ats_member cookie for {FT_HOST} in {path.name}. Export the HAR from a tab signed in "
                           "to the members' area, with 'sensitive data' included.")
    if "user-agent" not in headers:
        raise SessionError(f"{path.name} has no recorded user-agent header for {FT_HOST}.")
    return Session(cookies={FT_HOST: jar}, browser_headers=headers)


def canonical_path(path: str) -> str:
    """One spelling per address: '/a//b/' -> '/a/b', '' -> '/'."""
    return re.sub(r"/{2,}", "/", path or "/").rstrip("/") or "/"


def local_name(path: str) -> str | None:
    """Where a page is kept under data/raw/forwardtest/: '/strategy/strategy-159' ->
    'strategy/strategy-159.html', '/' -> 'index.html'. None for an address that is not kept."""
    parts = [p for p in path.split("#", 1)[0].split("?", 1)[0].split("/") if p]
    if not parts:
        return "index.html"
    if len(parts) > 3 or not all(is_safe_component(p) for p in parts) or parts[-1] == "index":
        return None
    if "/" + "/".join(parts) in PUBLIC_RESOURCES:
        return parts[0]
    if parts[-1] in ("robots.txt", "sitemap.xml"):
        return "/".join(parts)
    return "/".join(parts) + ".html"


def site_paths(html: str, base: str = "/") -> set[str]:
    """Pages of this site linked from a page: the path only, without fragment or query."""
    found: set[str] = set()
    for a in BeautifulSoup(html, "html.parser").find_all("a", href=True):
        if a["href"].strip().startswith("#"):
            continue                    # a place on the same page
        parts = urlsplit(urljoin(FT_URL + base, a["href"].strip()))
        if parts.scheme not in ("http", "https") or parts.netloc.lower() != FT_HOST:
            continue
        path = canonical_path(parts.path)
        if not SKIP.search(path) and local_name(path) is not None:
            found.add(path)
    return found


def sitemap_paths(xml: str) -> set[str]:
    found = set()
    for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml):
        parts = urlsplit(loc)
        if parts.netloc.lower() == FT_HOST:
            path = canonical_path(parts.path)
            if not SKIP.search(path) and local_name(path) is not None:
                found.add(path)
    return found


def is_signin_page(html: str) -> bool:
    """The page shown instead of the members' area when the session is missing or expired: it holds a
    form that is sent to a sign-in address (however the attribute is quoted)."""
    if "<form" not in html.lower():
        return False
    for form in BeautifulSoup(html, "html.parser").find_all("form"):
        action = urlsplit(urljoin(FT_URL + "/members", (form.get("action") or "").strip())).path
        if _SIGNIN_ACTION.search(action):
            return True
    return False


def stored_page(layout: Layout, path: str, entry: dict) -> Path | None:
    """The stored file of a manifest entry. Only the file its own address is kept in is accepted
    (``local_name``): a manifest naming anything else is ignored, never followed."""
    name = local_name(path)
    if not name or entry.get("file") != name:
        return None
    target = layout.raw_forwardtest / name
    return target if target.is_file() else None


def clean_html(html: str) -> str:
    """The page as served, without the analytics beacon (identical on every page, not content)."""
    return _ANALYTICS.sub("", html)


def _page_title(html: str) -> str:
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    return " ".join(m.group(1).split()) if m else ""


def keeps_more(stored: bytes, new: bytes) -> bool:
    """A page that had measures (tables, a grid of cells, a net result) and comes back without any, at
    a tenth of its size, is not a newer version of itself: it is a gate or an error page, and the stored
    copy stays."""
    had = any(marker in stored for marker in _SUBSTANCE)
    has = any(marker in new for marker in _SUBSTANCE)
    return had and not has and len(new) * 10 < len(stored)


# --------------------------------------------------------------------------- download
class ForwardTestSync:
    def __init__(self, layout: Layout, session: Session | None, *, log=print, interval: float = REQUEST_INTERVAL,
                 max_pages: int = MAX_PAGES) -> None:
        self.layout = layout
        self.client = Client(session, intervals={FT_HOST: interval}, default_interval=interval, max_retries=3)
        self.log = log
        self.max_pages = max_pages
        self.manifest_path = layout.manifests / "forwardtest.json"
        self.report: dict = {"started_at": now_iso(), "errors": []}

    def _error(self, what: str, reason) -> None:
        self.report["errors"].append({"item": strip_url_queries(str(what))[:200],
                                      "reason": strip_url_queries(str(reason))[:300]})
        self.log(f"  ! {what}: {reason}")

    def run(self) -> dict:
        manifest = read_json(self.manifest_path, {}) or {}
        pages: dict[str, dict] = manifest.get("pages") or {}
        queue = list(SEEDS) + list(EXTRAS)
        queued = set(queue)
        seen: set[str] = set()
        counts = {"stored": 0, "unchanged": 0, "not_found": 0, "failed": 0, "kept_over_worse": 0}
        try:
            while queue:
                if len(seen) >= self.max_pages:
                    self._error("crawl", f"stopped after {self.max_pages} pages; {len(queue)} not fetched")
                    break
                path = queue.pop(0)
                name = local_name(path)
                if name is None:
                    continue
                try:
                    resp = self.client.get(FT_URL + path, headers={"accept": ACCEPT})
                except HttpError as exc:
                    counts["failed"] += 1
                    self._error(path, exc)
                    continue
                final = urlsplit(resp.url)
                if final.netloc != FT_HOST or final.scheme != "https":
                    counts["failed"] += 1
                    self._error(path, f"the site sent this address elsewhere ({final.scheme}://{final.netloc}); not kept")
                    continue
                entry = pages.get(path) or {}
                if resp.status in (404, 410):
                    counts["not_found"] += 1
                    if entry:
                        entry["gone_since"] = entry.get("gone_since") or now_iso()[:10]
                    seen.add(path)
                    continue
                if not resp.ok:
                    counts["failed"] += 1
                    self._error(path, f"HTTP {resp.status}")
                    continue
                text = resp.text()
                is_html = "html" in resp.content_type
                landed = canonical_path(final.path)
                members = path == "/members" or path.startswith("/members/")
                if members and (landed != path or (is_html and is_signin_page(text))):
                    raise SessionExpired(
                        f"{FT_HOST} answered /members with its sign-in page: the session in the HAR has expired or "
                        "was signed out. Export a new HAR from a signed-in tab and run the command again; "
                        "nothing stored was changed.")
                if landed != path:          # e.g. a strategy that left the site, sent to the front page
                    counts["failed"] += 1
                    self._error(path, f"the site sent this address to {landed}; nothing stored under it was changed")
                    continue
                if not resp.body or (name.endswith(".html") and not is_html):
                    counts["failed"] += 1
                    self._error(path, f"expected a web page, got {resp.content_type or 'an empty answer'}; "
                                      "nothing stored under it was changed")
                    continue
                if path in PUBLIC_RESOURCES:
                    valid = resp.content_type == PUBLIC_RESOURCES[path] and bool(text.strip())
                    if path == "/forward-test.json":
                        try:
                            json.loads(text)
                        except ValueError:
                            valid = False
                    elif (re.search(r"<!doctype\s+html\b", text, re.I)
                          or BeautifulSoup(text, "html.parser").find(["html", "head", "body", "form"])):
                        valid = False
                    if not valid:
                        counts["failed"] += 1
                        self._error(path, f"expected a valid {PUBLIC_RESOURCES[path]} resource; "
                                          "nothing stored under it was changed")
                        continue
                if is_html:
                    links = site_paths(text, path)
                elif name == "sitemap.xml":
                    links = sitemap_paths(text)
                else:
                    links = set()
                for link in sorted(links):
                    if link not in queued:
                        queued.add(link)
                        queue.append(link)
                data = (clean_html(text) if is_html else text).encode("utf-8")
                target = self.layout.raw_forwardtest / name
                held = target.read_bytes() if target.is_file() else b""
                seen.add(path)
                if held and keeps_more(held, data):
                    counts["kept_over_worse"] += 1
                    self._error(path, "the site returned a much smaller page without the tables of the stored one; "
                                      "kept the stored page")
                    continue
                sha = hashlib.sha256(data).hexdigest()
                if held and hashlib.sha256(held).hexdigest() == sha:
                    counts["unchanged"] += 1
                else:
                    if path == "/members" and held:
                        _preserve_book_history(self.layout, held.decode("utf-8"), text,
                                               entry.get("fetched_at") or manifest.get("updated_at") or now_iso())
                    target.parent.mkdir(parents=True, exist_ok=True)
                    tmp = target.with_name(target.name + ".part")
                    tmp.write_bytes(data)
                    os.replace(tmp, target)
                    counts["stored"] += 1
                pages[path] = {**{k: v for k, v in entry.items() if k not in ("gone_since", "not_linked_since")},
                               "file": name, "sha256": sha, "bytes": len(data), "content_type": resp.content_type,
                               "title": _page_title(text) if is_html else "", "fetched_at": now_iso()}
                if len(seen) % 25 == 0:
                    self.log(f"  pages {len(seen)} (queue {len(queue)}) {counts}")
            for path, entry in pages.items():      # kept on disk; only marked
                if path not in queued and not entry.get("gone_since"):
                    entry["not_linked_since"] = entry.get("not_linked_since") or now_iso()[:10]
        finally:
            self.report.update({"finished_at": now_iso(), "pages_seen": len(seen), **counts,
                                "http_requests": self.client.request_count})
            write_json(self.manifest_path, {"host": FT_HOST, "updated_at": now_iso(),
                                            "pages": dict(sorted(pages.items())), "last_run": self.report})
        self.log(f"  pages={len(seen)} {counts} errors={len(self.report['errors'])}")
        return self.report


# --------------------------------------------------------------------------- reading the pages
def _number(text: str | None) -> float | None:
    """'$26,240' -> 26240, '−$2,420' -> -2420, '85%' -> 85, '10.17' -> 10.17, '1 trade' -> 1."""
    if not text:
        return None
    m = re.search(r"([-−+]?)\s*\$?\s*([0-9][0-9,]*(?:\.[0-9]+)?)", text.replace(_MINUS, "-"))
    if not m:
        return None
    value = float(m.group(2).replace(",", ""))
    if m.group(1) == "-" or re.search(r"-\s*\$", text.replace(_MINUS, "-")):
        value = -value
    return int(value) if value.is_integer() else value


def cells(node) -> dict[str, str]:
    """The label -> value pairs a page shows as a grid of cells."""
    out: dict[str, str] = {}
    for cell in node.select("div.cell"):
        label, value = cell.find(class_="kk"), cell.find(class_="v")
        if label and value:
            out.setdefault(" ".join(label.get_text(" ").split()), " ".join(value.get_text(" ").split()))
    return out


MEASURES = (   # (key, how the page's label starts)
    ("position_now", "right now"), ("profit_factor", "profit factor"), ("closed_trades", "closed trades"),
    ("days_running", "days running"), ("win_rate_pct", "win rate"), ("median_trade", "median trade"),
    ("days_traded", "days traded"), ("worst_stretch", "worst stretch"), ("best_day", "best day"),
    ("worst_day", "worst day"), ("longest_losing_run", "longest losing run"), ("average_win", "average win"),
    ("average_loss", "average loss"), ("profitable_days_pct", "profitable days"),
)


def strategy_slug_id(slug: str) -> tuple[str | None, str]:
    """'strategy-108-v2-a' -> ('108', 'v2-a'); 'strategy-159' -> ('159', '')."""
    m = re.match(r"^strategy-0*(\d+)(?:-(.+))?$", slug)
    if not m:
        return None, ""
    return m.group(1), (m.group(2) or "")


def parse_strategy_page(html: str, slug: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    name = soup.find("h1")
    for badge in name.select(".tradechip") if name else []:
        badge.decompose()
    meta = soup.find(class_="meta")
    meta_text = " ".join(meta.get_text(" ").split()) if meta else ""
    bits = [b.strip() for b in meta_text.split("·")]
    since = re.search(r"since ([A-Z][a-z]{2} \d{1,2}, \d{4})", meta_text)
    net = soup.find(class_="netbig")
    grid = soup.find("div", class_="grid")
    shown = cells(grid) if grid else {}
    row: dict = {"slug": slug, "url": f"{FT_URL}/strategy/{slug}",
                 "name": " ".join(name.get_text(" ").split()) if name else slug,
                 "instrument": bits[0] if bits else "", "stage": bits[1] if len(bits) > 1 else "",
                 "since": since.group(1) if since else "",
                 "net": _number(net.get_text(" ")) if net else None}
    ats_id, variant, series = book_identity(row["name"])
    if not series:                      # a heading that names no strategy: go by the address
        ats_id, variant = strategy_slug_id(slug)
        series = "ATS" if ats_id else ""
    row["ats_id"], row["variant"], row["series"] = ats_id, variant, series
    for key, prefix in MEASURES:
        value = next((v for k, v in shown.items() if k.lower().startswith(prefix)), None)
        row[key] = value if key == "position_now" else _number(value)
    text = " ".join(soup.get_text(" ").split())
    recent = re.search(r"Last 15 trading days\s*([-−]?\$[0-9,]+)\s*·\s*profit factor\s*([0-9.]+|∞)", text)
    row["last15_net"] = _number(recent.group(1)) if recent else None
    row["last15_profit_factor"] = (_number(recent.group(2)) if recent and recent.group(2) != "∞" else
                                   ("inf" if recent else None))
    row["measures"] = shown
    return row


_NAME = re.compile(r"^(?P<auto>Auto\s*)?Strateg(?:y|ies)\s*#?\s*(?P<num>\d{1,4})(?![0-9])\s*(?:[—–-]\s*)?(?P<rest>.*)$", re.I)


def book_identity(name: str) -> tuple[str | None, str, str]:
    """Which strategy a name on the site means: 'Strategy 108 v2 A' -> ('108', 'v2 A', 'ATS'),
    'Strategy 158 — BTC' -> ('158', 'BTC', 'ATS'). 'Auto Strategy 47 B' is NinjaTrader's AI Generate
    numbering, not the ATS series: (None, '47 B', 'AutoStrategy'). Anything else: (None, name, '')."""
    m = _NAME.match(" ".join((name or "").split()))
    if not m:
        return None, (name or "").strip(), ""
    num = m.group("num")
    num = str(int(num)) if set(num) != {"0"} else num
    rest = m.group("rest").strip()
    if m.group("auto"):
        return None, f"{num} {rest}".strip(), "AutoStrategy"
    return num, rest, "ATS"


BOOK_NUMBERS = (   # (key, attribute of the table row)
    ("net", "data-net"), ("total_pnl", "data-total"), ("floating_pnl", "data-unreal"),
    ("profit_factor", "data-pf"), ("win_rate_pct", "data-wr"), ("closed_trades", "data-trades"),
    ("days_running", "data-days"), ("net_per_day", "data-perday"), ("worst_stretch", "data-maxdd"),
)


def _plain_number(value) -> float | int | None:
    """'-7560.0' -> -7560, '−1,500' -> -1500, '' -> None."""
    if value is None:
        return None
    try:
        number = float(str(value).strip().replace(_MINUS, "-").replace(",", ""))
    except ValueError:
        return None
    return int(number) if number.is_integer() else number


def _book_table(soup: BeautifulSoup):
    """The members' table "Every Strategy in the Book": the table with the most rows that carry their
    measures as data-* attributes (one row per deployment)."""
    tables = [t for t in soup.find_all("table") if t.find("tr", attrs={"data-name": True})]
    return max(tables, key=lambda t: len(t.find_all("tr", attrs={"data-name": True}))) if tables else None


def parse_book(html: str) -> list[dict]:
    """Every deployment in the members' table, best net result first."""
    table = _book_table(BeautifulSoup(html, "html.parser"))
    rows: list[dict] = []
    for tr in table.find_all("tr", attrs={"data-name": True}) if table else []:
        name = " ".join(tr["data-name"].split())
        ats_id, variant, series = book_identity(name)
        row: dict = {"name": name, "ats_id": ats_id, "variant": variant, "series": series,
                     "instrument": tr.get("data-instrument", ""), "stage": tr.get("data-stage", ""),
                     "status": tr.get("data-status", ""), "position": tr.get("data-position", "")}
        for key, attribute in BOOK_NUMBERS:
            row[key] = _plain_number(tr.get(attribute))
        if row["worst_stretch"] is not None:          # stored as a size, shown as a loss: −$9,090
            row["worst_stretch"] = -abs(row["worst_stretch"])
        if row["win_rate_pct"] is not None and row["win_rate_pct"] < 0:
            row["win_rate_pct"] = 0                   # -1 sorts "no winning trade" last; the page shows 0%
        sub = tr.find(class_="sub2")
        since = re.search(r"since\s+(.+)$", " ".join(sub.get_text(" ").split())) if sub else None
        row["since"] = since.group(1) if since else ""
        page = next((a["href"] for a in tr.find_all("a", href=True) if "/strategy/" in a["href"]), "")
        row["page_slug"] = urlsplit(page).path.rstrip("/").rsplit("/", 1)[-1] if page else ""
        rows.append(row)
    rows.sort(key=lambda r: (r["net"] is None, -(r["net"] or 0), r["name"]))
    return rows


def _preserve_book_history(layout: Layout, previous_html: str, current_html: str, fetched_at: str) -> None:
    """Keep the previous book before a refresh removes any named deployment."""
    previous = parse_book(previous_html)
    current_names = {(r["name"], r["instrument"]) for r in parse_book(current_html)}
    if not any((r["name"], r["instrument"]) not in current_names for r in previous):
        return
    stamp = datetime.fromisoformat(fetched_at.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    day = stamp.astimezone(timezone.utc).date().isoformat()
    history = layout.raw_forwardtest / "history"
    history.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=history, suffix=".part", delete=False) as handle:
        temporary = Path(handle.name)
    try:
        _write_csv(temporary, BOOK_COLUMNS, previous)
        data = temporary.read_bytes()
        digest = hashlib.sha256(data).hexdigest()[:16]
        for name in (f"{day}-book.csv", f"{day}-{digest}-book.csv"):
            target = history / name
            try:
                os.link(temporary, target)        # publish a complete snapshot without replacing another
                return
            except FileExistsError:
                if target.read_bytes() == data:
                    return
        raise FileExistsError(f"Different book history already exists at {target}")
    finally:
        temporary.unlink()


def parse_retired(html: str) -> list[dict]:
    """The separately labeled historical table, preserving its own removal notes."""
    soup = BeautifulSoup(html, "html.parser")
    heading = next((h for h in soup.find_all(re.compile(r"^h[1-6]$"))
                    if " ".join(h.get_text(" ").split()).casefold() == "tested and retired"), None)
    table = heading.find_next(["table", "h1", "h2", "h3", "h4", "h5", "h6"]) if heading else None
    if table is None or table.name != "table":
        return []
    header = table.find("tr")
    labels = [" ".join(c.get_text(" ").split()).casefold() for c in header.find_all(["th", "td"])] if header else []
    if "strategy" not in labels or "market" not in labels:
        return []
    rows = []
    for tr in table.find_all("tr")[1:]:
        values = [" ".join(c.get_text(" ").split()) for c in tr.find_all("td", recursive=False)]
        if len(values) != len(labels):
            continue
        fields = dict(zip(labels, values))
        ats_id, variant, series = book_identity(fields["strategy"])
        if series:
            rows.append({"name": fields["strategy"], "ats_id": ats_id, "variant": variant, "series": series,
                         "instrument": fields["market"], "removed": fields.get("removed", ""),
                         "reason": fields.get("why", "")})
    return rows


def book_stages(html: str) -> dict[str, str]:
    """What each evidence stage means, in the site's words (the tooltip of the stage badges)."""
    table = _book_table(BeautifulSoup(html, "html.parser"))
    stages: dict[str, str] = {}
    for badge in table.select("a.badge[title]") if table else []:
        stages.setdefault(" ".join(badge.get_text(" ").split()), " ".join(badge["title"].split()))
    return stages


def load_forwardtest(layout: Layout) -> dict:
    """The stored forward test, read from data/raw/forwardtest/ (offline, writes nothing): every
    deployment in the members' table, the stage definitions, and every strategy page."""
    manifest = read_json(layout.manifests / "forwardtest.json", {}) or {}
    pages: dict[str, dict] = manifest.get("pages") or {}
    data: dict = {"updated_at": manifest.get("updated_at"), "book": [], "retired": [], "stages": {}, "pages": {},
                  "book_fetched_at": None}
    members = pages.get("/members") or {}
    members_file = stored_page(layout, "/members", members)
    if members_file:
        html = members_file.read_text(encoding="utf-8")
        data["book"], data["stages"] = parse_book(html), book_stages(html)
        data["retired"] = parse_retired(html)
        data["book_fetched_at"] = members.get("fetched_at")
    for path, entry in sorted(pages.items()):
        target = stored_page(layout, path, entry)
        if not path.startswith("/strategy/") or target is None or target.suffix != ".html":
            continue
        slug = path.rsplit("/", 1)[1]
        row = parse_strategy_page(target.read_text(encoding="utf-8"), slug)
        row.update({"page": _md_name(entry["file"]), "fetched_at": entry.get("fetched_at"),
                    "removed_upstream": entry.get("gone_since")})
        data["pages"][slug] = row
    return data


# --------------------------------------------------------------------------- Markdown
def _cells_to_tables(soup: BeautifulSoup) -> None:
    for grid in soup.select("div.grid"):
        pairs = cells(grid)
        if not pairs:
            continue
        table = soup.new_tag("table")
        head = soup.new_tag("tr")
        for title in ("Measure", "Value"):
            th = soup.new_tag("th")
            th.string = title
            head.append(th)
        table.append(head)
        for label, value in pairs.items():
            tr = soup.new_tag("tr")
            for text in (label, value):
                td = soup.new_tag("td")
                td.string = text
                tr.append(td)
            table.append(tr)
        grid.replace_with(table)


def _md_name(raw_name: str) -> str:
    return raw_name[: -len(".html")] + ".md"


def _rewrite_links(soup: BeautifulSoup, page_path: str, md_rel: str, archived: set[str]) -> None:
    here = os.path.dirname(md_rel)
    for a in soup.find_all("a", href=True):
        parts = urlsplit(urljoin(FT_URL + page_path, a["href"].strip()))
        if parts.netloc.lower() != FT_HOST:
            continue
        path = parts.path.rstrip("/") or "/"
        name = local_name(path)
        if path in archived and name and name.endswith(".html"):
            a["href"] = md_path(os.path.relpath(_md_name(name), here or "."))
        elif path in archived and path in PUBLIC_RESOURCES:
            a["href"] = md_path(os.path.relpath("../data/raw/forwardtest/" + name, here or "."))
        else:
            a["href"] = f"{FT_URL}{path}" + (f"#{parts.fragment}" if parts.fragment else "")


def page_markdown(html: str, page_path: str, md_rel: str, archived: set[str]) -> str:
    from .render import tidy_markdown, to_markdown

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "form", "input", "button", "head"]):
        tag.decompose()
    _cells_to_tables(soup)
    _rewrite_links(soup, page_path, md_rel, archived)
    return tidy_markdown(to_markdown(soup.body or soup))


def money(value) -> str:
    if value is None or value == "":
        return ""
    return ("−" if value < 0 else "") + f"${abs(value):,.0f}"


def _num(value) -> str:
    if value is None:
        return ""
    return f"{value:g}" if isinstance(value, float) else str(value)


def _pct(value) -> str:
    return "" if value is None else f"{value:g} %"


def _cell(text) -> str:
    return str(text or "").replace("|", "\\|").replace("\n", " ").strip()


CSV_COLUMNS = ("name", "slug", "ats_id", "variant", "series", "instrument", "stage", "since", "days_running", "net",
               "profit_factor", "closed_trades", "win_rate_pct", "median_trade", "average_win", "average_loss",
               "worst_stretch", "best_day", "worst_day", "longest_losing_run", "days_traded", "profitable_days_pct",
               "last15_net", "last15_profit_factor", "position_now", "url")
BEST_SHOWN = 25         # rows in the overview's "best results among strategies with code" table
BOOK_COLUMNS = ("name", "ats_id", "variant", "series", "instrument", "stage", "status", "position", "since",
                "days_running", "closed_trades", "win_rate_pct", "profit_factor", "net", "total_pnl", "floating_pnl",
                "net_per_day", "worst_stretch", "page_slug")


def _write_csv(path: Path, columns, rows) -> None:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(columns)
    for row in rows:
        writer.writerow(["" if row.get(c) is None else row.get(c) for c in columns])
    path.write_text(buf.getvalue(), encoding="utf-8")


def _stored_catalog(layout: Layout) -> dict[str, dict]:
    stored = (read_json(layout.manifests / "strategies.json", {}) or {}).get("strategies") or {}
    return {base: {"page": info["page"], "code": info.get("code") or "", "has_code": bool(info.get("has_code"))}
            for base, info in stored.items() if info.get("page")}


def render_forwardtest(layout: Layout, catalog: dict[str, dict] | None = None, data: dict | None = None) -> dict:
    """Markdown for every stored page, the tables ``book.csv`` (every deployment in the members' table)
    and ``strategies.csv`` (every strategy page), and the overview ``forwardtest/README.md``. Offline.

    ``catalog`` maps a strategy number to its catalog page and to what this archive holds for it, e.g.
    {'159': {'page': 'strategies/strategy-159.md', 'code': 'needs license key', 'has_code': True}}.
    ``ats catalog`` passes it; without it, the catalog written last is used."""
    manifest = read_json(layout.manifests / "forwardtest.json", {}) or {}
    pages: dict[str, dict] = manifest.get("pages") or {}
    if not pages:
        return {"pages": 0}
    data = data if data is not None else load_forwardtest(layout)
    catalog = catalog if catalog is not None else _stored_catalog(layout)
    out = layout.forwardtest
    archived = {p for p, e in pages.items() if (e.get("file") or "").endswith(".html") and stored_page(layout, p, e)}
    resources = {p for p in PUBLIC_RESOURCES if stored_page(layout, p, pages.get(p, {}))}
    saved = (manifest.get("updated_at") or "")[:10]

    def catalog_link(base: str | None, here: Path, text: str | None = None) -> str:
        info = catalog.get(base or "")
        if not info:
            return ""
        label = text or info.get("code") or f"strategy {base}"
        return f"[{label}]({md_path(os.path.relpath(layout.root / info['page'], here))})"

    written: set[Path] = set()
    models: list[dict] = []
    for path in sorted(archived):
        entry = pages[path]
        html = (layout.raw_forwardtest / entry["file"]).read_text(encoding="utf-8")
        md_rel = _md_name(entry["file"])
        target = out / md_rel
        kind = path.split("/")[1] if path.count("/") >= 2 else ("members" if path == "/members" else "page")
        meta = {"title": entry.get("title") or path, "url": f"{FT_URL}{path}", "kind": f"forwardtest-{kind}",
                "section": "Forward test", "source": "atsforwardtest.com (simulated forward test on live market data)",
                "fetched_at": entry.get("fetched_at"), "removed_upstream": entry.get("gone_since")}
        notes = [f"Saved from [atsforwardtest.com{path}]({FT_URL}{path}) on {(entry.get('fetched_at') or '')[:10]}. "
                 "Simulated results on live market data, before commissions and slippage, as the site states."]
        if entry.get("gone_since"):
            notes.append(f"**No longer on the site** since {entry['gone_since']}; this is the last copy saved.")
        if kind == "strategy":
            row = data["pages"].get(path.rsplit("/", 1)[1]) or {}
            if row.get("ats_id"):
                meta["strategies"] = [row["ats_id"]]
                link = catalog_link(row["ats_id"], target.parent, f"Strategy {row['ats_id']} in the catalog")
                if link:
                    code = catalog.get(row["ats_id"], {}).get("code") or ""
                    notes.append(f"{link}: its posts and files" + (f"; code in this archive: {code}." if code else "."))
        elif kind == "model":
            soup = BeautifulSoup(html, "html.parser")
            net = soup.find(class_="netbig")
            h1 = soup.find("h1")
            models.append({"name": " ".join(h1.get_text(" ").split()) if h1 else path, "page": md_rel,
                           "net": " ".join(net.get_text(" ").split()) if net else "",
                           "measures": cells(soup)})
        body = page_markdown(html, path, md_rel, archived | resources)
        target.parent.mkdir(parents=True, exist_ok=True)
        quoted = "".join(f"> {note}\n>\n" for note in notes[:-1]) + f"> {notes[-1]}\n\n"
        target.write_text(front_matter(meta) + "\n" + quoted + body, encoding="utf-8")
        written.add(target)

    strategies = sorted(data["pages"].values(), key=lambda r: (r["net"] is None, -(r["net"] or 0), r["slug"]))
    book: list[dict] = data["book"]
    out.mkdir(parents=True, exist_ok=True)
    _write_csv(out / "strategies.csv", CSV_COLUMNS, strategies)
    written.add(out / "strategies.csv")
    if book:
        _write_csv(out / "book.csv", BOOK_COLUMNS, book)
        written.add(out / "book.csv")
    write_json(layout.manifests / "forwardtest-strategies.json",
               {"source": FT_URL, "updated_at": manifest.get("updated_at"), "stages": data["stages"],
                "book": book, "strategies": strategies, "models": models})

    def page_link(slug: str, text: str) -> str:
        if slug and f"/strategy/{slug}" in archived:
            return f"[{_cell(text)}]({md_path('strategy/' + slug + '.md')})"
        return _cell(text)

    in_profit = sum(1 for r in book if (r["net"] or 0) > 0)
    numbers = sorted({r["ats_id"] for r in book if r["ats_id"]}, key=sort_key)
    lines = [front_matter({"title": "ATS forward test (atsforwardtest.com)", "kind": "forwardtest-overview",
                           "section": "Forward test", "url": FT_URL, "fetched_at": manifest.get("updated_at")}),
             "\n# ATS forward test\n",
             f"\nThe author's simulated forward test of the ATS strategies on live market data, as published on "
             f"[atsforwardtest.com]({FT_URL}) and saved on {saved}: the members' table of every deployment "
             f"({len(book)} rows, {in_profit} of them in profit, {len(numbers)} strategy numbers), {len(strategies)} "
             f"strategy pages, {len(models)} selection-model pages, and the members' research lab "
             "([members.md](members.md)). The site rebuilds its numbers hourly; `ats forwardtest --har <file>` "
             "followed by `ats build` refreshes this copy.\n",
             "\n> Simulated results, before commissions, fees and slippage; live execution will differ. A strategy that "
             "has run for a few weeks or made a handful of trades says little yet: read *Days* and *Trades* "
             "before *Net*. Nothing here is investment advice.\n"]
    if data["stages"]:
        lines.append("\n**Evidence stages**, in the site's words (they measure how much evidence there is, "
                     "not how good a strategy is):\n")
        lines += [f"- **{stage}**: {note}" for stage, note in data["stages"].items()]
        lines.append("")
    runnable = [r for r in book if r["ats_id"] and catalog.get(r["ats_id"], {}).get("has_code")
                and r["stage"] in ("Core", "Qualified")]
    if runnable:
        lines += ["\n## Best results among strategies with code in this archive\n",
                  f"The {min(BEST_SHOWN, len(runnable))} best net results among deployments at the *Core* or *Qualified* "
                  "stage whose strategy number has NinjaScript code in this archive. Variants (A/B, “All Session”, "
                  "“Reversed”, another instrument) are deployments of the same number; the catalog page lists the "
                  "files this archive has for it and which of them need your license key.\n",
                  "| Strategy | Instrument | Stage | Days | Trades | Win | Profit factor | Net | Worst stretch "
                  "| Code in this archive |",
                  "|---|---|---|---:|---:|---:|---:|---:|---:|---|"]
        for r in runnable[:BEST_SHOWN]:
            lines.append(f"| {page_link(r['page_slug'], r['name'])} | {_cell(r['instrument'])} | {r['stage']} | "
                         f"{_num(r['days_running'])} | {_num(r['closed_trades'])} | {_pct(r['win_rate_pct'])} | "
                         f"{_num(r['profit_factor'])} | {money(r['net'])} | {money(r['worst_stretch'])} | "
                         f"{catalog_link(r['ats_id'], out)} |")
        lines.append("")
    if book:
        lines += ["\n## Every strategy in the forward test\n",
                  "The members' table “Every Strategy in the Book”, best net result first. *Code in this archive* "
                  "links each strategy number to its catalog page, which lists the files to install and says which "
                  "of them need your license key.\n",
                  "| Strategy | Instrument | Stage | Days | Trades | Win | Profit factor | Net | $/day | Worst stretch "
                  "| Code in this archive |",
                  "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        for r in book:
            if r["ats_id"]:
                code = catalog_link(r["ats_id"], out) or "no catalog page"
            else:
                code = "AutoStrategy series (not an ATS number)" if r["series"] == "AutoStrategy" else ""
            lines.append(f"| {page_link(r['page_slug'], r['name'])} | {_cell(r['instrument'])} | {r['stage']} | "
                         f"{_num(r['days_running'])} | {_num(r['closed_trades'])} | {_pct(r['win_rate_pct'])} | "
                         f"{_num(r['profit_factor'])} | {money(r['net'])} | {money(r['net_per_day'])} | "
                         f"{money(r['worst_stretch'])} | {code} |")
        lines += ["", "Every column of every row: [book.csv](book.csv).", ""]
    lines += ["## Strategies with a page of their own", "",
              "The site has a page only for the strategies on its front page. Best net result first; every measure "
              "of every page: [strategies.csv](strategies.csv).", "",
              "| Strategy | Instrument | Stage | Days | Trades | Net | Profit factor | Win rate | Worst stretch "
              "| Last 15 days | Code in this archive |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for row in strategies:
        name = f"[{_cell(row['name'])}]({md_path(row['page'])})" + (" (no longer on the site)" if row.get("removed_upstream") else "")
        lines.append(f"| {name} | {_cell(row['instrument'])} | {row['stage']} | {_num(row['days_running'])} | "
                     f"{_num(row['closed_trades'])} | {money(row['net'])} | {_num(row['profit_factor'])} | "
                     f"{_pct(row['win_rate_pct'])} | {money(row['worst_stretch'])} | {money(row['last15_net'])} | "
                     f"{catalog_link(row['ats_id'], out)} |")
    lines.append("")
    without = [b for b in numbers if not catalog.get(b, {}).get("has_code")]
    if without:
        lines += ["## Forward-tested strategies with no code in this archive", "",
                  f"{len(without)} of the {len(numbers)} strategy numbers in the forward test have no NinjaScript file "
                  "in this archive: no archived post or comment links one. The site's "
                  f"[terms]({'terms.md' if '/terms' in archived else FT_URL + '/terms'}) describe how "
                  "the author supplies strategies outside the Substack (a lease: a protected build and a license key; "
                  "or an outright purchase of the source).", ""]
        by_number: dict[str, list[dict]] = {}
        for r in book:                                   # the book is sorted by net result: best first
            if r["ats_id"] in without:
                by_number.setdefault(r["ats_id"], []).append(r)
        for base in without:
            rows = by_number[base]
            best = rows[0]
            label = catalog_link(base, out, f"Strategy {base}") or f"Strategy {base}"
            lines.append(f"- {label}: {len(rows)} deployment{'s' if len(rows) != 1 else ''}; best "
                         f"{_cell(best['name'])} ({_cell(best['instrument'])}) {money(best['net'])} over "
                         f"{_num(best['days_running'])} days and {_num(best['closed_trades'])} trades")
        lines.append("")
    if models:
        lines += ["## Selection models", "", "| Model | Result |", "|---|---|"]
        for model in sorted(models, key=lambda m: m["name"]):
            lines.append(f"| [{_cell(model['name'])}]({md_path(model['page'])}) | {_cell(model['net'])} |")
        lines.append("")
    others = sorted(p for p in archived if p.count("/") < 2 or p == "/members")
    lines += ["## Other pages", ""] + [f"- [{_cell(pages[p].get('title') or p)}]({md_path(_md_name(pages[p]['file']))})"
                                       for p in others]
    lines += [f"- [{p}](../data/raw/forwardtest/{pages[p]['file']})" for p in sorted(resources)]
    lines.append("")
    (out / "README.md").write_text(re.sub(r"\n{3,}", "\n\n", "\n".join(lines)), encoding="utf-8")
    written.add(out / "README.md")

    removed = 0
    for path in sorted(out.rglob("*")) if out.is_dir() else []:
        if path.is_file() and path not in written:
            path.unlink()
            removed += 1
    return {"pages": len(archived), "strategies": len(strategies), "models": len(models), "book_rows": len(book),
            "book_numbers": len(numbers), "numbers_without_code": len(without), "stale_files_removed": removed}
