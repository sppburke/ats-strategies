"""Statistical inference and the trial ledger (SPEC 5).

Cash is after-tax, bank-settled dollars over a 252-session horizon (per slot in the example
below, or per fleet when passed whole-fleet totals). Each era is resampled on its own, and
every arm runs on the same resampled sessions.

    paths = era_sessions[era_bootstrap_paths(n_era, L)]      # (B, K, 252) grid sessions
    out = simulate_fleet_batch(paths.reshape(-1, 252), ...)  # fleet_sim, once per arm
    cash = out[:, 0].reshape(paths.shape[:2]) / n_slots      # (B, K)
    paired_bootstrap_summary(cash_cand, cash_base)           # E[DeltaCash], CI, one-year outcomes
    romano_wolf_max_t(delta_matrix)                          # (B, arms), for every arm tried
"""

import fcntl
import hashlib
import json
import math
import os
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


HORIZON = 252
SLEEVES = {2: "VORB", 3: "VBreak2"}
ERAS = ("2019-2023", "2024-2026")
BLOCKS = (21, 63)
DEV_PLATEAU_WINDOW = ("2020-01-01", "2021-12-31")
STRESSES = ("half_edge", "all_in_3.30", "track2_2tick", "track2_4tick")
DELTA_MIN = {"Q1": 100.0, "Q2": 250.0}
QUANTILES = {"P05": 0.05, "P10": 0.10, "P50": 0.50, "P90": 0.90}
CHANGE = "CHANGE (PROVISIONAL_RETROSPECTIVE)"
KEEP = "KEEP"
INSUFFICIENT = "INSUFFICIENT_EVIDENCE"
PRIOR_TRIALS = {"DECISION.md funded trials": 36_288, "R173 comparisons": 92}
_ROOT = Path(__file__).resolve().parents[2]
LEDGER = (
    _ROOT / "packs" / "mnq_fast50k" / "ledger" / "trials.jsonl"
    if (_ROOT / "packs" / "mnq_fast50k" / "ledger").exists()
    else _ROOT / "ledger" / "trials.jsonl"
)


def _chronological(dates):
    days = np.asarray(dates)
    if days.dtype.kind in "iuf":
        raise TypeError("dates must be ISO strings or datetimes (BarGrid.dates), not numbers")
    days = days.astype("datetime64[D]")
    if (np.diff(days) <= np.timedelta64(0, "D")).any():
        raise ValueError("sessions must be unique and in calendar order")
    return days


def compute_causal_half_edge_shift(dates, trade_session, trade_sleeve, trade_pts,
                                   warmup_end_date="2020-05-25", *, sleeve_names=None,
                                   entry_prices=None, relative=False):
    """Adverse entry shift h = 0.5 * max(0, mean points per trade over sessions < d).

    dates holds every session. Each trade gives its index into dates, its sleeve code and
    its gross 1-micro points. The mean is per trade because h moves each entry and VBreak2
    can re-enter within a session. Pass filled trades only: fleet_sim's table keeps unfilled
    candidates at 0 points, which would shrink h.

    sleeve_names maps the codes to names, SLEEVES unless given. With relative=True a trade
    counts as points / |its entry price|, and h is a fraction of the price it will shift.
    For integer tick inputs the sums stay integral and h is in ticks.

    Warm-up trades feed the later means, since the first scored session needs a history, but
    warm-up sessions get h = 0 and valid_mask False. Score both arms on valid sessions only.

    Returns h (sessions, highest code + 1), indexed by sleeve code as fleet_sim expects, and
    valid_mask.
    """
    days = _chronological(dates)
    mapping = SLEEVES if sleeve_names is None else sleeve_names
    session = np.asarray(trade_session, dtype=np.int64)
    sleeve = np.asarray(trade_sleeve, dtype=np.int64)
    if (session < 0).any() or not np.isin(sleeve, list(mapping)).all():
        raise ValueError(f"trades need a session index >= 0 and a sleeve in {list(mapping)}")
    if relative:
        price = np.abs(np.asarray(entry_prices, dtype=np.float64))  # None becomes NaN
        if not (np.isfinite(price) & (price > 0)).all():
            raise ValueError("a relative shift needs finite, non-zero entry_prices")
        trade_pts = np.asarray(trade_pts, dtype=np.float64) / price
    # Session d is booked on row d + 1, so the running sums on row d cover sessions < d only.
    dtype = np.int64 if np.issubdtype(np.asarray(trade_pts).dtype, np.integer) else np.float64
    points, trades = np.zeros((2, len(days) + 1, max(mapping) + 1), dtype=dtype)
    np.add.at(points, (session + 1, sleeve), trade_pts)
    np.add.at(trades, (session + 1, sleeve), 1)
    mu_prior = (points.cumsum(axis=0) / np.maximum(trades.cumsum(axis=0), 1))[:-1]
    valid_mask = days >= np.datetime64(warmup_end_date, "D")
    return 0.5 * np.maximum(0.0, mu_prior) * valid_mask[:, None], valid_mask


def realized_haircut_summary(raw_pts, shifted_pts, sleeves, era_mask, *, sleeve_names=None):
    """Realized haircut per sleeve, as % of the raw mean, over the trades in one era's mask.

    Stops and targets stay anchored to the unshifted slip-adjusted entry while the causal
    shift lags era means, starts after warmup, and rounds to whole ticks in whole-tick
    modes, so the realized haircut is measured rather than assumed to be 50%. NaN when the
    raw mean is not positive.
    """
    raw = np.asarray(raw_pts, dtype=np.float64)
    shifted = np.asarray(shifted_pts, dtype=np.float64)
    summary = {}
    for code, name in (SLEEVES if sleeve_names is None else sleeve_names).items():
        pick = np.asarray(era_mask, dtype=bool) & (np.asarray(sleeves) == code)
        n = int(pick.sum())
        before, after = float(raw[pick].sum() / max(n, 1)), float(shifted[pick].sum() / max(n, 1))
        summary[name] = {"n": n, "raw_mean": before, "shifted_mean": after,
                         "haircut_pct": 100 * (1 - after / before) if before > 0 else np.nan}
    return summary


def circular_block_indices(n_era, L, horizon=HORIZON, B=1000, seed=0):
    """(B, horizon) indices into one era's sessions, drawn as blocks of L that wrap at its end.

    This resamples sessions to build synthetic paths, never overlapping one-year starts.
    """
    if not 1 <= L <= n_era:
        raise ValueError("block length must be between 1 and the era's length")
    starts = np.random.default_rng(seed).integers(n_era, size=(B, -(-horizon // L), 1))
    return ((starts + np.arange(L)) % n_era).reshape(B, -1)[:, :horizon]


def era_bootstrap_paths(n_era, L, horizon=HORIZON, stride=HORIZON, B=1000, seed=0):
    """(B, K, horizon) indices for measuring the uncertainty of E[DeltaCash].

    Row b redraws the whole era, all n_era sessions. Its K years start every `stride`
    sessions and wrap at the end, so every redrawn session counts: K is 4 for 1,000 sessions
    and 3 for 640. Stopping at n_era // 252 whole years would throw away history and
    overstate the error of E[DeltaCash], by 13% for 640 sessions.
    """
    era = circular_block_indices(n_era, L, n_era, B, seed)
    starts = np.arange(0, n_era, stride)
    return era.take((starts[:, None] + np.arange(horizon)) % n_era, axis=1)


def _replicates(x):
    """(B, columns). A NaN loses every comparison below and would pass for significance."""
    x = np.asarray(x, dtype=np.float64)
    if not np.isfinite(x).all():
        raise ValueError("replicate cash must be finite")
    return x.reshape(len(x), -1)


def _quantiles(x):
    return dict(zip(QUANTILES, np.quantile(x, list(QUANTILES.values())).tolist()))


def paired_bootstrap_summary(cash_cand, cash_base, alpha=0.10):
    """Two different questions about DeltaCash = cand - base, both on era_bootstrap_paths.

    Cash is (B, K). Row b is one redrawn era, column k one year inside it.

    ci90_expected_delta   How well is the average gain known? Percentiles over b of each
                          row's mean. It narrows as the era gets longer.
    outcome_quantiles     What can a single year bring? Percentiles over all B * K years.
                          More history does not narrow it. It is not a confidence interval.

    A (B,) input counts as K = 1, where the two coincide. That is a valid interval only if
    the era is itself about one year long.
    """
    cand, base = _replicates(cash_cand), _replicates(cash_base)
    if cand.shape != base.shape:
        raise ValueError("both arms must run on the same (B, K) paths")
    delta = cand - base
    expected = delta.mean(axis=1)
    return {
        "expected_delta": float(expected.mean()),
        "se_expected_delta": float(expected.std(ddof=1)),
        f"ci{100 * (1 - alpha):.0f}_expected_delta":
            tuple(np.quantile(expected, [alpha / 2, 1 - alpha / 2]).tolist()),
        "outcome_quantiles": _quantiles(delta),
        "years_per_replicate": delta.shape[1],
    }


def annual_outcomes(cash, payouts, ruined, outlay):
    """One arm's single years across all paths. worst5_outlay is the mean of the largest 5%.

    outlay is the owner's own money spent in the year: opening wallet less fleet_sim's min_wallet.
    """
    outlay = np.sort(outlay, axis=None)
    return {
        "mean": float(np.mean(cash)),
        **_quantiles(cash),
        "p_zero_payouts": float(np.mean(np.asarray(payouts) == 0)),
        "p_ruin": float(np.mean(ruined)),
        "worst5_outlay": float(outlay[-max(1, outlay.size // 20):].mean()),
    }


def romano_wolf_max_t(delta_matrix, alpha=0.10):
    """Selection-adjusted one-sided tests of H0: E[DeltaCash_k] <= 0 over every arm tried.

    delta_matrix is (B, arms), each column (cand - base).mean(axis=1) on shared paths.

    p_adj   Romano-Wolf (2005) stepdown. Arms are tested from the strongest down, each
            against the largest null t among itself and the weaker arms.
    lower   Simultaneous one-sided 1 - alpha bounds, mean - critical * se, using the largest
            null t over all arms. At least as strict as p_adj. For one lone arm it is looser
            than the low end of ci90_expected_delta, which is two-sided.
    """
    delta = _replicates(delta_matrix)
    mean = delta.mean(axis=0)
    se = np.maximum(delta.std(axis=0, ddof=1), 1e-12)  # an arm equal to baseline: t = 0, not 0 / 0
    t_obs, t_null = mean / se, (delta - mean) / se
    order = np.argsort(-t_obs, kind="stable")
    # Column j is the max over order[j:], the arms still standing at step j.
    max_t = np.maximum.accumulate(t_null[:, order[::-1]], axis=1)[:, ::-1]
    p_step = (1 + (max_t >= t_obs[order]).sum(axis=0)) / (len(delta) + 1)
    p_adj = np.empty_like(mean)
    p_adj[order] = np.maximum.accumulate(p_step)
    critical = float(np.quantile(max_t[:, 0], 1 - alpha, method="higher"))
    return {"mean": mean, "se": se, "t_obs": t_obs, "p_adj": p_adj,
            "critical": critical, "lower": mean - critical * se}


def effective_sample_size_nw(series, max_lag=None):
    """Independent observations a dependent series is worth: n * variance / long-run variance.

    Newey-West with Bartlett weights and at least 252 lags when enough observations exist
    (capped at n - 1). Daily starts of one-year paths overlap that far, and the usual automatic
    lag (about 7) overstates N_eff some 30x. At 252 lags the taper still misses a third of the
    overlap, so expect N_eff to read 1.5x high in a long series and more in a short era. Judge
    support by N_years.
    """
    x = np.asarray(series, dtype=np.float64)
    n = len(x)
    auto_lag = int(4 * (n / 100) ** (2 / 9))
    lag = min(n - 1, max(HORIZON, auto_lag, max_lag or 0))
    x = x - x.mean()
    gamma = np.array([x[k:] @ x[:n - k] for k in range(lag + 1)])
    long_run = gamma[0] + 2 * (1 - np.arange(1, lag + 1) / (lag + 1)) @ gamma[1:]
    return float(min(n, n * gamma[0] / long_run)) if gamma[0] > 0 else float("nan")


def non_overlapping_cohorts(dates, values_by_start, horizon=HORIZON):
    """Paths that share no session, taken from the first complete start onward.

    values_by_start[i] is the path starting at session dates[i]. It has one entry per
    session, NaN where a start is excluded or has no full horizon left.
    """
    days, values = _chronological(dates), np.asarray(values_by_start, dtype=np.float64)
    starts, free = [], 0
    for i in np.flatnonzero(np.isfinite(values)):
        if i >= free:
            starts.append(i)
            free = i + horizon
    picked = values[starts] if starts else np.array([np.nan])
    return {
        "N_years": len(starts),
        "mean": float(picked.mean()), "min": float(picked.min()), "max": float(picked.max()),
        "cohorts": [(str(days[i]), float(values[i])) for i in starts],
    }


def volatility_tercile_breakdown(yardsticks, start_indices, cash_cand, cash_base):
    """Mean cash by tercile of the yardstick known at each path's start. A table, not a gate."""
    y = np.asarray(yardsticks, dtype=np.float64)[np.asarray(start_indices)]
    cand, base = np.asarray(cash_cand, dtype=np.float64), np.asarray(cash_base, dtype=np.float64)
    ranked = np.argsort(y, kind="stable")[:np.isfinite(y).sum()]  # NaN sorts last and is dropped
    return {
        name: {"n": len(pick), "yardstick": float(y[pick].mean()),
               "cash_base": float(base[pick].mean()), "cash_cand": float(cand[pick].mean()),
               "delta": float((cand[pick] - base[pick]).mean())}
        for name, pick in zip(("low", "mid", "high"), np.array_split(ranked, 3))
    }


def adjacent_grid_check(grid_deltas, best_coord):
    """True if every cell one step from best_coord along a single axis has E[DeltaCash] >= 0.

    An untested (NaN) neighbor fails, and so does a grid with no neighbors to ask.
    """
    grid = np.asarray(grid_deltas, dtype=np.float64)
    neighbors = [
        grid[(*best_coord[:axis], c + step, *best_coord[axis + 1:])]
        for axis, c in enumerate(best_coord) for step in (-1, 1)
        if 0 <= c + step < grid.shape[axis]  # a negative index would wrap to the far edge
    ]
    return bool(neighbors) and all(bool(v >= 0) for v in neighbors)


def dev_plateau_neighbors(params):
    """One perturbation at a time, in a stable order across a sorted JSON freeze."""
    neighbors = {}
    for key, value in sorted(params.items()):
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("Plateau axes must be finite and numeric")
        step = abs(value) * 0.15
        if type(value) is int:
            step = max(1, round(step))
        for sign in (-1, 1):
            shifted = value + sign * step
            if not math.isfinite(shifted) or shifted == value:
                raise ValueError("No distinct finite 15% neighborhood")
            neighbors[f"{key}:{15 * sign:+d}%"] = {**params, key: shifted}
    return neighbors


def dev_plateau_design(arm, params, *, strategy_sha256, mode, eval_mode, execution_config):
    return {
        "strategy_sha256": strategy_sha256, "arm": arm, "center": params, "mode": mode,
        "eval_mode": eval_mode, "execution_config": execution_config, "axes": sorted(params),
        "window": list(DEV_PLATEAU_WINDOW),
        "rounding": {"int": "max(1, round_half_even(abs(x) * 0.15))", "float": "abs(x) * 0.15"},
    }


def dev_plateau_ok(params, neighbors, *, require_positive_stock=False):
    expected = dev_plateau_neighbors(params)
    if not expected or [row["perturbation"] for row in neighbors] != list(expected):
        return False
    for row in neighbors:
        if (_hash(row["params"]) != _hash(expected[row["perturbation"]])
                or set(row["feeds"]) != {"unadj", "nt"}):
            return False
        for values in row["feeds"].values():
            if values["window"] != list(DEV_PLATEAU_WINDOW):
                return False
            for gain in (values["stock"], values["no_trade"]):
                if type(gain) not in (int, float) or not math.isfinite(gain) or gain < 0:
                    return False
            if require_positive_stock and values["stock"] == 0:
                return False
    return True


def dev_plateau_evidence(pack_dir, receipt):
    """Recover a single admitted arm's sensitivity tests from its completed discovery trial.

    Discovery scores both sides in the arm's trial, before the one frozen validation.
    Registered scoring may have appended trials beyond the pinned development prefix.
    """
    from . import datasets, phase1_frontier, registry

    grid = receipt["param_grid"]
    if len(grid) != 1:
        raise ValueError("Development plateau requires exactly one admitted arm")
    arm, params = next(iter(grid.items()))
    if not params or arm not in receipt["arms"] or receipt["zero_cross_account_hedging"] is not True:
        raise ValueError("Missing tested axes or unsafe development admission")
    rows = phase1_frontier._ledger(Path(pack_dir))[:receipt["ledger"]["rows"]]
    discovery = rows[:-2 * len(receipt["arms"])]
    ledger = phase1_frontier._snapshot(rows)
    if (not discovery or discovery[-1]["entry_hash"] != receipt["trial_head"]
            or ledger["open"] or any(receipt["ledger"][k] != v for k, v in ledger.items())):
        raise ValueError("Changed development trial history")
    tested = receipt["tested_param_grid"]
    batch = phase1_frontier.batch_evidence(
        discovery, receipt["claim_id"], tested, receipt["pass1_data"], receipt["code_version"],
    )
    metrics, passed = batch[arm]
    inputs = metrics["inputs"]
    design = dev_plateau_design(arm, params, **{
        key: receipt[key] for key in ("strategy_sha256", "mode", "eval_mode", "execution_config")
    })
    if (not passed or _hash(params) != _hash(tested[arm])
            or _hash(metrics) != _hash(receipt["pass1"][arm]) or _hash(metrics["design"]) != _hash(design)
            or set(inputs["bars"]) != set(datasets.PASS1_BARS)
            or registry.params_digest([inputs["bars"], inputs["context"]]) != receipt["pass1_data"]):
        raise ValueError("Plateau trial does not match the frozen design or development feeds")
    if not dev_plateau_ok(params, metrics["neighbors"]):
        raise ValueError("Incomplete or invalid plateau neighbors, windows or control gains")
    terminal = discovery[-len(tested):][list(batch).index(arm)]
    return {**design, "inputs": inputs, "neighbors": metrics["neighbors"],
            "trial_id": terminal["trial_id"], "entry_hash": terminal["entry_hash"]}


def verify_dev_plateau_evidence(pack_dir, receipt):
    """Return True only for complete, trial-backed two-sided evidence in a pinned receipt."""
    try:
        expected = dev_plateau_evidence(pack_dir, receipt)
        if _hash(receipt["plateau_evidence"]) != _hash(expected):
            raise ValueError("Plateau evidence differs from completed discovery trial")
    except (KeyError, TypeError, AttributeError, OverflowError) as exc:
        raise ValueError("Malformed development plateau evidence") from exc
    return True


def evaluate_verdict(delta_min, unadj_dev, nt_backadj, stresses, risk, neighbors_ok, budget=0.0, *,
                     eras=ERAS, blocks=BLOCKS, stresses_list=STRESSES, require_secondary=True,
                     max_ruin_prob=None, max_outlay=None):
    """SPEC 5.4 as a total partition: one of CHANGE, KEEP or INSUFFICIENT, plus the reasons.

    delta_min             minimum gain in the same units as the cash inputs (e.g. DELTA_MIN["Q1"] or DELTA_MIN["Q2"] per slot, or whole-fleet dollars)
    unadj_dev[era][L]     mean, adj_lower (romano_wolf_max_t), upper (end of the 90% paired CI)
    nt_backadj[era]       E[DeltaCash] on bars before 2026-08-01Z, or None without a second feed
    stresses[name][era]   net_cash and delta with that one stress applied
    risk[era]             {"cand", "base"}, each an annual_outcomes() row
    neighbors_ok          adjacent_grid_check()
    budget                minimum allowance for worst-5% outlay; limit is max(baseline outlay, budget) unless max_outlay overrides it
    eras, blocks          the cells to judge, the V1 study's unless given
    stresses_list         the stresses each era must survive, the V1 study's unless given
    require_secondary     False lets a study without a second feed reach CHANGE
    max_ruin_prob         absolute limit on P(ruin), in place of the baseline's
    max_outlay            absolute limit on worst-5% outlay, in place of baseline and budget

    KEEP is decided first, so a failed safety check outranks any gain. A CI that ends below
    delta_min in either era, at either block length, is enough for it. Every test is phrased
    so that NaN fails it, so a missing number can never reach CHANGE.
    """
    eras, blocks, stresses_list = tuple(eras), tuple(blocks), tuple(stresses_list)
    cells = [(era, L, unadj_dev[era][L]) for era in eras for L in blocks]
    if not cells:  # nothing to judge would pass every test below
        raise ValueError("a verdict needs at least one era and one block length")
    keep = [f"{era} L={L}: 90% CI ends below delta_min" for era, L, cell in cells
            if not cell["upper"] >= delta_min]
    for era in eras:
        cand, base = risk[era]["cand"], risk[era]["base"]
        limit = base["p_ruin"] if max_ruin_prob is None else max_ruin_prob
        if not cand["p_ruin"] <= limit:
            excess = "rises" if max_ruin_prob is None else f"exceeds {limit}"
            keep.append(f"{era}: P(ruin) {excess}")
        limit = max(base["worst5_outlay"], budget) if max_outlay is None else max_outlay
        # Half a cent absorbs float noise between two equal sums of cash.
        if not cand["worst5_outlay"] <= limit + 0.005:
            excess = "rises" if max_outlay is None else f"exceeds {limit}"
            keep.append(f"{era}: worst-5% outlay {excess}")
        keep += [f"{era}: fails the {name} stress" for name in stresses_list
                 if not (stresses[name][era]["net_cash"] > 0 and stresses[name][era]["delta"] >= 0)]
    if keep:
        return KEEP, keep

    doubt = [f"{era} L={L}: gain is below delta_min or not significant" for era, L, cell in cells
             if not (cell["mean"] >= delta_min and cell["adj_lower"] > 0)]
    if nt_backadj is not None:
        doubt += [f"{era}: secondary series disagrees" for era in eras if not nt_backadj[era] >= 0]
    elif require_secondary:
        doubt.append("no secondary series confirmation")
    doubt += [] if neighbors_ok else ["adjacent grid check fails"]
    return (INSUFFICIENT, doubt) if doubt else (CHANGE, [])


def _hash(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()


def _verified_rows(raw):
    """Parse the ledger and re-derive every link. Raises ValueError at the first misfit."""
    *lines, tail = raw.split(b"\n")
    if tail:
        raise ValueError("trial ledger ends in a torn row")
    rows, prev = [], "0" * 64
    for seq, line in enumerate(lines):
        row = json.loads(line)
        claimed = row.pop("entry_hash", None)
        if (row.get("seq"), row.get("prev_hash"), _hash(row)) != (seq, prev, claimed):
            raise ValueError(f"trial ledger chain breaks at row {seq}")
        rows.append({**row, "entry_hash": claimed})
        prev = claimed
    return rows


class TrialLedger:
    """Append-only JSONL. Each entry_hash covers its own row and the entry_hash before it.

    A trial is registered before it runs and closed after, failures included. n_trials is
    the running count of closed trials, starting from the prior trials in the genesis row.
    """

    def __init__(self, path=LEDGER):
        self.path = Path(path)

    def seed_prior_trials(self, prior_trials=None):
        """Write genesis row 0 from {source: trials}, PRIOR_TRIALS unless given.

        Once it exists, later calls only return it, whatever they pass.
        """
        prior = PRIOR_TRIALS if prior_trials is None else dict(prior_trials)
        with self._locked() as (rows, append):
            return rows[0] if rows else append(
                status="GENESIS", n_trials=sum(prior.values()), prior_trials=prior)

    def preregister(self, study_id, hypothesis_id, params, dataset_id, git_sha):
        """Record a trial before running it. Returns its trial_id."""
        with self._locked() as (rows, append):
            if not rows:
                raise ValueError("call seed_prior_trials() before the first trial")
            return append(
                status="PRE_REGISTERED", n_trials=rows[-1]["n_trials"],
                trial_id=f"{study_id}-{len(rows):05d}", study_id=study_id,
                hypothesis_id=hypothesis_id, params=params, dataset_id=dataset_id,
                git_sha=git_sha)["trial_id"]

    def complete(self, trial_id, metrics, verdict, status="COMPLETED"):
        """Close a registered trial once, as COMPLETED or FAILED. Both count. Returns the row."""
        if status not in ("COMPLETED", "FAILED"):
            raise ValueError(f"unknown status {status!r}")
        with self._locked() as (rows, append):
            if [r["status"] for r in rows if r.get("trial_id") == trial_id] != ["PRE_REGISTERED"]:
                raise ValueError(f"{trial_id} is not an open trial")
            return append(status=status, n_trials=rows[-1]["n_trials"] + 1,
                          trial_id=trial_id, metrics=metrics, verdict=verdict)

    def verify_chain(self):
        """Re-derive every hash from genesis to tip and return the tip's. Raises if any breaks.

        Pin the returned hash elsewhere, such as in a commit. A chain cannot reveal rows cut
        from its own end.
        """
        with open(self.path, "rb") as f:
            fcntl.flock(f, fcntl.LOCK_SH)
            rows = _verified_rows(f.read())
        if not rows:
            raise ValueError("trial ledger has no genesis row")
        return rows[-1]["entry_hash"]

    @contextmanager
    def _locked(self):
        """The verified rows and an append(), under one lock so parallel runs cannot fork."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a+b", buffering=0) as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            rows = _verified_rows(f.read())

            def append(**fields):
                row = {"seq": len(rows),
                       "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       **fields, "prev_hash": rows[-1]["entry_hash"] if rows else "0" * 64}
                # Hash what a reader will parse: JSON turns numeric keys into strings, which
                # sort differently, and numpy values into plain ones.
                row = json.loads(json.dumps(row, default=lambda value: value.tolist()))
                row["entry_hash"] = _hash(row)
                line = json.dumps(row).encode() + b"\n"
                end = f.seek(0, os.SEEK_END)
                if f.write(line) != len(line):
                    f.truncate(end)
                    raise OSError("trial ledger row did not fit on disk and was rolled back")
                os.fsync(f.fileno())
                return row

            yield rows, append
