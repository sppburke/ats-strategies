"""Sanitisers, URL helpers and the snapshot parser: the parts of the downloader that need no network."""

from __future__ import annotations

import json

from ats.htmlutil import image_key, iter_image_refs, parse_google_ref, soup_of, unwrap_cdn
from ats.rag.chunk import chunk_csv, chunk_lines, chunk_markdown, split_front_matter
from ats.substack import redact_reader_tokens, sanitize_comment, scrub, strip_signed_query
from ats.sync import entitlement, post_from_snapshot, spread

TOKEN = "eyJ1c2VyX2lkIjoxMjM0NTY3LCJzdWIiOiJwb3N0LXJlYWN0aW9uIn0.abcdefghijklmnopqrstuvwxyz0123456789"
ORIGIN = "https://substack-post-media.s3.amazonaws.com/public/images/aaaa_100x50.png"
WRAPPED = "https://substackcdn.com/image/fetch/w_1456,c_limit,f_auto,q_auto:good/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Faaaa_100x50.png"


# --------------------------------------------------------------------------- privacy
def test_reader_tokens_are_redacted_in_html_and_strings():
    html = f'<a href="https://x.substack.com/p/a?utm=1&amp;token={TOKEN}">share</a>'
    assert TOKEN not in redact_reader_tokens(html)
    assert "token=REDACTED" in redact_reader_tokens(html)
    cleaned = scrub({"body_html": html, "nested": [{"url": f"https://x.substack.com/p/a?r=1&token={TOKEN}"}]})
    assert TOKEN not in json.dumps(cleaned)


def test_scrub_drops_reader_state_but_keeps_the_post():
    post = {"id": 1, "title": "T", "is_viewed": True, "read_progress": 0.4, "reaction": True, "inboxItem": {"x": 1},
            "body_html": "<p>kept</p>", "publishedBylines": [{"name": "A", "is_saved": True}]}
    cleaned = scrub(post)
    assert cleaned == {"id": 1, "title": "T", "body_html": "<p>kept</p>", "publishedBylines": [{"name": "A"}]}


def test_signed_urls_lose_their_query():
    signed = "https://substackcdn.com/video/1.mp4?Expires=1&Signature=abc&Key-Pair-Id=K1"
    assert strip_signed_query(signed) == "https://substackcdn.com/video/1.mp4"
    plain = "https://example.com/page?id=7"
    assert strip_signed_query(plain) == plain


def test_comments_keep_text_but_not_account_ids():
    raw = {"id": 5, "user_id": 42, "name": "Reader", "body": "hello", "date": "2024-01-01", "email": "r@example.com",
           "photo_url": "https://x/y.png", "children": [{"id": 6, "user_id": 9, "name": "Author", "body": "hi"}]}
    out = sanitize_comment(raw, author_id=9)
    assert out["body"] == "hello" and out["name"] == "Reader" and not out["is_author"]
    assert out["children"][0]["is_author"]
    assert "user_id" not in json.dumps(out) and "email" not in json.dumps(out) and "photo_url" not in json.dumps(out)


# --------------------------------------------------------------------------- URLs
def test_cdn_wrappers_resolve_to_the_original_image():
    assert unwrap_cdn(WRAPPED) == ORIGIN
    assert image_key(WRAPPED) == ORIGIN == image_key(ORIGIN)
    assert image_key(WRAPPED.replace("substackcdn.com", "cdn.substack.com")) == ORIGIN
    assert image_key(None) == ""


def test_images_are_identified_once_however_they_are_embedded():
    html = (f'<div class="captioned-image-container"><figure><a class="image-link" href="{WRAPPED}">'
            f'<img src="{WRAPPED}" alt="chart"></a></figure></div><p><img src="{ORIGIN}"></p>')
    assert {ref.src for ref in iter_image_refs(soup_of(html))} == {ORIGIN}


def test_google_links_are_recognised_by_kind_and_id():
    drive = parse_google_ref("https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/view?usp=sharing")
    sheet = parse_google_ref("https://docs.google.com/spreadsheets/d/1M4GjvkYZqWpAQLqByYuQYtl-Hb4jUVHI6q3Y3y8AjDk/edit#gid=0")
    assert drive.key == "gdrive:1AbCdEfGhIjKlMnOpQrStUvWxYz012345"
    assert sheet.key == "gsheet:1M4GjvkYZqWpAQLqByYuQYtl-Hb4jUVHI6q3Y3y8AjDk"
    assert parse_google_ref("https://example.com/file/d/abc") is None


# --------------------------------------------------------------------------- entitlement
def test_entitlement_is_judged_from_the_words_that_came_back():
    body = "<p>" + " ".join(["word"] * 300) + "</p>"
    assert entitlement({"audience": "only_paid", "wordcount": 300, "body_html": body}) == "full"
    assert entitlement({"audience": "founding", "wordcount": 1500, "body_html": body}) == "preview"
    assert entitlement({"audience": "everyone", "wordcount": 1500, "body_html": body}) == "full"
    assert entitlement({"audience": "only_paid", "wordcount": 900, "body_html": ""}) == "preview"
    assert entitlement({"audience": "everyone", "wordcount": 0, "body_html": ""}) == "empty"


# --------------------------------------------------------------------------- Internet Archive snapshots
def _payload(**post) -> dict:
    return {"post": {"id": 31499918, "slug": "automated-trading-strategy-4", "title": "Automated Trading Strategy #4",
                     "body_html": "<p>The whole post.</p>", **post}, "user": None, "token": "x"}


def test_snapshot_payload_from_an_old_page():
    page = f"<html><script>window._preloads        = {json.dumps(_payload())}</script><body></body></html>"
    assert post_from_snapshot(page)["title"] == "Automated Trading Strategy #4"


def test_snapshot_payload_from_a_json_parse_page():
    inner = json.dumps(_payload(body_html='<p>He said "go" </p>'))
    page = f"<script>window._preloads = JSON.parse({json.dumps(inner)})</script>"
    assert post_from_snapshot(page)["body_html"] == '<p>He said "go" </p>'


def test_snapshot_payload_from_a_current_page():
    page = f'<script type="application/json" id="preloads-json">{json.dumps(_payload())}</script>'
    assert post_from_snapshot(page)["id"] == 31499918


def test_pages_without_a_post_are_rejected():
    assert post_from_snapshot("<html><body>Not found</body></html>") is None
    assert post_from_snapshot('<script>window._preloads = {"pub": {"id": 1}}</script>') is None
    assert post_from_snapshot("<script>window._preloads = {not json}</script>") is None


def test_spread_keeps_both_ends():
    stamps = [str(n) for n in range(20)]
    picked = spread(stamps, 6)
    assert len(picked) == 6 and picked[0] == "0" and picked[-1] == "19" and picked == sorted(picked, key=int)
    assert spread(["a", "b"], 6) == ["a", "b"]


# --------------------------------------------------------------------------- chunking
def test_front_matter_is_separated_and_line_numbers_survive():
    raw = "---\ntitle: Hello\ntags:\n- a\n---\n\n# Hello\n\nBody text.\n"
    meta, body, offset = split_front_matter(raw)
    assert meta == {"title": "Hello", "tags": ["a"]}
    assert body.lstrip().startswith("# Hello")
    assert raw.splitlines()[offset + body.splitlines().index("# Hello")] == "# Hello"


def test_markdown_chunks_cite_the_lines_they_came_from():
    paragraphs = [f"Paragraph {n} " + "lorem ipsum dolor sit amet " * 12 for n in range(30)]
    body = "# Title\n\n## First\n\n" + "\n\n".join(paragraphs[:15]) + "\n\n## Second\n\n" + "\n\n".join(paragraphs[15:]) + "\n"
    lines = body.splitlines()
    chunks = chunk_markdown(body)
    assert len(chunks) > 3
    assert [c.ord for c in chunks] == list(range(len(chunks)))
    for chunk in chunks:
        assert 1 <= chunk.start_line <= chunk.end_line <= len(lines)
        assert len(chunk.text) <= 1900 + 2
        window = " ".join(" ".join(lines[chunk.start_line - 1:chunk.end_line]).split())
        assert " ".join(chunk.text.split()) in window     # the text is exactly what the cited lines hold
    # a passage cut for length hands its last words to the next one as context, outside text and range
    carried = [(a, b) for a, b in zip(chunks, chunks[1:]) if b.lead]
    assert carried and all(a.text.endswith(b.lead.lstrip("…")) and not b.text.startswith(b.lead) for a, b in carried)
    assert any("First" in c.heading for c in chunks) and any("Second" in c.heading for c in chunks)
    assert "Paragraph 29" in chunks[-1].text and chunks[-1].end_line >= len(lines) - 1


def test_code_chunks_never_point_past_the_end_of_the_file():
    text = "\n".join(f"line {n}" for n in range(1, 201)) + "\n"
    chunks = chunk_lines(text, lines_per_chunk=90, overlap=8)
    assert chunks[0].start_line == 1 and chunks[-1].end_line == 200
    for a, b in zip(chunks, chunks[1:]):
        assert b.start_line == a.end_line - 8 + 1          # windows overlap by eight lines
    assert chunk_lines("only line\n")[0].end_line == 1


def test_csv_chunks_repeat_the_header_and_report_what_was_left_out():
    rows = ["date,strategy,net"] + [f"2024-01-{d:02d},Strategy 7,{d * 10}" for d in range(1, 29)] * 60
    chunks, left_out = chunk_csv("\n".join(rows), rows_per_chunk=40, max_chunks=5)
    assert len(chunks) == 5 and all(c.text.startswith("date,strategy,net\n") for c in chunks)
    assert left_out == len(rows) - 1 - 5 * 40
    # the first part really does start at the header; later parts cite their own rows only
    assert (chunks[0].start_line, chunks[0].end_line) == (1, 41)
    assert (chunks[1].start_line, chunks[1].end_line) == (42, 81)
