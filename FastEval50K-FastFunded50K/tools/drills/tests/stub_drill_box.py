#!/usr/bin/env python3
"""Stub box responder for test_drill_watch_e2e.sh: answers sr and tf calls using real-clock UTC timestamps."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_drill_eval import tf, sr, ENTRY_L, STOP_L, TARGET_L, SIG_L, ORDER_BASE

td, kind = sys.argv[1], sys.argv[2]
sc = open(os.path.join(td, "scenario")).read().strip()
cnt_f = os.path.join(td, "count_" + kind)
n = int(open(cnt_f).read()) if os.path.exists(cnt_f) else 0
open(cnt_f, "w").write(str(n + 1))
et = open(os.path.join(td, "entry_time.txt")).read().strip()
clock = os.path.join(td,"clock")
u=dt.datetime.fromisoformat("2026-12-16T"+open(clock).read().strip())+dt.timedelta(hours=6)
iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
times = dict(bnow=iso(u - dt.timedelta(seconds=7)), bnow2=iso(u), d1=iso(u - dt.timedelta(seconds=8)), d2=iso(u - dt.timedelta(seconds=1)))
entry = dict(ENTRY_L, Time=et)
held = os.path.exists(os.path.join(td, "hold_called"))
fault_ended = os.path.exists(os.path.join(td, "run", "fault_ended.txt"))

if kind == "sr":
    if sc=="d1_open" and os.path.exists(os.path.join(td,"run","fault_started.txt")) and not held:
        kw=dict(held="True",rec="True",sig=SIG_L)
    elif held:
        kw = dict(held="True", manual="True", rec="True", sig=SIG_L)
    elif sc in ("d2_open","d2_timeout") and fault_ended:
        # Frozen heartbeat after D2 NinjaTrader restart
        kw = dict(d1=iso(u - dt.timedelta(seconds=40)), d2=iso(u - dt.timedelta(seconds=40)), rec="True", sig=SIG_L)
    elif sc in ("d1_open", "d2_open","d2_timeout"):
        kw = dict(held="True" if (sc == "d1_open" and fault_ended) else "False", rec="True" if n >= 1 else "False", sig=SIG_L if n >= 1 else None)
    else:
        kw = dict()
    sys.stdout.write(sr(**dict(times, **kw)).replace("2026-12-19","2026-12-17"))
else:
    if sc in ("d1_open", "d2_open","d2_timeout"):
        if n == 0:
            sys.stdout.write(tf())
        else:
            eo = dict(ORDER_BASE, ID="900", Type="Market", Action="Buy", Name=SIG_L, Time=et,
                      State="Filled", Filled="1", **{"Avg. price":entry["Price"]})
            sys.stdout.write(tf(pos=[{}], orders=[eo, STOP_L, TARGET_L], new_execs=[entry], cash=50689.64))
    else:
        sys.stdout.write(tf())
