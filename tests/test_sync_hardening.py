"""The downloader's failure paths: what it refuses, and what it must never lose. No network."""

from __future__ import annotations

import json
import zipfile
from email.message import Message

import pytest

from ats.htmlutil import ImageRef, image_basename
from ats.http import Client, HttpError, Response, safe_detail
from ats.paths import PUBLICATION_HOST
from ats.session import Session
from ats.substack import parse_sitemap, sanitize_comment
from ats.sync import (
    Syncer,
    entitlement,
    extract_text_sources,
    is_safe_component,
    post_changed,
    post_dirname,
    post_from_snapshot,
    safe_filename,
)

TOKEN = "eyJ1c2VyX2lkIjoxMjM0NTY3LCJzdWIiOiJwb3N0LXJlYWN0aW9uIn0.abcdefghijklmnopqrstuvwxyz0123456789"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def _session() -> Session:
    return Session(cookies={PUBLICATION_HOST: {"substack.sid": "s" * 40}, "substack.com": {}},
                   browser_headers={"user-agent": "UA"})


def _response(status: int, body: bytes = b"", url: str = "https://x.test/") -> Response:
    return Response(status=status, url=url, headers=Message(), body=body, size=len(body))


# --------------------------------------------------------------------------- credentials
def test_session_is_sent_over_tls_only_and_only_to_its_host():
    client = Client(_session())
    assert "cookie" in client._headers_for(PUBLICATION_HOST, None, False, True)
    plain = client._headers_for(PUBLICATION_HOST, None, False, False)
    assert "cookie" not in plain and plain["user-agent"] != "UA"
    assert "cookie" not in client._headers_for("substackcdn.com", None, False, True)
    assert "cookie" not in client._headers_for("evil." + PUBLICATION_HOST, None, False, True)


@pytest.mark.parametrize("url", ["file:///etc/hostname", "ftp://example.com/a.png", "data:text/plain,hi", "//no-scheme/x"])
def test_only_http_addresses_are_ever_opened(url):
    client = Client(None, max_retries=0)
    with pytest.raises(HttpError) as err:
        client.get(url)
    assert "not an http(s) address" in str(err.value)
    assert client.request_count == 0


def test_error_text_carries_no_tokens_or_signed_queries():
    body = (f'{{"error":"bad","next":"https://cdn.example/v.mp4?Signature=abc&Expires=1","token":"{TOKEN}"}}').encode()
    detail = safe_detail(body)
    assert TOKEN not in detail and "Signature" not in detail
    assert '"error":"bad"' in detail and "https://cdn.example/v.mp4?…" in detail
    with pytest.raises(HttpError) as err:
        _response(500, body, "https://api.example/x?token=" + TOKEN).raise_for_status()
    assert TOKEN not in str(err.value)


def test_comment_text_is_scrubbed_of_reader_tokens():
    raw = {"id": 1, "body": f"see https://x.substack.com/p/a?r=1&token={TOKEN} please", "user_id": 5,
           "children": [{"id": 2, "body": f"and https://x.substack.com/p/b?token={TOKEN}", "user_id": 6}]}
    clean = sanitize_comment(raw, author_id=6)
    assert TOKEN not in json.dumps(clean)
    assert "token=REDACTED" in clean["body"] and clean["children"][0]["is_author"]


# --------------------------------------------------------------------------- names and paths
def test_names_that_cannot_be_files_are_changed():
    assert safe_filename("CON.txt") == "_CON.txt" and safe_filename("nul") == "_nul"
    assert safe_filename("console.cs") == "console.cs"
    assert safe_filename("../../etc/passwd") == "passwd"


@pytest.mark.parametrize("bad", ["", ".", "..", ".hidden", "a/b", "a\\b", "../x", "c:evil", "a\x00b", "x" * 201, None, 7])
def test_unsafe_path_components_are_recognised(bad):
    assert not is_safe_component(bad)


def test_post_folder_names_cannot_leave_their_section():
    assert post_dirname({"slug": "strategy-7", "post_date": "2021-03-01T10:00:00Z"}) == "2021-03-01-strategy-7"
    assert post_dirname({"slug": "strategy-7", "post_date": "../../../x"}) == "0000-00-00-strategy-7"
    with pytest.raises(ValueError):
        post_dirname({"slug": "../../outside", "post_date": "2021-03-01"})


def test_zip_members_cannot_collide_or_abort_the_extraction(tmp_path):
    archive = tmp_path / "bundle.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("Strategies/a?b.cs", "first")
        zf.writestr("Strategies/a*b.cs", "second")
        zf.writestr("Strategies/Good.cs", "class Good {}")
        zf.writestr("Strategies/Broken.cs", "x" * 4000)
        zf.writestr("../escape.cs", "nope")
    data = bytearray(archive.read_bytes())
    start = data.index(b"x" * 100)   # stored uncompressed: damage the member so its CRC check fails
    data[start:start + 50] = b"y" * 50
    archive.write_bytes(bytes(data))
    out = tmp_path / "src"
    names = extract_text_sources(archive, out)
    assert "Strategies/Good.cs" in names and "Strategies/Broken.cs" not in names
    assert len([n for n in names if n.startswith("Strategies/a_b")]) == 2 and len(set(names)) == len(names)
    assert sorted(p.read_text() for p in out.glob("Strategies/a_b*")) == ["first", "second"]
    assert not list(out.rglob("*.part")) and not (tmp_path / "escape.cs").exists()


def test_two_images_with_one_name_get_distinct_files():
    a, b = "https://a.example/img/chart.png", "https://b.example/img/chart.png"
    assert image_basename(a) == image_basename(b) == "chart.png"
    assert image_basename(a, unique=True) != image_basename(b, unique=True)
    assert image_basename(a, unique=True).startswith("chart-") and image_basename(a, unique=True).endswith(".png")


# --------------------------------------------------------------------------- judging what was fetched
def test_short_previews_are_not_called_complete():
    assert entitlement({"audience": "only_paid", "wordcount": 90, "body_html": "<p>two words</p>"}) == "preview"
    assert entitlement({"audience": "only_paid", "wordcount": 12, "body_html": "<p>two words</p>"}) == "full"


def test_snapshot_payload_may_be_html_escaped():
    payload = json.dumps({"post": {"id": 9, "slug": "old-post", "body_html": "<p>hi</p>"}}).replace('"', "&quot;")
    page = f'<script type="application/json" id="preloads-json">{payload}</script>'
    assert post_from_snapshot(page)["slug"] == "old-post"


def test_sitemap_dates_are_read():
    xml = ("<urlset><url><loc>https://h.example/archive</loc></url>"
           "<url><loc>https://h.example/p/one</loc><lastmod>2026-11-16</lastmod></url>"
           "<url><loc>https://h.example/p/two</loc></url></urlset>")
    assert parse_sitemap(xml) == {"post_slugs": ["one", "two"], "other_paths": ["/archive"], "lastmod": {"one": "2026-11-16"}}


def test_edits_are_noticed_through_the_sitemap_date():
    brief = {"title": "T", "subtitle": None, "wordcount": 500, "audience": "only_paid", "section_id": 1,
             "post_date": "2024-01-01T00:00:00Z"}
    stored = {**brief, "updated_at": "2024-01-02T09:00:00Z", "_archive": {"fetched_at": "2024-03-01T00:00:00Z"}}
    assert post_changed(None, brief, None)
    assert not post_changed(stored, brief, "2024-01-02")            # same edit day as the copy
    assert post_changed(stored, brief, "2024-06-30")                # edited since: title and length unchanged
    assert post_changed(stored, {**brief, "wordcount": 501}, "2024-01-02")
    assert not post_changed(stored, brief, None)                    # no date known: the listing decides
    same_day = {**stored, "updated_at": "2024-03-01T08:00:00Z"}
    assert post_changed(same_day, brief, "2024-03-01")              # edited on the day it was fetched: look again
    assert not post_changed(stored, None, "2024-01-02")             # sitemap-only page, unchanged
    assert post_changed({**stored, "_archive": {"unlisted": True, "fetched_at": "2024-03-01T00:00:00Z"}}, brief, "2024-01-02")


# --------------------------------------------------------------------------- never lose what is stored
class StubClient:
    """Answers GETs from a table; anything else is a network failure."""

    def __init__(self, answers: dict):
        self.answers = answers
        self.request_count = 0
        self.seen: list[str] = []

    def get(self, url, **kw):
        self.request_count += 1
        self.seen.append(url)
        for fragment, answer in self.answers.items():
            if fragment in url:
                if isinstance(answer, Exception):
                    raise answer
                return answer
        raise HttpError(0, url, "network failure after 1 attempts")


def _syncer(layout, answers: dict, **kw) -> Syncer:
    syncer = Syncer(layout, None, log=lambda msg: None, **kw)
    syncer.client = StubClient(answers)
    syncer.api.client = syncer.client
    return syncer


def test_a_forced_image_refresh_that_fails_keeps_the_stored_image(mini):
    syncer = _syncer(mini, {}, force=True)
    before = json.loads((mini.manifests / "images.json").read_text())["images"]
    files = sorted(p.relative_to(mini.root).as_posix() for p in mini.content.glob("*/*/images/*"))
    assert files
    syncer.sync_images()
    after = json.loads((mini.manifests / "images.json").read_text())["images"]
    assert sorted(p.relative_to(mini.root).as_posix() for p in mini.content.glob("*/*/images/*")) == files
    assert {k: v.get("file") for k, v in after.items()} == {k: v.get("file") for k, v in before.items()}
    assert any("kept the stored copy" in e["reason"] for e in syncer.report["errors"])


def test_a_deleted_thread_does_not_erase_the_stored_comments(mini):
    stored = sorted(mini.raw_comments.glob("*.json"))
    assert stored
    before = {p.name: p.read_text() for p in stored}
    syncer = _syncer(mini, {"/comments": _response(404)}, force=True)
    syncer.sync_comments()
    assert {p.name: p.read_text() for p in sorted(mini.raw_comments.glob("*.json"))} == before
    # … and neither does an empty answer while the listing still counts comments
    syncer = _syncer(mini, {"/comments": _response(200, b'{"comments": []}')}, force=True)
    syncer.sync_comments()
    assert {p.name: p.read_text() for p in sorted(mini.raw_comments.glob("*.json"))} == before
    assert any("kept the stored thread" in e["reason"] for e in syncer.report["errors"])


def test_an_unlisted_post_that_disappears_is_kept_and_marked(mini):
    path = mini.raw_posts / "automated-trading-strategy-7.json"
    post = json.loads(path.read_text())
    post["_archive"].update({"unlisted": True, "discovered_via": "link"})
    path.write_text(json.dumps(post))
    syncer = _syncer(mini, {"/api/v1/posts/automated-trading-strategy-7": _response(404)})
    state = syncer._load_missing()
    assert syncer._fetch_unlisted("automated-trading-strategy-7", "link", [], state, []) is False
    kept = json.loads(path.read_text())
    assert kept["body_html"] == post["body_html"] and kept["_archive"]["gone_since"]
    assert "automated-trading-strategy-7" not in state["missing"]
    row = next(r for r in syncer.write_posts_manifest() if r["slug"] == "automated-trading-strategy-7")
    assert row["removed_upstream"] and not row["listed"]


def test_an_edited_unlisted_post_is_fetched_again(mini):
    path = mini.raw_posts / "automated-trading-strategy-7.json"
    post = json.loads(path.read_text())
    post["_archive"].update({"unlisted": True, "discovered_via": "link"})
    post["updated_at"] = "2021-03-01T00:00:00Z"
    path.write_text(json.dumps(post))
    live = {**{k: v for k, v in post.items() if k != "_archive"}, "updated_at": "2022-01-01T00:00:00Z",
            "body_html": "<p>rewritten</p>", "wordcount": 1}
    syncer = _syncer(mini, {"/api/v1/posts/automated-trading-strategy-7": _response(200, json.dumps(live).encode())})
    found: list[str] = []
    assert syncer._fetch_unlisted("automated-trading-strategy-7", "link", [], syncer._load_missing(), found) is True
    stored = json.loads(path.read_text())
    assert stored["body_html"] == "<p>rewritten</p>" and stored["_archive"]["unlisted"] and found == []
    # unchanged the second time: nothing is rewritten
    stamp = path.stat().st_mtime_ns
    assert syncer._fetch_unlisted("automated-trading-strategy-7", "link", [], syncer._load_missing(), found) is False
    assert path.stat().st_mtime_ns == stamp


def test_one_request_that_keeps_failing_does_not_stop_discovery(mini):
    syncer = _syncer(mini, {})   # every request fails
    state = syncer._load_missing()
    assert syncer._fetch_unlisted("some-unknown-post", "link", ["x"], state, []) is False
    assert "some-unknown-post" not in state["missing"]          # unknown is not the same as gone
    assert any("some-unknown-post" == e["item"] for e in syncer.report["errors"])


def test_a_site_answer_that_is_not_a_post_is_refused(mini):
    bad = {"id": 5, "slug": "../../outside", "body_html": "<p>x</p>"}
    syncer = _syncer(mini, {"/api/v1/posts/": _response(200, json.dumps(bad).encode())})
    assert syncer._fetch_unlisted("looks-fine", "link", [], syncer._load_missing(), []) is False
    assert not (mini.root.parent / "outside.json").exists()
    assert not list(mini.raw_posts.glob("*outside*"))


def test_an_image_ref_is_only_reused_when_intact(mini):
    """A truncated file on disk is fetched again rather than trusted."""
    images = json.loads((mini.manifests / "images.json").read_text())["images"]
    src, entry = next((k, v) for k, v in images.items() if v.get("file"))
    target = next(mini.content.glob(f"*/*/images/{entry['file']}"))
    target.write_bytes(b"\x89PNG")
    syncer = _syncer(mini, {})
    out = syncer._ensure_image(ImageRef(src=src, fallback=src), [target.parent.parent], entry)
    assert "error" in out
