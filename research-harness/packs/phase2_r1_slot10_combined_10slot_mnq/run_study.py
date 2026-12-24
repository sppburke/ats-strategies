"""Print the host reservation or score its two verified MNQ feeds."""
import argparse
import json
import os
from pathlib import Path

import numpy as np

# In the design worker the configured Numba cache can be mounted read-only.
# Select its private writable scratch directory before importing the harness.
if (os.getenv("TMPDIR") and os.getenv("NUMBA_CACHE_DIR")
        and not os.access(os.environ["NUMBA_CACHE_DIR"], os.W_OK)):
    os.environ["NUMBA_CACHE_DIR"] = str(Path(os.environ["TMPDIR"]) / "numba")

from harness import lucid_bridge, prop_bridge, studies
from harness.instruments import load_instrument
from harness.signals import compute_yardstick

if __package__:
    from . import strategy
else:  # The host launches this file directly.
    import strategy

PACK = Path(__file__).resolve().parent
STUDY_ID = PACK.name
MECHANISM_KEY = "mnq_session_relay_trend_v1"
HYPOTHESIS_FAMILY = "mnq_multihorizon_volatility_managed_trend"
DELTA_MIN = 2500.0
MAX_RUIN_PROB = 0.05
MAX_OUTLAY = 4500.0
B = 2000
WARMUP_SESSIONS = max(strategy.TREND_SESSIONS) - 1
REQUIRED_MINUTES = (strategy.EXIT_M,)
MIN_TRADES_YEAR = 180

PARAM_GRID = {
    "t00_s20": {"trend_min": 0.00, "stop_frac": 0.20},
    "t00_s30": {"trend_min": 0.00, "stop_frac": 0.30},
    "t10_s20": {"trend_min": 0.10, "stop_frac": 0.20},
    "t10_s30": {"trend_min": 0.10, "stop_frac": 0.30},
}
GRID_LAYOUT = [["t00_s20", "t00_s30"], ["t10_s20", "t10_s30"]]
OPTIONS = dict(
    mode="standalone", phase="phase2", firm="combined", symbol="MNQ",
    mechanism_key=MECHANISM_KEY, hypothesis_family=HYPOTHESIS_FAMILY,
    delta_min=DELTA_MIN, max_ruin_prob=MAX_RUIN_PROB, max_outlay=MAX_OUTLAY,
    B=B, warmup_sessions=WARMUP_SESSIONS, required_minutes=REQUIRED_MINUTES,
)


def build_design():
    return prop_bridge.build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, **OPTIONS)


def price_base(grid, yard, params, design):
    """Reproduce base pricing on a screened grid for trade counts and paired diagnostics."""
    instrument = load_instrument(design["symbol"])
    events = None if params is None else strategy.generate_events(grid, instrument, params)
    mode = "incumbent" if params is None else "standalone"
    offsets, tape, flags, names = lucid_bridge.build_phase1_tape(grid, yard, events, mode=mode)
    paths, evaluation, _ = lucid_bridge.price_phase1_tape(
        grid, yard, offsets, tape, flags, names, design["cost_scenarios"]["base"],
        warmup_end_date=grid.dates[design["warmup_sessions"]], instrument=instrument,
        max_micros=design["economics"]["max_micros"], max_exit_m=design["economics"]["max_exit_m"],
    )
    return offsets, tape, paths, evaluation


def diagnostics(grid, design):
    """Count non-overlapping fills once per strategy, independent of slot availability."""
    yard = compute_yardstick(grid)
    dates = np.asarray(grid.dates)
    active = np.arange(len(dates)) >= design["warmup_sessions"]
    eras = {era: np.flatnonzero(active & (dates >= start) & (dates <= stop))
            for era, (start, stop) in design["era_bounds"].items()}
    fee = design["cost_scenarios"]["base"]["rt_fee"]
    _, incumbent, paths, _ = price_base(grid, yard, None, design)
    reference = {era: prop_bridge._daily_net(grid, idx, incumbent, paths, fee) for era, idx in eras.items()}
    rows = {}
    for arm, params in design["arms"]["param_grid"].items():
        _, tape, paths, _ = price_base(grid, yard, params, design)
        fills = studies.one_micro_trades(tape, paths)
        counts = np.bincount(tape[fills, 0].astype(int), minlength=len(dates))
        rows[arm] = {}
        for era, idx in eras.items():
            daily = prop_bridge._daily_net(grid, idx, tape, paths, fee)
            ref = reference[era]
            overlap = prop_bridge.diversification(daily, ref)
            n = int(counts[idx].sum())
            rate = n * design["horizon"] / len(idx)
            rows[arm][era] = dict(
                sessions=len(idx), fills=n, trades_per_year=rate, meets_frequency=rate >= MIN_TRADES_YEAR,
                trade_days=overlap["candidate_days"], incumbent_days=overlap["mnq_days"],
                overlap_days=overlap["overlap_days"], overlap_rate=overlap["overlap_rate"],
                joint_loss_days=sum((daily[d] or 0) < 0 and (ref[d] or 0) < 0 for d in daily),
                net_on_incumbent_loss_days=overlap["cond_pnl_on_mnq_losing_days"],
            )
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation", action="store_true")
    args = parser.parse_args(argv)
    if args.print_reservation:
        print(json.dumps(dict(mechanism_key=MECHANISM_KEY, hypothesis_family=HYPOTHESIS_FAMILY,
                              delta_min=DELTA_MIN, max_ruin_prob=MAX_RUIN_PROB, max_outlay=MAX_OUTLAY,
                              params=build_design()), allow_nan=False))
        return

    if not os.getenv("HARNESS_STUDY_S"):
        parser.error("Scoring requires a host study number and reservation. Use --print-reservation for admission.")

    # Keep only the first, unperturbed screened grid for each feed. Never use
    # these references in signal generation or reload files after scoring.
    grids = {}

    def strategy_fn(grid, instrument, params):
        grids.setdefault(grid.price_adjustment, grid)
        return strategy.generate_events(grid, instrument, params)

    report = PACK / "reports/study_report.md"
    result = prop_bridge.run_prop_study(
        STUDY_ID, None, strategy_fn, PARAM_GRID, GRID_LAYOUT,
        study_s=int(os.environ["HARNESS_STUDY_S"]),
        ledger_path=PACK / "ledger/trials.jsonl", report_out=report, **OPTIONS,
    )
    checks = {feed: diagnostics(grid, result["design"]) for feed, grid in grids.items()}
    lead = result["lead"]
    meets = all(cell["meets_frequency"] for feed in checks.values() for cell in feed[lead].values())
    with report.open("a", encoding="utf-8") as out:
        out.write("\n## Base fleet cash gain per session after tax\n\n")
        out.write("| Feed | Era | Block | Arm | vs incumbent | vs no trade |\n|---|---|---:|---|---:|---:|\n")
        for row in result["rows"]:
            if row["arm"] in PARAM_GRID and row["scenario"] == "base":
                out.write(f"| {row['series']} | {row['era']} | {row['L']} | {row['arm']} "
                          f"| {row['delta_vs_inc_per_day']:.2f} | {row['delta_vs_zero_per_day']:.2f} |\n")
        out.write("\n## Non-overlapping one-micro base fills and incumbent overlap\n\n")
        status = "met" if meets else "missed"
        out.write(f"Lead `{lead}` {status} the requirement of {MIN_TRADES_YEAR} fills per 252 sessions "
                  "in each era on both feeds. "
                  "Loss days use one micro net of fees. "
                  "These diagnostics exclude account availability and do not change the bridge verdict.\n\n")
        out.write("```json\n" + json.dumps(checks, indent=2, allow_nan=False) + "\n```\n")
    print(json.dumps(dict(lead=lead, verdict=result["verdict"], meets_frequency=meets,
                          ledger_head=result["ledger_head"], report=str(report))))


if __name__ == "__main__":
    main()
