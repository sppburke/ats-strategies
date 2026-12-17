Context (please read first): the owner's own NinjaTrader 8 strategies FastEval50K and FastFunded50K and the owner's own test
machine; simulated DEMO account only; every "payout", "account", "floor" and "reserve" is a variable of the strategy's own model; no
real account or money. You edit files in your current folder (`bot/impl_ff5`) only and run offline tests there. Do not start other
agents. Do not use the network. Run nothing on any machine.

Why: FastEval50K v44 (`ref/FastEval50K_v44.cs`, approved by review R153) applies go-live item C4: the startup notice
`Status=Connecting, PriceStatus=Connecting`, which the test machine logs at EVERY start while both live services are Connected, is
deferred and cleared on ordinary and scheduled starts, not only on empty-schedule DrillOnly starts. The whole code change is
`ref/v43_to_v44.diff`: the defer condition loses `DrillOnly && string.IsNullOrEmpty(DrillTimes)`, plus the version strings and header.
FastFunded50K v4 (`FastFunded50K_v4.cs`, sha256 1ffa8c4f..., approved; = the funded transformation of v43, `ref/v43_to_ff4.diff`) still
has the v43 condition, so every ordinary FastFunded start would HOLD at once. Build FastFunded50K v5 = v4 + exactly the same C4 change.

Deliver:
1. `FastFunded50K.cs` (currently a copy of v4): apply the C4 defer-condition change exactly as in v44, change every
   `FastFunded50K v4` version string to `v5` and the header comment to a v5 (C4) note; nothing else. Write `v4_to_v5.diff` (unified,
   v4 -> v5) and `CHANGES.md`. Confirm by inspection that the code around the hunk in v4 is identical to v43's, so the v44 reasoning
   carries over; if it is not, stop and report.
2. Harness: unpack `ref/harness_ff4.zip` (FastFunded's own harness) and `ref/v44_harness.zip` (with the C4 cases) in your folder.
   Run FastFunded's harness on v5 (all cases as for v4, results identical except the startup-deferral cases C4 changes), and port the
   C4 cases from the v44 harness to FastFunded (ordinary and scheduled starts with the documented pair -> deferred, cleared once, no
   entry while open; every other status, renewed deferral or disconnect -> immediate HOLD as before). Run a negative control: the same
   C4 cases against v4 must show the expected differences. Record exact commands and totals in `TEST_RESULTS.txt`.
3. Tools (`tools_now/` holds copies of the deployed `install_ff/` and `ord_ff/` kits): make the changed copies in `tools/` (same
   relative paths, only files you change) so the kits accept v5: `stage_ff.sh` gets a `v5` arm (review folder `review_ff5`, impl folder
   `impl_ff5`, pin `V5` in `pins_ff.env`, left EMPTY: the session pins it after the review), `ord_ff/state_eval.py`'s build line
   (`"FastFunded50K v4, module "`) accepts the staged build (v5; keep refusing unknown builds), and any other place that names the v4
   build or its hash (search `install_ff/` and `ord_ff/`, including tests and runbooks). The connection grammar in `ord_ff` is already
   the C4-aware one (do not change `log_grammar.py`). Write `tools/DELTA_ff5.md` (one unified diff per file) and run the kits' own tests
   (`ord_ff/tests/test_ord.py`, `install_ff` tests if present) on the updated copies, plus one ordinary-start case with the startup pair
   that must pass on v5 and be refused for an unknown build.
Box and privacy rules: never account names or numbers (fixtures use synthetic names); never NinjaTrader log lines from a machine;
`# timeout=N` on line 1 of any Python box job; never `pkill -f` a pattern in your own command line.
End your final message with "IMPLEMENTED" or "NOT COMPLETE".
