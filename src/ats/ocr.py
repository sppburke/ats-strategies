"""Read the text inside post images (performance tables, settings screenshots) with Tesseract.

Results are keyed by the image's sha256, so a picture used by several posts is read once:

    data/ocr/<sha256>.txt        recognised text (only written when something was recognised)
    data/manifests/ocr.json      per-image stats and whether the text is good enough to index

The retrieval index inlines the "useful" text at the image's position in the post, which is what
makes numbers that only exist in screenshots searchable.
"""

from __future__ import annotations

import concurrent.futures as cf
import os
import re
import shutil
import subprocess
from pathlib import Path

from .paths import Layout
from .sync import read_json, write_json

MIN_BYTES = 4 * 1024           # icons and spacers
MAX_TEXT_CHARS = 20_000
_WORD = re.compile(r"[A-Za-z]{3,}")
_COMMON = frozenset("""the and for with profit net total trades strategy factor loss win max drawdown average
ratio long short date time price entry exit percent gross per all period account value this that from are was
return daily weekly monthly year test results backtest forward nasdaq futures contract order market stop target
loss size bars minute range volume open high low close name settings default enabled true false""".split())


def assess(text: str) -> dict:
    """Cheap quality signal: is this recognisable language/numbers or line-art noise?"""
    stripped = text.strip()
    tokens = stripped.split()
    words = _WORD.findall(stripped)
    alnum = sum(ch.isalnum() for ch in stripped)
    visible = sum(not ch.isspace() for ch in stripped) or 1
    vowelled = [w for w in words if re.search(r"[aeiouAEIOU]", w) and len(w) <= 18]
    common = sum(1 for w in words if w.lower() in _COMMON)
    numbers = len(re.findall(r"\d[\d,.]*", stripped))
    useful = (
        len(stripped) >= 40
        and alnum / visible >= 0.62
        and len(vowelled) >= 6
        and len(vowelled) / max(1, len(tokens)) >= 0.25
        and (common >= 2 or len(vowelled) >= 25)
    )
    return {"chars": len(stripped), "words": len(vowelled), "numbers": numbers, "useful": bool(useful)}


def _ocr_one(path: Path) -> tuple[str, str | None]:
    env = dict(os.environ, OMP_THREAD_LIMIT="1")
    try:
        done = subprocess.run(["tesseract", str(path), "stdout", "-l", "eng", "--psm", "6"],
                              capture_output=True, timeout=180, env=env)
    except subprocess.TimeoutExpired:
        return "", "timeout"
    except OSError as exc:
        return "", f"{type(exc).__name__}: {exc}"
    if done.returncode != 0:
        return "", (done.stderr.decode("utf-8", "replace").strip().splitlines() or ["tesseract failed"])[-1][:200]
    text = done.stdout.decode("utf-8", "replace")
    text = "\n".join(line.rstrip() for line in text.splitlines())
    return re.sub(r"\n{3,}", "\n\n", text).strip()[:MAX_TEXT_CHARS], None


def ocr_all(layout: Layout, *, workers: int = 8, force: bool = False, log=print) -> dict:
    if not shutil.which("tesseract"):
        return {"error": "tesseract is not installed; install it (e.g. `apt install tesseract-ocr`) and re-run"}
    images = (read_json(layout.manifests / "images.json", {}) or {}).get("images", {})
    manifest_path = layout.manifests / "ocr.json"
    manifest = read_json(manifest_path, {"images": {}}) or {"images": {}}
    done: dict[str, dict] = manifest.setdefault("images", {})
    out_dir = layout.data / "ocr"
    out_dir.mkdir(parents=True, exist_ok=True)

    jobs: dict[str, Path] = {}
    skipped_small = skipped_type = 0
    for entry in images.values():
        sha, name = entry.get("sha256"), entry.get("file")
        if not sha or not name or sha in jobs:
            continue
        if entry.get("content_type") in ("image/svg+xml", "image/x-icon"):
            skipped_type += 1
            continue
        if (entry.get("bytes") or 0) < MIN_BYTES:
            skipped_small += 1
            continue
        if sha in done and not force:
            continue
        for post_dir in entry.get("posts") or []:
            matches = list(layout.content.glob(f"*/{post_dir}/images/{name}"))
            if matches:
                jobs[sha] = matches[0]
                break

    live = {e["sha256"] for e in images.values() if e.get("sha256")}
    for sha in [s for s in done if s not in live]:
        del done[sha]
        (out_dir / f"{sha}.txt").unlink(missing_ok=True)

    processed = failed = 0

    def work(item: tuple[str, Path]) -> tuple[str, str, str | None]:
        sha, path = item
        text, error = _ocr_one(path)
        return sha, text, error

    with cf.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        for sha, text, error in pool.map(work, sorted(jobs.items())):
            processed += 1
            target = out_dir / f"{sha}.txt"
            if error:
                failed += 1
                done[sha] = {"chars": 0, "words": 0, "numbers": 0, "useful": False, "error": error}
                target.unlink(missing_ok=True)
            else:
                stats = assess(text)
                done[sha] = stats
                if text:
                    target.write_text(text + "\n", encoding="utf-8")
                else:
                    target.unlink(missing_ok=True)
            if processed % 250 == 0:
                log(f"  ocr {processed}/{len(jobs)}")
                write_json(manifest_path, manifest)
    manifest["images"] = dict(sorted(done.items()))
    write_json(manifest_path, manifest)
    return {
        "images_unique": len(live), "processed_now": processed, "failed_now": failed,
        "skipped_tiny": skipped_small, "skipped_vector_or_icon": skipped_type,
        "with_text": sum(1 for v in done.values() if v.get("chars")),
        "useful_for_search": sum(1 for v in done.values() if v.get("useful")),
        "errors_total": sum(1 for v in done.values() if v.get("error")),
    }
