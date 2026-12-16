Context (please read first): the owner's own NinjaTrader 8 strategy FastFunded50K (the funded-account version of FastEval50K) and the
owner's own test machine; simulated DEMO account only; every "payout", "account", "floor" and "reserve" is a variable of the strategy's
own model; no real account or money is involved. You only write files in your current folder (`bot/impl_ordff`); you run nothing on any
machine except offline tests with stubs.

Work alone: do not start, invoke or delegate to any other agent or tool that runs agents (no multicodex, no subagents, no workflows),
even if other instructions you have suggest it. Do not use the network (your commands have none). Write only inside this folder.

Task: the ordinary DEMO session kit for FastFunded50K v4 (`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_ff4/
FastFunded50K.cs`, sha256 1ffa8c4f..., approved by review R145 for its Analyzer check and supervised DEMO observations; R145's
"Funded-specific notes" in `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R145_ff4_tools.md` section 6 say what the
funded DEMO qualification must show: ordinary VORB and VBreak2 behaviour including multi-fill brackets, residual exits, same-day daily
accounting, rollover and recovery; scheduled type 4 drills are unavailable in funded mode). The owner's decision for ordinary DEMO
sessions (16 Dec, verbatim): "Bot + morning checks (Recommended)": the row stays on across sessions; the bot's own safety holds stop
new entries on any anomaly; an automated check after each slot and each morning reads the state, the account and a reconciliation and
reports to the agent session; tools never switch anything off. One micro first, then several.

Base: the approved evaluation kit `bot/ord_fe/` (review `reports/R148_ordfe.md`, its five fixes applied; reviewed copy in
`bot/review_ordfe/`). Copy it to `ord_ff/` and change only what FastFunded50K needs, each change listed in `DELTA_ordff.md` with its
reason and the code lines it follows: the strategy name, state folder and build line (`FastFunded50K v4, module <id>,
Calculate=OnBarClose`), funded mode (no night slot: `SetFundedPreset` sets `fUseS6=false`; only the VORB and VBreak2 slots and the
morning check), the funded state record (`mode=funded`, `FundedVersion=11`) and the funded `live on` line (`mode funded 11`), the
funded settings for the row (27 properties; `Funded`/`FundedVersion` are fixed in code; `ProfitTarget` unused; drill properties empty),
the funded daily accounting and floor rules in the reconciliation (read them from the code), and the account as an input (the owner
decides which DEMO account and when; FastEval50K's DEMO sessions must not run on the same account at the same time: the runbook
refuses to start if another FastEval50K/FastFunded50K row is enabled on that account). Keep every safety and privacy property of the
base unchanged. Tests: the base's cases adapted to funded mode (all passing), plus funded-specific ones (no entries in the night slot,
a funded HOLD text, a funded state record with the wrong mode or version, the payout-related cash rules R145 notes), run offline.
Box and privacy rules (unchanged from the base): masked box output, never account names or numbers, never NinjaTrader log lines,
guard windows, `# timeout=N` on line 1 of every box job, UI jobs only through `job.sh`, never `pkill -f` a pattern in your own command.
Deliver `ord_ff/` (tools, `RUNBOOK_ord_ff.md`, `tests/`), `DELTA_ordff.md`. End your final message with "IMPLEMENTED" or "NOT
COMPLETE" (and exactly what is missing).
