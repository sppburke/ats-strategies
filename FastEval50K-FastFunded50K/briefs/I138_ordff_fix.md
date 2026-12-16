Context (please read first): the owner's own NinjaTrader 8 strategy FastFunded50K and the owner's own test machine; simulated DEMO
account only; every "payout", "account", "floor" and "reserve" is a variable of the strategy's own model; no real account or money is
involved. You only change files in your current folder (`bot/impl_ordff`); you run nothing on any machine except offline tests with
stubs. Do not start other agents. Do not use the network.

Your folder holds the FastFunded50K ordinary DEMO session kit `ord_ff/` and `DELTA_ordff.md`. Its single review is
`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R151_ordff.md`: "ORD FF KIT READY AFTER FIXES", six required fixes
(section 4, F1-F6), "Exact fixture adjustments for confirmation" (section 5) and notes (section 6: no further review required). The
reviewed copy is `bot/review_ordff/ord_ff/` (do not change it).

1. Apply F1-F6 exactly as R151 states them (where it gives a patch, that patch; where it states a requirement, the smallest change
   that meets it). Keep the approved base `bot/ord_fe/` unchanged.
2. Apply section 5's exact fixture adjustments and add a test for each fix that fails on the reviewed copy and passes after the fix.
3. Run the kit's offline tests (`python3 -B ord_ff/tests/test_ord.py`, `bash ord_ff/tests/approved.sh
   /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot`) with the box helpers unavailable; all must pass. Run the new tests
   against the reviewed copy as well (they must fail there).
4. Update `DELTA_ordff.md` and write `FIXES_I138.md`: one line per fix (file, change, proving test, result on the reviewed copy and
   after the fix).
Box and privacy rules your tools must keep (unchanged): masked box output, never account names or numbers, never NinjaTrader log lines,
guard windows, `# timeout=N` on line 1 of every box job, UI jobs only through `job.sh`, never `pkill -f` a pattern in your own command
line; tools never switch anything off.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and exactly what is missing).
