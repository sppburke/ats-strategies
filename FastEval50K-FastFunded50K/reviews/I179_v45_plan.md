# FastEval50K v45 — weekend implementation plan

**Recommendation:** Install v45 on Friday over the preserved, stopped v44 calibration state. Complete the record swap after the successful install, before any v45 strategy enable. Run the full v45 flat tests on Sunday after market reopen, then start the ordinary one-micro session under an explicitly approved delayed-start procedure.

Retain the 17 December calibration as the fee measurement, conditional on the scoped v45 review confirming the unchanged calibration path and record contract.

**The deployed tools are not ready for this sequence yet.** There are blockers in the installer, record recovery, flat evaluator, ordinary-session evaluator, drill installer and readiness review. Two of the record-swap blockers exist independently of v45.

I inspected the local files only. I ran no scripts, tests, network operations or box commands and changed nothing. I178 was still in progress during inspection. Its working source identifies itself as v45, but there is no approved v45 pin in the deployed installer.

Paths below are relative to `2026-12-14-fast-pass/bot/` unless prefixed with `NOTES/` or `W/`. `W` means `2026-12-08-per-future/`.

## 1. Preserve the calibration and its accounting

The actual accepted evidence establishes the following.

| Item | Verified value |
|---|---:|
| Calibration trading date | 2026-12-18 |
| Original account start balance | 50,565.08 |
| Historical orders / executions before calibration | 9 / 5 |
| Orders / executions after calibration | 12 / 7 |
| Entry-side cash after fees | 50,564.14 |
| Gross result | −20.50 |
| Actual round-turn fees | 1.88 |
| Entry-only cash debit | 0.94 |
| Model cost | 2.00 |
| Final settled cash | 50,542.70 |
| Actual cumulative profit | −22.38 |
| Modeled calibration profit | −22.50 |

Sources include `cal_fe/run_20261217/morning_summary.txt:1-8`, `W/reports/R149_cal_evidence.md:42-94` and `W/LOG.md:2945-2955`.

### Required record transitions

| Field | Existing marked R3 | After record swap | After first Sunday flat startup |
|---|---|---|---|
| Four trading dates | Dec 18 | Dec 18 | Dec 21 |
| `start` | 50565.08 | 50565.08 | 50565.08 |
| `floor` | −2000 | −2000 | −2000 |
| `confirmedProfit` | 0 | −22.38 | −22.38 |
| `modelProfit` | 0 | −22.50 | −22.38 |
| `dayPnl` | 0 | −22.50 | 0 |
| `status` | RECOVERY | empty | empty |
| `recoveryRequired` | 1 | 0 | 0 |
| Pending signal/date | R3 marker | empty | empty |
| Available room | — | — | 1977.62 |

Preserve format 9, evaluation mode, FundedVersion 10, the original account identity and all 17 keys.

The first Sunday startup performs the rollover. The second flat startup and subsequent ordinary startup must retain that same Dec 21 state. There must be no second rollover, rebasing, invented profit or removal of historical activity.

See `impl_recrec/verify_record_recovery.py:220-250,1033-1095`, `impl_recrec/PROCEDURE_record_recovery.md:81-86,184-210` and the current I178 source `impl_v45/FastEval50K.cs:5300-5312,5348-5415`.

## 2. Deployed-kit audit

### 2.1 Installation and build identity

| File and lines | Existing assumption or check | Required change |
|---|---|---|
| `install_fe/stage_fe.sh:5-18` | Highest supported build is v44, sourced from `review_live41`. | Add v45, its approved review location and `V45` validation. Preserve the other supported builds. |
| `install_fe/stage_fe.sh:19-35` | Checks reviewed and implementation bytes, saves a tagged copy, replaces `src` and generates `target.env`. | Retain all checks. Stage on Friday so the tag is `1218`. Its header-only `ANYTIME=1` invocation must remain a non-install preflight. |
| `install_fe/pins.env:1-4` | Pins through V44. | Append the final reviewed `V45` SHA-256. Preserve V44 for historical evidence and B8. |
| `install_fe/target.env:1-5` | Currently v44, TAG 1217 and the v44 source hash/banner. | Archive it with Thursday's evidence. Regenerate through staging with v45, TAG 1218 and its exact banner/hash. |
| `install_fe/install_fe.sh:22-41` | Validates the generated target, source and break-entry time. Step 1 requires both strategy classes absent from the grid. | Preserve those conditions. Add the retained-R3 precondition and explicit build/pin binding. Ensure the installation can complete inside the break. |
| `install_fe/install_fe.sh:68-110` | Step 4 enumerates V43, V41 and V40 as permissible predecessors. Installed V44 will be refused. | Include V44 in the unset/load/validate/allowlist logic. Preserve the lower-version comparison, NEW retry path and FastPass predecessor checks. |
| `install_fe/04_place.ps1:10-12`, `05_strings.ps1:7` | Generated v44 installation artifacts. | Regenerate through the installer. Do not edit the old receipts. |
| `install_fe/install_fe.sh:113-138,174-193` | Compile, disk DLL verification, build snapshot and fresh Analyzer. | Preserve every check and the installer's own step-9 snapshot. Keep independent periodic snapshot jobs out of this interval. |
| `install_fe/install_fe.sh:196-227,264-303` | Step 10 reuses an existing loaded MVID. A missing seed may be established only by the pinned first baseline Analyzer attempt. | Archive the entire v44 install evidence set, then retire the three v44 seed files exactly once before the first v45 install. Require a new v45 first-attempt seed. Never reseed on retry. |
| `install_fe/install_fe.sh:309-316` | Step 12 requires the old ACCOUNT baseline and `DEMO files now: 0`. Both fail on the calibrated account. | Add an explicit retained-calibration installation mode with exact account and stopped-state verification. Retain the original fresh mode for genuinely fresh installs. |
| `install_fe/12_state_check.py:19-30` | Any FastEval DEMO file causes failure. | In retained mode require exactly the expected single-stem five-file inventory, unchanged marked record, log and heartbeat, no manual switch and no extra files. |
| `install_fe/launch_fe.sh:5-17` | Weekday launch gate, time-only log filename, no guarantee of completion before 16:50. | Preserve single launch. Use an unambiguous dated receipt or archive earlier matching filenames, and enforce the break deadline before committing installation operations. |
| `install_fe/flat_env_1217.sh:9-20,53-74,84-115` | Hard-coded v44, TAG 1217 and DAY 2026-12-18, including a second build/tag check in the receipt helper. | Create a separate v45 helper with `BUILD=v45`, `TAG=1218`, `DAY=2026-12-21`, the v45 loaded MVID and the verified recovery inputs. Preserve the Thursday helper. |

The three seed files are:

- `10_loaded_mvid.txt`
- `10_seed_attempt.txt`
- `10_seed_output_verified.txt`

The existing `install_fe/install_run_160022.log:14,69,78,100,105,114,117` is the Thursday installation evidence. Preserve it together with the source, pins, target, compile receipt and manifest, DLL identity, snapshot, both Analyzer queues, attempt metadata, outputs, CSVs, comparisons and step-12 results.

The disk MVID in `05_mvid.txt` cannot replace the loaded MVID.

### 2.2 Flat tests and account reconciliation

| File and lines | Existing assumption or check | Required change |
|---|---|---|
| `rehearsal_fe/RUNBOOK_fe.md:3-4,15,28-33` | Thursday example, v44 staging, predecessor through V43, fresh ACCOUNT, empty FastEval folder and same-evening tests. | Document Friday install, retained R3 state, recovery before activation, Sunday tests and separate installation/trading dates. |
| `rehearsal_fe/RUNBOOK_fe.md:35-58` | A-abort includes fresh-record and old ACCOUNT/FLAT checks. | Add the retained-record abort cases, including failure before Sunday rollover, failure after rollover and an unchanged R3 heartbeat when no v45 instance started. Preserve shutdown and escalation rules. |
| `rehearsal_fe/FLAT_fe_checklist.md:1-25,27-62` | Thursday shell, first-ever startup, old date and v44 C4 wording. | Use the new helper, validated preceding recovery history and v45 identity. |
| `rehearsal_fe/FLAT_fe_checklist.md:67-109,111-162` | Clean baseline, unchanged original cash and R2 handed to calibration. | Preserve A6–A12 mechanics. A12b must see 50542.70 and the rolled clean record. A13 hands R2 to ordinary setup. |
| `rehearsal_fe/state_eval.py:34,79-84` | `CLEAN` requires three zero balances. Original start and floor are fixed. | Parameterize the expected clean balances for this reviewed recovery case. Preserve original start and floor checks. |
| `rehearsal_fe/state_eval.py:130-160` | `flat_start` rejects every earlier startup or stop. | Add an explicit recovered-start route requiring the complete accepted stopped prefix through R3, followed by exactly one new permitted preamble/start. |
| `rehearsal_fe/state_eval.py:222-228,249-293,303-334,349-355` | Clean stops, handoff and restart assume zero balances. Restart requires a genuinely clean predecessor. | Use recovered expectations for A4, A7, A8, A11 and A12. Preserve A11's exact new R1 predecessor and its handoff checks. Never present marked R3 as a clean restart. |
| `rehearsal_fe/demo_reconcile2.py:12-34,280-322` | Fixed historical reference of 9 orders and 5 executions. R3 appears as new activity. | Add a sealed post-calibration reference consisting of the original baseline plus R3's independently verified three orders and two executions, including material terms. |
| `rehearsal_fe/demo_reconcile2.py:332-341,378-390` | Fixed zero profits, cash 50565.08 and no new activity. | Require 50542.70, zero changes relative to the 12/7 reference, and the appropriate marked or rolled record for the requested stage. |
| `rehearsal_fe/reconcile.sh:2-21` | Only ACCOUNT, FLAT and CAL with the existing rendered assumptions. | Add explicit retained ACCOUNT and recovered FLAT profiles, with verified inputs and distinct receipts. Preserve CAL behavior. |
| `rehearsal_fe/row_setup.sh:7`, `enable_row.sh:7`, `disable_row.sh:5`, `reconcile.sh:7,18` | Underlying filenames use the actual CT calendar date. | Account for Sunday `1220` underlying receipts versus Friday `1218` install-tagged readiness receipts. Use a manifest linking both. |
| `rehearsal_fe/fp_1_configure_v18.py:54,62,77-79` | Flat row uses original start, MaxMicros 1, DrillOnly and unknown fees. | Keep these settings, including empty schedule. Do not put current cash into AccountStartBalance. |
| `cal_fe/diag_conn.py:4,18-21,45-58` | Documentation names v44. Without a run argument the diagnostic considers the whole retained log. | Pass the full new R1 or R2 ID for A4/A11 diagnostics and document inherited v45 C4 behavior. |

For numeric record comparisons, account for the strategy's round-trip double serialization. `impl_v45/FastEval50K.cs:4760-4770,5382-5415` can serialize the computed difference between cash and start with additional decimal digits. Require finite values matching the reviewed amount within a tightly bounded representation tolerance, while retaining exact cents for the accounting calculation and exact hashes for preserved files.

### 2.3 Calibration and record recovery

**There are two additional pre-write blockers in the deployed recovery code.**

The accepted calibration evidence itself is valid. The present recovery consumers cannot accept all of its actual shapes.

| File and lines | Finding | Required change |
|---|---|---|
| `cal_fe/check_env.py:9-19`, `run_20261217/cal.env:1-11` | Fixed evening, trading date, v44, R2 route and five-execution baseline. | Keep these historical values. Never relabel R3 as v45. |
| `cal_fe/pack_b8.py:80-107,116-120` | Resolves the source from `impl_<BUILD>`, checks the corresponding pin, copies CHANGES, current recovery guide and dated calibration UI receipts. | Preserve V44, `impl_v44`, the accepted pack, its guide and Thursday's receipts. Avoid rebuilding the completed pack against a changed working tree. |
| `cal_fe/RUNBOOK_cal_fe.md:51-70,87,94-98,130-139,162-193` | Thursday calibration prerequisites, B6–B8/M4 and fallback procedure. | Mark this execution complete. No repeat of B6, B7, B8 or M4 to accommodate version changes. |
| `impl_recrec/verify_record_recovery.py:485-549` | Every matching B6 receipt must have a `.txt` name. | Explicitly recognize and validate the deployed session history JSON and the pre-disable state evidence. |
| `impl_recswap/recswap/record_swap_fe.sh:215-254,255-302` | B6/M4 glob requires `.txt`, and B6's allowed steps omit `guard_prestate` and `prestate`. | Accept the exact current receipt set, validate the additional files and retain latest-attempt, guard, shutdown and removal checks. |
| `impl_recrec/verify_record_recovery.py:903-937,954-1029` | Raw CashValue events may contain only starting cash, complete entry debit and final cash. | Add exact R3 component-path validation against B8, fills, chronology and final settlement. Preserve the independent sampled cash-series check. |
| `impl_recswap/recswap/record_swap_fe.sh:6,29-44,304-365,375-400,452-502` | Fixed recovery tag, R3 evidence, Dec 18→21 preview, old marked stop, frozen heartbeat and exact before/after verification. | Keep these constraints. The wrapper has no requirement that the currently installed source still be v44. Document the reviewed v44-to-v45 compatibility and new timing. |
| `impl_recswap/recswap/RUNBOOK_record_swap.md:1-10,14-43,47-71` | v44 heading and preferred Friday 16:05 swap. | Move the swap to an exclusive interval after A1. Retain Path B, both locks, marked archive, fresh account views and STOP handling. |
| `impl_recrec/PROCEDURE_record_recovery.md:11-18,81-86,103,115-123,398-475,496-504` | Assumes the next startup is Sunday's v44 ordinary enable at 17:02. | Document that v45 A4 performs rollover. Finish original post-swap verification before A2, then use a separate post-flat verification. |

#### Why the receipt checks fail

The actual accepted directory contains:

- `cal_b6_off_guard_prestate.txt`
- `cal_b6_off_prestate.txt`
- `cal_b6_off_history.json`
- `cal_m4_remove_history.json`

The history files identify the accepted R3 and record matched account views. Their producer is `session_off/session_fe.py:64-87,159-187,215-244,265-275`.

Both recovery consumers currently reject at least the JSON filenames. The swap wrapper also rejects B6's new prestate steps.

M4's standalone result file is optional under the deployed wrapper. The verified removal and subsequent grid scan are present. Do not manufacture a missing result receipt.

#### Why the recovery cash check fails

R3 recorded nine raw CashValue events. The current allowlist rejects seven of them, events 1–3 and 5–8.

The observed postings are four consecutive fee components of 0.35, 0.19, 0.01 and 0.39 on each side, followed by gross settlement. See `cal_fe/run_20261217/morning_sr_201827_final.txt:116-119,144-148` and `W/reports/R149_cal_evidence.md:42-63`.

For this recovery, the safest change is a narrowly validated replay of the already reviewed R3 sequence. Require its actual ordered components, execution relationship, complete entry debit, exit debit, gross posting, zero reported commissions/fees and settled cash. Reject extra, reordered, delayed, restored or unexplained values.

The sampled `state.json` series and the raw event stream are different evidence. Keep both.

### 2.4 Ordinary DEMO sessions

| File and lines | Existing assumption or check | Required change |
|---|---|---|
| `ord_fe/RUNBOOK_ord_fe.md:1,19-24` | Thursday's V44 pin and one loaded MVID across calibration, flat, ordinary and drills. | Retain v44 identity for calibration. Require the reviewed v45 install and v45 flat identity for ordinary and drills. |
| `ord_fe/RUNBOOK_ord_fe.md:27-70` | Sunday re-verification expects unchanged R3 log and heartbeat. | Run this before A2. Add a second verification after A13 using the extended history and latest R2 heartbeat. |
| `ord_fe/RUNBOOK_ord_fe.md:74-109` | Disabled ordinary setup before reopen, enable at 17:02, immediate marked R3 predecessor and v44. | Add the approved delayed Sunday start and exact two-flat-run transition. Preserve one enable attempt, settings checks, startup capture and full-ID diagnostic. |
| `ord_fe/RUNBOOK_ord_fe.md:113-142,152-162,164-192` | v44 minute offsets, rollover, Sunday/Monday MVID and dated shell initialization. | Update the build, retained MVID reference and rollover explanation. Preserve the actual Monday times, exact timer, startup evidence and shutdown sequence for the Sunday route. |
| `ord_fe/RUNBOOK_ord_fe.md:196-204` | Tuesday change to 40 and Wednesday shutdown. | Require completed one-micro evidence, D1/D2 settlement, a fresh calendar starting with Dec 23, and confirmation of the post-restart module before qualification. |
| `ord_fe/startup_pin.py:5-19` | Calls `banner("v44", mvid)` through readiness helpers. | Require v45 for current ordinary runs. Bind the saved startup, attempt, settings, evidence pin and approved install identity. |
| `ord_fe/sunday.py:8-9,41-88` | Binds the Dec 18 plan directly to Sunday's predecessor, signal and line count. | Preserve that binding and add a verified post-flat predecessor binding. |
| `ord_fe/controller.py:181-189,211-222,246-262,286-303` | Sunday special handling is tied to the one-micro folder and Dec 21. Enable checks first open date and first due check. | Enforce the reviewed transition before scheduling and again before enable. Add a first-signal time admission check. Change dated bindings if the session moves. |
| `ord_fe/state_eval.py:165-192` | Requires the immediately preceding stop to be marked R3, the exact original line count and v44. Allows only v43/v44 banners. | Require the original marked R3 at its original offset, exactly two accepted v45 flat runs afterward, clean R2 as immediate predecessor and exactly one current v45 banner. |
| `ord_fe/state_eval.py:510-526,580-586,628` | The old cash-path rule rejects exit-side fee components. Posting timestamps are parsed but the stored cash map retains only values. | Retain timestamps and order of observations. Validate the reviewed v45 burst path with execution phases and quantity, preserving all existing unexplained-movement failures. |
| `ord_fe/state_eval.py:540-575,610-642` | Checks plan inventory, original baseline, settled cash, rollover, no opening orders/fills and pinned history. | Preserve these checks. Verify A4's completed rollover rather than requiring ordinary startup to perform it. |
| `session_off/session_fe.py:137-154,215-244` | Ordinary shutdown uses the supplied run digest, hard-coded Dec 21 for one-micro and Dec 21 midday archive. Multi permits off only. | No v44 literal to replace. Preserve the bindings for Sunday/Monday. Update them together if the trading date changes. |

The ordinary controller does not itself impose exactly 17:02. Its current admission check is much later than the first possible night signal. That does **not** establish permission to start late. The runbook and decision 12 still require the approved reopen procedure.

The new evidence chain should be:

```text
v44 install 1217 → v44 R1 → v44 R2 → v44 calibration R3
                                           ↓
                             verified stopped record swap
                                           ↓
v45 install 1218 → v45 flat R1 → v45 flat R2 → v45 ordinary
                                                    ↓
                                               D1 → D2
```

The v45 install happens before the swap in wall-clock time. The arrows describe the evidence dependencies.

Verify full IDs, original history prefix, raw log hashes where available, masked line continuity, startup/stop counts, both flat reconciliations and terminal handoff state. The expected run counts are three before the new flats, five after A12 and six after ordinary startup.

### 2.5 Drills

| File and lines | Existing assumption or check | Required change |
|---|---|---|
| `drills/RUNBOOK_drills_fe.md:1-28,54-60,99-110,165-175` | v44 procedure, BUILD in both columns and environment template, v44 P1/P3 and fault wording. | Use reviewed v45 and its loaded MVID for both drills. Confirm identical relevant log grammar and fault behavior. |
| `drills/QUESTIONS_drills.md:3` | Earlier v44 context. | Update the current-build reference and distinguish resolved owner decisions. |
| `drills/baseline.py:24,116,194-199` | Accepts only v43/v44 and has Monday-specific validation. | Require approved v45 for the current Monday route. Retain history, fees, date, size and predecessor checks. |
| `drills/monday.py:12,67,96-107`, `nt_recover_drill.sh:11` | Fixed Monday evening, Dec 22 trading date and Monday-only restart path. | Keep if Monday proceeds. A reschedule needs explicit date and consent changes. |
| `impl_drillrec/drillrec/record_install_drill.sh:147,155,289-294` | Hard-requires `BUILD == "v44"` before installing a settled drill record. | Require v45 and its bound current-run banner/MVID. Otherwise a drill could complete and leave settlement blocked. |
| `drills/drill_eval.py:407,608-615`, `drill_state_eval.py:398-434`, `drill_reconcile.py:227-257,675-685` | Type-4 evidence uses independently sampled cash and drill-specific settlement rules. | Preserve those rules. Replay the measured cash pattern through the drill adapters and reject an unexplained sampled intermediate value. |
| `drills/drill_watch.sh:129-151,182-205`, `drill_conn.sh:61-89`, `transport.sh:47-58` | D1 continues state reads during the outage, while the disconnect wrapper performs status and recovery jobs. | Explicitly serialize transports. Reserve the required heartbeat sample inside the confirmed cut, avoiding overlap with disconnect/status/reconnect jobs. D2 retains its full watch pause. |

`drills/RUNBOOK_drills_fe.md:60,92,171-175` also needs an operational annotation for decision 25. The independent-route portion of P7 is waived for Monday's simulated drills only. All eight suites, supervision markers, remaining controls and documented waiver remain required.

### 2.6 Readiness review

The readiness review currently makes a valid v44-calibration/v45-ordinary result impossible.

| File and lines | Existing assumption or check | Required change |
|---|---|---|
| `impl_readiness/RUN.md:7-10,21-35` | One Thursday v44 MVID for every stage. Separate calibration paths must verify the same identity. | Provide two retained installation/flat sets and an explicit reviewed transition. |
| `impl_readiness/READINESS.md:14-23,30-38,48-50,88-92,148-158` | Allows preservation of separate installation sets, but the qualification language and C4 rules identify v44. | Define historical v44 calibration evidence and current v45 installed qualification separately. Document the approved transition and Monday P7 limitation. |
| `impl_readiness/checks/kits.py:31-34,207-234` | Pins only v43/v44 and permits scheduled startup deferral only for v44. | Add the approved v45 hash and inherited C4 behavior. Preserve exact single-banner checks. |
| `impl_readiness/checks/review.py:101-125` | `install_pair()` rejects every build except v44, requires equal identities, then passes the main identity to calibration. | Validate v44 calibration and v45 current chains independently. Pass the actual calibration identity and its own R2 predecessor to `calibration()`. Accept only the expressly approved transition. |
| `impl_readiness/checks/receipts.py:13-48,51-87` | Replays the install and first-ever zero-state flats. | Replay the v45 recovered flat profile using its own TAG, MVID, expected recovery and Dec 21 date. Include step-12 retained-state proof. |
| `impl_readiness/checks/receipts.py:119-157,160-186` | Calibration requires its original BUILD/MVID, R2, five baseline executions and sampled cash endpoints. | Keep these checks against the v44 archive. Retain the raw component evidence separately. |
| `impl_readiness/checks/ordinary.py:93-121` | Calls the startup helper only for v44, expects immediate marked R3 and compares rolled numeric fields exactly. | Validate v45 startup and the two-flat-run transition. Account for double serialization without weakening accounting checks. |
| `impl_readiness/checks/ordinary.py:124-154,261-289` | Permits only start, complete entry debit and final balance. Rejects legitimate split postings before closing. | Independently verify the complete bounded fee bursts, full entry debit before exit, final settlement and absence of unexplained corrections. |
| `impl_readiness/checks/recovery.py:232-254` | Binds each drill to the main installation identity. | Feed the v45 identity. Preserve this equality within the drill chain. |
| `impl_readiness/checks/review.py:137-175,194-224` | Uses the earliest drill PRE as ordinary history and database evidence. | This covers Sunday's preceding ordinary run. Add a later independent history/database source before evaluating Tuesday's post-drill multi-micro run. |

The last issue becomes relevant before full-size approval. Monday's D1 PRE cannot contain Tuesday's future trades.

### 2.7 FastFunded, live tools, archive and planning documents

| File and lines | Finding and action |
|---|---|
| `install_ff/install_ff.sh:26-40,89` | The FastEval predecessor allowlist ends at V44. Add V45 to the pin loader, validation and allowed hashes before Wednesday. Preserve the separate fresh FastFunded-folder check at `306-309`. |
| `install_ff/RUNBOOK_ff.md:1,8,14,19,22,41` | Replace stale Friday and V44 predecessor instructions with the conditional Wednesday install after FastEval shutdown. |
| `ord_ff/RUNBOOK_ord_ff.md:11-15,27,34-35,43-49`, `ord_ff/state_eval.py:195,564-577,619-625` | FastFunded uses its own v5 identity and MVID. Refresh the calendar and retain used-account initialization requirements. Its cash checker has the equivalent component problem. |
| `impl_ff5/FastFunded50K.cs:668-705,751-784,4893` | Funded v5 carries the old ordinary cash logic. Resolve separately before funded DEMO trading on this provider. Changing the evaluator alone would leave the strategy defect. |
| `impl_ffready/DEMO_PLAN_ff.md:11-15,52`, `FUNDED_READINESS.md:3,20-23` | Stale Friday Analyzer schedule and prior qualification assumptions. Retain Sunday Dec 27 as conditional. |
| `impl_livewatch/live_watch/live.env.example:22-27`, `RUNBOOK_live_watch.md:77,115,134` | Replace example/current build references with v45 and the VPS's own verified identities. Preserve monitoring schedule and startup diagnostics. |
| `impl_livewatch/live_watch/live_check.sh:104-105,216-217`, `live_eval.py:966-999` | Build checks are parameterized. Confirm v45 with the actual configuration and synthetic tests. |
| `impl_livewatch/live_watch/live_eval.py:1447-1449,1496-1503` | Verified cash handling assumes reported fees equal configured fees and checks old posting ranges. Add a separately verified live cash-only route before relying on it for that model. |
| `impl_livehandoff/HANDOFF_LIVE.md:7-8`, `INSTALL_LIVE.diff:8`, `RECOVERY.diff:8` | Replace current-source/hash and C4 references. The account-neutral lock and switch helpers should retain their behavior. |
| `impl_archive/archive/RUNBOOK_archive.md:3-9,29-30,41-59,63-77`, `archive_state_fe.sh:7,193-205` | Designed for the earlier v43 folder removal. Document explicitly that it is inappropriate for this retained-state upgrade. |
| `NOTES/PLAN_1217_thursday.md:21-35,38-76` | Contains empty-folder, immediate swap, no-Friday-install, Thursday MVID and Sunday 17:02 assumptions. Preserve the completed Thursday history and replace the prospective sequence. |
| `NOTES/FASTEVAL50K_STATE.md:60-61,118-127,292-346,350-361` | Update current build and operational sequence when approved. Preserve decisions and their supersession history. |
| `NOTES/BACKLOG_before_real_money.md:21-26` | Archive-as-upgrade guidance and v44 triage require the retained-state exception and R149 disposition. |
| `NOTES/SATURDAY_1219.md:5,99,121-138` | Earlier one/multi schedule, owner-present drill duties and older verify-only guidance. Align with decisions 13–25 and the reconciled VPS kit. |
| `NOTES/build_repo_folder.sh:22,27,55-66`, `NOTES/repo_README.md:13-16,28` | Build enumeration stops at v44. Add v45 and its actual compile/review artifacts after approval. Exclude private receipts, run folders and generated evidence. |

#### VPS package references

The VPS bundle itself still contains the v44 strategy. Updating the machine installer will not update this bundle.

Refresh the following as one consistent reviewed package before relying on it:

- `impl_vpskit/vps_bundle/FastEval50K.cs:1,1897,4489`, `SHA256SUMS:1,8-9`, `README.txt:33-34,51-60`, `HANDOFF_LIVE.md:7-8`.
- `impl_vpskit/SATURDAY_RUN.md:42,176,221,229,273,305-332,346-364,372-385`.
- `impl_vpskit/docs/SETUP_HOST.md:4,7,22,196`.
- `impl_vpskit/docs/INSTALL_LIVE.md:17,23,25,29,38,68,113,166,199,275`.
- `impl_vpskit/docs/RECOVERY.md:1-17,37,54,60,70,96,185-205,223,251,279-285,327`.
- `impl_vpskit/CHECK.md:4,12,26-36,47,75-81`, `BUILD.txt:119-120,142,151`, `OPEN_FOR_SESSION.md:78,88,108`.
- `impl_vpskit/contingency_c10/APPLY.md:25-32,39-49,65`, `tests/test_matrix.py:17,56`, `tests/invoke_fixture.ps1:31`.

C10 has an existing integration problem. Its case-2 procedure expects the live-watch test file hash beginning `77df2247`. The deployed file currently hashes to `b1a8c8a3`. Rebase the reviewed contingency and regenerate its exact expected manifests. Do not bypass the integrity check.

Keep the historical review records and upstream originals intact. The VPS verifier's numeric build parameter is already generic.

## 3. Are new flats and calibration required?

### A2–A13 — yes

The source delta alone gives no reason to expect a changed flat-account path. Nevertheless:

- Decision 27 calls for the new installation and its tests.
- `rehearsal_fe/RUNBOOK_fe.md:28-33` makes the installed build's loaded identity part of the flat qualification.
- `impl_readiness/READINESS.md:48-50,88,150-152` makes I and F prerequisites.
- `ord_fe/RUNBOOK_ord_fe.md:19-24` requires approved installed flat tests before creating the ordinary row.

Thursday's v44 flats remain valuable historical evidence. They establish the preceding calibration chain and demonstrate the handoff procedure on v44. They cannot establish that Friday's newly loaded module has passed its own installed qualification.

**Run all A2–A13 on v45.** Do not shorten the test to one observation start or transfer the old flat PASS to v45.

### New calibration — conditionally unnecessary

Retain R149 if the scoped review confirms all of the following:

1. The effective type-4 calibration/DrillOnly path is unchanged, including cash observation, entry, protection, closing, HOLD and recovery behavior.
2. The record format, account identity, start/floor rules, `LoadState`, `BeginDay`, `NextStatus` and settlement semantics are unchanged.
3. The provider, simulated account, contract and fee configuration remain applicable.
4. The exact measured component sequence passes the v45 ordinary replay.
5. The original v44 evidence chain remains independently verifiable.

The current working source places the new fee logic at `impl_v45/FastEval50K.cs:675-773`, including a provisional five-millisecond burst bound. That source remains subject to I178 completion and review.

The calibration provides evidence of the actual DEMO fee amounts, posting structure, zero reported execution charges, gross arithmetic, settlement, type-4 behavior and recovery marker.

It does not prove:

- v45 ordinary dispatch or record commitment on actual market activity;
- v45 timeout, target or slot-end liquidation;
- multi-micro and partial-fill posting behavior;
- live-provider fees or actual live intervention capability.

If the review cannot establish transferability, stop and return to the owner. A repeat calibration would require a new dated procedure built around the already used account.

## 4. Recommended execution schedule

All times are **Chicago CT**. These are planned windows. Every transition requires the previous operation's actual successful completion.

### Global machine controls

Before every delicate interval:

- Confirm the desktop queue, runner and outstanding box jobs are idle.
- Preserve `BOXCTL_OFF`, inactive controller and stopped runner requirements.
- Suspend competing snapshot, upkeep and other desktop automation as appropriate. Check active services as well as timer states.
- Keep the legitimate installer snapshot and required strategy monitoring.
- Require the guard's silent exit 1 and sufficient time for the complete operation.
- Avoid weekdays 06:25–06:45, 07:25–07:45 and 08:10–08:30, and Saturday 09:55–10:20, including endpoint minutes.
- Restore previously active automation only after the exclusive work finishes and its results are verified.

A timeout or uncertain dispatch does not establish that the box is idle.

### Friday 18 December — install

| CT | Action | Gate |
|---|---|---|
| 09:00–13:30 | Finish I178, scoped review, tool adaptations and offline verification. Freeze Thursday's evidence before replacing any receipts. | Reviewed v45 bytes, clean compile, complete regression results and retained-state tooling. |
| 13:30–14:25 | Replay the recovery planner and wrapper against private copies of the actual accepted evidence using stub transports. Verify the archive and identity transition. | All genuine evidence accepted, adverse mutations refused. |
| 14:35 | Log build choice, stage v45, verify generated TAG 1218, source equality and header preflight. | Approved V45 pin. |
| 14:45–15:30 | A0a with the original FastPass tools and approved reference. Independently verify FastEval's stopped marked R3 state. | Unchanged historical evidence and account. |
| 15:30–15:50 | A0b and final grid/account checks. Confirm 270 rows, all off, no FastEval or FastPass row. Isolate the install interval. | No competing jobs. |
| Before 16:00 | Arm the single launcher. | Correct archived seed and no v45 attempt already dispatched. |
| 16:00–16:50 | Full A1 installation, compile, Analyzer comparisons, loaded-MVID seed and retained-state step 12. | Exit 0, `INSTALL 1218 DONE`, every independent check passed. |
| 16:50–17:05 | Verify completion, retained R3 identity, unchanged account and complete v45 evidence. | No strategy enable. |
| 17:10–17:50 | Preferred exclusive record-swap interval. | Successful A1 and corrected recovery tools. |

Thursday's installation took roughly fourteen minutes. This is useful planning evidence, not a guaranteed duration.

**Do not run the existing Friday 16:05 swap wake concurrently with installation.**

If v45 or the required install changes have missed Friday's gate, keep v44 installed and disabled. Do not conduct the affected ordinary DEMO session on v44.

### Record swap — Friday after A1, Saturday fallback

Use the authorized wrapper from `bot/impl_recswap`:

```bash
bash recswap/record_swap_fe.sh cal_recovery_20261218
```

This is the planned command for the subsequent authorized operator. It was not executed during this review.

Require exit 0 and all four exact terminal confirmations:

```text
VERDICT PLAN: PASS
GRID CLEAR | ALL RUNS STOPPED | SWITCH ABSENT
ARCHIVE AND SWAP VERIFIED
VERDICT RECORD_RECOVERY: PASS
```

Keep NinjaTrader open under decision 20. Hold the existing `.lock` and `.manual.gate` exclusively through the write and verification. Preserve the marked backup and replace only the active record.

The original R3 log and heartbeat continue to describe a marked stop. Under the documented post-swap check, the calibration stopped evaluator may return exit 3 with precisely the expected marker and nonzero-balance disagreements. The recovery wrapper must independently verify the clean replacement. This exception is never a general PASS for flat tests.

**Fallback:** Saturday 10:45–11:25, after the Saturday guard and with the machine exclusively reserved. Use this only if Friday's write was never dispatched or its outcome has been independently established.

If the write outcome is uncertain, preserve both locations and all receipts. Do not repeat the swap as a probe.

### Why install before swap

This order follows decision 27's v45-first intent, preserves the known marked shutdown throughout installation and leaves a single reviewed recovery operation between the new loaded build and its first enable.

Swapping first on v44 would still leave a used account and five retained state files. It solves neither current step-12 check and introduces a clean recovered record before installation has succeeded.

### Why `impl_archive` should not be used

The archive tool moves the whole DEMO state collection, including log, heartbeat, gate and lock. Its v43 procedure was appropriate before calibration existed.

Moving the collection now would leave the account database and cash unchanged. The installer would still reject the history. A fresh strategy start could also encounter the used-account and nonzero-balance protections in `impl_v45/FastEval50K.cs:5348-5406`.

Running flat tests in an empty folder and restoring the old folder afterward would discard or disconnect new startup and shutdown history. The archive undo procedure does not support that merge.

**Keep the five files in place.** Archive the installation evidence separately and use the record-swap tool's dedicated marked-record backup.

### Saturday 19 December — contingency and live-host preparation

- 10:45–11:25 reserve for the swap fallback if needed.
- Confirm the completed recovery receipt and the Sunday plan.
- Prepare the new flat helper, calendar, acceptance criteria and private evidence paths.
- Follow the owner's Saturday VPS and purchase decisions separately. Resolve the package and C10 integrity issues before relying on those tools.
- No NinjaTrader strategy installation, compilation, row activation or market-data flat tests on Saturday.

### Sunday 20 December — v45 flats and ordinary one-micro

| CT | Action |
|---|---|
| 15:30–16:05 | Reverify the original successful swap from fresh full state, account and grid receipts, using `ord_fe/RUNBOOK_ord_fe.md:27-70`. Preserve the original swap receipt untouched. |
| 16:05–16:25 | Confirm v45 installation identity, calendar, fee evidence, manual closing IDs, exclusive desktop and readiness of the complete checklist. |
| 16:30–16:45 | A2, create the one disabled empty-schedule flat row. Verify settings and both readbacks. |
| 16:45–17:00 | Leave the machine idle apart from required supervision. No ordinary row yet. |
| 17:00–17:02 | Confirm reopen, fresh prices and the first completed new-trading-date bar. |
| About 17:02–17:25 | A3 through A13 in full, including A9, A10, A12b and removal. |
| About 17:25–17:30 | Verify five stopped runs, clean rolled record, unchanged 12/7 account evidence and restored 270-row inventory. |
| About 17:30–17:40 | Ordinary disabled-row setup, independent readbacks, bind recovery + flat history, schedule and verify the timer. |
| About 17:40–17:48 | Supervised single ordinary enable, START verification, immediate `startup.state`, full-ID `startup_pin.py` and P3 diagnostic. |
| Before first eligible night signal | Require all startup checks complete, active monitoring and no unresolved discrepancy. |

The Thursday measurements in `W/LOG.md:2908-2922` show A2 took about eight minutes, A3 about four minutes and A3–A13 roughly 21 minutes in total.

#### Sunday timing limitation

The existing 17:02 **ordinary** enable cannot coexist with the full v45 flat sequence.

The first expected Strategy 6 secondary bar is 17:59, supported by `impl_v45/FastEval50K.cs:1961,2096-2106,4222-4262` and `impl_livewatch/live_watch/RUNBOOK_live_watch.md:115`. Verify the installed trading-hours template and actual bar alignment before depending on that time.

The proposed delayed start needs an explicit owner exception to the original pre-reopen setup procedure. Permit only the two verified empty-schedule flat runs on that trading date, with no intervening orders, fills, cash changes or other activity.

I recommend a provisional **17:40 last-enable admission target**, subject to a reviewed timing budget. The current enable, confirmation, inspection and START commands have outer timeout budgets exceeding the remaining nominal window. The implementer must address that before promising a guaranteed pre-signal verification.

If the remaining safe time cannot be established, defer the ordinary session. Do not rush checks, shorten required observation periods or assume an uncertain enable failed.

### Monday 21 December — ordinary shutdown and drills

#### Ordinary monitoring

| CT | Requirement |
|---|---|
| By 08:30 | Initialize the offline monitor from Sunday's saved startup evidence. |
| 08:31 | Morning check. Completion before 08:37. |
| 08:35 | Night check. Completion before 08:44. |
| 11:20 | Open-slot check. |
| 14:35 | Midday check and final ORD reconciliation. |
| 14:40 onward | Wait for actual completed final receipts and archive. Then begin shutdown. |

Require all four `ORD OK` results, successful final reconciliation, matching history archive and resolved findings.

The session then performs the authorized one-micro switch-off, verifies frozen heartbeat and stopped history, retires the exact ordinary timer and removes the disabled row. Confirm 270 rows, complete flatness and unchanged account history.

Preserve `history.before.json` in the final midday directory. D1-0 owns the one-time copy and its PRE checks.

A zero-trade ordinary day still requires this shutdown. It provides no completed one-micro trade credit.

#### Monday drills — only if the preceding chain passes

| CT | Action |
|---|---|
| 17:45 | D1-0, fresh evidence directory, history copy, P1–P7, P6 and PRE. Record decision 25's limited waiver. |
| 17:55 | D1 chart and timer preservation. |
| 18:00 | Disabled D1 setup. |
| By 18:24:30 | D1 startup qualified and armed. |
| 18:30 | D1 scheduled entry. Execute the authorized 60-second connection cut only on qualified evidence. |
| After recovery | Complete protected settlement, switch-off, POST, verified record installation, any authorized release, removal and chart/timer restoration. |
| **Before 19:15:00** | D1 must be fully complete and D2-0 must actually have started. Otherwise defer D2. |
| 19:25 / 19:30 | D2 chart closure and disabled setup. |
| By 19:54:30 | D2 startup qualified and armed. |
| 20:00 | D2 scheduled entry and qualified restart with the authorized 30-second downtime. |
| After D2 | Complete recovery, settlement, record verification, removal and restoration. |
| Approximately 21:00–22:30 | Offline readiness review, only after all applicable evidence is complete. |

Relevant controls are `drills/RUNBOOK_drills_fe.md:7-28,48-110,157-195,197-215,255-321` and decisions 22–25.

Keep the existing one-HOLD rule. The conditional additional D2 allowance applies only after a fully settled D1 that consumed its original allowance. Maintain the original confirmation formats. One authorized automatic login attempt is permitted for Monday's D2 only.

An interruption, unmatched evidence, unresolved position or missed D2 admission defers qualification.

### Tuesday 22 December — conditional multi-micro and live decision

**There are two separate decisions and machines.**

#### DEMO on a7-max

- By 15:30, verify Monday's complete one-micro result, D1/D2 settlement, restored environment and identity.
- Confirm the restart did not invalidate the expected loaded module. A matching disk DLL alone cannot establish that. Never silently reseed.
- Only after an actual completed one-micro trade and successful reconciliation, prepare MaxMicros 40 with the same original baseline and independently verified DEMO fee settings.
- Use a fresh seven-day calendar whose first open trading date is Wednesday Dec 23.
- Target 17:02 Tuesday after the first new-date bar.
- Capture a separate startup and monitoring chain.
- Wednesday's session-off remains after its actual final 14:35 reconciliation. Only switch-off is authorized for the multi-micro row.

#### Owner-operated VPS

The earliest install under the current prerequisites is **Tuesday 16:00–16:50**, provided Monday's review is complete, the live package is ready and the owner has explicitly authorized installation.

Then, during active market hours:

1. Owner performs Stage 1 empty-schedule observation and verifies the complete live-host checklist, own loaded identity, connections, state and monitoring.
2. Owner completes the clean stop and required Stage 1 evidence.
3. Only with explicit live go and resolved gates, owner enables Stage 2 at MaxMicros 1 with unknown live fee inputs, continuous supervision and independent emergency routes.
4. Measure and reconcile actual live fees while stopped before any subsequent increase.

Do not transfer the DEMO 1.88/0.94 values into an unverified live-provider configuration.

Avoid simultaneous delicate setup or enable work across the two machines when it would divide supervision. Tuesday is the earliest possible live opportunity. An actual Tuesday fill cannot be promised.

The owner switches the live row off before Wednesday 17:00 under decision 16. Full size remains withheld until appropriate multi-micro evidence, live fee reconciliation and approval.

### If Sunday slips

If the Sunday ordinary start cannot be safely completed, the next normal candidate is Monday Dec 21 evening for Tuesday's trading date.

That moves:

- Ordinary monitoring and shutdown to Tuesday Dec 22.
- Drills to Tuesday evening or a later eligible evening, with renewed dated authorization.
- Readiness to after both qualifying drills.
- First possible live installation to a subsequent permitted break after review and explicit go.

The shortened-session restriction can push trading past the holiday. Update the calendar, dated run identifiers, transition binding, shutdown helpers, drill consent and wakes together. Never backdate Monday's receipts or reuse Monday-only consent.

## 5. Minimal implementation and test list

Apply these as a coordinated change set, with one scoped review covering the relevant deltas under decision 27 and `NOTES/FASTEVAL50K_STATE.md:350-361`.

1. **Freeze the v44 evidence.**  
   Preserve the complete Thursday I/F/C evidence, seed trio, original source, compiler manifest, B8 pack, report and session receipts. Test that later staging cannot alter the historical identity or cause v45 receipts to satisfy v44 checks.

2. **Complete and pin v45.**  
   Require reviewed source equality, clean compile, unchanged 3,853-trade evaluation regressions, unchanged funded-v10 chain and unchanged calibration/record contract. Replay R149 through ordinary stop, target, timed exit and FPX. Test fee excess, restored balances, credits, separated bursts, off-path intermediate values, duplicate observations, partial fills, multiple fills, unknown fees and existing HOLD behavior.

3. **Fix staging, placement and first-attempt seeding.**  
   Add v45 to staging and V44 to predecessor placement. Test correct upgrade, unknown source rejection, downgrade rejection, malformed/missing pins, correct NEW retry, stale seed rejection, interrupted first attempt and refusal to reseed.

4. **Implement retained-state A1.**  
   Add exact R3 account and five-file verification before and after installation. Test current calibrated state, changed cash, substituted order, changed fill terms, extra file/stem, missing gate, unexpected manual switch, changed heartbeat, modified log and changed marker. Keep fresh mode strict.

5. **Repair the recovery checker and wrapper.**  
   Accept the actual session receipt schema and exact reviewed R3 cash component sequence. Replay private copies of the complete accepted evidence with no production transport. Add adverse cases for altered JSON, wrong run, incomplete prestate, emergency B6, malformed retry, cash-component mutation, timing violation, extra posting, stale proof and ambiguous replacement.

6. **Implement recovered flat qualification.**  
   Add the v45 helper and a versioned recovery input. Test the complete marked R3 → replacement → rolled A4 → handoff → stopped R1 → locked release → clean R2 → A13 sequence. Reject a rewritten prefix, extra start, missing stop, changed date/profit, duplicate release, unexpected order and false abort success.

7. **Implement the ordinary transition and cash checker.**  
   Change `sunday.py`, `controller.py`, `state_eval.py` and `startup_pin.py` together. Test recovery identity, both flat runs, the immediate clean predecessor, build/module mismatch, repeated banner, original manual IDs, early/late admission, no prior trading activity, authentic posting bursts and adversarial corrections.

8. **Update drills and settlement.**  
   Bind the v45 identity in `baseline.py` and the drill record installer. Preserve the type-4 path and Monday controls. Test D1/D2 with retained ordinary history, the matching record and module, wrong predecessor, overdue admission, conditional HOLD allowance, failed login, duplicate restart and non-overlapping D1 observation.

9. **Implement dual-chain readiness.**  
   Use the v45 installation and flat set as the main inputs, with explicit archived v44 `--cal-install` and `--cal-flat`. Validate source identities and the reviewed transition. Add positive mixed-build and negative arbitrary-mismatch cases. Retain legacy self-contained fixtures. Extend the post-drill multi-micro evidence join before full-size review.

10. **Refresh the live package and funded predecessor integration.**  
    Replace the current VPS payload and its references, regenerate the nine-file manifest and both reviewed C10 variants, and test the actual deployed live-watch and handoff sources. Keep funded strategy changes separate from the v45 scope.

11. **Update the plans, checklist and wake texts.**  
    Preserve the completed Thursday procedure for evidence replay. Add the prospective Friday–Tuesday sequence and conditional fallback. Test all dated paths, schedules, guards and wake-text assertions.

12. **Run the complete offline verification after deployment.**  
    `NOTES/run_all_suites.sh:10-12,24-56` currently covers 24 suites over 17 kits. Require all 24, all eight drill suites, the v45 harness and additional installer/predecessor tests. The combined runner does not currently copy `install_ff`, so add its targeted coverage. Include fixed-clock Friday, weekend, Sunday and Monday replay.

Existing test files requiring additional coverage include:

- `install_fe/tests/test_flat_env.py:20-29,89-91,161-206`
- `rehearsal_fe/tests/test_thursday.py:19-45`
- `cal_fe/tests/test_thursday.py:289-304,422-423`
- `ord_fe/tests/sunday_fixture.py:4-10`, `tests/test_sunmon.py:292-362`
- `drills/tests/monday_cases.py:22-26`, `tests/test_policy.py:150-185`
- `impl_drillrec/drillrec/test_record_install_drill.py:23,202,251-270`
- `impl_readiness/checks/drill_samples.py:11-12,82-104`, `test_review.py:115-124,179-182`
- `impl_recswap/recswap/test_record_swap.py`
- `impl_recrec/test_verify_record_recovery.py`
- `impl_livewatch/live_watch/tests/fixture.py:43-54`, `tests/test_live_watch.py:190-209`

Preserve genuine historical v44 test cases. Add v45 fixtures wherever the current acceptance route changes.

## 6. Wake-timer corrections

`NOTES/wake_timers_1217.sh:2-14` manages transient timers. Editing the text alone will not replace already scheduled units. Recreate the future timers and verify their actual scheduled times. Explicitly retire obsolete unit names.

| Existing line or wake | Replacement |
|---|---|
| `16-18`, Thursday wakes | Historical, already elapsed. Keep as completed history. |
| `19`, `1218a`, Fri 14:35 | Preserve the new v45 staging wake. Add archived v44 evidence, retained R3 preflight, first-attempt seed isolation and reviewed tool gates. |
| `20`, `1218s`, Fri 16:05 | **Cancel this timing.** Replace with Fri 17:10 after the accepted installation. Remove the obsolete B7 failure/retry branch. |
| New Friday wake | 16:50 installation verdict and box-idle verification. |
| New Saturday wake | 10:45 conditional swap fallback. Refuse to retry an unknown prior dispatch. |
| `21`, `1220s`, Sun 15:30 | Reverify recovery before A2, then Sunday flat checklist. Remove unconditional ordinary enable at 17:02. |
| New Sunday wake | 16:30 A2 and 17:00 reopen supervision. Ordinary enable only after A13 and approved timing admission. |
| New Monday wake | Before 08:30, local monitor initialization. Preserve guarded box admissions at 08:31 and 08:35. |
| `22`, `1221a`, Mon 14:40 | Wait for actual final ORD completion. Perform shutdown and removal. D1-0 owns the archive copy. |
| New Monday wakes | 17:40 drill preparation, 19:10 D2 admission reminder, readiness after complete D2 settlement. |
| `23`, `1222a`, Tue 15:30 | Separate multi-micro eligibility, restart identity verification, owner live decision and VPS install window. |
| `24-25`, Wed 14:40/15:25 | Preserve conditional shutdown and funded staging. Replace the obsolete one-MVID-from-Thursday explanation with the separate v44 calibration and v45 qualification chains. |

Confirm the completed calibration fallback timer cannot initiate additional box work.

## 7. Owner decisions

The following are the remaining choices. Existing delegation decisions 20–25 remain in force within their original scope.

| Decision | Options | Recommendation |
|---|---|---|
| **1. Correct decision 27's execution order** | A. Install Friday, swap afterward, flats Sunday. B. Swap first under v44, then install. C. Defer the upgrade. | **A.** This preserves the marked record through installation and satisfies the closed-market constraint. |
| **2. Handle the existing FastEval state** | A. Reviewed retained-state installation. B. Whole-folder archive and independently designed restore before any startup. C. Defer. | **A.** B adds unnecessary destructive transitions and still requires new account checks. |
| **3. Accept calibration evidence across the upgrade** | A. Retain R149 following the scoped equivalence review. B. Require another calibration. | **A**, conditional on confirmed equivalence. Return to the owner if equivalence fails. |
| **4. Sunday ordinary timing** | A. Permit a delayed start after two verified empty flat runs, before the first eligible signal. B. Preserve the original reopen procedure and move ordinary to Monday. C. Waive v45 flat testing. | **A** if the reviewed timing and evidence gates can be met. Otherwise **B**. C leaves current readiness prerequisites unresolved. |
| **5. Missed Friday gate** | A. Keep v44 disabled and move the installation to Monday's break. B. Proceed with v44 ordinary trading despite R149. | **A.** Decision 27 already supports withholding v44 ordinary use. |
| **6. Zero fills, missed drills or incomplete readiness evidence** | A. Collect additional qualifying DEMO evidence. B. Review specific unexercised cases individually under G2 with documented applicability and mitigation. | **A** for required demonstrations. B is appropriate only for genuinely inapplicable or separately controlled variants. |
| **7. Drills moved off Monday** | A. Renew unattended restart, login, HOLD and P7 decisions for the actual date. B. Have the owner supervise under the standard procedure. C. Defer. | **A** if the owner wants the same delegation. Monday-only consent does not automatically transfer. |
| **8. Funded ordinary cash exposure** | A. Scope an equivalent funded fix and review before funded DEMO trading. B. Retain v5 for Analyzer qualification only while collecting evidence. C. Defer funded work. | **A**, with B available as an interim diagnostic-only choice. |
| **9. VPS account-prefix contingency** | A. Apply the reviewed normal-prefix case. B. Apply the reviewed alternative after privately confirming the actual account type. | Select the applicable tested case without revealing the account name. Resolve the existing manifest/test mismatch first. |
| **10. Live release** | A. Explicitly authorize the reviewed v45 owner-operated installation and subsequently Stage 2 at one micro after qualification. B. Keep live disabled and continue DEMO qualification. | **B until every applicable gate closes.** Only then consider A. Separate approval remains necessary for full size. |

## 8. Final readiness assessment

Monday night's review should proceed even if its outcome is insufficient for live trading.

`impl_readiness/READINESS.md:48-63,73-74,88-92,108-114` requires applicable demonstrations including ordinary one-micro fills, working protection, cancellation, timed liquidation, both fault recoveries and applicable handoff evidence.

A clean zero-trade day can resolve ordinary monitoring coverage only. A stop-loss calibration cannot demonstrate ordinary timed liquidation. Monday's simulated P7 waiver cannot satisfy the live independent-emergency requirement.

`impl_readiness/checks/review.py:40-49,245-263` distinguishes missing demonstrations, contradictions and manual review. Even exit 0 grants no trading authorization.

**The proposed schedule preserves the possibility of Sunday's ordinary session, Monday's drills and Tuesday's first live opportunity. It cannot guarantee any of those outcomes.** The immediate critical work is the reviewed retained-state installer, recovery preflight repairs, recovered flat evaluator, ordinary cash and predecessor checks, and dual-chain readiness review.

RESULT: PLAN READY