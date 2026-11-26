"""Score footprint value-area conventions at the 70% volume boundary."""
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from reference import TICK, captures, load_oracle, tape


def main():
    runs = [r for r in captures() if r.name in ("at_v1_keyed","at_v1_oct","at_v1_prof50","at_v1_t1000")]
    data = tape(runs)
    output = {}
    details = {}
    for run in runs:
        bars, ladders = data[run.name]
        n = run.settings.profile_bars
        tally = Counter()
        ladders_held = Counter()
        rows = {int(row["barIdx"])-1:row for row in load_oracle(run)}
        problems = []
        for i,b in enumerate(bars):
            if i > 0:
                for p,v1,v2 in ladders[bars[i-1].id]:
                    if v1+v2:
                        ladders_held[p] += v1+v2
            if i > n:
                for p,v1,v2 in ladders[bars[i-n-1].id]:
                    if v1+v2:
                        ladders_held[p] -= v1+v2
                        if not ladders_held[p]:
                            del ladders_held[p]
            row = rows.get(i)
            if row is None:
                continue
            want = int(row["valuePos"])
            if i < n+1:
                continue
            groups = defaultdict(list)
            for p,v in ladders_held.items():
                groups[v].append(p)
            total = sum(ladders_held.values())
            for reach in ("at least", "strictly exceeds", "at least floor", "at least rounded", "floor plus one"):
                if reach == "at least":
                    target = (7*total+9)//10
                elif reach in ("strictly exceeds","floor plus one"):
                    target = 7*total//10+1
                elif reach == "at least floor":
                    target = 7*total//10
                else:
                    target = (7*total+5)//10
                covered = 0
                included = []
                for v in sorted(groups, reverse=True):
                    possible = covered+v*len(groups[v])
                    if possible >= target:
                        tied = set(groups[v])
                        count = (target-covered+v-1)//v
                        break
                    included.extend(groups[v])
                    covered = possible

                orderings = {
                    "price ascending": sorted(tied), "price descending": sorted(tied, reverse=True),
                    "attach all cutoff ties": sorted(tied), "skip all cutoff ties": [],
                    "persistent volume dictionary insertion": [p for p in groups[v]],
                }
                if len(tied) > 1:
                    for bars_backwards, prices_backwards, include_zero in product((False,True),repeat=3):
                        ordered = []
                        remaining = set(tied)
                        past = bars[i-n:i]
                        for pbar in reversed(past) if bars_backwards else past:
                            levels = ladders[pbar.id]
                            for price,bid,ask in reversed(levels) if prices_backwards else levels:
                                if price in remaining and (bid+ask or include_zero):
                                    remaining.remove(price)
                                    ordered.append(price)
                            if not remaining:
                                break
                        orderings[f"{'newest' if bars_backwards else 'oldest'} first, {'descending' if prices_backwards else 'ascending'} prices, {'with' if include_zero else 'without'} zero entries"] = ordered
                else:
                    for bars_backwards, prices_backwards, include_zero in product((False,True),repeat=3):
                        orderings[f"{'newest' if bars_backwards else 'oldest'} first, {'descending' if prices_backwards else 'ascending'} prices, {'with' if include_zero else 'without'} zero entries"] = list(tied)

                for tie, order in orderings.items():
                    region = included + (order if tie.startswith("attach") else order[:count])
                    if not region:
                        continue
                    lo,hi = min(region)*TICK,max(region)*TICK
                    for inclusive in (False,True):
                        value = 1 if (b.close>=hi if inclusive else b.close>hi) else -1 if (b.close<=lo if inclusive else b.close<lo) else 0
                        label = f"{reach}, {tie}, {'inclusive' if inclusive else 'strict'} edges"
                        tally["valuePos | "+label] += value == want
                        if reach=="at least" and tie=="price ascending" and not inclusive and value!=want:
                            problems.append({"barIdx":i+1,"close":b.close,"bounds":[lo,hi],
                                             "keyed":want,"reading":value,"cutoff_volume":v,
                                             "tied_levels":sorted(tied),"included_ties":count,
                                             "target_minus_prior_volume":target-covered})
        output[run.name]=dict(sorted(tally.items()))
        details[run.name]=problems
    Path("analysis/tie_readings.json").write_text(json.dumps(output,indent=2)+"\n")
    Path("analysis/tie_observations.json").write_text(json.dumps(details,indent=2)+"\n")


if __name__ == "__main__":
    main()
