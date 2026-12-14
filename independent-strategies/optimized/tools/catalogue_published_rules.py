"""Render the published-rule addendum in the open-source ATS catalogue."""

import argparse
import csv
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

from catalogue_markdown import anchor, desc_block, link
from catalogue_published_descriptions import CLASSES

ADDENDUM_COMMIT = "c714808d26c1a331872297a56bda7af32c4f4695"
ADDENDUM_URL = ".."   # the study record, the manifest and the class files lie in the same repository
MANIFEST = "PER-FUTURE-MANIFEST.addendum.json"
RECORD = "PER-FUTURE-OPTIMIZATION.md"
RESULTS = "PER-FUTURE-ALL-RESULTS.csv"   # every strategy version on every future at the accurate fill setting, 13 December 2026
TITLE = "# Catalogue of the open-source ATS strategies\n\n"
POINTER = ("**Which strategy for which future, with which settings?** See the [ranking for each future](../PER-FUTURE-RANKINGS.md) and the "
           "[basket for the $50 million pool](../PER-FUTURE-RESULTS.md) (13 December 2026).")
HEADING = "Strategies written from published rules"
SECTION_LINK = "#" + anchor(HEADING)
CONTENTS_PHRASE = "the six classes written from published rules (`published-rules/`), "
FIGURES_SENTENCE = (
    f"The [{HEADING.lower()}]({SECTION_LINK}) use the per-future study's score "
    "and include separate 2025–2026 replays. "
)
STATE_SENTENCES = (
    "The per-future study screened six published-rule classes on 18 futures. The screening recommended none; "
    f"the accurate runs made later are in [their section]({SECTION_LINK}). "
)
LEGACY_FIGURES_NOTE = "The cost and score conventions below describe the bar studies. "
REPLICA_FIGURES_NOTE = "The cost and score conventions below describe the replica and original-class bar studies. "
INDEX_END = "\n| [Strategy45Indep (superseded)](#strategy45indep-superseded) |"
SECTION_END = "\n## Replicas without an optimized version\n"
STAGES = {
    "stage1-full.score-receipt.json": "Stage 1",
    "stage2a.score-receipt.json": "Stage 2a",
    "stage2b.score-receipt.json": "Stage 2b",
}


def load_published_rules(repo):
    """The pinned study (manifest and record) and the authored descriptions."""
    def committed(path):
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(repo), "show", f"{ADDENDUM_COMMIT}:{path}"],
            encoding="utf-8",
            stderr=subprocess.PIPE,
        )

    return json.loads(committed(MANIFEST)), committed(RECORD), CLASSES


def _row(*cells):
    return "| " + " | ".join(cells) + " |"


def published_index_rows(descriptions):
    rows = []
    for description in descriptions:
        cls = description["class"]
        rows.append(_row(f"[{cls}](#{anchor(cls)})", f"`{cls}`", "No licensed build available for comparison.",
                         "None recommended by the screening", "see the entry", "see the entry"))
    return rows


def _number(value, places):
    if value is None:
        return "—"
    return f"{value:,.{places}f}".replace("-", "−")


def _exclusions(record):
    """Recover the reasons the manifest omits particular class/future pairs."""
    screening = record.split("\n### Best screening setting by published rule\n", 1)[1]
    excluded = {}
    for line in screening.splitlines():
        if line.startswith("| "):
            future, title, reason, *_ = (cell.strip() for cell in line.strip("|").split("|"))
            if reason.startswith("All Stage 1 settings excluded"):
                excluded[title.split()[0], future] = reason.replace(" — ", " for ", 1)
    return excluded


def accurate_results(descriptions, results=Path(__file__).resolve().parents[3] / RESULTS):
    """What the accurate runs of 13 December showed for these classes. Empty as long as the table of all pairs is not there."""
    if not results.exists():
        return []
    with results.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    names = {description["class"] for description in descriptions}
    tested = [row for row in rows if row["class"] in names and row["accurate_score"]]
    count = lambda *texts: sum(row["result"] in texts for row in tested)   # noqa: E731
    passed = sorted((row for row in tested if row["result"].startswith("passed")), key=lambda row: -float(row["accurate_score"]))
    known = count("loses money", "failed the test over time", "too few trades a year") + len(passed)
    if known != len(tested):
        raise ValueError(f"{len(tested) - known} published-rule results have no explanation here")

    def place(row):
        """Rank on the future as in PER-FUTURE-RANKINGS.md (the strategies that passed come first), and how many versions are ranked there."""
        return int(row["rank"]), sum(other["future"] == row["future"] and bool(other["rank"]) for other in rows)

    best = [f"`{row['class']}` on {row['future']}" for row in passed if place(row)[0] == 1]
    said = {"loses money": "lost money", "failed the test over time": "failed the 2021–2024 walk-forward test", "too few trades a year": "traded too seldom"}
    first = [f"`{row['class']}` on {row['future']} ({said[row['result']]})" for row in tested if row not in passed and row["rank"] and place(row)[0] == 1]
    chosen = [f"{row['recommended_basket_contracts']} {row['future']} with `{row['class']}`" for row in tested if row.get("recommended_basket_contracts")]
    words = [f"`{row['class']}` on {row['future']} (score {float(row['accurate_score']):.2f}, place {place(row)[0]} of {place(row)[1]} ranked there"
             + (")" if row["result"] == "passed" else "; the size limit is 0 contracts)") for row in passed]
    lines = [f"**Accurate runs, December 13, 2026.** On every future where a class can be tested and trades often enough, its best setting then ran with High fill resolution, next to the other strategy "
             f"versions ([ranking](../PER-FUTURE-RANKINGS.md), [all results](../{RESULTS})). Of the {len(tested)} pairs, {count('loses money')} lost money"
             + "".join(f", {count(key)} {said}" for key, said in (("failed the test over time", "failed the 2021–2024 walk-forward test"), ("too few trades a year", "traded too seldom")) if count(key))
             + f" and {len(passed) or 'none'} passed"]
    lines[0] += f": {'; '.join(words)}. " if passed else ". "
    lines[0] += f"The best strategy of its future: {'; '.join(best)}. " if best else "None of those that passed is the first of its future. "
    lines[0] += f"First in the ranking of a future on which no strategy passed, so not to be traded: {'; '.join(first)}. " if first else ""
    lines[0] += f"In the recommended basket: {'; '.join(chosen)}." if chosen else "None is in the recommended basket."
    return [*lines, ""]


def published_rules_section(manifest, record, descriptions):
    """The complete Markdown section, with the screening and replay results."""
    addendum_title = next(line[3:] for line in record.splitlines() if line.startswith("## Published-rule addendum · "))
    study_date = addendum_title.rsplit(" · ", 1)[1]
    record_url = f"{ADDENDUM_URL}/{RECORD}"
    addendum_link = f"{record_url}#{anchor(addendum_title)}"
    replay_link = f"{record_url}#pre-2025-selection-and-20252026-cash-start-replay"

    outputs = {tuple(key.split("/")[1:]): result for key, result in manifest["outputs"].items()}
    excluded = _exclusions(record)
    futures = list(manifest["comparison"])
    expected = {(description["class"], future) for description in descriptions for future in futures}
    if (outputs.keys() & excluded.keys()) or (outputs.keys() | excluded.keys()) != expected:
        raise ValueError("The published-rule manifest and record do not cover the same class/future pairs")
    if any(result["qualification"] != "not recommended" for result in outputs.values()):
        raise ValueError("The published-rule recommendation changed")

    replays = manifest["holdout_2025_2026"]
    spans = sorted({output["csv_input_coverage"] for output in outputs.values() if output.get("csv_input")})
    lines = [
        f"## {HEADING}", "",
        f"These six NinjaTrader 8 classes implement rules the author published in December. No licensed build is "
        f"available here for comparison. The [per-future study's addendum]({addendum_link}) tested the classes "
        f"across {len(futures)} futures on {study_date} using the study's screening method. "
        "**The screening recommended none on any future.** None made that study's list for full-history finalist testing. "
        "In the separate 2025–2026 replays, five of the seven selected settings lost money after modeled costs. "
        "The two that made money had Sharpe ratios below 0.05.", "",
        "The screening tables report the best usable one-contract settings after modeled costs. The screening score averages "
        "full-history and 2024-onward Sharpe, then averages that value with those of scorable settings one step away in the search grid. "
        "The study used the best usable Stage 2 setting, or Stage 1 when Stage 2 had none. "
        "The ranking gave priority to settings with at least 20 trades per 252 eligible sessions. "
        "Rows below that trade floor are marked in the table. "
        f"The CSV inputs cover {', '.join(spans)}. Their screening figures use the eligible session calendar, "
        "including sessions in cash outside that coverage. "
        "The [2025–2026 cash-start replays](" + replay_link + ") use settings selected retrospectively on "
        "data through 2024. The replays start flat and cover January 1, 2025 through December 8, 2026. "
        "The CSV-fed classes could generate signals through November 13, 2026. "
        "The study chose the rules and reference books retrospectively. "
        "The [published-rule README](published-rules/README.md) gives the setup and publication links.", "",
        *accurate_results(descriptions),
    ]
    for description in descriptions:
        cls = description["class"]
        src = description["files"]
        lines.extend([f"### {cls}", ""])
        lines.extend(desc_block(
            description,
            (("Published rule", "targets"), ("Entry rule", "entry_rule"), ("Exits", "exit_rules"),
             ("Filters and limits", "filters_and_limits"), ("Documented set-up", "documented_setup"),
             ("Needs", "dependencies"), ("Limits", "caveats")),
            evidence_label=f"**Source lines at commit `{ADDENDUM_COMMIT[:12]}`.**",
        ))
        files = []
        for future in futures:
            if (cls, future) in outputs:
                path = outputs[cls, future]["path"]
                files.append(f"[{future}]({ADDENDUM_URL}/{link(path)})")
        lines.extend([
            "**Versions**", "",
            "| Version | Class and file | State |", "|---|---|---|",
            _row("Published-rule class", f"`{cls}` ([`{PurePosixPath(src).name}`]({link(src)}))",
                 description["replication_status"]),
            _row("Per-future files", ", ".join(files), "Best usable screening settings. The screening recommended none."),
            _row("Study manifest", f"[`{MANIFEST}`]({ADDENDUM_URL}/{MANIFEST})", "Settings, statistics and source hashes."),
            "", "**Figures** (best screening setting, full-history in-sample)", "",
            "| Future | Screening evidence | Score | Sharpe | Trades a year | Net USD a day | Max drawdown (USD) |",
            "|---|---|---:|---:|---:|---:|---:|",
        ])
        for future in futures:
            if (cls, future) in excluded:
                lines.append(_row(future, excluded[cls, future], "—", "—", "—", "—", "—"))
                continue
            result = outputs[cls, future]
            stats = result["statistics"]
            evidence = STAGES[result["score_receipt"]["name"]]
            if stats["trades_per_year"] < 20:
                evidence += " (below trade floor)"
            lines.append(_row(future, evidence,
                              _number(stats["score"], 4), _number(stats["sharpe"], 4),
                              _number(stats["trades_per_year"], 1), _number(stats["net_usd_per_day"], 2),
                              _number(stats.get("max_drawdown_usd"), 2)))
        lines.append("")

        selected = [(future, replay) for future, replay in replays.items() if replay["frozen_selection"]["class"] == cls]
        if selected:
            lines.extend([
                "**2025–2026 cash-start replay of the pre-2025 selection**", "",
                "| Future | Pre-2025 score | Conditional 2021–2024 walk-forward Sharpe | Replay Sharpe | "
                "Replay net USD | Replay trades | Replay net USD a day | Replay max drawdown (USD) |",
                "|---|---:|---:|---:|---:|---:|---:|---:|",
            ])
            for future, replay in selected:
                before = replay["frozen_selection"]["statistics"]
                stats = replay["statistics"]
                lines.append(_row(future, _number(before["score"], 4),
                                  _number(before["walk_forward_oos_sharpe"], 4), _number(stats["sharpe"], 4),
                                  _number(stats["net_usd"], 4), _number(stats["trades"], 0),
                                  _number(stats["net_usd_per_day"], 2), _number(stats.get("max_drawdown_usd"), 2)))
            lines.append("")
    return "\n".join(lines)


def update_catalogue(text, manifest, record, descriptions):
    """Refresh the addendum in the existing catalogue without rebuilding older entries."""
    def replace_once(old, new):
        nonlocal text
        if text.count(old) != 1:
            raise ValueError(f"Expected one catalogue marker: {old.strip()!r}")
        text = text.replace(old, new, 1)

    # Accept either the pre-addendum text or the generated text already in the catalogue.
    text = text.replace(POINTER + "\n\n", "", 1)
    replace_once(TITLE, TITLE + POINTER + "\n\n")
    text = text.replace(CONTENTS_PHRASE, "", 1)
    text = text.replace(FIGURES_SENTENCE, "", 1).replace(REPLICA_FIGURES_NOTE, LEGACY_FIGURES_NOTE, 1)
    text = text.replace(STATE_SENTENCES, "", 1)
    marker = "and the indicators and research records beside them."
    replace_once(marker, CONTENTS_PHRASE + marker)
    replace_once(LEGACY_FIGURES_NOTE, FIGURES_SENTENCE + REPLICA_FIGURES_NOTE)
    marker = "with short and weak evidence: 121 A, B and C and 132. "
    replace_once(marker, marker + STATE_SENTENCES)

    for description in descriptions:
        cls = description["class"]
        start = f"| [{cls}](#{anchor(cls)}) |"
        text = re.sub(r"(?m)^" + re.escape(start) + r" .*\n", "", text, count=1)
    replace_once(INDEX_END, "\n" + "\n".join(published_index_rows(descriptions)) + INDEX_END)

    start = f"\n## {HEADING}\n"
    if start in text:
        old = text.index(start)
        end = text.index("\n## ", old + len(start))
        if not text.startswith(SECTION_END, end):
            raise ValueError("The published-rule catalogue section is out of place")
        text = text[:old] + text[end:]
    replacement = "\n" + published_rules_section(manifest, record, descriptions) + SECTION_END
    replace_once(SECTION_END, replacement)
    return text


def main():
    parser = argparse.ArgumentParser(description="Refresh the catalogue's published-rule addendum.")
    repo = Path(__file__).resolve().parents[3]
    parser.add_argument("--catalogue", type=Path, default=repo / "independent-strategies/CATALOGUE.md")
    parser.add_argument("--source-repo", type=Path, default=repo, help="Git checkout containing the pinned addendum commit")
    parser.add_argument("--check", action="store_true", help="verify the addendum is current without writing")
    args = parser.parse_args()
    try:
        original = args.catalogue.read_bytes()
        updated = update_catalogue(original.decode("utf-8"), *load_published_rules(args.source_repo)).encode("utf-8")
    except subprocess.CalledProcessError:
        parser.exit(1, f"Cannot read addendum commit {ADDENDUM_COMMIT}. Use --source-repo with a checkout containing it.\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    if updated == original:
        return
    if args.check:
        parser.exit(1, "The published-rule catalogue addendum needs to be regenerated.\n")
    args.catalogue.write_bytes(updated)


if __name__ == "__main__":
    main()
