You are implementing version 8 of a NinjaTrader 8 strategy, `FastPass50K.cs`, in your current folder. Edit that file in place.
It is v7 (an untouched copy is `FastPass50K_v7_original.cs`). The fourth independent review of v7 is `R84_fourth_review.md`
(result: READY FOR DRILLS AFTER FIXES). Your job is to make every change that review requires, as one coherent design rather
than a pile of patches, so that the next review can say READY FOR DRILLS. Other files: `R83_third_review.md` (the drill list,
section 6), `FastPass50K_v3_installed.cs` (the version whose Analyzer back-test matches the Python twin on all 3,853 trades),
`NOTES.md`, `README.md`, `twin.py`, `funded.py`, `rehearsal_settings_fp_1_configure.py` (the demo settings dialog), `src_ref/`.
Do not start other agents. Do not use the network. Write only inside this folder.

## Hard constraints

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only (Strategy, Order, Execution, Account, PositionAccount, AccountItem,
   ConnectionStatus, TriggerCustomEvent, System.*). No new files or classes outside `FastPass50K.cs`; nested private classes are fine.
   The file must compile; I will compile it against the installed NinjaTrader assemblies, so avoid APIs you are not sure exist.
2. The Analyzer path (`BacktestChain=true`, `State.Historical`) must stay behaviourally identical to v7, which R84 section 6
   found equivalent to v3 (3,853 trades, every CSV field). Do not change the signal code (Strategy 6, VORB, VBreak2), the clock,
   the yardstick, the evaluation sizing, stop and target arithmetic, `BacktestExecution`, the trade CSV, or the funded Analyzer
   arithmetic, except where R84 section 7 asks for it (7.1 completed-range settlement). Add R84's defensive guard
   `if (BacktestChain && State == State.Realtime) return;` at the top of both order and execution callbacks.
3. Keep every existing public property name, type, default and display order (the demo is configured by property names).
   New properties must default to behaviour-neutral values. Restrict `FundedVersion` to 0, 1, 5, 10 (R84 7.4).
4. Fail-safe rule for every live ambiguity: after a bounded settling period, HOLD (no new entries, one clear live-log line, the
   first reason kept). An order may be sent against existing exposure only when its ownership is established: signed strategy
   position == signed account position (PositionAccount, and the dedicated account's positions on this instrument) == signed
   execution ledger, and no closing operation (exit attempt, triggered or partly filled stop, target awaiting its execution,
   platform close) is outstanding. Never act against unidentified exposure. Use monotonic clocks (Stopwatch) for all timers.

## What to implement (R84 section 9, items 1-9, and section 7)

1. Exit intention (R84 2.1): `exitWanted` separate from the outstanding exit order; `RequestExit` cancels the rest of the entry
   first and sends the exit only when the entry is terminal and its executions are reconciled; drive the intention from the
   watchdog and from order/execution updates; clear it only when the trade has reconciled flat.
2. Exit attempts (R84 2.2, 2.4): unique names `FPX<n>` live (keep `"FPX"` in the Analyzer); per attempt terminal quantity vs
   executed quantity; `pex` cleared only when they agree; refusal interval 30 s from any cancel/reject (independent of the
   position snapshot); a platform-recovery latch when a rejection starts StopCancelClose; null return from ExitLong/ExitShort keeps
   `exitWanted`, starts the refusal clock and never retries before it is established that no order exists; an attempt
   unresolved for 30 s raises HOLD (keep supervising it).
3. Signed exposure (R84 2.3): `SignedQuantity`; the watchdog compares strategy, account and ledger with sign; the exit quantity
   comes only from agreeing exposure; a bounded settling period after known callbacks before latching a discrepancy; block new
   exit submissions during it.
4. Entry supervision (R84 2.5): `entryActive`, `entryAge`; at 30 s unresolved (cancellation or executions) HOLD and request
   cancellation if not terminal; retire the ledger once settled and ignore repeated terminal updates for a retired entry; restore
   the returned order reference only for an active submission.
5. Execution identity (R84 2.6): reject null/empty execution ids, wrong instrument, quantity <= 0; check the expected order action
   for entries and exits; keep the session-close exception (empty FromEntrySignal) documented in NOTES.md; keep executions that
   arrive before their prerequisite ledger event in a pending list and reconcile them, never drop them.
6. Closing orders and protection (R84 3.1, 3.2): track every owned closing order (target, stop, FPX) with reported vs executed
   quantity; while any closing execution is pending, do not send FPX and do not judge protection; give the account-position
   discrepancy after a known closing execution the same bounded settlement; stop qualification includes the intended stop price
   of each entry execution (PerEntryExecution: each fill has its own stop, within half a tick), finite and positive; a partly
   filled stop is a pending closing operation (HOLD if it persists), not coverage; excess or dangerous coverage -> HOLD, never an
   extra exit; only a confirmed shortage after >= 15 s (monotonic, audited on timer and on relevant order/execution updates)
   requests an exit.
7. Startup and restart (R84 4.1, 4.2, 4.4, 4.5, 4.6): `AccountFlat()` treats every non-terminal order (Unknown included) and every
   position of the dedicated account as an obstacle; at start, if not flat or not connected (check the account connection's
   order and price status, since OnConnectionStatusUpdate misses a disconnection present before realtime) -> HOLD and return
   before `Reconcile`; retirement decisions (REPLACE, FAILED by DeadRoom, STUCK) only on a genuine new trading day, never on a
   same-day restart or an intraday cash recovery; a trading date before the saved one -> HOLD; persist the modeled profit with
   its date and restore it on a same-day restart (x = min(modeled, real)); apply FloorOverride inside Reconcile after the baseline
   is resolved (validated, only raises the floor); a durable recovery marker written before every live submission and cleared
   only after terminal orders, reconciled executions, account flatness, closing-order cleanup and cash confirmation; a marker
   present at start -> HOLD; every live entry requires `date == botDate == lastEodDate` (reconciled trading date).
8. Cash (R84 4.3): after a completed trade set `awaitingCash`; the exact commission of the connection is not known (the paid
   account's is about $1 per round turn, the demo connection's may be $0), so confirm with a tolerance: the account cash value
   has moved from its pre-trade snapshot by the trade's gross P&L minus a commission between 0 and quantity x CostPerMicro (plus
   one cent); confirm it from a fresh account update (subscribe to the account's item updates for CashValue, or read it on the
   watchdog with its time), not from a stale read; if not confirmed within 60 s -> HOLD. Status from confirmed cash only: PASSED
   at FirmPassProfit = 3000 (a constant, the evaluation's pass) while ProfitTarget (3025 on the paid account) stays the
   target-distance setting; FAILED at the floor. Remove the execution-estimate terminal assignments. Persist confirmed balance
   history separately from the modeled one.
9. Watchdog, deadlines, state file, logging (R84 5.1-5.4): one queued timer event at a time, dispatch failures latched as HOLD
   from the worker and logged on the strategy thread, `SafeWatch()` also on the bar path, `liveStarted=false` and
   `validated=false` at termination, a heartbeat the rehearsal can see (a heartbeat file with the time is enough, not a log line
   every few seconds); the live position's deadline (slot end in Chicago wall-clock time, and 15:30) is supervised by the
   watchdog with the real clock, not only by bars; entry cut-off and data-age checks use the real current time and reject bars
   stamped in the future (< -2 s) or older than 120 s; the state file gets a format key (`format=8`), rejects duplicate or
   malformed keys, requires the account name, finite values, sane dates, and the saved mode/FundedVersion equal to the current
   ones; an older record (no format key) is not migrated: HOLD with "state file from an older version; rename it to start
   fresh"; logging per R84 5.4 (execution id, order id, name, action, quantity, price; coverage changes; signed positions; exit
   attempt identity and settlement; expected/observed/confirmed cash; startup recovery needs; HOLD and waiting take precedence
   in the status line; report the real outcome of each submission decision).
10. Funded (R84 7.1-7.4): settle the final Analyzer day only when the requested range has really been processed (for example the
    last bar of the primary series was processed in State.Historical) and the account holds nothing; persist and require mode and
    preset identity; date each day's result from its closing executions' trading date; STUCK only at a genuine day start; use
    the actual floor for the funded FAILED comparison; payout advice only when at least PayoutMin is available above Buffer and
    the reserve.

## Drill entries (new, demo only)

The failure drills need open trades at chosen times. Add properties in a group "Drill (demo only)": `DrillTimes` (string,
default empty = off, Chicago times like "17:40,18:10"), `DrillSide` (int, default 0: 1 long, -1 short, 0 alternate),
`DrillStopTicks` (default 40), `DrillTargetTicks` (default 80), `DrillHoldMinutes` (default 10). Active only when DrillTimes is
not empty AND `!BacktestChain` AND State is Realtime AND the account name starts with "DEMO" or "Sim" (ordinal, case-sensitive);
otherwise ignored, with one live-log line at start saying drills are off and why if DrillTimes is set. At the close of a primary
bar whose Chicago time equals a listed time, the bot enters 1 micro through the normal live entry path (every check above
applies: hold, cash, recovery marker, exposure, data age, session end, active contract), with the given stop and target ticks
and a live deadline of entry + DrillHoldMinutes; the trade is accounted like any other and logged as "drill". It never
changes the Analyzer path.

## Deliverables

- `FastPass50K.cs` (v8), compilable, with a short comment at the top listing the v8 changes.
- `CHANGES.md`: a table, one row per R84 finding (2.1-2.6, 3.1, 3.2, 4.1-4.6, 5.1-5.4, 6, 7.1-7.4) and the drill feature: what
  changed, where (line numbers in v8), and anything not done with the reason.
- `SCENARIOS.md`: for each scenario table or numbered sequence in R84 (2.1, 2.2, 2.3, 2.5, 3.1 A and B, 3.2 A-C, 4.1, 4.2,
  4.3, 4.5, 4.6), what v8 now does, step by step.
- `ANALYZER.md`: the list of every edit that touches code reachable when BacktestChain is true, and why it cannot change a
  historical evaluation or funded result.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
