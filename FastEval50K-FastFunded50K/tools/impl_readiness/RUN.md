# Evening review

Run this offline review on Monday 21 Dec night after the session completes the drills, performs the verified session-off inspection for each row and finishes stopped reconciliation, settlement and restoration. Keep the adjacent install, rehearsal, calibration, ordinary, drill, impl_recrec and session_off kits in place. Use Python 3.10+ on Linux with the standard library and America/Chicago zone data. No installation, network, desktop access, shell wrappers, guard operations or account credentials are needed. The review reads files and prints fixed IDs, verdicts and counts only.

## Prepare the inputs

**Scope.** Current qualification is v45 on the owner's simulated DEMO account. The session fills the pending v45 SHA-256 in `checks/kits.py` only after R161 confirms the reviewed bytes, unchanged type-4 calibration behavior and unchanged format-9 record and settlement contract. Verify provider, account, contract and fee applicability privately. If any condition is open, withhold the pin. A hash supplied by a run folder cannot approve a build.

1. Keep **two** installation and rehearsal sets. Select the Thursday v44 archive with `--cal-install` and `--cal-flat` (TAG 1217, trading date Dec 18). Select Friday's retained v45 installation and Sunday's recovered flats with `--install` and `--flat` (TAG 1218, trading date Dec 21). Each needs its own target, pins, tagged source, step 5/9/10 evidence including both Analyzer CSVs, original first-attempt seed and exactly one matching flat set. The two loaded MVIDs must differ. Preserve the compiler manifests and full receipts for procedure F. Never reseed or substitute a disk MVID.
2. Select the masked calibration run with `--cal`. Its `morning_reconcile_*.txt` points to a full `MMDD_reconcile_CAL_HHMMSS_PID.txt` in that same calibration run folder. `cal_fe/cal_morning.sh` passes this folder as `CAL_EVIDENCE_DIR`. The tool uses only the constrained basename under `--cal`. Supply the affirmative R149 report with `--b8` whenever reviewing calibration, ordinary or drill evidence. Its unique final fee verdict must match the signed B8 round turn, entry debit and model cost. The run folder must contain the original successful SRs, stage verdicts, TF and stopped receipts. Multiple final attempts require review of all attempts. Preserve the originals and use an unambiguous reviewed set.
3. Include **every** ordinary run since calibration. For each give the last reviewed **trading date**, in Chicago time, from the independent schedule and stop timeline. A future week in calendar.json is fine. Never shorten the interval to hide a missed check. Each included open date needs all due claims, including the last ORD even on a zero-trade day. Keep the original private permissions on Sunday's plan, CAL detail and manual IDs. Preserve `sunday.json`, the complete `startup.state`, the dated JSON, summaries, `sent` receipts, final archive, both session histories and all failed claims.
4. Include each drill directory in the same history chain. Retain the ordinary `startup.state` for D1 P3. The first drill needs the full `prior.state` taken after the ordinary stop, the two PREs and `history.before.json` from the reconciled final ORD. Keep all fault markers, raw masked reconciliations and the verified installed record. The review orders drills by `(EVENING, DRILL)`. On one evening only D1 followed by a later D2 qualifies. Require completed D1 shutdown and settlement, D1's exact run ID as D2's predecessor, `post_drill`, D1's verified `history.json` as D2's `history.before.json`, and matching terms, manual IDs and cash. Keep Monday's original sibling names. D2 also needs consent, the stopped and process evidence, D1's `d1_complete.json`, D2's `d2_start.json` and both extra-HOLD files if D1 used HOLD. Completion and start must both precede 19:15 CT. Do not source any env file. Resolve duplicate, missing or interrupted attempts with the owner before drawing conclusions.
5. Use the [Monday checklist](READINESS.md#monday-checklist) for the HOLD, bracket, installer, release, removal and restoration receipts. Have the private independent evidence for procedures A–F available. Never export a raw log, database, account identifier, unmasked tab or key into this folder or a report.

## Evidence for the transition

- Friday A1 precedes the swap. Keep the retained step-12 inventory result `12_state_check.txt` with `DEMO files now: 5` and final `[exit 0]`, the full masked stopped read `12_retained_sr.txt` and `12_account_check.txt`. Require the original marked R3, same log and frozen heartbeat, retained gate and lock and no manual switch.
- For ACCOUNT and the three TAG 1218 FLAT reconciliations, preserve the full masked result showing zero new activity, 12 orders, 7 executions, cash 50542.70, zero failed checks and successful exit. If the step file is a summary, retain its referenced full result beside it. The basename uses CT date 1218 for ACCOUNT and 1220 for Sunday FLAT. Each step must have its own receipt. Keep the private mapping to the underlying jobs. These are the input conventions for the retained kits. Missing receipts block review. Never edit an original to match them.
- Select the **successful stopped swap** with `--swap DIR` or retain its private copy at `--flat`'s `swap/` subdirectory. Verify the wrapper's exit 0 and four console lines ending in `VERDICT RECORD_RECOVERY: PASS` privately. Keep `expected_replacement.json`, `m4_rows.txt`, both `pre_sr.txt` and `post_sr.txt` including record hashes, both TFs and `post_rows.txt`. The review replays the offline post-verifier. Never rerun the swap for evidence.
- Verify the Sunday pre-A2 checks privately. Require A2–A13 with exactly two empty-schedule runs. A4 rolls the replacement forward once. Preserve A12's complete second stopped history through the delayed ordinary start. Confirm the single enable and startup checks completed before the first eligible signal. Compare Sunday’s private plan and CAL detail byte for byte with the selected originals and verify the original manual IDs.
- Decision 25 waives only the independent emergency route portion of P7 for Monday's simulated drills. Document the waiver, supervision markers, all eight drill suites and remaining controls. Live G4 still needs separate independent emergency access.

## Commands

Start in `bot/impl_readiness`. These commands are for a later authorized offline review. First check the synthetic suite. It creates disposable synthetic files under `checks/` and never uses the selected evidence folders.

```bash
python3 -IB checks/test_review.py
```

Review the calibration, one-micro session and both drills together. Add the 22–23 Dec multi-micro run before full size. For the review substitute the retained run paths and through-dates. The following names and dates illustrate the command syntax only. A multi run is optional. Omit that entire argument pair if it was never attempted. Repeat `--ordinary DIR LAST_DAY` and `--drill DIR` as needed.

```bash
python3 -IB checks/review.py \
  --install ../install_fe --flat ../rehearsal_fe \
  --cal-install ../archive_1217/install_fe --cal-flat ../archive_1217/rehearsal_fe \
  --cal ../cal_fe/run_20261217 \
  --swap ../impl_recswap/recswap/receipt-EXAMPLE \
  --b8 ../../../2026-12-08-per-future/reports/R149_cal_evidence.md \
  --ordinary ../ord_fe/run_20261220_one 2026-12-21 \
  --drill ../drills/run_D1_20261221 \
  --drill ../drills/run_D2_20261221
```

For the later Tuesday session add `--ordinary ../ord_fe/run_20261222_multi 2026-12-23` only after the actual one-micro fill, reconciliations, D1 and D2 settlements and the Wednesday shutdown. Verify a fresh seven-day calendar starting with Dec 23 as the first open date and confirm the loaded module after restart. Monday's D1 PRE cannot cover later activity. Preserve the later run's own complete masked `stopped.state` taken after switch-off, its `ord_multi_off_*` receipts and manual IDs, and `2026-12-23_midday/history.before.json` with the ORD archive digest. The switch-off receipt redacts numeric IDs. The independent full read must have its exact log hash and extend D2's installed history. The later database terms must retain the settled D2 archive. Only switch-off applies to this row.

The CLI requires the approved v44-to-v45 transition for ordinary runs and drills. Historical self-contained replays provide no current qualification. Do not combine unrelated state histories. The source code for parsers always comes from the adjacent kits. The paths passed as evidence are data only. The review never invokes the watch, controller, desktop reader, installer, reconciler jobs or any drill action. It replays the local state evaluators for flat and calibration, P3 on saved startup reads and the bracket view checks. It compares the saved drill state verdicts and evidence. It never executes code or follows tool paths from a run folder.

## Read the result

**Require successful command status, the exact current-run verdict and matching fresh receipts at every step.** A poll can do nothing. A watch END may describe an unresolved outcome. A prior POST or a transport exit cannot confirm a new reconciliation. Check all attempts and record any uncertainty under R4.

Match the 50 IDs to [READINESS.md](READINESS.md). The 16 supporting observations identify which parts of the 34 cited rows were demonstrated. The last line counts all rows. Its `inspect` field gives fixed hints about where to look first when a check fails. A dash means there is no extra hint. It never authorizes trading.

| Exit | Meaning | What to do |
|---|---|---|
| 2 | At least one ATTENTION | Check the evidence for the first affected supporting row. A failed dependency also marks dependent items. If every row is attention, check invocation, Python, timezone data and adjacent parser availability. Review failed attempts independently. |
| 1 | No automated contradiction, at least one non-size observation still NOT EXERCISED | Record missing events. A reported-commission or zero-debit model can leave L04 here. Document inapplicability only after B8. No supplied evidence also exits 1. |
| 0 | No blocking automated finding for this scope. Size-only and historical cases may remain open | Finish every MANUAL duty. Exit 0 grants no authorization. Only the owner can give the go for the first live trade. |

RESOLVED covers the stated evidence only. A single bad run dominates later success. The tool reserves NOT EXERCISED for absent observations and routes. If an entire required run is omitted it remains a gap. A supplied but incomplete or failed run gets ATTENTION. Pre-fault closure requires stopped review and provides no drill credit. When the original bracket closes during acknowledgment or before the first independent open view, a verified recovery may still resolve D1 or D2. HAND stays NOT EXERCISED unless another drill demonstrates it. MANUAL stays pending until reviewed privately. `pending-review` counts manual, attention and missing observations except unexercised size-only or separate historical routes. Counts include related source rows and are not a defect count.

The ordinary kit stores aggregates and digests. For Sunday the checker joins the masked pre-drill SR to the run digest, uses the PRE order and execution term maps and rechecks each trade. For Tuesday it uses the later evidence above. Masking changes log bytes. It cannot independently reproduce the raw prefix or history hashes from a masked SR or prove object identity, unobserved callback timing, replay completeness or continuous protection. Verify the original evidence chain privately. A failed ordinary join can affect many rows at once. Check the matching install, first PRE, complete calendar, daily ORD, adverse summaries, original order history and cash sequence in that order.

Complete B8 by hand against the preserved database evidence even when C and L04 are resolved. Finish the manual timelines and sign the applicability and approval rows last. Record the size and route restrictions for every unseen variant. Keep one micro withheld wherever a required demonstration or explicit approval is unresolved. Nothing in this folder changes any account, strategy, service, monitor or deployment.
