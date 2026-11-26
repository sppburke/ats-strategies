"""Check stated absorption, exhaustion, and value-area readings without training."""
import json
from collections import Counter
from itertools import product
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape


def main():
    runs = [r for r in captures() if r.name in ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_setup10",
                                                "at_v1_prof50", "at_v2_keyed", "at_v2_oct")]
    data = tape(runs)
    result = {}
    observations = {}
    for run in runs:
        bars, ladders = data[run.name]
        cfg = run.settings
        counts = Counter()
        observed = Counter()
        examples = {}
        for row in load_oracle(run):
            i = int(row["barIdx"]) - 1
            b, p = bars[i], bars[i-1]
            z = float(row["vwapDist"])
            close_side, body_side, delta_side = sign(b.close-p.close), sign(b.close-b.open), sign(b.delta)
            absorb = int(row["absorb"])
            actual_setup = row["setup"]
            actual_value = int(row["valuePos"])
            if absorb:
                observed["absorb events"] += 1
                observed["absorb agrees with close midpoint"] += sign(b.location-0.5) == absorb
                observed["absorb agrees with candle body"] += body_side == absorb
                observed["absorb agrees with delta opposition"] += delta_side == -absorb
                observed["absorb agrees with close displacement"] += close_side == absorb
                observed["absorb abs delta share at least one tenth"] += abs(b.delta_share) >= 0.10
                observed["absorb abs delta share at least three tenths"] += abs(b.delta_share) >= 0.30
                observed["absorption outer two fifths"] += (b.location >= 0.60 if absorb > 0 else b.location <= 0.40)
                observed["absorption outer three tenths"] += (b.location >= 0.70 if absorb > 0 else b.location <= 0.30)
            if actual_setup:
                side = -1 if actual_setup == "TOP" else 1
                observed["setup events"] += 1
                observed["setup close midpoint"] += sign(b.location-0.5) == side
                observed["setup close direction"] += close_side == side
                observed["setup body direction"] += body_side == side
                observed["setup delta direction"] += delta_side == side
                observed["setup delta momentum"] += sign(b.delta-p.delta) == side
                observed["setup close or delta direction"] += side in (close_side, delta_side)
                observed["setup close or exhaustion near midpoint"] += close_side == side or sign(b.location-0.5) == side
                observed["setup close or delta or absorption direction"] += side in (close_side, delta_side, absorb)
                observed["setup close or opposite divergence"] += close_side == side or -int(row["diverge"]) == side
                for j in range(3):
                    candidate = bars[i-j]
                    prior = bars[i-j-cfg.setup_lookback:i-j]
                    hi, lo = max(x.high for x in prior), min(x.low for x in prior)
                    observed[f"setup lag {j} at strict extreme"] += candidate.high > hi if side < 0 else candidate.low < lo
                    observed[f"setup lag {j} at inclusive extreme"] += candidate.high >= hi if side < 0 else candidate.low <= lo
                if i < 115:
                    examples[i+1] = {"setup": actual_setup, "high": b.high, "low": b.low, "range": b.high-b.low,
                                     "close": b.close, "loc": b.location, "close_dir": close_side,
                                     "body_dir": body_side, "delta": b.delta, "prior_delta": p.delta,
                                     "diverge": row["diverge"], "absorb": absorb, "history": [
                                         [x.high, x.low, x.close, x.delta] for x in bars[i-cfg.setup_lookback:i]]}
            if actual_value:
                observed["value events"] += 1
                observed["value agrees with distance sign"] += sign(z) == actual_value
                observed["value agrees with closes outside previous range"] += b.close > p.high if actual_value > 0 else b.close < p.low
                observed["value agrees with close midpoint"] += sign(b.location-.5) == actual_value
                observed["value abs distance >= 1"] += abs(z) >= 1
                observed["value abs distance >= 1.5"] += abs(z) >= 1.5
                observed["value abs distance >= 2"] += abs(z) >= 2

            # Panel-visible fractions: 80%, 60%, 20% (post), half; the
            # Window 10 and three same-side levels suggest tenth units.
            for share, loc, pressure, inclusive in product(
                    (0.10, 0.20, 0.30, 0.60, 0.80), (0.5, 0.6, 0.7, 0.8),
                    ("location", "location and body", "location and close"), (False, True)):
                side = -delta_side
                size = abs(b.delta_share)
                good = size >= share if inclusive else size > share
                tail = b.location if side > 0 else 1-b.location
                good &= tail >= loc if inclusive else tail > loc
                if pressure == "location and body":
                    good &= body_side == side
                elif pressure == "location and close":
                    good &= close_side == side
                counts[f"absorb | {share} delta share, {loc} {pressure}, {'inclusive' if inclusive else 'strict'}"] += absorb == (side if good else 0)
            counts["absorb | neutral"] += absorb == 0
            counts["setup | empty"] += not actual_setup
            counts["valuePos | neutral"] += actual_value == 0

        result[run.name] = dict(sorted(counts.items()))
        observations[run.name] = {"counts": observed, "setup examples": examples}
    Path("analysis/classification_readings.json").write_text(json.dumps(result, indent=2) + "\n")
    Path("analysis/classification_observations.json").write_text(json.dumps(observations, indent=2) + "\n")


if __name__ == "__main__":
    main()
