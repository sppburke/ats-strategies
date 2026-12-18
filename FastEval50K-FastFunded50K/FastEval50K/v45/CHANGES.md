# FastEval50K v45 changes

[Strategy](FastEval50K.cs) · [Scenarios and results](SCENARIOS.md) · [Offline harness](v45_harness.zip) · [Round 2 review](R162_v45r2_review.md)

Round 3 applies R162 §8 items 1–5 and owner decision 35, **Treat as close evidence (Recommended)**. Item 6 is covered by 13 failing controls in `Round3.cs`. The [round 1](CHANGES_v45r1.md) and [round 2](CHANGES_v45r2.md) notes describe the earlier fee, bracket and position changes. The line numbers in those notes refer to their respective reviewed snapshots.

| Source | SHA-256 |
| --- | --- |
| [v44](FastEval50K_v44_original.cs) | `5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4` |
| [Round 1](FastEval50K_v45r1_reviewed.cs) | `d6dac7df59863b61ed3bdf08341f4d5d55a3cfe1ec41b949d6ed058321ae3e7a` |
| [Round 2](FastEval50K_v45r2_reviewed.cs) | `9ced66e4d72468a2720c21391d43ec8c8a0e4e0980052a201ef106f8e63ae53c` |
| [Final v45](FastEval50K.cs) | `6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a` |

## Round 3 source delta

The harness script `check45.py` compares all intervening bytes against the reviewed round 2 file. The two columns use one-based source lines.

| R162 item | Round 2 lines | Final lines | Change |
| --- | --- | --- | --- |
| Header | After 4 | [5–6](FastEval50K.cs#L5) | List round 3 alongside rounds 1 and 2. |
| 1 · One-way bracket ID | After 317, 326 and 5776 | [321–335](FastEval50K.cs#L321), [345](FastEval50K.cs#L345), [5808](FastEval50K.cs#L5808) | Check both evidence lists before deduplication. On a return to the same temporary ID on the same order after the provider observation, mark the frozen view as requiring refresh and revoke its binding exception. |
| 2 · Whole timer sample | After 216, at 757 and 6838, after 6868 | [219](FastEval50K.cs#L219), [781–785](FastEval50K.cs#L781), [6875](FastEval50K.cs#L6875), [6906–6907](FastEval50K.cs#L6906) | Clear the disagreement flag only on entry to an outer audit. A contradictory read, including a nested position callback, resets the count and prevents that audit from earning a sample. |
| 3 · Failed audit | After 6899 | [6939](FastEval50K.cs#L6939) | Reset the ordinary confirmation count in the watchdog exception handler. Preserve the reduction and the existing HOLD. |
| 4 · Missing terminal entry | 6411 | [6443–6444](FastEval50K.cs#L6443) | During provisional recovery an absent required terminal entry row keeps the evidence unresolved. The [existing 15-second timer](FastEval50K.cs#L6460) continues to run and dispatch stays blocked. |
| 5 · Fee authority | After 816, at 819–820 and 841 | [848–851](FastEval50K.cs#L848), [872](FastEval50K.cs#L872) | Check both verified fee and entry debit before accepting a continuation, including the second debit. Returning with `continuation=false` preserves the [original material-change hint](FastEval50K.cs#L904) immediately. |
| Decision 35 · Target evidence | 576, 582–585, 769–772, 6533 | [595–609](FastEval50K.cs#L595), [797–803](FastEval50K.cs#L797), [6566–6570](FastEval50K.cs#L6566) | At or through the target, promote the outstanding ordinary reduction in both the abbreviated quote check and full protection check. Use the existing maximum rule for all promotions. |

The identity check uses the existing same-object [transition criteria](FastEval50K.cs#L420). A later callback cannot reinstate the disqualified temporary view for dispatch or retirement. Temporary IDs stay out of provider execution identity. The scope remains the current reservation.

Two consecutive fully agreeing [watchdog samples](FastEval50K.cs#L4749) are required to release an isolated reduction. Bars, callbacks and synchronous reruns cannot increment the count. During that window a long bid at or above the target, or a short ask at or below it, corroborates the reduction. A retreat cannot undo `minimumClosed`. The existing execution requirement still governs the veto. A quote alone outside the window retains the previous behavior. The five-millisecond inclusive fee window, amount tolerances and single-posting behavior are unchanged.

The [R162 §9](R162_v45r2_review.md#9-backlog) and [R161 §6](R161_v45_review.md#6-backlog) backlog remains open, including cross-reservation temporary IDs, sub-cent changes, early OCO assignment, protection shortages, split partial settlements, half-cent comparisons and cache ordering.

## Cumulative v44 to v45 log-text audit

Roslyn compared **795 string literal tokens** in order using C# 7.3. Exactly 793 match v44 byte for byte. The two substitutions include a trailing space. Both reviewed v45 snapshots and the final strategy match on all 795 tokens. No log text was added or removed.

| Site | v44 literal | Final v45 literal |
| --- | --- | --- |
| DataLoaded `Print` | [1897](FastEval50K_v44_original.cs#L1897) `"FastEval50K v44, module "` | [2121](FastEval50K.cs#L2121) `"FastEval50K v45, module "` |
| StartLive `Note` | [4489](FastEval50K_v44_original.cs#L4489) `"FastEval50K v44, module "` | [4716](FastEval50K.cs#L4716) `"FastEval50K v45, module "` |

Both sites emit `FastEval50K v45, module <id>, Calculate=OnBarClose`. After those two prefix substitutions, the call expressions and their order match for 97 `Hold`, 9 `LatchFromWorker`, 43 `LoseOwnership`, 50 `Note`, 6 `Print`, 14 `Change`, 16 `ExitDecision`, 6 `WantExit`, 5 fault queue, 1 cash queue and 1 evidence queue calls. The [cash event text](FastEval50K.cs#L5154), numbering, timestamps, Output prefix, paths and HOLD wrappers are unchanged. Which messages occur depends on the observed events. See `receipts/literals.log` and `receipts/supplements.log` in the harness.

## Calibration evidence for v45

The [17 December reconciliation](evidence_1217/cal_reconcile_CAL_masked.txt), [timestamped cash events](evidence_1217/cal_state_read_after_b6_masked.txt#L109) and [R149 reconstruction](R149_cal_evidence.md) support **`VerifiedRoundTurn=1.88`, `CashOnlyEntryPerMicro=0.94`, `CostPerMicro=2`** for the owner's simulated DEMO model. The CAL receipt labels posting unverified on arithmetic alone. The retained events establish the entry allocation and the order of charges.

Both executions report zero commission and fee. Each side debited 0.35 + 0.19 + 0.01 + 0.39 = 0.94 through cash. One micro entered at 27465.25 and stopped at 27455.00 for gross −20.50. Cash moved from 50565.08 to **50542.70** (−22.38). Modeled and daily P&L were −22.50.

Calibration and DrillOnly behavior remain unchanged. The [type-4 exclusion](FastEval50K.cs#L3078), [cash bypass](FastEval50K.cs#L914), [format 9 reader, writer and replacement](FastEval50K.cs#L4830) and [drill cash handling](FastEval50K.cs#L5061) are preserved. All 29 strategy properties, defaults and funded calculations are unchanged. The harness supplies the verified inputs explicitly.

The unverified drill retained its commission HOLD and cash-confirmation timeout. The [stopped record](evidence_1217/cal_state_read_after_b6_masked.txt#L15) still shows `RECOVERY`, `recoveryRequired=1` and the pending signal. The verified ordinary replay booked once and settled in a separate scratch record. The original record and its recovery requirement remain intact.
