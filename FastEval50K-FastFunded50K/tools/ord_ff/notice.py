import sys, re
L = [l.rstrip() for l in open(sys.argv[1]) if l.strip()]
if len(L) != 11:
    raise SystemExit("not the documented interruption")
m = re.fullmatch(
    r"Before switch \| rows read (\d+) of (\d+) \| DEMO rows observed \[\(1, False\)((?:, \(\d+, False\))*)\] \| "
    r"enabled \[((?:\(\d+, '<other account>'\)(?:, \(\d+, '<other account>'\))*)?)\] \| unreadable \[\] \| scan complete",
    L[0])
if not m:
    raise SystemExit("not the documented interruption")
n, n2, extra_demo, en_before = int(m[1]), int(m[2]), m[3], m[4]
if n != n2 or n < 1:
    raise SystemExit("not the documented interruption")
demo_idx = [1] + [int(x) for x in re.findall(r"\((\d+), False\)", extra_demo)]
other_idx = [int(x) for x in re.findall(r"\((\d+), '<other account>'\)", en_before)]
if (demo_idx != sorted(set(demo_idx)) or other_idx != sorted(set(other_idx))
        or any(i < 1 or i > n for i in demo_idx) or any(i <= 1 or i > n for i in other_idx)
        or set(demo_idx) & set(other_idx)):
    raise SystemExit("not the documented interruption")
en_after = "[(1, 'DEMO')" + (", " + en_before if en_before else "") + "]"
after_tail = f"| rows read {n} of {n} | DEMO rows observed [(1, True){extra_demo}] | enabled {en_after} | unreadable [] | scan complete"
want = [
    r"^" + re.escape(L[0]) + r"$",
    r"^Checking click point for one DEMO enable attempt$",
    r"^Dispatched one DEMO enable click$",
    r"^Switch could not be confirmed: new NinjaTrader window\(s\) left open: \['Order Confirmation'\]$",
    r"^" + re.escape("After switch " + after_tail) + r"$",
    r"^DEMO final observed state: True$",
    # 15 Dec (A3 17:03 and D2 20:36, reproducible since the 16:00 install restored the charts): while the notice is open, one
    # restored 'Chart - ES MAR27' window reports itself modal, so fp_3_enable.py's blockers() (sorted) lists it before the notice.
    # Accept only these known forward/paper chart titles (MAR27 until NinjaTrader's next rollover date) in front of the notice.
    r"^Rollback could not be confirmed: NinjaTrader dialog blocks the switch: \[(?:'Chart - ES MAR27', ){0,2}(?:'Chart - NQ MAR27', )?'Order Confirmation'\]$",
    r"^" + re.escape("After rollback " + after_tail) + r"$",
    r"^DEMO after rollback: True$",
    r"^STOP: enable validation failed; see the observed states above$",
    r"^\[exit 1\]$",
]
if not all(re.match(w, l) for w, l in zip(want, L)):   # R105 7.7: no assert (python -O would skip it)
    raise SystemExit("not the documented interruption")
