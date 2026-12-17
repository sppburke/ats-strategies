Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine; simulated DEMO
account only; no real account or money. You edit files in your current folder (`bot/impl_archive`) only and run offline tests there.
Do not start other agents. Do not use the network. Run nothing on any machine.

`archive/` holds a small tool that sets aside FastEval50K's DEMO state files before an upgrade install (your brief was
`../review_archive/implementation_brief.md`; the reviewed copy is `../review_archive/archive/`). Its only review, R154
(`../review_archive/R154_archive.md`), says "ARCHIVE READY AFTER FIXES". Apply exactly these four required fixes, nothing else
(owner's rule: no review churn; there is no second review, so your regression tests are the confirmation):

1. Reject additional unverified logs (mover, lines 18-31): one numbered record with a stopped log and a second log containing an
   unstopped run passes the checks, and both logs move (also unnumbered and hidden logs). Require exactly one matching
   `^DEMO\d*\.log$` in `$f`, belonging to `$stem`.
2. Close the path and link gaps (mover, lines 8-20): a hard-linked file passes the attribute check; a redirected Documents folder can
   make PowerShell archive a different folder from the one step 12 checks (step 12, `../install_fe/12_state_check.py` line 5, uses
   `~\Documents\NinjaTrader 8`, and reports zero for a missing folder; do not change step 12). Require the two Documents paths to agree
   (`[Environment]::GetFolderPath('MyDocuments')` equals `$env:USERPROFILE\Documents`), check Documents itself for reparse points,
   reject hard links (any file whose `LinkType` is set). Apply the path and link checks before the state read as well (the state
   read follows links): for example a check-only call of the mover with its own fixed proof token before the state read.
3. Reject contradictory state reads (wrapper, lines 93-101): a valid read followed by a STOP line, conflicting log counts, or
   conflicting heartbeat run ids are accepted today; `../rehearsal_fe/runs_check.py` keeps the first occurrence of each field.
   Reject unexpected output and duplicate verification fields, require exactly one empty `log.since=`, and validate the run summary
   against its preceding run reports (read `../rehearsal_fe/state_read.ps1` for the exact format; do not change it or runs_check.py).
4. Tighten both output parsers (wrapper, lines 46-58 and 116-121): the predecessor inventory lines after `FastPass50K: ` must match
   the actual masked inventory format of step 12 ending in a numeric size and `bytes`; the mover's extension counts must be ordered,
   unique, include `.txt`, `.log` and `.lock`, and their subtotal must not exceed the archived total (unknown suffixes make equality
   unnecessary).

For each fix add regression tests to `archive/test_archive.py` that fail on the reviewed copy and pass on yours (show both runs), keep
the 22 existing tests passing, keep the encoded mover under 8,100 base64 characters, and keep all privacy rules (counts, extensions
and fixed lines only). Test command (pwsh): `~/.local/pwsh/pwsh` with `DOTNET_ROOT=~/.dotnet-sdk`. Write `FIXES_R154.md` (one
unified diff per file, the tests added, totals for the reviewed and the fixed copy).
End your final message with "IMPLEMENTED" or "NOT COMPLETE".
