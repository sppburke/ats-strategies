"""Score candidate mappings of a prior bar's letter to its next grade."""
import json
from collections import Counter, defaultdict
from math import atanh, tanh
from pathlib import Path

from reference import TICK, captures, load_oracle, tape


def main():
    runs = captures()
    data = tape([run for run in runs if run.name == "at_v1_keyed"])
    results = {}
    for run in runs:
        cfg = run.settings
        counts = Counter()
        votes = defaultdict(Counter)
        rows = load_oracle(run)
        # Use the previous recorded score only for this recurrence identity test.
        # Propagate its full rounding interval before judging the next score.
        for prior, current in zip(rows, rows[1:]):
            y, z = float(prior["score"]), float(current["score"])
            for scale_op in ("divide", "multiply"):
                scale = cfg.arg_scale if scale_op == "divide" else 1 / cfg.arg_scale
                lo, hi = [atanh((y + offset) / 100) * scale * cfg.arg_decay for offset in (-0.005, 0.005)]
                for half in (0, 0.5, 1):
                    mapping = {"B": 1, "S": -1, "b": half, "s": -half, "^": 0, "": 0}
                    for position, row in (("prior", prior), ("current", current)):
                        for rec in ("decay old, add new", "decay old and new", "EMA"):
                            weight = {"decay old, add new": 1, "decay old and new": cfg.arg_decay,
                                      "EMA": 1 - cfg.arg_decay}[rec]
                            vote = mapping[row["barString"]] * weight
                            a, b = [tanh((x + vote) / scale) * 100 for x in (lo, hi)]
                            counts[f"{position}, {scale_op}, weak {half}, {rec}"] += a <= z + 0.005 and b >= z - 0.005
            votes[prior["barString"]][round(atanh(z / 100) * cfg.arg_scale -
                                                cfg.arg_decay * atanh(y / 100) * cfg.arg_scale, 2)] += 1
        results[run.name] = {"pairs": len(rows)-1, "checks": dict(counts), "decoded": votes}
    Path("analysis/argument_readings.json").write_text(json.dumps(results, indent=2) + "\n")

    run = next(run for run in runs if run.name == "at_v1_keyed")
    bars, _ = data[run.name]
    variants = [load_oracle(r) for r in runs if r.name in ("at_v1_keyed", "at_v1_step150", "at_v1_stept3")]
    for rows in zip(*variants):
        row = rows[0]
        i = int(row["barIdx"]) - 1
        b, p = bars[i], bars[i - 1]
        if i < 100:
            print(i, *[(s["barString"], s["score"]) for s in rows], b.delta,
                  int((b.close - b.open) / TICK), int((b.close - p.close) / TICK),
                  row["closeLoc"], row["setup"])
    

if __name__ == "__main__":
    main()
