"""Verify the probe inventory and execution with the observed entries supplied."""
from collections import Counter
import csv
import hashlib
import json
import re
from pathlib import Path

from data import FIELD, PROBES, load
from market import CLOSE
from replay import entry_fill, full_key, trade_from_entry

R5 = ("pr819g_112_",)
RAW_OVERRIDES = {"LongLimitOffsetTicks", "ShortLimitOffsetTicks",
                 "CooldownBarsAfterLoss", "EnableRegimeFilter"}


def queue_runs(base_names):
    queued = {}
    for path in sorted(PROBES.glob("queue_pr819*.json")):
        if path.name == "queue_pr819_120bc.json":
            continue
        with path.open("rb") as stream:
            current = None
            params = False
            for line in stream:
                match = FIELD.match(line)
                if not match:
                    continue
                indent, raw = match.groups()
                if any(v in raw.lower() for v in (b"licen", b"key", b"fp")):
                    continue
                if len(indent) == 2 and raw == b"run_id":
                    run = json.loads(line[match.end():].strip().rstrip(b","))
                    current = queued.setdefault(run, {}) if re.match(r"pr819.*_112_",run) else None
                if len(indent) == 2:
                    params = raw == b"params"
                if current is not None and params and len(indent) == 3:
                    prop = raw.decode("ascii")
                    if prop in base_names:
                        current[prop] = json.loads(line[match.end():].strip().rstrip(b","))
    return queued


def audit(runs, stream):
    log = csv.writer(stream, delimiter="\t")
    log.writerow(("run","status","mismatched properties","changes from raw or base",
                  "trades","entry price disagreements","given-entry execution disagreements",
                  "given-entry excursion disagreements","first decision bar","last exit"))
    base_names = runs["S90","base"].panel.keys()
    queued = queue_runs(base_names)
    assert set(queued) == {run.name for run in runs.values() if run.variant != "recorded"}
    totals = Counter()
    bracket_scores = Counter()
    for (frame,variant), run in runs.items():
        base, raw = runs[frame,"base"], runs[frame,"raw"]
        if variant == "recorded":
            contents = (run.path / "trades.csv").read_bytes()
            assert contents == (base.path / "trades.csv").read_bytes()
            print(frame,"recorded/base SHA-256",hashlib.sha256(contents).hexdigest())
        else:
            assert queued[run.name] == run.requested, (run.name, queued[run.name].keys(), run.requested.keys())
        totals[run.status] += 1
        if run.status == "parameter_refused":
            log.writerow((run.name,run.status,",".join(run.mismatch),
                          str({p:run.requested[p] for p in run.mismatch}),"","","","","",""))
            continue
        assert run.status in ("ok","no_trades")
        assert run.analyzer == base.analyzer, run.name
        for p,wanted in run.requested.items():
            assert run.p(p) == wanted, (run.name,p,wanted)
        if run.name.startswith(R5):
            assert {p for p in base.panel if base.p(p) != raw.p(p)} == RAW_OVERRIDES
        ref = raw if variant.startswith("raw") else base
        changes = {p:run.p(p) for p in ref.panel if run.p(p) != ref.p(p)}
        if run.name.startswith(R5):
            if variant.startswith("raw_dir001"):
                assert changes["DirectionThreshold"] == .01 and (len(changes) == 2 or variant.endswith("0.3"))
            else:
                assert len(changes) == 1
        price_misses = execution_misses = excursion_misses = 0
        at = run.history.at
        for t in run.trades:
            i = at[t.entry]
            price_misses += entry_fill(run,i-1,t.side) != t.entry_price
            replay = trade_from_entry(run,i,t.side,t.entry_price,t.n)
            execution_misses += not replay or replay[1].execution_key != t.execution_key
            excursion_misses += not replay or full_key(replay[1]) != full_key(t)
            for mode in ("level", "open", "open unadjusted"):
                trial = trade_from_entry(run, i, t.side, t.entry_price, t.n, stop_gap=mode)
                bracket_scores[mode] += not trial or full_key(trial[1]) != full_key(t)
        endpoint = [t for t in run.trades if t.exit_name == CLOSE]
        assert endpoint == run.trades[-1:], run.name
        totals["trade rows"] += len(run.trades)
        totals["entry price disagreements"] += price_misses
        totals["given-entry execution disagreements"] += execution_misses
        totals["given-entry full disagreements"] += excursion_misses
        log.writerow((run.name,run.status,"",changes,len(run.trades),price_misses,execution_misses,
                      excursion_misses,at[run.trades[0].entry]-1 if run.trades else "",
                      str(endpoint[0].exit) if endpoint else ""))
    print(dict(totals))
    path = Path(__file__).resolve().parent / "execution_scores.csv"
    with path.open("w",newline="") as out:
        log = csv.writer(out)
        log.writerow(("stop gap reading","trades supplied","full disagreements"))
        log.writerows((k,totals["trade rows"],v) for k,v in bracket_scores.items())


if __name__ == "__main__":
    with (Path(__file__).resolve().parent / "census.tsv").open("w",newline="") as out:
        audit(load(),out)
