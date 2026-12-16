You are reviewing the ordinary DEMO session kit for FastFunded50K v4 (the funded-account version of the owner's NinjaTrader 8 strategy)
on the owner's own test machine (simulated DEMO account only; every "payout", "account", "floor" and "reserve" is a variable of the
strategy's own model; no real account or money). Your current folder holds everything. Work read-only. Do not start other agents. Do
not use the network.

The owner's decision for ordinary DEMO sessions (16 Dec, verbatim): "Bot + morning checks (Recommended)": the row stays on across
sessions; the bot's own safety holds stop new entries on any anomaly; an automated check after each slot and each morning reads the
state, the account and a reconciliation and reports to the agent session; tools never switch anything off. "Make sure to avoid review
churn": this is the only review of this kit; required fixes must be small and exact (the session applies them and confirms them with
the tests; no second review); the rest goes to notes.

Files: the kit `ord_ff/` (tools, `RUNBOOK_ord_ff.md`, `tests/`), `DELTA_ordff.md`, `implementation_brief.md`, `implementer_report.md`;
its base, the approved evaluation kit `approved/ord_fe/` (review `reviews/R148_ordfe.md`, its five fixes applied); the strategy
`ref/FastFunded50K_v4.cs` (approved by `reviews/R145_ff4_tools.md` for its Analyzer check and supervised DEMO observations; section 6
lists what the funded DEMO qualification must show) and `ref/FastEval50K_v43.cs` for comparison.

1. Scope: is every difference from `approved/ord_fe/` listed in `DELTA_ordff.md` and needed for FastFunded50K (name, state folder,
   build line, funded mode and preset 11, no night slot, funded state record and `live on` line, row settings, funded daily accounting
   and floor, the account as input and the refusal to run beside another enabled FastEval50K/FastFunded50K row on that account)?
2. Safety and privacy: unchanged from the base (no switch-off, close, cancel, HOLD request or dialog press beyond the approved
   switch-on; masked output; guard windows; bounded box jobs)?
3. Correctness against FastFunded50K v4's code: slot times and checks, the running-run evaluation, the funded reconciliation, the
   detection of the anomalies the base detects plus the funded ones, without false alarms on normal one- and multi-micro funded slots.
4. Re-run the offline tests (in your sandbox there is no network).
Required fixes: only defects that could switch something off, leak private data, miss an anomaly or raise false alarms on normal
funded sessions, each as an exact small patch. End with exactly one line: "RESULT: ORD FF KIT READY", "RESULT: ORD FF KIT READY AFTER
FIXES" or "RESULT: NOT READY".
