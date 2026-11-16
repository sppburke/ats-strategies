"""What the downloader must never lose or leak, part two: complete copies, stored files, sessions.

No network: every request is answered from a table (or fails).
"""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import zipfile
import zlib
from email.message import Message

import pytest

from ats import sync as sync_module
from ats.htmlutil import ImageRef, image_basename
from ats.http import Client, HttpError, NetworkDown, Response, _inflate
from ats.paths import PUBLICATION_HOST
from ats.session import Session, SessionError
from ats.substack import redact_reader_tokens
from ats.sync import (
    classify_google_html,
    extract_text_sources,
    keeps_more,
    post_changed,
    resolve_alias,
    safe_filename,
)

from conftest import DRIVE_ID, IMAGE_URL

STRATEGY_7 = "automated-trading-strategy-7"


def _response(status: int, body: bytes = b"", url: str = "https://x.test/", headers: dict | None = None) -> Response:
    msg = Message()
    for key, value in (headers or {}).items():
        msg[key] = value
    return Response(status=status, url=url, headers=msg, body=body, size=len(body))


class StubClient:
    """Answers GETs from a table, by URL fragment; anything else is a failed request.

    An answer may be a Response, an exception to raise, or ``(status, bytes, headers)`` for a
    download that is written to ``dest`` the way the real client streams it.
    """

    def __init__(self, answers: dict):
        self.answers = answers
        self.request_count = 0
        self.seen: list[str] = []

    def get(self, url, dest=None, **kw):
        self.request_count += 1
        self.seen.append(url)
        for fragment, answer in self.answers.items():
            if fragment in url:
                if isinstance(answer, Exception):
                    raise answer
                if isinstance(answer, tuple):
                    status, body, headers = answer
                    resp = _response(status, b"" if dest else body, url, headers)
                    if dest is not None:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(body)
                        resp.path, resp.size, resp.sha256 = dest, len(body), hashlib.sha256(body).hexdigest()
                    return resp
                return answer
        raise HttpError(0, url, "network failure after 1 attempts")


def _syncer(layout, answers: dict, **kw) -> sync_module.Syncer:
    syncer = sync_module.Syncer(layout, None, log=lambda msg: None, **kw)
    syncer.client = StubClient(answers)
    syncer.api.client = syncer.client
    return syncer


def _raw(layout, slug: str) -> dict:
    return json.loads((layout.raw_posts / f"{slug}.json").read_text())


def _save_raw(layout, post: dict) -> None:
    (layout.raw_posts / f"{post['slug']}.json").write_text(json.dumps(post))


def _preview_of(post: dict, **changes) -> dict:
    """What the site serves when the session no longer covers a paid post: a few words of it."""
    live = {k: v for k, v in post.items() if k != "_archive"}
    live.update({"body_html": "<p>Only the first lines.</p>", "wordcount": 400}, **changes)
    return live


# --------------------------------------------------------------------------- the HTTP client
def test_decoded_bodies_are_bounded_and_truncation_is_noticed():
    data = b"x" * 5000
    assert _inflate(gzip.compress(data), "gzip", 10_000) == data
    assert _inflate(gzip.compress(b"ab") + gzip.compress(b"cd"), "gzip", 100) == b"abcd"   # several members
    assert _inflate(zlib.compress(data), "deflate", 10_000) == data
    with pytest.raises(ValueError):
        _inflate(gzip.compress(data), "gzip", 4999)
    with pytest.raises(EOFError):
        _inflate(gzip.compress(data)[:-12], "gzip", 10_000)
    assert _inflate(b"plain", "", 10) == b"plain"


def test_a_dead_network_stops_instead_of_failing_item_by_item(monkeypatch):
    client = Client(None, max_retries=0)
    monkeypatch.setattr(Client, "_sleep_backoff", staticmethod(lambda attempt, retry_after: None))
    failing = True

    def fake(url, headers, dest, max_bytes):
        if failing:
            raise OSError("no route to host")
        return _response(200, b"{}", url)

    monkeypatch.setattr(client, "_get_following_redirects", fake)
    for _ in range(2):
        with pytest.raises(HttpError):
            client.get("https://a.test/x?token=secret")
    failing = False
    assert client.get("https://a.test/ok").ok          # an answer resets the count
    failing = True
    for _ in range(2):
        with pytest.raises(HttpError):
            client.get("https://a.test/x")
    with pytest.raises(NetworkDown) as err:
        client.get("https://a.test/x?token=secret")
    assert not isinstance(err.value, HttpError) and "secret" not in str(err.value)


def test_callers_cannot_add_credentials_of_their_own():
    session = Session(cookies={PUBLICATION_HOST: {"substack.sid": "s" * 40}}, browser_headers={"user-agent": "UA"})
    client = Client(session)
    extra = {"Cookie": "planted=1", "Authorization": "Bearer x", "Proxy-Authorization": "y", "Accept": "image/*"}
    elsewhere = client._headers_for("cdn.example", extra, True)
    assert {"cookie", "authorization", "proxy-authorization"}.isdisjoint(elsewhere)
    assert elsewhere["accept"] == "image/*"
    own = client._headers_for(PUBLICATION_HOST, extra, False)
    assert own["cookie"] == "substack.sid=" + "s" * 40 and "authorization" not in own


def test_the_session_is_only_taken_from_tls_requests(tmp_path):
    def entry(scheme: str, value: str) -> dict:
        return {"request": {"url": f"{scheme}://{PUBLICATION_HOST}/api/v1/archive",
                            "cookies": [{"name": "substack.sid", "value": value}],
                            "headers": [{"name": "User-Agent", "value": "UA"}]},
                "response": {"cookies": []}}

    har = tmp_path / "s.har"
    har.write_text(json.dumps({"log": {"entries": [entry("https", "t" * 40), entry("http", "p" * 40)]}}))
    session = Session.from_har(har)
    assert session.cookies[PUBLICATION_HOST]["substack.sid"] == "t" * 40
    har.write_text(json.dumps({"log": {"entries": [entry("http", "p" * 40)]}}))
    with pytest.raises(SessionError):
        Session.from_har(har)


def test_signed_media_parameters_are_redacted():
    # Assembled at run time: written out whole, these made-up values would (rightly) trip `ats verify`.
    pair = "Key-Pair" + "-Id"
    url = ("https://cdn.example/v.mp4?Expires=1700000000&Signature=abcdefghijklmnopqrstuvwxyz012345"
           f"&{pair}=APKAEXAMPLEEXAMPLE12&Policy=eyJTdGF0ZW1lbnQiOlt7IlJlc291cmNlIjoiaHR0cHM6")
    clean = redact_reader_tokens(url)
    assert "abcdefghijklmnop" not in clean and "APKAEXAMPLE" not in clean and "eyJTdGF0ZW1lbnQi" not in clean
    assert "Signature=REDACTED" in clean and "Expires=1700000000" in clean


def test_device_names_are_never_used_for_files():
    assert image_basename("https://cdn.example/images/aux.png") == "_aux.png"
    assert image_basename("https://cdn.example/images/com1.jpeg").startswith("_com1")
    assert safe_filename("PRN") == "_PRN" and safe_filename("prn-results.csv") == "prn-results.csv"


# --------------------------------------------------------------------------- posts: never trade down
def test_keeps_more_compares_what_is_held_with_what_came_back():
    assert keeps_more({"_archive": {"entitlement": "full"}}, "preview")
    assert not keeps_more({"_archive": {"entitlement": "full"}}, "full")
    assert not keeps_more({"_archive": {"entitlement": "preview"}}, "preview")
    assert not keeps_more(None, "preview")


class FakeAPI:
    """The listing calls of the Substack API; the post itself comes from ``posts``."""

    def __init__(self, base: str, listing: list[dict], posts: dict[str, dict]):
        self.base, self.listing, self.posts = base, listing, posts
        self.client = None

    def iter_archive(self, sort):
        return iter(self.listing)

    def sitemap(self):
        return {"post_slugs": [], "other_paths": [], "lastmod": {}}

    def post(self, slug):
        return self.posts[slug]


def test_a_preview_never_replaces_a_complete_post(mini):
    held = _raw(mini, STRATEGY_7)
    live = _preview_of(held, updated_at="2026-02-01T00:00:00.000Z", audience="only_paid")
    listing = [{"slug": s, "updated_at": "2026-02-01T00:00:00.000Z"}
               for s in ("strategy-descriptions", STRATEGY_7, "weekly-update")]
    syncer = _syncer(mini, {})
    syncer.api = FakeAPI(syncer.api.base, listing, {s: _preview_of(_raw(mini, s), updated_at="2026-02-01T00:00:00.000Z")
                                                    if s != STRATEGY_7 else live for s in [r["slug"] for r in listing]})
    syncer.sync_posts()
    kept = _raw(mini, STRATEGY_7)
    assert kept["body_html"] == held["body_html"] and kept["_archive"]["entitlement"] == "full"
    assert kept["_archive"]["restricted"]["since"]
    assert STRATEGY_7 in syncer.report["steps"]["posts"]["kept_complete_copy_over_preview"]
    # a free post is "full" whatever its length, so it is replaced as usual
    assert _raw(mini, "weekly-update")["body_html"] == "<p>Only the first lines.</p>"


def test_an_unlisted_post_held_in_full_is_not_replaced_by_a_preview(mini):
    held = _raw(mini, STRATEGY_7)
    held["_archive"].update({"unlisted": True, "discovered_via": "link"})
    _save_raw(mini, held)
    live = _preview_of(held, updated_at="2026-02-01T00:00:00.000Z")
    syncer = _syncer(mini, {f"/api/v1/posts/{STRATEGY_7}": _response(200, json.dumps(live).encode())})
    assert syncer._fetch_unlisted(STRATEGY_7, "link", [], syncer._load_missing(), []) is False
    kept = _raw(mini, STRATEGY_7)
    assert kept["body_html"] == held["body_html"] and kept["_archive"]["restricted"]
    assert any("kept the stored copy" in e["reason"] for e in syncer.report["errors"])


def test_a_post_taken_out_of_the_listings_is_kept_and_marked(mini):
    held = _raw(mini, STRATEGY_7)
    syncer = _syncer(mini, {f"/api/v1/posts/{STRATEGY_7}": _response(200, json.dumps(
        {k: v for k, v in held.items() if k != "_archive"}).encode())})
    report = syncer.discover_unlisted({"strategy-descriptions", "weekly-update"})
    assert report["no_longer_listed"] == [STRATEGY_7]
    kept = _raw(mini, STRATEGY_7)
    assert kept["body_html"] == held["body_html"]
    assert kept["_archive"]["unlisted"] and kept["_archive"]["discovered_via"] == "delisted"
    row = next(r for r in syncer.write_posts_manifest() if r["slug"] == STRATEGY_7)
    assert not row["listed"] and not row["removed_upstream"]


def test_a_listing_that_lacks_many_posts_is_not_believed(mini, monkeypatch):
    monkeypatch.setattr(sync_module, "MAX_DELISTED_AT_ONCE", 0)
    syncer = _syncer(mini, {})
    syncer.discover_unlisted({"strategy-descriptions", "weekly-update"})
    assert not any(STRATEGY_7 in url for url in syncer.client.seen)
    assert not _raw(mini, STRATEGY_7)["_archive"].get("unlisted")
    assert any("too many to be believed" in e["reason"] for e in syncer.report["errors"])


def test_recovered_posts_are_checked_even_when_the_archive_index_is_unreachable(mini):
    ghost = "automated-trading-strategy-9-the-ghost"
    syncer = _syncer(mini, {f"/api/v1/posts/{ghost}": _response(404)})
    syncer.sync_wayback()
    assert any(ghost in url for url in syncer.client.seen)
    assert syncer.report["steps"]["wayback"]["index_read"] is False
    assert _raw(mini, ghost)["_archive"]["source"] == "wayback"   # still the saved copy, untouched


# --------------------------------------------------------------------------- comments
def test_comments_removed_upstream_are_kept_and_noted_once(mini):
    post = _raw(mini, STRATEGY_7)
    post["comment_count"] = 0
    _save_raw(mini, post)
    path = mini.raw_comments / f"{STRATEGY_7}.json"
    before = json.loads(path.read_text())
    syncer = _syncer(mini, {"/comments": _response(200, b'{"comments": []}')})
    syncer.sync_comments()
    after = json.loads(path.read_text())
    assert after["comments"] == before["comments"] and after["removed_upstream_since"]
    assert after["listed_comment_count"] == 0 and not syncer.report["errors"]
    again = _syncer(mini, {})
    again.sync_comments()
    assert again.client.request_count == 0 and again.report["steps"]["comments"]["threads_unchanged"] == 1


# --------------------------------------------------------------------------- images
def _image_file(mini):
    entry = json.loads((mini.manifests / "images.json").read_text())["images"][IMAGE_URL]
    return next(mini.content.glob(f"*/*/images/{entry['file']}")), entry


def test_a_damaged_image_whose_refetch_fails_stays_on_record(mini):
    target, entry = _image_file(mini)
    target.write_bytes(b"\x00" * entry["bytes"])          # same length, other bytes
    syncer = _syncer(mini, {})
    syncer.sync_images()
    after = json.loads((mini.manifests / "images.json").read_text())["images"][IMAGE_URL]
    assert after["file"] == entry["file"] and after["sha256"] == entry["sha256"] and after["refresh_error"]
    assert target.is_file()                                # not pruned as an orphan


def test_every_copy_of_an_image_is_compared_by_content(mini, tmp_path):
    target, entry = _image_file(mini)
    good = target.read_bytes()
    other_post = target.parent.parent.parent / "2021-04-02-another-post"
    (other_post / "images").mkdir(parents=True)
    stale = other_post / "images" / entry["file"]
    stale.write_bytes(b"\x00" * len(good))
    syncer = _syncer(mini, {})
    out = syncer._ensure_image(ImageRef(src=IMAGE_URL, fallback=IMAGE_URL), [other_post, target.parent.parent], entry)
    assert "error" not in out and out["_fresh"] is False
    assert stale.read_bytes() == good and syncer.client.request_count == 0


def test_a_dead_network_stops_the_image_step_without_pruning(mini):
    target, entry = _image_file(mini)
    target.write_bytes(b"\x00" * entry["bytes"])
    syncer = _syncer(mini, {"": NetworkDown("down")})
    with pytest.raises(NetworkDown):
        syncer.sync_images()
    images = json.loads((mini.manifests / "images.json").read_text())["images"]
    assert images[IMAGE_URL]["file"] == entry["file"] and target.is_file()


# --------------------------------------------------------------------------- linked files (Google Drive)
KEY = f"gdrive:{DRIVE_ID}"


def _downloads(mini) -> dict:
    return json.loads((mini.manifests / "downloads.json").read_text())["downloads"]


def _zip_bytes(members: dict[str, str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, text in members.items():
            zf.writestr(name, text)
    return buf.getvalue()


def test_a_failed_refresh_keeps_the_download_and_its_record(mini):
    before = _downloads(mini)[KEY]
    syncer = _syncer(mini, {}, force=True)
    syncer.sync_downloads()
    after = _downloads(mini)[KEY]
    assert after["status"] == "ok" and after["path"] == before["path"] and after["refresh_error"]
    assert (mini.root / after["path"]).read_bytes()
    assert any("kept the stored copy" in e["reason"] for e in syncer.report["errors"])


def test_a_refreshed_download_replaces_the_old_folder_whole(mini):
    before = _downloads(mini)[KEY]
    payload = _zip_bytes({"ATSStrategy7v2.cs": "class V2 {}", "readme.txt": "notes"})
    headers = {"Content-Type": "application/zip", "Content-Disposition": 'attachment; filename="ATS Strategy 7 v2.zip"'}
    syncer = _syncer(mini, {"drive.usercontent.google.com": (200, payload, headers)}, force=True)
    syncer.sync_downloads()
    after = _downloads(mini)[KEY]
    assert after["status"] == "ok" and after["dir"] != before["dir"]
    assert not (mini.root / before["dir"]).exists()                    # the superseded folder is gone
    folder = mini.root / after["dir"]
    assert (folder / "src" / "ATSStrategy7v2.cs").read_text() == "class V2 {}"
    assert not [p for p in folder.parent.iterdir() if p.name.startswith((".new-", ".old-", ".dl-"))]


def test_a_refresh_that_cannot_be_processed_leaves_the_old_copy(mini, monkeypatch):
    before = _downloads(mini)[KEY]
    old_file = mini.root / before["path"]
    content = old_file.read_bytes()

    def broken(target, target_dir):
        raise OSError("disk full")

    monkeypatch.setattr(sync_module, "postprocess_download", broken)
    headers = {"Content-Type": "application/octet-stream", "Content-Disposition": 'attachment; filename="ATSStrategy7.cs"'}
    syncer = _syncer(mini, {"drive.usercontent.google.com": (200, b"class Changed {}", headers)}, force=True)
    syncer.sync_downloads()
    after = _downloads(mini)[KEY]
    assert old_file.read_bytes() == content and after["path"] == before["path"] and "disk full" in after["refresh_error"]
    assert not [p for p in old_file.parent.parent.iterdir() if p.name.startswith((".new-", ".old-", ".dl-"))]


@pytest.mark.parametrize("payload, name", [(b"", "ATSStrategy7.cs"), (b"not a zip at all", "ATS Strategy 7.zip"),
                                           (b"<html>oops</html>", "Results.pdf")])
def test_an_empty_or_broken_download_never_replaces_the_stored_one(mini, payload, name):
    before = _downloads(mini)[KEY]
    content = (mini.root / before["path"]).read_bytes()
    headers = {"Content-Type": "application/octet-stream", "Content-Disposition": f'attachment; filename="{name}"'}
    syncer = _syncer(mini, {"drive.usercontent.google.com": (200, payload, headers)}, force=True)
    syncer.sync_downloads()
    after = _downloads(mini)[KEY]
    assert after["path"] == before["path"] and "download rejected" in after["refresh_error"]
    assert (mini.root / before["path"]).read_bytes() == content
    assert not list((mini.downloads / "gdrive").glob(".dl-*"))


def test_a_dead_network_is_not_recorded_as_one_failed_download(mini):
    syncer = _syncer(mini, {"": NetworkDown("down")}, force=True)
    with pytest.raises(NetworkDown):
        syncer.sync_downloads()


def test_repeated_and_conflicting_zip_member_names_are_all_accounted_for(tmp_path):
    archive = tmp_path / "bundle.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("Strategy.cs", "one")
        with pytest.warns(UserWarning):
            zf.writestr("Strategy.cs", "two")             # the same name three times
        with pytest.warns(UserWarning):
            zf.writestr("Strategy.cs", "three")
        zf.writestr("STRATEGY.CS", "four")
        zf.writestr("Folder.cs", "a file")
        zf.writestr("Folder.cs/Inner.cs", "needs a folder where a file is")
    skipped: list[str] = []
    names = extract_text_sources(archive, tmp_path / "src", skipped)
    texts = sorted((tmp_path / "src" / n).read_text() for n in names)
    assert texts == sorted(["one", "two", "three", "four", "a file"]) and len(set(names)) == 5
    assert skipped == ["Folder.cs/Inner.cs"]


def test_google_page_titles_are_cleaned_before_they_are_stored():
    page = "<html><title>Odd\n  page https://x.test/a?sig=1234567890 end</title></html>"
    reason = classify_google_html(page, "https://drive.usercontent.google.com/download")
    assert "sig=" not in reason and "\n" not in reason and "https://x.test/a?…" in reason


# --------------------------------------------------------------------------- third review (R1-R12)
def test_an_image_follows_its_post_to_a_new_section_even_offline(mini):
    target, entry = _image_file(mini)
    good = target.read_bytes()
    post = _raw(mini, STRATEGY_7)
    post["section_id"] = None                               # the publisher moved the post out of its section
    _save_raw(mini, post)
    syncer = _syncer(mini, {})                              # and the image host is unreachable
    syncer.write_posts_manifest()
    syncer.sync_images()
    moved = next(mini.content.glob(f"newsletter/*automated-trading-strategy-7/images/{entry['file']}"))
    assert moved.read_bytes() == good and syncer.client.request_count == 0
    after = json.loads((mini.manifests / "images.json").read_text())["images"][IMAGE_URL]
    assert "refresh_error" not in after and after["posts"] == [moved.parent.parent.name]


def test_a_replacement_is_on_record_before_the_old_copy_goes(mini):
    raw = mini.raw_posts / "weekly-update.json"
    post = json.loads(raw.read_text())
    post["body_html"] += '<p><a href="https://docs.google.com/spreadsheets/d/1ZyXwVuTsRqPoNmLkJiHgFeDcBa987654321/edit">sheet</a></p>'
    raw.write_text(json.dumps(post))
    before = _downloads(mini)[KEY]
    payload = _zip_bytes({"ATSStrategy7v2.cs": "class V2 {}"})
    headers = {"Content-Type": "application/zip", "Content-Disposition": 'attachment; filename="ATS Strategy 7 v2.zip"'}
    syncer = _syncer(mini, {"drive.usercontent.google.com": (200, payload, headers),
                            "docs.google.com": NetworkDown("down")}, force=True)
    seen_on_disk: list[str] = []
    original = syncer._remove_superseded_download

    def removing(rel_dir, ref):                             # at the moment the old folder goes…
        seen_on_disk.append(_downloads(mini)[KEY]["dir"])   # …the manifest on disk names the new one
        original(rel_dir, ref)

    syncer._remove_superseded_download = removing
    with pytest.raises(NetworkDown):
        syncer.sync_downloads()
    stored = _downloads(mini)[KEY]                          # what is on disk after the abort
    assert seen_on_disk == [stored["dir"]] and stored["dir"] != before["dir"]
    assert (mini.root / stored["path"]).is_file() and not (mini.root / before["dir"]).exists()
    assert "_retired" not in stored


def test_work_done_before_the_network_goes_is_saved(mini):
    raw = mini.raw_posts / "weekly-update.json"
    post = json.loads(raw.read_text())
    post["body_html"] += '<p><a href="https://docs.google.com/spreadsheets/d/1ZyXwVuTsRqPoNmLkJiHgFeDcBa987654321/edit">sheet</a></p>'
    raw.write_text(json.dumps(post))
    syncer = _syncer(mini, {"drive.usercontent.google.com": _response(404),    # first link: a failed refresh
                            "docs.google.com": NetworkDown("down")}, force=True)
    with pytest.raises(NetworkDown):
        syncer.sync_downloads()
    assert _downloads(mini)[KEY]["refresh_error"] == "file no longer exists"


def test_an_unreadable_new_copy_does_not_replace_a_readable_one(mini):
    first = _zip_bytes({"ATSStrategy7v2.cs": "class V2 {}"})
    headers = {"Content-Type": "application/zip", "Content-Disposition": 'attachment; filename="ATS Strategy 7 v2.zip"'}
    _syncer(mini, {"drive.usercontent.google.com": (200, first, headers)}, force=True).sync_downloads()
    held = _downloads(mini)[KEY]
    assert held["extracted"]
    nothing_to_read = _zip_bytes({"bin/Strategy.dll": "MZ binary"})
    syncer = _syncer(mini, {"drive.usercontent.google.com": (200, nothing_to_read, headers)}, force=True)
    syncer.sync_downloads()
    after = _downloads(mini)[KEY]
    assert after["dir"] == held["dir"] and after["extracted"] == held["extracted"]
    assert "could not be unpacked" in after["refresh_error"]
    assert (mini.root / held["dir"] / "src" / "ATSStrategy7v2.cs").read_text() == "class V2 {}"


def test_an_interrupted_folder_swap_is_put_back(mini):
    entry = _downloads(mini)[KEY]
    home = mini.root / entry["dir"]
    home.rename(home.parent / f".old-{DRIVE_ID}")           # stopped after moving the stored copy aside
    syncer = _syncer(mini, {})
    syncer.sync_downloads()
    assert (mini.root / entry["path"]).is_file() and syncer.client.request_count == 0


def test_a_kept_complete_copy_takes_the_live_comment_counts(mini):
    held = _raw(mini, STRATEGY_7)
    live = _preview_of(held, updated_at="2026-02-01T00:00:00.000Z", comment_count=5, child_comment_count=1)
    syncer = _syncer(mini, {})
    syncer._keep_full_copy(mini.raw_posts / f"{STRATEGY_7}.json", held, live)
    kept = _raw(mini, STRATEGY_7)
    assert kept["comment_count"] == 5 and kept["child_comment_count"] == 1 and kept["body_html"] == held["body_html"]


def test_a_preview_is_upgraded_when_the_whole_post_arrives_unedited(mini):
    held = _raw(mini, STRATEGY_7)
    full_body = held["body_html"]
    held.update({"body_html": "<p>Only the first lines.</p>", "wordcount": 400})
    held["_archive"].update({"unlisted": True, "discovered_via": "link", "entitlement": "preview"})
    _save_raw(mini, held)
    listed_preview = {"updated_at": "2021-03-01T12:00:00.000Z",
                      "_archive": {"entitlement": "preview", "fetched_at": "2026-01-01T00:00:00Z"}}
    assert post_changed(listed_preview, None, None)        # a stored preview is always asked for again
    assert not post_changed({**listed_preview, "_archive": {**listed_preview["_archive"], "entitlement": "full"}},
                            None, None)
    live = {k: v for k, v in held.items() if k != "_archive"}
    live.update({"body_html": full_body, "wordcount": len(full_body.split())})    # same updated_at
    syncer = _syncer(mini, {f"/api/v1/posts/{STRATEGY_7}": _response(200, json.dumps(live).encode())})
    assert syncer._fetch_unlisted(STRATEGY_7, "link", [], syncer._load_missing(), []) is True
    assert _raw(mini, STRATEGY_7)["_archive"]["entitlement"] == "full"


def test_a_name_used_more_than_a_thousand_times_never_overwrites(tmp_path):
    import warnings

    archive = tmp_path / "many.zip"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with zipfile.ZipFile(archive, "w") as zf:
            for n in range(1001):
                zf.writestr("Strategy.cs", f"version {n}")
    skipped: list[str] = []
    names = extract_text_sources(archive, tmp_path / "src", skipped)
    texts = {(tmp_path / "src" / n).read_text() for n in names}
    assert len(names) == len(set(names)) == len(texts) == 1000 and skipped == ["Strategy.cs"]


def test_renamed_addresses_are_followed_to_the_end():
    assert resolve_alias("a", {"a": "b", "b": "c"}) == "c"
    assert resolve_alias("x", {"x": "y", "y": "x"}) in ("x", "y")      # a loop stops
    assert resolve_alias("plain", {}) == "plain"


def test_a_listing_that_is_not_believed_marks_nothing_removed(mini, monkeypatch):
    monkeypatch.setattr(sync_module, "MAX_DELISTED_AT_ONCE", 0)
    syncer = _syncer(mini, {})
    listing = [{"slug": "strategy-descriptions", "updated_at": "2021-01-05T12:00:00.000Z"}]
    syncer.api = FakeAPI(syncer.api.base, listing, {"strategy-descriptions": _raw(mini, "strategy-descriptions")})
    syncer.sync_posts()
    rows = {r["slug"]: r for r in json.loads((mini.manifests / "posts.json").read_text())}
    assert rows[STRATEGY_7]["removed_upstream"] is False and rows["weekly-update"]["removed_upstream"] is False
    assert syncer.report["steps"]["posts"]["listing_trusted"] is False


def test_an_empty_compressed_answer_is_retried(monkeypatch):
    class Raw:
        def __init__(self, body: bytes):
            self.status, self.body = 200, body
            self.headers = Message()
            self.headers["Content-Encoding"] = "gzip"

        def read(self, n=-1):
            out, self.body = self.body, b""
            return out

        def close(self):
            pass

    answers = [Raw(b""), Raw(gzip.compress(b"ok"))]
    client = Client(None, max_retries=2)
    monkeypatch.setattr(Client, "_sleep_backoff", staticmethod(lambda attempt, retry_after: None))
    monkeypatch.setattr(client, "_open_once", lambda url, headers: answers.pop(0))
    assert client.get("https://a.test/x").body == b"ok" and not answers
