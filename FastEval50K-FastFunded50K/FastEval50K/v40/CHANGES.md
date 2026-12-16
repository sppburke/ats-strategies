# FastEval50K v40 changes

[Strategy](FastEval50K.cs) · [R135](R135_thirty-sixth_review.md) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v40_harness.zip)

The edit starts from the [untouched v39 source](FastEval50K_v39_original.cs). All 31 C# blocks in R135 fit as written. Block 5 belongs to the harness. The other 30, the five §2.3 A substitutions, the §2.3 C assignment and the two build identifiers reconstruct the entire strategy below its six-line header. The header summarizes v40. No substitute expressions or renamed identifiers were needed.

| Input | SHA-256 |
| --- | --- |
| v39, verified against [the compiler input hash](v39_compile_SHA256SUMS) | `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a` |
| v40 | `bb0f4b29a28ec0f26af8c46032061cf31faab14a3b5e682f915898d79a358bf9` |

## Applied review items

Block numbers follow the C# fences in review order. The excerpts quote the distinguishing code. Lines refer to v40 unless marked otherwise. The harness's `source.py` extracts the full blocks from R135, applies them to the v39 input by original line number and compares bytes. Placement, indentation and blank lines are the only formatting choices. In block 13 the numbered comments identify the five insertion sites. In block 20 the two outer closing parentheses remain from the existing condition.

| R135 item and block | Reviewer excerpt | Location and effect |
| --- | --- | --- |
| §2.1 · 1 | `if (DrillOnly &&` and `(first \|\| date > lastEodDate \|\| run == null))` | [4252–4253](FastEval50K.cs#L4252) extends the guard to restart and rollover. The history and cash checks inside it are unchanged. |
| §2.2 A · 2 | `private readonly Dictionary<string, double> basisById =`, `ProvenAverage`, `SeedRow`, `SeedTotals` | [235–306](FastEval50K.cs#L235) groups attached executions by ID, checks terminal state and tick alignment, records weighted prices and validates counts and averages on both sources. |
| §2.2 A · 3 | `if (seed && !SeedTotals())` | [486–487](FastEval50K.cs#L486) runs before the original positive quantity, price and attachment comparisons. |
| §2.2 B · 4 | `if (a.Id != b.Id && a.Oco == b.Oco)` | [517–523](FastEval50K.cs#L517) rejects a seeded Market order sharing a nonempty OCO with any other order. |
| §2.2 harness · 5 | `old.Order.OrderState = S.Filled;` and `old.Order.Filled = 1;` | `R97.cs` 145–146, immediately before `Account.Executions.Add(old);`. This makes the history consistent in the 48 inherited delayed and reused-ID cases. Timing, removal, ID reuse and checks remain intact. `R135.cs` also tests the original Working 0 attachment explicitly. |
| §2.3 A · 6 | `a.Average == 0 && ProvenAverage(b)`, `InitialFillFor(old.Id) &&`, `LinkAgrees(old, a);` | [341–368](FastEval50K.cs#L341) adds `HistoryMatch`, `InitialFillFor` and `HistoryOrder`. First-OCO enrichment on order rows requires a filled historical Market order with evidence of an initial execution. |
| §2.3 A · v39 237 | `HistoryMatch(old, link, true)` | [314](FastEval50K.cs#L314) keeps the negation and group checks in `LinkAgrees`. |
| §2.3 A · v39 293 | `HistoryOrder(old, a)` | [399](FastEval50K.cs#L399) compares the idle row. |
| §2.3 A · v39 559 | `HistoryMatch(frozen, a)` | [695](FastEval50K.cs#L695) compares the frozen link. |
| §2.3 A · v39 580 | `HistoryOrder(old, new OrderObservation(old.Order))` | [721–722](FastEval50K.cs#L721) checks the retained order with the original negation. |
| §2.3 A · v39 4419 | `HistoryOrder(old, new OrderObservation(o))` | [4621](FastEval50K.cs#L4621) checks the current collection row with the original negation. |
| §2.3 B · 7 | `var retained = priorExec[id].Item5.Order;` | [698–704](FastEval50K.cs#L698) permits a matching copy after genuine reattachment. Keeps the checks against the original established attachment. |
| §2.3 C · 8 | `private HashSet<string> lastLinks =` | [189–190](FastEval50K.cs#L189) stores the most recent link IDs. |
| §2.3 C · 9 | `represented.UnionWith(lastLinks);` | [206–207](FastEval50K.cs#L206) counts current rows and attachments. The complete execution subset check remains. |
| §2.3 C · 10 | `var links = new HashSet<string>();` | [748](FastEval50K.cs#L748) starts a set for this enumeration. |
| §2.3 C · 11 | `if (o != null)` and `links.Add(o.OrderId);` | [769–770](FastEval50K.cs#L769) counts attachments for pre-entry IDs. |
| §2.3 C · 12 | `links.Add(link.Id);` | [797](FastEval50K.cs#L797) counts a successfully matched late retired execution. |
| §2.3 C · inline | `lastLinks = links;` | [857](FastEval50K.cs#L857) publishes immediately before `lastExecRows = ids;`. |
| §2.4 · 13, v39 807 | `Signal = o.FromEntrySignal ?? "";` | [956](FastEval50K.cs#L956) normalizes missing signals at capture. |
| §2.4 · 13, v39 672 | `first.Signal != (o.FromEntrySignal ?? "")` | [818](FastEval50K.cs#L818) compares the collected execution. |
| §2.4 · 13, v39 2227 | `atCallback.Signal != (order.FromEntrySignal ?? "")` | [2411](FastEval50K.cs#L2411) compares the callback identity. |
| §2.4 · 13, v39 2455 | `signal = o?.FromEntrySignal ?? ""` | [2649](FastEval50K.cs#L2649) retains the surrounding multi-variable declaration. |
| §2.4 · 13, v39 2531 | `(prior.Oco ?? "") == (oco ?? "") &&` and `prior.Action == action;` | [2725–2726](FastEval50K.cs#L2725) equates absent OCOs for duplicate callbacks. Nonempty values remain strict. |
| §2.5 A · 14 | `private readonly HashSet<string> listedExec =` | [198–199](FastEval50K.cs#L198) retains preliminary execution visibility across reservations. |
| §2.5 A · 15 | `listedExec.UnionWith(ids);` | [851](FastEval50K.cs#L851) records enumerated IDs before filtering for callback stamps. The `observedExec` logic and resets remain. |
| §2.5 A · 16 | `if (!listedExec.IsSubsetOf(beforeEntry))` | [1878–1879](FastEval50K.cs#L1878) requires those IDs at the next authorization. |
| §2.5 A · 17 | `if (seenExecutions.ContainsKey(p.Key))` and `retiredExecRows.Add(p.Key);` | [1898–1899](FastEval50K.cs#L1898) retains a validated historical fill seen at the reservation snapshot. |
| §2.5 B · 18 | `if (o != null && priorOrders.Contains(o.OrderId))` and `seedOrders.Add(o.OrderId);` | [4666–4667](FastEval50K.cs#L4666) retains a prior row seen during callback capture. |
| §2.6 A · 19 | `if (a.Filled == 1)` and `a.Name == entryName ? epx : exitValue;` | [4142–4144](FastEval50K.cs#L4142) stores the single fill price by retired order ID in the existing `done` loop. |
| §2.6 A · 20 | `basisById.TryGetValue(atCallback.Id, out var proven) &&` and `averageFillPrice == proven))` | [2356–2360](FastEval50K.cs#L2356) permits the independently proven callback argument for a zero object average and one fill. |
| §2.6 B · 21 | `private bool RetiredIntact()` | [405–419](FastEval50K.cs#L405) rechecks each original execution's ID, attachment, quantity and price with `IdleFill`. |
| §2.6 B · 22 | `if (!seed && !RetiredIntact())` | [423–424](FastEval50K.cs#L423) checks originals on subsequent idle audits. |
| §2.6 B · 23 | `if (!RetiredIntact())` | [1869–1870](FastEval50K.cs#L1869) repeats the check at authorization. Independent collection and commission comparisons remain. |
| §2.6 C · 24 | `public DateTime Time;` | [157](FastEval50K.cs#L157) adds the field to the private `ExecutionStamp`. |
| §2.6 C · 25 | `Time = ct,` | [2826](FastEval50K.cs#L2826) stores the original Chicago callback time. |
| §2.6 C · 26 | `same &= ToChicago(time) == prior.Time &&` | [2731–2734](FastEval50K.cs#L2731) adds time equality to the retired duplicate comparison. |
| §3.3 HIGH · 27 | `public double Worst;` and `public int Side;` | [1002–1003](FastEval50K.cs#L1002) adds the two fields to the private `FundedOrder`. |
| §3.3 HIGH · 28 | `if (item.Name == "Profit target")`, `pSide * (price - item.Worst) < 0)` | [2598–2605](FastEval50K.cs#L2598) records side and least favorable target price before incrementing the execution total. |
| §3.3 HIGH · 29 | `if (a.Quantity != o.Quantity \|\|` through `!Finite(a.AverageFillPrice)))` | [1451–1464](FastEval50K.cs#L1451) checks quantity, name, action, signal, instrument, supplied IDs and OCOs, and finite nonzero averages before the terminal guard. |
| §3.3 HIGH · 30 | `o.Side * (o.Worst - o.Limit) < 0)` | [1494–1496](FastEval50K.cs#L1494) checks even a late first positive limit against prior target execution evidence. |
| §3.3 HIGH · 31 | `RememberFundedConflicts();` | [1559](FastEval50K.cs#L1559) repeats inspection at the start of `TrySettleFundedDay`. All earlier terminal and settlement comparisons remain. |
| §4.3 · DataLoaded | `FastEval50K v40` | [1157–1159](FastEval50K.cs#L1157) changes the version in `Print`. |
| §4.3 · live | `FastEval50K v40` | [3529–3531](FastEval50K.cs#L3529) changes the version in `Note` immediately before startup. |

## Exact literal audit

The inherited scan in `source.py` counts 751 quoted occurrences in v39 and 758 in v40. That count includes the unchanged comment `"within 10% in both halves"` at v39 line 1447 and v40 line 1619. Roslyn's C# 7.3 syntax tree counts **750 and 757 string literal tokens** respectively. The two scans agree on every change. All 748 unaffected tokens match in order. See `Literals.cs`, `literals.sh` and `receipts/literals.log`. The table includes C# delimiters and the space before each identifier's closing quote.

| v40 line | v39 literal | Exact v40 literal | Use |
| --- | --- | --- | --- |
| 818 | added | `""` | Account execution signal |
| 956 | added | `""` | Order observation signal |
| 1157 | `"FastEval50K v39, module "` at 1006 | `"FastEval50K v40, module "` | DataLoaded |
| 2411 | added | `""` | Callback signal comparison |
| 2598 | added | `"Profit target"` | Funded name comparison |
| 2649 | added | `""` | Execution callback signal |
| 2725 left | added | `""` | Earlier OCO |
| 2725 right | added | `""` | Duplicate OCO |
| 3529 | `"FastEval50K v39, module "` at 3332 | `"FastEval50K v40, module "` | Live build identification |

The only changed rendered message at both sites is `FastEval50K v40, module <id>, Calculate=OnBarClose`. The seven added occurrences are comparison or normalization values. No new message, reason, logging path or timestamp was added. The extended reconciliation guard uses the unchanged Hold body, which can emit `HOLD: unexplained account history (no new entries until restart)` or `HOLD: unexplained cash difference, reconcile account history (no new entries until restart)`.

The harness checks the [December 15 log grammar](evidence_1215/log_grammar.py) byte for byte. It tests actual module identifiers against the event, malformed-line, trade, whitespace-insensitive prohibited-text and leading-connection checks. The scheduled and empty-schedule R104 controls also check the direct Print and the Note in the account log and Output.

## Scope and build

The namespace is `NinjaTrader.NinjaScript.Strategies.FastEval`. Class, `Name` and state directory remain `FastEval50K`. All 29 NinjaScript properties and format 9 are unchanged. The [first timer check](FastEval50K.cs#L5614), [empty-schedule-only deferral](FastEval50K.cs#L5719), [two-request ceiling](FastEval50K.cs#L5325), [exhaustion notice](FastEval50K.cs#L2483), evaluation engine and §3.4 funded MEDIUM behavior are unchanged. No changes implement §§2.7–2.9.

The [offline harness](v40_harness.zip) compiled the single strategy source with Roslyn C# 7.3 and warnings as errors against a separately built service substitute. Exit 0, no diagnostics. The [installed NinjaTrader 8.1.9.1 receipt](v39_compile_receipt.txt) applies to v39. Installed compilation and loaded-module verification of v40 remain separate. The [operator procedure](RECOVERY.md) covers the changed reconciliation, visibility and retirement decisions.
