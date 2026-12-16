# FastPass50K v33

[Strategy](FastPass50K.cs) · [R122](R122_twenty-ninth_review.md) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v33_harness.zip)

The cumulative correction in R122 §2.7 replaces the v32 startup exception and addresses §§2.4–2.6. All 26 C# blocks in §§2.7 and 3.1–3.8 fit the reviewed source. Block numbers below follow the review in reading order. Line links point to v33. The only changes outside those corrections are the six-line header summary and the two candidate labels.

| R122 item | Quoted snippet and application | Adaptation |
| --- | --- | --- |
| [§2.7 A](FastPass50K.cs#L786) · blocks 1–4 | Replaced `connectionCheck != ConnectionCheck.Deferred` with `connectionCheck == ConnectionCheck.Complete` at both positive gates. Replaced `connectionCheck == ConnectionCheck.Deferred` with `connectionCheck != ConnectionCheck.Complete` at all seven vetoes. Covers live permission, readiness, reservation, setup, entry, cancellation and FPX. | Exact substitutions at all nine sites. [Historical early return](FastPass50K.cs#L784) preserved. |
| [§2.7 B](FastPass50K.cs#L4542) · blocks 5–7 | Added [`public bool Checking;`](FastPass50K.cs#L84) inside private WatchRun and `private string SavedLoss()` before WatchTick. Set `current.Checking = true;` under holdLock, sample outside the lock with `catch (Exception) { up = false; }`, revalidate the run and settle before the manual probe and dispatch. Clearance requires `pendingUpdate && !disconnected`. | Indentation only. |
| [§2.7 C](FastPass50K.cs#L4625) · blocks 8–11 | `ConnectionStatus? status = null, priceStatus = null;` preserves readable values. The callback checks both bindings, both live services, the exact Connecting pair, `(run == null \|\| !run.Checking)` and `DrillOnly && string.IsNullOrEmpty(DrillTimes)`. Preserved `lost` and added `else if (!up)` and the reconnect guard. | Indentation only. |
| [§2.7 D](FastPass50K.cs#L734) · blocks 12–13 | `ConnectionLost(SavedLoss());` resolves an abandoned live deferral under the termination lock before setting terminating. Complete the live check and [`if (!BacktestChain && instanceLock == null)`](FastPass50K.cs#L755) call `FlushHold();`. | Indentation only. Kept the locked-account flush. |
| [§3.1](FastPass50K.cs#L4339) · block 14 | Inserted `!ProtectionSafe(remaining)`, `!ExposureAgrees(true)` and `!ClosingReady(remaining, out inspect, out accounted, true)` with the review's non-short-circuit operators for unsettled brackets. Followed by `PlatformWindow(sentAt = ChicagoNow())` and `!Connected()` for drill exits. | Indentation only. Kept the original closeHint and remaining authorization checks. |
| [§3.2](FastPass50K.cs#L1420) · block 15 | Starts the final drill entry authorization with `allowed = EntryWindow(type, date, true) &&`, followed by the existing connection, mode, state, settings and account checks. | Indentation only. Block 14 supplies the exit clock check once. |
| [§3.3](FastPass50K.cs#L3549) · block 16 | `if (SameExecutionOrder(prior, item))` compares the full observation before merging refresh flags. | Exact replacement. |
| [§3.4](FastPass50K.cs#L4095) · block 17 | `drillEntries.Exists(r => object.ReferenceEquals(entrySeen.Order, r))` covers older managed entry objects after same-ID rebinding. | Indentation only. Kept the following unbound evidence test. |
| [§3.5](FastPass50K.cs#L3741) · block 18 | Added `(c.Ids.Count > 0 && !c.Ids.Contains(a.Id))` alongside BadLeg and BadFpxRow for a requested managed close. | Indentation only. |
| [§3.6 A](FastPass50K.cs#L3735) · blocks 19–20 | Added [`NeedsIndependentRow`](FastPass50K.cs#L441) to CloseState. Set `c.NeedsIndependentRow = true;` on the settled contradiction and on a known active managed bracket with an unproven ID or missing OCO. | Appended the named Boolean to the existing declaration. Indented both blocks. |
| [§3.6 B](FastPass50K.cs#L3997) · block 21 | `if (c.NeedsIndependentRow &&` checks for an absent row or `object.ReferenceEquals(r, row.Order)` among managed references. | Indentation only. Reuses the protective identity reason. |
| [§3.7](FastPass50K.cs#L235) · block 22 | `historic.Oco == a.Oco && historic.Id != a.Id` sets `drillPrices[""] = double.NaN;` for historical reuse of a nonempty OCO. | Indentation only. |
| [§3.8 A](FastPass50K.cs#L288) · block 23 | `private double PriorFee(Execution e)` returns zero for calibration and NaN on a failed verified read. Extended [both tuple types](FastPass50K.cs#L145) and appended [`PriorFee(e)`](FastPass50K.cs#L1341) to Tuple.Create. | Placed the helper before ExecutionsAgree. Fourth type argument is double in both declarations. |
| [§3.8 B](FastPass50K.cs#L329) · blocks 24–26 | Set `earlyFee = true;` on a nonfinite original or changed commission. Added [`if (type == 4 && earlyFee) changed = true;`](FastPass50K.cs#L1430) and [`if (pType == 4 && (drillTimeConflict \|\| earlyFee))`](FastPass50K.cs#L3172) before commitment. | Indentation only. |
| [§5 identifier](FastPass50K.cs#L663) | DataLoaded Print and [the live Note](FastPass50K.cs#L2671) immediately before startup use `FastPass50K v33`. | Only the candidate label changed in both messages. |

## Exact text audit

The only new diagnostic value is the literal `?`. The live status fields independently use it when a value could not be read. At OnBarClose the two identifying messages have this form. Angle brackets below denote runtime substitutions. The usual Note timestamp is separate.

```text
FastPass50K v33, module <GUID>, Calculate=OnBarClose
connection update Status=<Status>, PriceStatus=<PriceStatus>, PreviousStatus=<PreviousStatus>, PreviousPriceStatus=<PreviousPriceStatus>, live Status=<Status-or-?>, live PriceStatus=<PriceStatus-or-?>, deferred=<True|False>
connection confirmed, deferred update cleared
```

The four new read-failure combinations exercised by the harness produced these exact bodies.

```text
connection update Status=Connected, PriceStatus=Connected, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=?, live PriceStatus=?, deferred=False
connection update Status=Disconnected, PriceStatus=Connected, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=?, live PriceStatus=?, deferred=False
connection update Status=Connected, PriceStatus=Connected, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=?, deferred=False
connection update Status=Disconnected, PriceStatus=Connected, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=?, deferred=False
```

All 708 original string literals are accounted for after the two candidate substitutions. Extracting SavedLoss moved the two saved-loss fragments ahead of the clearance literal in source order. Their emitted text stayed unchanged. The 714 v33 literals include two `"?"` values, one empty dictionary key `""`, two repeated uses of `"order or price connection unavailable"` and one repeated `"unproven protective identity "` with its trailing space. SavedLoss reuses `"connection lost, orders "` and `", prices "`. The existing ConnectionLost and HOLD paths supply the original suffixes. For example, the two relevant first-fault bodies are

```text
HOLD: connection lost, orders Connecting, prices Connecting, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)
HOLD: order or price connection unavailable, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)
```

No new event type, timestamp or logging path was added. The unmodified [evening grammar](evidence_1215/log_grammar.py) accepted all 93 v33 connection notes. All 29 NinjaScript properties, format 9, the [two-request ceiling](FastPass50K.cs#L4290) and [exhaustion notice](FastPass50K.cs#L1696) remain unchanged.

## Source and compile evidence

| Input | SHA-256 |
| --- | --- |
| [Untouched v32](FastPass50K_v32_original.cs) | `f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81` |
| [v33](FastPass50K.cs) | `f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd` |

The harness reconstructs the strategy below the header from the v32 compiler input and R122. Standalone Roslyn C# 7.3 compilation against the offline service library passed with warnings treated as errors. The [installed 8.1.9.1 receipt](v32_compile_receipt.txt) covers v32 only. Installed compilation, module verification and supervised qualification remain open.
