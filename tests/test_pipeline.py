"""Offline pipeline, end to end, on the miniature archive from conftest.py:
raw payloads -> Markdown -> strategy catalog -> search index -> verification."""

from __future__ import annotations

import csv
import json
import re

import pytest

from ats.catalog import build_catalog
from ats.rag.build import build_index
from ats.rag.search import IndexMissing, Retriever
from ats.render import render_all
from ats.verify import verify

from conftest import DRIVE_ID


@pytest.fixture()
def built(mini):
    stats = render_all(mini)
    summary = build_catalog(mini)
    index = build_index(mini, embed=False, log=lambda _msg: None)
    return mini, stats, summary, index


def _post_dir(layout, slug):
    rows = json.loads((layout.manifests / "posts.json").read_text())
    return layout.root / next(r["dir"] for r in rows if r["slug"] == slug)


def test_render_writes_one_folder_per_post(built):
    layout, stats, _, _ = built
    assert stats["posts_rendered"] == 4
    assert stats["problems"] == 0
    text = (_post_dir(layout, "automated-trading-strategy-7") / "index.md").read_text()
    assert text.startswith("---\n")
    assert "# Automated Trading Strategy #7" in text
    assert "strategy-descriptions" in str(_post_dir(layout, "automated-trading-strategy-7"))


def test_render_localises_links(built):
    layout, _, _, _ = built
    text = (_post_dir(layout, "automated-trading-strategy-7") / "index.md").read_text()
    # Google Drive link -> the downloaded file, original address kept in the link title
    assert re.search(r"\[here\]\((\.\./)+downloads/gdrive/[^)]*ATSStrategy7\.cs \"source: https://drive\.google\.com/", text)
    # image -> local copy
    assert "images/11111111-2222-3333-4444-555555555555_10x10.png" in text
    # link to another archived post -> relative path, tracking parameters gone
    assert re.search(r"\[weekly update\]\(\.\./\.\./newsletter/2021-03-08-weekly-update/index\.md\)", text)
    # link to a post the publisher deleted -> kept, and labelled
    assert re.search(r"\[an earlier idea\]\(https://[^ )]+/p/the-deleted-post \"not in this archive: the post was deleted", text)
    assert "utm_source" not in text


def test_render_marks_recovered_posts(built):
    layout, stats, _, _ = built
    text = (_post_dir(layout, "automated-trading-strategy-9-the-ghost") / "index.md").read_text()
    assert "deleted_upstream: true" in text
    assert "archived_snapshot: https://web.archive.org/web/20210501120000/" in text
    assert "**Deleted from the site.**" in text and "2021-05-01" in text
    assert stats["posts_recovered_from_snapshot"] == 1
    rows = json.loads((layout.manifests / "posts.json").read_text())
    ghost = next(r for r in rows if r["slug"].endswith("the-ghost"))
    assert ghost["removed_upstream"] and not ghost["listed"] and ghost["source"] == "wayback"
    assert all(not r["removed_upstream"] for r in rows if r is not ghost)


def test_comments_are_rendered_as_a_thread(built):
    layout, _, _, _ = built
    text = (_post_dir(layout, "automated-trading-strategy-7") / "comments.md").read_text()
    assert "Does this work on the micro contract MNQ" in text
    assert "divide the position size by ten" in text
    assert text.index("Reader One") < text.index("divide the position size")


def test_catalog_links_strategy_to_posts_and_files(built):
    layout, _, summary, _ = built
    assert summary["strategy_numbers"] == 2
    page = (layout.strategies / "strategy-7.md").read_text()
    assert "Automated Trading Strategy #7" in page
    assert "ATSStrategy7.cs" in page
    assert "Weekly Update" in page           # mentioned in a later post
    ghost = (layout.strategies / "strategy-9.md").read_text()
    assert "Internet Archive" in ghost
    data = json.loads((layout.manifests / "strategies.json").read_text())
    assert data["known_ids"] == ["7", "9"]
    downloads = json.loads((layout.manifests / "downloads.json").read_text())["downloads"]
    assert downloads[f"gdrive:{DRIVE_ID}"]["strategies"] == ["7"]


def test_front_matter_carries_strategy_tags(built):
    layout, _, _, _ = built
    text = (_post_dir(layout, "automated-trading-strategy-7") / "index.md").read_text()
    front = text.split("---\n")[1]
    assert re.search(r"strategies:\n- '7'", front)


def test_index_covers_every_kind_of_document(built):
    layout, _, _, index = built
    kinds = index["docs_by_kind"]
    assert kinds["post"] == 3 and kinds["page"] == 1      # the publisher's index is a standalone page
    assert kinds["comments"] == 1 and kinds["code"] == 1 and kinds["catalog"] >= 3
    assert index["chunks"] >= 8
    assert not index["embedding_model"]


def test_keyword_search_finds_post_code_and_comment(built):
    layout, _, _, _ = built
    retriever = Retriever(layout)
    try:
        top = retriever.search("opening range breakout moving average crossover", k=3, mode="bm25")
        assert top and top[0].slug == "automated-trading-strategy-7" and top[0].kind == "post"

        code = retriever.search("SetStopLoss CalculationMode", k=3, mode="bm25")
        assert code and code[0].kind == "code" and code[0].path.endswith("ATSStrategy7.cs")

        comment = retriever.search("micro contract MNQ position size", k=3, mode="bm25")
        assert comment and comment[0].kind == "comments"

        # text that exists only inside a screenshot is searchable through OCR
        ocr = retriever.search("profit factor 1.87", k=3, mode="bm25")
        assert ocr and ocr[0].slug == "automated-trading-strategy-7"
    finally:
        retriever.close()


def test_citations_point_at_real_lines(built):
    layout, _, _, _ = built
    retriever = Retriever(layout)
    try:
        hits = [retriever.search("40 tick stop loss", k=1, mode="bm25", kind=kind)[0] for kind in ("post", "code")]
    finally:
        retriever.close()
    for hit, needle in zip(hits, ("40 tick stop loss", "setstoploss(calculationmode.ticks, 40)")):
        path, _, span = hit.citation.rpartition(":")
        start, end = (int(x) for x in span.split("-"))
        lines = (layout.root / path).read_text().splitlines()
        assert 1 <= start <= end <= len(lines)
        assert needle in " ".join(lines[start - 1:end]).lower()


def test_strategy_filter_and_identifier_queries(built):
    layout, _, _, _ = built
    retriever = Retriever(layout)
    try:
        assert retriever.strategy_ids_in("what does strategy 7 trade?") == ["7"]
        hits = retriever.search("simulated trading results", k=5, mode="bm25", strategy="7")
        assert hits and all("7" in h.strategies for h in hits)
        only_code = retriever.search("strategy 7", k=5, mode="bm25", kind="code")
        assert only_code and {h.kind for h in only_code} == {"code"}
        none = retriever.search("strategy 7", k=5, mode="bm25", section="podcast")
        assert none == []
    finally:
        retriever.close()


def test_hybrid_mode_degrades_to_keywords_without_vectors(built):
    layout, _, _, _ = built
    retriever = Retriever(layout)
    try:
        assert not retriever.has_vectors
        assert retriever.search("turtle soup pattern", k=2)[0].slug == "weekly-update"
    finally:
        retriever.close()


def test_search_without_an_index_explains_itself(mini):
    with pytest.raises(IndexMissing):
        Retriever(mini)


def test_verify_passes_on_a_clean_archive(built):
    layout, _, _, _ = built
    report = verify(layout)
    assert report["problems"] == []
    assert report["ok"]
    assert report["posts"]["total"] == 4
    assert report["links"]["broken"] == 0 and report["links"]["relative_links_checked"] > 5
    assert report["secrets"]["findings"] == []


def test_verify_catches_damage_and_leaks(built):
    layout, _, _, _ = built
    (_post_dir(layout, "weekly-update") / "index.md").unlink()
    (layout.raw_posts / "weekly-update.json").write_text(
        (layout.raw_posts / "weekly-update.json").read_text().replace(
            "Forward test results", "x https://example.com/a?token=" + "A1b2C3d4" * 8 + " Forward test results"))
    report = verify(layout)
    assert not report["ok"]
    assert report["posts"]["not_rendered"] == ["weekly-update"]
    assert any(f["kind"] == "per-reader token in URL" for f in report["secrets"]["findings"])
    assert report["links"]["broken"] >= 1


def test_catalog_ignores_ai_generate_file_names():
    from ats.catalog import file_strategy_ids

    known = {str(n) for n in range(0, 130)}
    entry = {"filename": "AI Generate.zip", "linked_from": [{"slug": "automated-trading-strategy-70", "text": "here"}],
             "zip_members": [{"name": "Strategies/AutoStrategy33.cs"}, {"name": "Strategies/AIStrategy6ShortandLong.cs"},
                             {"name": "Strategies/AI_Strategy9.cs"}]}
    assert file_strategy_ids(entry, known) == []
    entry = {"filename": "Strategy 81_AIBatch3.zip", "linked_from": [],
             "zip_members": [{"name": "Strategies/AutoStrategy79.cs"}, {"name": "Strategies/Strategy81.cs"},
                             {"name": "Strategies/ATSStrategy7.cs"}, {"name": "ATS_Strategy108.cs"}]}
    assert file_strategy_ids(entry, known) == ["7", "81", "108"]
    # the other series, however the prefix is written, including plural lists and ranges
    for name in ("AI Generate Strategy #2.zip", "AI AG Strategy 8.zip", "AG Strategies 8-16.zip",
                 "AutoStrategies 8,9.zip", "AI_Strategies8,9.zip"):
        assert file_strategy_ids({"filename": name}, known) == [], name
    assert file_strategy_ids({"filename": "ATS Strategies 16 & 17.zip"}, known) == ["16", "17"]
    assert file_strategy_ids({"filename": "BAG Strategy 5.cs"}, known) == ["5"]


def test_the_index_is_followed_through_a_renamed_address(mini):
    """The publisher's index can link a post by its old slug; the catalog follows the recorded alias
    instead of falling back to an earlier announcement."""
    import json as _json

    from conftest import _post, _write

    index_path = mini.raw_posts / "strategy-descriptions.json"
    index = _json.loads(index_path.read_text())
    index["body_html"] = index["body_html"].replace("/p/automated-trading-strategy-7", "/p/old-strategy-7-address")
    index_path.write_text(_json.dumps(index))
    _write(mini.raw_posts / "strategy-7-postponed.json",
           _post(5, "strategy-7-postponed", "Strategy 7 Postponed", "2021-02-01", "<p>Strategy 7 comes next month.</p>"))
    missing = _json.loads((mini.manifests / "missing-posts.json").read_text())
    missing["aliases"] = {"old-strategy-7-address": "automated-trading-strategy-7"}
    (mini.manifests / "missing-posts.json").write_text(_json.dumps(missing))
    from ats.sync import Syncer

    Syncer(mini, None, log=lambda _m: None).write_posts_manifest()
    build_catalog(mini)
    data = _json.loads((mini.manifests / "strategies.json").read_text())
    assert data["strategies"]["7"]["first_post"] == "automated-trading-strategy-7"
    assert any(e["slug"] == "automated-trading-strategy-7" for e in data["index_entries"])


def test_generic_secret_patterns_see_quoted_json_keys(built):
    from ats.verify import GENERIC_PATTERNS

    samples = {
        "bearer token": '{"Authorization": "Bearer ' + "A" * 32 + '"}',
        "session cookie": '{"substack.sid": "' + "B" * 32 + '"}',
        "session cookie (name/value record)": '{"name": "substack.sid", "value": "' + "s%3A" + "C" * 40 + '"}',
    }
    for kind, text in samples.items():
        assert GENERIC_PATTERNS[kind].search(text), kind
    assert not GENERIC_PATTERNS["session cookie"].search('if "substack.sid" not in cookies.get(HOST, {}):')


def test_deep_verify_hashes_every_copy(built):
    layout, _, _, _ = built
    images = json.loads((layout.manifests / "images.json").read_text())["images"]
    entry = next(v for v in images.values() if v.get("file"))
    target = next(layout.content.glob(f"*/*/images/{entry['file']}"))
    data = bytearray(target.read_bytes())
    data[-1] ^= 0xFF                      # same size, different bytes
    target.write_bytes(bytes(data))
    report = verify(layout)
    assert not report["ok"] and report["images"]["missing_or_damaged_count"] == 1
    assert "hash mismatch" in report["images"]["missing_or_damaged"][0]
    assert verify(layout, deep=False)["images"]["missing_or_damaged_count"] == 0


def test_verify_checks_each_post_that_shows_an_image(built):
    """A second post showing an image needs its own copy, whatever the manifest's post list says."""
    from conftest import IMAGE_URL

    layout, _, _, _ = built
    raw = layout.raw_posts / "weekly-update.json"
    post = json.loads(raw.read_text())
    post["body_html"] += f'<p><img src="{IMAGE_URL}" alt="same chart"></p>'
    raw.write_text(json.dumps(post))
    report = verify(layout)
    assert not report["ok"] and report["images"]["missing_or_damaged_count"] == 1
    assert "2021-03-08-weekly-update/images/" in report["images"]["missing_or_damaged"][0]


def test_verify_flags_manifest_entries_without_a_digest(built):
    layout, _, _, _ = built
    media_dir = _post_dir(layout, "weekly-update") / "media"
    media_dir.mkdir()
    (media_dir / "episode.mp3").write_bytes(b"ID3" + b"\x00" * 61)
    (layout.manifests / "media.json").write_text(json.dumps({"media": {"abc": {
        "path": layout.rel(media_dir / "episode.mp3"), "bytes": 64, "media_type": "audio"}}}))
    report = verify(layout)
    assert report["media"]["missing_or_damaged"] == ["abc (manifest entry incomplete)"] and not report["ok"]


def test_bare_addresses_in_embedded_notes_become_links():
    from bs4 import BeautifulSoup

    from ats.render import _card

    soup = BeautifulSoup("", "html.parser")
    card = _card(soup, "Note by A", None, "2024-01-01", "See https://example.com/p/one. And https://example.com/two")
    assert [a["href"] for a in card.find_all("a")] == ["https://example.com/p/one", "https://example.com/two"]
    assert card.get_text() == "Note by A — 2024-01-01See https://example.com/p/one. And https://example.com/two"


def _forward_test(layout, rows: list[tuple[str, str, float, str]]) -> None:
    """A saved forward test: the members' table (name, instrument, net, page slug) and those strategy pages."""
    import hashlib

    raw = layout.raw_forwardtest
    table = "".join(
        f'<tr data-name="{name}" data-instrument="{inst}" data-stage="Core" data-status="live" data-position="flat" '
        f'data-net="{net}" data-total="{net}" data-unreal="0" data-pf="1.5" data-wr="60" data-trades="80" '
        f'data-days="100" data-perday="10" data-maxdd="900"><td><span class="sub2">running since Jul 27</span></td>'
        f'<td><a class="badge" href="#stage-definitions" title="At least 30 days and 75 closed trades.">Core</a></td>'
        f'<td>{f"<a href=/strategy/{slug}>Page</a>" if slug else ""}</td></tr>' for name, inst, net, slug in rows)
    files = {"/members": ("members.html", f"<html><head><title>Members</title></head><body><table>{table}</table></body></html>")}
    for name, inst, net, slug in rows:
        if slug:
            files[f"/strategy/{slug}"] = (f"strategy/{slug}.html", (
                f"<html><head><title>{name}</title></head><body><h1>{name}</h1><div class='meta'>{inst} · Core · "
                f"simulated forward test on live market data · running 100 days since Jul 27, 2026</div>"
                f"<div class='netbig'>Net ${net:,.0f}</div></body></html>"))
    pages = {}
    for path, (name, html) in files.items():
        data = html.encode()
        (raw / name).parent.mkdir(parents=True, exist_ok=True)
        (raw / name).write_bytes(data)
        pages[path] = {"file": name, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                       "content_type": "text/html", "title": name, "fetched_at": "2026-11-17T01:43:00Z"}
    (layout.manifests / "forwardtest.json").write_text(json.dumps(
        {"host": "atsforwardtest.com", "updated_at": "2026-11-17T01:43:19Z", "pages": pages}))


def _protected_build(layout, key: str, filename: str, linked_slug: str) -> None:
    """A compiled NinjaScript add-on: a .dll and a stub .cs without strategy logic."""
    folder = layout.downloads / "gdrive" / f"{filename.lower().replace('.zip', '')}__{key}"
    stub = "namespace NinjaTrader.NinjaScript.Strategies { }  // compiled add-on stub\n"
    (folder / "src").mkdir(parents=True, exist_ok=True)
    (folder / "src" / filename.replace(".zip", ".cs")).write_text(stub)
    (folder / filename).write_bytes(b"PK\x05\x06" + b"\0" * 18)
    manifest = json.loads((layout.manifests / "downloads.json").read_text())
    manifest["downloads"][f"gdrive:{key}"] = {
        "status": "ok", "filename": filename, "path": layout.rel(folder / filename), "dir": layout.rel(folder),
        "bytes": 22, "sha256": "0" * 64, "kind": "gdrive", "id": key,
        "zip_members": [{"name": "Info.xml"}, {"name": filename.replace(".zip", ".cs")}, {"name": filename.replace(".zip", ".dll")}],
        "extracted": [f"src/{filename.replace('.zip', '.cs')}"],
        "linked_from": [{"slug": linked_slug, "text": "here", "where": "post"}]}
    (layout.manifests / "downloads.json").write_text(json.dumps(manifest))


def test_catalog_labels_code_and_joins_the_forward_test(mini):
    render_all(mini)
    _forward_test(mini, [("Strategy 7", "NQ", 4200.0, "strategy-7"), ("Strategy 188", "ES", -300.0, ""),
                         ("Auto Strategy 47", "NQ", 900.0, "")])
    _protected_build(mini, "LICKEY0000000000000000000000000001", "Strategy7_LIC.zip", "automated-trading-strategy-7")
    _protected_build(mini, "PACKKEY000000000000000000000000002", "Pack.zip", "weekly-update")
    (mini.data / "manual").mkdir(parents=True, exist_ok=True)
    (mini.data / "manual" / "strategy-files.json").write_text(json.dumps({
        "files": [{"strategy": "188", "download": "gdrive:PACKKEY000000000000000000000000002", "why": "a post, line 1"}],
        "posts": [{"strategy": "12", "post": "weekly-update", "why": "content/x/index.md:3"}]}))
    summary = build_catalog(mini)

    downloads = json.loads((mini.manifests / "downloads.json").read_text())["downloads"]
    assert downloads[f"gdrive:{DRIVE_ID}"]["code"] == "open"
    assert downloads["gdrive:LICKEY0000000000000000000000000001"]["code"] == "licensed"     # "_LIC" in the name
    assert downloads["gdrive:PACKKEY000000000000000000000000002"]["code"] == "compiled"     # nothing says either way
    # linked from the post about 12 (by its link), and to 188 by hand
    assert downloads["gdrive:PACKKEY000000000000000000000000002"]["strategies"] == ["12", "188"]

    page7 = (mini.strategies / "strategy-7.md").read_text()
    assert "**Code in this archive:** open source + needs license key" in page7
    assert "Strategy7_LIC.zip" in page7 and "protected build (compiled, no source): needs your license key" in page7
    assert "## Forward test (atsforwardtest.com)" in page7 and "[page](../forwardtest/strategy/strategy-7.md)" in page7
    page188 = (mini.strategies / "strategy-188.md").read_text()
    assert "No archived post introduces this strategy" in page188 and "**Code in this archive:** compiled build" in page188
    assert "as stated in a post, line 1" in page188 and "| Strategy 188 | ES | Core |" in page188
    page12 = (mini.strategies / "strategy-12.md").read_text()
    assert "linked by hand" in page12 and "Weekly Update" in page12
    assert not (mini.strategies / "strategy-47.md").exists()                              # AutoStrategy 47 is not ATS 47

    keys = (mini.strategies / "license-keys.md").read_text()
    assert "## Protected builds that need your key (1)" in keys and "| file name |" in keys
    assert "## Compiled builds whose posts don't say (1)" in keys and "[188](strategy-188.md)" in keys
    readme = (mini.strategies / "README.md").read_text()
    assert "| [188](strategy-188.md) |" in readme and "forward test only" in readme and "1 · best −$300" in readme

    overview = (mini.forwardtest / "README.md").read_text()
    assert "[open source + needs license key](../strategies/strategy-7.md)" in overview
    assert "AutoStrategy series (not an ATS number)" in overview
    assert summary["forwardtest"]["book_numbers"] == 2 and summary["forwardtest"]["numbers_without_code"] == 0
    data = json.loads((mini.manifests / "strategies.json").read_text())
    assert {"7", "12", "188"} <= set(data["known_ids"]) and "47" not in data["known_ids"]
    assert data["forwardtest"]["numbers"] == ["7", "188"]


def test_catalog_retains_families_from_dated_rosters_without_counting_them_as_current(mini):
    render_all(mini)
    _forward_test(mini, [("Strategy 188", "ES", -300.0, "")])
    build_catalog(mini)
    assert (mini.strategies / "strategy-188.md").is_file()

    history = mini.raw_forwardtest / "history"
    history.mkdir()
    rows = [{"name": f"Strategy {sid}", "ats_id": sid, "series": "ATS"} for sid in ("188", "0", "00", "7")]
    rows.append({"name": "Auto Strategy 47", "ats_id": "47", "series": "AutoStrategy"})
    for name in ("2026-11-17-book.csv", "2026-12-08-abcdef123456-book.csv"):
        with (history / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["name", "ats_id", "series"])
            writer.writeheader()
            writer.writerows(rows)
    (history / "undated-book.csv").write_text("name,ats_id,series\nStrategy 999,999,ATS\n")
    _forward_test(mini, [("Strategy 7", "NQ", 4200.0, "strategy-7")])
    result = build_catalog(mini)

    data = json.loads((mini.manifests / "strategies.json").read_text())
    assert {"188", "0", "00"} <= set(data["known_ids"])
    assert "47" not in data["known_ids"] and "999" not in data["known_ids"]
    assert data["forwardtest"]["numbers"] == ["7"]
    assert result["forwardtest"]["book_numbers"] == 1
    for sid in ("188", "0", "00"):
        entry = data["strategies"][sid]
        assert entry["forwardtest"] is None and entry["posts"] == [] and entry["files"] == []
        assert entry["historical_forwardtest"]["date"] == "2026-12-08"
        page = (mini.strategies / f"strategy-{sid}.md").read_text()
        assert "historical forward-test records" in page
        assert "../data/raw/forwardtest/history/2026-12-08-abcdef123456-book.csv" in page
    readme = (mini.strategies / "README.md").read_text()
    assert "In the forward test: 1 strategy numbers" in readme
    assert "historical 2026-12-08" in readme
    assert "## Historical forward-test presence" not in (mini.strategies / "strategy-7.md").read_text()


def test_catalog_retains_retired_only_families_with_roster_provenance(mini, monkeypatch):
    import ats.catalog as catalog

    render_all(mini)
    _forward_test(mini, [("Strategy 7", "NQ", 4200.0, "strategy-7")])
    forward = catalog.load_forwardtest(mini)
    forward["retired"] = [
        {"name": f"Strategy {sid}", "ats_id": sid, "series": "ATS", "instrument": "NQ",
         "removed": "2026-12-08", "reason": "Test completed"} for sid in ("280", "282", "283", "286")
    ] + [{"name": "Auto Strategy 47", "ats_id": None, "series": "AutoStrategy", "instrument": "NQ"}]
    monkeypatch.setattr(catalog, "load_forwardtest", lambda _layout: forward)
    result = build_catalog(mini)

    data = json.loads((mini.manifests / "strategies.json").read_text())
    assert data["forwardtest"]["numbers"] == ["7"]
    assert result["forwardtest"]["book_numbers"] == 1
    assert "47" not in data["known_ids"]
    for sid in ("280", "282", "283", "286"):
        entry = data["strategies"][sid]
        assert entry["forwardtest"] is None and entry["posts"] == [] and entry["files"] == []
        assert entry["historical_forwardtest"] is None
        page = (mini.strategies / f"strategy-{sid}.md").read_text()
        assert "../forwardtest/members.md#tested-and-retired" in page
        assert f"| Strategy {sid} | NQ | 2026-12-08 | Test completed |" in page
        assert "## Tested and retired" in page
    readme = (mini.strategies / "README.md").read_text()
    assert "In the forward test: 1 strategy numbers" in readme
    assert "| none | retired |" in readme



def test_a_bare_compiled_file_is_labelled_without_being_opened(tmp_path):
    from ats.catalog import file_code_kind

    entry = {"filename": "Strategy7_LIC.dll", "dir": "downloads/x", "path": "downloads/x/Strategy7_LIC.dll"}
    assert file_code_kind(entry, tmp_path, lambda slug: False) == ("licensed", ["file name"])
    assert file_code_kind({**entry, "filename": "Helper.dll"}, tmp_path, lambda slug: False) == ("compiled", [])


def test_every_session_in_a_har_is_scanned_for(tmp_path):
    from ats.paths import PUBLICATION_HOST
    from ats.verify import har_secrets

    def entry(url, cookies, headers=()):
        return {"request": {"url": url, "cookies": [{"name": n, "value": v} for n, v in cookies],
                            "headers": [{"name": "User-Agent", "value": "UA"}, *headers]}, "response": {"cookies": []}}

    har = tmp_path / "both.har"
    har.write_text(json.dumps({"log": {"entries": [
        entry(f"https://{PUBLICATION_HOST}/api/v1/posts", [("substack.sid", "s" * 40)]),
        entry("https://atsforwardtest.com/members", [], [{"name": "Cookie", "value": "ats_member=" + "m" * 40}]),
    ]}}))
    values = set(har_secrets(har)["cookie value"])
    assert {"s" * 40, "m" * 40} <= values


def test_the_mcp_reader_opens_forward_test_files(tmp_path):
    from ats.paths import Layout
    from ats.rag.mcp_server import _safe_path

    (tmp_path / "AGENTS.md").write_text("# Contract\n", encoding="utf-8")
    (tmp_path / "CLAUDE.md").symlink_to("AGENTS.md")
    layout = Layout(tmp_path)
    assert _safe_path(layout, "forwardtest/README.md") == (tmp_path / "forwardtest" / "README.md").resolve()
    assert _safe_path(layout, "AGENTS.md") == (tmp_path / "AGENTS.md").resolve()
    assert _safe_path(layout, "CLAUDE.md") == (tmp_path / "AGENTS.md").resolve()
    with pytest.raises(ValueError):
        _safe_path(layout, "../outside.md")
