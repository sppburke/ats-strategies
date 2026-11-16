"""Offline pipeline, end to end, on the miniature archive from conftest.py:
raw payloads -> Markdown -> strategy catalog -> search index -> verification."""

from __future__ import annotations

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


# --------------------------------------------------------------------------- review regressions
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
