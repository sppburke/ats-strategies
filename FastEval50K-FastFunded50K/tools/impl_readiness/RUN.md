# Evening review

Run this offline review on Monday 21 Dec night after the session completes the drills, performs the verified session-off inspection for each row and finishes stopped reconciliation, settlement and restoration. Keep the adjacent install, rehearsal, calibration, ordinary, drill and session_off kits in place. Use Python 3.10+ on Linux with the standard library and America/Chicago zone data. No installation, network, desktop access, shell wrappers, guard operations or account credentials are needed. The review reads files and prints fixed IDs, verdicts and counts only.

## Prepare the inputs

1. Use Thursday 17 Dec's v44 install and rehearsal directories. The one loaded module ID from `install_fe/10_loaded_mvid.txt` must match flat, calibration, ordinary and both drills. Preserve the original Analyzer seed through review. The FastFunded install moves to Wed 23 Dec. Keep the retained source, target and pins, step 5/9/10 files including both CSVs, and exactly one matching TAG set of the flat step files. Use the matching archive if staging has already replaced target.env. Confirm the original step receipts and compiler manifest under procedure F.
2. Select the masked calibration run with `--cal`. Its `morning_reconcile_*.txt` points to a full `MMDD_reconcile_CAL_HHMMSS_PID.txt` in that same calibration run folder. `cal_fe/cal_morning.sh` passes this folder as `CAL_EVIDENCE_DIR`. The tool uses only the constrained basename under `--cal`. Supply the affirmative R149 report with `--b8` whenever reviewing calibration, ordinary or drill evidence. Its unique final fee verdict must match the signed B8 round turn, entry debit and model cost. The run folder must contain the original successful SRs, stage verdicts, TF and stopped receipts. Multiple final attempts require review of all attempts. Preserve the originals and use an unambiguous reviewed set.
3. Include **every** ordinary run since calibration. For each give the last reviewed **trading date**, in Chicago time, from the independent schedule and stop timeline. A future week in calendar.json is fine. Never shorten the interval to hide a missed check. Each included open date needs all due claims, including the last ORD even on a zero-trade day. Keep the original private permissions on Sunday's plan, CAL detail and manual IDs. Preserve `sunday.json`, the complete `startup.state`, the dated JSON, summaries, `sent` receipts, final archive, both session histories and all failed claims.
4. Include each drill directory in the same history chain. Retain the ordinary `startup.state` for D1 P3. The first drill needs the full `prior.state` taken after the ordinary stop, the two PREs and `history.before.json` from the reconciled final ORD. Keep all fault markers, raw masked reconciliations and the verified installed record. The review orders drills by `(EVENING, DRILL)`. On one evening only D1 followed by a later D2 qualifies. Require completed D1 shutdown and settlement, D1's exact run ID as D2's predecessor, `post_drill`, D1's verified `history.json` as D2's `history.before.json`, and matching terms, manual IDs and cash. Keep Monday's original sibling names. D2 also needs consent, the stopped and process evidence, D1's `d1_complete.json`, D2's `d2_start.json` and both extra-HOLD files if D1 used HOLD. Completion and start must both precede 19:15 CT. Do not source any env file. Resolve duplicate, missing or interrupted attempts with the owner before drawing conclusions.
5. Use the [Monday checklist](READINESS.md#monday-checklist) for the HOLD, bracket, installer, release, removal and restoration receipts. Have the private independent evidence for procedures A–F available. Never export a raw log, database, account identifier, unmasked tab or key into this folder or a report.

## Commands

Start in `bot/impl_readiness`. These commands are for a later authorized offline review. First check the synthetic suite. It creates disposable synthetic files under `checks/` and never uses the selected evidence folders.

```bash
python3 -IB checks/test_review.py
```

Review the calibration, one-micro session and both drills together. Add the 22–23 Dec multi-micro run before full size. For the review substitute the retained run paths and through-dates. The following names and dates illustrate the command syntax only. A multi run is optional. Omit that entire argument pair if it was never attempted. Repeat `--ordinary DIR LAST_DAY` and `--drill DIR` as needed.

```bash
python3 -IB checks/review.py \
  --install ../install_fe --flat ../rehearsal_fe \
  --cal ../cal_fe/run_20261217 \
  --b8 ../../../2026-12-08-per-future/reports/R149_cal_evidence.md \
  --ordinary ../ord_fe/run_20261220_one 2026-12-21 \
  --drill ../drills/run_D1_20261221 \
  --drill ../drills/run_D2_20261221
```

Omit `--cal-install` and `--cal-flat` for this run. Separate archive paths must verify the same v44 loaded identity.

The tool accepts a single installation chain for ordinary runs and drills. Do not combine unrelated state histories. The source code for parsers always comes from the adjacent kits. The paths passed as evidence are data only. The review never invokes the watch, controller, desktop reader, installer, reconciler jobs or any drill action. It replays the local state evaluators for flat and calibration, P3 on saved startup reads and the bracket view checks. It compares the saved drill state verdicts and evidence. It never executes code or follows tool paths from a run folder.

## Read the result

**Require successful command status, the exact current-run verdict and matching fresh receipts at every step.** A poll can do nothing. A watch END may describe an unresolved outcome. A prior POST or a transport exit cannot confirm a new reconciliation. Check all attempts and record any uncertainty under R4.

Match the 50 IDs to [READINESS.md](READINESS.md). The 16 supporting observations identify which parts of the 34 cited rows were demonstrated. The last line counts all rows. Its `inspect` field gives fixed hints about where to look first when a check fails. A dash means there is no extra hint. It never authorizes trading.

| Exit | Meaning | What to do |
|---|---|---|
| 2 | At least one ATTENTION | Check the evidence for the first affected supporting row. A failed dependency also marks dependent items. If every row is attention, check invocation, Python, timezone data and adjacent parser availability. Review failed attempts independently. |
| 1 | No automated contradiction, at least one non-size observation still NOT EXERCISED | Record missing events. A reported-commission or zero-debit model can leave L04 here. Document inapplicability only after B8. No supplied evidence also exits 1. |
| 0 | Automated observations complete except any size-only or historical cases | Finish every MANUAL duty. Exit 0 grants no authorization. Only the owner can give the go for the first live trade. |

RESOLVED covers the stated evidence only. A single bad run dominates later success. The tool reserves NOT EXERCISED for absent observations and routes. If an entire required run is omitted it remains a gap. A supplied but incomplete or failed run gets ATTENTION. Pre-fault closure requires stopped review and provides no drill credit. When the original bracket closes during acknowledgment or before the first independent open view, a verified recovery may still resolve D1 or D2. HAND stays NOT EXERCISED unless another drill demonstrates it. MANUAL stays pending until reviewed privately. `pending-review` counts manual, attention and missing observations except unexercised size-only or separate historical routes. Counts include related source rows and are not a defect count.

The ordinary kit stores aggregates and digests. The checker joins the masked pre-drill SR to the run digest, uses the PRE order and execution term maps and rechecks each trade. Masking changes log bytes. It cannot independently reproduce the raw prefix or history hashes from a masked SR or prove object identity, unobserved callback timing, replay completeness or continuous protection. Verify the original evidence chain privately. A failed ordinary join can affect many rows at once. Check the matching install, first PRE, complete calendar, daily ORD, adverse summaries, original order history and cash sequence in that order.

Complete B8 by hand against the preserved database evidence even when C and L04 are resolved. Finish the manual timelines and sign the applicability and approval rows last. Record the size and route restrictions for every unseen variant. Keep one micro withheld wherever a required demonstration or explicit approval is unresolved. Nothing in this folder changes any account, strategy, service, monitor or deployment.
