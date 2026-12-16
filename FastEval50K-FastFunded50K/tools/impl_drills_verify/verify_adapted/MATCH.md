# Acceptance suite interface match · 16 Dec

The 130 cases retain their original success conditions. Each new adapter is marked `session match 16 Dec`. Case prefixes below cover the named family. Controls run inside their case and earn no separate pass. The drill files and the original `verify/` suite remain unchanged.

| Subject | PASS | FAIL | ERROR | Exit |
|---|---:|---:|---:|---:|
| [Fixed kit](RESULTS_FIXED.txt) | 129 | 1 | 0 | 1 |
| [Reviewed copy](EXPECTED_ON_REVIEWED.txt) | 0 | 130 | 0 | 1 |

Both runs reached the same 130 distinct cases in the same order. The reviewed output matched `verify/EXPECTED_ON_REVIEWED.txt` byte for byte. The only fixed-kit failure is [F6_duplicate_paper](KIT_FIXES.md). The all-pass criterion remains unmet.

## Isolation and existing adapters

| Cases | Change | Interface and retained check |
|---|---|---|
| All | Point this copy's [README](README.md) command to `verify_adapted`. | Both inputs are mounted read-only. Only the subject directory differs between runs. |
| All | Pin `DRILL_TEST_MODE=offline` and `DRILL_TEST_CT=2026-12-16T18:32:00` alongside the original eleven overrides. | I134's offline shell suites use these switches. CT keeps the projected dispatch interval clear. The guard stub still runs, its error and transition cases still block, and every path override stays checked. |
| All | Keep the session's exact source exception for the real-path refusal in `transport.sh`. | The line exits 78 on the prohibited transport. Other real-path uses, unknown switches, symlinks and tripwire access still fail. |
| F3_restart_runbook | Retain the session's optional closing quote before `restart`. | D2-6 quotes the script path. The required operation and prohibitions on touch, directory reuse and exit-only instructions remain. |
| F5_drill_ps_wrapper | Retain the session's search of the shared transport alongside the local wrapper. | `box_ps.sh` delegates to `ps_run`. The same guard, mask, transport, local timeout and A7 timeout strings remain mandatory. |

## Wrappers and desktop doubles

| Cases | Change | Interface and retained check |
|---|---|---|
| F2_cut_*, F2_bad_duration, F3 restart/recovery, F4_dialog_*, F5_oversize_ps, F6 close cases, F8 wrapper cases | Supply the distinct dated workspace and supervision records from D1-0/D2-0. | These are independent of restart consent, duration and READY. Invalid consent still reaches the unmodified consent check. |
| F2_cut_*, F2_bad_duration, F3 restart cases, F4_dialog_*, F8_cut_without_ready, F8_restart_without_ready | Model an idle watch with a live PID, matching start tuple, occupied lock and acknowledgment copied only after the pause request. | `transport.sh` checks `watch_live` and reauthorizes after the pause. The stub holds the lock for the call and never performs UI work. |
| Same fault wrappers | Use the exact run/kind/evening READY text and an open entry with original leg IDs, 120 seconds of bracket age, recent qualification and health times, and a ten-minute deadline. | `drill_eval.py authorize` uses its own winter clock. Wrapper tests isolate dispatch and recovery. The watch tests independently generate authorization from observations. |
| F8_cut_without_ready, F8_restart_without_ready | Remove just the READY file after the other prerequisites are present. | Both wrappers must still refuse before dispatch. |
| F3_*, F5_oversize_ps, F6_timers, F6_timers_abort and restore cases | Install the same file-backed systemctl under T and PATH. Model `show -p ActiveState` and an empty active-service listing. | `unit_ctl` selects T during tests. Active timers still come from mutable state, while the controller and services are idle. |
| F3_same_start and other process probes | Save the initial start once and the launch timestamp once. Replay the exact initial value in the reused-start case. | `finish_restart` compares process identity over time. Recomputing yesterday on every probe could simulate a new start when the second changed. |
| F3_already_running | Keep the old `start` check and exercise direct recovery with process count one. | D2-7 makes standalone recovery the supported operation. A probe must occur and neither a duplicate launch nor restart evidence is allowed. |
| F3 restart cases, F4_dialog_*, F12_post_* | Provide the exact inspection line for 271 rows and the selected on/off state with the existing final status. Take the D2 offline read just after stop. | `job_result.py` filters generic inspection replies. D2-7/8 require stopped evidence and the disabled row. The failed read, timeout and preflight mutations remain. |
| F4_dialog_* | Require a successful normal restart and end marker before running the staged job against fake dialogs. | This proves that the consented happy path works. The ordinary Yes control and each adverse prompt assertion still run. |
| F6 restore cases including F6_verified_start_write | Seed the four saved contract lines, saved active timer names, paused units and zero chart counts. | Common step 1 and Restore and abort describe this post-close state. The digest, heartbeat, partial restore and write failures remain independent. |
| F6 close and timer cases | Resolve awk to the mounted `/usr/bin/mawk` when the alternatives link is absent. | `pause_timers` uses awk to extract the actual saved unit names. Neither test namespace mounts host /etc. |
| F6 status, close and restore cases | Recognize the rendered inventory title, month and action. Track paper, ES and NQ independently through close and restoration. | `charts_drill.sh inventory` can read or close one named chart. Unknown renderings fail. Empty KEEP, failed paper close, independent forward restore and the timer assertions remain observable. |
| F6 restore cases | Supply both roots' session day, building coverage, 30 prior sessions and timestamped bar ages. | `restore_forward` requires these fields. The stale case still returns day-old bars and the failed transport still returns 9 with otherwise healthy data. |
| F6_stale | Recognize only the inline freshness assertion's exact stderr at its source line paired with shell exit 9. | The verifier rejects stale timestamps via Python assert. Other tracebacks remain interface errors. The control must succeed, the heartbeat must be reached, and the adverse restore must fail without reporting success. |
| F6_duplicate_paper | Render the month and paper action, stub the sa import, model the indicator list and Cancel, and prove one valid paper chart closes. | The inventory job can now inspect the first chart and detect the duplicate. All keys, invokes and closes are recorded. The original zero-action assertion remains a failure beyond F6, explained in [KIT_FIXES.md](KIT_FIXES.md). |

## Startup and watch

| Cases | Change | Interface and retained check |
|---|---|---|
| F7_watch_expired, F7_watch_malformed, F9_watch_fallback | Set PACE_UNTIL to 18:27, use the fixture's evening and first PRE, and stub only the evaluator's command entry point in the disposable copy. | The runbook places pacing between START_BY and WINDOW_OPEN. `baseline.py validate` needs the original environment reader and time parser. Expired time and nonnumeric delay remain the individual mutations. |
| F7_enable_without_watch | Keep the shell clock at 18:20. | This removes the unrelated expiry refusal. Common step 3 still requires an active watch and START before enable. |
| F7_pre_unrolled, F7_pre_changed_cash, F7_pre_changed_ids | Run an unchanged, correctly rolled two-PRE control in a separate directory and require both adverse-run jobs to execute. | The two PRE commands and immutable first snapshot follow D1-0/D2-0. The adverse second response and snapshot-preservation checks remain intact. |
| F9_watch_fallback | After START, supply the result notification without an enable attempt, then issue INVALID. Record the HOLD stub via either PowerShell transport. | This mirrors the fixed kit's `broken_before` test. Expiry by itself exits without invoking the evaluator. Require its actual invalid decision, no attempt, no request and no HOLD file. |
| F8 and F9 evaluator cases using first() | Show the entry at 18:30:02, then a marked advancing read and the same Working pair at 18:30:21. Repeat healthy reads and views through 18:31:28. | Common step 5 and `healthy()` match the signal to an already observed entry. Reads stay fresh for qualification. The final good view at 18:32:21 is 120 seconds after first qualification. |
| Same cases | Check no early READY at 18:31:28. | The reviewed copy ages the bracket from 18:30:02. This intermediate check is at 86 seconds on that clock and 67 on the fixed clock, before either reaches 90 seconds. Both versions continue to the original assertion. |
| F8_interrupted_replaced_accepted | Remove the target at 18:31:29 after the last intervening control. | The interruption still precedes 90 seconds. The replacement IDs and Accepted stop are unchanged. |
| F8_armed_no_entry, F8_end_without_begin | Supply a well-formed begin or orphan end marker for the correct run. | An otherwise valid marker still cannot advance the wrong phase. |
| F8_overlong_fault_end and F9 evaluator cases | Use the four marker fields utc, kind, run and evening. Check the fixed READY and original IDs, then send a real `fault_begin`. | `transport.mark` and `drill_eval.py` bind the event to that run. The tests require an accepted transition into FAULT_ACTIVE. |
| F8_overlong_fault_end, F9_outage_without_pair and D1 post-fault cases | Allow multiple seven-second reads per minute. Send a held, advancing pair inside the confirmed cut, then distinct duration, connected and end markers. | D1-6/7 require that pair and at least 60 seconds from confirmation. The overlong case keeps a valid pair and 188 seconds elapsed. The no-pair case omits only the pair. |
| F9_failed_handoff, F9_exhausted_ack, F9_stale_account, F9_stale_state, F9_early_account | Require ordinary reconnect to reach POST_FAULT before injecting the adverse observation or request. Timestamp seeded state verdicts. | The valid control proves marker and pair acceptance. Failed requests, exhausted acknowledgments, unusable replacements and the 18:33 account at 18:45 stay adverse. |
| F9_flat_unresolved | Supply D2 zero, stopped and restart markers and a recent unresolved state verdict before the flat view. | D2-7 requires the down interval. A fresh verdict/view pair reaches the unresolved branch and still must never request HOLD. |

## State, account and release

| Cases | Change | Interface and retained check |
|---|---|---|
| F10_d1_*, F10_d2_* | Supply `--evidence R` when the state CLI declares it. | This follows the watch's stage call. Both versions receive identical full log reads, run ID, balance and verdict checks. |
| F10_d1_*, F11_*, F12_post_* | Share a run-bound D1 fixture with the entry at 18:30:01, original leg IDs, dispatch at 18:32:00, confirmed cut at 18:32:01, outage pair, verified duration at 18:33:02 and completion at 18:33:05. | `fault_times` and `observations` compare the independent watch and controller evidence to the log. Account or log mutations cannot move the fault window. |
| F10_d2_* | Save one earlier offline snapshot and exact disabled-row inspection. Apply the same log and heartbeat mutation to both snapshots. | D2-8 requires a successful offline stopped check and preservation after start. Matching snapshots alone cannot reject the adverse input. |
| F10_d2_late_heartbeat | In addition to 18:45:59, test an audit at 18:32:09 between shutdown at 18:32:05 and the offline read at 18:32:10. | This isolates the shutdown chronology from a future timestamp relative to acquisition. Both audits must be refused. |
| F7 account cases, F11_* | Use the kit's `baseline.py render` command when available, preserving the original template checks and direct rendering for the older CLI. | `drill_reconcile.sh` embeds the observations module, manual IDs, verified fault interval, original entry and legs, and saved PRE. Both versions execute their own rendered job against the same private SQLite database and matching tabs. |
| F12_post_* | Add a successful flat control with the full D1 gate, stopped read, qualified outcome and timed exit. Run each mutation in a fresh directory with a fresh event log. | `baseline.py gate` and Stopped reconciliation and release require successful fault, handoff and settlement checks. The control must expose success and A10. Every adverse summary must suppress both and return nonzero. |
| F12_post_no_entry, F12_post_pre_fault_closed, F12_post_emergency, F12_post_failed_ack, F12_post_recon_fail | Keep the unexercised paths free of fault markers. Supply valid markers on the remaining paths and a present switch on the failed-ack path. | This separates absent fault, emergency, failed acknowledgment and failed reconciliation. A switch alone cannot demonstrate acknowledgment. |
| F12_emergency_D1_8, F12_emergency_D2_9 | Read each numbered paragraph together with the shared Handoff and emergency procedure, or its original table row. Require both operation names and compare their order across line breaks. | Each fixed step points to the same ordered procedure. A missing operation or close-first instruction cannot pass. |

## Run conditions

Run one subject at a time with the [README command](README.md). The fixed path is `../impl_drills/drills` and the reviewed path is `../review_drills/drills`. Keep the tripwire file untouched during each run. A concurrent suite self-test or a recursive comparison that reads the same inert file can trigger its open detector.

The outer `--unshare-net` attempt stopped before running tests because bubblewrap was denied a NETLINK_ROUTE socket during loopback setup. These runs used the README's existing loopback-only workspace, omitting only that outer flag. The runner checked interfaces and routes twice, masked the entire box folder, used the private nested filesystem and blocked sockets, connect, setns and io_uring_setup. All dispatches used stubs. Neither kit's own tests ran.
