"""Turn ``data/raw`` into readable Markdown under ``content/`` (offline and repeatable).

Each post becomes ``content/<section>/<date>-<slug>/index.md`` with YAML front matter.
Images point at the local ``images/`` copies, links to other posts become relative links
into this repo, and links to Google Drive/Sheets files point at the local download with
the original URL kept as the link title.
"""

from __future__ import annotations

import os
import re
import shutil
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from bs4 import BeautifulSoup, Tag
from markdownify import MarkdownConverter

from .htmlutil import data_attrs, image_key, parse_google_ref, slugify, soup_of
from .mdutil import front_matter, md_path
from .paths import PUBLICATION_HOST, PUBLICATION_URL, Layout
from .substack import redact_reader_tokens
from .sync import read_json, resolve_alias, safe_filename

PAYWALL_TOKEN = "@@ATS-PAYWALL-BREAK@@"
PAYWALL_COMMENT = "<!-- paywall-break: everything below was behind the subscriber paywall -->"

SECTION_BLURBS = {
    "newsletter": "Posts sent to the main newsletter without a section: strategy releases, portfolio and "
                  "forward-test updates, announcements.",
    "podcast": "Podcast episodes (audio + transcript).",
    "pages": "Standalone site pages (About, license pages).",
}

TRACKING_PARAMS = {"s", "r", "token", "action", "justPublished", "isFreemail", "triedRedirect", "referrer",
                   "publication_id", "post_id", "j", "showWelcome", "showWelcomeOnShare"}

NOISE_BUTTON_TEXT = {
    "subscribe", "subscribe now", "share", "leave a comment", "refer a friend", "give a gift subscription",
    "get the app", "start writing today", "upgrade to paid", "pledge your support", "comment", "message",
    "join the chat", "get started", "donate subscriptions", "start a substack",
}

REMOVE_SELECTORS = (
    "script", "style", "svg", "button", "form", "input", "iframe",
    "div.subscription-widget-wrap", "div.subscription-widget-wrap-editor", "div.subscription-widget",
    "div.image-link-expand", "div.header-anchor-parent", "div.directMessage",
    "div.install-substack-app-embed", "div.captioned-button-wrap",
)


class _Converter(MarkdownConverter):
    def convert_mark(self, el, text, parent_tags):
        return f"<mark>{text}</mark>" if text.strip() else text


def _code_language(el: Tag) -> str:
    text = el.get_text()
    if "namespace NinjaTrader" in text or "protected override void" in text or "using System" in text:
        return "csharp"
    if re.search(r"^\s*(def |import |from \w+ import )", text, re.M):
        return "python"
    return ""


def to_markdown(node) -> str:
    return _Converter(
        heading_style="ATX", bullets="-", strong_em_symbol="*", escape_asterisks=False,
        escape_underscores=False, escape_misc=False, code_language_callback=_code_language,
        keep_inline_images_in=["a", "p", "li", "td", "th", "blockquote", "em", "strong"],
        newline_style="backslash", autolinks=False,
    ).convert_soup(node)


def tidy_markdown(md: str) -> str:
    md = md.replace("\xa0", " ").replace("\u200b", "")
    md = "\n".join(line.rstrip() for line in md.splitlines())
    md = re.sub(r"\n{3,}", "\n\n", md)
    md = md.replace(PAYWALL_TOKEN, PAYWALL_COMMENT)
    return redact_reader_tokens(md).strip() + "\n"


def fmt_duration(seconds) -> str:
    try:
        total = int(float(seconds))
    except (TypeError, ValueError):
        return ""
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


# --------------------------------------------------------------------------- context
@dataclass
class Ctx:
    layout: Layout
    posts: dict[str, dict]
    sections: dict[int, dict]
    images: dict[str, dict]
    downloads: dict[str, dict]
    media: dict[str, dict]
    strategies: dict[str, list[str]] = field(default_factory=dict)
    missing: dict[str, dict] = field(default_factory=dict)   # linked slugs that return 404 upstream
    aliases: dict[str, str] = field(default_factory=dict)    # old slug -> current slug
    stats: Counter = field(default_factory=Counter)
    problems: list[dict] = field(default_factory=list)

    @classmethod
    def load(cls, layout: Layout) -> "Ctx":
        from .catalog import post_strategy_map  # catalog imports nothing from this module

        pub = read_json(layout.raw_site / "publication.json", {}) or {}
        gone = read_json(layout.manifests / "missing-posts.json", {}) or {}
        return cls(
            strategies=post_strategy_map(layout)[0],
            missing=gone.get("missing") or {},
            aliases=gone.get("aliases") or {},
            layout=layout,
            posts={row["slug"]: row for row in read_json(layout.manifests / "posts.json", []) or []},
            sections={s["id"]: s for s in pub.get("sections") or []},
            images=(read_json(layout.manifests / "images.json", {}) or {}).get("images", {}),
            downloads=(read_json(layout.manifests / "downloads.json", {}) or {}).get("downloads", {}),
            media=(read_json(layout.manifests / "media.json", {}) or {}).get("media", {}),
        )

    def section_dir_by_slug(self, section_slug: str) -> str | None:
        for s in self.sections.values():
            if s.get("slug") == section_slug:
                return slugify(s["name"])
        return None

    def rel(self, target: Path, start: Path) -> str:
        return md_path(os.path.relpath(target, start))


@dataclass
class PostState:
    post_dir: Path
    downloads: list[dict] = field(default_factory=list)
    internal_links: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------- link rewriting
def clean_tracking(url: str) -> str:
    parts = urlsplit(url)
    if not parts.query:
        return url
    kept = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
            if k not in TRACKING_PARAMS and not k.startswith("utm_")]
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(kept), ""))


def rewrite_href(href: str, ctx: Ctx, state: PostState) -> tuple[str, str | None]:
    """Return (new href, link title). Title carries the original URL when the link was localised."""
    href = (href or "").strip()
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
        return href, None
    if href.startswith("//"):
        href = "https:" + href
    elif href.startswith("/"):
        href = PUBLICATION_URL + href
    parts = urlsplit(href)
    host = parts.netloc.lower()

    gref = parse_google_ref(href)
    if gref:
        entry = ctx.downloads.get(gref.key)
        if entry and entry.get("status") == "ok" and entry.get("path"):
            target = ctx.layout.root / entry["path"]
            item = {"file": entry["path"], "source": href}
            if item not in state.downloads:
                state.downloads.append(item)
            ctx.stats["links_to_local_downloads"] += 1
            return ctx.rel(target, state.post_dir), f"source: {href}"
        ctx.stats["links_to_remote_google"] += 1
        return href, None

    path = parts.path
    if host == "open.substack.com" and path.startswith(f"/pub/{PUBLICATION_HOST.split('.')[0]}/"):
        host, path = PUBLICATION_HOST, path.split("/", 3)[3] if path.count("/") >= 3 else "/"
        path = "/" + path.lstrip("/")
    if host != PUBLICATION_HOST:
        return href, None

    post_m = m = re.match(r"^/p/([^/]+)(/comments?)?/?$", path)
    if m and resolve_alias(m.group(1), ctx.aliases) in ctx.posts:
        slug = resolve_alias(m.group(1), ctx.aliases)
        target_dir = ctx.layout.root / ctx.posts[slug]["dir"]
        name = "comments.md" if m.group(2) and (ctx.layout.raw_comments / f"{safe_filename(slug)}.json").is_file() else "index.md"
        if slug not in state.internal_links:
            state.internal_links.append(slug)
        ctx.stats["links_to_local_posts"] += 1
        return ctx.rel(target_dir / name, state.post_dir), None
    m = re.match(r"^/s/([^/]+)/?", path)
    if m:
        section_dir = ctx.section_dir_by_slug(m.group(1))
        if section_dir:
            return ctx.rel(ctx.layout.content / section_dir / "README.md", state.post_dir), None
    if path.rstrip("/") == "/about":
        return ctx.rel(ctx.layout.content / "pages" / "about" / "index.md", state.post_dir), None
    if path.rstrip("/") in ("", "/archive"):
        return ctx.rel(ctx.layout.content / "README.md", state.post_dir), None
    if path.rstrip("/") == "/podcast":
        return ctx.rel(ctx.layout.content / "podcast" / "README.md", state.post_dir), None
    if post_m and post_m.group(1) in ctx.missing:
        ctx.stats["links_to_deleted_posts"] += 1
        checked = (ctx.missing[post_m.group(1)].get("checked_at") or "")[:10]
        return (clean_tracking(urlunsplit(("https", PUBLICATION_HOST, path, "", ""))),
                f"not in this archive: the post was deleted from the site (HTTP 404{' on ' + checked if checked else ''})")
    ctx.stats["links_to_site_unresolved"] += 1
    return clean_tracking(urlunsplit((parts.scheme or "https", PUBLICATION_HOST, path, parts.query, ""))), None


# --------------------------------------------------------------------------- HTML normalisation
def _tag(soup: BeautifulSoup, name: str, text: str | None = None, **attrs) -> Tag:
    tag = soup.new_tag(name, **attrs)
    if text:
        tag.string = text
    return tag


_BARE_URL = re.compile(r"https?://[^\s<>\"')\]]+")


def _linkified(soup: BeautifulSoup, name: str, text: str) -> Tag:
    """``text`` in a new tag, with bare addresses turned into links so they are localised like any other."""
    tag = soup.new_tag(name)
    pos = 0
    for m in _BARE_URL.finditer(text):
        url = m.group(0).rstrip(".,;:!?")
        tag.append(text[pos:m.start()])
        tag.append(_tag(soup, "a", url, href=url))
        pos = m.start() + len(url)
    tag.append(text[pos:])
    return tag


def _card(soup: BeautifulSoup, title: str, url: str | None, meta: str = "", body: str = "") -> Tag:
    quote_tag = soup.new_tag("blockquote")
    head = soup.new_tag("p")
    strong = soup.new_tag("strong")
    if url:
        strong.append(_tag(soup, "a", title or url, href=url))
    else:
        strong.string = title or ""
    head.append(strong)
    if meta:
        head.append(f" — {meta}")
    quote_tag.append(head)
    if body:
        quote_tag.append(_linkified(soup, "p", body))
    return quote_tag


def _local_image(soup: BeautifulSoup, src: str, alt: str, title: str, ctx: Ctx, state: PostState) -> Tag:
    entry = ctx.images.get(src) or {}
    if entry.get("file") and (state.post_dir / "images" / entry["file"]).is_file():
        dest = "images/" + md_path(entry["file"])
        ctx.stats["images_local"] += 1
    else:
        dest = src
        ctx.stats["images_remote"] += 1
        ctx.problems.append({"post": state.post_dir.name, "image": src, "problem": "no local copy"})
    alt = re.sub(r"\s+", " ", (alt or "")).strip().replace("[", "(").replace("]", ")")
    img = soup.new_tag("img", src=dest, alt=alt)
    if title:
        img["title"] = re.sub(r"\s+", " ", title).strip()
    return img


def is_noise_button(url: str, text: str) -> bool:
    parts = urlsplit(url or "")
    query = dict(parse_qsl(parts.query))
    if parts.path.rstrip("/").endswith("/subscribe") or query.get("action") == "share":
        return True
    return (text or "").strip().lower() in NOISE_BUTTON_TEXT or (text or "").strip().lower().startswith("share ")


INLINE_WRAPPERS = ("strong", "b", "em", "i", "u", "s", "span", "a", "code", "mark", "sup", "sub")

# How an unlisted post was found (``_archive.discovered_via``), for the notice on its page.
FOUND_VIA = {
    "link": "it was found by following a link from another post",
    "pattern": "it was found by trying the slug patterns the publication uses for strategy posts",
    "wayback": "it was found through the Internet Archive's list of the publication's addresses",
}


def normalise(soup: BeautifulSoup, ctx: Ctx, state: PostState, polls: dict[int, dict]) -> None:
    for selector in REMOVE_SELECTORS:
        if selector == "iframe":
            continue  # handled with the youtube wrapper below
        for node in soup.select(selector):
            node.decompose()

    for node in soup.select("div.paywall-jump"):
        node.replace_with(_tag(soup, "p", PAYWALL_TOKEN))

    # "the<strong> </strong>holy": an inline element that holds nothing but white space still
    # separates two words, and the converter would drop it together with its space.
    # Innermost first, so that <em><strong> </strong></em> collapses to one space as well; empty
    # wrappers inside (<strong><span></span> </strong>) do not change that, an image or a break does.
    for node in reversed(soup.find_all(INLINE_WRAPPERS)):
        if node.parent is None:
            continue
        text = node.get_text()
        if text and not text.strip() and all(d.name in INLINE_WRAPPERS for d in node.find_all(True)):
            node.replace_with(" ")

    # The chat itself is not part of the archive, but the post did point its readers to it.
    for node in soup.select("div.community-chat"):
        url = (data_attrs(node).get("url") or "").split("?", 1)[0]
        if url:
            node.replace_with(_card(soup, "Subscriber chat on Substack", url, "live chat, not part of this archive"))
        else:
            node.decompose()

    # --- embedded cards -------------------------------------------------------------
    for node in soup.select("div.embedded-post-wrap"):
        a = data_attrs(node)
        meta = ", ".join(x for x in (a.get("publication_name"), (a.get("date") or "")[:10]) if x)
        node.replace_with(_card(soup, a.get("title") or "Embedded post", a.get("url"), meta,
                                (a.get("truncated_body_text") or "").strip()))
    for node in soup.select("div.digest-post-embed"):
        a = data_attrs(node)
        meta = ", ".join(x for x in (a.get("publication_name"), (a.get("post_date") or "")[:10]) if x)
        node.replace_with(_card(soup, a.get("title") or "Linked post", a.get("canonical_url"), meta,
                                (a.get("caption") or "").strip()))
    for node in soup.select("div.embedded-publication-wrap"):
        a = data_attrs(node)
        node.replace_with(_card(soup, a.get("name") or "Publication", a.get("base_url"),
                                a.get("author_name") or "", (a.get("hero_text") or "").strip()))
    for node in soup.select("div.comment"):
        a = data_attrs(node)
        comment = a.get("comment") or {}
        if comment.get("body"):
            node.replace_with(_card(soup, f"Note by {comment.get('name') or 'author'}", a.get("url"),
                                    (comment.get("date") or "")[:10], comment["body"].strip()))
    for node in soup.select("div.youtube-wrap"):
        a = data_attrs(node)
        vid = a.get("videoId")
        if vid:
            start = re.match(r"\d+", str(a.get("startTime") or ""))   # seen as 1286, "1286" and "1286s"
            url = f"https://www.youtube.com/watch?v={vid}" + (f"&t={start.group(0)}s" if start else "")
            p = soup.new_tag("p")
            p.append(_tag(soup, "a", f"▶ YouTube video ({vid})", href=url))
            node.replace_with(p)
        else:
            node.decompose()
    for node in soup.select("iframe"):
        src = node.get("src") or ""
        if src:
            p = soup.new_tag("p")
            p.append(_tag(soup, "a", f"Embedded frame: {urlsplit(src).netloc}", href=src))
            node.replace_with(p)
        else:
            node.decompose()
    for node in soup.select("div.poll-embed"):
        poll = polls.get(data_attrs(node).get("id")) or {}
        box = soup.new_tag("blockquote")
        head = soup.new_tag("p")
        head.append(_tag(soup, "strong", "Poll:"))
        head.append(" " + (poll.get("question") or "(poll no longer available)"))
        box.append(head)
        if poll.get("options"):
            ul = soup.new_tag("ul")
            for opt in poll["options"]:
                votes = f" — {opt['votes']} votes" if isinstance(opt.get("votes"), int) else ""
                ul.append(_tag(soup, "li", f"{(opt.get('label') or '').strip()}{votes}"))
            box.append(ul)
        if poll.get("total_votes") is not None:
            box.append(_tag(soup, "p", f"{poll['total_votes']} votes · published {(poll.get('published_at') or '')[:10]}"))
        node.replace_with(box)
    for kind in ("audio", "video"):
        for node in soup.select(f"div.native-{kind}-embed"):
            a = data_attrs(node)
            node.replace_with(_media_block(soup, a.get("mediaUploadId"), kind, a.get("duration"), ctx, state))

    for node in soup.select("div.pullquote, div.callout-block, div.callout"):
        node.name = "blockquote"
        node.attrs = {}

    # --- buttons ---------------------------------------------------------------------
    for node in soup.select("p.button-wrapper"):
        a = data_attrs(node)
        anchor = node.find("a", href=True)
        url = a.get("url") or (anchor["href"] if anchor else "")
        text = (a.get("text") or node.get_text(" ", strip=True) or "").strip()
        if not url or is_noise_button(url, text):
            node.decompose()
            continue
        p = soup.new_tag("p")
        strong = soup.new_tag("strong")
        strong.append(_tag(soup, "a", text or url, href=url))
        p.append(strong)
        node.replace_with(p)

    # --- galleries and images ----------------------------------------------------------
    for node in soup.select("div.image-gallery-embed"):
        gallery = data_attrs(node).get("gallery") or {}
        holder = soup.new_tag("div")
        for item in gallery.get("images") or []:
            if item.get("src"):
                p = soup.new_tag("p")
                p.append(_local_image(soup, image_key(item["src"]), item.get("alt") or gallery.get("alt") or "",
                                      "", ctx, state))
                holder.append(p)
        if gallery.get("caption"):
            cap = soup.new_tag("p")
            cap.append(_tag(soup, "em", gallery["caption"].replace("*", "\\*")))
            holder.append(cap)
        node.replace_with(holder)
        holder.unwrap()

    for node in soup.select("div.captioned-image-container, figure"):
        if node.parent is None:
            continue
        img = node.find("img")
        if img is None:
            continue
        a = data_attrs(img)
        src = image_key(a.get("src") or img.get("src"))
        caption = node.find("figcaption")
        new_img = _local_image(soup, src, a.get("alt") or img.get("alt") or "", a.get("title") or "", ctx, state)
        holder = soup.new_tag("div")
        p = soup.new_tag("p")
        link = a.get("href")
        if link and not re.search(r"\.(png|jpe?g|gif|webp)(\?|$)", link, re.I):
            wrap = soup.new_tag("a", href=link)
            wrap.append(new_img)
            p.append(wrap)
        else:
            p.append(new_img)
        holder.append(p)
        if caption is not None and caption.get_text(strip=True):
            cap = soup.new_tag("p")
            em = soup.new_tag("em")
            for text in caption.find_all(string=True):   # "* Assumes no commission" must stay a literal star
                if "*" in text:
                    text.replace_with(str(text).replace("*", "\\*"))
            for child in list(caption.contents):
                em.append(child.extract())
            cap.append(em)
            holder.append(cap)
        node.replace_with(holder)
        holder.unwrap()

    for img in soup.find_all("img"):
        src = img.get("src") or ""
        if src.startswith("images/"):
            continue
        a = data_attrs(img)
        original = image_key(a.get("src") or src)
        img.replace_with(_local_image(soup, original, a.get("alt") or img.get("alt") or "", a.get("title") or "", ctx, state))

    # --- code blocks: flatten nested <code> so fences come out clean ---------------------
    for pre in soup.find_all("pre"):
        text = pre.get_text()
        pre.clear()
        pre.string = text

    for h1 in soup.find_all("h1"):
        h1.name = "h2"
    for span in soup.find_all("span"):
        span.unwrap()

    # --- links -----------------------------------------------------------------------
    for anchor in soup.find_all("a"):
        href = anchor.get("href")
        if not href or href.strip().lower() in ("true", "false", "null", "undefined"):
            anchor.unwrap()   # no destination (the editor leaves href="true" on some photo credits)
            continue
        new_href, title = rewrite_href(href, ctx, state)
        anchor.attrs = {"href": new_href}
        if title:
            anchor["title"] = title


def _media_block(soup: BeautifulSoup, upload_id: str | None, kind: str, duration, ctx: Ctx, state: PostState) -> Tag:
    p = soup.new_tag("p")
    label = "🎧 Audio" if kind == "audio" else "🎬 Video"
    entry = ctx.media.get(upload_id or "") or {}
    p.append(_tag(soup, "strong", f"{label}:"))
    p.append(" ")
    if entry.get("path"):
        target = ctx.layout.root / entry["path"]
        name = entry.get("original_name") or target.name
        dur = fmt_duration(entry.get("duration") or duration)
        p.append(_tag(soup, "a", f"{name}{f' ({dur})' if dur else ''}", href=ctx.rel(target, state.post_dir)))
        if not entry.get("tracked_in_git", True):
            p.append(" (stored outside git in large-media/)")
    else:
        p.append(f"embedded {kind} {upload_id or ''} (not downloaded)")
        ctx.problems.append({"post": state.post_dir.name, "media": upload_id, "problem": "no local copy"})
    transcript = state.post_dir / "media" / f"{upload_id}.transcript.md"
    if upload_id and (ctx.layout.raw_media / f"{upload_id}.transcript.json").is_file():
        p.append(" · ")
        p.append(_tag(soup, "a", "transcript", href=ctx.rel(transcript, state.post_dir)))
    return p


# --------------------------------------------------------------------------- documents
def render_comment_tree(comments: list[dict]) -> str:
    def one(c: dict, depth: int) -> list[str]:
        prefix = "> " * depth
        head = f"**{(c.get('name') or 'unknown').strip()}**"
        if c.get("is_author"):
            head += " *(author)*"
        head += f" · {(c.get('date') or '')[:10]}"
        if c.get("reaction_count"):
            head += f" · ♥ {c['reaction_count']}"
        if c.get("pinned"):
            head += " · pinned"
        body = (c.get("body") or "").strip() or ("*(deleted)*" if c.get("deleted") else "*(empty)*")
        lines = [head, ""] + body.splitlines()
        out = [(prefix + line).rstrip() for line in lines]
        for child in c.get("children") or []:
            out.append(prefix.rstrip())
            out.extend(one(child, depth + 1))
        return out

    return "\n\n---\n\n".join("\n".join(one(c, 0)) for c in comments)


def render_transcript(segments: list[dict]) -> str:
    names: dict[str, str] = {}
    paragraphs: list[str] = []
    speaker, start, buf = None, 0.0, []

    def flush() -> None:
        if buf:
            label = names.setdefault(speaker or "?", f"Speaker {len(names) + 1}")
            paragraphs.append(f"**{label}** [{fmt_duration(start)}] {' '.join(buf)}")

    for seg in segments:
        if seg.get("speaker") != speaker or sum(len(x) for x in buf) > 900:
            flush()
            speaker, start, buf = seg.get("speaker"), seg.get("start") or 0.0, []
        buf.append(seg["text"].strip())
    flush()
    return "\n\n".join(paragraphs)


def audience_label(audience: str | None) -> str:
    return {"everyone": "free", "only_paid": "paid subscribers", "founding": "founding members only",
            "only_subscribers": "subscribers (free or paid)",
            "only_free": "free subscribers only"}.get(audience or "", audience or "")


def render_post(post: dict, ctx: Ctx) -> None:
    row = ctx.posts[post["slug"]]
    post_dir = ctx.layout.root / row["dir"]
    post_dir.mkdir(parents=True, exist_ok=True)
    state = PostState(post_dir=post_dir)
    arch = post.get("_archive") or {}

    polls: dict[int, dict] = {}
    soup = soup_of(post.get("body_html") or "")
    for node in soup.select("div.poll-embed"):
        pid = data_attrs(node).get("id")
        data = read_json(ctx.layout.raw_polls / f"{pid}.json") if pid is not None else None
        if data:
            polls[pid] = data
    normalise(soup, ctx, state, polls)
    body_md = tidy_markdown(to_markdown(soup.body or soup))

    # media that belongs to the post itself (podcast episode / top video)
    media_lines: list[str] = []
    transcripts_written = 0
    upload_ids = [uid for uid in (post.get("podcast_upload_id"), post.get("video_upload_id")) if uid]
    embedded_ids = [data_attrs(n).get("mediaUploadId")
                    for n in soup_of(post.get("body_html") or "").select("div.native-audio-embed, div.native-video-embed")]
    for uid in upload_ids + [e for e in embedded_ids if e]:
        tjson = read_json(ctx.layout.raw_media / f"{uid}.transcript.json")
        if tjson and tjson.get("segments"):
            meta = read_json(ctx.layout.raw_media / f"{uid}.json", {}) or {}
            tpath = post_dir / "media" / f"{uid}.transcript.md"
            tpath.parent.mkdir(parents=True, exist_ok=True)
            tpath.write_text(
                front_matter({"title": f"Transcript: {meta.get('name') or post.get('title')}", "post": "../index.md",
                              "post_title": post.get("title"), "slug": post["slug"],
                              "date": (post.get("post_date") or "")[:10], "url": post.get("canonical_url"),
                              "media_upload_id": uid,
                              "duration": fmt_duration(meta.get("duration")), "kind": "transcript",
                              "note": "Machine transcript supplied by Substack; speaker labels are automatic."})
                + f"\n# Transcript — {post.get('title')}\n\n" + render_transcript(tjson["segments"]) + "\n",
                encoding="utf-8")
            transcripts_written += 1
    for uid in upload_ids:
        entry = ctx.media.get(uid) or {}
        kind = entry.get("media_type") or ("video" if uid == post.get("video_upload_id") else "audio")
        line = f"**{'🎬 Video' if kind == 'video' else '🎧 Audio'}:** "
        if entry.get("path"):
            dur = fmt_duration(entry.get("duration"))
            line += f"[{entry.get('original_name') or Path(entry['path']).name}{f' ({dur})' if dur else ''}]({ctx.rel(ctx.layout.root / entry['path'], post_dir)})"
            if not entry.get("tracked_in_git", True):
                line += " (stored outside git in large-media/)"
        else:
            line += "not downloaded"
            ctx.problems.append({"post": post_dir.name, "media": uid, "problem": "no local copy"})
        if (post_dir / "media" / f"{uid}.transcript.md").is_file():
            line += f" · [transcript](media/{uid}.transcript.md)"
        media_lines.append(line)

    cover = None
    cover_entry = ctx.images.get(image_key(post.get("cover_image"))) or {}
    if cover_entry.get("file") and (post_dir / "images" / cover_entry["file"]).is_file():
        cover = "images/" + cover_entry["file"]

    thread = read_json(ctx.layout.raw_comments / f"{safe_filename(post['slug'])}.json")
    comment_total = (thread or {}).get("total", 0)
    section = ctx.sections.get(post.get("section_id")) or {}
    section_name = section.get("name") or {"podcast": "Podcast", "page": "Pages"}.get(post.get("type"), "Newsletter")
    bylines = [b.get("name") for b in post.get("publishedBylines") or [] if b.get("name")]

    snapshot = (arch.get("snapshot") or {}) if arch.get("source") == "wayback" else {}
    stamp = snapshot.get("timestamp") or ""
    snapshot_date = f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}" if len(stamp) >= 8 else ""

    meta = {
        "title": post.get("title"),
        "subtitle": post.get("subtitle"),
        "date": (post.get("post_date") or "")[:10],
        "updated": (post.get("updated_at") or "")[:10],
        "url": post.get("canonical_url"),
        "slug": post["slug"],
        "post_id": post["id"],
        "type": post.get("type"),
        "section": section_name,
        "audience": post.get("audience"),
        "entitlement": arch.get("entitlement"),
        "listed": False if arch.get("unlisted") else None,
        "source": "internet-archive" if snapshot else None,
        "deleted_upstream": True if snapshot or arch.get("gone_since") else None,
        "deleted_since": arch.get("gone_since") if not snapshot else None,
        "preview_only_since": (arch.get("restricted") or {}).get("since"),
        "archived_snapshot": snapshot.get("url"),
        "snapshot_date": snapshot_date or None,
        "authors": bylines,
        "tags": [t.get("name").strip() for t in post.get("postTags") or [] if t.get("name")],
        "strategies": ctx.strategies.get(post["slug"], []),
        "wordcount": post.get("wordcount"),
        "comments": comment_total,
        "reactions": post.get("reaction_count"),
        "description": post.get("description"),
        "cover_image": cover,
        "downloads": state.downloads,
    }

    parts = [front_matter(meta), f"\n# {post.get('title') or post['slug']}\n"]
    if post.get("subtitle"):
        parts.append(f"\n*{post['subtitle'].strip()}*\n")
    origin = f"[Saved copy]({snapshot['url']})" if snapshot else f"[Original post]({post.get('canonical_url')})"
    info = [origin, meta["date"], section_name, audience_label(post.get("audience"))]
    parts.append("\n> " + " · ".join(x for x in info if x) + "\n")
    if snapshot:
        parts.append(
            "\n> **Deleted from the site.** This post no longer exists on Substack (its address returns 404). "
            f"The text below is the Internet Archive's saved copy of {snapshot_date}"
            + (", which shows the whole post as it then was.\n" if arch.get("entitlement") == "full" else
               f": the post was for paid subscribers, so only the public preview ({arch.get('body_words')} words"
               + (f" of ~{post.get('wordcount')}" if post.get("wordcount") else "") + ") was saved.\n"))
        ctx.stats["posts_recovered_from_snapshot"] += 1
    if arch.get("gone_since") and not snapshot:
        parts.append(
            f"\n> **Deleted from the site.** Since {arch['gone_since']} this post's address returns 404 on Substack. "
            "The text below is the copy archived while it was still there.\n")
        ctx.stats["posts_deleted_after_archiving"] += 1
    if arch.get("unlisted"):
        if arch.get("discovered_via") == "delisted":
            parts.append(
                "\n> **Unlisted post.** It was in the publication's archive when it was first downloaded and has "
                "since been taken out of the archive, section pages and sitemap.\n")
        else:
            how = FOUND_VIA.get(arch.get("discovered_via") or "", "it was found outside the listings")
            parts.append(f"\n> **Unlisted post.** It is not in the publication's archive, section pages or sitemap; "
                         f"{how}.\n")
        ctx.stats["posts_unlisted"] += 1
    restricted = arch.get("restricted") or {}
    if restricted and arch.get("entitlement") == "full":
        parts.append(
            f"\n> **Access changed.** Since {restricted.get('since')} the site shows the archived subscription only a "
            f"preview of this post ({audience_label(restricted.get('audience')) or 'restricted'}). "
            "The text below is the complete copy archived before that.\n")
        ctx.stats["posts_preview_only_upstream"] += 1
    if arch.get("entitlement") == "preview" and not snapshot:
        parts.append(
            "\n> **⚠ Preview only.** This post is restricted to a tier the archived subscription does not include "
            f"({audience_label(post.get('audience'))}). Only the public preview "
            f"({arch.get('body_words')} of ~{post.get('wordcount')} words) could be archived.\n")
        ctx.stats["posts_preview_only"] += 1
    if media_lines:
        parts.append("\n" + "\n\n".join(media_lines) + "\n")
    parts.append("\n" + body_md)
    if comment_total:
        parts.append(f"\n---\n\n💬 [{comment_total} comment{'s' if comment_total != 1 else ''}](comments.md)\n")
    (post_dir / "index.md").write_text("".join(parts), encoding="utf-8")
    ctx.stats["posts_rendered"] += 1
    ctx.stats["transcripts_rendered"] += transcripts_written

    comments_path = post_dir / "comments.md"
    if thread and thread.get("comments"):
        removed = thread.get("removed_upstream_since")
        note = (f"> **No longer on the site.** Since {removed} Substack shows no comments under this post; "
                "the thread below is the copy archived before that.\n\n") if removed else ""
        comments_path.write_text(
            front_matter({"title": f"Comments on: {post.get('title')}", "post": "index.md",
                          "post_title": post.get("title"), "url": f"{post.get('canonical_url')}/comments",
                          "slug": post["slug"], "date": meta["date"], "section": section_name, "kind": "comments",
                          "strategies": meta["strategies"], "comment_count": comment_total,
                          "removed_upstream_since": removed})
            + f"\n# Comments — {post.get('title')}\n\n" + note + render_comment_tree(thread["comments"]) + "\n",
            encoding="utf-8")
        ctx.stats["comment_threads_rendered"] += 1
        ctx.stats["comments_rendered"] += comment_total
    elif comments_path.exists():
        comments_path.unlink()


def render_about(ctx: Ctx) -> None:
    about = read_json(ctx.layout.raw_site / "about.json")
    if not about:
        return
    out_dir = ctx.layout.content / "pages" / "about"
    out_dir.mkdir(parents=True, exist_ok=True)
    state = PostState(post_dir=out_dir)
    soup = soup_of(about.get("body_html") or "")
    normalise(soup, ctx, state, {})
    parts = [front_matter({"title": about.get("title"), "url": about.get("url"), "type": "page", "section": "Pages",
                           "slug": "about"}),
             f"\n# {about.get('title')}\n\n> [Original page]({about.get('url')})\n\n", tidy_markdown(to_markdown(soup.body or soup))]
    people = [p for p in about.get("people") or [] if p.get("name")]
    if people:
        parts.append("\n## People\n\n")
        for person in people:
            parts.append(f"- **{person['name']}**" + (f" ({person['role']})" if person.get("role") else "")
                         + (f" — {person['bio'].strip()}" if person.get("bio") else "") + "\n")
    (out_dir / "index.md").write_text("".join(parts), encoding="utf-8")
    ctx.stats["pages_rendered"] += 1


# --------------------------------------------------------------------------- indexes
def _table_escape(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\n", " ").strip()


def write_indexes(ctx: Ctx) -> None:
    pub = read_json(ctx.layout.raw_site / "publication.json", {}) or {}
    by_dir: dict[str, list[dict]] = {}
    for row in ctx.posts.values():
        by_dir.setdefault(Path(row["dir"]).parts[1], []).append(row)

    descriptions = {slugify(s["name"]): (s["name"], s.get("description") or "") for s in ctx.sections.values()}
    overview = []
    for name in sorted(by_dir, key=lambda n: (-len(by_dir[n]), n)):
        rows = sorted(by_dir[name], key=lambda r: (r["post_date"] or "", r["slug"]), reverse=True)
        title, blurb = descriptions.get(name, (name.replace("-", " ").title(), SECTION_BLURBS.get(name, "")))
        lines = [f"# {title}\n", ""]
        if blurb:
            lines += [blurb.strip(), ""]
        lines += [f"{len(rows)} posts, {rows[-1]['post_date'][:10]} → {rows[0]['post_date'][:10]}. Newest first.", "",
                  "| Date | Title | Access | Words | 💬 |", "|---|---|---|---:|---:|"]
        section_dir = ctx.layout.content / name
        for r in rows:
            link = md_path(os.path.relpath(ctx.layout.root / r["dir"] / "index.md", section_dir))
            access = {"everyone": "free", "only_paid": "paid", "founding": "founding", "only_subscribers": "subscribers",
                      "only_free": "free subscribers"}.get(r["audience"], r["audience"] or "")
            if r.get("entitlement") == "preview":
                access += " (preview only)"
            if r.get("source") == "wayback":
                access += " · deleted, recovered from the Internet Archive"
            elif r.get("deleted_since"):
                access += " · deleted from the site since archiving"
            elif r.get("removed_upstream"):
                access += " · no longer listed by the site"
            elif not r.get("listed", True):
                access += " · unlisted"
            lines.append(f"| {r['post_date'][:10]} | [{_table_escape(r['title'])}]({link}) | {access} | "
                         f"{r.get('wordcount') or ''} | {r.get('comment_count') or ''} |")
        if name == "pages" and (section_dir / "about" / "index.md").is_file():
            lines.append("| — | [About](about/index.md) | free | | |")
        section_dir.mkdir(parents=True, exist_ok=True)
        (section_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        overview.append((name, title, blurb, len(rows), rows[-1]["post_date"][:10], rows[0]["post_date"][:10]))

    lines = [f"# {pub.get('name') or 'Archive'} — content\n", "",
             (pub.get("hero_text") or "").strip(), "",
             f"Archived from <{pub.get('base_url') or PUBLICATION_URL}>. One folder per post: `index.md` (the post), "
             "`comments.md`, `images/`, `media/`.", "",
             "| Section | Posts | From | To | About |", "|---|---:|---|---|---|"]
    for name, title, blurb, count, first, last in overview:
        lines.append(f"| [{title}]({md_path(name)}/README.md) | {count} | {first} | {last} | {_table_escape(blurb)} |")
    (ctx.layout.content / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- driver
def relocate_moved_posts(ctx: Ctx) -> int:
    """If a post changed section upstream, move its folder instead of leaving a stale copy."""
    moved = 0
    if not ctx.layout.content.is_dir():
        return moved
    wanted = {row["slug"]: ctx.layout.root / row["dir"] for row in ctx.posts.values()}
    by_dirname = {path.name: (slug, path) for slug, path in wanted.items()}
    for section_dir in ctx.layout.content.iterdir():
        if not section_dir.is_dir():
            continue
        for child in section_dir.iterdir():
            hit = by_dirname.get(child.name)
            if child.is_dir() and hit and child.resolve() != hit[1].resolve() and not hit[1].exists():
                hit[1].parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(child), str(hit[1]))
                moved += 1
    return moved


def render_all(layout: Layout, only: str | None = None) -> dict:
    ctx = Ctx.load(layout)
    moved = relocate_moved_posts(ctx)
    for path in sorted(layout.raw_posts.glob("*.json")):
        post = read_json(path)
        if only and post["slug"] != only:
            continue
        if post["slug"] not in ctx.posts:
            continue
        render_post(post, ctx)
    if not only:
        render_about(ctx)
        write_indexes(ctx)
    stats = dict(ctx.stats)
    stats["folders_relocated"] = moved
    stats["problems"] = len(ctx.problems)
    from .sync import write_json  # local import keeps module import order simple

    write_json(layout.manifests / "render-report.json", {"stats": stats, "problems": ctx.problems})
    return stats
