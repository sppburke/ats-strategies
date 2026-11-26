"""Score all predefined readings and log conditional plus full execution outcomes."""
import csv
from itertools import product
from pathlib import Path

from experiment import RUN_INFO, Track
from readings import BASE_D, BASE_M, direction_readings, gate_readings, magnitude_readings

HERE = Path(__file__).resolve().parent
FIELDS = ("conditional","target_permitted","premature","trades","shared_full_fields",
          "execution_f1","exact_prefix","last_exit")


def main():
    tracks = [Track(*spec) for spec in RUN_INFO]
    mag = [dict(magnitude_readings(t)) for t in tracks]
    direction = [dict(direction_readings(t)) for t in tracks]
    gates = [dict(gate_readings(t)) for t in tracks]
    normal_gate = next(iter(gates[0]))
    rows = {}

    def evaluate(m, d, gate=normal_gate):
        key = m,d,gate
        if key not in rows:
            out = tuple(t.summary(t.eligible(energy=ms[m],direction=ds[d],**gs[gate]))
                        for t,ms,ds,gs in zip(tracks,mag,direction,gates))
            rows[key] = out
        return key, rows[key]

    base = evaluate(BASE_M,BASE_D)
    ms = [evaluate(m,BASE_D) for m in mag[0]]
    ds = [evaluate(BASE_M,d) for d in direction[0]]

    def retained_scorers(entries, coordinate):
        # Pair screened formulas from separate coordinate sweeps. A limit on
        # the number of formulas affects workload only, never the entry rule.
        chosen = set()
        for rank in (lambda x: sum(t[0] for t in x[1]),
                     lambda x: sum(t[5] for t in x[1]),
                     lambda x: (min(t[6] for t in x[1]), sum(t[0] for t in x[1]))):
            chosen.update(k[coordinate] for k,_ in sorted(entries,key=rank,reverse=True)[:8])
        return sorted(chosen)

    for m,d in product(retained_scorers(ms,0),retained_scorers(ds,1)):
        evaluate(m,d)
    for gate in gates[0]:
        evaluate(BASE_M,BASE_D,gate)

    # The available reports are the two selection samples. Preserve both
    # opening prefixes and both per-run F1s before ranking on conditional fidelity.
    ranking = lambda row: (sum(r[0] for r in row[1]),sum(r[5] for r in row[1]),
                           min(r[6] for r in row[1]))
    original = base[1]
    viable = [row for row in rows.items()
              if "only" not in row[0][0][0] and "alone" not in row[0][1][0]
              and not row[0][1][0].startswith("OBV gap fraction")
              and all(r[5] >= b[5] and r[6] >= b[6] and r[7] == b[7]
                      for r,b in zip(row[1],original))]
    ranked = sorted(rows.items(),key=ranking,reverse=True)
    with (HERE/"scores.csv").open("w",newline="") as out:
        writer = csv.writer(out)
        writer.writerow(("magnitude","magnitude_smoother","momentum","direction","direction_smoother","guards",
                         *(f"{t.label}_{field}" for t in tracks for field in FIELDS)))
        for (m,d,gate),scores in rows.items():
            writer.writerow((*m,*d,gate,*scores[0],*scores[1]))

    print(f"{len(rows)} complete readings across both runs; "
          f"{len(ms)} magnitude and {len(ds)} direction screens.")
    print("baseline",base)
    print("Best conditional candidates without fidelity constraints")
    for row in ranked[:12]:
        print(row)
    print("Best candidates with fidelity constraints (conditional then execution F1)")
    for row in sorted(viable,key=ranking,reverse=True)[:24]:
        print(row)


if __name__ == "__main__":
    main()
