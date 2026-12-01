"""One step of the ATS stage-1 pipeline for a strategy: when all its stage-1 optimizer logs are here, run the stage
study and queue the finalists (the stage's choice, a second distinct neighbourhood if the study's top list has one, the
choice of the sets inside the holding family when the stage's choice is outside it (atskeep: the holding switch as the
reference set-up has it and a window of at most ten hours), the choice of the sets that trade only in the cash hours
(atscap; no run of its own when it is a candidate already picked), and the author's reference set-up) right after the
strategy's last stage-1 run.

python3 ats_step.py <ident>      exit 0 = queued, 3 = stage-1 logs not complete yet, anything else = error"""
import fcntl
import os
import sys

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, S + "/opt/lib")
import atscap    # noqa: E402
import atsfinal  # noqa: E402
import atskeep   # noqa: E402
import atsrun    # noqa: E402
import q         # noqa: E402

ident = sys.argv[1]
here, expected = atsfinal.ready(ident)
if here < expected:
    print(f"{ident}: {here}/{expected} stage-1 logs")
    sys.exit(3)
import multi  # noqa: E402
import sel  # noqa: E402
if atsrun.tag(atsrun.entry(ident)) in multi.TAGS:
    multi.normalize(atsrun.tag(atsrun.entry(ident)))
o = atsfinal.stage_study(ident)
best = sel.describe(o["_grids"]["NQ"], int(o["best"]))        # the chosen set, which a tie can put behind the first row (review b09)
extra = {}
for t in (t for t in o["top"] if int(t["i"]) != int(o["best"])):
    diff = [k for k in best if str(t["settings"].get(k)) != str(best[k])]
    if len(diff) >= 2:          # a second neighbourhood: differs from the choice in at least two settings
        extra["s1b"] = int(t["i"])
        break
e = atsrun.entry(ident)
keep_note = ""
if atskeep.switches(e) and not atskeep.in_family(e, atsfinal.settings_of(o, int(o["best"]))["NQ"]):
    try:
        o2, ik = atskeep.restricted(ident)
        extra[atskeep.STAGE] = ik
        keep_note = f"; the choice is outside the holding family, restricted study score {o2['score']:.3f}"
    except ValueError as err:
        keep_note = f"; the choice is outside the holding family, no restricted study: {err}"
# the capacity candidate: the choice of the grid's sets that trade only in the cash hours (atscap)
cap_note = ""
try:
    o3, ic, nfam = atscap.restricted(ident)
    twin = "s1" if ic == int(o["best"]) else next((n for n, i in extra.items() if int(i) == ic), None)
    if twin:
        atscap.note_same(e, atscap.STAGE, twin)
        cap_note = f"; the cash-hours family ({nfam} sets) chooses the set that `{twin}` is"
    else:
        extra[atscap.STAGE] = ic
        cap_note = f"; cash-hours family ({nfam} sets) study score {o3['score']:.3f}"
except Exception as err:      # the capacity candidate must never hold up the strategy's other finalists
    cap_note = f"; no cash-hours candidate: {type(err).__name__}: {err}"
ids = [i for v in atsfinal.stage_ids(e, "s1").values() for i in v]
with open(S + "/opt/.boxlock", "w") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    order = [s["run_id"] for s in q.read()]
    last = max((i for i in ids if i in order), key=order.index, default=None)        # a grid made outside the queue has no place in it (2026-12-01: 94)
    picks, res = atsfinal.add_finalists(ident, extra=extra, after=last)
print(f"{ident}: study score {o['score']:.3f}, picks {picks}, queued (new, total) {res}, after {last}{keep_note}{cap_note}")
