# FastEval50K · Simulation DEMO only

**Decision A requires independent requalification. Stop after A13.** [R131](../reviews/R131_code_review_v37.md), [R133](../reviews/R133_code_review_v38.md) and [R135](../reviews/R135_code_review_v39.md) cover v37, v38 and v39 respectively. R135 prefers v39 for evaluation regressions and conditional supervised empty-schedule flat tests. R133 prefers v38 over v37. The build is chosen at staging. No supplied build has calibration or unattended rehearsal approval. This package grants no operating approval.

## Scope and custody

Use one unchanged numeric DEMO account on Simulation, connected order and price services, NinjaTrader 8.1.9.1, evaluation mode, active MNQ MAR27, Chicago standard time, synchronized Windows and Linux clocks, exclusive strategy and desktop access and an empty job queue. Independently verify the frozen nine orders and five executions, fees, attachments, OCO, history, zero signed positions, no working orders and USD 50565.08. No other submission authority, intervention, pending recovery, unknown window or manual order demonstration. Preserve both state folders. Their locks are independent.

Use the installed Session Agent, guard, PowerShell and chart/Analyzer dependencies with their reviewed paths. Guard status 1 alone permits dispatch. A block, timeout, missing dependency or unknown status stops dispatch. Normal weekday blocks include 06:25–06:45, 07:25–07:45 and 08:10–08:30 CT. Keep the playback mask and DEMO redaction. Retain restricted, new evidence files with timestamps, statuses and the complete output. Always check the last nonempty desktop result and positive evidence. A timed-out Linux job can still execute in Windows. Never retry a switch based on a timeout.

SR means a new full state read without a time filter. SE means the corresponding state evaluation with the accepted identity and trading date. Require exit 0 and the expected PASS. Exit 3 leaves recovery unresolved. Preserve raw log counts and SHA256 values from the remote read, not a hash of the masked transcript.

## Machine-only prerequisites for Decision A

Record the actual checks below before the migration. Obtain independent acceptance of all four, including the identity of the reviewer and the location and hash of each original record. Keep the preflight evidence with the independent review. Missing, inconsistent or unverifiable evidence ends the attempt. Offline fixtures cannot supply any of these prerequisites.

| Required source | Verification on the approved installation |
|---|---|
| Wednesday's independently accepted **FastPass50K v33** installation and supervised flat record | The reviewer checks original install and loaded Output, actual A11 R2 and full UTC, frozen A12 count and raw digest, all watchdogs stopped and A12b FLAT. Match the independent receipt below. After staging, run `python3 "$H/install_next/pins.py" verify_stage "$EVENING" "$BUILD" "$V33_RECEIPT"`. Installer step 1 repeats the old full SR, runs_check, v33 r2 stopped SE and digest-pinned old FLAT. `pins.py bind` and `place.ps1` tie source, record, heartbeat and log to the old lock. Repeat exclusion before A3. Historical v31 or a newly constructed receipt is insufficient. |
| Installed v3 reference archive | The reviewer independently checks original custody and runs `python3 "$H/compare_full.py" "$REF"` with REF set to the independently retained comparison copy. The default installed reference is `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_1214/nt_chain_2.csv`. Require normalized SHA256 `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`, 3,853 ordered rows, and IDENTICAL including raw bytes. Repeat on each distinct new Analyzer CSV at step 10. Comparing a candidate to itself cannot substitute for the independent copy. |
| Reviewed operating dependencies | Check the independent deployment manifest with `sha256sum --check "$DEPENDENCY_MANIFEST"` on Linux and compare Windows hashes using Get-FileHash. Cover actual job, direct-run, upload and download scripts, Session Agent and queue, PowerShell, NT 8.1.9.1, ntui, pywinauto, UIA, chart close/restore, compile, DLL, paper and snapshot tools, Analyzer runner, guard, masks, Python with zoneinfo, Bash, timeout, service manager and findings watcher. Verify synchronized CT/UTC and writable private evidence and alert delivery. Require the guard's documented clear status 1. Check scoped UIA selection, TextPattern and Element3 ShowContextMenu on the exact grid and Output controls in an approved replica, including popup ownership and modal rejection. Verify live read-only census and Output identity on the installation. Check the installed Core assembly and database state mapping against known independent observations before B. No keyboard fallback, retries or prompts answered by automation. |
| Independent Simulation cash and account recorder | Prove raw account identity, source counts, native sequence continuity, UTC coverage, ordered cash events and opening and closing snapshots from an independent recorder. Compare all signed positions, orders, executions, protection, charges and cash against separate account and database reads. Require ACCOUNT and twice-observed FLAT as prescribed. For R1 and R2 use the exact `flat_cash.py` invocations in the [checklist](FLAT_1216_checklist.md) against each stopped SR. A transcription alone cannot establish native completeness. Any transient movement, disconnect, unknown instrument or gap ends qualification. |

### A · Verify Windows capabilities before staging

* Verify the reviewed `python.exe -I -` and pywin32 under both the direct PowerShell account and Session Agent. Compare the Documents path, software versions, timezone, file IDs and raw hashes. Verify metadata-only access to the locked instance and gate, FILE_DISPOSITION_INFO on a disposable switch under an exclusive lock, and a failed deletion on mismatched evidence in an approved replica. Confirm that masking and transport preserve every digest and JSON line. Check CT clock skew within two seconds.
* Verify the exact nonmodal Strategy Analyzer Window, process, owner (unowned top level or Control Center), visible BacktestType property, New menu, Strategy selector, FastEval folder and FastEval50K item. Require UIA Expand, Collapse, Invoke and Close, newly owned popups, stable runtime IDs and foreground checks. Verify the 270-row Strategies grid exposes ShowContextMenu and a single owned New Strategy item, and the new Strategies editor belongs to Control Center. Leave any unexpected window untouched.
* Confirm the same-day NT log format, append-only coverage and timely records outside and within each test interval on the reviewed replica. Any missing capability blocks A. Never loosen checks to fit a different desktop or log layout.

### A · Supervise both OFF decisions

The supplied strategy and UIA do not establish atomic exclusion of exposure changes. Use **owner mode** for the supplied installation. A8 and A12 do a read-only preflight. The owner must be at the console with a live independent account view, a monitored terminal and a clear queue. At the time-limited prompt inspect the exact row, connected Simulation account, all positions, orders, executions, current log and audit, and the A6 gate and expected switch disposition. Only if still idle and unchanged, turn that one row off by hand once and type `OFF` in the terminal before expiry. The reply alone cannot establish shutdown. A fault, uncertainty, time limit or missing prompt ends the checkpoint. Never respond to a blocked dialog by automation.

Automated A OFF requires a separately implemented and independently reviewed **cooperating strategy or platform interlock**. None is supplied or claimed for these builds. Keep `FLAT_OFF_MODE=owner` unless that prerequisite has been met and separately authorized before setup. The optional `interlocked` mode requires `ntui.flat_off_interlock(account, run, box, expires)` to acquire exclusive authority for that exact live account, run and UIA target. It must refuse a pending fault, independently verify flatness, return literal True on entry only when protected, and serialize all exposure, authority, target and fault changes through actual invocation or atomically veto the invocation. No delayed invocation, suppressed exceptions or retry. A file lock, foreground check or human observation alone cannot supply this guarantee. Verify fault races including provider return and expiry on the actual platform before accepting any such implementation. Absent or rejected interlock stops that attempt. No fallback between modes.

## A0 · Independently bind the predecessor

Use this migration only with an accepted, settled FastPass50K v33 predecessor and no prior FastEval50K DEMO state or installed source. Require independent review of its R2, frozen A12 and stopped A12b FLAT, A11 UTC audit, build and loaded module. No pending marker, held authority or outstanding run. The supplied held v31 evidence and a fresh heartbeat cannot establish this baseline.

Set `V33_RECEIPT` to the absolute location of the accepted record kept independently of the stage. Require one ASCII line terminated by LF in this field order. Substitute actual values for angle-bracket fields throughout this document.

```text
FastPass50K v33 <old-trading-date> <old-R2> <old-A11-UTC> <old-A12-count>:<old-A12-sha256> <old-loaded-MVID>
```

Run from the project folder on the approved weekday before the break. Choose the independently approved build once here. The example selects v39. For an independently approved v38 or v37 installation, replace that assignment before staging. Verify the selected review hash against `INSTALL_BUILDS` in [pins.py](install_next/pins.py). The installation pins are separate from the supervisor's build list. Set `REF`, `DEPENDENCY_MANIFEST` and `V33_RECEIPT` from the checked originals above.

```bash
set -euo pipefail
umask 077
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1
unset CAL_MOCK_DIR CAL_JOB CAL_GUARD CAL_MASK CAL_EVIDENCE CAL_SETUP_EXPIRES
H="$PWD/tools"
EVENING=$(date +%F)
DAY=$(date -d "$EVENING +1 day" +%F)
BUILD=v39
export FLAT_OFF_MODE=owner
I="$H/install_next/$EVENING"
test -s "${V33_RECEIPT:?independent accepted v33 record required}"
sha256sum --check "${DEPENDENCY_MANIFEST:?reviewed dependencies required}"
test ! "${REF:?independent v3 comparison copy required}" -ef /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_1214/nt_chain_2.csv
python3 "$H/compare_full.py" "$REF"
bash "$H/install_next/stage.sh" "$EVENING" "$BUILD" "$V33_RECEIPT"
python3 "$H/install_next/pins.py" verify_stage "$EVENING" "$BUILD" "$V33_RECEIPT"
sha256sum "$BUILD/FastEval50K.cs" "$I/FastEval50K.cs"
```

Verify `target.env`, both queues, predecessor copy, legacy reader/evaluator and source hash against [pins.py](install_next/pins.py) and the independent review. No inherited build, seed or reused directory.

## A1 · Install under supervision

Launch once. The dated launcher waits until 16:00:15 Chicago. The installer accepts entry in the weekday 16:00–16:50 break. Supervise the entire operation and preserve its dated log.

```bash
bash "$H/install_next/launch_1600.sh" "$EVENING" "$BUILD" "$V33_RECEIPT"
```

1. Require the independently pinned v33 r2 stop and all runs stopped, old stopped FLAT, unused new inventory, old disabled row removed or verified absent, and independent 270-row all-off census. Preserve the old source byte-for-byte in StrategyArchive outside Strategies under the evening date. The installer checks old source, switch inventory, record, heartbeat and log under the old lock before moving. New source placement must be exclusive.
2. Require successful compile rewrite and verified label, DLL hash and file MVID, verified paper configuration backup, successful paper and forward restoration, matching snapshot without old source and a fresh Analyzer picker. Require exclusive creation of all scripts and evidence. Verify raw DLL and MVID against the preserved copies before paper replacement and again at snapshot and seed checks. Require exactly one DLL hash in the entire current capture. Any second hash, collision or changed capture aborts without reuse. Resolve unexpected prompts under the abort procedure. Never automate an answer.
3. Verify both distinct historical runs, reviewed settings, window clear and independent Output read, complete platform log coverage, stopped runner, successful metadata and exact byte matches to the pinned 3,853-row installed v3 reference. Each attempt has its own directory. Check `eval_ntlog_before.txt`, `eval_ntlog_count.txt` and metadata together. Require the same daily files and original byte prefixes, a single continuous log spanning before start through after runner stop, and newly appended, timed entries during the actual metadata interval. The reader allows 25 seconds for a trailing record. Silent, malformed, rotated, truncated or unverified intervals fail. The first baseline's verified Output establishes the **loaded** MVID. Record the file ID separately and preserve any difference for review. The extreme run and qualification must reproduce the seed.
4. Require successful ACCOUNT reconciliation, zero new DEMO files again, the qualified receipt naming the exact loaded module, successful exit and the dated DONE line. Follow the [executable A2–A13 checklist](FLAT_1216_checklist.md). Monitor independent cash events and full signed account inventory throughout both runs. Recheck after any rollover. Only supervised A10 can remove the manual switch on the accepted R1 stop.

## A2–A13 · Preserve the evidence

Follow the [four checklist checkpoints](FLAT_1216_checklist.md) once in order. Verify both independent exports and the saved `lastEod`, `confirmedDate`, `modelDate` and `dayPnlDate` against the verified trading date. Require the exact successful session and advancing post-FLAT audits. Keep the raw log prefix, gate, request identity, record and heartbeat evidence through each stop. Verify `A8.json` and `A12.json` against the corresponding active, dispatch and stopped SRs. Both stopped FLAT reads must agree with that evidence. Require a single verified switch release under the R1 instance lock and the original gate through R2. Verify A13's post-removal stopped FLAT before accepting the receipt. Missing proof ends A.

## Supervised abort procedures

**Before placement or during a partial move.** Stop the installation, keep the queue under observation and preserve the last successful step. Determine whether FastPass50K.cs remains installed, was archived or is in an indeterminate state. Record hashes and locations for both source names, the upload, archive, current DLL, chart/configuration state, backup and every partial output. Never move anything back, overwrite, clear evidence, retry placement or proceed to enable. Include both class inventories whenever either could exist.

Inspect the FastPass50K row or its absence, VORB and all enabled accounts independently. Use the staged old reader and evaluator with the independently recorded v33 values, runs_check and the pinned legacy FLAT job for an accepted old stop. Use the legacy folder and lock for old authority. If a different run exists, identify its own disposition and escalate the discrepancy. Verify the new folder separately with empty.ps1 or, if any evidence exists, the new reader and new identity. Never infer old exclusion from a new lock, row absence or an old receipt alone. Require independent stopped account reconciliation and owner review of any partial installation, uncertain chart restoration or unfinished job.

**After placement or during A.** Keep both directories, archives, switches and markers. Stop all later checkpoints, including release. Treat an uncertain form save or enable as potentially active. Determine outstanding queue disposition and inspect the exact row, current run, provider inventory, signed exposure and protection. Unknown or open exposure prohibits OFF. The owner handles unresolved cases under RECOVERY §§2–6 for the installed build ([v37](../v37/RECOVERY.md), [v38](../v38/RECOVERY.md), [v39](../v39/RECOVERY.md)), including any manual handoff. There is no automatic rollback. Only after proven idle, independently settled inventory and an empty queue may the owner establish OFF and verify the full grid or verified row absence.

Require fresh SR, all identified watchdogs stopped, stationary SE on the actual run with its marker and correct route, then ACCOUNT and pinned stopped FLAT for a clean run. Any trading history requires a full stopped accounting including executions, fees, orders and positions. With no new run, verify queue completion, inspected OFF or absence, exclusive instance lock and unchanged complete inventory and hashes on two reads at least 20 seconds apart. Preserve an unresolved finding for any missing proof. No automatic restart, compensation, release, or B after an abort.

## Successor and first eligible evening

An existing FastEval50K installation requires a **separately reviewed same-class upgrade**. The fresh v33 mover and empty-folder checks deliberately refuse it. First establish the actual last accepted build, loaded ID, R2, audit and stop digest, current state hashes, stopped reconciliation and independent exclusion of both classes. Save the complete state in place. With the queue empty, all rows independently OFF, old authority excluded and the matching exclusive locks held, check the source and state again. Archive the installed source to a fresh dated location outside Strategies and verify the archive before exclusive successor placement. Keep the entire FastEval50K log, record, heartbeat and lock history. Require reviewed state compatibility and initial restart continuity against the accepted predecessor. A changed format, marker, ambiguous history or missing stop requires owner reconciliation and a reviewed migration before proceeding.

For an upgrade, or a delayed authorization after A, use a separately reviewed dated qualification that supports existing state. Recheck source, loaded module, compile/snapshot evidence, both new regressions, the actual most recent stopped predecessor and independent account baseline. The first flat run must use verified restart continuity instead of assuming an unused folder. Repeat both supervised flat runs and the final removal for the intended trading date. Refresh session, approvals and actual-build rehearsal evidence. If still on v33, stage the fresh migration for the first eligible install break instead. Never relabel an old directory or copy an earlier authorization. Skip the evening if any gate runs late.

## Independent first unattended rehearsal

Use [the isolated rehearsal procedure](REHEARSAL.md) only after independent authorization for a separately approved successor. The qualifying account must remain at its frozen baseline. No rehearsal command is authorized there. Independent custody, restoration, repeated measured normal and fault trials, a reviewed lab transport and verified revision parity are required before operational review. Preview and mock results cannot create a receipt.

## B · Future unattended service

Only proceed on the first eligible evening after independent approval of the successor, this installation route, the tools and B including C. Add a newly reviewed source pin and verify all diagnostics before admitting a successor. The owner must have an independent residual recovery route. No human is stationed at the machine during B or C. No concurrent jobs. The reviewed close is 18:30 Chicago on the evening before DAY. Verify actual market holiday hours, active contract, session template, exposure, queue, clock offset and notification delivery immediately before admission.

Keep exact single-line ASCII records, each with one final LF, under the dated installation directory. The installer writes `qualified` and A13 writes `flat`. Independent reviewers supply the remaining three after checking original evidence. Preserve reviewer identity, timestamps and evidence alongside the receipts. These strings describe the format and grant no approval.

| File | Required line |
|---|---|
| qualified | `FastEval50K <BUILD> <MVID>` |
| flat | `<DAY> <R2> <AUD11> <COUNT:SHA256> <MVID> <BUILD>` |
| session | `OPEN <EVENING> <DAY> CME-US-INDEX-ETH 18:30 CST MNQ-03-27 ACTIVE EXCLUSIVE QUEUE-CLEAR` |
| rehearsed | `E2E-NO-DIALOG TIMING-PASS <BUILD> <MVID> <source-sha256> <on-ms> <B3-ms> <booking-to-inspected-OFF-ms> <booking-to-stop-ms> <B6-ms> <REV>` |
| approved | `CAL+TOOLS+SUPERVISOR+FLAT/<DAY>/18:30/50565.08/<R2>/r2/<MVID>/<BUILD> <AUD11> <COUNT:SHA256> <source-sha256> <REV>` |

Use complete UTC audits ending in Z, lower-case 32-hex R2, positive decimal line count, lower-case SHA256 and the lower-case loaded GUID. REV is the lower-case SHA256 printed by `(cd "$H" && python3 -B -c 'from cal_service import revision; print(revision())')`. Match it to the independently witnessed supervisor, predicates and UI jobs. Recheck the separate dependency manifest. Rehearsal values are measured maximum positive integer milliseconds, capped in order at 1890000, 540000, 45000, 54000 and 378000. Keep additional margin if observed variability requires it. See [the timing and recovery contract](../SUPERVISOR.md). Never sign off on simulated timings or a path requiring a dialog response.

Use the following command block only on that authorized route. Run the preview first, then start the one-shot service at 17:40. Keep the user manager alive through resolution and verify independent failure monitoring, writable local spool and findings watcher. Ensure the manager also has no test overrides.

```bash
read -r DAY R2 AUD11 A12 MVID BUILD < "$I/flat"
cal_args=("$DAY" 18:30 50565.08 "$R2" r2 "$MVID" "$BUILD")
bash "$H/cal_supervisor.sh" --dry-run "${cal_args[@]}"
systemd-run --user --unit="fasteval-cal-$DAY" --property=KillMode=mixed \
  --property=TimeoutStopSec=100min --property=Restart=on-abnormal \
  --property=RestartForceExitStatus=4 --property=RestartSec=15s \
  /usr/bin/bash "$H/cal_supervisor.sh" "${cal_args[@]}"
```

B1 rechecks the stage, session, rehearsal, approval and stopped R2 before consuming authority and preparing the disabled row. B2 rechecks before enable and requires independent ON by 18:15. B3 requires a distinct scheduled R3, clean restart with predecessor route r2 and FLAT before 18:25. Require the correct current session date, confirmed cash, zero model and daily result, floor, room and trading status. Both new successful audits must dispatch after completed FLAT plus the clock allowance. Repeat after rollover. No scheduled connection deferral. B4 compares every timed database view to the UI and strategy throughout the single long, both children and ten-minute deadline. A transient empty transport outage alone may use the 30-second monitoring limit. A failed guard, expired worker or contradictory evidence starts C immediately. B5 requires complete terminal history and commission HOLD before 18:43. Monitoring continues through inspected OFF before both booking +50 seconds and 18:45. Require the stop Note before booking +60 and B6 stationary r3 and pinned CAL before 18:52. Preserve B5 terminal account history and observed entry cash. The supervisor supplies `reconcile.sh CAL` with its seventh argument, the stopped evidence file. Require inventory, record and heartbeat bytes, log digest, database and terminal account evidence to agree through both observations, with no cash conflict. Missing entry evidence or a disparity leaves an owner finding. Posting remains unverified.

## C · Recovery and owner obligations

On armed failure the service first requests gated manual HOLD independently of the desktop. A failed transport, pre-existing switch or previous transition cannot prove the current request. Only current acknowledged authority plus proven flat terminal inventory permits a single recovery OFF. An open position or surviving protection blocks it. The only permitted manual transition is the exact gated ON for the current run after its manual HOLD. A marked close may also have the expected commission reason during booking. An exposure or ownership fault, lost protection, guard dispute, intervening database conflict or unauthorized transition permanently bars automated OFF for this attempt, even if later evidence looks clean. The latest accepted active and dispatch audits, booking and acknowledgment must all be covered by the frozen stop. Suspect queue disposition, interruption or a previous uncertain OFF prevents another dispatch. A missed entry still needs its own shutdown and pinned FLAT. The separate no-start proof requires no enable dispatched, a completed queue, inspected OFF, exclusive lock, unchanged R2 and stopped FLAT. A stale R2 alone proves nothing about an attempted enable.

Recovery OFF expires at 18:54 at the latest. At 18:55 the only remaining protective work is a bounded HOLD attempt and notification. Any missing OFF, verified stop or stopped reconciliation remains an explicit owner obligation. No automated Close, cancellation, confirmation, second enable, agent restart or switch release.

The supervising Claude session may read masked evidence and relay every finding immediately, including uncertainty and the evidence location. It cannot act on the machine, change approvals or intervene in the service. Delivery failure leaves pending findings for retry. Check the service journal and spool independently if alerts fail. Before END publication the service commits one disposition with its pending message. Restart relays that exact committed notification only. An uncommitted obligation enters recovery-only handling and stays unresolved until proven otherwise. Exit 4 requires immediate journal and delivery inspection. A deliberate systemd stop can suppress automatic restart. The owner must verify the remaining obligation independently after any service or host loss.

Only the owner handles residual orders, dialogs, positions and manual recovery after automation yields. Verify pending work and provider inventory first. Preserve existing protection and account for a still-scheduled row before another session. Follow the installed build's RECOVERY, complete OFF, prove shutdown and fully reconcile all stopped evidence and actual cash postings. Keep the switch and marker pending owner review. Under exclusive supervision with the service stopped and its lock held, record the signed resolution and archive the outstanding obligation intact with the evidence only after verifying all deliveries and disposition. Never clear a spent authorization. No automatic ordinary trading follows.
