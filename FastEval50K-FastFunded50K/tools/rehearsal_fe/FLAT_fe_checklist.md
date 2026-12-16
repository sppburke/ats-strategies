# FastEval50K flat tests A3-A13 (RUNBOOK_fe.md, DEMO, simulated)

Set DAY to the evening session's trading date. The example is for installation on Thursday 17 Dec.

    DAY=2026-12-18
    H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
    MVID=$(cat /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/10_loaded_mvid.txt)   # seeded by A1's first attempt; never reseed
    BUILD=$(sed -n 's/^BUILD=//p' /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/target.env)   # v40 or v39, as A0 staged and A1 installed
    TAG=$(sed -n 's/^TAG=//p' /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/target.env)
    SR:  f=$H/${TAG}_sr_<step>_<HHMMSS>.txt; bash $H/box_ps.sh $H/state_read.ps1 90 "" > $f   (counts only if exit 0; a new file each time)
    SE:  python3 $H/state_eval.py <stage> $f --day $DAY ...

| Step | Command | Pass |
|---|---|---|
| A3 (>= 17:00) | `bash $H/enable_row.sh flat` | `ROW ON: flat`; anything else = A-abort |
| A4 | SR; SE `flat_start --mvid $MVID --build $BUILD` | VERDICT PASS; R1 = run in the VERDICT line |
| A5 | `bash $H/reconcile.sh FLAT $DAY` | RESULT: RECONCILED |
| A6 | `REQ=$(date -u +%Y-%m-%dT%H:%M:%SZ)`; `bash $H/box_ps.sh $H/manual_on.ps1 60` | Request creation completed |
| A7 | SR; SE `handoff_ack --run R1 --request-utc $REQ` | PASS; AUD7 = accepted audit |
| A8 | `bash $H/disable_row.sh flat_a8`; SR; SE `stopped --run R1 --expect-recovery False --route r1 --min-audit AUD7` | ROW OFF; PASS; REL = A10 release argument |
| A9 | `bash $H/reconcile.sh FLAT $DAY` | RECONCILED |
| A10 | `bash $H/box_ps.sh $H/manual_release.ps1 90 "REL"` | removed: DEMO.manual while holding the instance lock |
| A11 | `bash $H/enable_row.sh flat_a11`; SR; SE `clean_restart --prev-run R1 --prev-route r1 --mvid $MVID --build $BUILD` | ROW ON; PASS; R2, AUD11 |
| A12 | `bash $H/disable_row.sh flat_a12`; SR; SE `stopped --run R2 --expect-recovery False --route r2 --min-audit AUD11` | ROW OFF; PASS |
| A12b | `bash $H/reconcile.sh FLAT $DAY` | RECONCILED |
| A13 | J `$H/fp_5_remove_old_remove.py 300` | rows 271 -> 270; other DEMO row VORB Open / MNQ MAR27 off |

Any FAIL, exit 3 or uncertain step: A-abort (RUNBOOK_fe.md) and nothing else.
