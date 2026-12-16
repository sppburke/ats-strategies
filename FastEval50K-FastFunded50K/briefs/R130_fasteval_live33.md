This is your thirty-third look at the live mode of a NinjaTrader 8 strategy, FastEval50K (until v34 named FastPass50K). Your
thirty-second review is `R128_thirty-second_review.md` in your current folder (all R126 corrections and the rename applied correctly;
v35 approved for the evaluation regressions and supervised flat-account tests and preferred to v34; the first one-micro calibration
withheld until §§2.1-2.6 (both parts of §2.2) are corrected, ordinary one-micro observations until §2.7 too; one more funded-only
HIGH item in §3.3; the namespace still carried the old product name; no scheduled-start exemption on the current evidence; the
identifier `FastEval50K v36`). v36 applies only your own C# 7.3 corrections from R128 §§2.1-2.7 and the HIGH funded correction of
§3.3, completes the rename (namespace `NinjaTrader.NinjaScript.Strategies.FastPass` -> `...FastEval`), and changes the build
identifier to `FastEval50K v36`, with no other change; the implementation brief is `implementation_brief.md`. Files:
`FastEval50K_v36.cs`, notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`, harness `v36_harness.zip`, diff
`v35_to_v36.diff`, v35's notes `v35_CHANGES.md`. It compiles against the installed NinjaTrader 8.1.9.1 assemblies:
`compile_receipt.txt` (SHA256 line = installed DLL) and `compile_SHA256SUMS` (check it is the hash of `FastEval50K_v36.cs`). Other
files: `FastEval50K_v35.cs`, your earlier reviews `R128_...` back to `R83_...`, `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`,
`twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, the funded v10 reference and `compare_funded.py`, `src_ref/`, the
two row templates `rehearsal_settings_fp_*_v18.py`, the two DEMO account receipts, and `evidence_1215/` (the two 15 Dec live starts
and the evening tools' exact log grammar). Every "payout", "account", "floor" and "reserve" in the funded sections is a variable
or a row of the strategy's own historical simulation on recorded market data; no real account, money or third-party system.

Context: v33 (still named FastPass50K) is installed on the test machine on Wednesday 16 Dec for the evaluation regressions and the
flat-account tests on the simulated DEMO account (empty drill schedule); those starts record the connection-update diagnostics on
the startup Connecting / Connecting notification. The next installation is the approved successor under the new name, as a new strategy
class with its own state folder (the old class and its files stay as evidence); the evening tools are renamed and reviewed
separately. The one-micro calibration (18:30 bar, long, one micro, stop 40 / target 80 ticks, hold 10 minutes, DrillOnly,
VerifiedRoundTurn -1, CashOnlyEntryPerMicro -1, CostPerMicro 2) runs only with an approved build after its own installation,
regressions and flat-account tests, and only with a clean scheduled startup.

This review covers the strategy code only (the tools are reviewed separately). Work read-only. Do not start other agents. Do not
use the network.

Do this:
1. Check that each applied correction (§§2.1-2.7, §3.3 HIGH), the namespace change and the v36 identifier match what you
   proposed; a table: applied correctly, partly, or not. Confirm that no existing log message changed, and that every new text
   keeps the tools' grammar (`evidence_1215/log_grammar.py`: no event keyword, no trade form, no second time stamp, no line
   beginning with `connection`).
2. Defects in v36 that can occur in the flat-account tests, the planned calibration and ordinary one-micro observations, with
   severity, line, scenario and a small C# 7.3 patch; multi-fill, multi-pair or contention cases separately as later.
   Distinguish defects that need inconsistent provider evidence from ones reachable with ordinary Simulation-connection callbacks.
3. Anything reachable with BacktestChain=true that could change the evaluation regression or the funded v10 chain.
4. For the strategy code alone, is v36 acceptable to install for: the regressions, the flat-account tests, the first supervised
   one-micro calibration trade, and ordinary supervised one-micro observations? Answer each separately; if not, exactly what must
   change first. Say whether v36 is preferable to v35 for the next installation.
5. With the FPX limit in place, the worst outcome on the simulated DEMO account for each remaining defect of item 2.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
