# Evening review

Use the offline review workspace after the owner has finished the drills and stopped reconciliation. Keep the five adjacent kits in place. Use Python 3.10+ on Linux with the standard library and America/Chicago zone data. No installation, network, desktop access, shell wrappers, guard operations or account credentials are needed. The review reads files and prints fixed IDs, verdicts and counts only.

## Prepare the inputs

1. Use Thursday 17 Dec's v44 install and rehearsal directories. The one loaded module ID from `install_fe/10_loaded_mvid.txt` must match flat, calibration, ordinary and both drills. Preserve the original Analyzer seed through review. The FastFunded install moves to Wed 23 Dec. Keep the retained source, target and pins, step 5/9/10 files including both CSVs, and exactly one matching TAG set of the flat step files. Use the matching archive if staging has already replaced target.env. Confirm the original step receipts and compiler manifest under procedure F.
2. Select the masked calibration run with `--cal`. Its `morning_reconcile_*.txt` points to a full `MMDD_reconcile_CAL_HHMMSS_PID.txt` in that same calibration run folder. `cal_fe/cal_morning.sh` passes this folder as `CAL_EVIDENCE_DIR`. The tool uses only the constrained basename under `--cal`. The run folder must contain the original successful SRs, stage verdicts, TF and stopped receipts. Multiple final attempts require review of all attempts. Preserve the originals and use an unambiguous reviewed set.
3. Include **every** ordinary run since calibration. For each give the last reviewed **trading date**, in Chicago time, from the independent schedule and stop timeline. A future week in calendar.json is fine. Never shorten the interval to hide a missed check. Each included open date needs all due claims, including the last ORD even on a zero-trade day. Keep the startup and dated evidence JSON files, including failed claims.
4. Include each drill directory in the same history chain. Retain the ordinary `startup.state` for D1 P3. The first drill needs the full `prior.state` taken after the ordinary stop, the two PREs and `history.before.json` from the reconciled final ORD. Keep all fault markers, raw masked reconciliations and the verified installed record. The review orders drills by `(EVENING, DRILL)`. On one evening only D1 followed by a later D2 qualifies. Require completed D1 shutdown and settlement, D1's exact run ID as D2's predecessor, `post_drill`, D1's verified `history.json` as D2's `history.before.json`, and matching terms, manual IDs and cash. D2 also needs the stopped read, consent and process evidence. Do not source any env file. Resolve duplicate, missing or interrupted attempts with the owner before drawing conclusions.
5. Have the private independent evidence for procedures A–F available. Never export a raw log, database, account identifier, unmasked tab or key into this folder or a report.

## Commands

Start in `bot/impl_readiness`. These commands are for a later authorized offline review. First check the synthetic suite. It creates disposable synthetic files under `checks/` and never uses the selected evidence folders.

```bash
python3 -IB checks/test_review.py
```

Owner decision 16 Dec ~19:55 ("Drills Mon, live Tue 22"): the review runs Monday 21 Dec night, after both drills, on the calibration, the one-micro session and the drills; the multi-micro run (Tue 22 -> Wed 23) is added before full size. For the review substitute the retained run paths and through-dates. The following names and dates illustrate the command syntax only. A multi run is optional. Omit that entire argument pair if it was never attempted. Repeat `--ordinary DIR LAST_DAY` and `--drill DIR` as needed.

```bash
python3 -IB checks/review.py \
  --install ../install_fe --flat ../rehearsal_fe \
  --cal ../cal_fe/run_20261217 \
  --ordinary ../ord_fe/run_20261220_one 2026-12-21 \
  --drill ../drills/run_D1_20261221 \
  --drill ../drills/run_D2_20261221
```

Omit `--cal-install` and `--cal-flat` for this run. Separate archive paths must verify the same v44 loaded identity.

The tool accepts a single installation chain for ordinary runs and drills. Do not combine unrelated state histories. The source code for parsers always comes from the adjacent kits. The paths passed as evidence are data only. The review never invokes the watch, controller, desktop reader, installer, reconciler jobs or any drill action. It uses the flat and calibration state evaluators in process with both streams captured, the ordinary kit's schedule and trade checker, and the drill kit's read-only parsing, gate, timing and record comparisons.

## Read the result

Match the 50 IDs to [READINESS.md](READINESS.md). The 16 supporting observations identify which parts of the 34 cited rows were demonstrated. The last line counts all rows. Its `inspect` field gives fixed hints about where to look first when a check fails. A dash means there is no extra hint. It never authorizes trading.

| Exit | Meaning | What to do |
|---|---|---|
| 2 | At least one ATTENTION | Check the evidence for the first affected supporting row. A failed dependency also marks dependent items. If every row is attention, check invocation, Python, timezone data and adjacent parser availability. Review failed attempts independently. |
| 1 | No automated contradiction, at least one non-size observation still NOT EXERCISED | Record missing events. A reported-commission or zero-debit model can leave L04 here. Document inapplicability only after B8. No supplied evidence also exits 1. |
| 0 | Automated observations complete except any size-only or historical cases | Finish all MANUAL rows. An exit zero is never permission to trade. |

RESOLVED covers the stated evidence only. A single bad run dominates later success. The tool reserves NOT EXERCISED for absent observations and routes. If an entire required run is omitted it remains a gap. A supplied but incomplete or failed run gets ATTENTION. Pre-fault closure requires stopped review and provides no drill credit. MANUAL stays pending until reviewed privately. `pending-review` counts manual, attention and missing observations except unexercised size-only or separate historical routes. Counts include related source rows and are not a defect count.

The ordinary kit stores aggregates and digests. The checker joins the masked pre-drill SR to the run digest, uses the PRE order and execution term maps and rechecks each trade. Masking changes log bytes. It cannot independently reproduce the raw prefix or history hashes from a masked SR or prove object identity, unobserved callback timing, replay completeness or continuous protection. Verify the original evidence chain privately. A failed ordinary join can affect many rows at once. Check the matching install, first PRE, complete calendar, daily ORD, adverse summaries, original order history and cash sequence in that order.

Complete B8 by hand against the preserved database evidence even when C and L04 are resolved. Finish the manual timelines and sign the applicability and approval rows last. Record the size and route restrictions for every unseen variant. Keep one micro withheld wherever a required demonstration or explicit approval is unresolved. Nothing in this folder changes any account, strategy, service, monitor or deployment.
