"""A miniature archive on disk, so the offline pipeline can be exercised end to end."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from ats.paths import PUBLICATION_URL, Layout

PNG_1X1 = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c626001000000"
    "ffff03000006000557bfabd40000000049454e44ae426082"
)
IMAGE_URL = "https://substack-post-media.s3.amazonaws.com/public/images/11111111-2222-3333-4444-555555555555_10x10.png"
DRIVE_ID = "1AbCdEfGhIjKlMnOpQrStUvWxYz012345"
STRATEGY_SOURCE = """// Strategy 7 for NinjaTrader 8
namespace NinjaTrader.NinjaScript.Strategies
{
    public class ATSStrategy7 : Strategy
    {
        protected override void OnBarUpdate()
        {
            if (CrossAbove(SMA(Close, 14), SMA(Close, 50), 1))
                EnterLong();
            SetStopLoss(CalculationMode.Ticks, 40);
        }
    }
}
"""


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, bytes):
        path.write_bytes(data)
    elif isinstance(data, str):
        path.write_text(data, encoding="utf-8")
    else:
        path.write_text(json.dumps(data, indent=1), encoding="utf-8")


def _post(pid: int, slug: str, title: str, date: str, body: str, **extra) -> dict:
    post = {
        "id": pid, "slug": slug, "title": title, "subtitle": None, "post_date": f"{date}T12:00:00.000Z",
        "updated_at": f"{date}T12:00:00.000Z", "type": "newsletter", "audience": "only_paid", "section_id": None,
        "wordcount": len(body.split()), "comment_count": 0, "reaction_count": 3, "postTags": [],
        "canonical_url": f"{PUBLICATION_URL}/p/{slug}", "publishedBylines": [{"name": "The Author"}],
        "body_html": body, "cover_image": None,
        "_archive": {"fetched_at": "2026-01-01T00:00:00Z", "entitlement": "full", "body_words": len(body.split())},
    }
    post.update(extra)
    return post


@pytest.fixture()
def mini(tmp_path: Path) -> Layout:
    layout = Layout(tmp_path)
    _write(layout.raw_site / "publication.json", {
        "id": 1, "name": "Test Publication", "base_url": PUBLICATION_URL, "author_id": 9, "hero_text": "Strategies.",
        "sections": [{"id": 3539, "name": "Strategy Descriptions", "slug": "strategy-descriptions",
                      "description": "Every strategy."}],
    })
    _write(layout.raw_site / "sitemap.json", {"post_slugs": [], "other_paths": []})

    index_body = (
        f'<p>All strategies:</p><p><a href="{PUBLICATION_URL}/p/automated-trading-strategy-7">Strategy 7</a></p>'
        f'<p><a href="{PUBLICATION_URL}/p/automated-trading-strategy-9-the-ghost">Strategy 9</a></p>'
    )
    strategy_body = (
        "<h2>The idea</h2><p>Strategy 7 buys the opening range breakout on the NQ futures contract using a "
        "14 period moving average crossover and a 40 tick stop loss.</p>"
        f'<div class="captioned-image-container"><figure><a class="image-link" href="{IMAGE_URL}">'
        f'<img src="https://substackcdn.com/image/fetch/w_1456/{IMAGE_URL.replace(":", "%3A").replace("/", "%2F")}" '
        'alt="Backtest summary"></a></figure></div>'
        "<h2>Download</h2>"
        f'<p>Get the code <a href="https://drive.google.com/file/d/{DRIVE_ID}/view?usp=sharing">here</a>.</p>'
        f'<p>It replaces <a href="{PUBLICATION_URL}/p/the-deleted-post">an earlier idea</a> and is tracked in the '
        f'<a href="{PUBLICATION_URL}/p/weekly-update?utm_source=x">weekly update</a>.</p>'
    )
    weekly_body = (
        "<p>Forward test results for the week. Strategy 7 made 1,250 dollars in simulated trading while the "
        "rest of the portfolio was flat. Volatility stayed low and the turtle soup pattern failed twice.</p>"
    )
    ghost_body = "<p>Strategy 9 fades the first hour. It was later withdrawn by the author.</p>"

    _write(layout.raw_posts / "strategy-descriptions.json",
           _post(1, "strategy-descriptions", "Strategy Links", "2021-01-05", index_body, type="page", audience="everyone"))
    _write(layout.raw_posts / "automated-trading-strategy-7.json",
           _post(2, "automated-trading-strategy-7", "Automated Trading Strategy #7", "2021-03-01", strategy_body,
                 section_id=3539, comment_count=2))
    _write(layout.raw_posts / "weekly-update.json",
           _post(3, "weekly-update", "Weekly Update", "2021-03-08", weekly_body, audience="everyone"))
    ghost = _post(4, "automated-trading-strategy-9-the-ghost", "Automated Trading Strategy #9: The Ghost",
                  "2021-04-01", ghost_body, audience="everyone", wordcount=None)
    ghost["_archive"].update({"source": "wayback", "snapshot": {
        "timestamp": "20210501120000",
        "url": f"https://web.archive.org/web/20210501120000/{PUBLICATION_URL}/p/automated-trading-strategy-9-the-ghost"}})
    _write(layout.raw_posts / "automated-trading-strategy-9-the-ghost.json", ghost)

    _write(layout.raw_comments / "automated-trading-strategy-7.json", {
        "post_id": 2, "slug": "automated-trading-strategy-7", "listed_comment_count": 2, "total": 2,
        "fetched_at": "2026-01-01T00:00:00Z",
        "comments": [{"id": 10, "name": "Reader One", "date": "2021-03-02T10:00:00.000Z",
                      "body": "Does this work on the micro contract MNQ as well?", "reaction_count": 1, "is_author": False,
                      "children": [{"id": 11, "name": "The Author", "date": "2021-03-02T11:00:00.000Z",
                                    "body": "Yes, divide the position size by ten.", "reaction_count": 0,
                                    "is_author": True, "children": []}]}],
    })
    _write(layout.manifests / "missing-posts.json", {
        "missing": {"the-deleted-post": {"status": 404, "referenced_from": ["automated-trading-strategy-7"],
                                         "checked_at": "2026-01-01T00:00:00Z"}},
        "aliases": {}, "updated_at": "2026-01-01T00:00:00Z"})

    # manifest rows exactly as the sync step writes them
    from ats.sync import Syncer

    rows = Syncer(layout, None, log=lambda _msg: None).write_posts_manifest(
        {"strategy-descriptions", "automated-trading-strategy-7", "weekly-update"})
    by_slug = {r["slug"]: r for r in rows}

    post_dir = layout.root / by_slug["automated-trading-strategy-7"]["dir"]
    image_name = "11111111-2222-3333-4444-555555555555_10x10.png"
    _write(post_dir / "images" / image_name, PNG_1X1)
    _write(layout.manifests / "images.json", {"images": {IMAGE_URL: {
        "file": image_name, "bytes": len(PNG_1X1), "sha256": hashlib.sha256(PNG_1X1).hexdigest(),
        "content_type": "image/png", "via": "origin", "posts": [post_dir.name]}}})
    _write(layout.data / "ocr" / f"{hashlib.sha256(PNG_1X1).hexdigest()}.txt",
           "Total net profit 48,250 Profit factor 1.87 Max drawdown 6,400")
    _write(layout.manifests / "ocr.json", {"images": {hashlib.sha256(PNG_1X1).hexdigest(): {
        "chars": 61, "words": 10, "numbers": 3, "useful": True}}})

    file_dir = layout.downloads / "gdrive" / f"atsstrategy7__{DRIVE_ID}"
    source = STRATEGY_SOURCE.encode()
    _write(file_dir / "ATSStrategy7.cs", source)
    _write(layout.manifests / "downloads.json", {"downloads": {f"gdrive:{DRIVE_ID}": {
        "status": "ok", "filename": "ATSStrategy7.cs", "path": layout.rel(file_dir / "ATSStrategy7.cs"),
        "dir": layout.rel(file_dir), "bytes": len(source), "sha256": hashlib.sha256(source).hexdigest(),
        "content_type": "text/plain", "fetched_at": "2026-01-01T00:00:00Z", "tracked_in_git": True,
        "kind": "gdrive", "id": DRIVE_ID,
        "source_url": f"https://drive.google.com/file/d/{DRIVE_ID}/view?usp=sharing",
        "linked_from": [{"slug": "automated-trading-strategy-7", "text": "here", "where": "post"}]}}})
    _write(layout.manifests / "media.json", {"media": {}})
    return layout
