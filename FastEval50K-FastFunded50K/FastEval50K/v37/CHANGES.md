# FastEval50K v37

[Strategy](FastEval50K.cs) · [R130](R130_thirty-third_review.md) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v37_harness.zip)

All 26 C# blocks from R130 §§2.1–2.6 and §3.3 HIGH fit the v36 source. The harness's `source.py` reconstructs the entire body below the six-line v37 header from the reviewed input, the blocks and the two identifier substitutions. It verifies byte equality. The only placement choices were where to put the helpers, indentation and blank lines. The funded predicate retains the enclosing condition's closing parenthesis and return.

| File | SHA-256 |
| --- | --- |
| [v36 original](FastEval50K_v36_original.cs), matches [compiler input](v36_compile_SHA256SUMS) | `110833028e287c9e2014dc1a245f3905d1dc1848cefa6f79a277b2068656d2ef` |
| [v37](FastEval50K.cs) | `6f4700027bd0ca797aa4bd30de9cff7b52f13207210076855251670202249949` |

## Review changes

Block numbers follow the C# fences in R130 in reading order. Each row quotes the applied snippet and gives the v37 location.

| R130 item · block | Reviewer excerpt | Application |
| --- | --- | --- |
| §2.1 · 1 | [1508–1512](FastEval50K.cs#L1508) `if (type == 4 && !PriorAllowed())` | Immediately after marker installation, hold and return before setup on disputed frozen history. |
| §2.2 A · 2 | [177–208](FastEval50K.cs#L177) `Tuple<int, double, OrderObservation, double>> initialExec =`, `seedOrders`, `IdleFill`, `IdleOrder` | Replace the ID set. Compare original execution terms or known strategy fills and require known terminal order observations. |
| §2.2 A · 3 | [270–276](FastEval50K.cs#L270) `bool firstOco = false` | Permit an initially empty OCO on the historical attachment comparison. Preserve strict equality for existing callers and retain all other terms. |
| §2.2 B · 4 | [217](FastEval50K.cs#L217) `var represented = new HashSet<string>();` | Track represented order identities beside the uniqueness check. |
| §2.2 B · 5 | [227–237](FastEval50K.cs#L227) `var link = e.Order == null` through `else if (!IdleFill(id, e.Quantity, e.Price, link))` | Capture the attachment and seed quantity, price, link and PriorFee. Check later observations. |
| §2.2 B · 6 | [240–242](FastEval50K.cs#L240) `foreach (string id in initialExec.Keys)` | Require all seeded execution IDs before clearing the working set. |
| §2.2 B · 7 | [256–264](FastEval50K.cs#L256) `represented.Add(a.Id);` and `else if (!IdleOrder(a))` | Seed the order IDs and terms. Replace blanket acceptance by retired signal. |
| §2.2 B · 8 | [267](FastEval50K.cs#L267) `return seedOrders.IsSubsetOf(represented);` | Require each seed order identity through a row or attachment. |
| §2.2 C · 9 | [1410–1438](FastEval50K.cs#L1410) `private bool PriorAllowed()` | Placed immediately before SnapshotHistory. Compare frozen orders, executions and represented identities. Set earlyFee on a changed historical fee. |
| §2.2 D · 10 | [4263–4269](FastEval50K.cs#L4263) `var priorIds = new HashSet<string>();` and `drillPrices[""] = double.NaN;` | Detect duplicate prior IDs inside the existing monitor. Keep the rest of the filter and orders.Add. |
| §2.3 · 11 | [3666–3673](FastEval50K.cs#L3666) `!IdleCashMatches(cash))))` | Reject invalid or disputed drill cash immediately after ReadCash in Reconcile. Keep the initial baseline and floor tests. |
| §2.4 · 12 | [3568–3585](FastEval50K.cs#L3568) `var done = new List<OrderObservation>();` through `initialOrders[a.Id] = a;` | Capture entry and closes, refuse blank IDs and retain observations only after a successful save. |
| §2.4 · 13 | [1848–1854](FastEval50K.cs#L1848) `else if (DrillOnly &&` through `LoseOwnership("unexplained account history");` | Compare the callback object, state, count and nonzero average after the original zero-fill retirement guard. |
| §2.5 A · 14 | [2001–2007](FastEval50K.cs#L2001) `LoseOwnership("unexpected exposure while idle");` | Check both signed arguments and object on validated, idle realtime drills for this instrument. |
| §2.5 B · 15 | [2017–2022](FastEval50K.cs#L2017) `if ((pex \|\| exitQty > 0) &&` | Include an outstanding FPX and distinguish the pre-fill and post-fill reasons. Preserve original-side lag. |
| §2.5 C · 16 | [3759–3760](FastEval50K.cs#L3759) `ReadExposure(true, true);` | Add the closing-fill branch to CaptureCallbackViews. |
| §2.5 C · 17 | [3806–3813](FastEval50K.cs#L3806) `(exitQty > 0 && foreign)))` | Immediately after computing agreement, check strategy, PositionAccount and direct exposure during closing, plus foreign exposure after a fill. |
| §2.6 · 18 | [74–81](FastEval50K.cs#L74) `private string authorizedAccount;` through `CostPerMicro == authorizedCost;` | Add the four private authorization fields and SameDrillSetup beside authorizedHold. |
| §2.6 · 19 | [1334](FastEval50K.cs#L1334) `authorizedAccount = DrillAccount;` | Capture the configured account beside authorizedDrillTimes. |
| §2.6 · 20 | [1481–1486](FastEval50K.cs#L1481) `authorizedFee = VerifiedRoundTurn;` through `authorizedCost = CostPerMicro;` | Capture both fee settings and cost for type 4 immediately before the cash lock. |
| §2.6 · 21 | [1680](FastEval50K.cs#L1680) `!SameDrillSetup() \|\|` | Add the final permission check after DrillSettingsValid. |
| §2.6 · 22 | [3520–3522](FastEval50K.cs#L3520) `(drillTimeConflict \|\| earlyFee \|\| !SameDrillSetup()))` | Extend the initial CommitReady guard. |
| §2.6 · 23 | [4861–4865](FastEval50K.cs#L4861) `feeConflict = true;` and `Hold("drill settings changed");` | Before PlatformWindow, latch the dispute and continue supervision. |
| §3.3 HIGH · 24 | [661](FastEval50K.cs#L661) `public bool SawFill, EvidenceConflict;` | Replace ZeroConflict inside the private FundedOrder type. |
| §3.3 HIGH · 25 | [1787–1805](FastEval50K.cs#L1787) `item.SawFill = true;` and `item.EvidenceConflict \|=` | Remember fill evidence, contradictory aliases, full counts on non-Filled reports and terminal object conflicts. Retain terminal assignment and average checks. |
| §3.3 HIGH · 26 | [1114–1130](FastEval50K.cs#L1114) `!o.Settled \|\| o.EvidenceConflict \|\|` through `o.Value / o.Executed) > 1e-6))))` | Replace only fundedOrders.Exists. Check all aliases, including executed orders, OCO and nonzero averages. Keep the enclosing `) return false;`. |
| Build identifier · §4.3 | [815–817](FastEval50K.cs#L815) and [2976–2978](FastEval50K.cs#L2976) `FastEval50K v37, module <id>, Calculate=OnBarClose` | Only the version digits changed. The live Note remains immediately before startup. |

The type remains `NinjaTrader.NinjaScript.Strategies.FastEval.FastEval50K`. Name, both FastEval50K directories, all 29 NinjaScript properties and format 9 are unchanged. The [two-request limit](FastEval50K.cs#L4709), [exhaustion notice](FastEval50K.cs#L1975) and [startup connection handling](FastEval50K.cs#L5079) are intact. Scheduled starts remain ineligible for deferral. R130 §§2.7–2.9 add no strategy changes. The funded §3.4 MEDIUM synchronous execution case still produces `Unbound funded FPX`.

## Exact literal audit

The source contains 738 literal occurrences and 529 distinct values, up from 727 and 526. After the two identifier substitutions all 727 original occurrences remain in order. There are eleven additional occurrences, including three empty strings. No other message changed. Each identifier prefix ends with one space.

```text
v36  761  "FastEval50K v36, module "    replaced
v37  815  "FastEval50K v37, module "
v37 1125  ""                           added, a.Oco fallback
v37 1125  ""                           added, o.Oco fallback
v37 1510  "unexplained account history"    added
v37 1854  "unexplained account history"    added
v37 2007  "unexpected exposure while idle"    added
v37 2022  "unexpected exposure during drill"    added
v36 2847  "FastEval50K v36, module "    replaced
v37 2976  "FastEval50K v37, module "
v37 3671  "unexplained cash difference, reconcile account history"    added
v37 3812  "unexpected exposure after close"    added
v37 3813  "unexpected exposure during drill"    added
v37 4268  ""                           added, drillPrices key
v37 4864  "drill settings changed"    added
```

The existing `"unexpected exposure after close"` at v36 line 1893 remains at v37 line 2021. The second occurrence is new. The three new reason values are `unexpected exposure while idle`, `unexpected exposure during drill` and `drill settings changed`. The empty strings never go to the logger. The identifier and every direct fault form used by the added sites follow, excluding the existing leading timestamp.

```text
FastEval50K v37, module <id>, Calculate=OnBarClose
HOLD: unexplained account history (no new entries until restart)
additional safety fault: unexplained account history
HOLD: unexplained cash difference, reconcile account history (no new entries until restart)
additional safety fault: unexplained cash difference, reconcile account history
HOLD: unexpected exposure while idle (no new entries until restart)
additional safety fault: unexpected exposure while idle
HOLD: unexpected exposure during drill (no new entries until restart)
additional safety fault: unexpected exposure during drill
HOLD: unexpected exposure after close (no new entries until restart)
additional safety fault: unexpected exposure after close
HOLD: drill settings changed (no new entries until restart)
additional safety fault: drill settings changed
```

`matrix130.py` tested the identifier, six reasons, all twelve forms and actual fault receipts in both builds against the unchanged [evening grammar](evidence_1215/log_grammar.py). The receipts contain all six primary faults and the secondary post-close fault. The other secondary forms were constructed for the grammar test. No forbidden terms outside the existing Hold prefix, leading `connection`, embedded timestamps, malformed lines, event candidates or trading forms appeared in these checks. The existing scheduled `drill skipped` message with LiveStatus remains a trading form, as described in R130 §1.3.

[RECOVERY.md](RECOVERY.md) now covers immediate cash disputes, inventory and retired-order checks, signed exposure and setup changes. The harness moves the historical fixtures described in R130 §2.8 to startup and separately verifies refusal for all 48 late insertions. The offline standalone Roslyn C# 7.3 build passed with warnings treated as errors. The [installed compiler receipt](v36_compile_receipt.txt) covers v36. Installed v37 compilation and module identity remain unverified.
