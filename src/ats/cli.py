"""``ats`` command line entry point."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .paths import layout


def _cmd_sync(args: argparse.Namespace) -> int:
    from .http import HttpError, NetworkDown
    from .session import Session, SessionError
    from .substack import NotEntitled
    from .sync import ALL_STEPS, Syncer

    steps = ALL_STEPS if not args.steps else tuple(s.strip() for s in args.steps.split(",") if s.strip())
    unknown = [s for s in steps if s not in ALL_STEPS]
    if unknown:
        print(f"unknown step(s): {unknown}; choose from {', '.join(ALL_STEPS)}", file=sys.stderr)
        return 2
    try:
        session = Session.from_har(args.har)
        syncer = Syncer(layout(), session, force=args.force, limit=args.limit, workers=args.workers,
                        all_comments=args.all_comments, probe_hidden=args.probe_hidden)
        report = syncer.run(steps)
    except (SessionError, NotEntitled) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except (HttpError, NetworkDown) as exc:
        print(f"error: {exc}\nStopped. What was downloaded so far is kept; run the same command again to continue.",
              file=sys.stderr)
        return 1
    print(json.dumps({"steps": report["steps"], "errors": len(report["errors"]),
                      "http_requests": report.get("http_requests")}, indent=1))
    return 0


def _cmd_forwardtest(args: argparse.Namespace) -> int:
    from .forwardtest import ForwardTestSync, session_from_har
    from .http import HttpError, NetworkDown
    from .session import SessionError

    try:
        report = ForwardTestSync(layout(), session_from_har(args.har)).run()
    except SessionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except (HttpError, NetworkDown) as exc:
        print(f"error: {exc}\nStopped. What was downloaded so far is kept; run the same command again to continue.",
              file=sys.stderr)
        return 1
    print(json.dumps({k: v for k, v in report.items() if k != "errors"} | {"errors": len(report["errors"])}, indent=1))
    return 0


def _cmd_render(args: argparse.Namespace) -> int:
    from .render import render_all

    stats = render_all(layout(), only=args.slug)
    print(json.dumps(stats, indent=1))
    return 0


def _cmd_catalog(args: argparse.Namespace) -> int:
    from .catalog import build_catalog

    print(json.dumps(build_catalog(layout()), indent=1))
    return 0


def _cmd_ocr(args: argparse.Namespace) -> int:
    from .ocr import ocr_all

    print(json.dumps(ocr_all(layout(), workers=args.workers, force=args.force), indent=1))
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    from .verify import verify

    result = verify(layout(), har=args.har)
    print(json.dumps(result, indent=1))
    return 0 if result["ok"] else 1


def _cmd_build(args: argparse.Namespace) -> int:
    """Every offline step, in the order they depend on each other."""
    from .catalog import build_catalog
    from .ocr import ocr_all
    from .rag.build import build_index
    from .render import render_all
    from .verify import verify

    root = layout()
    summary: dict = {}
    if not args.no_ocr:
        print("== ocr", flush=True)
        summary["ocr"] = ocr_all(root, workers=args.workers)
        if summary["ocr"].get("error"):
            print(f"  skipped: {summary['ocr']['error']}", flush=True)
    print("== render", flush=True)
    summary["render"] = render_all(root)
    print("== catalog", flush=True)
    summary["catalog"] = build_catalog(root)
    print("== index", flush=True)
    summary["index"] = build_index(root, embed=not args.no_embed)
    print("== verify", flush=True)
    report = verify(root, har=args.har)
    summary["verify"] = {"ok": report["ok"], "problems": report["problems"],
                         "secret_findings": len(report["secrets"]["findings"])}
    print(json.dumps(summary, indent=1))
    return 0 if report["ok"] else 1


def _cmd_index(args: argparse.Namespace) -> int:
    from .rag.build import build_index

    print(json.dumps(build_index(layout(), embed=not args.no_embed, model=args.model), indent=1))
    return 0


def _cmd_search(args: argparse.Namespace) -> int:
    from .rag.search import IndexMissing, Retriever, format_hits

    try:
        retriever = Retriever(layout())
    except IndexMissing as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    hits = retriever.search(args.query, k=args.k, mode=args.mode, section=args.section, kind=args.kind,
                            strategy=args.strategy, rerank=args.rerank)
    for note in retriever.notes:
        print(f"note: {note}", file=sys.stderr)
    if args.json:
        print(json.dumps([h.to_dict() for h in hits], indent=1))
    else:
        print(format_hits(hits, full=args.full))
    return 0


def _cmd_ask(args: argparse.Namespace) -> int:
    from .rag.ask import ask

    return ask(layout(), args.question, k=args.k, backend=args.backend, model=args.model, effort=args.effort,
               show_sources=not args.no_sources, rerank=args.rerank)


def _cmd_eval(args: argparse.Namespace) -> int:
    from .rag.evaluate import MODES, default_question_file, evaluate
    from .rag.search import IndexMissing

    modes = tuple(m.strip() for m in args.modes.split(",")) if args.modes else MODES
    unknown = [m for m in modes if m not in MODES]
    if unknown:
        print(f"unknown mode(s): {unknown}; choose from {', '.join(MODES)}", file=sys.stderr)
        return 2
    question_file = args.file or default_question_file(layout())
    if not question_file.is_file():
        print(f"error: no question file at {question_file}", file=sys.stderr)
        return 1
    try:
        report = evaluate(layout(), question_file=question_file, modes=modes, k=args.k)
    except IndexMissing as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=1))
    for problem in report["question_set_problems"]:
        print(f"question set problem: {problem}", file=sys.stderr)
    if args.save:
        out = question_file.with_name("results.json")
        out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
        print(f"saved {out}")
    return 0


def _cmd_mcp(args: argparse.Namespace) -> int:
    from .rag.mcp_server import run

    run()
    return 0


def build_parser() -> argparse.ArgumentParser:
    from .rag import DEFAULT_RERANK

    parser = argparse.ArgumentParser(prog="ats", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("sync", help="download posts, comments, images, media and linked files")
    p.add_argument("--har", required=True, type=Path, help="HAR export from a logged-in browser tab (holds the session)")
    p.add_argument("--steps", help="comma-separated subset: site,posts,wayback,comments,extras,images,media,downloads")
    p.add_argument("--force", action="store_true", help="re-fetch even when a local copy exists")
    p.add_argument("--limit", type=int, help="only the newest N posts (for testing)")
    p.add_argument("--workers", type=int, default=8, help="parallel image downloads")
    p.add_argument("--all-comments", action="store_true", help="query the comments API even for posts reporting 0 comments")
    p.add_argument("--probe-hidden", action="store_true",
                   help="also try the slug patterns used by unlisted strategy posts (a few hundred extra requests)")
    p.set_defaults(func=_cmd_sync)

    p = sub.add_parser("forwardtest", help="download every page of atsforwardtest.com (needs a signed-in session)")
    p.add_argument("--har", required=True, type=Path,
                   help="HAR export from a tab signed in to atsforwardtest.com/members (holds the session)")
    p.set_defaults(func=_cmd_forwardtest)

    p = sub.add_parser("render", help="rebuild Markdown under content/ from data/raw (offline)")
    p.add_argument("--slug", help="render a single post")
    p.set_defaults(func=_cmd_render)

    p = sub.add_parser("catalog", help="rebuild the strategy catalog and section indexes (offline)")
    p.set_defaults(func=_cmd_catalog)

    p = sub.add_parser("ocr", help="read the text in post images (Tesseract) so screenshots are searchable")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=_cmd_ocr)

    p = sub.add_parser("verify", help="integrity + secret-leak checks over the archive")
    p.add_argument("--har", type=Path, action="append",
                   help="also scan the repo for this HAR's cookie and account values (repeatable)")
    p.set_defaults(func=_cmd_verify)

    p = sub.add_parser("build", help="all offline steps in order: ocr, render, catalog, index, verify")
    p.add_argument("--har", type=Path, action="append",
                   help="also scan the repo for this HAR's cookie and account values (repeatable)")
    p.add_argument("--no-ocr", action="store_true", help="skip OCR of new images")
    p.add_argument("--no-embed", action="store_true", help="keyword index only (skip embeddings)")
    p.add_argument("--workers", type=int, default=8, help="parallel OCR processes")
    p.set_defaults(func=_cmd_build)

    p = sub.add_parser("index", help="build the retrieval index (rag/index/ats.db)")
    p.add_argument("--no-embed", action="store_true", help="keyword index only (skip embeddings)")
    p.add_argument("--model", help="override the embedding model")
    p.set_defaults(func=_cmd_index)

    p = sub.add_parser("search", help="hybrid search over the archive")
    p.add_argument("query")
    p.add_argument("-k", type=int, default=8)
    p.add_argument("--mode", choices=("hybrid", "bm25", "dense"), default="hybrid")
    p.add_argument("--section", help="restrict to a section directory, e.g. strategy-descriptions")
    p.add_argument("--kind", help="restrict to kinds (comma separated): post, page, comments, transcript, catalog, code, sheet, document")
    p.add_argument("--strategy", help="restrict to chunks tagged with a strategy id, e.g. 83c")
    p.add_argument("--rerank", action=argparse.BooleanOptionalAction, default=DEFAULT_RERANK,
                   help="re-order the top results with a local cross-encoder (slower, more precise)")
    p.add_argument("--full", action="store_true", help="print full chunk text")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_cmd_search)

    p = sub.add_parser("ask", help="answer a question from the archive, with citations")
    p.add_argument("question")
    p.add_argument("-k", type=int, default=10)
    p.add_argument("--backend", choices=("auto", "api", "claude-code"), default="auto")
    p.add_argument("--model", help="Claude model id for the api backend")
    p.add_argument("--effort", choices=("low", "medium", "high", "xhigh", "max"), default="high")
    p.add_argument("--no-sources", action="store_true")
    p.add_argument("--rerank", action=argparse.BooleanOptionalAction, default=DEFAULT_RERANK,
                   help="re-order the retrieved passages with a local cross-encoder")
    p.set_defaults(func=_cmd_ask)

    p = sub.add_parser("eval", help="score retrieval against rag/eval/questions.jsonl")
    p.add_argument("--file", type=Path, help="another question file")
    p.add_argument("--modes", help="comma-separated subset of: bm25,dense,hybrid,hybrid+rerank")
    p.add_argument("-k", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.add_argument("--save", action="store_true", help="write the scores next to the question file (results.json)")
    p.set_defaults(func=_cmd_eval)

    p = sub.add_parser("mcp", help="run the MCP server (stdio) exposing search tools to Claude Code")
    p.set_defaults(func=_cmd_mcp)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
