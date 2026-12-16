# FastEval50K v41 changes

[Strategy](FastEval50K.cs) · [R137](R137_thirty-seventh_review.md) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v41_harness.zip)

The [v40 original](FastEval50K_v40_original.cs) matches the [compiler input checksum](v40_compile_SHA256SUMS). The harness reconstructs the entire v41 source below the six header lines from that input and the C# fences in R137. `source.py` checks the result byte for byte. The header summarizes this round. All strategy expressions fit as written.

| Source | SHA-256 |
| --- | --- |
| v40 | `bb0f4b29a28ec0f26af8c46032061cf31faab14a3b5e682f915898d79a358bf9` |
| v41 | `0cee994c9f458e2039ab58d3623876f91ad937e9eecec034aab1ec68478499e5` |

## R137 implementation

Numbers follow the 24 C# blocks in review order. The table quotes the distinguishing text and gives v41 locations. Indentation and blank lines follow the surrounding code. Block 17 is a retention instruction. Block 24 applies only to the harness.

| Item and block | Reviewer excerpt | Application |
| --- | --- | --- |
| §2.1 · 1 | `if (!Connected() \|\| !AccountFlat() \|\| !ExposureAgrees())` | [4402–4406](FastEval50K.cs#L4402) repeats the check after successful idle history and before the original cash-event comparison. |
| §2.2 · 2 | `string Group(OrderObservation a) =>`, `missing += a.Filled;`, `missing -= f.Item1;`, `if (missing > 0) return false;` | [566–589](FastEval50K.cs#L566) checks learned and stored groups after attachment-only orders are present. Keeps SeedTotals and the individual comparisons. |
| §2.3 A · 3 | `(a.Average == 0 \|\| ProvenAverage(a)) &&`, `!object.ReferenceEquals(a.Order, b.Order)` | [344–348](FastEval50K.cs#L344) compares independently proven averages and permits an unavailable value on another object. |
| §2.3 B · 4 | `if (retained == null)`, `HistoryMatch(frozen, a, true)`, `LinkAgrees(first.Item3, a);` | [764–777](FastEval50K.cs#L764) checks both retained and current attachments against established history. Null and direct matches precede this branch. |
| §2.4 · 5 | `private bool IdleHistory(bool seed, bool immediate = false)` | [444](FastEval50K.cs#L444) preserves blocking behavior for ordinary callers. |
| §2.4 · 6, executions | `execRows, immediate ? 0 : -1`, `System.Threading.Monitor.Exit(execRows);` | [452–489](FastEval50K.cs#L452) wraps the existing loop in the specified try/finally. Its body includes blocks 9 and 10. |
| §2.4 · 6, orders | `System.Threading.Monitor.TryEnter(` | [500–533](FastEval50K.cs#L500) uses the prescribed counterpart with Account.Orders, ordRows and Order o. The order enumeration body is unchanged. |
| §2.4 · 7 | `if (!IdleHistory(false, true))` | [2646–2660](FastEval50K.cs#L2646) follows the idle exposure check. The guarded position callback uses Hold on refusal or exception. |
| §2.5 A · 8 | `Tuple<int, double, OrderObservation, double, Execution>` | [222 and 224](FastEval50K.cs#L222) applies the same type to the field and dictionary constructor. |
| §2.5 A · 9 | `e.Quantity, e.Price, link, PriorFee(e), e));` | [474–475](FastEval50K.cs#L474) stores the original initial execution. |
| §2.5 A · 10 | `!object.ReferenceEquals(e, seedFill.Item5)`, `seedFill.Item4 != PriorFee(seedFill.Item5)` | [477–480](FastEval50K.cs#L477) checks a distinct original as well as the visible execution. The enclosing else-if supplies its closing parenthesis. |
| §2.5 B · 11 | `private bool RetiredIntact(bool priorFees = true)`, `foreach (var p in initialExec)` | [408–425](FastEval50K.cs#L408) checks each initial original, including ID, quantity, price, attachment and the specified active fee comparison. The original seenExecutions loop follows. |
| §2.5 B · 12 | `if (entryActive && drillRows.ContainsKey(p.Key))` | [429–430](FastEval50K.cs#L429) skips the current reservation in that loop. Retired originals retain their checks. |
| §2.5 C · 13 | `if (!RetiredIntact(priorFees))`, `invalidHistory = true;` | [787–791](FastEval50K.cs#L787) latches the existing history reason before priorTerms and continues active supervision. |
| §2.5 C · 14 | `(invalidHistory \|\| earlyFee \|\| !HistoryComplete())` | [2277–2279](FastEval50K.cs#L2277) extends the type-4 submission veto. |
| §2.5 C · 15 | `(invalidHistory \|\| !HistoryComplete() \|\|` | [4214–4217](FastEval50K.cs#L4214) extends CommitReady while preserving the remaining conditions. |
| §2.6 · 16 | `(a.Average == 0 \|\| a.Average == f.Price) &&`, `HistoryMatch(row, a);` | [395–396](FastEval50K.cs#L395) uses §2.3 A for independent retired representations. |
| §2.6 · 17 | `(row.Average == 0 \|\| row.Average == f.Price) &&` | [394](FastEval50K.cs#L394) retains the exact saved-row condition. |
| §3.3 A · 18 | `public string SeenOco, SeenId;`, `public int HighFill;` | [1075–1076](FastEval50K.cs#L1075) adds the three specified fields to the private FundedOrder type. |
| §3.3 A · 19 | `private void FundedFillView(FundedOrder o,`, `if (n != o.Quantity) return;` | [1518–1534](FastEval50K.cs#L1518) retains peak fills and checks supplied averages. Only full quantity establishes the completed average here. |
| §3.3 A · 20 | `FundedFillView(item, filled, averageFillPrice);` | [2398](FastEval50K.cs#L2398) follows FundedLimit on the callback. |
| §3.3 A · 21 | `FundedFillView(o, a.Filled, a.AverageFillPrice);`, `o.SeenId = a.OrderId;`, `o.SeenOco = a.Oco;`, `a.OrderType != OrderType.Limit` | [1544–1564](FastEval50K.cs#L1544) checks preterminal aliases, first nonempty identities and target type before the existing comparisons. |
| §3.3 B · 22 | `o.HighFill > o.Executed`, `o.SeenOco != o.Oco`, `o.SeenId != o.Id`, `o.Executed > 0 && o.Limit <= 0` | [1679–1684](FastEval50K.cs#L1679) extends settlement before the final alias checks. |
| §3.3 B · 23 | `if (price % TickSize != 0)` | [2746–2747](FastEval50K.cs#L2746) records a conflict before adding execution value. Worst-price and late-limit checks remain. |
| §3.3 harness · 24 | `target.OrderType = OrderType.Limit;`, `target.LimitPrice = px;` | Five target construction sites cover the eleven inherited clean controls. See below for the local variable and price expressions. |
| §4.3 · DataLoaded | `FastEval50K v41` | [1232–1234](FastEval50K.cs#L1232) changes only the version in Print. |
| §4.3 · live | `FastEval50K v41` | [3670–3672](FastEval50K.cs#L3670) changes only the version in Note. |

### Harness adaptations

The target must carry the executable limit before the first report or copy. The following are the only fixture changes for that requirement. Shared target constructors supply the same valid target when testing unrelated disputes. Callback sequences and assertions remain intact.

| Harness file and line | Block 24 placement | Clean groups |
| --- | --- | ---: |
| Funds.cs 419 | Set `o` only for the profit target, with `20000 + 261 * side`. | 2 |
| R90Funds.cs 129 | Name the inline target and use `20261`. | 1 |
| R126.cs 534 | Name the inline target and use `20000 + side*116`. | 2 |
| R128.cs 498 | Name the inline target and use `20000+side*116`. | 4 |
| R130.cs 529 | Move the existing px calculation ahead of the alias copy and apply both lines verbatim. | 2 |

The v33 compatibility run uses the same three corrected callback fixtures for the v41 candidate. The historical control still uses its own fixtures. R137 retains the original Market and zero-limit input as an explicit adverse control in each direction. Version selectors, reference paths and the ceiling test's source line range now address v40 and v41. The [archive](v41_harness.zip) includes R137.cs, matrix137.py, r137.sh, the inherited cases and fresh receipts.

## Exact literal audit

Roslyn C# 7.3 counted **757** string literal tokens in v40 and **763** in v41. The quoted-text scan counts 758 and 764 because it also includes the unchanged comment `"within 10% in both halves"`. All 755 unaffected tokens remain in order. The table includes delimiters and the trailing space in the two build prefixes. See `receipts/literals.log`.

| v41 line | v40 literal | Exact v41 literal | Use |
| --- | --- | --- | --- |
| 790 | added | `"unexplained account history"` | Active original check, LatchFromWorker |
| 1232 | `"FastEval50K v40, module "` at 1157 | `"FastEval50K v41, module "` | DataLoaded |
| 1562 | added | `"Profit target"` | Alias type comparison |
| 1683 | added | `"Profit target"` | Executed target limit comparison |
| 2654 | added | `"unexplained account history"` | Idle inspection refusal |
| 2658 | added | `"unexplained account history"` | Idle inspection exception |
| 3670 | `"FastEval50K v40, module "` at 3529 | `"FastEval50K v41, module "` | Live identification |
| 4404 | added | `"cannot reconcile until connected and flat"` | Reconciliation refusal |

The only changed rendered text is `FastEval50K v41, module <id>, Calculate=OnBarClose` at both sites. The comparison literals produce no message. Both reasons already existed. The unchanged Hold and LatchFromWorker paths can render the following exact forms.

```text
HOLD: cannot reconcile until connected and flat (no new entries until restart)
HOLD: unexplained account history (no new entries until restart)
additional safety fault: cannot reconcile until connected and flat
additional safety fault: unexplained account history
```

The [December 15 grammar](evidence_1215/log_grammar.py) is byte-identical to the harness copy. The audit checks the identifiers, added literal values and existing fault forms for prohibited text after case and whitespace normalization, a leading connection label, event candidates, trade forms, malformed lines and a second timestamp. Only the existing HOLD prefix is exempt. There is no new logging path.

## Scope and compilation

The namespace remains `NinjaTrader.NinjaScript.Strategies.FastEval`. Class, Name and state directory remain `FastEval50K`. All 29 NinjaScript properties and format 9 are unchanged. The [two-request limit](FastEval50K.cs#L5472), [exhaustion notice](FastEval50K.cs#L2605), [first timer check](FastEval50K.cs#L5762), [empty-schedule deferral](FastEval50K.cs#L5866), [evaluation accounting](FastEval50K.cs#L3302) and inherited funded §3.4 refusal remain unchanged. Scheduled starts receive no exemption. No additional changes implement §§2.7–2.9.

The offline Roslyn build compiled FastEval50K.cs as the sole strategy source against separately built NinjaTrader substitutes with C# 7.3 and warnings as errors. Exit 0 with no diagnostics. The [installed 8.1.9.1 receipt](v40_compile_receipt.txt) covers v40. Installed v41 compilation and loaded-module verification remain separate.
