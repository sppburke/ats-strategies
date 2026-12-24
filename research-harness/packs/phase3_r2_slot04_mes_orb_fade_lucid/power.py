"""Synthetic MES and MNQ sessions, and the power analysis quoted in HYPOTHESIS.md.

No study bar was read to write this. Index levels and volatilities are assumed round numbers for each year, and the
intraday shape is a stylised U. A run on these bars shows what the rules and the LucidPro contract do with an edge of
a known size. It says nothing about whether MES has that edge.

    python3 -B packs/phase3_r2_slot04_mes_orb_fade_lucid/power.py --bps 6 --half-life 30 --seeds 1 2 --out runs.jsonl
    python3 -B packs/phase3_r2_slot04_mes_orb_fade_lucid/power.py --table runs.jsonl
"""
import argparse
import csv
import json
from pathlib import Path
import tempfile

from packs.phase3_r2_slot04_mes_orb_fade_lucid.strategy import PARAM_GRID, WARMUP_SESSIONS, generate_events
import numpy as np
from numba import njit
from harness import lucid_bridge as lucid, stats
from harness.data import RESEARCH, BarGrid, _reference_minute
from harness.fleet_sim import FLEET_COLUMNS, simulate_fleet_batch
from harness.instruments import load_calendar, load_instrument
from harness.prop_bridge import INDEX_ERAS, resolve_economics
from harness.signals import compute_yardstick
from harness.sim_core import _V9, _funded_size
from harness.studies import one_micro_trades

TICK, LAST_M = 0.25, 1380
ECONOMICS = resolve_economics("lucid", "MES")
POLICY = lucid.lucid_phase1_policy(real_rt_fee=ECONOMICS["base_rt_fee"])
OVERLAP_START = "2025-05-21"                            # first session of the unadjusted MES feed
ASSUMED = {                                             # year: S&P 500 level, annualised close-to-close volatility
    "2019": (2950, 0.13), "2020": (3200, 0.30), "2021": (4250, 0.13), "2022": (4100, 0.25),
    "2023": (4300, 0.15), "2024": (5450, 0.13), "2025": (6200, 0.19), "2026": (6900, 0.15),
}
CASH_SHARE = 0.67                                       # of daily variance that falls between 08:30 and 15:00 CT
MNQ_LEVEL, MNQ_VOL, MNQ_CORR = 3.65, 1.35, 0.9


def _minute_shape():
    """Volatility of each minute relative to the average cash minute."""
    shape = np.zeros(LAST_M + 1)
    for first, last, level in ((1, 600, 0.27), (601, 870, 0.40), (871, 930, 0.55), (931, 945, 1.70), (946, 960, 1.35),
                               (961, 1020, 1.18), (1021, 1110, 0.97), (1111, 1230, 0.74), (1231, 1290, 0.88),
                               (1291, 1320, 1.15), (1321, LAST_M, 0.35)):
        shape[first:last + 1] = level
    return shape / np.sqrt(np.mean(shape[931:1321] ** 2))


@njit(cache=True)
def _walk(shocks, sigma, shape, session_end, news, pull, half_life, out):
    """Fill out[OHLC, day, minute] in ticks from each session's start.

    Once a probe of a tenth of the usual opening range fails, `pull` ticks of drift are owed against it and paid out
    with the given half-life.
    """
    steps = shocks.shape[2]
    keep = 0.5 ** (1.0 / half_life)
    widths = np.empty(len(shocks))
    known = 0
    for d in range(len(shocks)):
        probe = 0.1 * np.median(widths[max(0, known - 20):known]) if known else np.inf
        price = owed = 0.0
        top, bottom = -np.inf, np.inf
        high_armed = low_armed = False
        for m in range(1, session_end[d] + 1):
            drift = owed * (1 - keep) / steps
            owed *= keep
            step = sigma[d] * shape[m] / np.sqrt(steps)
            o = h = low = np.rint(price)
            if m == 961:                                # 09:00 CT releases land in the bar closing 09:01
                price += news[d] * sigma[d] * shape[m]
                h, low = max(h, np.rint(price)), min(low, np.rint(price))
            for k in range(steps):
                price += step * shocks[d, m, k] + drift
                h, low = max(h, np.rint(price)), min(low, np.rint(price))
            c = np.rint(price)
            out[0, d, m], out[1, d, m], out[2, d, m], out[3, d, m] = o, h, low, c
            if 931 <= m <= 945:
                top, bottom = max(top, h), min(bottom, low)
                if m == 945:
                    widths[known] = top - bottom
                    known += 1
            elif 945 < m <= 1110 and pull[d] > 0:
                high_armed |= h - top >= probe
                low_armed |= bottom - low >= probe
                if bottom < c < top:
                    owed += pull[d] * (int(low_armed) - int(high_armed))
                    high_armed = low_armed = False


def synthetic_feeds(seed=0, bps=0.0, half_life=30.0, first="2019-05-06", last=RESEARCH[0], steps=6):
    """The three grids of a Phase 3 MES study, with `bps` of reversal planted after each failed MES probe."""
    if not (0 <= bps < np.inf and 0 < half_life < np.inf and steps >= 1 and first <= last <= RESEARCH[0]):
        raise ValueError("Expected nonnegative drift, positive half-life and steps, and development dates")
    calendar = load_calendar("cme_equity_index")
    every = np.arange(np.datetime64(first), np.datetime64(last) + 1)
    dates = [str(day) for day in every[np.is_busday(every)] if str(day) not in calendar.full_holidays]
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    session_end = np.array([calendar.session_end(day) for day in dates], dtype=np.int64)
    level, vol = np.array([ASSUMED[day[:4]] for day in dates]).T

    rng = np.random.default_rng(seed)
    log_vol = np.zeros(len(dates))                      # persistent daily volatility around the year's assumed value
    for d, shock in enumerate(0.12 * rng.standard_normal(len(dates))):
        log_vol[d] = 0.95 * log_vol[d - 1] + shock
    spread = np.exp(log_vol - 0.12 ** 2 / (1 - 0.95 ** 2))
    sigma = level * vol / np.sqrt(252) * np.sqrt(CASH_SHARE / 390) * spread / TICK
    news = np.where(rng.random(len(dates)) < 0.25, rng.normal(0, 2.5, len(dates)), 0.0)

    def bars(shocks, scale, pull):
        out = np.full((4, len(dates), LAST_M + 1), np.nan)
        _walk(shocks, sigma * scale, _minute_shape(), session_end, news, pull, half_life, out)
        return out * TICK

    def grid(prices, rows, symbol, adjustment):
        volume = np.where(np.isfinite(prices[0, rows]), 100.0, np.nan)
        return BarGrid(days[rows], [dates[d] for d in rows], *prices[:, rows], volume,
                       ref=np.array([_reference_minute(day) for day in days[rows]]), session_end=session_end[rows],
                       is_shortened=session_end[rows] < LAST_M, dataset_id=f"synthetic_{symbol}_{adjustment}",
                       symbol=symbol, price_adjustment=adjustment)

    size = (len(dates), LAST_M + 1, steps)
    shocks = rng.standard_t(5, size).astype(np.float32) / np.float32(np.sqrt(5 / 3))
    mes = bars(shocks, 1.0, bps * 1e-4 * level / TICK)
    shocks *= np.float32(MNQ_CORR)
    shocks += np.float32(np.sqrt(1 - MNQ_CORR ** 2)) * rng.standard_normal(size, dtype=np.float32)
    mnq = bars(shocks, MNQ_LEVEL * MNQ_VOL, np.zeros(len(dates)))
    whole = np.arange(len(dates))
    recent = np.flatnonzero(np.array(dates) >= OVERLAP_START)
    quarter = (days // 91 * 37 % 200).astype(np.float64)  # a different contract offset every quarter
    return {
        "primary": grid(mes + level[:, None] + 400.0, whole, "MES", "back_adjusted"),
        "secondary": grid(mes + (level + quarter)[:, None], recent, "MES", "unadjusted"),
        "mnq": grid(mnq + np.rint(level * MNQ_LEVEL)[:, None], whole, "MNQ", "unadjusted"),
    }


def micros(stop_ticks, room=2000.0, risk_frac=POLICY.f_risk1, instrument=load_instrument("MES")):
    """Contracts the funded account trades. A fresh account has $2,000 of room and risks 7.5% of it."""
    cost = POLICY.internal_cost_per_micro
    return _funded_size(stop_ticks * instrument.tick_size, np.inf, 0.0, room, risk_frac, POLICY.f_min1_cap_frac,
                        _V9.margin, ECONOMICS["max_micros"], cost, max(cost, POLICY.real_rt_fee),
                        instrument.tick_size, instrument.point_value)[0]


def _base_tape(grid, params):
    """Use the same whole-tick paths for exposure, payout and MNQ diagnostics."""
    instrument = load_instrument(grid.symbol)
    yard = compute_yardstick(grid)
    rows = generate_events(grid, instrument, params)
    eo, events, flags, names = lucid.build_phase1_tape(grid, yard, rows, mode="standalone")
    paths, ev, _ = lucid.price_phase1_tape(
        grid, yard, eo, events, flags, names, ECONOMICS["cost_scenarios"]["base"],
        warmup_end_date=grid.dates[WARMUP_SESSIONS], instrument=instrument, max_micros=ECONOMICS["max_micros"])
    return yard, eo, events, paths, ev


def _scored(grid, first, last):
    dates = np.asarray(grid.dates)
    return (np.arange(len(dates)) >= WARMUP_SESSIONS) & (dates >= first) & (dates <= last)


def trade_profile(grid, params, first="2020-01-01", last=RESEARCH[0]):
    """Frequency, size and gross ticks of one arm between two dates, before fees.

    Signals that come while a trade is open are left out, as the account skips them too.
    """
    scored = _scored(grid, first, last)
    if not scored.any():
        return dict(trades=0, per_session=None)
    _, _, events, paths, _ = _base_tape(grid, params)
    mask = scored[events[:, 0].astype(int)]
    events, paths = events[mask], paths[mask]
    taken = one_micro_trades(events, paths)
    if not len(taken):
        return dict(trades=0, per_session=0.0)
    skipped = 1 - len(taken) / len(events)
    events, paths = events[taken], paths[taken]
    gross = paths[:, 2] / TICK
    size = np.array([micros(stop) for stop in events[:, 4]])
    # Session-clustered SE of the per-trade mean, descriptive only.
    days, groups = np.unique(events[:, 0], return_inverse=True)
    sums = np.bincount(groups, weights=gross - gross.mean())
    se = sums.std(ddof=1) * np.sqrt(len(days)) / len(gross) if len(days) > 1 else None
    return dict(trades=len(events), skipped=skipped, per_session=len(events) / scored.sum(), stop=np.median(events[:, 4]),
                micros=np.median(size), micros_min=size.min(), micros_max=size.max(),
                minutes=np.median(paths[:, 1] - events[:, 1]), hit_target=np.mean(paths[:, 3] == 2),
                gross_ticks=gross.mean(), gross_se=se)


def payout_profile(grid, params, design):
    """Resolve receipts separately from owner cash for synthetic base paths at the main block length."""
    tape = _base_tape(grid, params)
    result = {}
    for era, bounds in design["era_bounds"].items():
        idx = np.flatnonzero(_scored(grid, *bounds))
        paths = stats.era_bootstrap_paths(len(idx), design["blocks"][0], horizon=design["horizon"],
                                          stride=design["bootstrap_stride"], B=design["B"], seed=design["seed"])
        out = simulate_fleet_batch(idx[paths].reshape(-1, design["horizon"]), *tape, POLICY)
        means = dict(zip(FLEET_COLUMNS, out.mean(axis=0)))
        result[era] = {k: round(float(means[k]), 4) for k in (
            "payout_count", "total_net_payouts_settled", "total_eval_fees", "total_vps_fees", "tax_escrow",
            "net_after_tax_cash")}
    return result


def run(bps, half_life, seed, B):
    """Score one planted history with the study's own runner and thresholds."""
    from packs.phase3_r2_slot04_mes_orb_fade_lucid.run_study import score_synthetic

    feeds = synthetic_feeds(seed, bps, half_life)
    with tempfile.TemporaryDirectory() as folder:
        result = score_synthetic(feeds, folder, B=B)
    cells = {}
    for row in result["rows"]:
        if row["series"] == "primary" and row["arm"] in PARAM_GRID:
            cells.setdefault(row["arm"], {})[f"{row['scenario']}/{row['era']}/{row['L']}"] = {
                key: round(row[key], 4) for key in ("mean", "p_zero_payouts", "p_ruin", "worst5_outlay", "p_adj_vs_zero")}
    profile = {arm: {key: None if value is None else round(float(value), 4)
                     for key, value in trade_profile(feeds["primary"], params).items()}
               for arm, params in PARAM_GRID.items()}
    lead = result["lead"]
    payouts = payout_profile(feeds["primary"], PARAM_GRID[lead], result["design"])
    for era, values in payouts.items():
        if abs(values["net_after_tax_cash"] - cells[lead][f"base/{era}/21"]["mean"]) > 0.001:
            raise ValueError("Payout replay does not match the study")
    return dict(bps=bps, half_life=half_life, seed=seed, B=B, lead=result["lead"],
                verdicts={arm: v["verdict"] for arm, v in result["verdicts"].items()}, profile=profile, cells=cells,
                diversification=result["mnq_diagnostics"], payouts=payouts)


def lead_rows(runs):
    """Annual lead outcomes by era. Trade and diversification statistics span both eras."""
    for run in runs:
        lead = run["lead"]
        cells = run["cells"][lead]
        for era, payouts in run["payouts"].items():
            base = cells[f"base/{era}/21"]
            yield {
                "source": "SYNTHETIC", "seed": run["seed"], "half_life_min": run["half_life"],
                "planted_bp": float(run["bps"]), "B": run["B"], "lead": lead,
                "verdict": run["verdicts"][lead], "era": era, **payouts,
                "p_zero_payouts": base["p_zero_payouts"], "p_ruin": base["p_ruin"],
                "worst5_outlay": base["worst5_outlay"], "cash_63": cells[f"base/{era}/63"]["mean"],
                **{f"cash_{s}": cells[f"{s}/{era}/21"]["mean"] for s in
                   ("half_edge", "stress_fee", "track2_1x", "track2_2x", "list_223", "target_first")},
                **{f"pooled_{k}": value for k, value in run["profile"][lead].items()},
                **{f"pooled_{k}": value for k, value in run["diversification"][lead].items()},
            }


def table(path, csv_path=None):
    """Average the lead's diagnostics over independent histories for each planted effect."""
    groups = {}
    seen = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        group = r["B"], r["half_life"], r["bps"]
        key = group, r["seed"]
        if key in seen:
            raise ValueError(f"Repeated synthetic history {key}")
        seen.add(key)
        groups.setdefault(group, []).append(r)

    if csv_path:
        runs = (run for group in sorted(groups) for run in sorted(groups[group], key=lambda item: item["seed"]))
        rows = list(lead_rows(runs))
        with csv_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

    def dollars(amount):
        return f"${amount:,.0f}".replace("$-", "-$")

    print("| B | Half-life | Planted bp | Gross ticks/trade | Settled/yr A | Settled/yr B | Cash/yr A | Cash/yr B "
          "| No approval | CHANGE |\n|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for (B, half_life, bps), runs in sorted(groups.items()):
        gross = np.mean([r["profile"][r["lead"]]["gross_ticks"] for r in runs])
        amounts = [dollars(np.mean([r["payouts"][era][field] for r in runs]))
                   for field in ("total_net_payouts_settled", "net_after_tax_cash") for era in INDEX_ERAS]
        zero = np.mean([max(cell["p_zero_payouts"] for name, cell in r["cells"][r["lead"]].items()
                            if name.startswith("base/") and name.endswith("/21")) for r in runs])
        changes = sum(r["verdicts"][r["lead"]].startswith("CHANGE") for r in runs)
        print(f"| {B} | {half_life:g} min | {bps:g} | {gross:+.2f} | {' | '.join(amounts)} | {zero:.0%} "
              f"| {changes}/{len(runs)} |")

    print("\n| B | Half-life | Planted bp | Base 21 | Base 63 | Half edge | $3.30 fee | 1 tick | 2 ticks | $223 eval |"
          "\n|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for (B, half_life, bps), runs in sorted(groups.items()):
        amounts = []
        for scenario, block in (("base", 21), ("base", 63), ("half_edge", 21), ("stress_fee", 21),
                                ("track2_1x", 21), ("track2_2x", 21), ("list_223", 21)):
            cash = [min(cell["mean"] for name, cell in r["cells"][r["lead"]].items()
                        if name.startswith(f"{scenario}/") and name.endswith(f"/{block}")) for r in runs]
            amounts.append(dollars(np.mean(cash)))
        print(f"| {B} | {half_life:g} min | {bps:g} | {' | '.join(amounts)} |")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bps", type=float, default=0.0, help="planted reversal per failed probe")
    parser.add_argument("--half-life", type=float, default=30.0, help="minutes")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1], help="one history each")
    parser.add_argument("--B", type=int, default=2000)
    parser.add_argument("--out", type=Path, default=Path("/dev/stdout"), help="append one JSON line per history")
    parser.add_argument("--table", type=Path, help="summarise a file of such lines, then stop")
    parser.add_argument("--csv", type=Path, help="with --table, save the selected lead by history and era")
    args = parser.parse_args()
    if args.table:
        return table(args.table, args.csv)
    if args.csv:
        parser.error("--csv requires --table")
    for seed in args.seeds:
        line = json.dumps(run(args.bps, args.half_life, seed, args.B))
        with args.out.open("a", encoding="utf-8") as stream:
            stream.write(line + "\n")


if __name__ == "__main__":
    main()
