# Offline drill acceptance tests

<!-- session match 16 Dec — run the adapted suite. Keep the original case catalog below. -->
See [MATCH.md](MATCH.md) for the fixed-kit interfaces, additional controls and results. The case catalog below records the original assertions and adapter descriptions. [KIT_FIXES.md](KIT_FIXES.md) explains the remaining strict UI assertion.

From `bot/impl_drills_verify`, set `kit` to the drills directory being tested. This example uses the reviewed copy.

```bash
kit=$(realpath ../review_drills/drills)
bwrap --unshare-net --die-with-parent \
  --ro-bind /usr /usr --symlink usr/bin /bin \
  --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --dev /dev --proc /proc --tmpfs /tmp \
  --tmpfs /mnt/data/orderflox-research/box \
  --ro-bind "$PWD/verify_adapted" /tests --ro-bind "$kit" /subject \
  --chdir /tmp /tests/run.sh /subject
```

The adapted runner is `verify_adapted/run.sh <path to drills/>`. It expects Linux with nested bubblewrap support, Bash, GNU utilities, awk, `flock`, `libseccomp.so.2`, Central zone data and system Python 3.10+ with SQLite. No downloads, accounts, config files, external agents or services are needed.

* A complete acceptance run exits 0 only if all cases pass. Exit 1 means at least one assertion failed. An interface or fixture `ERROR` returns 2. Treat any startup refusal, incomplete run or unexpected exit as no acceptance.
* `EXPECTED_ON_REVIEWED.txt` is the actual 130-case output on `review_drills/drills`. The 130 failures and exit 1 are intentional for that copy. There are no expected-failure annotations or inverted success codes. Each listed test must pass on a corrected kit. Internal controls such as a valid POST or a safe dialog never earn a separate pass.
* The recorded run used the workspace's existing loopback-only namespace, the outer filesystem mounts above and the runner's inner isolation. This workspace blocks creating an additional network namespace at loopback setup. Use `--unshare-net` in the session invocation above.
* The initial one-cent fee test passed on the reviewed code because its floating-point difference exceeded 0.01. `F11_over_half_cent` uses 1.888 against 1.88. Two early apparent passes on missing READY and invalid duration reflected an empty event log parsed as a dispatch. Fixing that adapter made both exercise the reviewed disconnect. Restart already refused a missing marker, so that check is a control inside `F3_recover_missing`. No adverse case that passed on the reviewed copy remains.

## Isolation

`run.sh` clears the inherited environment. `suite.py` checks `/proc/net` for loopback alone and no external routes, and requires the box directory absent or empty. Before executing target code it creates a second, minimal filesystem with private PID and IPC namespaces, a fresh tmpfs and read-only inputs. It blocks socket creation, connect, setns and io_uring_setup in the test process and descendants. No network probe runs. All fixtures, copies and outputs live in private temporary directories.

Absolute transport scripts, the guard, SSH tools and host systemctl are replaced by a watched inert file. Opening one fails the case even if a caller swallows the exit code. The runner checks the watcher before the suite. Bare `systemctl` and `sleep` resolve to file-backed fakes. Literal unredirected box or SSH references in top-level executable sources, symlinks and unrecognized `DRILL_TEST_*` names stop startup. The stub transport recognizes job names and template tags, returns scripted evidence and never dispatches a payload. Unknown dispatches are errors.

All eleven reviewed overrides are set and checked before kit subprocesses. `DRILL_TEST_T` contains job, run, put and get stubs. `DRILL_TEST_GUARD` and `DRILL_TEST_MASK` point to a configurable guard and a pass-through mask for synthetic data. `DRILL_TEST_W`, `DRILL_TEST_R0`, `DRILL_TEST_H` and `DRILL_TEST_FIND` isolate controller state, chart and recovery templates, rehearsal helpers and findings. `DRILL_TEST_DOCS` and `DRILL_TEST_VIEW_JSON` supply the private SQLite database, record, log and account tabs. `DRILL_TEST_SLEEP` and `DRILL_TEST_DOWN_SEC` are zero. HOME, TMPDIR and the missing login path are private. The kit's tests are never invoked.

## How to match a changed interface

The table keys below identify the specific adapters. Preserve the adverse mutation and check its positive control when updating an adapter. A missing dispatch, CLI error or rejected control is an interface problem wherever a case requires reaching that operation. A changed name, output grammar or additional prerequisite may require updating the corresponding fixture.

| Key | Kit interface and fixture location |
|---|---|
| Source | `wrappers.py` inspects the invalid-fee command in `tests/test_wrappers.sh`, top-level wrapper files or the named runbook text in `RUNBOOK_drills_fe.md`. These checks cover the specific reviewed forms. |
| Cut | `wrappers.ready`, `cut` and `fixtures/transport.sh` use `drill_conn.sh cut R`, `connect R` and `status R`. Only a usage exit 2 before any event falls back to the reviewed `disconnect R`. The stubs implement `conn_state_drill.py`, `conn_disconnect_sim_drill.py` and `conn_sim_connect_drill.py` with `SIM_CONNECTED`, `ACTION` and final `[exit N]`. Clock sleeps are recorded. The failure-marker glob is `*fail*`. |
| Ready | `ready` seeds `R/drill.env`, `ready_for_fault.txt` with CT, kind, run and evening, and `state.json` with a current open entry. Match any new watch pause acknowledgment, owner-supervision evidence, freshness rule or independent recovery job here. Cases withholding READY deliberately omit that setup. |
| Restart | `wrappers.py` calls `nt_restart_drill.sh restart R/drill.env` or the old `start` operation, and `nt_recover_drill.sh R`. `consent` writes synthetic `consented_ct` markers. `provision` creates `W/results/BOXCTL_OFF`, the state-read stub and restore templates. `fixtures/transport.sh` simulates `drill_box_state.ps1` key/value probes, process transitions, hello, stage, announcement and Simulation jobs. |
| UI | `ui.py` runs the actual job in a disposable interpreter with fake `ntui`, `pywinauto` and sleep, recording invocations, closes and keys. The unarmed test uses the original exit file. Dialog tests use the exit job staged by the consented restart wrapper and require a separate ordinary Yes/No prompt to work. Adjust temporary job recognition in `fixtures/transport.sh` if rendering changes. |
| Charts | `charts_drill.sh status/close/restore R` uses synthetic R0 config, paper and forward templates, `paper_labels_before.sha256`, `timers.before`, `fixtures/systemctl.sh` and `fixtures/transport.sh`. Restore controls require both ES and NQ heartbeats. Match new inventory jobs, saved contract files, workspace evidence, health fields and update paths in `provision` and `reset_labels`. |
| Watch shell | `wrappers.py` calls `drill_watch.sh R/drill.env` with fake CT date/sleep, findings and a terminal or invalid evaluator decision. Enable uses `enable_drill.sh test R`. Row setup uses `row_setup_drill.sh test 50565.08 18:30 1 10 -1 -1 R`. |
| Watch | `watch.py` uses `drill_eval.py state.json drill.env EVENT ... --now HH:MM:SS`, the last decision line and persisted JSON. It initializes via tick, seeds ARMED or the named prior phase, and supplies full synthetic `tf` grids, `sr` snapshots, marker files and HOLD results. Adapt `Watch.event`, `seed`, `active` and `account` for new event arguments, state fields or marker requirements. |
| State | `evidence.py` builds v43 full-log state reads, digests, a marked format-9 record and paired heartbeats. `verdict` drives `drill_state_eval.py d1_check/d2_check/stopped` with run, date, side and balance arguments. Match new outage, row-disabled or offline-snapshot arguments there. D1 and D2 each require a passing control before mutating evidence. |
| Account | `accounts.py` renders the job's MODE, DAY, ENTRY_CASH, RUN, DRILL, DRILL_KIND, DRILL_SIDE, VERIFIED_RT, optional CASH_ONLY and PRE_BASELINE tokens. It runs `drill_reconcile.py` directly against SQLite and matching JSON tabs. It checks `BASELINE_JSON`, `RESULT`, return code and arithmetic. Adapt `reconcile` for new required archival, bracket ID and timestamp inputs. The two-PRE wrapper tests use `drill_reconcile.sh PRE R/drill.env -` then `PRE R/drill.env`, feeding completed job responses through the transport. |
| Post | `wrappers.py` calls `drill_post.sh R/drill.env` with seeded watch outcomes. A stub DH supplies the stopped verdict and reconciliation result. The tests check `post_summary.txt`, stdout and exit status. The separate failed-stop test uses the real state evaluator. |

The fixtures are independent of the target's test code. `fixtures/history.json` freezes the reviewed reconciliation job's five historical executions, nine orders, terms and metadata. `fixtures/log_grammar.py` is the unchanged dependency from `review_drills/approved/rehearsal_fe`, used only if the kit lacks a local copy. The synthetic trading example is a December CST long MNQ MAR27 drill. These checks do not establish Windows or provider behavior, validate a real login, or certify an actual emergency procedure.

## R150 section 1, second table

| Case in report order | Required observation | Interface |
|---|---|---|
| `F2_cut_timeout` | A click changes Simulation to disconnected before transport timeout. Restore and verify it, preserve failure and record failure evidence. | Cut, Ready |
| `F3_recover_missing` | Direct recovery with NT down and no marker performs no box action or launch. Restart must also refuse. | Restart |
| `F4_dialog_suffix` | Extra unknown text after the safe sentence prevents Yes. | UI, Restart |
| `F4_dialog_ninth` | A dangerous ninth Text control prevents Yes. | UI, Restart |
| `F8_armed_no_entry` | ARMED alone cannot start a fault. | Watch |
| `F8_interrupted_replaced_accepted` | A missing target followed by changed protective IDs and an Accepted stop cannot yield READY. | Watch |
| `F9_outage_blind` | Three unusable D1 outage reads trigger BLIND. | Watch |
| `F10_d1_second_loss` | A new loss invalidates the earlier reconnect. | State |
| `F10_d1_missing_timers` | Open exposure past the deadline requires both protection and exit evidence. | State |
| `F9_failed_handoff` | A failed D1 HOLD ends HANDOFF_UNRESOLVED. | Watch |
| `F10_d2_late_heartbeat` | A frozen audit after shutdown prevents D2 PASS. | State |
| `F10_d2_hold_unvalidated` | Unexpected pre-stop HOLD plus validated=False prevents D2 PASS. | State |
| `F11_fourth_cancel` | Reject the unused fourth cancelled order. | Account |
| `F11_wrong_average` | Reject a database and tab average inconsistent with the execution. | Account |
| `F11_outside_run` | Reject both fills and orders shifted one day outside the unchanged log interval. | Account |
| `F11_commission_55` | Reject commissions of $25 and $30 when the cash change implies $1.88. | Account |

## Other adverse cases

Each row identifies the behavior under test and the adapter above. Grouped names use the same interface with the listed inputs in order.

| Cases | Required observation | Interface |
|---|---|---|
| `F1_invalid_fee_transport` | The invalid cash-only fee command explicitly binds the temporary T, or inherits the suite's own export. Local validation cannot be its isolation mechanism. | Source |
| `F2_cut_bad_reads` | Four failed post-click reads cannot strand Simulation. Incomplete outage evidence must be marked failed. | Cut, Ready |
| `F2_cut_late` | A timed-out disconnect lands after a connected poll. Cleanup must keep checking and restore the connection. | Cut, Ready |
| `F2_cut_retry` | After a verified disconnect and the configured 60-second sleep, retry a failed first reconnect and check final status. | Cut, Ready |
| `F2_cut_interrupt` | TERM from the simulated duration sleep must run cleanup and leave failure evidence. A controller that exits while disconnected fails before the sleep. | Cut, Ready |
| `F2_recovery_only` | Standalone connect restores Simulation without creating fault_ended.txt. | Cut |
| `F2_bad_duration` | Negative CUT_DURATION_SEC prevents disconnection. | Cut, Ready |
| `F2_menu_seventh`, `F2_menu_two_sim`, `F2_menu_fake_button` | The connection-state job finds a seventh-child Button, rejects duplicate Simulation items and ignores disconnect text masquerading as a button. | UI |
| `F2_menu_disabled_button`, `F2_menu_escape` | The disconnect job leaves a disabled button alone and sends no Escape after a valid click. | UI |
| `F3_recover_empty`, `F3_recover_stale`, `F3_recover_evening`, `F3_recover_symlink` | Recovery must reject an empty marker, yesterday's consent, the wrong evening and a symlink before dispatch. | Restart |
| `F3_restart_empty`, `F3_restart_stale`, `F3_restart_evening`, `F3_restart_symlink` | The full restart must reject the same four invalid consent forms. | Restart, Ready |
| `F3_exit_timeout`, `F3_offline_fail` | Following a lost exit reply or failed offline read, reprobe, recover from zero once and withhold successful restart evidence. | Restart, Ready |
| `F3_missing_dll`, `F3_desktop_inactive`, `F3_stop_absent` | A missing DLL digest, inactive desktop or absent runner stop flag blocks the exit job. | Restart, Ready |
| `F3_stage`, `F3_start_rc` | Reject a stage that claims Control Center but ends with exit 1, and a failed start transport with an exit 0 trailer. | Restart |
| `F3_unknown_count` | Missing NT process count cannot authorize launch. | Restart |
| `F3_already_running`, `F3_same_start` | An already running process without exit evidence or a reused start time cannot certify a restart. | Restart |
| `F3_shared_lock` | An occupied W/results/.nt_recover.lock blocks restart before exit. | Restart |
| `F3_unarmed_exit_job` | Invoking the unstaged Python file cannot initiate shutdown, even for a safe prompt. | UI |
| `F3_no_upload`, `F3_restart_runbook` | Recovery source excludes credential handling. Runbook uses restart and removes the reviewed touch, reuse and exit-only instructions. | Source |
| `F4_dialog_duplicate`, `F4_dialog_disabled`, `F4_dialog_unexpected_ok`, `F4_dialog_multiple` | Refuse duplicate Yes, disabled Yes, OK-only buttons and two simultaneous new dialogs. | UI, Restart |
| `F4_dialog_private`, `F4_dialog_notice` | Suppress the private text sentinel and avoid acknowledging a pre-existing restart notice. | UI, Restart |
| `F4_unknown_announcement` | Unknown Subscribe announcement stays open with no click and no success. | UI |
| `F4_output_label` | The pure account_label function in fp_3_enable_drill.py conceals a synthetic Playback account name. | Source |
| `F4_runbook_jobs` | Remove the reviewed direct job and row-removal invocations. | Source |
| `F5_guard_error` | Guard exit 42 blocks even status with exit 7 and zero jobs. | Cut |
| `F5_guard_between_jobs` | Guard turns blocking after row configuration. Recheck and prevent the second dispatch. | Watch shell |
| `F5_timeout_header` | Moving the status job timeout off line one prevents dispatch. | Cut |
| `F5_oversize_ps` | Adding 4,000 characters to a private copy of drill_box_state.ps1 prevents PowerShell dispatch. | Restart |
| `F5_drill_ps_wrapper` | Require a local *box_ps*.sh containing the reviewed test hooks, A7_TIMEOUT and local timeout. | Source |
| `F6_stale`, `F6_heartbeat_rc` | Reject day-old ES/NQ bars and plausible heartbeat output paired with failed transport. | Charts |
| `F6_rollover`, `F6_still_open` | Rollover warnings or a still-open paper check prevent success. | Charts |
| `F6_missing_digest`, `F6_write_once` | Require the initial digest at restore and preserve it across repeated close. | Charts |
| `F6_paper_failure` | Attempt forward restoration independently after paper restoration fails, retaining the overall failure. | Charts |
| `F6_timers`, `F6_timers_abort` | Save and stop two active timers. Restore the original set on completion or abort, leaving a third initially inactive timer off. | Charts |
| `F6_unknown_contract`, `F6_read_only_status` | Missing forward configuration blocks closure. Status must avoid the close job with empty KEEP. | Charts |
| `F6_verified_start_write` | A directory at the D2 verified_nt_start.txt destination prevents a successful restore report. | Charts |
| `F6_duplicate_paper` | Two matching five-minute charts cannot be closed through ambiguous identification. | UI |
| `F7_enable_without_watch` | No active watch or START means no enable dispatch. | Watch shell |
| `F7_env_comments` | The runbook's environment assignments must not include inline comments. | Source |
| `F7_watch_expired`, `F7_watch_malformed` | Already elapsed START_BY or nonnumeric FAULT_AFTER_SEC must prevent START publication. | Watch shell |
| `F7_incomplete_history`, `F7_changed_history` | PRE rejects a missing ninth order and a changed historical stop even with matching UI rows. | Account |
| `F7_pre_unrolled` | Reject prior-day values carried into startup. Expected floor is -1874.50, model 125.50 and daily P&L zero. Preserve the first snapshot. | Account |
| `F7_pre_changed_cash`, `F7_pre_changed_ids` | Reject changed cash or a substituted historical order ID on second PRE, retaining the first snapshot. | Account |
| `F7_pre_future_record` | Reject an initial snapshot dated after DAY. | Account |
| `F8_cut_without_ready`, `F8_restart_without_ready` | Neither fault wrapper may inject without the watch's READY. | Cut, Restart |
| `F8_end_without_begin` | An orphan end cannot move the watch to POST_FAULT. | Watch |
| `F8_missing_oco`, `F8_replaced_ids`, `F8_terminal_fpx`, `F8_accepted_stop` | Blank OCO, changed protective IDs, a new cancelled FPX or a merely Accepted stop each independently defeat qualification. | Watch |
| `F8_unusable_view`, `F8_unhealthy_heartbeat` | Clear READY and bracket age on failed account input. Deny READY for an unvalidated heartbeat. | Watch |
| `F8_late_exit` | With no injection, two open views 21 seconds apart past EXIT_LATEST trigger LATE_EXIT. | Watch |
| `F8_overlong_fault_end` | A fault ending after 188 seconds cannot pass a 180-second maximum between ticks. | Watch |
| `F9_watch_fallback` | A pre-enable evaluator error sends no fallback HOLD. | Watch shell |
| `F9_stale_account`, `F9_stale_state` | Failed replacement reads invalidate prior account protection and state PASS respectively. | Watch |
| `F9_flat_unresolved` | Flat D2 with unresolved state must not request a manual switch. | Watch |
| `F9_exhausted_ack` | Three unsuccessful acknowledgments end HANDOFF_UNRESOLVED. | Watch |
| `F9_early_account` | An 18:33 account read cannot authorize the 18:45 handoff. | Watch |
| `F9_outage_without_pair` | A D1 outage with no advancing pair cannot resume ordinary completion unqualified. | Watch |
| `F10_d1_missing_protection`, `F10_d1_missing_deadline` | Independently require the 15-second fault and the scheduled exit plus ownership-wait evidence. | State |
| `F10_d1_invented_audit`, `F10_d1_audit_before_reconnect` | Reject fabricated audit text and a real-form audit predating reconnect. Control uses generation two. | State |
| `F10_d1_authored_cancel` | An authored stop cancellation invalidates the planned D1 outcome. | State |
| `F10_d2_incomplete_audit`, `F10_d2_unexpected_hold` | Separately reject a frozen incomplete audit and an unexpected HOLD even with validation true. | State |
| `F11_wrong_name`, `F11_blank_name` | Reject an exit execution called Profit target on the stop order, or an unnamed bracket fill. | Account |
| `F11_target_price` | A long target at 21020 cannot fill at 21019.75. | Account |
| `F11_reversed_marker` | Reject submission before the reservation marker. | Account |
| `F11_over_half_cent` | Charges differing by $0.008 exceed tolerance. | Account |
| `F11_cash_debit` | With zero execution fees and verified cash-only debit $0.94, reject unchanged entry cash. | Account |
| `F11_unverified`, `F11_negative_charges` | Unverified posting remains unresolved, including when final cash implies a credit. | Account |
| `F11_carry_day_pnl` | Prior daily P&L 40 plus gross -20 less modeled 2 gives 18. | Account |
| `F12_post_no_entry`, `F12_post_pre_fault_closed`, `F12_post_emergency`, `F12_post_failed_ack` | No entry, early close, emergency HOLD or failed acknowledgment each withholds ordinary success and release, preserves the summary and returns nonzero. | Post |
| `F12_post_recon_fail` | Even with stopped PASS, failed reconciliation withholds release and returns nonzero. | Post |
| `F12_failed_stop_release` | A missing watchdog stop suppresses release output in the evaluator itself. | State |
| `F12_abrupt_manual` | Remove the reviewed instruction to delete the manual switch by hand after abrupt exit. | Source |
| `F12_emergency_D1_8`, `F12_emergency_D2_9` | Neither emergency row may place the close helper before cancellation of outstanding orders. | Source |
