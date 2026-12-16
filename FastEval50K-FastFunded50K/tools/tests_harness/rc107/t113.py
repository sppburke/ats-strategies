# R113 F2: physical record lines in demo_reconcile2.py (FLAT), new script and the before_r113 copy
import sys, os; sys.argv = ["x"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as h
H = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal/demo_reconcile2.py"
bod, bex = h.base_rows(); cash = 50565.08; rc = h.record(clean=True)
cases = [("CRLF line ends", rc.replace("\n", "\r\n"), "RECONCILED"),
         ("vertical tab joins two lines", rc.replace("\nmode=", "\vmode="), "NOT"),
         ("form feed joins two lines", rc.replace("\nmode=", "\fmode="), "NOT"),
         ("UTF-8 BOM (the bot's ReadAllLines drops it)", "﻿" + rc, "RECONCILED"),
         ("no final line break", rc.rstrip("\n"), "RECONCILED"),
         ("blank line after the last (18 physical lines)", rc + "\n", "NOT")]
for label, path in (("new", H), ("old", H + ".before_r113")):
    h.SRC = path; n = 0
    for name, text, want in cases:
        n += h.run_case("[%s] F2: %s" % (label, name), "FLAT", bod, bex, text, ["x"], cash, want)
    print("%s: %d of %d as intended" % (label, n, len(cases)))
