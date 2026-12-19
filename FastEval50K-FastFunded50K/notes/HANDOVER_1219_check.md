# Independent check of HANDOVER_1219.md (Codex, read-only, 19 Dec 2026 12:52-13:05 CT)

This is the unedited report of the one independent completeness check of `HANDOVER_1219.md` (brief:
`2026-12-08-per-future/prompts/H1_handover_check.md`). It checked the first draft of the handover, so its line numbers for
`HANDOVER_1219.md` refer to that draft.

How it was used: every item in B (wrong) and C (unclear) is applied in `HANDOVER_1219.md`. From A (missing), the session confirmed
in the files and wrote into the handover: A6, A7, A8, A9, A10, A11 (pointer), A19, A21-A26 (outline), A43-A45, and the Step 20 task.
The other A items are requirements extracted from the runbooks with their source lines. They are not re-verified one by one by
the session: confirm each at its cited lines before acting. The runbooks stay authoritative.

## A. MISSING

1. **Saturday purchase and VPS stop conditions** — `SATURDAY_RUN.md:15-19,57-90`, `SATURDAY_1219.md:39-43`  
   Add “Before provisioning or paying, the owner must clear STOP 1–5, including both agreements, eligibility and Chicago VPS permission, DLL OFF in both phases, TDV/NT CQG, compatible trading and payout rules, one active correlated prop account across all firms, and the four-attempt budget.”

2. **Live monitoring before Stage 2** — `SATURDAY_RUN.md:383,398-419`, `H1_timers.txt:26-27`  
   Add “Before either Stage 2 or Stage 3 enable, the owner completes Step 34, including the appropriate fee and size pins, archived prior monitoring state after verified shutdown, checked shortened calendar, ten absolute-path unit templates, five active evaluation timers, `Linger=yes` and an armed findings waiter.”

3. **Actual live qualification gates** — `I179_v45_plan.md:470-481,589`, `impl_readiness/READINESS.md:100-104,123-126`, `SATURDAY_RUN.md:315`  
   Add “Withhold VPS installation until the live package is ready, both qualifying drills and readiness have passed, and installation is explicitly approved, then require G1–G5, documented applicable-risk dispositions, demonstrated independent recovery and separate full real-money approval before the first trade.”

4. **Ordinary-session intervention limits** — `RUNBOOK_ord_fe.md:7-17,183-187`  
   Add “On exposure, working orders, unresolved findings, uncertain dispatch or any STOP, preserve the actual state and consult the owner immediately before recovery, disable or removal, permitting a fresh numbered attempt only after confirmed non-dispatch and owner resolution.”

5. **Drill emergency authority** — `RUNBOOK_drills_fe.md:199-218,253`, `FASTEVAL50K_STATE.md:337-339`  
   Add “Monday’s delegation permits the normal protected-bracket watch only, with each emergency cancellation, close dry-run and actual close requiring its own specific owner request, and emergency intervention withholding drill PASS, release and D2 admission.”

6. **Controller and competing automation** — `H1_timers.txt:2-3`, `RUNBOOK_drills_fe.md:46,57`, `I179_v45_plan.md:298-308`  
   Add “The snapshot still schedules `ats-boxctl.timer`, so establish its required inactive state before drills, retain `BOXCTL_OFF` and the runner stop flag, verify zero runners, idle controller, desktop and queue, and suspend competing snapshots and upkeep while preserving required monitoring.”

7. **Readiness pin still missing** — `impl_readiness/RUN.md:7,25-29`, `impl_readiness/checks/kits.py:34-35`, `checks/receipts.py:17-26`, `LOG.md:2973,3031`  
   Add “The readiness checker still contains `PENDING_R161_APPROVED_SHA256` independently of the installer pin, so confirm the accepted calibration equivalence and applicability to FINAL v45, fill the reviewed digest there and pass `python3 -IB checks/test_review.py` before relying on readiness.”

8. **Missing Friday readiness evidence** — `impl_readiness/RUN.md:17-19`, `checks/transition.py:92-115`, `install_fe/install_fe.sh:74-86`, `install_fe/12_account_check.txt:4`  
   Add “Resolve the absent `I/12_retained_sr.txt` and the full ACCOUNT reconciliation stored under `rehearsal_fe` instead of beside its summary before Monday’s review, preserving genuine dated evidence and withholding qualification if the required stopped read cannot be established.”

9. **Sunday gate requires additional saved inputs** — `RUNBOOK_ord_fe.md:27-70,84-108`, `sunday_recheck_1220.sh:29-31,54-64`, `ord_fe/sunday.py:250-263`  
   Add “Between 15:30 and 16:05 also complete the ordinary runbook’s pre-A2 verification block, retaining its private shell variables, `approved.sha256`, three dated Sunday reads, matching CAL detail and successful verification for the transition packet.”

10. **Sunday receipt filename incompatibility** — `RUNBOOK_ord_fe.md:94-98`, `rehearsal_fe/row_setup.sh:7,24,30`, `rehearsal_fe/sunday_flat.py:16-17,37-40`, `ord_fe/sunday.py:244-245,265-270`  
    Add “Before Sunday resolve the mismatch between the generated `1220_flat_{configure,press_ok}.txt` and the ordinary checker’s required `1218_flat_{configure,press_ok}.txt`, retaining the originals and a verified byte-identical mapping in the private evidence packet.”

11. **Sunday abort procedure** — `FLAT_fe_checklist_1220.md:3,25-33,162`, `rehearsal_fe/RUNBOOK_fe.md:42-57`, `FASTEVAL50K_STATE.md:555-557`  
    Add “An uncertain A2 blocks enabling, and any failure or uncertainty from A3 onward immediately invokes A-abort, including proof of row absence or shutdown, fresh stopped-state checks and the correct pre- or post-rollover reconciliation, with no ordinary handoff or unauthorized rerun.”

12. **Saturday SSH acceptance criteria** — `SETUP_HOST.md:209-212`, `SATURDAY_RUN.md:279-283`  
    Add “Step 20 also requires the expected bot and v45 build, `unexpected_matching_source_count`, and either `dll_missing` or, for an unrelated existing DLL, all three missing-build, unexpected-build-count and missing-namespace failures, with no other unexplained result.”

13. **Saturday purchase timing and records** — `SATURDAY_1219.md:59-67`, `SATURDAY_RUN.md:85-99`  
    Add “The owner verifies quantity one, actual one-time checkout price and VAULT eligibility, zero funded activation fee and no rebilling, records the receipt and terms privately, and allows 5–15 minutes for activation or 15–30 minutes in busy periods before opening a ticket, with Saturday availability unconfirmed.”

14. **Saturday host configuration** — `SATURDAY_RUN.md:101-162`, `SETUP_HOST.md:40-47,72-82,120-137`  
    Add “Before loading data, establish persistent trading-desktop access, no trading-hours reboot or sleep, Central time synchronized within one second, NT 8.1.9.1 with `MergeBackAdjusted` and `Recalculate`, and stop for fresh verification if another build is required.”

15. **Saturday connection and history checks** — `SATURDAY_RUN.md:132-162`, `GOLIVE_1216.md:379-388`  
    Add “The owner completes Tradovate web onboarding and CME agreements first, verifies both independent emergency controls without submitting orders, connects only the intended provider, checks 300 days of MNQ 03-27 minute history and the ETH calendar, closes the temporary chart and leaves Order Confirmation ON.”

16. **Step 15–19 transfer safeguards** — `SATURDAY_RUN.md:167-204,214-245,250-265`, `APPLY.md:14,42-49,108-117`  
    Add “Require the exact nine-file inventory and all nine hashes on Linux and the VPS, keep strategy sources outside NinjaTrader, isolate owner PowerShell 7 helpers from the read-only scripts, verify the masked pre-install refusal with exit 1, and keep agent access disabled until the pinned-host and restriction tests pass.”

17. **Saturday end state and recurring backups** — `SATURDAY_RUN.md:285-311`, `SETUP_HOST.md:218-231`  
    Add “Saturday ends with NT stopped for the baseline snapshot, encrypted off-VPS agreements and records, zero strategy rows, installs, test orders and live timers, then weekend stopped-NT snapshots and verified encrypted copies of installed identities and state after creation, evaluation end and every payout.”

18. **Sunday VPS quote verdict** — `SATURDAY_RUN.md:308-311`  
    Add “After Sunday’s 17:00 reopen the owner verifies a green connection, ticking MNQ 03-27 bid, ask and last, the original $50,000 balance, zero positions, orders and executions, and zero strategy rows.”

19. **Exact Sunday recheck acceptance** — `LOG.md:3069`, `PROCEDURE_record_recovery.md:459-466,481`, `sunday_recheck_1220.sh:54-64`  
    Add “Inspect the actual output because the wrapper only prints the last two verdicts, requiring §7.3 exit 0 with 32 PASS and zero FAIL and §7.4 exit 3 with only the marked-signal and three unchanged-zero pre-trade profit assertions failing.”

20. **Sunday preparation and flat evidence** — `I179_v45_plan.md:385-396`, `FLAT_fe_checklist_1220.md:7-17,47-62,78-109,120-162`, `flat_env_1220.sh:13-26,63-95`  
    Add “At 16:05–16:25 check identity, calendar, fees and desktop availability, then source `"$I/flat_env_1220.sh" "$SWAP"` with the exact verified receipt, supervise one block at a time, pair each SR and SE in one shell, and preserve the manifest, both full-ID diagnostics, three reconciliations and locked A10 release.”

21. **Post-flat transition verification** — `RUNBOOK_ord_fe.md:76-108`, `RUNBOOK_record_swap.md:45-47`  
    Add “After A13 independently reread full state, account and grid with empty SINCE, require the preserved R3 prefix, frozen clean R2, five stopped runs, unchanged 12/7 inventory and 270 disabled rows, then obtain `POST FLAT VERIFIED` with the matching packet digest.”

22. **Sunday ordinary admission and startup evidence** — `RUNBOOK_ord_fe.md:80,112-146,150-162`  
    Add “Independently verify both ETH templates and the 17:59 secondary close, retain the original loaded MVID, verified empty manual-ID mapping and `first_signal.txt`, check the seven dates Dec 19–25, allow at least 7m40s plus readbacks and scheduling, and verify `ats-ord-c0be648cacc1.timer` enabled and active before the sole enable.”

23. **Sunday startup deadline** — `RUNBOOK_ord_fe.md:127-146`  
    Add “Require `ROW ON DEMO, running state verified`, immediate full `startup.state`, `startup_pin.py` and `diag_conn.py` exit 0, active monitoring and sufficient margin for the 1,120-second enable budget before the first signal, retaining the full ordinary predecessor for D1.”

24. **Monday fallback procedure** — `RUNBOOK_ord_fe.md:231-237`, `I179_v45_plan.md:485-496,585-586`  
    Add “Monday fallback requires successful Sunday flats and post-verification with no possible enable or `attempt.json`, retirement of any unused timer and owner resolution of any disabled row, then fresh 15:00–17:00 transition reads, a `run_20261221_one` packet and calendar from Dec 22, one 17:02–before-17:40 enable, Tuesday monitoring and shutdown, and renewed dated drill, restart, login, HOLD and P7 permissions.”

25. **Monday morning claim deadlines** — `RUNBOOK_ord_fe.md:173-187,197-217`  
    Add “Initialize locally by 08:30 using Sunday’s saved startup and verified timer, run `monitor.py "$ONE" night`, require morning admission before 08:34 and completion before 08:37 and night admission before 08:38 and completion before 08:44, and never replace a missed or interrupted claim with a late read.”

26. **Monday shutdown evidence** — `RUNBOOK_ord_fe.md:199-229`  
    Add “At 14:40 repeat initialization and run `monitor.py "$ONE" midday`, require all four `ORD OK` receipts, `reconciled=true`, matching archive digest and resolved findings even on zero fills, then before 17:00 require `SESSION OFF OK: ord_one`, independent frozen stopped evidence, retirement of only its timer, `ROW REMOVED OK: ord_one` and matching settlement histories.”

27. **Drill preparation and predecessor chain** — `RUNBOOK_drills_fe.md:50-60,92-96,141-155`  
    Add “At each drill’s step 0 verify P1–P7, `ALL 8 TEST SUITES PASSED`, `workspace_saved.ok`, `owner_recovery.ok`, P6 and the first PRE, using ordinary startup and final ORD history for D1 and D1’s pre-fault clean-restart read and settled `history.json` for D2, with only D1 rolling to Dec 22.”

28. **Drill chart closures and watch startup** — `RUNBOOK_drills_fe.md:157-163,357`  
    Add “Check `hold_request.py` before closing charts at 17:55 and 19:25, preserve contracts, labels and active timer inventory, require `CHARTS CLOSED OK`, disabled setup and current `ats-drill-watch` START before the sole enable, then verify all 271 rows, `enable.ok`, clean restart, second PRE and ARMED.”

29. **Fault qualification and hard deadlines** — `RUNBOOK_drills_fe.md:21-30,163-195`  
    Add “Inject only after 90 continuous qualified seconds and current READY with one protected long micro and both original Working OCO legs, observing D1/D2 windows opening 18:29:30/19:59:30, entry deadlines 18:33/20:03, exit deadlines 18:45/20:15, END deadlines 19:00/20:30 and total fault budgets 180/600 seconds including recovery.”

30. **Protected open position procedure** — `RUNBOOK_drills_fe.md:205-209,215,328`  
    Add “For a qualifying open END establish acknowledged D1 or verified stopped D2 exclusive control, retain the switch and private `handoff.json` with route `owner`, and supervise foreground `bracket_watch.sh` through `BRACKET CLOSED`, independently confirming original fill and cancelled sibling even if D2 must be deferred.”

31. **D2 admission receipts and login failure** — `RUNBOOK_drills_fe.md:66-89,183-191,319-325`  
    Add “Before 19:15 obtain `d1_complete.json` through `monday.py complete` with all eleven D1 PASS entries and no `bracket/defer_d2`, then `d2_start.json` through `monday.py start`, record `owner_restart_consent.ok` as `consented_ct=YYYY-MM-DD HH:MM:SS` after workspace preservation, and have the owner verify temporary login-file removal after any login-job failure.”

32. **Precise HOLD allowance evidence** — `RUNBOOK_drills_fe.md:332-357`  
    Add “Count every HOLD request including uncertain or failed dispatch, and only after D1 used its request and fully settled manually create D2’s `owner_extra_hold.decision.txt` containing `2026-12-16 Pre-authorize one more` and `owner_extra_hold.ok` containing `authorize_extra_hold=D2 2026-12-21 <D1-request-UTC>`, otherwise create neither.”

33. **Mandatory drill settlement and record installation** — `RUNBOOK_drills_fe.md:209,257-277,302-317`  
    Add “For each drill, including an already disabled D2, verify session-off, `drill_post.sh` with `RESULT: ALL CHECKS PASSED` and `fee_check_ok=True`, independently review settlement, reserve ten guard-free minutes with NT open for one foreground `record_install_drill.sh`, require `DRILL INSTALL VERIFIED` and independently verify `installed.state` with `baseline.py` before any release or removal.”

34. **Restoration and readiness timing** — `RUNBOOK_drills_fe.md:309-328`, `I179_v45_plan.md:445-452`, `wake_timers_1218.sh:25`  
    Add “After each settled drill restore the 270-row inventory, charts, labels, fresh ES/NQ bars and originally active timers, requiring `CHARTS RESTORED OK` and D2’s verified process-start receipt before timer resumption, then perform readiness approximately 21:00–22:30 only after complete D2 settlement and restoration.”

35. **Readiness inputs, interpretation and sign-off** — `impl_readiness/RUN.md:9-21,31-65`, `READINESS.md:67-75,100-104,123-126`  
    Add “Use the actual v44 archive `I/archive_v44_20261217`, retained 1217 flats, separate 1218 install and flats, successful swap, R149, every ordinary run and both drill folders, privately dispose all 50 IDs and manual A–F duties including B8, and report exit 2 as ATTENTION, 1 as missing non-size evidence and 0 as still requiring manual sign-off.”

36. **Required demonstrations for each size** — `READINESS.md:67-75,123-126`, `RUN.md:59-65`, `I179_v45_plan.md:585`  
    Add “Keep one micro withheld pending applicable ONE, PAIR, CANCEL, TIME, HAND and drill evidence or explicit reviewed disposition, and keep full size withheld pending LOT, PART and RESID evidence, collecting further qualifying sessions wherever required demonstrations remain unseen.”

37. **Tuesday installation and remote verifier verdict** — `SATURDAY_RUN.md:315-340`  
    Add “The owner verifies flatness, zero working orders and enabled rows, the sole pinned v45 source, clean compile and 60-second DLL settle, then records local Windows PowerShell 5.1 verification and picker evidence before the agent requires Step 27 exit 0, `RESULT: PASS`, matching v45 source, build text, namespace and Step 26 DLL hash with no disclosure.”

38. **Stage 1 and Step 30 exact duties** — `SATURDAY_RUN.md:342-379`  
    Add “During active hours the owner reads back all 29 Stage 1 properties, verifies all 13 checks including 120 cash sessions, at least 20 ranges and advancing audits, grants read-only state access, then the agent requires a masked running Central-time v1 state response with complete startup and watchdog identities before the owner pins the VPS’s own loaded identity and verifies a clean flat stop with stationary heartbeat.”

39. **Stage 2 first-fill risk and stopped reconciliation** — `SATURDAY_RUN.md:383-391`, `RECOVERY.md:315-333`, `I164b_latertriage.md:338-346`  
    Add “Before Stage 2 independently read back `DrillOnly=False`, empty drill fields, both unknown fees and cost 2, supervise one trade knowing an entry cash debit can block the bot’s exit, verify protection and flatness independently, disable after the first post-close HOLD and completely close NT before reconstructing fees, cash and all 17 record fields.”

40. **Watcher evidence limitations** — `RUNBOOK_live_watch.md:131-147`, `R163_livepkg.md:109-131`  
    Add “Tuesday evidence expires at midnight CT and requires a post-reopen startup and advancing Wednesday-date audit, with discovery limited to one fill per side, zero execution charges and four matching ordered debits per side, while multiple fills, asymmetric fees, unusual ordering or missing measurements require independent investigation.”

41. **Recurring agent and owner monitoring duties** — `SATURDAY_RUN.md:421-427`, `RUNBOOK_live_watch.md:114-121,174-177`, `SATURDAY_1219.md:106-108`  
    Add “The agent verifies delivery and reports `LIVE OK`, `LIVE ATTENTION` and shortened-day reminders at weekday 08:31, 08:35, 11:20, 14:35 and 15:35 plus Sunday 17:05 for evaluation, while the owner checks health before 17:00 evaluation or 08:30 funded and independently verifies post-slot flatness before the earlier applicable cutoff, investigating missing or unresolved alerts immediately.”

42. **Emergency owner handoff** — `SATURDAY_RUN.md:429-454`, `RECOVERY.md:343-353`  
    Add “For live manual intervention the owner uses one local clean PowerShell 7 console throughout `manual_on_live.ps1`, acknowledged MANUAL ON and two advancing held audits, independent exposure resolution, disabled-row stop and `manual_release_live.ps1 -CheckStop` with NT open, then closed-NT reconciliation and same-console 20-second release, preserving the switch on failure and never delaying emergency action.”

43. **Tuesday multi-micro preparation** — `I179_v45_plan.md:458-466`, `RUNBOOK_ord_fe.md:239-245`, `wake_timers_1218.sh:30`  
    Add “By Tuesday 15:30 establish complete one-micro and drill settlement, restoration and actual loaded-module continuity after D2, then prepare a fresh `_multi` folder, cap 40, original baseline and fees, seven dates from Dec 23, independently checked `first_signal.txt` and new timer before the 17:02 opportunity, followed immediately by its own startup pin and P3.”

44. **Wednesday morning and shutdown evidence** — `wake_timers_1218.sh:31`, `RUNBOOK_ord_fe.md:247-251`, `impl_readiness/RUN.md:45`  
    Add “Arrange coverage before Wednesday 08:31 for the multi-micro morning and 08:35 night checks, followed by 11:20 and 14:35, and after four OK receipts and reconciliation require `SESSION OFF OK: ord_multi`, independent `stopped.state`, retirement of only its timer, retention of the disabled row and a readiness rerun through Dec 23.”

45. **Holiday verification and additional reminders** — `LOG.md:2808`, `SATURDAY_RUN.md:150-152,264,403`, `wake_timers_1218.sh:26-27,31-32`  
    Add “Verify the provisional Dec 24 12:15 close, Dec 25 closure, Dec 27 17:00 reopen, Dec 31 regular close without evening trading, Jan 1 closure and Jan 3 17:00 reopen against CME, Lucid and NT, update `shortened.txt`, and also remind the owner Tuesday 15:30 and Wednesday 14:40.”

46. **Wednesday funded installer pass and recovery** — `RUNBOOK_ff.md:12-15,21-43,47-53`, `FUNDED_READINESS.md:19-26`  
    Add “Log the reviewed choice before staging, require matching V45 and both V6 sources, `NEW`, `BUILD=v6` and `TAG=1223`, supervise the 16:00:15 launch and require `installer exit 0`, `INSTALL 1223 DONE`, `META: OK`, `OUTPUT CHECK: OK`, `RESULT: IDENTICAL`, 3,173 trades, 45 payouts, $110,612, four expected exception markers, zero differences, one loaded-ID seed and zero funded DEMO files.”

47. **Wednesday installer interruption** — `RUNBOOK_ff.md:29-30,45-53`, `FUNDED_READINESS.md:21-23`  
    Add “Restore paper and forward charts before leaving the break even after an interrupted installation, and permit resumption at steps 5–12 only after checking both saved step-4 hashes against current pins and all three installed sources.”

48. **Funded prerequisite work before Christmas** — `DEMO_PLAN_ff.md:11-13,52-58`, `FUNDED_READINESS.md:34-37`  
    Add “By Wednesday before 17:00 complete the FastEval one- and several-micro evidence, both drills and reconciliations, retire competing evaluation monitoring, walk through funded §2 on paper and reconcile the used fixture, sliding the funded schedule if any prerequisite remains open.”

49. **Funded used-account initialization** — `DEMO_PLAN_ff.md:54-57`, `FUNDED_READINESS.md:35-36`, `BACKLOG_before_real_money.md:14`  
    Add “Before even a funded flat observation, privately establish the correct fixture and `HISTORY=dec15` where applicable, reconstruct the five original executions and nine orders plus all intervening history, and have the owner establish independent funded state with NT closed, preserving the true baseline, dates, model and floor.”

50. **Sunday 27 funded setup and enable** — `DEMO_PLAN_ff.md:14-15,22-48,65-88`  
    Add “On Dec 27 from 15:30–16:50 prepare `B/ord_ff` with a disabled cap-one row, verified Simulation fees, loaded v6 identity, seven dates Dec 28–Jan 3 and its own `ats-ord-ff-*` timer, then seek supervised one-time enable from 17:02 after the first new-date minute bar with no activity and before 08:31, requiring clean START and pin evidence.”

51. **Funded daily checks and size transition** — `DEMO_PLAN_ff.md:16-19,91-117`  
    Add “Create wakes for Dec 28–30 at 08:31, 11:20 and 14:35, verify daily ORD even on zero fills, and only after a clean completed cap-one trade allow approximately 14:45–16:50 on Dec 28 for owner shutdown and removal, timer retirement and fresh cap-40 setup with Dec 29–Jan 4 calendar and earliest enable at 17:02.”

52. **Funded rollover and New Year planning** — `DEMO_PLAN_ff.md:17-20,48,133-145`  
    Add “Keep cap one if unqualified, otherwise observe the Dec 29 multi session through the 17:00 rollover and Dec 30 second daily ORD, verify the ratchet and daily reset, stop before Dec 30 17:00 if Dec 31 is shortened, extend calendars before expiry and verify the Jan 4 opportunity.”

53. **Funded recovery and coverage** — `DEMO_PLAN_ff.md:119-145`, `FUNDED_READINESS.md:38-60,86-88`  
    Add “Maintain the masked funded worksheet for both ordinary strategies, multiple fills, protective pairs, cancellations, residual exits and recovery, obtain separate owner approval for any same-date flat-only restart after clean multi and rollover evidence, and never induce funded type-4 drills, exposed restarts or forced fills.”

54. **Live Stage 3 and provider-specific observations** — `SATURDAY_RUN.md:393-396`, `SATURDAY_1219.md:122`, `RUNBOOK_live_watch.md:141-147`  
    Add “At an eligible approved full session verify the disabled row’s cap 40 and independently reconciled fee settings against watcher pins, require clean startup and advancing heartbeats, and keep U6 open until actual provider IDs, restart attachments and the first 17:00 rollover demonstrate no unexplained history failure.”

55. **Evaluation termination and upgrade ETA** — `SATURDAY_RUN.md:456-461`, `SATURDAY_1219.md:109`, `FUNDED_READINESS.md:71`  
    Add “On PASSED, FAILED or REPLACE the owner verifies flatness, disables, retires monitoring and privately archives state before any reset, then on pass confirms settled dashboard status, allows the published 5–30-minute upgrade estimate, completes any KYC and saves the actual funded agreement, or on failure checks the remaining attempt cap and 30-day breach deletion deadline.”

56. **Funded live qualification** — `FUNDED_READINESS.md:68-84`, `RUNBOOK_live_watch.md:58,97-106`  
    Add “Before funded installation obtain separate funded-specific full approval, complete B/D/E and L1–L17 as applicable, refresh the reviewed bundle, manifest, documentation, C10 compatibility, dispatcher and monitoring pins for v6, repeat owner-operated flat observation and one-micro live fee discovery, and enable only morning, open, midday and close timers.”

57. **Payout eligibility, approval and accounting** — `PAYOUT_PROCEDURE.md:3,13-29,35-55,59-86`  
    Add “From funded day one keep an external cycle ledger, resolve actual qualifying-day and cap terms, check the captured $500 minimum cycle profit, 40% best-day limit and $500/$2,000/$2,500 request limits, preserve at least $54,100 cash and $4,100 relative profit on both ledgers, and have the owner stop after close before any single pending request.”

58. **Payout reconciliation and transition deadline** — `PAYOUT_PROCEDURE.md:28-29,64-85,94-103,138`, `SATURDAY_1219.md:34-35`  
    Add “Remain stopped while pending, verify an approved debit independently before subtracting it once from confirmed and model profit with NT closed, preserve floor and daily fields, separately authorize observation and restart, allow only estimated posting within minutes of approval and disbursement within two business days, and stop at payout five or earlier transition notice for the 24-hour election and separate LucidLive approval.”

59. **Remaining real-money review scope** — `BACKLOG_before_real_money.md:11-16,22`, `R165_ff6.md:16`, `FASTEVAL50K_STATE.md:509-518`  
    Add “The batched real-money disposition must include ordinary multi-fill and multi-pair protection, partial FPX, competing executions, replay and contention, split partial-exit settlements and protection shortages during provisional recovery, with funded qualification and historical limitations recorded separately.”

60. **Private evidence exclusion from mirrors and repository saves** — `build_repo_folder.sh:68-71`, `mk_ws.sh:11-16`, `run_all_suites.sh:10-14`, `RUNBOOK_ord_fe.md:47-51,84-98`  
    Add “Before creating mirrors or repository builds, explicitly exclude private recheck and Sunday-verification folders and newly generated private transition, flat-state and receipt artifacts, checking the resulting inventory because the current exclusion lists do not cover them all.”

61. **Repository completion and cleanup** — `FASTEVAL50K_STATE.md:543-545,568-573`, `save_to_repos.sh:27-37,63-70`, `shared-notes-any-agent.md:21-28`, `clean-up-after-yourself.md:24-29`  
    Add “Require all three repositories clean and level with origin/main, verify the README and both pushed branches in each before deleting the build, archive unique scratch results under `scratch_archive/`, check disk usage and active references, and retain reviewed copies and pre-edit backups.”

62. **Deferred maintenance** — `FASTEVAL50K_STATE.md:564-566`, `BACKLOG_before_real_money.md:19,23-25`  
    Add “After the reviewed install and flat work, migrate approximately 33 legacy helper references and rename the scratch backup with a compatibility link, address shared job exit, collision and diagnostic-redaction defects after the first live week with all callers retested, avoid the 23:50–00:10 watch fixture window, close the state evaluator file handle and remove stale `D1_OPEN_HANDOFF` at the next installer change.”

63. **Reboot and future rollover obligations** — `session-crons-survive-resume.md:18-20`, `reboot-helper-restore.md:18-20`, `transient-timers-vanish-on-stop.md:11-17`, `da2-session-notes.md:16,19`, `owner-roll-rule.md:11-15`  
    Add “On resume inventory surviving crons, verify restored read-only helpers against their callers and recreate only missing schedules from recorded commands, then confirm JUN27 rollover dates in NinjaTrader before March 5, 2027 and review the watcher’s March 6 end date.”

## B. WRONG

1. **Funded DEMO switch-off authority** — `HANDOVER_1219.md:327-328`, `FASTEVAL50K_STATE.md:453-456`, `DEMO_PLAN_ff.md:3,107-109,143-145`  
   Replace with “Decision 21 authorizes the session’s specified FastEval DEMO switch-offs, including the drill procedures, while the owner supervises funded DEMO enables and alone disables and removes funded rows unless separately delegated.”

2. **Superseded qualification order** — `HANDOVER_1219.md:318-320`, `FASTEVAL50K_STATE.md:443-456`, `RUNBOOK_ord_fe.md:3-5`  
   Replace with “The current order is ordinary one micro, Monday D1 and D2, Monday readiness, then Tuesday–Wednesday multi-micro DEMO, with the two dated ordinary rows stopped after their respective final reconciliations.”

3. **Repository builder’s claimed ZIP fail-safe** — `HANDOVER_1219.md:192-194`, `build_repo_folder.sh:87-107`, `fast-pass-50k-takeover.md:189-193`  
   Replace with “The builder applies selected text and ZIP substitutions, but its final grep skips binary files, so independently scan raw bytes and decompressed ZIP members case-insensitively for all prohibited substrings and verify zero actual private identifiers before committing.”

4. **Recurring requirement for twelve wakes** — `HANDOVER_1219.md:90-96`, `wake_timers_1218.sh:9-14`, `H1_timers.txt:5-21`  
   Replace with “Twelve future wakes were present at handover, and on subsequent resumes verify exactly the remaining future wakes plus any newly scheduled replacements, accounting for elapsed or handled events.”

5. **I185 changed-file location** — `HANDOVER_1219.md:154-155`, `R166_livepkg2.md:16-25`, `change_records/i185_livepkg2_1219/files.txt:1-9`  
   Replace with “The change-record folder contains the nine-file inventory, manifests and verification records, while the actual changed files are in `B/impl_livepkg2/bot/` and the deployed kits, with their predecessors in `B/impl_livepkg2/prev/bot/`.”

6. **All new tests must fail on old code** — `HANDOVER_1219.md:385-386`, `R166_livepkg2.md:25-31`, `LOG.md:3071`  
   Replace with “Require defect regressions to fail on old code and pass on corrected code, while documented compatibility controls may pass both, as occurred with three of I185’s seventeen new watcher tests.”

7. **Incorrect evidence-mode source line** — `HANDOVER_1219.md:159-160`, `impl_livewatch/live_watch/live_eval.py:54-55,951-952`  
   Replace with “`STAGE2_REOPEN_CT` is defined at `live_eval.py:55`, with the date and strictly-after-reopen checks at lines 951–952.”

8. **Backlog implementation status** — `HANDOVER_1219.md:408-411`, `FASTEVAL50K_STATE.md:62-65,149-159`, `BACKLOG_before_real_money.md:12,16`  
   Replace with “Item 1c’s listed code changes were implemented across v43, v44 and funded v4/v5, and item 3’s successor is now v6 with its installed Analyzer check outstanding, while applicable real-money evidence and approval remain open.”

## C. UNCLEAR

1. **Approximate Sunday cutoff** — `HANDOVER_1219.md:61,210-212,289`, `RUNBOOK_ord_fe.md:125-135`  
   Replace with “Sunday ordinary enable admission is from 17:30 until strictly before 17:40 CT, with sufficient remaining time for every guard, confirmation, inspection, START and startup-evidence check before the verified first signal.”

2. **Conflicting A2 timing in referenced sources** — `HANDOVER_1219.md:206`, `I179_v45_plan.md:387-390`, `RUNBOOK_ord_fe.md:74`, `FLAT_fe_checklist_1220.md:19-27`, `LOG.md:2965`  
   Add “Decision 30 and the dated Sunday checklist supersede the earlier 16:30 A2 instructions in I179 and the ordinary runbook, so do not create the flat row before 17:00.”

3. **Monday fallback presented as automatic** — `HANDOVER_1219.md:210-212`, `RUNBOOK_ord_fe.md:233-237`  
   Replace with “Monday evening is the fallback candidate only if Sunday’s flats and verification passed and no enable could have been dispatched, while incomplete flats or uncertain actions require a newly dated reviewed plan.”

4. **Drill completion time** — `HANDOVER_1219.md:292`, `RUNBOOK_drills_fe.md:9-11,27,208,257-317`  
   Replace with “Monday drill supervision begins approximately 17:45 and continues through actual recovery, settlement and restoration, with 20:30 serving as D2’s watch END deadline and protected exposure potentially requiring longer supervision.”

5. **Wake times versus actual work times** — `HANDOVER_1219.md:68-70,245-259`, `wake_timers_1218.sh:30-31`, `H1_timers.txt:16-18`  
   Add “The Tuesday 17:05 and Wednesday 08:35 reminders arrive after the respective 17:02 and 08:31 work opportunities, so arrange coverage in advance independently of those wakes.”

6. **Stage 3 date** — `HANDOVER_1219.md:272-274,304`, `SATURDAY_RUN.md:393-396`, `wake_timers_1218.sh:32`  
   Replace with “Stage 3 has no fixed date and may proceed only at the next verified eligible full session after stopped live reconciliation, successful applicable multi-micro qualification, monitoring preparation and separate owner approval.”

7. **Guard exit interpretation** — `HANDOVER_1219.md:373-374`, `RUNBOOK_drills_fe.md:46`, `I179_v45_plan.md:298-308`  
   Replace with “Require guard exit 1 with both output streams empty immediately before dispatch, check both clocks and ensure the entire bounded operation fits outside the inclusive protected minutes, treating any error or uncertainty as blocking.”

8. **Literal shell paths and variable initialization** — `HANDOVER_1219.md:7-13,61,75,81,92,114-116,200`  
   Replace with “Initialize the absolute `W`, `B`, `N`, `I`, `H` and private `SCRATCH` variables in each fresh shell before using the examples, and invoke `bash "$N/sunday_recheck_1220.sh" sun` and `bash "$N/wake_timers_1218.sh"` with the variable expanded.”

9. **Repository builder output argument** — `HANDOVER_1219.md:192-195`, `build_repo_folder.sh:2-13`, `save_to_repos.sh:7-8`  
   Replace with “Pass the empty parent directory to `build_repo_folder.sh`, then pass its generated `FastEval50K-FastFunded50K/` child containing `README.md` and `STATE.md` to `save_to_repos.sh`.”

10. **Privacy scan authority** — `HANDOVER_1219.md:193-194,348-350`, `FASTEVAL50K_STATE.md:547-550`, `mk_ws.sh:18-22`  
    Replace with “Never inspect or disclose credential material directly, and use only an expressly permitted count-only scanning mechanism for repository or workspace verification, withholding the save if required checks cannot be completed.”

11. **Review exceptions and frozen files** — `HANDOVER_1219.md:173-180,359-360`, `FASTEVAL50K_STATE.md:511-518`, `R166_livepkg2.md:40-59`  
    Add “Keep R166’s frozen files untouched regardless of C10 timing, withhold live reliance on a NOT READY result until its blockers are resolved, and retain the owner’s narrow second-round exception for a normal-path defect capable of adding exposure or losing protection.”

12. **One-lane wording** — `HANDOVER_1219.md:166,361-362`, `FASTEVAL50K_STATE.md:412-413`, `multicodex-default-only.md:19-25`, `agent_run_one_bw.sh:18-20`  
    Replace with “Use the exclusive one-lane launcher for R166, while the owner’s broader parallel-work decision remains subject to the approved Codex launchers, available capacity and safe separation of work.”

13. **Handover timestamp and snapshot scope** — `HANDOVER_1219.md:1-4`, `FASTEVAL50K_STATE.md:121-131`, `H1_timers.txt:1,29-35`, `LOG.md:3073`  
    Replace with “The handover state is approximately 13:15 CT on Dec 19, with the supplied timer and service snapshot taken at 12:52:01, so recheck outstanding findings, lane completion and active timers when resuming.”

CHECK: GAPS FOUND (63 missing, 8 wrong, 13 unclear)