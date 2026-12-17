Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine; simulated DEMO
account only; no real account or money. Your current folder holds everything. Work read-only. Do not start other agents. Do not use
the network.

This is the only review of a small new tool (owner's rule: "Make sure to avoid review churn"; required fixes must be small and exact;
the session applies them and confirms them with the tests; no second review).

Tonight's v43 flat tests left FastEval50K's DEMO state files in `Documents\NinjaTrader 8\FastEval50K\`. Thursday's v44 upgrade
install stops at step 12 unless "DEMO files now: 0", and the next flat start needs a fresh log. `archive/` (brief
`implementation_brief.md`, report `implementer_report.md`) is the repeatable way to set the files aside: `archive_state_fe.sh` (local
wrapper) -> read-only grid check (a job built from `deps/rehearsal_fe/fp_5_remove_old_check.py` cut before `def audit(`), a fresh
state read (`deps/rehearsal_fe/box_ps.sh` + `state_read.ps1` + `runs_check.py` ALL RUNS STOPPED), then `archive_state_fe.ps1` on the
machine, then `deps/install_fe/12_state_check.py` through the job runner. `deps/` holds copies of the deployed helpers it uses;
`deps/guard.sh` is the guard (exit 0 = blocked). `archive/test_archive.py` holds the offline tests (they need `pwsh`; one copy is at
`~/.local/pwsh/pwsh` with `DOTNET_ROOT=~/.dotnet-sdk`; if you cannot run it, say so and judge by reading).

Review, with a concrete failure scenario for anything you require:
1. Scope and safety: it moves exactly the top-level `DEMO\d*\.` files of `FastEval50K\` into a new `FastEval50K_archive\<tag>\`,
   never deletes, never touches settings, rows, orders or any other folder; refuses an existing tag folder, links/reparse points, a
   held lock, an enabled or unidentifiable FastEval50K row, runs not all stopped, a stale read or a changed log, and the guard windows
   (including the look-ahead for the call's duration). Is a partial move impossible or detected, and is `RUNBOOK_archive.md`'s undo
   correct?
2. Acceptance: the wrapper accepts only the exact expected outputs (grid job, state read, mover, step 12). Check it against the REAL
   output of `12_state_check.py` and of the cut-down grid reader, not only the stubs: would a normal success be refused, or a failure
   accepted?
3. Privacy and machine rules: output only counts, extensions and the fixed lines (never a file name, account name or number, log line
   or key); masked transport; `# timeout=N` on line 1 of every Python job; encoded PowerShell under 8,100 base64 characters; no
   `pkill -f`.
Use: tonight or Thursday before 16:00 CT, tag `v43_1216`, after every FastEval50K row is off or removed (it is: removed tonight) and
before the v44 install.
End with exactly one line: "RESULT: ARCHIVE READY" or "RESULT: ARCHIVE READY AFTER FIXES" or "RESULT: ARCHIVE NOT READY".
