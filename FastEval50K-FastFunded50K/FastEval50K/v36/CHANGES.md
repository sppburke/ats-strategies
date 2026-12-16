# FastEval50K v36

[Strategy](FastEval50K.cs) · [R128](R128_thirty-second_review.md) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v36_harness.zip)

All 27 C# blocks from R128 §§2.1–2.7 and §3.3 HIGH fit the v35 source. The six header lines summarize v36. The harness's `source.py` reconstructs the remaining source byte for byte from [the untouched v35 input](FastEval50K_v35_original.cs), the review blocks, the namespace edit and both version substitutions.

| Source | SHA-256 |
| --- | --- |
| v35, matches [compiler input](v35_compile_SHA256SUMS) | `46a905f235ab86adf3e6b88b29d2f78e0ae4ab62e76059a299a88f93ff8f3d7a` |
| v36 | `110833028e287c9e2014dc1a245f3905d1dc1848cefa6f79a277b2068656d2ef` |

## Review changes

Block numbers follow the C# fences in reading order. Quotes identify the applied snippets. Indentation and continuation breaks follow the enclosing code. No behavior required an alternative implementation.

| R128 item · block | Reviewer excerpt and v36 location | Application |
| --- | --- | --- |
| §2.1 · 1 | [107–108](FastEval50K.cs#L107) `private double idleExpected;` and `private bool idleDisputed;` | Added beside cash fields. |
| §2.1 · 2 | [2865–2866](FastEval50K.cs#L2865) `idleExpected = startBalance + confirmedProfit;` | Arm for DrillOnly after the inventory check and before subscription. |
| §2.1 · 3 | [3222–3225](FastEval50K.cs#L3222) `if (ValidCash(idleExpected) &&` through `idleDisputed = true;` | Under cashLock retain invalid events and differences above 0.005 before replacing eventCash. A match never clears the flag. |
| §2.1 · 4 | [3269](FastEval50K.cs#L3269) `return !idleDisputed && ValidCash(value) &&` | Retain the rest of IdleCashMatches. This covers idle audits and the pre-entry check. |
| §2.1 · 5 | [1396](FastEval50K.cs#L1396) `idleExpected = 0;` | Disarm inside the reservation cash lock. |
| §2.1 · 6 | [3138–3140](FastEval50K.cs#L3138) `idleExpected = expectedNetCash;` | Rearm DrillOnly after File.Replace within both locks. |
| §2.1 · 7 | [3559–3561](FastEval50K.cs#L3559) `lock (cashLock)` and `idleExpected = cash;` | Rearm after Reconcile successfully saves. |
| §2.2 A · 8 | [168–217](FastEval50K.cs#L168) `initialExec`, `initialOrders`, `private bool IdleHistory(bool seed)` | Seed unique execution IDs and terminal order observations. Compare visible rows, allowing known executions and retired signals as written. |
| §2.2 A · 9 | [2860–2864](FastEval50K.cs#L2860) `if (DrillOnly && !manualHold && !IdleHistory(true))` | Hold and return before subscription on an invalid seed. |
| §2.2 A · 10 | [4680–4681](FastEval50K.cs#L4680) `if (!IdleHistory(false))` | Use Hold inside the existing guarded idle audit before reading cash. |
| §2.2 B · 11 | [1352–1380](FastEval50K.cs#L1352) `private void SnapshotHistory(int type)` | Filled both placeholders with v35 lines 1359–1372 then 1382–1393, reindented only. |
| §2.2 B · 12 | [1407–1415](FastEval50K.cs#L1407) `if (type == 4)` then `SnapshotHistory(type);` before `if (!SaveState()) return;` | Moved the try opening ahead of the marker. Kept the existing SaveState comment, marker assignment, protective setup and catch. |
| §2.2 B · 13 | [1460–1471](FastEval50K.cs#L1460) `if (type != 4)` then `SnapshotHistory(type);` | Ordinary entries still snapshot at the original first block. Kept v35 lines 1373–1381 in place. |
| §2.3 · 14 | [529](FastEval50K.cs#L529) `public Order ReturnOnly;` | Field on private CloseState. |
| §2.3 · 15 | [2280–2281](FastEval50K.cs#L2280) `if (object.ReferenceEquals(o, c.ReturnOnly))` | Clear the distinction when Remember receives that reference. |
| §2.3 · 16 | [4647–4650](FastEval50K.cs#L4647) `sent.ReturnOnly = placed;` | Wrap the existing References.Add for a distinct return. |
| §2.3 · 17 | [3964–3975](FastEval50K.cs#L3964) `!object.ReferenceEquals(c.ReturnOnly, a.Order) &&` through `ObserveUnbound(a, true);` | Check retained terminal callback references before the previous account-row test. Preserve the independent-return controls. |
| §2.4 · 18 | [522–523](FastEval50K.cs#L522) `private readonly HashSet<string> retiredEmpty =` | Track empty drill retirements separately. |
| §2.4 · 19 | [3449–3450](FastEval50K.cs#L3449) `if (pType == 4 && filledQty == 0)` | Add entryName after retired.Add and before resetting quantities. |
| §2.4 · 20 | [1728–1735](FastEval50K.cs#L1728) `LoseOwnership("late fill after retirement");` | Compare name or signal and both sets of fill, state and average evidence before the retired branch returns. |
| §2.5 · 21 | [1578–1585](FastEval50K.cs#L1578) `? (BacktestChain \|\|` through `drills.Count == 0 \|\|` | Recheck Realtime and DrillSettingsValid. Keep side, schedule, stop, target and duration checks. |
| §2.6 · 22 | [1890–1893](FastEval50K.cs#L1890) `LoseOwnership("unexpected exposure after close");` | Check q and current immediately after CaptureBoundary on position updates with a closing fill. |
| §2.7 · 23 | [3107–3108](FastEval50K.cs#L3107) `!InspectClosing(0, out inspect, out accounted,` then `false, false) \|\|` | Omit historical fees on this middle inspection. |
| §2.7 · 24 | [3114–3125](FastEval50K.cs#L3114) `if (!Connected() \|\| !ExecutionsAgree())` | The second historical fee read follows the last service check. Keep the exception, current fee, cash and final checks. |
| §3.3 HIGH · 25 | [607](FastEval50K.cs#L607) `public bool ZeroConflict;` | Field on private FundedOrder. |
| §3.3 HIGH · 26 | [1689–1693](FastEval50K.cs#L1689) `if (filled == 0 &&` through `item.ZeroConflict = true;` | Retain contradictory quantity filled, Filled state or average at terminal callback time. |
| §3.3 HIGH · 27 | [1060–1073](FastEval50K.cs#L1060) `!o.Settled \|\| o.ZeroConflict \|\|` through `a.OrderState != o.TerminalState)))` | Replace only the Exists expression. Check all zero-execution aliases for fills, quantity, name, signal, action, instrument, ID and terminal state. The enclosing if retains its closing parenthesis and return. |
| Owner namespace · §1.3 | [32](FastEval50K.cs#L32) `NinjaTrader.NinjaScript.Strategies.FastPass` → `NinjaTrader.NinjaScript.Strategies.FastEval` | Class and Name remain FastEval50K. Both [default chain](FastEval50K.cs#L793) and [live state](FastEval50K.cs#L2730) directories remain FastEval50K. No file migration or new lock domain. |
| Build identifier · §4.2 | [761–763](FastEval50K.cs#L761) and [2847–2849](FastEval50K.cs#L2847) `FastEval50K v36, module <id>, Calculate=OnBarClose` | Changed only the version digits in Print and Note. The live Note still immediately precedes startup. |

All 29 NinjaScript properties, format 9, [FPX limit](FastEval50K.cs#L4538), [exhaustion notice](FastEval50K.cs#L1856), evaluation engine and [connection handling](FastEval50K.cs#L4903) are unchanged. Scheduled starts remain ineligible for deferral. The inherited §3.4 MEDIUM case still fails with `Unbound funded FPX` when a historical execution precedes binding during the managed exit.

## Exact literal audit

The count went from 724 to 727 occurrences and from 523 to 526 distinct values. Two occurrences changed, four were added and one comparison operand was removed. The remaining 721 occurrences are identical in order. Each identifier prefix ends with one space.

```text
v35  704  "FastEval50K v35, module "
v36  761  "FastEval50K v36, module "
v35 1004  "FPX"                           removed from funded predicate
v36 1735  "late fill after retirement"    added
v36 1893  "unexpected exposure after close"    added
v35 2746  "FastEval50K v35, module "
v36 2847  "FastEval50K v36, module "
v36 2862  "unexplained account history"   added
v36 4681  "unexplained account history"   added
```

The removed operand never went to the logger. The two §2.2 A sites use Hold directly. Both LoseOwnership sites use that same path. The complete new message bodies, including possible secondary faults and the build template, are shown below. Each account-log line receives the existing single leading timestamp.

```text
FastEval50K v36, module <id>, Calculate=OnBarClose
HOLD: unexplained account history (no new entries until restart)
additional safety fault: unexplained account history
HOLD: late fill after retirement (no new entries until restart)
additional safety fault: late fill after retirement
HOLD: unexpected exposure after close (no new entries until restart)
additional safety fault: unexpected exposure after close
```

The [evening grammar](evidence_1215/log_grammar.py) accepted the identifier, three reasons, all six fault forms and the unchanged 86 connection updates and seven clearances. No new line starts with `connection`. No malformed lines, embedded second timestamps, event candidates, trading forms or forbidden terms appeared after allowing the existing Hold prefix. The harness used recorded HOLDs for all three reasons, a recorded additional exposure fault, and constructed the two remaining secondary forms for the grammar test. See `matrix128.py`, `check_notes.py` and the two `*-faults128.log` receipts. The existing cash and final-fee reasons are unchanged.

The standalone offline Roslyn build passed C# 7.3 with warnings treated as errors. The [installed NinjaTrader receipt](v35_compile_receipt.txt) covers v35. Installed v36 compilation and loaded-module verification remain separate.
