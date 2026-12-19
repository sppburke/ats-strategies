Context (please read first): the owner's own NinjaTrader 8 strategies FastEval50K and FastFunded50K, their offline checkers and the
read-only live watcher (`impl_livewatch/live_watch`: it reads the strategy's state files through a restricted read-only SSH command
and raises alerts; it never places, cancels or changes anything). The account it will watch is the owner's prop-firm evaluation
account, a simulated account at the firm. Nothing in this review touches an account or a machine.

You are the ONE scoped, read-only review of the live-package round I185 (owner decisions 37 and 38 of 18 Dec, verbatim labels "Yes,
add the check (Recommended)" and "Totals, limits written down (Recommended)", plus R165 checker findings 2-5 in the live watcher and
the R163 backlog items). The owner's review rule: one scoped review per change; required fixes are applied afterwards with failing
tests and no re-review, so list every required fix precisely. Work alone (start no other agents). No network.

## Rules
Read-only. Allowed: rg, grep, sed -n, cat, head, tail, ls, find, stat, wc, diff, cmp, sha256sum, python3 for read-only analysis; you
may copy kits to /tmp and rerun their offline suites there. Never open /mnt/data/orderflox-strategies/.env, anything named `secret*`,
`*.har` or a credential/login file; never print keys, e-mail addresses, account names or numbers.

## What to review (your current folder: /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_livepkg2)
- `bot/` vs `prev/bot/` (prev = the deployed kits before the round): the files in `CHANGED_FILES.sha256`
  (`impl_livewatch/live_watch/`: `live_check.sh`, `live_eval.py`, `RUNBOOK_live_watch.md`, new `tests/test_livepkg2.py`;
  `impl_vpskit/`: `SATURDAY_RUN.md`, `docs/RECOVERY.md`, `contingency_c10/tests/test_preflight.py`; `install_ff/`: `install_ff.sh`,
  `tests/test_v6.py`). They are now deployed in `../impl_livewatch`, `../impl_vpskit`, `../install_ff` (identical to `bot/`).
- `CHANGES.md`, `TEST_RESULTS.txt`, the brief `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/prompts/I185_livepkg2.md`,
  the report `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/I185_livepkg2.md`, and `ref/` (R163_livepkg.md items A
  and B and its Backlog, LIVE_WATCHER_REPORT.md, R165_ff6.md, I184_CHANGES.md).

Session verification already done (do not just repeat it; use it): the changed set recomputed from `diff -rq prev/bot bot` is exactly these 9 files, so every
frozen file is byte-identical; `RUNBOOK_live_watch.md` is identical before section 3 and `SATURDAY_RUN.md` first differs at line 383
(Step 32; Step 22 ends at line 307). In the run_all_suites sandbox (fresh /tmp, no network, PowerShell, a7 helpers read-only) every
suite passes on `bot/` (watcher 97, new watcher 17, install_ff 9, test_v6 8, C10 matrix 26 rows, handoff 0 failures, C10 run_suites
case1 and case2 OK, case2 --reviewed fails 4 by design, preflight 7); on `prev/bot` with the new tests 14 of the 17 new watcher tests
fail (the three decision-38 accepted-by-design tests pass by design) and the two new installer resume tests fail. Each C10 case
applied with the exact APPLY.md block on top of the round still passes the watcher suites, the new suite, the matrix and preflight.
The session also read the `live_check.sh` and `install_ff.sh` diffs: the scheduled checks keep their lock, SSH timeout, offset, run
state and wake; the installer change is confined to the resume block.

## Review scope
1. Decision 37: is the on-demand check strictly read-only and bounded, unable to delay or block the owner's switch-off; are every
   scheduled check, timer and `slot boundary` unchanged; can its state or outputs be misread by a later scheduled check; does it
   capture a held first trade's evidence and fee measurement on Tuesday evening (replay Tuesday 22 Dec after 17:00 CT as R163 A
   did); is the SATURDAY_RUN Step 32/34 contradiction resolved without changing Steps 1-22?
   The evidence mode accepts only Tuesday 22 Dec after 17:00 CT (`STAGE2_REOPEN_CT`, `live_eval.py:55`, check at :949-957): if
   Stage 2 moves to a later evening, what must change, and should the date be a setting with a safe default instead (any new
   setting must work when absent from the owner's private `live.env`; `live.env.example` is frozen today)?
2. Decision 38: does the written limit text say exactly what verified mode and discovery accept and reject (no overstatement, no
   understatement), and do the pinning tests tie the documents to the code?
3. R165 findings 2-5 in `live_eval.py`: correct, consistent with the fixed `ord_fe`/`ord_ff`, no new false alert on a valid control,
   tests meaningful (fail before, pass after).
4. R163 backlog: float normalization limited to demonstrated serialization noise, every monetary check as strict as before; the
   execution-reported first-trade fee path keeps the HOLD and recovery alerts and never publishes a cash-only measurement; the
   installer resume binding (saved predecessor hash + newest pin) refuses every mismatch without breaking a valid resume.
5. Backlog 15: the test_preflight copy hardening.
6. Frozen files byte-identical (vps_bundle; contingency_c10 except tests/test_preflight.py; live_state_read.ps1, ssh_dispatch.ps1,
   live.env.example, systemd/, tests/test_live_watch.py, tests/fixture.py, tests/stub_ssh.py; RUNBOOK_live_watch.md sections 1-2;
   SATURDAY_RUN.md Steps 1-22).
7. Anything that would make Tuesday's first live trade monitoring or Wednesday's FastFunded DEMO install unsafe.
Out of scope: strategy sources, the VPS bundle (frozen), C10 (the session applies it separately).

End with a "Required fixes" list (each: file:line, the defect, the failing test to add), an "Owner-first items" list (only items that
change the owner's normal path), a short "Backlog", and exactly one final line: "RESULT: LIVE PACKAGE READY", "RESULT: LIVE PACKAGE
READY AFTER FIXES" or "RESULT: LIVE PACKAGE NOT READY".
