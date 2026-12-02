"""Queue the stage-1 grids of the ATS strategies of forward-test ranks 10 and later, once their parity runs are here.

For each strategy without saved stage-1 specs: the replica and the Optimized class, both at the reference set-up on
NQ, must have given the same trade list (the parity runs). Then the grids of NQ and ES are generated (their size
depends on the reference run's number of trades) and queued after the last ATS run already in the queue. A parity run
that has a result folder but cannot be used is repeated once under the next id prefix.

python3 ats_later.py        exit 0 = every strategy has specs, 3 = some still wait, 4 = something needs attention"""
import copy
import fcntl
import os
import sys

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, S + "/opt/lib")
import atsrun  # noqa: E402
import parity  # noqa: E402
import q       # noqa: E402

LATER = ("4Enh", "4455", "133", "101v2", "120aEnhJuly", "3EnhFeb", "3EnhJuly", "120aJune", "131", "1Enh", "120bJune", "120cJune")
ATS = ("ats1_", "afin1_", "aref1h_")


def have_specs(e):
    return all(os.path.exists(f"{atsrun.OUT}/{atsrun.tag(e)}_{i}_s1.json") for i in ("NQ", "ES"))


def main():
    wait, bad = 0, 0
    for ident in LATER:
        e = atsrun.entry(ident)
        if have_specs(e):
            continue
        a, b = atsrun.parity_ids(e, "NQ")
        if parity.meta(a) is None or parity.meta(b) is None:
            wait += 1
            print(f"{ident}: parity runs not here ({a if parity.meta(a) is None else b})")
            continue
        broken = [i for i in (a, b) if parity.valid(i) is not None]
        if broken:
            retry = atsrun.parity_retry(e, "NQ")
            with open(S + "/opt/.boxlock", "w") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                master = q.read()
                by_id = {s["run_id"]: s for s in master}
                new = []
                for nxt, cls, _ in retry:
                    old = next((s for s in master if s["strategy_display"] == cls and s["run_id"].startswith("par2")), None)
                    if old is not None and nxt not in by_id:
                        s = copy.deepcopy(old)
                        s["run_id"] = nxt
                        new.append(s)
                if new:
                    q.add(new, front=True)
            wait += 1
            print(f"{ident}: unusable parity run {broken} ({[parity.valid(i) for i in broken]}); repeated as {[s['run_id'] for s in new]}")
            if not new:
                bad += 1
            continue
        same, na, nb = parity.compare(a, b, quiet=True)
        if not same:
            bad += 1
            print(f"{ident}: PARITY DIFFERS: replica {na} trades, Optimized class {nb} ({a}, {b})")
            continue
        specs, total = [], 0
        for inst in ("NQ", "ES"):
            sp, n = atsrun.stage1_specs(e, inst, na)
            atsrun.save_specs(e, inst, sp)
            specs += sp
            total += n
        with open(S + "/opt/.boxlock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            ids = [s["run_id"] for s in q.read()]
            last = [i for i in ids if i.startswith(ATS)]
            res = q.add(specs, after=last[-1] if last else None)
        print(f"{ident}: parity identical ({na} trades); stage 1 = {len(specs)} runs, {total} combinations; queued (new, total) {res}")
    return 4 if bad else (3 if wait else 0)


if __name__ == "__main__":
    sys.exit(main())
