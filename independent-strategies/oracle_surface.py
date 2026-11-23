#!/usr/bin/env python3
"""Extract the parameter surface of every protected build from the a7-max audit runs.

The sibling audit (2026-11-17) ran every protected build with the licensee's key and
read back the full settings grid before starting. That grid is the build's own
parameter panel: every configurable name with the value used in the recorded run.
It is configuration evidence from the licensee's own runs (no key value, no build
internals) — the closest the archive gets to the 'missing rules' of each exact edition.

Reads:  /mnt/data/ats-strategies-backtests/2026-11-17/runs/<run>/meta.json
Writes: independent-strategies/protected_builds_surface.csv   (evidence, workspace-local)

A row: run_id, build (class), phase (doc=key on NQ at recommended setup / key=validation
with key / key_invalid=validation with invalid key / fit=17-market rerun), instrument,
bar_type, bar_value, from, to, n_trades (oracle size if trades.csv exists), and one
column per PDEX parameter read back (non-infrastructure only).
"""
import csv, glob, json, os, re, sys

RUNS = "/mnt/data/ats-strategies-backtests/2026-11-17/runs"
OUT = "/mnt/data/ats-strategies/independent-strategies/protected_builds_surface.csv"

# infrastructure keys that are Analyzer/data settings, not build parameters
INFRA = (
    "StrategyAnalyzerTabProperties", "BarsPeriodPropertyGridEditor", "StrategyBasePropertyGridEditor",
    "NinjaScriptBasePropertyGridEditor", "MarketDataType", "OrderFillResolution",
    "textBox", "Text",
)

MARKER = "PropertyGridEditorPDEX_"

def is_build_param(key: str) -> bool:
    if MARKER not in key:
        return False
    for i in INFRA:
        if i in key:
            return False
    return True

def main():
    runs = []
    for d in sorted(glob.glob(os.path.join(RUNS, "*"))):
        meta = os.path.join(d, "meta.json")
        if not os.path.isfile(meta):
            continue
        m = json.load(open(meta))
        settings = m.get("settings_actual", {})
        params = {}
        for k, v in settings.items():
            if is_build_param(k):
                name = k.split(MARKER, 1)[1]
                # same name may come from different classes in one run; namespace by class
                cls = k.split(MARKER, 1)[0]
                params[f"{cls}.{name}"] = v
        if not params:
            continue  # open-source runs have no PDEX build panel
        n_trades = None
        tc = os.path.join(d, "trades.csv")
        if os.path.isfile(tc):
            with open(tc) as f:
                n_trades = sum(1 for _ in f) - 1
        runs.append({
            "run_id": os.path.basename(d),
            "build": m.get("strategy_display", ""),
            "phase": m.get("phase", ""),
            "instrument": m.get("instrument_applied") or m.get("instrument", ""),
            "bar_type": m.get("bar_type_applied") or m.get("bar_type", ""),
            "bar_value": m.get("bar_value_applied") or m.get("bar_value", ""),
            "from": m.get("from_applied") or m.get("from", ""),
            "to": m.get("to_applied") or m.get("to", ""),
            "n_trades": n_trades if n_trades else 0,
            "params": params,
        })

    allnames = []
    for r in runs:
        for k in r["params"]:
            if k not in allnames:
                allnames.append(k)
    # keep only names seen in more than one run, or in a 'doc'/'key' phase run (build panels,
    # not one-off data settings)
    seen = {}
    for r in runs:
        for k in r["params"]:
            seen.setdefault(k, 0)
            seen[k] += 1
    keep = [k for k in allnames if seen[k] >= 2 or
            any(k in r["params"] and r["phase"] in ("doc", "key") for r in runs)]

    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "build", "phase", "instrument", "bar_type", "bar_value",
                    "from", "to", "n_trades"] + keep)
        for r in runs:
            w.writerow([r["run_id"], r["build"], r["phase"], r["instrument"],
                        r["bar_type"], r["bar_value"], r["from"], r["to"],
                        r["n_trades"]] + [r["params"].get(k, "") for k in keep])
    print(f"wrote {OUT}: {len(runs)} runs, {len(keep)} parameter columns")
    # quick view: per-build oracle sizes and parameter surface
    print("\nbuild -> (phases, max n_trades, #params in panel)")
    per = {}
    for r in runs:
        p = per.setdefault(r["build"], {"ph": set(), "max": 0, "n": 0})
        p["ph"].add(r["phase"])
        p["max"] = max(p["max"], r["n_trades"])
        p["n"] = len(r["params"])
    for b, p in sorted(per.items()):
        print(f"  {b:38s} phases={sorted(p['ph'])} max_trades={p['max']:7d} panel={p['n']}")

if __name__ == "__main__":
    main()
