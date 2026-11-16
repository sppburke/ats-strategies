"""The renderer on small pieces of post HTML: cases that once came out wrong."""

from __future__ import annotations

import html
import json

from ats.htmlutil import soup_of
from ats.paths import PUBLICATION_URL, Layout
from ats.render import Ctx, PostState, normalise, tidy_markdown, to_markdown

IMAGES = "https://substack-post-media.s3.amazonaws.com/public/images"


def markdown(body: str, tmp_path) -> str:
    ctx = Ctx(layout=Layout(tmp_path), posts={}, sections={}, images={}, downloads={}, media={})
    soup = soup_of(body)
    normalise(soup, ctx, PostState(post_dir=tmp_path), {})
    return tidy_markdown(to_markdown(soup))


def data_attrs(value: dict) -> str:
    return html.escape(json.dumps(value), quote=True)


def test_an_inline_element_holding_only_a_space_still_separates_words(tmp_path):
    assert markdown("<p>the<strong> </strong>holy grail</p>", tmp_path) == "the holy grail\n"
    assert markdown("<p>one<em><strong> </strong></em>two and<span> </span>three</p>", tmp_path) == "one two and three\n"
    # elements with text are left alone
    assert markdown("<p>keep <strong>bold</strong> text</p>", tmp_path) == "keep **bold** text\n"
    # an empty wrapper inside does not hide the space; an image does keep its element
    assert markdown("<p>the<strong><span></span> </strong>word</p>", tmp_path) == "the word\n"
    assert "![chart]" in markdown(f'<p>a<span><img src="{IMAGES}/c_1x1.png" alt="chart"> </span>b</p>', tmp_path)


def test_gallery_images_take_the_gallery_alt_text_and_the_caption_keeps_its_star(tmp_path):
    gallery = {"gallery": {"alt": "Equity curves", "caption": "* Assumes no commission",
                           "images": [{"src": f"{IMAGES}/a_1x1.png"}, {"src": f"{IMAGES}/b_1x1.png", "alt": "own alt"}]}}
    out = markdown(f'<div class="image-gallery-embed" data-attrs="{data_attrs(gallery)}"></div>', tmp_path)
    assert out.split("\n\n") == [
        f"![Equity curves]({IMAGES}/a_1x1.png)",
        f"![own alt]({IMAGES}/b_1x1.png)",
        "*\\* Assumes no commission*\n",
    ]


def test_a_caption_that_starts_with_a_star_is_not_broken_emphasis(tmp_path):
    body = (f'<div class="captioned-image-container"><figure><a class="image-link" href="{IMAGES}/c_1x1.png">'
            f'<img src="{IMAGES}/c_1x1.png" alt="Chart"></a><figcaption class="image-caption">* Assumes no commission '
            'and <a href="https://example.com/x">a link</a></figcaption></figure></div>')
    assert markdown(body, tmp_path) == (
        f"![Chart]({IMAGES}/c_1x1.png)\n\n*\\* Assumes no commission and [a link](https://example.com/x)*\n")


def test_a_chat_embed_becomes_a_link_card(tmp_path):
    chat = {"url": "https://open.substack.com/pub/automatedtradingstrategies/chat?utm_source=chat_embed"}
    body = f'<p>Before</p><div class="community-chat" data-attrs="{data_attrs(chat)}"><div>Join the chat</div></div><p>After</p>'
    assert markdown(body, tmp_path) == (
        f"Before\n\n> **[Subscriber chat on Substack]({PUBLICATION_URL}/chat)** — live chat, not part of this archive\n\nAfter\n")
    # without an address there is nothing to point at
    assert markdown('<p>Before</p><div class="community-chat" data-attrs="{}"><div>Join</div></div><p>After</p>',
                    tmp_path) == "Before\n\nAfter\n"


# --------------------------------------------------------------------------- notices on a post page
def _rendered(layout, slug: str, name: str = "index.md") -> str:
    rows = json.loads((layout.manifests / "posts.json").read_text())
    return (layout.root / next(r["dir"] for r in rows if r["slug"] == slug) / name).read_text()


def _edit_archive(layout, slug: str, **fields) -> None:
    path = layout.raw_posts / f"{slug}.json"
    post = json.loads(path.read_text())
    post["_archive"].update(fields)
    path.write_text(json.dumps(post))


def test_each_way_of_finding_an_unlisted_post_is_named(mini):
    from ats.render import render_all
    from ats.sync import Syncer

    expected = {"link": "following a link from another post", "pattern": "slug patterns",
                "wayback": "Internet Archive's list of the publication's addresses",
                "delisted": "has since been taken out of the archive"}
    for via, phrase in expected.items():
        _edit_archive(mini, "weekly-update", unlisted=True, discovered_via=via)
        Syncer(mini, None, log=lambda _m: None).write_posts_manifest()
        render_all(mini)
        text = _rendered(mini, "weekly-update")
        assert "**Unlisted post.**" in text and phrase in text, via


def test_posts_deleted_or_restricted_after_archiving_say_so(mini):
    from ats.render import render_all
    from ats.sync import Syncer

    _edit_archive(mini, "weekly-update", unlisted=True, discovered_via="link", gone_since="2026-10-01")
    _edit_archive(mini, "automated-trading-strategy-7",
                  restricted={"since": "2026-09-01", "checked_at": "2026-10-01T00:00:00Z", "audience": "founding"})
    thread = mini.raw_comments / "automated-trading-strategy-7.json"
    data = json.loads(thread.read_text())
    data["removed_upstream_since"] = "2026-10-02"
    thread.write_text(json.dumps(data))
    Syncer(mini, None, log=lambda _m: None).write_posts_manifest()
    stats = render_all(mini)
    gone = _rendered(mini, "weekly-update")
    assert "**Deleted from the site.** Since 2026-10-01" in gone and "deleted_since: '2026-10-01'" in gone
    restricted = _rendered(mini, "automated-trading-strategy-7")
    assert "**Access changed.** Since 2026-09-01" in restricted and "founding members only" in restricted
    comments = _rendered(mini, "automated-trading-strategy-7", "comments.md")
    assert "**No longer on the site.** Since 2026-10-02" in comments and "Does this work on the micro" in comments
    assert stats["posts_deleted_after_archiving"] == 1 and stats["posts_preview_only_upstream"] == 1
    index = (mini.content / "newsletter" / "README.md").read_text()
    assert "deleted from the site since archiving" in index
