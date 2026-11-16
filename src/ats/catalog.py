"""Build the strategy catalog: which posts describe which strategy, and which files go with it.

Everything here is derived mechanically, with no model in the loop, from three things in the archive:

1. the publisher's own index post ("Strategy Links …", slug ``strategy-descriptions``), whose link
   labels name the strategies each post releases;
2. post titles ("Automated Trading Strategy #63", "Strategies 77c and 83c");
3. the download manifest (file names such as ``Strategy 66a.zip``, link labels, archive members).

Outputs:

  strategies/README.md            the index table
  strategies/strategy-<n>.md      one page per strategy number (variants such as 83c live on 83's page)
  downloads/README.md             every downloaded file and where it was linked
  data/manifests/strategies.json  the same mapping for programs (renderer, retrieval index, MCP server)
"""

from __future__ import annotations

import os
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from .htmlutil import soup_of, visible_word_count  # noqa: F401  (visible_word_count re-exported for callers)
from .paths import PUBLICATION_HOST, Layout
from .mdutil import front_matter, md_path
from .strategy_ids import base_id, find_strategy_ids, sort_ids, sort_key
from .sync import read_json, resolve_alias, write_json

INDEX_POST_SLUG = "strategy-descriptions"
MAX_MENTIONS_LISTED = 40
# "Strategy63e.cs", "ATS_Strategy108.zip", "Strategy_6_NT8.zip". NinjaTrader's AI Generate names its
# output AutoStrategy<N> and the posts call theirs AIStrategy<N>: different numbering, not ATS ids.
_FILE_ID = re.compile(r"(?P<other>auto|ai[\s_-]?)?(?P<word>strateg(?:y|ies))[\s_#-]*(?P<num>\d{1,4})(?!\d)", re.I)
_FILE_ID_LIST = re.compile(r"strategies[\s_#-]*((?:\d{1,4}\s*[,&]\s*)+\d{1,4})", re.I)
# What stands before "Strategy" in the names of the other series: "AutoStrategies 8,9", "AI_Strategies8,9",
# "AI Generate Strategy #2", "AI AG Strategy 8", "AG Strategies 8-16". ("ATS_Strategy108" is the main series.)
_OTHER_SERIES_BEFORE = re.compile(
    r"(?:^|[^A-Za-z])(?:(?i:auto)|(?i:ai)(?:[\s_-]*(?i:generated?|gen|ag))?|(?-i:AG))[\s_#-]*$")
_SOURCE_EXTS = (".cs", ".py", ".pine", ".mq4", ".mq5", ".el", ".afl")


def human_size(n: int | None) -> str:
    if not n:
        return ""
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return ""


def _slug_from_href(href: str) -> str | None:
    href = (href or "").strip()
    if href.startswith("/"):
        href = f"https://{PUBLICATION_HOST}{href}"
    parts = urlsplit(href)
    if parts.netloc.lower() not in (PUBLICATION_HOST, "open.substack.com"):
        return None
    m = re.search(r"/p/([^/?#]+)", parts.path)
    return m.group(1) if m else None


def index_post_entries(layout: Layout) -> list[dict]:
    """(label, slug) pairs from the 'Strategy Links' section of the publisher's index post."""
    post = read_json(layout.raw_posts / f"{INDEX_POST_SLUG}.json")
    if not post:
        return []
    soup = soup_of(post.get("body_html") or "")
    entries: list[dict] = []
    for anchor in soup.find_all("a", href=True):
        slug = _slug_from_href(anchor["href"])
        label = re.sub(r"\s+", " ", anchor.get_text(" ", strip=True))
        if not slug or slug == INDEX_POST_SLUG or not label or label.lower().startswith("http"):
            continue
        # The note that follows the link in the same paragraph ("(unlocked)", "(Includes 5 APMs)").
        note = ""
        parent = anchor.find_parent(["p", "li"])
        if parent is not None:
            tail = re.sub(r"\s+", " ", parent.get_text(" ", strip=True))
            if tail.startswith(label) and len(parent.find_all("a", href=True)) == 1:
                note = tail[len(label):].strip()
        entries.append({"label": label, "slug": slug, "note": note})
    return entries


def post_strategy_map(layout: Layout) -> tuple[dict[str, list[str]], list[dict]]:
    """slug -> strategy ids the post is *about*; plus the index-post entries with their ids resolved.

    A post listed in the publisher's index takes its ids from the index label (authoritative: the
    label for "Scalping Strategies 501: Strategy 89" is simply "Strategy #89"). Titles are used for
    posts the index does not list, and for index labels that carry no number.
    """
    titles: dict[str, str] = {}
    for path in sorted(layout.raw_posts.glob("*.json")):
        post = read_json(path)
        titles[post["slug"]] = post.get("title") or ""
    # The index can still link a post by an address it had before it was renamed.
    aliases = (read_json(layout.manifests / "missing-posts.json", {}) or {}).get("aliases") or {}
    entries = index_post_entries(layout)
    for entry in entries:
        entry["slug"] = resolve_alias(entry["slug"], aliases)
    entries = [e for e in entries if e["slug"] in titles]
    mapping: dict[str, list[str]] = defaultdict(list)
    indexed: set[str] = set()
    for entry in entries:
        ids = find_strategy_ids(entry["label"], allow_x=True)
        looks_like_strategy = entry["label"].lower().startswith("automated trading strateg")
        if not ids and looks_like_strategy:
            ids = find_strategy_ids(titles[entry["slug"]], allow_x=True)
        entry["ids"] = sort_ids(ids)
        if ids:
            indexed.add(entry["slug"])
            for sid in ids:
                if sid not in mapping[entry["slug"]]:
                    mapping[entry["slug"]].append(sid)
    for slug, title in titles.items():
        if slug in indexed or slug == INDEX_POST_SLUG:
            continue
        ids = find_strategy_ids(title, allow_x=True)
        if ids:
            mapping[slug] = list(ids)
    return {slug: sort_ids(ids) for slug, ids in mapping.items()}, entries


def _other_series(text: str, start: int) -> bool:
    """Does the word "Strategy" at ``start`` belong to the AI Generate or AutoStrategy numbering?"""
    return _OTHER_SERIES_BEFORE.search(text, 0, start) is not None


def file_strategy_ids(entry: dict, known_bases: set[str]) -> list[str]:
    """Strategy numbers named by a download's file name, link labels or archive members."""
    texts = [entry.get("filename") or ""]
    texts += [link.get("text") or "" for link in entry.get("linked_from") or []]
    texts += [m.get("name", "") for m in (entry.get("zip_members") or [])[:400]]
    found: list[str] = []
    for text in texts:
        for m in _FILE_ID_LIST.finditer(text):
            if _other_series(text, m.start()):
                continue
            for number in re.findall(r"\d{1,4}", m.group(1)):
                found.append(str(int(number)) if set(number) != {"0"} else number)
        for m in _FILE_ID.finditer(text):
            if m.group("other") or _other_series(text, m.start("word")):
                continue
            number = m.group("num")
            found.append(str(int(number)) if set(number) != {"0"} else number)
    return [b for b in sort_ids(found) if b in known_bases]


def _first_sentence(text: str | None, limit: int = 220) -> str:
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    return cut.rsplit(" ", 1)[0] + "…"


def _cell(text: str | None) -> str:
    return (text or "").replace("|", "\\|").replace("\n", " ").strip()


def build_catalog(layout: Layout) -> dict:
    posts = {row["slug"]: row for row in read_json(layout.manifests / "posts.json", []) or []}
    downloads: dict[str, dict] = (read_json(layout.manifests / "downloads.json", {}) or {}).get("downloads", {})
    post_ids, entries = post_strategy_map(layout)
    post_ids = {slug: ids for slug, ids in post_ids.items() if slug in posts}

    known_ids = sort_ids(i for ids in post_ids.values() for i in ids)
    bases = sort_ids({base_id(i) for i in known_ids})
    known_bases = set(bases)

    # ---- posts per base strategy
    labels: dict[str, list[dict]] = defaultdict(list)
    for entry in entries:
        for sid in entry.get("ids") or []:
            labels[base_id(sid)].append(entry)
    primary: dict[str, list[str]] = defaultdict(list)
    for slug, ids in post_ids.items():
        for sid in ids:
            if slug not in primary[base_id(sid)]:
                primary[base_id(sid)].append(slug)

    # ---- body mentions (other posts that talk about a strategy)
    mentions: dict[str, list[str]] = defaultdict(list)
    for path in sorted(layout.raw_posts.glob("*.json")):
        post = read_json(path)
        slug = post["slug"]
        if slug not in posts or slug == INDEX_POST_SLUG:
            continue
        text = soup_of(post.get("body_html") or "").get_text(" ")
        seen = {base_id(i) for i in find_strategy_ids(text, strict_case=True)} & known_bases
        for base in seen:
            if slug not in primary.get(base, []):
                mentions[base].append(slug)

    # ---- files per base strategy
    files_by_base: dict[str, list[str]] = defaultdict(list)
    for key, entry in sorted(downloads.items()):
        if entry.get("status") != "ok":
            continue
        named = file_strategy_ids(entry, known_bases)
        linked_slugs = [link.get("slug") for link in entry.get("linked_from") or []]
        targets = set(named)
        if not named:
            for slug in linked_slugs:
                targets.update(base_id(i) for i in post_ids.get(slug, []))
        entry["strategies"] = sort_ids(targets)
        for base in targets:
            files_by_base[base].append(key)
    write_json(layout.manifests / "downloads.json",
               {**(read_json(layout.manifests / "downloads.json", {}) or {}), "downloads": downloads})

    out_dir = layout.strategies
    out_dir.mkdir(parents=True, exist_ok=True)
    wanted_pages: set[str] = set()
    pages: dict[str, str] = {}
    summary: dict[str, dict] = {}

    def post_link(slug: str, start: Path) -> str:
        row = posts[slug]
        return f"[{_cell(row['title'])}]({md_path(os.path.relpath(layout.root / row['dir'] / 'index.md', start))})"

    def access(row: dict) -> str:
        label = {"everyone": "free", "only_paid": "paid", "founding": "founding only", "only_free": "free subscribers",
                 "only_subscribers": "subscribers"}.get(row.get("audience"), row.get("audience") or "")
        label += " (preview only)" if row.get("entitlement") == "preview" else ""
        if row.get("source") == "wayback":
            label += " · deleted upstream, Internet Archive copy"
        elif not row.get("listed", True):
            label += " · unlisted"
        return label

    def file_lines(key: str, start: Path) -> list[str]:
        entry = downloads[key]
        target = layout.root / entry["path"]
        line = f"- [{entry['filename']}]({md_path(os.path.relpath(target, start))}) — {human_size(entry.get('bytes'))}"
        linked = [posts[l["slug"]]["title"] for l in entry.get("linked_from") or [] if l.get("slug") in posts]
        if linked:
            line += f"; linked in “{linked[0]}”" + (f" and {len(set(linked)) - 1} more" if len(set(linked)) > 1 else "")
        lines = [line]
        folder = layout.root / entry["dir"]
        for rel in (entry.get("extracted") or [])[:40]:
            source = folder / rel
            if source.suffix.lower() in _SOURCE_EXTS and source.is_file():
                lines.append(f"  - source: [{rel}]({md_path(os.path.relpath(source, start))})")
        return lines

    for base in bases:
        ids = sort_ids(i for i in known_ids if base_id(i) == base)
        slugs = sorted(primary.get(base, []), key=lambda s: (posts[s]["post_date"] or "", s))
        if not slugs:
            continue
        name = f"strategy-{base}.md"
        page = out_dir / name
        wanted_pages.add(name)
        rel_page = layout.rel(page)
        for sid in ids + [base]:
            pages[sid] = rel_page
        variants = [i for i in ids if i != base]
        # "Introduced" is the post the publisher's index points at when there is one: the earliest
        # post about a strategy can be an announcement ("Strategy 50 Postponed").
        indexed = {e["slug"] for e in labels.get(base, [])}
        first_slug = next((s for s in slugs if s in indexed), slugs[0])
        first = posts[first_slug]
        title = f"Strategy {base}" + (f" (variants: {', '.join(variants)})" if variants else "")
        file_keys = sorted(dict.fromkeys(files_by_base.get(base, [])),
                           key=lambda k: (downloads[k].get("filename") or "").lower())
        mention_slugs = sorted(set(mentions.get(base, [])), key=lambda s: (posts[s]["post_date"] or "", s), reverse=True)

        body = [f"# {title}", ""]
        listed = labels.get(base, [])
        if listed:
            names = "; ".join(dict.fromkeys(e["label"] + (f" {e['note']}" if e.get("note") else "") for e in listed))
            body += [f"Listed in the publisher's [Strategy Links]({md_path(os.path.relpath(layout.root / posts[INDEX_POST_SLUG]['dir'] / 'index.md', out_dir))}) index as: {names}.", ""]
        else:
            body += ["Not listed in the publisher's Strategy Links index; identified from post titles.", ""]
        body += ["## Posts about this strategy", ""]
        for slug in slugs:
            row = posts[slug]
            sids = ", ".join(i for i in post_ids.get(slug, []) if base_id(i) == base)
            body.append(f"- {row['post_date'][:10]} — {post_link(slug, out_dir)} ({access(row)}; ids: {sids})")
            blurb = _first_sentence(row.get("subtitle"))
            if blurb:
                body.append(f"  - {blurb}")
        body += ["", "## Files", ""]
        if file_keys:
            for key in file_keys:
                body += file_lines(key, out_dir)
        else:
            body.append("No downloadable file was linked for this strategy in the archived posts "
                        "(early strategies are described as rules and screenshots inside the post).")
        if mention_slugs:
            body += ["", f"## Also mentioned in ({len(mention_slugs)} other posts)", ""]
            for slug in mention_slugs[:MAX_MENTIONS_LISTED]:
                body.append(f"- {posts[slug]['post_date'][:10]} — {post_link(slug, out_dir)}")
            if len(mention_slugs) > MAX_MENTIONS_LISTED:
                body.append(f"- … and {len(mention_slugs) - MAX_MENTIONS_LISTED} earlier posts "
                            f"(search the index with `ats search --strategy {base} …`).")
        meta = {"title": title, "kind": "catalog", "strategies": ids if ids else [base], "strategy": base,
                "date": first["post_date"][:10], "section": "Strategy catalog",
                "posts": [posts[s]["dir"] + "/index.md" for s in slugs],
                "files": [downloads[k]["path"] for k in file_keys]}
        page.write_text(front_matter(meta) + "\n" + "\n".join(body) + "\n", encoding="utf-8")
        summary[base] = {"ids": ids, "page": rel_page, "first_post": first_slug, "posts": slugs,
                         "files": [downloads[k]["path"] for k in file_keys], "mentions": len(mention_slugs)}

    for stale in out_dir.glob("strategy-*.md"):
        if stale.name not in wanted_pages:
            stale.unlink()

    # ---- strategies/README.md
    lines = ["# ATS strategy catalog", "",
             "Every numbered strategy in the archive, with the post that introduced it and the files that came "
             "with it. Built mechanically by `ats catalog` from the publisher's own "
             f"[Strategy Links]({md_path(os.path.relpath(layout.root / posts[INDEX_POST_SLUG]['dir'] / 'index.md', out_dir))}) "
             "index, post titles and the download manifest — see `src/ats/catalog.py` for the rules.", "",
             f"{len(summary)} strategy numbers · {sum(len(v['ids']) for v in summary.values())} ids including variants · "
             f"{sum(1 for v in summary.values() if v['files'])} with downloadable files.", "",
             "| # | Variants | Introduced | Post | Access | Files | Other mentions |",
             "|---|---|---|---|---|---:|---:|"] if INDEX_POST_SLUG in posts else ["# ATS strategy catalog", ""]
    for base in sorted(summary, key=sort_key):
        info = summary[base]
        row = posts[info["first_post"]]
        variants = ", ".join(i for i in info["ids"] if i != base)
        more = f" (+{len(info['posts']) - 1})" if len(info["posts"]) > 1 else ""
        lines.append(f"| [{base}](strategy-{base}.md) | {variants} | {row['post_date'][:10]} | "
                     f"{post_link(info['first_post'], out_dir)}{more} | {access(row)} | {len(info['files']) or ''} | "
                     f"{info['mentions'] or ''} |")

    other = [e for e in entries if not e.get("ids")]
    if other:
        lines += ["", "## Indicators, portfolio managers and other releases", "",
                  "Entries in the publisher's index that are not numbered strategies.", "",
                  "| Listed as | Post | Date | Files |", "|---|---|---|---:|"]
        seen_pairs: set[tuple[str, str]] = set()
        for entry in other:
            if (entry["label"], entry["slug"]) in seen_pairs:
                continue
            seen_pairs.add((entry["label"], entry["slug"]))
            row = posts[entry["slug"]]
            count = sum(1 for d in downloads.values() if d.get("status") == "ok"
                        and any(l.get("slug") == entry["slug"] for l in d.get("linked_from") or []))
            lines.append(f"| {_cell(entry['label'])} | {post_link(entry['slug'], out_dir)} | {row['post_date'][:10]} | {count or ''} |")
    lines += ["", "See also [all downloaded files](../downloads/README.md)."]
    (out_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- downloads/README.md
    ok = {k: v for k, v in downloads.items() if v.get("status") == "ok"}
    failed = {k: v for k, v in downloads.items() if v.get("status") != "ok"}
    dl = ["# Downloaded files", "",
          f"{len(ok)} files linked from posts and comments (Google Drive files, Sheets, Slides and Docs), "
          f"{human_size(sum(v.get('bytes') or 0 for v in ok.values()))} in total. Each sits in its own folder "
          "`downloads/<kind>/<name>__<google id>/` next to what was unpacked from it: `src/` holds the text files "
          "from archives (NinjaScript `.cs`, XML), `sheets/` holds one CSV per spreadsheet tab, `.txt` is the text of a PDF.", "",
          "| File | Size | Strategies | Linked in | Contents |", "|---|---:|---|---|---|"]
    downloads_dir = layout.downloads
    for key, entry in sorted(ok.items(), key=lambda kv: (kv[1].get("filename") or "").lower()):
        target = layout.root / entry["path"]
        linked = []
        for link in entry.get("linked_from") or []:
            row = posts.get(link.get("slug"))
            if row:
                item = post_link(link["slug"], downloads_dir) + (" (comment)" if link.get("where") == "comment" else "")
                if item not in linked:
                    linked.append(item)
        extracted = entry.get("extracted") or []
        contents = f"{len(extracted)} text file{'s' if len(extracted) != 1 else ''} extracted" if extracted else ""
        if entry.get("zip_members"):
            contents = f"{len(entry['zip_members'])} files in archive" + (f", {len(extracted)} extracted" if extracted else "")
        dl.append(f"| [{_cell(entry['filename'])}]({md_path(os.path.relpath(target, downloads_dir))}) | "
                  f"{human_size(entry.get('bytes'))} | {', '.join(entry.get('strategies') or [])} | "
                  f"{'<br>'.join(linked[:4])}{' …' if len(linked) > 4 else ''} | {contents} |")
    if failed:
        dl += ["", "## Not downloaded", "",
               "Links that could not be fetched (private, deleted, or not a file). The original URL is kept so you can try in a browser.", "",
               "| Link | Reason | Linked in |", "|---|---|---|"]
        for key, entry in sorted(failed.items()):
            linked = [post_link(l["slug"], downloads_dir) for l in entry.get("linked_from") or [] if l.get("slug") in posts]
            dl.append(f"| <{entry.get('url')}> | {_cell(entry.get('reason') or entry.get('status'))} | {'<br>'.join(dict.fromkeys(linked))} |")
    downloads_dir.mkdir(parents=True, exist_ok=True)
    (downloads_dir / "README.md").write_text("\n".join(dl) + "\n", encoding="utf-8")

    write_json(layout.manifests / "strategies.json", {
        "known_ids": known_ids, "posts": post_ids, "pages": pages, "strategies": summary,
        "index_entries": entries,
    })
    return {"strategy_numbers": len(summary), "ids_including_variants": len(known_ids),
            "with_files": sum(1 for v in summary.values() if v["files"]),
            "other_index_entries": len({(e['label'], e['slug']) for e in other}),
            "files_ok": len(ok), "files_failed": len(failed)}
