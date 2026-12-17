DRAFT (16 Dec ~13:20 CT; finalize after `R/morning_summary.txt` exists on 17 Dec: fill the run folder facts, then start it as the B8
review of RUNBOOK_cal_fe.md).

You are reviewing the evidence of one calibration trade of the owner's NinjaTrader 8 strategy FastEval50K v44 on the owner's simulated
DEMO account (one micro MNQ, a scheduled drill trade at 18:30 CT on Thursday 17 Dec 2026, the evening session of trading date
18 Dec 2026; no real account or money). Your current folder holds
the run folder copy `run/` and the references. Work read-only. Do not start other agents. Do not use the network.

Purpose (RUNBOOK_cal_fe.md B8, BACKLOG item 4): an independent review of the evidence before any figure from the calibration is used,
in particular the fee model for the ordinary DEMO sessions that follow (the owner's "Bot + morning checks"). The stopped CAL
reconciliation has known limits (reviews R132 F5/F6, R134 3.6/3.7, in `reviews/`): check commissions and cash by hand against the
database rows the reconciliation printed, not only its verdict.

Files: `run/cal.env` (the settings: START_CASH, BASE_EXEC, DRILL, the deadlines), `run/watch.log` and `run/state.json` (the automated
watch's observations and decisions), `run/sr_*.txt` (state reads), `run/tf_*.txt` (complete account views), `run/recon_*`, `run/hold_*`
(if any), `run/enable.ok`, `run/morning_*` (the morning checks: inspection, final state read, account view, reconciliation) and
`run/morning_summary.txt`; the strategy source `ref/FastEval50K_v44.cs` with `ref/RECOVERY.md`; the calibration tools `ref/cal_fe/`
(their review `reviews/R139_calfe.md`); the earlier DEMO baseline (`ref/demo_reconcile_1215.txt`: eight historical orders and five
executions at cash 50,565.08; a ninth order, a manual limit, was placed and cancelled later, so the current baseline has nine orders:
it is the B3 FLAT reconciliation receipt and the last complete pre-entry account view in `run/`). The watch's END finding and the
setup/enable receipts are copied into the pack beside `run/`; the full CAL database detail is in the `*_reconcile_CAL_*` files.

1. Did the trade run as designed: one entry `FPL1_<32 hex>` Buy 1 Market at the drill minute, `Stop loss` (entry - 10.00) and
   `Profit target` (entry + 20.00) as one OCO pair, then the bracket exit or the timed exit, flat at the end, no other order? Did the
   watch's decisions follow the evidence (each observation, each verdict, the END finding)?
2. The fee model, from the executions and the cash postings: the round-turn charge per micro, whether NinjaTrader reported it on the
   executions (commission fields) or only as cash debits (and when: at entry, at exit or both), and the exact values for the ordinary
   sessions' `VerifiedRoundTurn`, `CashOnlyEntryPerMicro` and `CostPerMicro` (with the arithmetic shown from START_CASH to the final
   cash, gross P&L at the MNQ point value 2, and the fee).
3. The reconciliation and the bot's state after the stop: is the morning summary's verdict right; are the strategy's state record
   (`recoveryRequired`, pending fields, cash, model, daily) and the account consistent?
4. Anything unexpected (HOLD lines, connection lines, timing, extra executions), each with its consequence for the ordinary sessions.
Acceptance rules (the record recovery checker enforces them; give plain numbers, no units or separators): VerifiedRoundTurn = the
measured round-turn charge per micro, a positive number; CashOnlyEntryPerMicro = the measured entry-side cash debit per micro when the
fee posts to cash at entry (0 <= value <= VerifiedRoundTurn), or -1 when nothing is taken at entry; CostPerMicro stays 2 (the
strategy's fixed modeled cost: a measured 1.88 does not change it). Establish the entry debit from the posting chronology (the
strategy's timestamped cash events in its log, the fills and the account views); if it cannot be established, the answer is
NOT VERIFIED. If NinjaTrader reported nonzero execution commission or fees, say so: the CAL tool requires zero (fees came through
cash on 15 Dec), and that outcome needs the owner's stopped review.
End with exactly one line: "RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=<x> CashOnlyEntryPerMicro=<y> CostPerMicro=<z>" or
"RESULT: NOT VERIFIED: <reason>".
