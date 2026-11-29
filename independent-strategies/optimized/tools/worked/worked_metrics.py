"""Statistics on the session cash-flow ledger and constrained integer frontiers."""
from functools import lru_cache

import numpy as np

import capacity


CFG = capacity.P["capacity"]
VOL = CFG["daily_target_vol_fraction"]
D_MAX = CFG["deployment_edge_fraction_max"]
SR_MIN = CFG["minimum_fraction_of_gross_sharpe"]
FRACTIONS = CFG["gross_edge_fraction_levels"]
ANN = CFG["annualization_sessions"]
NAN = float("nan")
TOL = 1e-12  # Inclusive thresholds at floating-point equality.


def divide(a, b):
    return float(a / b) if np.isfinite(a) and np.isfinite(b) and b > 0 else NAN


def _moments(daily):
    if not len(daily) or not np.isfinite(daily).all():
        return NAN, NAN, NAN
    mean = float(daily.mean())
    sd = float(daily.std(ddof=1)) if len(daily) > 1 else NAN
    return mean, sd, divide(np.sqrt(ANN) * mean, sd)


def _condition(missed, unknown):
    if missed:
        return "exit deadline"
    if unknown:
        return "missing data"
    return "feasible"


class Evaluation:
    """Compare fixed schedules on the last contiguous quarter of session dates.

    Returns accrue on mark/settlement dates. Execution counts and costs describe
    the cohort by booked exit date. Warm-up exclusions invalidate full-sample
    point estimates, with a separate conditional calculation for comparison.
    """

    def __init__(self, data, holdout_fraction=.25, *, extra_settlement_sessions=0):
        if not 0 < holdout_fraction <= 1:
            raise ValueError("holdout_fraction must lie in (0,1]")
        if int(extra_settlement_sessions) != extra_settlement_sessions or extra_settlement_sessions < 0:
            raise ValueError("extra_settlement_sessions must be a nonnegative integer")
        self.data = data
        cal = data["cal"]
        self.end = data.get("window_days", len(cal))
        self.cut = self.end - int(np.ceil(self.end * holdout_fraction))
        booked = np.asarray(data["gross_day"])
        self.hold = (booked >= self.cut) & (booked < len(cal))
        self.undated = int(((booked < 0) | (booked >= len(cal))).sum())
        excluded = np.asarray(data["excluded_day"], dtype=int)
        final_opportunity = self.end > 0 and (np.any(booked == self.end-1) or np.any(excluded == self.end-1))
        reserve = max(int(final_opportunity), int(extra_settlement_sessions))
        self.scoring_end = min(len(cal), self.end + reserve)
        ex_held = (excluded >= self.cut) & (excluded < len(cal))
        ex_undated = int(((excluded < 0) | (excluded >= len(cal))).sum())
        self.undated += ex_undated
        self.ex_count = len(excluded)
        early_excluded = excluded[(excluded >= 0) & (excluded < self.cut)]
        self.train_start = int(early_excluded.max()) + 1 if len(early_excluded) else 0
        self.train = (booked >= self.train_start) & (booked < self.cut)
        # An undated record could fall in either range.
        self.ex_held = int(ex_held.sum())
        tv = data["tick_value"]
        known = (excluded >= 0) & (excluded < len(cal))
        self.ex_gross = np.bincount(excluded[known], minlength=len(cal),
                                    weights=np.asarray(data["excluded_gross_ticks"])[known] * tv)
        approx = np.asarray(data.get("approx_day", ()))
        def date(i):
            return cal[i].date().isoformat() if len(cal) else None
        unknown_exit = np.asarray(data.get("exit_unknown", np.zeros(len(booked), bool)))
        unprofiled_exit = np.asarray(data.get("exit_unprofiled", np.zeros(len(booked), bool)))
        self.metadata = {
            "first_session": date(0), "last_session": date(self.end - 1),
            "training_first": date(self.train_start) if self.train_start < self.cut else None,
            "training_last": date(self.cut-1) if self.train_start < self.cut else None,
            "training_initial_sessions_excluded": self.train_start,
            "heldout_first": date(self.cut) if self.cut < len(cal) else None,
            "sessions": self.end, "heldout_sessions": self.end - self.cut,
            "settlement_sessions": self.scoring_end - self.end,
            "accounting_sessions": self.scoring_end, "heldout_accounting_sessions": self.scoring_end - self.cut,
            "accounting_last_session": date(self.scoring_end - 1),
            "raw_trades": len(booked) + self.ex_count, "excluded_trades": self.ex_count,
            "excluded_fills": int(np.sum(data["excluded_fills"])),
            "heldout_intended_trades": int(self.hold.sum() + ex_held.sum()),
            "heldout_excluded_trades": self.ex_held,
            "heldout_excluded_fills": int(np.asarray(data["excluded_fills"])[ex_held].sum()),
            "unassignable_trades": self.undated, "approx_fills": len(approx),
            "unmatched_fills": data.get("unmatched_fills", 0),
            "missing_clock_bars": data.get("missing_clock_bars", 0),
            "retained_unknown_exit_minutes": int(unknown_exit.sum()),
            "retained_unprofiled_exits": int(unprofiled_exit.sum()),
            "heldout_unknown_exit_minutes": int(unknown_exit[self.hold].sum()),
            "heldout_unprofiled_exits": int(unprofiled_exit[self.hold].sum()),
            "retained_unprofiled_exit_dates": [date(i) for i in np.unique(booked[unprofiled_exit]) if i >= 0],
            "heldout_approx_fills": int(((approx >= self.cut) & (approx < len(cal))).sum()),
            "excluded_dates": [date(i) for i in np.unique(excluded[known])],
        }

    def _scored(self, values, end):
        values = np.asarray(values, float)
        if len(values) < self.end:
            raise ValueError("Daily ledger does not cover the original signal calendar")
        if len(values) < end:
            # A fully closed replay can end before the common settlement reserve.
            return np.pad(values, (0, end - len(values)))
        return values[:end]

    def row(self, result, n):
        # Longer tails are provisional until frontier re-scores all designs on their common maximum.
        end = max(self.scoring_end, int(result.get("last_day", -1)) + 1)
        net = self._scored(result["daily_net"], end)
        gross = self._scored(result["daily_gross"], end) + self.ex_gross[:end] * n
        held = self.hold
        hnet, hgross = net[self.cut:], gross[self.cut:]
        unresolved = np.asarray(result["unresolved"], bool)
        status = np.asarray(result.get("status", unresolved.astype(int)))
        dynamic_missing = status == 2
        missing = self.ex_held + self.undated + int(unresolved[held].sum())
        active = np.asarray(result["entered"]) > 0
        late = np.asarray(result["deadline_miss"], bool)
        kind = np.asarray(self.data["xkind"])
        missed_control = np.asarray(result.get("miss_kind", kind))
        missing_net = bool(missing or not np.isfinite(hnet).all())
        priced = bool(held.any() and not missing_net)
        constraint = _condition(np.any(late & held), not priced)
        profit, sd, sr = _moments(hnet) if priced else (NAN,) * 3
        gavg, gsd, gsr = _moments(hgross) if not self.undated else (NAN,) * 3
        intended = n * self.metadata["heldout_intended_trades"]
        entered = int(result["entered"][held].sum())
        actual_stops = np.asarray(result.get("stop_exited", np.where(kind == 2, result["exited"], 0)))
        stopped = held & (actual_stops > 0)
        stopped_lots = int(actual_stops[held].sum())
        stop_durations = np.asarray(result["stop_minutes"])[stopped]
        stop_durations = stop_durations[np.isfinite(stop_durations)]
        costs = {k: divide(np.sum(v[held]), entered) if priced else NAN for k, v in result["costs"].items()}
        opportunity = result["costs"].get("opportunity")
        opportunity_per_intended = divide(opportunity[held].sum(), intended) if opportunity is not None and priced else NAN
        stop_price = np.asarray(result["costs"]["stop_delay"]) + result["costs"]["stop_buffer"]
        train_net = net[self.train_start:self.cut]
        train_mean, _, _ = _moments(train_net)
        train_invalid = self.undated or not np.isfinite(train_mean) or unresolved[self.train].any() or not self.train.any()
        train_ok = not train_invalid and not late[self.train].any()
        conditional_mean, conditional_sd, conditional_sr = _moments(net)
        full_valid = not (self.undated or self.ex_count or unresolved.any())
        if not np.isfinite(conditional_mean):
            full_valid = False
        cum = np.r_[0., np.cumsum(hnet)] if priced else np.array([NAN])
        return {
            "n": int(n), "last_day": end-1, "net_usd_day": profit, "sd_usd_day": sd, "sharpe": sr,
            "gross_usd_day": gavg, "gross_sd_usd_day": gsd, "gross_sharpe": gsr,
            "D": divide(gavg - profit, gavg), "retention": divide(sr, gsr),
            "sharpe_change": sr - gsr, "gross_mean_se_iid": divide(gsd, np.sqrt(len(hgross))),
            "net_mean_se_iid": divide(sd, np.sqrt(len(hnet))),
            "max_drawdown_usd": float(np.max(np.maximum.accumulate(cum) - cum)),
            "worst_day_usd": float(hnet.min()) if priced else NAN,
            "aum": sd / VOL, "gross_aum": gsd / VOL,
            # Includes both execution variance and its covariance with gross trading P&L.
            "net_minus_gross_variance": sd**2 - gsd**2,
            "execution_variance": float(np.var(hnet-hgross, ddof=1)) if priced and len(hnet)>1 else NAN,
            "gross_execution_covariance": (float(np.cov(hgross, hnet-hgross, ddof=1)[0, 1])
                                          if priced and len(hnet)>1 else NAN),
            "trades": int(held.sum()), "entered": entered, "exited": int(result["exited"][held].sum()),
            "unresolved": int(unresolved[held].sum()),
            "unsupported": self.ex_held + int(dynamic_missing[held].sum()),
            "missing_child_features": int(dynamic_missing[held].sum()),
            "terminal_balances": int(((status == 3) & held).sum()),
            "deadline_misses": int((late & held).sum()),
            "late_by_recorded_exit": {name: int((held & late & (kind == i)).sum())
                                     for i, name in enumerate(("market", "session_close", "stop", "target"))},
            "late_by_type": {name: int((held & late & (missed_control == i)).sum())
                             for i, name in enumerate(("market", "session_close", "stop", "target"))},
            "unexecuted_entry_share": divide(intended - entered, intended) if priced else NAN,
            "late_exit_share": divide((held & late).sum(), (held & active).sum()) if priced else NAN,
            "executed_exit_orders": int((active & held).sum()),
            "exit_orders_by_type": {name: int((active & held & (kind == i)).sum())
                                    for i, name in enumerate(("market", "session_close", "stop", "target"))},
            "completed_stops": len(stop_durations), "stopped_lots": stopped_lots,
            "stop_minutes_mean": float(np.mean(stop_durations)) if len(stop_durations) else NAN,
            "stop_minutes_p95": float(np.percentile(stop_durations, 95)) if len(stop_durations) else NAN,
            "cost_ticks": costs, "opportunity_ticks_per_intended": opportunity_per_intended,
            "stop_price_loss_ticks": divide(stop_price[stopped].sum(), stopped_lots) if priced else NAN,
            "stop_execution_loss_ticks": (divide(np.sum(result["costs"]["stop_execution"][stopped]), stopped_lots)
                                         if priced and "stop_execution" in result["costs"] else NAN),
            "feasible": constraint == "feasible", "constraint": constraint,
            "train_net_usd_day": train_mean if not train_invalid else NAN, "train_feasible": bool(train_ok),
            "full_net_usd_day": conditional_mean if full_valid else NAN,
            "full_sd_usd_day": conditional_sd if full_valid else NAN,
            "full_sharpe": conditional_sr if full_valid else NAN,
            "full_supported_net_usd_day": conditional_mean, "full_supported_sd_usd_day": conditional_sd,
            "full_supported_sharpe": conditional_sr,
            "full_gross_usd_day": _moments(gross)[0] if not self.undated else NAN,
            "full_unresolved": int(unresolved.sum()), "full_deadline_misses": int(late.sum()),
            "unresolved_booked_dates": [self.data["cal"][i].date().isoformat() for i in
                                        np.unique(self.data["gross_day"][unresolved]) if i >= 0],
        }

    def levels(self, rows, daily):
        """Rows may include sparse beyond-frontier diagnostics; daily[n] is the full net ledger."""
        ordered = sorted(rows, key=lambda r: r["n"])
        feasible, failure = [], None
        for n, row in enumerate(ordered, 1):
            if n != row["n"]:
                raise ValueError(f"Missing integer {n} before a feasibility failure")
            if not row["feasible"]:
                failure = row
                break
            feasible.append(row)
        k = len(feasible)
        unknown = failure is not None and failure["constraint"] == "missing data"
        bound = failure["constraint"] if failure else "search ceiling"
        best = max([{"n": 0, "net_usd_day": 0.}, *feasible], key=lambda row: row["net_usd_day"])["n"]
        deploy = _prefix([_deploys(r) for r in feasible])
        if failure and not k and failure["constraint"] == "missing data":
            deploy = NAN
        if feasible and np.isnan(deploy):
            bound_ratio = "undefined gross or risk denominator"
        else:
            bound_ratio = "pass" if deploy == k else "D, retention or profit"
        if unknown and deploy == k:
            deploy = NAN
        def aum(n):
            return NAN if not np.isfinite(n) else (feasible[int(n) - 1]["aum"] if n > 0 else 0.)
        bands, strict = self._bootstrap(ordered, k, daily)
        if unknown and strict == k:
            strict = NAN
        crossings = {}
        for limit in FRACTIONS:
            ratios = np.array([r["D"] for r in feasible])
            reaches = np.flatnonzero(ratios >= limit-TOL)
            last = _prefix(np.where(np.isfinite(ratios), ratios <= limit+TOL, np.nan))
            crossings[str(limit)] = {
                "first_at_or_above": int(reaches[0]) + 1 if len(reaches) else NAN,
                "last_at_or_below": last if not (unknown and last == k) else NAN,
            }
        return {"n_profit": NAN if unknown else best, "max_feasible": NAN if unknown else k,
                "proven_feasible_prefix": k, "deployment": deploy, "strict_deployment": strict,
                "aum_profit": NAN if unknown else aum(best), "aum_feasible": NAN if unknown else aum(k),
                "aum_deployment": aum(deploy), "aum_strict_deployment": aum(strict),
                "bound": bound, "deployment_bound": bound_ratio,
                "first_failure": failure["n"] if failure else NAN,
                "boundary": failure is None, "profit_at_boundary": failure is None and k > 0 and best == k,
                "thresholds": crossings, "uncertainty": bands}

    def _bootstrap(self, rows, k, daily):
        """Paired moving-block draws, conditioning all sizes on the observed hard execution cap."""
        priced = [r for r in rows if np.isfinite(r["net_usd_day"]) and r["n"] in daily]
        if not priced:
            return {}, 0 if not k else NAN
        end = max(r["last_day"]+1 for r in priced)
        nday = end - self.cut
        if nday < CFG["paired_bootstrap_block_sessions"]:
            return {}, 0 if not k else NAN
        weights = _weights(nday)
        net = np.column_stack([self._scored(daily[r["n"]], end)[self.cut:] for r in priced])
        gross = np.bincount(self.data["gross_day"][self.hold] - self.cut,
                            weights=self.data["gross_ticks"][self.hold] * self.data["tick_value"],
                            minlength=nday)
        def moments(x):
            # einsum avoids machine-dependent BLAS threading for these small matrices.
            avg = np.einsum("ij,jk->ik", weights, x) / nday
            second = np.einsum("ij,jk->ik", weights, x*x) / nday
            sd = np.sqrt(np.maximum(second - avg**2, 0.) * nday / (nday - 1))
            return avg, sd
        gavg, gsd = moments(gross[:, None])
        avg, sd = moments(net)
        sizes = np.array([r["n"] for r in priced])
        with np.errstate(invalid="ignore", divide="ignore"):
            d = 1 - avg / (gavg * sizes)
            sr = np.sqrt(ANN) * avg / sd
            ret = sr * gsd / (np.sqrt(ANN) * gavg)
        good = (gavg > 0) & (gsd > 0) & (sd > 0) & np.isfinite(ret)
        d = np.where(gavg > 0, d, np.inf)
        ret = np.where(good, ret, -np.inf)
        draw_deploy = np.logical_and.accumulate(((avg > 0) & (d <= D_MAX+TOL) & (ret >= SR_MIN-TOL))[:, :k], axis=1).sum(axis=1)
        draw_profit = np.argmax(np.column_stack([np.zeros(len(avg)), avg[:, :k]]), axis=1)
        def band(values):
            # Nearest rank handles +/- infinity from draws with invalid ratio denominators.
            pair = np.quantile(values, [.05, .95], method="inverted_cdf", axis=0)
            return np.where(np.isfinite(pair), pair, np.nan)
        db, rb, sb, ab, vb = map(band, (d, ret, sr, avg, sd))
        gb = band(gavg[:, 0])
        for i, row in enumerate(priced):
            row["bands"] = {name: arr[:, i].tolist() for name, arr in
                            (("D", db), ("retention", rb), ("sharpe", sb),
                             ("net_usd_day", ab), ("sd_usd_day", vb))}
            row["bands"]["gross_usd_day"] = (gb * row["n"]).tolist()
        strict = _prefix(((db[1] <= D_MAX+TOL) & (rb[0] >= SR_MIN-TOL) &
                          np.equal([_deploys(r) for r in priced], True))[:k])
        return {"replicates": weights.shape[0], "block_sessions": CFG["paired_bootstrap_block_sessions"],
                "gross_positive_draw_share": float(np.mean(gavg > 0)), "deployment": band(draw_deploy).tolist(),
                "n_profit": band(draw_profit).tolist(), "threshold_last": {
                    str(limit): band(np.logical_and.accumulate(d[:, :k] <= limit+TOL, axis=1).sum(axis=1)).tolist()
                    for limit in FRACTIONS}}, strict


def _deploys(row):
    if row["net_usd_day"] <= 0:
        return False
    if not np.isfinite([row["D"], row["retention"]]).all():
        return NAN
    return row["D"] <= D_MAX+TOL and row["retention"] >= SR_MIN-TOL


def _prefix(passes):
    for i, value in enumerate(passes):
        if not np.isfinite(value):
            return NAN
        if not value:
            return i
    return len(passes)


@lru_cache(maxsize=8)
def _weights(nday):
    # Counts are sufficient for sums/variances; draw the same sessions for every N, T and scenario.
    reps, block = CFG["paired_bootstrap_replicates"], CFG["paired_bootstrap_block_sessions"]
    rng = np.random.default_rng(20261128)
    starts = rng.integers(0, nday - block + 1, size=(reps, (nday + block - 1) // block))
    days = (starts[:, :, None] + np.arange(block)).reshape(reps, -1)[:, :nday]
    bins = (np.arange(reps)[:, None] * nday + days).ravel()
    return np.bincount(bins, minlength=reps*nday).reshape(reps, nday).astype(float)
