# FastEval50K v45 changes

[Strategy](FastEval50K.cs) · [Offline scenarios](SCENARIOS.md) · [Harness](v45_harness.zip) · [17 Dec finding](R149_cal_evidence.md#L85)

**One ordinary-session change.** With verified cash-only fees, a short sequence of debits for one side counts as one posting. The [17 Dec stop replay](SCENARIOS.md#17-december-replay) now books once and clears the recovery marker at **50542.70**. The nine individual CashValue events remain in the log.

| Source | SHA-256 |
| --- | --- |
| [Installed v44](FastEval50K_v44_original.cs) | `5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4` |
| [v45](FastEval50K.cs) | `d6dac7df59863b61ed3bdf08341f4d5d55a3cfe1ec41b949d6ed058321ae3e7a` |

## Complete source changes

| v44 lines | v45 lines | Edit |
| --- | --- | --- |
| 1–3 | [1–3](FastEval50K.cs#L1) | Replace the header with the v45 summary. |
| After 285 | [286](FastEval50K.cs#L286) | Reset the in-memory fee observations for each ordinary reservation. The call at [2922](FastEval50K.cs#L2922) excludes type 4. |
| 675–676 | [676–735](FastEval50K.cs#L676) | Introduce the per-reservation balances, monotonic timing and ordered debit checks. |
| After 679 and at 687 | [739–744](FastEval50K.cs#L739), [752](FastEval50K.cs#L752) | Keep the last entry balance for the existing partial-close check. A further component of the same posting cannot set a new close hint. No code clears an existing hint. |
| 692–693 and after 696 | [757–764](FastEval50K.cs#L757) | Recognize a complete fee path ending at booked net cash. Preserve the drill bypass and the [v44 fallback](FastEval50K.cs#L765). |
| 1897 and 4489 | [1965](FastEval50K.cs#L1965), [4557](FastEval50K.cs#L4557) | Change the two build labels. |

## Which balances qualify

I chose **5 ms inclusive from the first debit of each side** to define “close together.” The [masked cash timestamps](evidence_1217/cal_state_read_after_b6_masked.txt#L116) show one timestamp per four-component group and about 14.5 ms from the exit group to gross. The strategy measures elapsed time with `Stopwatch.GetTimestamp()`. An unchanged account read or duplicate callback leaves the starting time alone. A later distinct debit cannot restart the same side's window.

Each new component must lower cash. Before an exit fill, the cumulative debit is capped at filled quantity times `CashOnlyEntryPerMicro`. After an exit fill, the entry side must be complete. The exit cap is closed quantity times `VerifiedRoundTurn - CashOnlyEntryPerMicro`, measured from the actual entry balance. The tolerance is 0.005 on each side and on the complete round turn. The new comparisons round subtraction noise to nine decimal places. The model's `CostPerMicro` never supplies a fee allowance.

Once the full exit quantity and both fees agree, one gross posting may take cash to the booked net. A zero gross needs no change of balance. A reversal, excess, second burst or unexpected intermediate value permanently disqualifies the new path for that reservation. The original checks still decide any path they already accepted, including a single combined exit posting. A second distinct posting can still raise `closeHint` after an exit fill.

The existing [partial-close calculation](FastEval50K.cs#L776), [dispatch checks](FastEval50K.cs#L820), [commit lock](FastEval50K.cs#L4852), [fee agreement](FastEval50K.cs#L5044), [booking](FastEval50K.cs#L5054) and [cash confirmation](FastEval50K.cs#L5189) remain in place. Neither an event alone nor the cached closing balance alone can release the record. All HOLD conditions, defaults, 29 strategy properties and historical calculations are unchanged.

## Exact log-text audit

Roslyn parsed both sources as C# 7.3 and compared all **795 string literal tokens** in order. Exactly **793** match byte for byte. The two substitutions below include the trailing spaces inside the quotes. No literal was added or deleted. No logging call was added or removed.

| Site | v44 exact literal | v45 exact literal |
| --- | --- | --- |
| DataLoaded `Print` | `"FastEval50K v44, module "` | `"FastEval50K v45, module "` |
| StartLive `Note` | `"FastEval50K v44, module "` | `"FastEval50K v45, module "` |

Both sites retain the module ID and `", Calculate="` suffix. The tested message is `FastEval50K v45, module <id>, Calculate=OnBarClose`. The [CashValue format](FastEval50K.cs#L4995), timestamps, numbering, Output prefix, HOLD wrappers and file destinations are unchanged. Existing messages follow the actual outcome, so a successful retirement now produces the usual confirmation instead of the failed replacement message. See `receipts/literals.log`, `receipts/supplements.log` and `check45.py` in the harness.

## Calibration evidence for v45

**No calibration or DrillOnly logic changed. The record remains format 9.** The two shared build labels above also appear during drill startup. They are the only changed lines executed by a drill. The [drill cash functions](FastEval50K.cs#L4902), [event handling](FastEval50K.cs#L4968), [authorized-only bypass](FastEval50K.cs#L761) and [record reader, writer and replacement](FastEval50K.cs#L4671) are byte-identical to v44.

Both builds reproduced the unverified drill's commission HOLD, cleanup timeout and unchanged recovery record. The [17 Dec evidence](R149_cal_evidence.md) retains its meaning for the simulated DEMO model. The verified inputs are `VerifiedRoundTurn=1.88`, `CashOnlyEntryPerMicro=0.94` and `CostPerMicro=2`. They were supplied by the harness. The strategy defaults and original evidence files were left intact.
