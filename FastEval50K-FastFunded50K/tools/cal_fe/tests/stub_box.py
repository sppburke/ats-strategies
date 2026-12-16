#!/usr/bin/env python3
"""Stub of the box for test_watch_e2e.sh: answers the watch's state reads (sr) and account views (tf) from a scripted sequence,
with box times taken from the real clock (so freshness checks behave as on the box) and real v40 order names, roles and prices."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_cal_eval import tf, sr, ENTRY_X, EXIT_X, STOP, TARGET

td, kind = sys.argv[1], sys.argv[2]
sc = open(os.path.join(td, "scenario")).read().strip()
cnt_f = os.path.join(td, "count_" + kind)
n = int(open(cnt_f).read()) if os.path.exists(cnt_f) else 0
open(cnt_f, "w").write(str(n + 1))
et = open(os.path.join(td, "entry_time.txt")).read().strip()
u = dt.datetime.now(dt.timezone.utc)
iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
times = dict(bnow=iso(u - dt.timedelta(seconds=7)), bnow2=iso(u), d1=iso(u - dt.timedelta(seconds=8)), d2=iso(u - dt.timedelta(seconds=1)))
entry = dict(ENTRY_X, Time=et)
exit_ = dict(EXIT_X, Time=et)
held = os.path.exists(os.path.join(td, "hold_called"))
if kind == "sr":
    if held:
        kw = dict(held="True", manual="True")
    elif sc == "normal":
        kw = [dict(), dict(rec="True"), dict(rec="True"), dict(held="True", rec="True")][min(n, 3)]
    else:
        kw = dict()
    sys.stdout.write(sr(**dict(times, **kw)))
else:
    if sc == "normal":
        seq = [dict(), dict(pos=[{}], orders=[STOP, TARGET], new_execs=[entry]), dict(new_execs=[entry, exit_], cash=50568.04)]
        sys.stdout.write(tf(**seq[min(n, len(seq) - 1)]))
    else:
        sys.stdout.write(tf())
