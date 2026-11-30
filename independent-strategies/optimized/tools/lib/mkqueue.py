"""Build Strategy Analyzer optimizer specs (see win/optrun.py) from a grid: {setting: value or list of values}."""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import props  # noqa: E402

INSTR = {  # contract to select, first date with data in the store (checked 2026-11-28), last common date
    "NQ": ("NQ 12-26", "01/02/2019"), "MNQ": ("MNQ 12-26", "05/06/2019"),
    "ES": ("ES 12-26", "01/02/2019"), "MES": ("MES 12-26", "12/01/2021"),
}
TO = "11/13/2026"


def fmt(v):
    if isinstance(v, bool):
        return "True" if v else "False"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        v = float(v)
        if v == int(v):
            return str(int(v))
        # ten decimals remove floating-point noise from computed values (0.1 + 0.2); a literal that really has more
        # digits (the AI Generate classes: 40.800000000032) is written in full, so a run at "the default" is at the default
        r = round(v, 10)
        return repr(r) if abs(v - r) <= 1e-13 * max(1.0, abs(v)) else repr(v)
    return str(v)


def as_bool(v):
    """A boolean given as a bool or as the text True/False (any case); anything else is an error ("False" is truthy)."""
    if isinstance(v, bool) or type(v).__name__ in ("bool_", "bool"):
        return bool(v)
    if isinstance(v, str) and v.strip().lower() in ("true", "false"):
        return v.strip().lower() == "true"
    raise ValueError(f"not a boolean: {v!r}")


def is_arith(vals):
    if len(vals) < 3:
        return True
    d = vals[1] - vals[0]
    return all(abs((vals[i + 1] - vals[i]) - d) < 1e-9 * max(1.0, abs(d)) for i in range(len(vals) - 1))


def progressions(vals):
    """Split a sorted list of numbers into the fewest runs of equal step (greedy)."""
    vals = sorted(vals)
    out, i = [], 0
    while i < len(vals):
        j = i + 1
        if j < len(vals):
            d = vals[j] - vals[i]
            while j + 1 < len(vals) and abs((vals[j + 1] - vals[j]) - d) < 1e-9 * max(1.0, abs(d)):
                j += 1
            out.append(vals[i:j + 1])
            i = j + 1
        else:
            out.append([vals[i]])
            i += 1
    return out


def range_text(vals, typ):
    vals = sorted(vals)
    if len(vals) == 1:
        return f"{fmt(vals[0])};{fmt(vals[0])};1"
    inc = vals[1] - vals[0]
    top = vals[-1]
    if typ == "double":
        top = round(top + inc / 100.0, 10)   # a hair above the last value: no step lost to floating-point addition
        inc = round(inc, 10)
    return f"{fmt(vals[0])};{fmt(top)};{fmt(inc)}"


def parse_all(source):
    """Settings of a class: source is one file, or several (base class first)."""
    files = [source] if isinstance(source, str) else list(source)
    out = []
    for f in files:
        out += props.parse(f)
    names = [p["name"] for p in out]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        raise ValueError(f"settings defined twice: {sorted(dup)}")
    return out


def backtest(run_id, cls, source, instrument, bar_value, values=None, date_from=None, date_to=None, extra=None):
    """An ordinary Strategy Analyzer run (Backtest mode, trades dumped) with every setting given."""
    values = dict(values or {})
    plist = parse_all(source)
    unknown = [k for k in values if k not in [p["name"] for p in plist]]
    if unknown:
        raise ValueError(f"{cls}: names not in the class: {unknown}")
    params = {}
    for p in plist:
        v = values.get(p["name"], p["default"])
        if v is None:
            raise ValueError(f"{cls}: no value for {p['name']}")
        params[p["name"]] = as_bool(v) if p["type"] == "bool" else fmt(v)
    sym, first = INSTR[instrument]
    s = {"run_id": run_id, "strategy_display": cls, "instrument": sym, "bar_type": "Minute", "bar_value": bar_value,
         "from": date_from or first, "to": date_to or TO, "trading_hours": "<Use instrument settings>",
         "fill_resolution": "Standard", "params_required": sorted(params), "params": params}
    s.update(extra or {})
    return s


def specs(run_prefix, cls, source, instrument, bar_value, grid, date_from=None, date_to=None, extra=None):
    """One spec per combination of the irregular value lists; returns (specs, total iterations)."""
    plist = parse_all(source)
    names = [p["name"] for p in plist]
    unknown = [k for k in grid if k not in names]
    if unknown:
        raise ValueError(f"{cls}: grid names not in the class: {unknown}")
    fixed, axes, bool_display = {}, [], {}
    for p in plist:
        v = grid.get(p["name"], p["default"])
        if v is None:
            raise ValueError(f"{cls}: no value for {p['name']}")
        vals = list(v) if isinstance(v, (list, tuple)) else [v]
        if p["type"] == "bool":
            bool_display[p["name"]] = p["display"]
            u = sorted(set(as_bool(x) for x in vals))
            fixed[p["name"]] = ("Optimize", 2) if len(u) == 2 else (fmt(u[0]), 1)
        elif p["type"] in ("int", "double"):
            vals = sorted(set(float(x) if p["type"] == "double" else int(x) for x in vals))
            parts = progressions(vals) if not is_arith(vals) else [vals]
            if len(parts) == 1:
                fixed[p["name"]] = (range_text(vals, p["type"]), len(vals))
            else:
                axes.append((p["name"], [(range_text(q, p["type"]), len(q)) for q in parts]))
        else:
            if len(vals) != 1:
                raise ValueError(f"{cls}: {p['name']} ({p['type']}) cannot be varied by the optimizer; give one value")
            fixed[p["name"]] = (fmt(vals[0]), 1)
    sym, first = INSTR[instrument]
    out, total = [], 0
    combos = list(itertools.product(*[a[1] for a in axes])) if axes else [()]
    for k, combo in enumerate(combos):
        params = {n: t for n, (t, _) in fixed.items()}
        count = 1
        for _, c in fixed.values():
            count *= c
        for (name, _), (text, c) in zip(axes, combo):
            params[name] = text
            count *= c
        rid = run_prefix if len(combos) == 1 else f"{run_prefix}_p{k + 1:02d}"
        s = {"run_id": rid, "backtest_type": "Optimize", "strategy_display": cls, "instrument": sym,
             "bar_type": "Minute", "bar_value": bar_value, "from": date_from or first, "to": date_to or TO,
             "params": params, "bool_display": bool_display, "expected_iterations": count}
        s.update(extra or {})
        out.append(s)
        total += count
    return out, total
