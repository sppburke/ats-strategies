"""Build the strategy catalog: which posts describe which strategy, and which files go with it.

Everything here is derived mechanically, with no model in the loop, from what is in the archive:

1. the publisher's own index post ("Strategy Links …", slug ``strategy-descriptions``), whose link
   labels name the strategies each post releases;
2. post titles ("Automated Trading Strategy #63", "Strategies 77c and 83c");
3. the download manifest (file names such as ``Strategy 66a.zip``, link labels, archive members);
4. ``data/manual/strategy-files.json``: links a post states in words ("Strategy3v2 = Strategy 00"),
   edited by hand, each with the line that states it;
5. the saved forward test (``data/raw/forwardtest/``): every deployment of every strategy number.

Each download is also labelled by what it holds (open source, or a protected build that needs the
reader's license key), from text only: its file name, the posts that link it, its source files.

Outputs:

  strategies/README.md            the index table
  strategies/strategy-<n>.md      one page per strategy number (variants such as 83c live on 83's page)
  strategies/license-keys.md      the downloads that need a license key, and why each is marked
  downloads/README.md             every downloaded file, its label, and where it was linked
  forwardtest/                    the forward test as Markdown and CSV (``forwardtest.render_forwardtest``)
  data/manifests/strategies.json  the same mapping for programs (renderer, retrieval index, MCP server)
"""

from __future__ import annotations

import csv
import os
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from .htmlutil import soup_of, visible_word_count  # noqa: F401  (visible_word_count re-exported for callers)
from .paths import PUBLICATION_HOST, Layout
from .mdutil import front_matter, md_path
from .strategy_ids import base_id, find_strategy_ids, normalize_id, sort_ids, sort_key
from .sync import read_json, resolve_alias, write_json
from .forwardtest import load_forwardtest, money, render_forwardtest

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


# ---- what kind of code a download holds, from text alone ---------------------------------------
NO_CODE = "none"
CODE_SHORT = {"open": "open source", "licensed": "needs license key",
              "licensed-source": "source; asks for license key", "compiled": "compiled; key not stated"}
CODE_LONG = {"open": "open source",
             "licensed": "protected build (compiled, no source): needs your license key",
             "licensed-source": "source code that asks for your license key",
             "compiled": "compiled build (no source); its posts don't say whether it needs a key"}
_REAL_CODE = re.compile(r"\bOn(?:StateChange|BarUpdate|Render|MarketData|MarketDepth|ExecutionUpdate|OrderUpdate)\s*\(")
_ASKS_FOR_KEY = re.compile(r"license\s*key", re.I)
_LICENSE_IN_NAME = re.compile(r"(?<![a-z])lic", re.I)          # "_LIC", "-LICN", "Q4LICStrategies"; not "Public"
_LICENSE_IN_POST = re.compile(r"licen[cs]e key|license field|licen[cs]e-gated|need a key|"
                              r"licensed (?:build|version|strateg|add-on)|protected add-on", re.I)
_KEY_SENTENCE = re.compile(r"[^.\n]*license key in each strategy[^.\n]*\.(?:\s*One key covers[^.\n]*\.)?", re.I)


def file_code_kind(entry: dict, root: Path, post_mentions_key) -> tuple[str, list[str]]:
    """What a download holds, judged from text only: its file name, the posts that link it and the
    source files unpacked from it. The compiled files themselves are never opened.

    'open' (NinjaScript source), 'licensed' (compiled, no source, and the name, a linking post or the
    source says it is licensed), 'licensed-source' (source that asks for a license key), 'compiled'
    (compiled, no source, nothing says either way) or '' (no NinjaScript at all: sheets, PDFs).
    Also returns what the label rests on."""
    name = entry.get("filename") or ""
    members = [m.get("name", "") for m in entry.get("zip_members") or []]
    has_dll = name.lower().endswith(".dll") or any(m.lower().endswith(".dll") for m in members)
    texts: list[str] = []
    folder = root / (entry.get("dir") or "")
    for rel in entry.get("extracted") or []:
        source = folder / rel
        if rel.lower().endswith(".cs") and source.is_file():
            texts.append(source.read_text(encoding="utf-8", errors="replace"))
    if name.lower().endswith(".cs") and entry.get("path") and (root / entry["path"]).is_file():
        texts.append((root / entry["path"]).read_text(encoding="utf-8", errors="replace"))
    real = any(_REAL_CODE.search(t) for t in texts)
    asks = any(_ASKS_FOR_KEY.search(t) for t in texts)
    named = bool(_LICENSE_IN_NAME.search(name))
    posted = any(post_mentions_key(link.get("slug")) for link in entry.get("linked_from") or [])
    reasons = [why for why, hit in (("file name", named), ("a post that links it", posted), ("its source", asks)) if hit]
    if has_dll and not real:
        return ("licensed" if reasons else "compiled"), reasons
    if real:
        if asks or named:
            return "licensed-source", [why for why in reasons if why != "a post that links it"]
        return "open", []
    return "", []


def code_summary(kinds) -> str:
    """What a strategy's files add up to: 'open source', 'needs license key', 'open source + needs license key'…"""
    present = {k for k in kinds if k}
    parts = []
    if "open" in present:
        parts.append("open source")
    if present & {"licensed", "licensed-source"}:
        parts.append("needs license key")
    if "compiled" in present:
        parts.append("compiled build")
    return " + ".join(parts) or NO_CODE


def load_manual(layout: Layout) -> dict:
    """data/manual/strategy-files.json: files and posts that belong to a strategy although nothing in
    their names says so. Edited by hand; each entry says where the archive states the link."""
    data = read_json(layout.data / "manual" / "strategy-files.json", {}) or {}
    return {"files": list(data.get("files") or []), "posts": list(data.get("posts") or [])}


def _roster_base(row: dict) -> str | None:
    """An ATS family from a roster, keeping Strategy 0 distinct from Strategy 00."""
    if row.get("series") != "ATS":
        return None
    sid = base_id(normalize_id(str(row.get("ats_id") or "")))
    return sid if re.fullmatch(r"\d{1,4}|x", sid) else None


def historical_forwardtest(layout: Layout) -> dict[str, dict[str, str]]:
    """Latest dated roster evidence for each family; never counts it as a current deployment."""
    found: dict[str, dict[str, str]] = {}
    for path in sorted((layout.raw_forwardtest / "history").glob("*-book.csv")):
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:-[0-9a-f]+)?-book\.csv", path.name):
            continue
        with path.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if sid := _roster_base(row):
                    found[sid] = {"date": path.name[:10], "path": layout.rel(path)}
    return found


def _pct(value) -> str:
    return "" if value is None else f"{value:g} %"


def _num(value) -> str:
    if value is None:
        return ""
    return f"{value:g}" if isinstance(value, float) else str(value)



def build_catalog(layout: Layout) -> dict:
    posts = {row["slug"]: row for row in read_json(layout.manifests / "posts.json", []) or []}
    downloads: dict[str, dict] = (read_json(layout.manifests / "downloads.json", {}) or {}).get("downloads", {})
    post_ids, entries = post_strategy_map(layout)
    post_ids = {slug: ids for slug, ids in post_ids.items() if slug in posts}

    # ---- links stated in the archive but not derivable from names (data/manual/strategy-files.json)
    manual = load_manual(layout)
    manual_posts: dict[str, dict[str, str]] = defaultdict(dict)     # base -> {post slug: where it is stated}
    for item in manual["posts"]:
        sid, slug = str(item.get("strategy") or ""), item.get("post")
        if sid and slug in posts:
            post_ids[slug] = sort_ids(set(post_ids.get(slug, [])) | {sid})
            manual_posts[base_id(sid)][slug] = item.get("why") or ""
    manual_files: dict[str, dict[str, str]] = defaultdict(dict)     # base -> {download key: where it is stated}
    for item in manual["files"]:
        sid, key = str(item.get("strategy") or ""), item.get("download")
        if sid and key in downloads and downloads[key].get("status") == "ok":
            manual_files[base_id(sid)][key] = item.get("why") or ""

    # ---- the saved forward test (atsforwardtest.com): every deployment of every strategy number
    forward = load_forwardtest(layout)
    ft_rows: dict[str, list[dict]] = defaultdict(list)
    for row in forward["book"]:
        if row["ats_id"]:
            ft_rows[row["ats_id"]].append(row)
    ft_pages: dict[str, list[dict]] = defaultdict(list)
    for row in forward["pages"].values():
        if row.get("ats_id"):
            ft_pages[row["ats_id"]].append(row)
    retired: dict[str, list[dict]] = defaultdict(list)
    for row in forward.get("retired", []):
        if sid := _roster_base(row):
            retired[sid].append(row)
    historical = historical_forwardtest(layout)
    saved = (forward.get("book_fetched_at") or forward.get("updated_at") or "")[:10]

    known_ids = sort_ids({i for ids in post_ids.values() for i in ids} | set(manual_files)
                         | set(ft_rows) | set(ft_pages) | set(retired) | set(historical))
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

    # ---- files per base strategy, and what kind of code each file is
    files_by_base: dict[str, list[str]] = defaultdict(list)
    for key, entry in sorted(downloads.items()):
        if entry.get("status") != "ok":
            entry.pop("code", None)
            entry.pop("code_reasons", None)
            continue
        named = file_strategy_ids(entry, known_bases)
        linked_slugs = [link.get("slug") for link in entry.get("linked_from") or []]
        targets = set(named)
        if not named:
            for slug in linked_slugs:
                targets.update(base_id(i) for i in post_ids.get(slug, []))
        targets.update(base for base, keys in manual_files.items() if key in keys)
        entry["strategies"] = sort_ids(targets)
        for base in targets:
            files_by_base[base].append(key)

    mentions_key: dict[str, bool] = {}

    def post_mentions_key(slug: str | None) -> bool:
        if slug not in mentions_key:
            row = posts.get(slug or "")
            path = layout.root / row["dir"] / "index.md" if row else None
            mentions_key[slug] = bool(path and path.is_file()
                                      and _LICENSE_IN_POST.search(path.read_text(encoding="utf-8")))
        return mentions_key[slug]

    for entry in downloads.values():
        if entry.get("status") == "ok":
            entry["code"], entry["code_reasons"] = file_code_kind(entry, layout.root, post_mentions_key)
    write_json(layout.manifests / "downloads.json",
               {**(read_json(layout.manifests / "downloads.json", {}) or {}), "downloads": downloads})

    out_dir = layout.strategies
    out_dir.mkdir(parents=True, exist_ok=True)
    forward_dir = layout.forwardtest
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

    def file_lines(key: str, start: Path, why: str | None = None) -> list[str]:
        entry = downloads[key]
        target = layout.root / entry["path"]
        line = f"- [{entry['filename']}]({md_path(os.path.relpath(target, start))}) — {human_size(entry.get('bytes'))}"
        linked = [posts[l["slug"]]["title"].strip() for l in entry.get("linked_from") or [] if l.get("slug") in posts]
        if linked:
            line += f"; linked in “{linked[0]}”" + (f" and {len(set(linked)) - 1} more" if len(set(linked)) > 1 else "")
        if entry.get("code"):
            line += f" — **{CODE_LONG[entry['code']]}**"
        lines = [line]
        if why:
            lines.append(f"  - belongs to this strategy, as stated in {why}")
        folder = layout.root / entry["dir"]
        for rel in (entry.get("extracted") or [])[:40]:
            source = folder / rel
            if source.suffix.lower() in _SOURCE_EXTS and source.is_file():
                lines.append(f"  - source: [{rel}]({md_path(os.path.relpath(source, start))})")
        return lines

    def forward_page(slug: str, start: Path) -> str:
        row = forward["pages"].get(slug or "")
        if not row:
            return ""
        return f"[page]({md_path(os.path.relpath(forward_dir / row['page'], start))})"

    for base in bases:
        ids = sort_ids(i for i in known_ids if base_id(i) == base)
        slugs = sorted(primary.get(base, []), key=lambda s: (posts[s]["post_date"] or "", s))
        deployments = ft_rows.get(base, [])
        in_table = {r["page_slug"] for r in deployments if r["page_slug"]}
        page_only = [p for p in ft_pages.get(base, []) if p["slug"] not in in_table]
        retired_rows = retired.get(base, [])
        history = historical.get(base)
        if not slugs and not deployments and not page_only and not retired_rows and not history and base not in manual_files:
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
        first_slug = next((s for s in slugs if s in indexed), slugs[0]) if slugs else None
        first = posts[first_slug] if first_slug else None
        title = f"Strategy {base}" + (f" (variants: {', '.join(variants)})" if variants else "")
        file_keys = sorted(dict.fromkeys(files_by_base.get(base, [])),
                           key=lambda k: (downloads[k].get("filename") or "").lower())
        kinds = [downloads[k].get("code") or "" for k in file_keys]
        code = code_summary(kinds)
        mention_slugs = sorted(set(mentions.get(base, [])), key=lambda s: (posts[s]["post_date"] or "", s), reverse=True)

        body = [f"# {title}", ""]
        listed = labels.get(base, [])
        if listed:
            names = "; ".join(dict.fromkeys(e["label"] + (f" {e['note']}" if e.get("note") else "") for e in listed))
            body += [f"Listed in the publisher's [Strategy Links]({md_path(os.path.relpath(layout.root / posts[INDEX_POST_SLUG]['dir'] / 'index.md', out_dir))}) index as: {names}.", ""]
        elif manual_posts.get(base):
            body += ["Not listed in the publisher's Strategy Links index. The post about it is linked by hand in "
                     "`data/manual/strategy-files.json`, as stated in "
                     + "; ".join(why for why in manual_posts[base].values() if why) + ".", ""]
        elif slugs:
            body += ["Not listed in the publisher's Strategy Links index; identified from post titles.", ""]
        elif not deployments and not page_only and (retired_rows or history):
            body += ["This strategy appears in the historical forward-test records.", ""]
        else:
            body += ["No archived post introduces this strategy. It has a page here because it runs in the author's "
                     f"forward test ([atsforwardtest.com]({md_path(os.path.relpath(forward_dir / 'README.md', out_dir))})).", ""]
        body += [f"**Code in this archive:** {code}"
                 + ("; see [files that need your license key](license-keys.md)." if "needs license key" in code else "."), ""]
        if slugs:
            body += ["## Posts about this strategy", ""]
            for slug in slugs:
                row = posts[slug]
                sids = ", ".join(i for i in post_ids.get(slug, []) if base_id(i) == base)
                body.append(f"- {row['post_date'][:10]} — {post_link(slug, out_dir)} ({access(row)}; ids: {sids})")
                blurb = _first_sentence(row.get("subtitle"))
                if blurb:
                    body.append(f"  - {blurb}")
            body.append("")
        body += ["## Files", ""]
        if file_keys:
            for key in file_keys:
                body += file_lines(key, out_dir, manual_files.get(base, {}).get(key))
        elif slugs:
            body.append("No downloadable file was linked for this strategy in the archived posts "
                        "(early strategies are described as rules and screenshots inside the post).")
        else:
            body.append("No file for this strategy is in the archive: no archived post or comment links one.")
        forward_info = None
        if deployments or page_only:
            nets = [r["net"] for r in deployments + page_only if r.get("net") is not None]
            forward_info = {"deployments": len(deployments), "best_net": max(nets) if nets else None,
                            "pages": sorted({r["page_slug"] for r in deployments if r["page_slug"]}
                                            | {p["slug"] for p in page_only})}
            body += ["", "## Forward test (atsforwardtest.com)", "",
                     f"Every deployment of this number in the author's simulated forward test on live market data, as "
                     f"saved on {saved} ([all strategies]({md_path(os.path.relpath(forward_dir / 'README.md', out_dir))})). "
                     "Simulated, before costs; the stage says how much evidence there is, not how good it is.", "",
                     "| Deployment | Instrument | Stage | Days | Trades | Win | Profit factor | Net | Worst stretch | Page |",
                     "|---|---|---|---:|---:|---:|---:|---:|---:|---|"]
            for r in deployments:
                body.append(f"| {_cell(r['name'])} | {_cell(r['instrument'])} | {r['stage']} | {_num(r['days_running'])} | "
                            f"{_num(r['closed_trades'])} | {_pct(r['win_rate_pct'])} | {_num(r['profit_factor'])} | "
                            f"{money(r['net'])} | {money(r['worst_stretch'])} | {forward_page(r['page_slug'], out_dir)} |")
            for p in page_only:
                gone = " (no longer on the site)" if p.get("removed_upstream") else ""
                body.append(f"| {_cell(p['name'])}{gone} | {_cell(p['instrument'])} | {p['stage']} | "
                            f"{_num(p['days_running'])} | {_num(p['closed_trades'])} | {_pct(p['win_rate_pct'])} | "
                            f"{_num(p['profit_factor'])} | {money(p['net'])} | {money(p['worst_stretch'])} | "
                            f"{forward_page(p['slug'], out_dir)} |")
        if retired_rows:
            retired_link = md_path(os.path.relpath(forward_dir / "members.md", out_dir)) + "#tested-and-retired"
            body += ["", "## Tested and retired", "",
                     f"The author listed these deployments in the [Tested and Retired roster]({retired_link}) "
                     f"saved on {saved}.", "",
                     "| Deployment | Instrument | Removed | Reason |", "|---|---|---|---|"]
            for row in retired_rows:
                body.append(f"| {_cell(row.get('name'))} | {_cell(row.get('instrument'))} | "
                            f"{_cell(row.get('removed'))} | {_cell(row.get('reason'))} |")
        if history and not deployments and not page_only:
            history_link = md_path(os.path.relpath(layout.root / history["path"], out_dir))
            body += ["", "## Historical forward-test presence", "",
                     f"The [roster saved on {history['date']}]({history_link}) lists this family's "
                     "deployments and simulated results."]
        if mention_slugs:
            body += ["", f"## Also mentioned in ({len(mention_slugs)} other post{'s' if len(mention_slugs) != 1 else ''})", ""]
            for slug in mention_slugs[:MAX_MENTIONS_LISTED]:
                body.append(f"- {posts[slug]['post_date'][:10]} — {post_link(slug, out_dir)}")
            if len(mention_slugs) > MAX_MENTIONS_LISTED:
                body.append(f"- … and {len(mention_slugs) - MAX_MENTIONS_LISTED} earlier posts "
                            f"(search the index with `ats search --strategy {base} …`).")
        meta = {"title": title, "kind": "catalog", "strategies": ids if ids else [base], "strategy": base,
                "date": first["post_date"][:10] if first else None, "section": "Strategy catalog",
                "code": code, "posts": [posts[s]["dir"] + "/index.md" for s in slugs],
                "files": [downloads[k]["path"] for k in file_keys]}
        page.write_text(front_matter(meta) + "\n" + "\n".join(body) + "\n", encoding="utf-8")
        summary[base] = {"ids": ids, "page": rel_page, "first_post": first_slug, "posts": slugs,
                         "files": [downloads[k]["path"] for k in file_keys], "mentions": len(mention_slugs),
                         "code": code, "has_code": any(kinds), "forwardtest": forward_info,
                         "retired": retired_rows, "historical_forwardtest": history}

    for stale in out_dir.glob("strategy-*.md"):
        if stale.name not in wanted_pages:
            stale.unlink()

    ok = {k: v for k, v in downloads.items() if v.get("status") == "ok"}
    failed = {k: v for k, v in downloads.items() if v.get("status") != "ok"}
    in_forward = [b for b, v in summary.items() if v["forwardtest"]]
    needs_key = [b for b, v in summary.items() if "needs license key" in v["code"]]

    # ---- strategies/README.md
    if INDEX_POST_SLUG in posts:
        index_link = md_path(os.path.relpath(layout.root / posts[INDEX_POST_SLUG]['dir'] / 'index.md', out_dir))
        lines = ["# ATS strategy catalog", "",
                 "Every numbered strategy in the archived posts and in the author's forward test: the post that "
                 "introduced it, the files that came with it and what kind of code they are, and how it is doing in "
                 f"the forward test. Built mechanically by `ats catalog` from the publisher's own [Strategy Links]({index_link}) "
                 "index, post titles, the download manifest, `data/manual/strategy-files.json` and the saved forward "
                 "test — see `src/ats/catalog.py` for the rules.", "",
                 f"{len(summary)} strategy numbers ({sum(1 for v in summary.values() if v['posts'])} introduced in "
                 f"archived posts, {sum(1 for v in summary.values() if not v['posts'])} known only from the forward "
                 f"test) · {sum(len(v['ids']) for v in summary.values())} ids including variants · "
                 f"{sum(1 for v in summary.values() if v['files'])} with downloadable files · "
                 f"{sum(1 for v in summary.values() if v['has_code'])} with NinjaScript code · {len(needs_key)} with a "
                 "build that needs your license key ([which files](license-keys.md)).", ""]
        if in_forward:
            lines += [f"In the forward test: {len(in_forward)} strategy numbers, "
                      f"{sum(1 for b in in_forward if summary[b]['has_code'])} of them with code in this archive "
                      f"([the forward test]({md_path(os.path.relpath(forward_dir / 'README.md', out_dir))}), saved {saved}).", ""]
        lines += ["**Code**: *open source* = NinjaScript source files, nothing to unlock; *needs license key* = a "
                  "protected build (compiled, no source) that runs with your key; *compiled build* = compiled, and its "
                  "posts don't say whether it needs a key; *none* = no NinjaScript file in this archive. "
                  "**Forward test**: deployments · best simulated net result.", "",
                  "| # | Variants | Introduced | Post | Access | Files | Code | Forward test | Other mentions |",
                  "|---|---|---|---|---|---:|---|---|---:|"]
    else:
        lines = ["# ATS strategy catalog", ""]
    for base in sorted(summary, key=sort_key):
        info = summary[base]
        row = posts[info["first_post"]] if info["first_post"] else None
        variants = ", ".join(i for i in info["ids"] if i != base)
        more = f" (+{len(info['posts']) - 1})" if len(info["posts"]) > 1 else ""
        ft = info["forwardtest"]
        ft_cell = (f"{ft['deployments']} · best {money(ft['best_net'])}" if ft and ft["deployments"]
                   else ("page only" if ft else ""))
        if not ft:
            if info["retired"]:
                ft_cell = "retired"
            elif info["historical_forwardtest"]:
                ft_cell = f"historical {info['historical_forwardtest']['date']}"
        lines.append(f"| [{base}](strategy-{base}.md) | {variants} | {row['post_date'][:10] if row else ''} | "
                     f"{post_link(info['first_post'], out_dir) + more if row else 'forward test only'} | "
                     f"{access(row) if row else ''} | {len(info['files']) or ''} | "
                     f"{info['code'] if info['has_code'] else 'none'} | {ft_cell} | {info['mentions'] or ''} |")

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
            count = sum(1 for d in ok.values() if any(l.get("slug") == entry["slug"] for l in d.get("linked_from") or []))
            lines.append(f"| {_cell(entry['label'])} | {post_link(entry['slug'], out_dir)} | {row['post_date'][:10]} | {count or ''} |")
    lines += ["", "See also [all downloaded files](../downloads/README.md) and "
                  "[the files that need your license key](license-keys.md)."]
    (out_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- strategies/license-keys.md
    def strategy_cell(entry: dict) -> str:
        return ", ".join(f"[{b}](strategy-{b}.md)" if b in summary else b for b in entry.get("strategies") or []) or "—"

    def linked_cell(entry: dict, start: Path) -> str:
        found = list(dict.fromkeys(l["slug"] for l in entry.get("linked_from") or [] if l.get("slug") in posts))
        return (post_link(found[0], start) + (f" and {len(found) - 1} more" if len(found) > 1 else "")) if found else ""

    key_quote = None
    for slug, row in sorted(posts.items(), key=lambda kv: (kv[1].get("post_date") or "", kv[0]), reverse=True):
        path = layout.root / row["dir"] / "index.md"
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            found = _KEY_SENTENCE.search(re.sub(r"(\*\*|__|</?mark>)", "", line))
            if found:
                key_quote = (found.group(0).strip(), slug, number)
                break
        if key_quote:
            break
    by_kind: dict[str, list[str]] = defaultdict(list)
    for key, entry in sorted(ok.items(), key=lambda kv: (kv[1].get("filename") or "").lower()):
        by_kind[entry.get("code") or ""].append(key)
    lk = ["# Files that need your license key", "",
          "Built by `ats catalog` from the archive's own text. A download is marked as needing your key when it ships "
          "compiled (a NinjaScript add-on with a .dll and no source code) and its file name, a post that links it or "
          "its source says it is licensed. The compiled files themselves are never opened, so a compiled build whose "
          "posts say nothing either way is listed on its own below.", ""]
    if key_quote:
        lk += [f"> “{key_quote[0]}” — {post_link(key_quote[1], out_dir)}, line {key_quote[2]}", ""]
    lk += ["Each one is a NinjaTrader 8 add-on: import it in NinjaTrader (Control Center → Tools → Import → "
           "NinjaScript Add-On), then enter your key where the strategy asks for it. Keep the key itself out of this "
           "repository.", ""]
    for kind, heading, intro in (
            ("licensed", "Protected builds that need your key", ""),
            ("licensed-source", "Source code that asks for a license key", ""),
            ("compiled", "Compiled builds whose posts don't say",
             "If NinjaTrader shows a License field for one of these after import, it needs your key.")):
        keys = by_kind.get(kind, [])
        if not keys:
            continue
        lk += [f"## {heading} ({len(keys)})", ""] + ([intro, ""] if intro else [])
        lk += ["| File | Strategies | Linked in | Marked because |", "|---|---|---|---|"]
        for key in keys:
            entry = downloads[key]
            target = md_path(os.path.relpath(layout.root / entry["path"], out_dir))
            lk.append(f"| [{_cell(entry['filename'])}]({target}) | {strategy_cell(entry)} | {linked_cell(entry, out_dir)} | "
                      f"{'; '.join(entry.get('code_reasons') or []) or 'compiled, no source'} |")
        lk.append("")
    lk += ["## Everything else", "",
           f"{len(by_kind.get('open', []))} downloads are open source: NinjaScript source code with nothing to unlock. "
           f"The other {len(by_kind.get('', []))} downloaded files hold no NinjaScript code (spreadsheets, PDFs, images, "
           "text). Every file, with its label: [downloads/README.md](../downloads/README.md).", ""]
    (out_dir / "license-keys.md").write_text("\n".join(lk), encoding="utf-8")

    # ---- downloads/README.md
    dl = ["# Downloaded files", "",
          f"{len(ok)} files linked from posts and comments (Google Drive files, Sheets, Slides and Docs), "
          f"{human_size(sum(v.get('bytes') or 0 for v in ok.values()))} in total. Each sits in its own folder "
          "`downloads/<kind>/<name>__<google id>/` next to what was unpacked from it: `src/` holds the text files "
          "from archives (NinjaScript `.cs`, XML), `sheets/` holds one CSV per spreadsheet tab, `.txt` is the text of a PDF. "
          "*Code* says whether a file is open source or needs your license key "
          "([how that is decided](../strategies/license-keys.md)).", "",
          "| File | Size | Strategies | Code | Linked in | Contents |", "|---|---:|---|---|---|---|"]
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
                  f"{CODE_SHORT.get(entry.get('code') or '', '')} | "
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
        "forwardtest": {"saved": saved, "numbers": sort_ids(set(ft_rows) | set(ft_pages))},
    })
    forward_summary = render_forwardtest(
        layout, catalog={b: {"page": v["page"], "code": v["code"], "has_code": v["has_code"]} for b, v in summary.items()},
        data=forward)
    return {"strategy_numbers": len(summary), "ids_including_variants": len(known_ids),
            "with_files": sum(1 for v in summary.values() if v["files"]),
            "with_code": sum(1 for v in summary.values() if v["has_code"]),
            "needs_license_key": len(needs_key),
            "other_index_entries": len({(e['label'], e['slug']) for e in other}),
            "files_ok": len(ok), "files_failed": len(failed),
            "files_by_code": {CODE_SHORT.get(k, "no NinjaScript"): len(v) for k, v in sorted(by_kind.items())},
            "forwardtest": forward_summary}
