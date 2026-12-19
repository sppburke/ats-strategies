Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and its offline test harness; every account here is
the owner's simulated DEMO account; every "payout", "account", "floor" and "reserve" is a variable of the strategy's own model; no real
account or money is involved.

You are building FastEval50K v45 in your current folder (`bot/impl_v45`) from v44 (`FastEval50K.cs` here = v44 as installed on 17 Dec,
sha256 5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4; an untouched copy is `FastEval50K_v44_original.cs`; harness
`v44_harness.zip` with its README; `CHANGES_v44.md`, `SCENARIOS_v44.md`, review `R153_v44_tools.md`; the earlier v43 files the harness
audit reads). Work alone: do not start other agents. Do not use the network.

## The finding (owner decision 27, 17 Dec ~20:44: "Fix in v45 first")

The first DEMO calibration (17 Dec 18:30, R3, one micro) is complete and its fee model is verified (`R149_cal_evidence.md`:
`RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=1.88 CashOnlyEntryPerMicro=0.94 CostPerMicro=2`). R149 §4 "Ordinary-session risk" found
that DEMO posts each side's 0.94 fee as FOUR cash changes within about 1 ms (0.35, 0.19, 0.01, 0.39), and v44's ORDINARY cash handling
(`FastEval50K.cs` ~675-795, `ObserveOrdinaryCash`, `CashPathAgrees`, `closeHint` users ~765, 793, 2967, 4784, 5964, 6461) misreads it:
the second component right after the entry sets `closeHint`, which can block strategy-authored exits (the timed exit and the
flat-at-slot-end FPX; the bracket still protects), and `CashPathAgrees()` with the verified settings rejects the exit-side intermediate
balances, which can block the final record commit even when settled cash agrees. The calibration path bypassed these checks.
The exact real sequence (masked state read `evidence_1217/cal_state_read_after_b6_masked.txt`, strategy log around its CashValue lines;
the database rows `evidence_1217/cal_reconcile_CAL_masked.txt`): before entry 50565.08; entry filled 18:30:00 at 27465.25 (long, 1 micro);
CashValue #1-4 at 18:30:01.236: 50564.73, 50564.54, 50564.53, 50564.14; stop-loss exit filled 18:30:13 at 27455.00; CashValue #5-8 at
18:30:14.371: 50563.79, 50563.60, 50563.59, 50563.20; CashValue #9 at 18:30:14.386: 50542.70 (gross -20.50). Execution commission and
fee are 0.0 in every callback and database row.

## Exactly one change (the owner's words: "a burst of fee components counts as one posting; every other cash check stays")

In ordinary (non-calibration) trading with verified cash-only fees, treat consecutive debit components of one fee posting (a burst: each a
decrease, close together in time, cumulatively not more than the verified per-side fee for the filled quantity, 0.005 tolerance) as ONE
posting: no `closeHint` from the components of one burst; the burst's last balance is the posting's balance. Make `CashPathAgrees()`
accept intermediate balances that lie on that verified fee path (entry-side burst, then exit-side burst, then the gross posting), and
nothing else. Everything else stays as in v44: a debit beyond the verified fee, any credit or restored balance while in a position,
a second fee burst before any exit fill, an intermediate balance off the verified path, unknown fee settings (`VerifiedRoundTurn -1`,
`CashOnlyEntryPerMicro -1`) and every HOLD keep their v44 behaviour. Do NOT change the calibration / DrillOnly path or the record format,
so the 17 Dec v44 calibration evidence keeps its meaning; if that is impossible, stop and say why. Keep every existing log text exactly
(the tools parse them); add no new log line unless unavoidable (then list it). Build label `FastEval50K v45, module <id>, Calculate=OnBarClose`.

## Harness and deliverables

Carry every v44 case. Add: (a) the exact 17 Dec sequence above replayed in an ordinary session with the verified settings: no
`closeHint` before the exit fill, the timed exit and the slot-end FPX still dispatch when due, the trade books and the record commits
with settled cash 50542.70; (b) the same with the exit by target and by timed exit; (c) negatives: components summing above the verified
per-side fee, a credit while in the position, a second burst before any exit fill, an off-path intermediate balance, unknown fee
settings: each keeps v44's outcome; (d) the calibration path byte-for-byte or behaviourally unchanged (show which). Evaluation regressions
identical (3,853 trades, all configurations) and the funded v10 chain unchanged. If the harness build needs a writable home, use
`HOME=/tmp/h DOTNET_CLI_HOME=/tmp/h` with the SDK at `/home/<user>/.dotnet-sdk`.
Deliverables in this folder: `FastEval50K.cs` (v45, C# 7.3, header listing the change), `CHANGES.md` (the change with line numbers and an
exact log-text audit v44 -> v45), `SCENARIOS.md`, `v45_harness.zip`, and a short section "Calibration evidence for v45" stating whether
any line on the calibration/DrillOnly path or the record format changed. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
