"""Capacity summary of one ordinary run (one strategy, one instrument) from capacity.py's immediate-execution model.

summary(run_id) -> dict: per scenario the curve at a few sizes, the size with the largest net USD/day (searched over
every integer), the largest sizes that keep 90% and two thirds of the one-contract net Sharpe ratio, the largest size
at which at most 10% of entries and of market/stop exits exceed the model's participation limit, and the capital each
carries at 0.5% daily volatility. Model output under the model's assumptions; nothing here is measured from real fills."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import capacity  # noqa: E402

SHOW = (1, 2, 5, 10, 20, 50, 100)
SCEN = (("sel", 1.0), ("sel", 0.5), ("base", 1.0))


def summary(run_id, scenarios=SCEN, top=150):
    out = {}
    for sc, ys in scenarios:
        cv, tr = capacity.curve(run_id, sc, sizes=SHOW, yscale=ys)
        row = cv.attrs["_row_at_size"]
        rows = {int(r["N"]): r for r in cv.to_dict("records")}
        best_n, best, part = 0, 0.0, 0
        keep = {0.9: 0, 2 / 3: 0}
        open_ = {0.9: True, 2 / 3: True}
        part_open = True
        profit_known = True
        s1 = rows[1]["sharpe"]
        n, misses = 1, 0
        while n <= top and (misses < 8 or part_open or any(open_.values())):
            r = rows.get(n) or row(n)
            rows[n] = r
            u = r["usd/day"]
            if not np.isfinite(u):
                profit_known = False
            if np.isfinite(u) and u > best:
                best_n, best, misses = n, u, 0
            else:
                misses += 1
            for f in keep:
                if not open_[f]:
                    continue
                if not r["priced_trades"] or not rows[1]["priced_trades"]:
                    open_[f] = False
                elif not np.isfinite(s1) or not np.isfinite(r["sharpe"]):
                    keep[f], open_[f] = np.nan, False
                elif s1 > 0 and r["sharpe"] >= f * s1:
                    keep[f] = n
                else:
                    open_[f] = False
            if part_open:
                shares = (r["entry>cap"], r["exit>cap"])
                # The visible sample can have a diagnostic profit optimum even
                # when the position could not be flattened at this size.
                if r["unresolved trades"] or not r["priced_trades"] or any(share > 0.10 for share in shares):
                    part_open = False
                elif not np.isfinite(shares).all():
                    part, part_open = np.nan, False
                else:
                    part = n
            n += 1
        if not profit_known:
            best_n = best = np.nan
        one = rows[1]
        name = sc if ys == 1.0 else f"{sc} x{ys:g}"

        def at(k, field):
            if not np.isfinite(k):
                return np.nan
            return rows[k][field] if k else 0.0
        fields = ("N", "cost/trade", "net/trade", "usd/day", "sd/day", "sharpe", "cost/gross", "fills>cap", "aum")
        out[name] = {
            "curve": [{k: rows[n][k] for k in fields + capacity.COUNT_FIELDS} for n in SHOW],
            "gross/trade": one["gross/trade"], "gross sharpe": one["gross sharpe"], "trades": one["trades"],
            "one": {k: one[k] for k in ("usd/day", "sd/day", "sharpe", "cost/trade", "net/trade", "aum") + capacity.COUNT_FIELDS},
            **{k: one[k] for k in capacity.COUNT_FIELDS},
            "counts at N_profit": {k: at(best_n, k) for k in capacity.COUNT_FIELDS},
            "N_profit": best_n, "usd/day at N_profit": best, "aum at N_profit": at(best_n, "aum"), "sharpe at N_profit": at(best_n, "sharpe"),
            "N90": keep[0.9], "usd/day at N90": at(keep[0.9], "usd/day"), "aum at N90": at(keep[0.9], "aum"), "sharpe at N90": at(keep[0.9], "sharpe"),
            "N67": keep[2 / 3], "usd/day at N67": at(keep[2 / 3], "usd/day"), "aum at N67": at(keep[2 / 3], "aum"), "sharpe at N67": at(keep[2 / 3], "sharpe"),
            "N participation": part, "aum at N participation": at(part, "aum"), "usd/day at N participation": at(part, "usd/day"),
            "break-even extra slippage per side (ticks)": one["net/trade"] / 2 if np.isfinite(one["net/trade"]) else float("nan"),
            "searched to": n - 1,
        }
    return out


def text(run_id, s=None):
    s = s or summary(run_id)
    L = [f"capacity model, immediate execution: {run_id}"]
    for name, d in s.items():
        L.append(f"  [{name}] gross {d['gross/trade']:.1f} ticks/trade, {d['trades']} trades; break-even extra slippage {d['break-even extra slippage per side (ticks)']:.1f} ticks per side")
        L.append("    N: " + "  ".join(f"{int(r['N'])}: ${r['usd/day']:.0f}/day S {r['sharpe']:.2f} cost {r['cost/gross']:.0%} over-limit {r['fills>cap']:.0%}" for r in d["curve"]))
        L.append(f"    most net USD/day at N={d['N_profit']} (${d['usd/day at N_profit']:.0f}/day, Sharpe {d['sharpe at N_profit']:.2f}, carries ${d['aum at N_profit']:,.0f}); "
                 f"90% of the one-contract Sharpe kept up to N={d['N90']} (${d['usd/day at N90']:.0f}/day, carries ${d['aum at N90']:,.0f}); "
                 f"two thirds kept up to N={d['N67']} (${d['usd/day at N67']:.0f}/day, carries ${d['aum at N67']:,.0f}); "
                 f"within the participation limit up to N={d['N participation']} (carries ${d['aum at N participation']:,.0f})")
    return "\n".join(L)


if __name__ == "__main__":
    for rid in sys.argv[1:]:
        print(text(rid))
