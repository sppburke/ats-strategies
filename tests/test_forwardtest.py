"""atsforwardtest.com: the session, the crawl rules, what is never overwritten, and the rendering. No network."""

from __future__ import annotations

import csv
import json
from email.message import Message

import pytest

from ats import forwardtest as ft
from ats.http import Response
from ats.paths import Layout
from ats.session import SessionError

ANALYTICS = ('<script defer src="https://static.cloudflareinsights.com/beacon.min.js/vce70182" '
             "data-cf-beacon='{\"token\": \"0123456789abcdef0123456789abcdef\"}' crossorigin=\"anonymous\"></script>")


def strategy_html(n: int, net: str, pf: str, trades: int, days: int, last15: str = "$1,000") -> str:
    return f"""<html><head><title>Strategy {n}: NQ strategy | ATS Forward Test</title></head><body><div class="wrap">
<a href="https://atsforwardtest.com/">← All strategies</a><div class="big"><h1>Strategy {n}</h1>
<div class="meta">NQ · Incubator · simulated forward test on live market data · running {days} days since Jul 31, 2026</div>
<div class="netbig">Net {net}</div></div><div class="chart"><svg viewBox="0 0 920 300"><polyline points="1,2 3,4"/></svg></div>
<div class="grid"><div class="cell"><div class="kk">Right now</div><div class="v">Flat</div></div>
<div class="cell"><div class="kk">Profit factor (dollars won per dollar lost)</div><div class="v">{pf}</div></div>
<div class="cell"><div class="kk">Closed trades</div><div class="v">{trades}</div></div>
<div class="cell"><div class="kk">Days running</div><div class="v">{days}</div></div>
<div class="cell"><div class="kk">Win rate</div><div class="v">60%</div></div>
<div class="cell"><div class="kk">Worst stretch</div><div class="v">−$2,420</div></div></div>
<p>Last 15 trading days {last15} · profit factor 2.5</p>
<a href="/strategy/strategy-240">Strategy 240</a> <a href="https://atsforwardtest.com/faq">FAQ</a>
<a href="https://example.com/elsewhere">elsewhere</a></div>{ANALYTICS}</body></html>"""


STAGE_NOTES = {"Core": "At least 30 days and 75 closed trades - the longest records here.",
               "Incubator": "At least 5 days and 10 closed trades.", "Observe": "Too new to judge."}


def book_row(name, inst, stage, net, pf, wr, trades, days, maxdd, page=""):
    return (f'<tr data-name="{name}" data-instrument="{inst}" data-stage="{stage}" data-status="live" '
            f'data-position="flat" data-net="{net}" data-total="{net}" data-unreal="0.0" data-pf="{pf}" data-wr="{wr}" '
            f'data-trades="{trades}" data-days="{days}" data-perday="1.5" data-maxdd="{maxdd}" data-family="" '
            f'data-kind=""><td class="l namecol"><span class="nm">{name} · {inst}</span><span class="sub2">running '
            f'since Jul 29</span></td><td class="l stagecol"><a class="badge" href="#stage-definitions" '
            f'title="{STAGE_NOTES[stage]}">{stage}</a></td><td>{page}</td></tr>')


MEMBERS = ("<html><head><title>ATS Research Lab - Members</title></head><body><h1>ATS Research Lab</h1>"
           "<table><tr><th>Session</th><th>Spread</th></tr><tr><td>Nov 16</td><td>3</td></tr></table>"
           "<table><tr><th>Strategy</th><th>Stage</th><th>Page</th></tr>"
           + book_row("Strategy 149", "NQ", "Core", "26240.0", "10.17", "85.0", 13, 109, "2420.0",
                      "<a href='/strategy/strategy-149'>Page</a>")
           + book_row("Strategy 240", "ES", "Incubator", "-1500.0", "0.8", "40.0", 40, 30, "3000.0")
           + book_row("Strategy 246 — BTC", "BTC", "Core", "90000.0", "1.9", "55.5", 300, 120, "12000.0")
           + book_row("Auto Strategy 47 B", "NQ", "Observe", "500.0", "1.1", "-1", 5, 10, "700.0")
           + "</table>" + "<p>filler</p>" * 400 +
           "<a href='/model/m-a1'>A1</a> <a href='/members/signin'>sign in again</a> <a href='/cdn-cgi/rum'>x</a>"
           "</body></html>")
SIGNIN = ("<html><head><title>ATS Research Lab - Members</title></head><body><h1>ATS Research Lab</h1>"
          "<form method='POST' action='/members/signin'><input type='email'><button>Send me a sign-in link</button>"
          "</form></body></html>")
HOME = ("<html><head><title>ATS Forward Test</title></head><body><a href='/strategy/strategy-149'>149</a>"
        "<a href='/members'>Members</a><a href='/start'>Start</a></body></html>")
SITEMAP = ("<?xml version='1.0'?><urlset><url><loc>https://atsforwardtest.com/</loc></url>"
           "<url><loc>https://atsforwardtest.com/strategy/strategy-246</loc></url></urlset>")
MODEL = ("<html><head><title>A1: selection model record | ATS Research Lab</title></head><body><h1>A1</h1>"
         "<div class='netbig'>+$164,387</div><div class='grid'><div class='cell'><div class='kk'>Hit rate</div>"
         "<div class='v'>63%</div></div></div><a href='/strategy/strategy-240'>240</a></body></html>")


def _resp(status: int, body: str, url: str, ctype: str = "text/html") -> Response:
    headers = Message()
    headers["Content-Type"] = ctype
    data = body.encode()
    return Response(status=status, url=url, headers=headers, body=data, size=len(data))


class Site:
    """A miniature atsforwardtest.com: path -> (status, body, content type)."""

    def __init__(self, pages: dict):
        self.pages = pages
        self.request_count = 0
        self.seen: list[str] = []

    def get(self, url, headers=None, **kw):
        self.request_count += 1
        path = url.split(ft.FT_HOST, 1)[1] or "/"
        self.seen.append(path)
        status, body, ctype, *landed = self.pages.get(path, (404, "not found", "text/html"))
        return _resp(status, body, f"https://{ft.FT_HOST}{landed[0]}" if landed else url, ctype)


def _pages(**changes) -> dict:
    pages = {
        "/members": (200, MEMBERS, "text/html"), "/": (200, HOME, "text/html"),
        "/start": (200, "<html><title>Start</title><body>Join</body></html>", "text/html"),
        "/faq": (200, "<html><title>FAQ</title><body><p>Questions</p></body></html>", "text/html"),
        "/robots.txt": (200, "User-agent: *\nAllow: /\n", "text/plain"),
        "/sitemap.xml": (200, SITEMAP, "application/xml"),
        "/strategy/strategy-149": (200, strategy_html(149, "$26,240", "10.17", 13, 109), "text/html"),
        "/strategy/strategy-240": (200, strategy_html(240, "−$1,500", "0.80", 40, 30), "text/html"),
        "/strategy/strategy-246": (200, strategy_html(246, "$90,000", "1.90", 300, 120, "$4,000"), "text/html"),
        "/model/m-a1": (200, MODEL, "text/html"),
    }
    pages.update(changes)
    return pages


def _sync(tmp_path, pages: dict) -> ft.ForwardTestSync:
    sync = ft.ForwardTestSync(Layout(tmp_path), None, log=lambda _m: None, interval=0)
    sync.client = Site(pages)
    return sync


def _har(tmp_path, entries) -> str:
    path = tmp_path / "ft.har"
    path.write_text(json.dumps({"log": {"entries": entries}}))
    return str(path)


def _entry(url: str, cookie: str | None) -> dict:
    return {"request": {"url": url, "cookies": [{"name": "ats_member", "value": cookie}] if cookie else [],
                        "headers": [{"name": "User-Agent", "value": "UA"}]}, "response": {"cookies": []}}


# --------------------------------------------------------------------------- session and addresses
def test_the_session_comes_only_from_the_sites_tls_requests(tmp_path):
    session = ft.session_from_har(_har(tmp_path, [_entry("http://atsforwardtest.com/members", "p" * 40),
                                                  _entry("https://atsforwardtest.com/members", "t" * 40),
                                                  _entry("https://elsewhere.example/", "x" * 40)]))
    assert session.cookies == {ft.FT_HOST: {"ats_member": "t" * 40}}
    assert session.cookie_header("elsewhere.example") is None
    with pytest.raises(SessionError):
        ft.session_from_har(_har(tmp_path, [_entry("http://atsforwardtest.com/members", "p" * 40)]))


def test_which_addresses_are_kept_and_where():
    assert ft.local_name("/") == "index.html"
    assert ft.local_name("/strategy/strategy-149") == "strategy/strategy-149.html"
    assert ft.local_name("/members#selection") == "members.html"
    assert ft.local_name("/sitemap.xml") == "sitemap.xml"
    assert ft.local_name("/forward-test.json") == "forward-test.json"
    assert ft.local_name("/llms.txt") == "llms.txt"
    assert ft.local_name("/nested/forward-test.json") == "nested/forward-test.json.html"
    assert ft.local_name("/other.json") == "other.json.html"
    assert ft.local_name("/a/../../etc") is None and ft.local_name("/x/y/z/w") is None
    found = ft.site_paths(MEMBERS, "/members")
    assert found == {"/strategy/strategy-149", "/model/m-a1"}          # no sign-in, no CDN, no other site


# --------------------------------------------------------------------------- the crawl
def test_every_page_is_found_and_stored_once(tmp_path):
    sync = _sync(tmp_path, _pages())
    report = sync.run()
    raw = tmp_path / "data" / "raw" / "forwardtest"
    stored = sorted(p.relative_to(raw).as_posix() for p in raw.rglob("*") if p.is_file())
    assert stored == ["faq.html", "index.html", "members.html", "model/m-a1.html", "robots.txt", "sitemap.xml",
                      "start.html", "strategy/strategy-149.html", "strategy/strategy-240.html",
                      "strategy/strategy-246.html"]
    assert sync.client.seen[0] == "/members"                             # the session is checked first
    assert "/members/signin" not in sync.client.seen and "/cdn-cgi/rum" not in sync.client.seen
    assert "cloudflareinsights" not in (raw / "strategy" / "strategy-149.html").read_text()
    assert report["stored"] == 10 and report["not_found"] == 1 and report["failed"] == 0   # no /terms here
    again = _sync(tmp_path, _pages())
    assert again.run()["unchanged"] == 10


def test_an_expired_session_changes_nothing(tmp_path):
    _sync(tmp_path, _pages()).run()
    raw = tmp_path / "data" / "raw" / "forwardtest"
    before = {p: p.read_bytes() for p in raw.rglob("*") if p.is_file()}
    sync = _sync(tmp_path, _pages(**{"/members": (200, SIGNIN, "text/html")}))
    with pytest.raises(ft.SessionExpired):
        sync.run()
    assert {p: p.read_bytes() for p in raw.rglob("*") if p.is_file()} == before
    assert sync.client.request_count == 1


def test_linked_public_resources_are_stored_and_linked_from_markdown(tmp_path):
    resources = {
        "/forward-test.json": (200, '{"generated_utc":"2026-12-10T12:00:00Z","strategies":[]}', "application/json"),
        "/llms.txt": (200, "# ATS Forward Test\n\nPublic simulated strategy results.\n", "text/plain"),
    }
    links = "<a href='/forward-test.json'>Records</a><a href='/llms.txt'>Guide</a>"
    pages = _pages(**resources)
    pages["/"] = (200, HOME.replace("</body>", links + "</body>"), "text/html")
    sync = _sync(tmp_path, pages)
    assert sync.run()["failed"] == 0
    raw = tmp_path / "data" / "raw" / "forwardtest"
    manifest = json.loads((tmp_path / "data" / "manifests" / "forwardtest.json").read_text())["pages"]
    for path, (_, body, ctype) in resources.items():
        assert (raw / path[1:]).read_text() == body
        assert manifest[path]["file"] == path[1:] and manifest[path]["content_type"] == ctype
        assert not (raw / (path[1:] + ".html")).exists()
        assert sync.client.seen.count(path) == 1
    ft.render_forwardtest(Layout(tmp_path), catalog={})
    home = (tmp_path / "forwardtest" / "index.md").read_text()
    assert "[Records](../data/raw/forwardtest/forward-test.json)" in home
    assert "[Guide](../data/raw/forwardtest/llms.txt)" in home
    nested = ft.page_markdown(links, "/strategy/example", "strategy/example.md", set(resources))
    assert "[Records](../../data/raw/forwardtest/forward-test.json)" in nested
    assert "[Guide](../../data/raw/forwardtest/llms.txt)" in nested
    overview = (tmp_path / "forwardtest" / "README.md").read_text()
    assert "[/forward-test.json](../data/raw/forwardtest/forward-test.json)" in overview


@pytest.mark.parametrize("path,body,ctype", [
    ("/forward-test.json", "{incomplete", "application/json"),
    ("/forward-test.json", SIGNIN, "application/json"),
    ("/forward-test.json", "{}", "text/html"),
    ("/llms.txt", SIGNIN, "text/plain"),
    ("/llms.txt", SIGNIN, "text/html"),
    ("/llms.txt", "<!doctype html>Service unavailable", "text/plain"),
    ("/llms.txt", "   ", "text/plain"),
])
def test_invalid_public_resources_preserve_the_stored_copy(tmp_path, path, body, ctype):
    link = f"<a href='{path}'>Resource</a>"
    good_body = "{}" if path.endswith(".json") else "# ATS Forward Test\n"
    pages = _pages(**{path: (200, good_body, ft.PUBLIC_RESOURCES[path])})
    pages["/"] = (200, HOME.replace("</body>", link + "</body>"), "text/html")
    _sync(tmp_path, pages).run()
    manifest_path = tmp_path / "data" / "manifests" / "forwardtest.json"
    before = json.loads(manifest_path.read_text())["pages"][path]
    pages[path] = (200, body, ctype)
    report = _sync(tmp_path, pages).run()
    assert report["failed"] == 1 and report["stored"] == 0
    assert (tmp_path / "data" / "raw" / "forwardtest" / path[1:]).read_text() == good_body
    assert json.loads(manifest_path.read_text())["pages"][path] == before


def test_a_page_is_not_traded_for_a_much_smaller_one_without_its_tables(tmp_path):
    _sync(tmp_path, _pages()).run()
    stored = (tmp_path / "data" / "raw" / "forwardtest" / "members.html").read_text()
    sync = _sync(tmp_path, _pages(**{"/members": (200, "<html><body>Maintenance</body></html>", "text/html")}))
    report = sync.run()
    assert (tmp_path / "data" / "raw" / "forwardtest" / "members.html").read_text() == stored
    assert report["kept_over_worse"] == 1


def test_pages_that_go_away_are_kept_and_marked(tmp_path):
    _sync(tmp_path, _pages()).run()
    pages = _pages()
    pages["/strategy/strategy-240"] = (404, "gone", "text/html")
    pages["/sitemap.xml"] = (200, SITEMAP.replace("strategy-246", "strategy-149"), "application/xml")
    _sync(tmp_path, pages).run()
    manifest = json.loads((tmp_path / "data" / "manifests" / "forwardtest.json").read_text())["pages"]
    assert manifest["/strategy/strategy-240"]["gone_since"]
    assert manifest["/strategy/strategy-246"]["not_linked_since"]
    assert (tmp_path / "data" / "raw" / "forwardtest" / "strategy" / "strategy-240.html").is_file()


def test_departing_deployments_preserve_books_with_stable_same_day_history(tmp_path, monkeypatch):
    monkeypatch.setattr(ft, "now_iso", lambda: "2026-11-18T01:30:00+02:00")
    _sync(tmp_path, _pages()).run()
    history = tmp_path / "data" / "raw" / "forwardtest" / "history"
    assert not history.exists()
    members = ft.BeautifulSoup(MEMBERS, "html.parser")
    members.find("tr", attrs={"data-name": "Strategy 240"}).decompose()
    first = str(members)
    _sync(tmp_path, _pages(**{"/members": (200, first, "text/html")})).run()
    original = history / "2026-11-17-book.csv"            # date of the saved snapshot, in UTC
    with original.open() as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames == list(ft.BOOK_COLUMNS)
        assert {r["name"] for r in reader} == {r["name"] for r in ft.parse_book(MEMBERS)}
    before = original.read_bytes()
    members.find("tr", attrs={"data-name": "Strategy 246 — BTC"}).decompose()
    second = str(members)
    _sync(tmp_path, _pages(**{"/members": (200, second, "text/html")})).run()
    snapshots = sorted(history.glob("*-book.csv"))
    assert len(snapshots) == 2 and original.read_bytes() == before
    additional = next(path for path in snapshots if path != original)
    with additional.open() as handle:
        assert {r["name"] for r in csv.DictReader(handle)} == {r["name"] for r in ft.parse_book(first)}
    _sync(tmp_path, _pages(**{"/members": (200, second, "text/html")})).run()
    ft._preserve_book_history(Layout(tmp_path), first, second, "2026-11-18T01:30:00+02:00")
    assert sorted(history.glob("*-book.csv")) == snapshots
    assert not list(history.glob("*.part"))


def test_metric_changes_and_failed_refreshes_do_not_create_book_history(tmp_path):
    _sync(tmp_path, _pages()).run()
    changed = MEMBERS.replace('data-net="26240.0"', 'data-net="27000.0"')
    _sync(tmp_path, _pages(**{"/members": (200, changed, "text/html")})).run()
    _sync(tmp_path, _pages(**{"/members": (503, "Unavailable", "text/html")})).run()
    assert not (tmp_path / "data" / "raw" / "forwardtest" / "history").exists()


# --------------------------------------------------------------------------- reading and rendering
def test_a_strategy_page_is_read_into_numbers():
    row = ft.parse_strategy_page(strategy_html(149, "$26,240", "10.17", 13, 109), "strategy-149")
    assert (row["name"], row["instrument"], row["stage"], row["since"]) == ("Strategy 149", "NQ", "Incubator", "Jul 31, 2026")
    assert row["net"] == 26240 and row["profit_factor"] == 10.17 and row["closed_trades"] == 13
    assert row["worst_stretch"] == -2420 and row["win_rate_pct"] == 60 and row["position_now"] == "Flat"
    assert row["last15_net"] == 1000 and row["last15_profit_factor"] == 2.5
    assert ft.strategy_slug_id("strategy-108-v2-a") == ("108", "v2-a")
    assert ft.parse_strategy_page(strategy_html(240, "−$1,500", "0.80", 40, 30), "strategy-240")["net"] == -1500


@pytest.mark.parametrize("name,slug,variant", [
    ("Strategy 255", "strategy-255", ""),
    ("Strategy 287", "strategy-287", ""),
    ("Strategy 108 v2 A", "strategy-108-v2-a", "v2 A"),
])
def test_trade_status_badges_do_not_become_strategy_variants(name, slug, variant):
    html = strategy_html(255, "$100", "1.1", 10, 20).replace(
        "<h1>Strategy 255</h1>", f'<h1>{name} <span class="tradechip">IN TRADE</span></h1>')
    row = ft.parse_strategy_page(html, slug)
    assert row["name"] == name and row["variant"] == variant
    assert "IN TRADE" in ft.page_markdown(html, "/strategy/" + slug, "strategy/" + slug + ".md", set())


def test_retired_table_is_separate_from_running_deployments(tmp_path):
    table = ('<table><tr><th>Strategy</th><th>Market</th><th>Removed</th><th>Why</th></tr>'
             '<tr><td>Strategy 280</td><td>NQ</td><td>Nov 25</td><td>Removed</td></tr>'
             '<tr><td>Auto Strategy 47 B</td><td>NQ</td><td>Nov 26</td><td>Low activity</td></tr></table>')
    assert ft.parse_retired(table) == []
    assert ft.parse_retired('<h3>Tested and Retired</h3><p>Empty</p><h3>Other records</h3>' + table) == []
    retired = '<h3>Tested and <span>Retired</span></h3><p>Previous strategies</p><div>' + table + '</div>'
    html = MEMBERS.replace("</body>", retired + "</body>")
    _sync(tmp_path, _pages(**{"/members": (200, html, "text/html")})).run()
    data = ft.load_forwardtest(Layout(tmp_path))
    assert len(data["book"]) == 4 and "280" not in {r["ats_id"] for r in data["book"]}
    assert data["retired"] == [
        {"name": "Strategy 280", "ats_id": "280", "variant": "", "series": "ATS", "instrument": "NQ",
         "removed": "Nov 25", "reason": "Removed"},
        {"name": "Auto Strategy 47 B", "ats_id": None, "variant": "47 B", "series": "AutoStrategy", "instrument": "NQ",
         "removed": "Nov 26", "reason": "Low activity"},
    ]


def test_the_members_table_is_read_row_by_row():
    rows = ft.parse_book(MEMBERS)
    assert [r["name"] for r in rows] == ["Strategy 246 — BTC", "Strategy 149", "Auto Strategy 47 B", "Strategy 240"]
    btc = rows[0]                                                        # best net result first
    assert (btc["ats_id"], btc["variant"], btc["series"], btc["instrument"]) == ("246", "BTC", "ATS", "BTC")
    assert btc["net"] == 90000 and btc["worst_stretch"] == -12000 and btc["win_rate_pct"] == 55.5
    assert btc["closed_trades"] == 300 and btc["since"] == "Jul 29" and btc["page_slug"] == ""
    assert rows[1]["page_slug"] == "strategy-149" and rows[1]["profit_factor"] == 10.17
    auto = rows[2]                                                       # AI Generate numbering, not ATS 47
    assert auto["ats_id"] is None and auto["series"] == "AutoStrategy"
    assert auto["win_rate_pct"] == 0                                     # the site's -1 for "no winning trade"
    assert ft.book_stages(MEMBERS) == {"Core": STAGE_NOTES["Core"], "Incubator": STAGE_NOTES["Incubator"],
                                       "Observe": STAGE_NOTES["Observe"]}
    assert ft.book_identity("Strategy 108 v2 A") == ("108", "v2 A", "ATS")
    assert ft.book_identity("Strategy 0 B") == ("0", "B", "ATS")
    assert ft.book_identity("Weekly model") == (None, "Weekly model", "")
    assert ft.parse_book("<html><body><table><tr><td>x</td></tr></table></body></html>") == []


def test_the_pages_become_markdown_with_an_overview(tmp_path):
    layout = Layout(tmp_path)
    _sync(tmp_path, _pages()).run()
    catalog = {"149": {"page": "strategies/strategy-149.md", "code": "needs license key", "has_code": True},
               "240": {"page": "strategies/strategy-240.md", "code": "none", "has_code": False}}
    summary = ft.render_forwardtest(layout, catalog=catalog)
    assert summary == {"pages": 8, "strategies": 3, "models": 1, "book_rows": 4, "book_numbers": 3,
                       "numbers_without_code": 2, "stale_files_removed": 0}
    out = tmp_path / "forwardtest"
    page = (out / "strategy" / "strategy-149.md").read_text()
    assert "| Profit factor (dollars won per dollar lost) | 10.17 |" in page
    assert "](strategy-240.md)" in page and "](../faq.md)" in page and "example.com/elsewhere" in page
    assert "strategies:\n- '149'" in page and "polyline" not in page
    assert "[Strategy 149 in the catalog](../../strategies/strategy-149.md)" in page and "needs license key" in page
    overview = (out / "README.md").read_text()
    book = overview.split("## Every strategy in the forward test")[1].split("## Strategies with a page")[0]
    order = [book.index(name) for name in ("Strategy 246 — BTC", "[Strategy 149](strategy/strategy-149.md)",
                                           "Auto Strategy 47 B", "Strategy 240")]
    assert order == sorted(order)                                          # best net result first
    assert "[needs license key](../strategies/strategy-149.md)" in book
    assert "AutoStrategy series (not an ATS number)" in book
    assert "- **Core**: At least 30 days" in overview
    best = overview.split("## Best results among strategies with code in this archive")[1].split("## Every strategy")[0]
    assert "[Strategy 149](strategy/strategy-149.md)" in best           # Core, and its code is in the archive
    assert "Strategy 246" not in best and "Strategy 240" not in best      # no code / not Core or Qualified
    assert "\n\n\n" not in overview
    missing = overview.split("## Forward-tested strategies with no code in this archive")[1]
    assert "[Strategy 240](../strategies/strategy-240.md): 1 deployment;" in missing and "- Strategy 246: " in missing
    assert "Strategy 149" not in missing.split("## Selection models")[0]
    rows = (out / "strategies.csv").read_text().splitlines()
    assert rows[0].startswith("name,slug,ats_id") and rows[1].startswith("Strategy 246,strategy-246,246")
    book_rows = (out / "book.csv").read_text().splitlines()
    assert book_rows[0].startswith("name,ats_id,variant,series,instrument")
    assert book_rows[1].startswith("Strategy 246 — BTC,246,BTC,ATS,BTC,Core,live,flat,Jul 29,120,300,55.5,1.9,90000")


# --------------------------------------------------------------------------- what is never stored
def test_a_redirect_or_a_non_page_answer_leaves_the_stored_page_alone(tmp_path):
    _sync(tmp_path, _pages()).run()
    raw = tmp_path / "data" / "raw" / "forwardtest" / "strategy"
    before = {name: (raw / name).read_bytes() for name in ("strategy-149.html", "strategy-240.html")}
    report = _sync(tmp_path, _pages(**{
        "/strategy/strategy-149": (200, HOME, "text/html", "/"),                   # sent to the front page
        "/strategy/strategy-240": (200, '{"error": "busy"}', "application/json"),  # not a page
    })).run()
    assert {name: (raw / name).read_bytes() for name in before} == before
    assert report["failed"] == 2 and report["stored"] == 0
    manifest = json.loads((tmp_path / "data" / "manifests" / "forwardtest.json").read_text())["pages"]
    assert "not_linked_since" not in manifest["/strategy/strategy-149"]      # still linked, it only failed


@pytest.mark.parametrize("members", [
    (200, "<html><body><form method=post action=/members/signin><input type=email></form></body></html>", "text/html"),
    (200, SIGNIN, "text/html", "/members/signin"),
])
def test_any_sign_in_answer_from_the_members_area_stops_the_run(tmp_path, members):
    _sync(tmp_path, _pages()).run()
    raw = tmp_path / "data" / "raw" / "forwardtest"
    before = {p: p.read_bytes() for p in raw.rglob("*") if p.is_file()}
    with pytest.raises(ft.SessionExpired):
        _sync(tmp_path, _pages(**{"/members": members})).run()
    assert {p: p.read_bytes() for p in raw.rglob("*") if p.is_file()} == before


def test_addresses_have_one_spelling_and_numbers_their_signs():
    assert ft.site_paths("<a href='/strategy//strategy-149/'>x</a><a href='#top'>y</a>") == {"/strategy/strategy-149"}
    assert ft.canonical_path("") == "/" and ft.canonical_path("/a//b/") == "/a/b"
    assert ft._plain_number("−1,500") == -1500 and ft._plain_number("1,234") == 1234
    assert ft._plain_number("") is None and ft._plain_number(None) is None


def test_the_newest_cookie_in_the_har_is_the_one_used(tmp_path):
    entry = _entry("https://atsforwardtest.com/members", None)
    entry["request"]["headers"].append({"name": "Cookie", "value": "ats_member=" + "o" * 40})
    entry["response"]["cookies"] = [{"name": "ats_member", "value": "n" * 40}]
    assert ft.session_from_har(_har(tmp_path, [entry])).cookies[ft.FT_HOST]["ats_member"] == "n" * 40


def test_a_manifest_naming_another_file_is_not_followed(tmp_path):
    layout = Layout(tmp_path)
    _sync(tmp_path, _pages()).run()
    outside = tmp_path / "outside.html"
    outside.write_text("<html><body><h1>Strategy 999</h1></body></html>")
    path = tmp_path / "data" / "manifests" / "forwardtest.json"
    manifest = json.loads(path.read_text())
    manifest["pages"]["/strategy/strategy-999"] = {"file": str(outside), "sha256": "0" * 64, "bytes": 1}
    manifest["pages"]["/strategy/strategy-998"] = {"file": "../../outside.html", "sha256": "0" * 64, "bytes": 1}
    path.write_text(json.dumps(manifest))
    ft.render_forwardtest(layout, catalog={})
    assert not (tmp_path / "outside.md").exists()
    assert "strategy-999" not in ft.load_forwardtest(layout)["pages"]
    overview = (tmp_path / "forwardtest" / "README.md").read_text()
    assert "Strategy 999" not in overview and "(https://atsforwardtest.com/terms)" in overview   # no /terms saved here
