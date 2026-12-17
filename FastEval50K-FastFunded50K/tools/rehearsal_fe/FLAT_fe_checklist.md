# FastEval50K flat tests A3-A13 (RUNBOOK_fe.md, DEMO, simulated)

Set DAY to the evening session's trading date. The example is for installation on Thursday 17 Dec.

    DAY=2026-12-18
    H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
    MVID=$(cat /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/10_loaded_mvid.txt)   # seeded by A1's first attempt; never reseed
    BUILD=$(sed -n 's/^BUILD=//p' /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/target.env)   # require v44
    TAG=$(sed -n 's/^TAG=//p' /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/target.env)
    SR:  f=$H/${TAG}_sr_<step>_<HHMMSS>.txt; bash $H/box_ps.sh $H/state_read.ps1 90 "" > $f   (counts only if exit 0; a new file each time)
    SE:  python3 $H/state_eval.py <stage> $f --day $DAY ...

Use Bash with Thursday's `TAG=1217`, `BUILD=v44` and A1's loaded MVID. Define these helpers before A3. Capture the complete masked output once per step under `$H`. The first line records the actual command exit code, leaving the job's last line intact. Retain failures, all SRs and the other row receipts for procedure F. Do not repeat a step to replace a receipt.

```bash
flat_receipt() (
    umask 077
    set -C
    local step=$1 file output rc=0
    shift
    [[ $TAG == 1217 && $BUILD == v44 ]] || return 2
    file="$H/${TAG}_${step}_$(TZ=America/Chicago date +%H%M%S).txt"
    if compgen -G "$H/${TAG}_${step}_*.txt" >/dev/null; then return 2; fi
    exec 3>"$file" || return 2
    output=$("$@" 2>&1) || rc=$?
    printf 'command exit %d\n%s\n' "$rc" "$output" >&3 || return 2
    printf '%s exit %d\n' "${file##*/}" "$rc"
    return "$rc"
)

flat_remove() (
    set -o pipefail
    bash /mnt/data/orderflox-research/box/a7/job.sh "$H/fp_5_remove_old_remove.py" 300 2>&1 |
        tr -d '\r' | python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'
)
```

For each step require exit 0 and verify its private receipt before continuing. The six files are `1217_a5_reconcile_<HHMMSS>.txt`, `1217_a6_manual_on_<HHMMSS>.txt`, `1217_a9_reconcile_<HHMMSS>.txt`, `1217_a10_release_<HHMMSS>.txt`, `1217_a12b_reconcile_<HHMMSS>.txt` and `1217_a13_remove_<HHMMSS>.txt` (CT). Keep the underlying reconciliation detail too.

| Step | Command | Pass |
|---|---|---|
| A3 (>= 17:00) | `bash $H/enable_row.sh flat` | `ROW ON: flat`; anything else = A-abort |
| A4 | SR; SE `flat_start --mvid $MVID --build $BUILD` | VERDICT PASS; R1 = run in the VERDICT line |
| A5 | `flat_receipt a5_reconcile bash "$H/reconcile.sh" FLAT "$DAY"` | RESULT: RECONCILED |
| A6 | `REQ=$(date -u +%Y-%m-%dT%H:%M:%SZ)` then `flat_receipt a6_manual_on bash "$H/box_ps.sh" "$H/manual_on.ps1" 60` | Preserve the entire `Request creation completed at … UTC` line including fractional seconds. Keep REQ for A7. |
| A7 | SR; SE `handoff_ack --run R1 --request-utc $REQ` | PASS; AUD7 = accepted audit |
| A8 | `bash $H/disable_row.sh flat_a8`; SR; SE `stopped --run R1 --expect-recovery False --route r1 --min-audit AUD7` | ROW OFF; PASS; REL = A10 release argument |
| A9 | `flat_receipt a9_reconcile bash "$H/reconcile.sh" FLAT "$DAY"` | RECONCILED |
| A10 | `flat_receipt a10_release bash "$H/box_ps.sh" "$H/manual_release.ps1" 90 "$REL"` | removed: DEMO.manual while holding the instance lock, gate and lock kept |
| A11 | `bash $H/enable_row.sh flat_a11`; SR; SE `clean_restart --prev-run R1 --prev-route r1 --mvid $MVID --build $BUILD` | ROW ON; PASS; R2, AUD11 |
| A12 | `bash $H/disable_row.sh flat_a12`; SR; SE `stopped --run R2 --expect-recovery False --route r2 --min-audit AUD11` | ROW OFF; PASS |
| A12b | `flat_receipt a12b_reconcile bash "$H/reconcile.sh" FLAT "$DAY"` | RECONCILED |
| A13 | `flat_receipt a13_remove flat_remove` (masked J) | rows 271 -> 270, every other row unchanged and off, other DEMO row VORB Open / MNQ MAR27 off. Require no timeout and the job's own final nonempty line `[exit 0]`. |

Any FAIL, exit 3 or uncertain step: A-abort (RUNBOOK_fe.md) and nothing else.
