# FastEval50K v44 changes

[Strategy](FastEval50K.cs) · [Offline scenarios](SCENARIOS.md) · [Harness](v44_harness.zip) · [C4 decision](GOLIVE_1216.md#L54) · [Masked A4 log](evidence_a4_state_read_masked.txt)

**C4 is the only behavior change.** Ordinary and scheduled drill starts now use the same first-timer check as an empty-schedule drill start. The installed v43 observation recorded a misleading `Connecting/Connecting` update with both services reporting `Connected`, a healthy update, then one clearance.

| Source | SHA-256 |
| --- | --- |
| [Approved v43](FastEval50K_v43_original.cs) | `f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b` |
| [v44](FastEval50K.cs) | `5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4` |

The v43 harness receipts predate [R144 §2.1](R144_review_v43.md#L100). The source comparison and fresh v43 runs use the approved file above, which already includes that correction.

## Complete source diff by location

| v43 lines | v44 lines | Edit |
| --- | --- | --- |
| 1–5 | [1–3](FastEval50K.cs#L1) | Replace the version header with the C4 summary. |
| 1899 | [1897](FastEval50K.cs#L1897) | Update the build prefix in the DataLoaded `Print`. |
| 4491 | [4489](FastEval50K.cs#L4489) | Update the same prefix in the StartLive `Note`. |
| 6822–6823 | [6820](FastEval50K.cs#L6820) | End the predicate at the price status comparison. Remove `&& DrillOnly && string.IsNullOrEmpty(DrillTimes)`. |

The complete [deferral predicate](FastEval50K.cs#L6816) still requires the exact pair, the original account and connection, both live services connected, no prior loss and a first timer check that has neither begun nor finished. Repeated qualifying reports before that check share one deferral. A healthy callback cannot clear it.

[WatchTick](FastEval50K.cs#L6699) samples the bound services once for startup. If the pair persists in the live readings, the check latches the saved loss. A pair delivered during the sample or after clearance, any other adverse update, or loss of either service still reaches the permanent [ConnectionLost](FastEval50K.cs#L6848) path. Reconnection cannot rearm this instance. Termination before settlement retains the [saved loss](FastEval50K.cs#L1969).

The existing gates still require a completed check for [signal eligibility](FastEval50K.cs#L2020), [readiness](FastEval50K.cs#L2640), [reservation](FastEval50K.cs#L2774), [stop and target setup](FastEval50K.cs#L2811), [entry](FastEval50K.cs#L2998), [cancellation](FastEval50K.cs#L4073) and [exit](FastEval50K.cs#L6465). No timer, order, drill scheduling, property, state, historical calculation or logging path changed.

## Exact text audit

Roslyn parsed both sources as C# 7.3 and compared all **795 string literal tokens** in order. Exactly 793 were identical. There were two substitutions and no additions or removals. The spaces just before the closing quotes below are part of the strings.

| Site | Exact v43 literal | Exact v44 literal |
| --- | --- | --- |
| DataLoaded | `"FastEval50K v43, module "` | `"FastEval50K v44, module "` |
| StartLive | `"FastEval50K v43, module "` | `"FastEval50K v44, module "` |

Both sites still supply the module ID and append `", Calculate="` plus the effective setting. The tested line is `FastEval50K v44, module <id>, Calculate=OnBarClose`. The startup note immediately precedes the existing startup record. The Output prefix, timestamp, file destination and HOLD wrapper are unchanged.

The following three message bodies match the installed A4 sequence exactly, excluding timestamps. The last line shows the existing HOLD for a failed first check with the saved pair.

```text
connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Disconnected, PreviousPriceStatus=Disconnected, live Status=Connected, live PriceStatus=Connected, deferred=True
connection update Status=Connected, PriceStatus=Connected, PreviousStatus=Connecting, PreviousPriceStatus=Connecting, live Status=Connected, live PriceStatus=Connected, deferred=False
connection confirmed, deferred update cleared
HOLD: connection lost, orders Connecting, prices Connecting, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)
```

The harness checks exact account-log and Output diagnostics. Across the 72 inherited startup cases, three `deferred` values changed from `False` to `True` and two successful clearances appeared. Every other connection message body matched. See `receipts/literals.log`, `receipts/connection-notes43.log`, `receipts/connection-notes44.log` and `receipts/c4-notes.log` in the archive. The source audit in `check44.py` also compares every byte below the header after applying just the three substitutions in the table of edits.
