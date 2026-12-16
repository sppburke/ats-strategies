import sys, re
L = [l.rstrip() for l in open(sys.argv[1]) if l.strip()]
want = [r"^Before switch \| rows read 271 of 271 \| DEMO rows observed \[\(1, False\), \(2, False\)\] \| enabled \[\] \| unreadable \[\] \| scan complete$",
        r"^Checking click point for one DEMO enable attempt$",
        r"^Dispatched one DEMO enable click$",
        r"^Switch could not be confirmed: new NinjaTrader window\(s\) left open: \['Order Confirmation'\]$",
        r"^After switch \| rows read 271 of 271 \| DEMO rows observed \[\(1, True\), \(2, False\)\] \| enabled \[\(1, 'DEMO'\)\] \| unreadable \[\] \| scan complete$",
        r"^DEMO final observed state: True$",
        # 15 Dec (A3 17:03 and D2 20:36, reproducible since the 16:00 install restored the charts): while the notice is open, one
        # restored 'Chart - ES MAR27' window reports itself modal, so fp_3_enable.py's blockers() (sorted) lists it before the notice.
        # Accept only these known forward/paper chart titles (MAR27 until NinjaTrader's next rollover date) in front of the notice.
        r"^Rollback could not be confirmed: NinjaTrader dialog blocks the switch: \[(?:'Chart - ES MAR27', ){0,2}(?:'Chart - NQ MAR27', )?'Order Confirmation'\]$",
        r"^After rollback \| rows read 271 of 271 \| DEMO rows observed \[\(1, True\), \(2, False\)\] \| enabled \[\(1, 'DEMO'\)\] \| unreadable \[\] \| scan complete$",
        r"^DEMO after rollback: True$",
        r"^STOP: enable validation failed; see the observed states above$",
        r"^\[exit 1\]$"]
if len(L) != len(want) or not all(re.match(w, l) for w, l in zip(want, L)):   # R105 7.7: no assert (python -O would skip it)
    raise SystemExit("not the documented interruption")
