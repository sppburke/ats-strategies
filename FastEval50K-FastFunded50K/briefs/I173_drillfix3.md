Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO
account only. Work in your current folder (`bot/impl_sunmon_b`): `drills/` is a copy of the deployed drill kit to edit; `cal_fe/`,
`rehearsal_fe/`, `ord_fe/`, `impl_readiness/` and `session_off/` are reference copies for the tests (do not edit); `prev/drills/` holds the
unchanged kit (do not edit; use it for the before-run). You MAY and SHOULD run read-only local commands to read any file and run the
eight offline suites (`TMPDIR=<your folder>/tmp bash drills/tests/run_all.sh` from your folder; some tests read the real
`/mnt/data/orderflox-research/box/a7/job.sh` read-only). Do not contact the box or any other machine; no network; no other agents.

Monday 21 Dec: the session runs both DEMO drills alone (owner decisions "Run them without me", "Auto-login like installs", "Pre-authorize
one more"; D1 18:30, D2 ~20:00 only after a clean, settled D1). Apply these findings of the read-only preflight
`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/I169_sunmon_preflight.md` (owner's rule: fixes confirmed by regression tests
that fail on `prev/` and pass on yours; no re-review). A separate round builds the drill record installer (D8) in `bot/impl_drillrec`; leave
one clearly marked runbook place between POST and the `installed.state` read where its section will be inserted.
- M3 (drill part): D1-0 creates `run_D1_20261221` once, sets `D1="$R"`, copies the verified ordinary archive once into
  `history.before.json`, then P6 and PRE; the same D1 folder is D2's predecessor evidence.
- D2: before rolling, compare the first PRE with the reconciled predecessor archive for all monetary fields, `lastEod`, ids, terms and
  manual ids (existing numeric tolerance); D2's pre-trade balances must equal D1's installed settlement.
- D3: the setup gate compares all six configurable row values (balance, drill time, side, hold, the two fee values) with `drill.env`.
- D4: compare timestamps at one precision (no false "future" sample); keep the elapsed-time and freshness rules.
- D5: READY and authorization require the latest qualifying account view to match `PRE_CASH - CASH_ONLY`; an unexplained change
  withdraws qualification; POST checks the intervening cash sequence.
- D6: the strict current-entry and bracket comparison holds through qualification and handoff; historical terms are compared with PRE;
  a changed or missing qualified leg withdraws authority at once.
- D7: a confirmed non-dispatch of the enable ends with a failure finding and does not consume the evening's HOLD; containment stays
  after a possible dispatch.
- D9: D2-0 requires a dated D1 completion receipt (all D1 verdicts through D1-10) written by the session, an on-time start, and no
  `defer_d2`; 19:15 stays a hard deferral gate.
- D10: the extra-HOLD path requires 2026-12-21, the exact decision sidecar and D1's completed settlement evidence; the D2 restart requires
  both supervision confirmations; the one-attempt reservation stays.
- D11: one elapsed fault budget per wrapper; an overrun is marked unresolved, returns nonzero and withholds the completion verdict; no
  conflicting watch action while recovery owns the operation.
- D12: the verified NinjaTrader start time is recorded and checked before the success path resumes the timers; a failed restoration is
  distinguished from a qualified one.
- Timing: the watch starts only after the actual `ROW READY`; R4 (drill parts): `drill_watch.sh` exits nonzero for every END that is not
  a qualifying outcome; a busy `drill_post.sh` lock exits nonzero; terminology: `D1_OPEN_HANDOFF` is the HOLD code, `D1_OPEN_HELD` the END.
Tests for each change (failing on `prev/`, passing on yours); all eight suites pass. Record exact commands and totals in `TEST_RESULTS.txt`,
diffs in `CHANGES.md`. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
