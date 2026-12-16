# FastEval50K v43 changes

[Strategy](FastEval50K.cs) · [Tests](SCENARIOS.md) · [Historical replay](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v43_harness.zip)

The source compiled as a single C# 7.3 file against the supplied offline API with warnings treated as errors. The [installed compiler receipt](v42_compile_receipt.txt) applies to v42. The v43 build has no installed NinjaTrader receipt or installed module verification.

| Source | SHA-256 |
| --- | --- |
| [Untouched v42](FastEval50K_v42_original.cs) | `4d1c88b934f1b7d34d7215477be5d92ca807aba67ca57572bf15b6d87ccb8fb3` |
| [Edited v43](FastEval50K.cs) | `77744951f71c1ec1b475ea1eecf03e2496b48354c84a5a8497fac9ee8bd2d0f4` |

## Change list

Lines refer to v43. The sources are [R143](R143_thirty-ninth_review.md) and [GOLIVE_1216](GOLIVE_1216.md). The harness checks all 23 C# blocks in R143 §3, including the retained aggregate reduction check, after collapsing whitespace.

| Source section | Where | Change |
| --- | --- | --- |
| R143 §2 | `fixtures42.py` and `receipts/original-*.log` | Kept the accepted fixture generator and both original failing receipts byte for byte. The corrected direct and instrumented logs match the archived v42 passing logs. |
| R143 §3.1 | [PairsAgree](FastEval50K.cs#L620) | Require the stop and requested target to agree on settlement. A working sibling of a settled leg cannot cover a different lot. |
| R143 §3.2 A–B | [SampleOrdinaryStops](FastEval50K.cs#L514), [OrdinaryCapture](FastEval50K.cs#L533), [OnOrderUpdateCore](FastEval50K.cs#L3292), [LiveWatch](FastEval50K.cs#L6621) | Retain cancellation evidence from either callback state or object state on every bracket. Sample the executable quote for ordinary unsettled stops even when inspection ends early. |
| R143 §3.3 | [RetireViews](FastEval50K.cs#L824) | Carry forward earlier account visibility of the terminal ID. Superseded aliases still use the last snapshot. |
| R143 §3.4 | [PositionEvidence](FastEval50K.cs#L651) | Recognize cumulative entry lot sizes before the first exit. Keep the peak, flat, wrong-side and excess checks. |
| R143 §3.5 | [AcceptTerms](FastEval50K.cs#L396), [ProvenView](FastEval50K.cs#L470), [PairsAgree](FastEval50K.cs#L638), [CloseState](FastEval50K.cs#L1657) | Remember every accepted size. Allow a smaller mutable bracket and a reduction ahead of its closing execution. Reject increases and terminal resizing. Require aggregate reductions to be backed by market closes before dispatch. |
| R143 §3.6 | [AcceptTerms](FastEval50K.cs#L403), [TermsMatch](FastEval50K.cs#L438), [OrderObservation](FastEval50K.cs#L1688) | Mark the first binding only for earlier views of the same object that satisfy both strict `FirstId` checks without a refresh requirement. Only these views can omit the original OCO. |
| R143 §3.7 | [State](FastEval50K.cs#L216), [ResetOrdinary](FastEval50K.cs#L287), [MatchedPartial](FastEval50K.cs#L710), [OrdinaryCashSafe](FastEval50K.cs#L760), [DispatchSafe](FastEval50K.cs#L792), [InspectClosing](FastEval50K.cs#L5962) | Recompute partial cash evidence under the cash lock. Require settled closing fills, a supported basis, acceptable fees, post-execution event, matching cache and explained intervening observations. Preserve the close hint. This exception can release a residual exit or entry cancellation. |
| GOLIVE §2 item 1, C2 | [Entry fills](FastEval50K.cs#L3707), [Validate](FastEval50K.cs#L4536), [CashOnly](FastEval50K.cs#L4970), [FeesAgree](FastEval50K.cs#L4975), [BookTrade](FastEval50K.cs#L5015) | Enable calibrated cash-only fees on ordinary types 1–3 in both modes. Require a finite nonnegative debit no greater than the positive verified round turn. The default stays −1. The existing booking checks require zero reported commissions and use filled quantity times the configured debit for overlap. |
| GOLIVE §2 item 2, C3 and owner decision | [StartLive](FastEval50K.cs#L4445) | Refuse a name made entirely of ASCII digits through the existing Hold path before binding, file creation or trading. No new account property. |
| GOLIVE §2 item 3, C5 | [ReconcileCore](FastEval50K.cs#L5265) | Run the ordinary unavailable-cash wait before checking the saved balance. Reuse the 60-second timer. Finite discrepancies still take the existing reconciliation path. |
| Build identification | [Header](FastEval50K.cs#L1), [DataLoaded](FastEval50K.cs#L1896), [StartLive](FastEval50K.cs#L4488) | Update both module identifiers and the header. |

### How the go-live items fit v42

**C2.** Removing all schedule checks also changed eight R94 validation cases. The schedule clause now accepts ordinary settings with `DrillOnly=false` and empty `DrillTimes` while preserving the scheduled and observation-only drill restrictions. The R94 case named `ordinary` supplies an active drill schedule with `DrillOnly=false`. That inconsistent configuration still fails. The existing property grid description refers to drills. See [the operating instructions](RECOVERY.md#cash-debits-outside-execution-commissions) for ordinary use.

Changing only `Validate` and `CashOnly` left `entryFees` at zero when the fixture posted a debit. For one three-micro fill, the observed balance moved from 50,000 to 49,997.18 and then 50,114.36. The final amount matched but [CashPathAgrees](FastEval50K.cs#L696) rejected the earlier debit. The one assignment at line 3707 supplies the calibrated debit for the quantity of each ordinary cash-only entry fill. The separate `reportedFees` ledger continues to record actual commission evidence. No new cash path or fee inference was added.

**C5.** Moving the wait unconditionally changed five R130 drill cases. The wait runs first for ordinary configurations. The following check retains immediate drill refusal on unavailable cash. The change is local to reconciliation. Other idle, in-trade and final cash checks retain their prior behavior.

## Exact string audit

Roslyn counted 791 string literal tokens in v42 and 795 in v43. The table records exact C# spellings, including the trailing space in the build prefix. See `receipts/literals.log`. The stop comparison at v42 line 508 moved into the helper. Identical tokens allow more than one alignment in a sequence diff.

| v42 literal and lines | v43 literal and lines | Use |
| --- | --- | --- |
| `"FastEval50K v42, module "` at 1810 and 4396 | `"FastEval50K v43, module "` at 1896 and 4488 | Two replacements. Both render `FastEval50K v43, module <id>, Calculate=OnBarClose` with the existing `", Calculate="` suffix and effective setting. |
| `"Stop loss"` at 508 | `"Stop loss"` at 516, 522 and 732 | One moved comparison and two additional comparisons. No output. |
| Absent | `@"\A[0-9]+\z"` at 4445 | Full-name match. No output. |
| Absent | `"plain numeric account refused"` at 4447 | Sole new reason. The existing wrapper renders `HOLD: plain numeric account refused (no new entries until restart)`. |
| `"unexplained cash difference, reconcile account history"` at 5177 | `"unexplained cash difference, reconcile account history"` at 5276 | Moved unchanged relative to the wait. |

The existing strings `"waiting for account cash"` and `"account cash unavailable for 60 seconds"` stay in the wait block. The OCO comparison retains both `""` operands from v42 line 424 at v43 line 439. All other literal counts are unchanged. The new reason and rendered build line passed the supplied log grammar, forbidden-word, prefix and timestamp checks. The account refusal occurs before the account log opens and is visible in Output.

The namespace, class, `Name`, 29 public strategy properties, state folder, format 9, two-request ceiling, startup connection policy and historical calculations are unchanged. This round excludes GOLIVE §2 items 4 and 5.
