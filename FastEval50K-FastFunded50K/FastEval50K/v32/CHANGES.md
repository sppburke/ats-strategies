# FastPass50K v32

[Source](FastPass50K.cs) · [Review](R111_twenty-eighth_review.md) · [Scenarios](SCENARIOS.md) · [Evaluation](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v32_harness.zip)

All ten C# blocks in [R111 §2](R111_twenty-eighth_review.md) fit cumulatively as written. Block numbers follow the review's reading order. The six-line header summarizes v32. The links below refer to the finished file.

| Item | Reviewer snippet and application | Adaptation |
| --- | --- | --- |
| [§2.1 Final quote](FastPass50K.cs#L4281) | Block 1 inserts `closes.Exists(c => c.Bracket && !c.Settled)` and `quote = pSide > 0 ? GetCurrentBid() : GetCurrentAsk()` after the existing connectivity check. Retained all non-short-circuit inspections, the second connectivity check and the original `closeHint` continuation. | Indentation only |
| [§2.2 Early terminal entry](FastPass50K.cs#L3571) | Block 2 extends `veto` with `!entryTerminalState.HasValue && Terminal(a.State)` and the account or managed-reference test. It retains `BadDrillEntry(a)` or an ID outside a nonempty proven set. | Indentation only |
| [§2.3 A Historical order comparison](FastPass50K.cs#L3608) | Block 3 replaces the four comparisons with `!SameExecutionOrder(old, new OrderObservation(o))` in `NewDrillRow`. Both existing scans use the helper. | Indentation only |
| [§2.3 B Historical ID reuse](FastPass50K.cs#L225) | Block 4 adds `if (priorOrders.Contains(a.Id) &&` after the initial guard in `DrillOrder`. The entry name, signal, drill ID or requested close name can set `drillPrices[""] = double.NaN`. | Indentation only |
| [§2.4 A Historical execution inventory](FastPass50K.cs#L141) | Blocks 5–7 add `Tuple<int, double, OrderObservation>> priorExec`, [clear it](FastPass50K.cs#L1291) immediately after `beforeEntry.Clear()` and [capture](FastPass50K.cs#L1304) `Tuple.Create(e.Quantity, e.Price,` with a nullable order snapshot for type 4. Preserved the locked ID inventory. | Indentation only |
| [§2.4 B Historical execution check](FastPass50K.cs#L300) | Block 8 replaces the historical-ID skip with `!ids.Add(id)`, `!priorExec.TryGetValue(id, out var b)`, quantity, price and nullable attached-order checks before `continue`. | Indentation only |
| [§2.5 A Entry refresh](FastPass50K.cs#L4045) | Block 9 adds the drill exclusion using `object.ReferenceEquals(entrySeen.Order, entryOrder)` and `unbound.Exists` for a disputed identity or ID requiring refresh. | Indentation only |
| [§2.5 B FPX refresh](FastPass50K.cs#L3782) | Block 10 adds the guard with `found.Requested > 0 && BadLeg(found, item)` and `object.ReferenceEquals(r, refresh.Order)` before the existing return. A disputed FPX cannot corroborate itself. | Indentation only |
| [§4 Build identifier](FastPass50K.cs#L642) | The DataLoaded Print and [live Note](FastPass50K.cs#L2639) immediately before startup both emit `FastPass50K v32, module <GUID>, Calculate=OnBarClose` at the tested setting. | Replaced only `FastPass50K v31` with `FastPass50K v32` at each site |
| Item 5a · [Early update](FastPass50K.cs#L4539) | A non-Connected report for the bound live connection can be deferred only before the first check and only when both object statuses read Connected. | One private three-state flag and the two reported values. [StartLive](FastPass50K.cs#L2590) resets the flag. The latest qualifying pair wins if several updates arrive. |
| Item 5b · [Actions](FastPass50K.cs#L752) | Gate live entries like `held` in `TradingAllowed`, [LiveReady](FastPass50K.cs#L1193) and [SubmitLive](FastPass50K.cs#L1207). | Recheck before stop, target, entry, [cancel](FastPass50K.cs#L2236) and [FPX](FastPass50K.cs#L4292) calls. A missed scheduled bar stays skipped. |
| Item 5c · [First timer tick](FastPass50K.cs#L4484) | After rejecting stale timer tokens, settle before the manual probe, dispatch and audit. A true `Connected()` clears the deferral with one note. Otherwise call `ConnectionLost` with the retained pair. | Reuse `holdLock` for the transition. Bar and callback audits cannot settle it. |
| Item 5d · [Other losses](FastPass50K.cs#L4556) | A non-Connected update after that check or while either object status is down invokes the existing loss handler immediately. | [LiveWatch](FastPass50K.cs#L4351) keeps the v31 connection check. No HOLD or disconnect latch is cleared. |
| Item 5e · [Diagnostics](FastPass50K.cs#L4558) | Record each matching Realtime update, including fully connected reports. Capture the four event fields, two live values and the decision for that update. | Use the existing worker queue and [FlushHold](FastPass50K.cs#L4672) to write through [Note](FastPass50K.cs#L4700). |
| Harness and evaluation | Added R111, startup and grammar checks. Preserved the R91–R94 actions and changed five expected quote counts. | The simulated API adds `Connecting`, `PreviousStatus` and `PreviousPriceStatus`. No strategy setting changed. |

## New note text

The two message bodies below are exact, with angle brackets marking runtime substitutions. The first four fields come from the update. The next two come from the live connection. The last field renders as `True` or `False`.

```text
connection update Status=<Status>, PriceStatus=<PriceStatus>, PreviousStatus=<PreviousStatus>, PreviousPriceStatus=<PreviousPriceStatus>, live Status=<liveConnection.Status>, live PriceStatus=<liveConnection.PriceStatus>, deferred=<True|False>
connection confirmed, deferred update cleared
```

The [first recorded start](evidence_1215/1215_sr_abort_172848.txt) and [second recorded start](evidence_1215/1215_sr_diag_stop_204059.txt) show the reported pair but omit the previous values. The simulated previous values below are test inputs. This is the exact successful example from `receipts/connection-notes.log`, excluding the single timestamp that Note supplies at flush time.

```text
connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Disconnected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=True
connection confirmed, deferred update cleared
```

The failure path reuses v31's reason and suffix. For that same reported pair the resulting first fault is exactly

```text
HOLD: connection lost, orders Connecting, prices Connecting, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)
```

## Startup and source checks

[StartLive](FastPass50K.cs#L2637) reads [AccountFlat](FastPass50K.cs#L3424), which rejects any nonflat position or nonterminal account order. The [exposure check](FastPass50K.cs#L2648) requires the strategy, PositionAccount, direct account quantity and ledger to [agree with no foreign exposure](FastPass50K.cs#L3390). A fault prevents ordinary validation. Manual startup only observes. [LiveReady](FastPass50K.cs#L1202) repeats flatness and agreement before entry.

| Compiler input | SHA-256 |
| --- | --- |
| [Original v31](FastPass50K_v31_original.cs) | `dcffcf43fdd50ed78fc4caab6cf71878b871c6be4f4b2e1e7a50beafdd1e6f9f` |
| [Candidate v32](FastPass50K.cs) | `f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81` |

The harness checks the [v31 digest](v31_compile_SHA256SUMS), reconstructs the body from the ten blocks and both identifier substitutions, and compares the remaining changes against `connection.diff`. All 29 NinjaScript properties, format 9, historical trading logic, [two-request FPX limit](FastPass50K.cs#L4240), [exhaustion notice](FastPass50K.cs#L1665) and other existing message text are unchanged.

Roslyn C# 7.3 compiled the strategy alone against separately compiled simulated services with warnings treated as errors. See `receipts/standalone.log`. The [installed receipt](v31_compile_receipt.txt) covers v31. Installed v32 compilation, module verification, Analyzer replays and the flat-account rehearsal remain open.
