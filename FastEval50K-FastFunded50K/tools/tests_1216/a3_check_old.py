import sys, re
L = [l.rstrip() for l in open(sys.argv[1]) if l.strip()]
want = [r"^Before switch \| rows read 271 of 271 \| DEMO rows observed \[\(1, False\), \(2, False\)\] \| enabled \[\] \| unreadable \[\] \| scan complete$",
        r"^Checking click point for one DEMO enable attempt$",
        r"^Dispatched one DEMO enable click$",
        r"^Switch could not be confirmed: new NinjaTrader window\(s\) left open: \['Order Confirmation'\]$",
        r"^After switch \| rows read 271 of 271 \| DEMO rows observed \[\(1, True\), \(2, False\)\] \| enabled \[\(1, 'DEMO'\)\] \| unreadable \[\] \| scan complete$",
        r"^DEMO final observed state: True$",
        r"^Rollback could not be confirmed: NinjaTrader dialog blocks the switch: \['Order Confirmation'\]$",
        r"^After rollback \| rows read 271 of 271 \| DEMO rows observed \[\(1, True\), \(2, False\)\] \| enabled \[\(1, 'DEMO'\)\] \| unreadable \[\] \| scan complete$",
        r"^DEMO after rollback: True$",
        r"^STOP: enable validation failed; see the observed states above$",
        r"^\[exit 1\]$"]
if len(L) != len(want) or not all(re.match(w, l) for w, l in zip(want, L)):   # R105 7.7: no assert (python -O would skip it)
    raise SystemExit("not the documented interruption")
