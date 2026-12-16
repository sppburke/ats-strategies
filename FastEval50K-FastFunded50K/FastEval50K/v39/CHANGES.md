# FastEval50K v39

[Strategy](FastEval50K.cs) · [R133](R133_thirty-fifth_review.md) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Offline harness](v39_harness.zip)

All 30 C# blocks in R133 §§2.1–2.6 and §3.3 HIGH fit the v38 source as written. Only indentation, blank lines and placement of the new fields were chosen locally. The two set resets follow the inline instruction after v38 line 1567. No equivalent expressions or renamed identifiers were needed. The six-line header and the two requested version numbers complete the edit. The harness reconstructs every byte below the header from the original, the review and those inline instructions in `source.py`.

| Source | SHA-256 |
| --- | --- |
| [v38 original](FastEval50K_v38_original.cs), checked against [the compiler input hash](v38_compile_SHA256SUMS) | `550efd26a21d1160f7a15fa1a5748a07a33e3fdc1a25bf3746422d356be9feaf` |
| [v39](FastEval50K.cs) | `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a` |

## Applied review items

Block numbers follow the C# fences in reading order. Line numbers in the last column refer to v39.

| R133 item · block | Reviewer excerpt or instruction | Placement and effect |
| --- | --- | --- |
| §2.1 · 1 | `if (first && DrillOnly)`, `bad = idleDisputed` | [4051–4070](FastEval50K.cs#L4051) · Recheck inventory after reading cash. Check the dispute flag and any delivered event under the cash lock before saving. |
| §2.2 A · 2 | `foreach (var e in initialExec.Values)`, `initialOrders.Add(a.Id, a);` | [361–387](FastEval50K.cs#L361) · Check fill quantity and price, ID, same-ID agreement and cumulative fills. Record valid terminal attachments without order rows. |
| §2.2 A · 3 | `initialExec[id].Item3 == null` | [1700](FastEval50K.cs#L1700) · Require an established attachment for scheduled authorization. |
| §2.2 B · 4 | `foreach (var pair in learnedOco)` | [250–258](FastEval50K.cs#L250) · Enclose the existing search and check other learned groups first. |
| §2.2 B · 5 | `learnedOco.ContainsValue(a.Oco)`, `foreach (var saved in initialOrders.Values)` | [463–471](FastEval50K.cs#L463) · Preserve both collision checks when attachments are absent. |
| §2.3 · 6 | `(a.Oco ?? "") == (b.Oco ?? "")` | [397](FastEval50K.cs#L397) · Treat empty and null as the same unavailable group. |
| §2.3 · 7 | `private bool PriorLink(string id, OrderObservation frozen,`, `object.ReferenceEquals(order, priorExec[id].Item5.Order)` | [551–571](FastEval50K.cs#L551) · Check the frozen link first. For a return or first OCO, require the retained execution's link and agreement with the initial attachment. |
| §2.3 · 8 | `!PriorLink(pair.Key, frozen.Item3, priorOrder))` | [593](FastEval50K.cs#L593) · Compare the retained original. |
| §2.3 · 9 | `!PriorLink(id, b.Item3, o))` | [631](FastEval50K.cs#L631) · Compare the current collection row. The terminal representation in block 2 also applies. |
| §2.4 · 10 | `o.FromEntrySignal == entryName`, `protectiveFill = true;` | [612–614](FastEval50K.cs#L612) · Use a positive account execution as closing evidence before callback delivery. |
| §2.5 A · 11 | `private readonly HashSet<string> observedOrders =`, `private readonly HashSet<string> observedExec =` | [188–192](FastEval50K.cs#L188) · Place both sets beside the last snapshots. |
| §2.5 A · inline | “Clear both sets immediately after 1567.” | [1737–1738](FastEval50K.cs#L1737) · Call `observedOrders.Clear();` and `observedExec.Clear();` after `priorTerms.Clear();`. |
| §2.5 A · 12 | `if (seenExecutions.ContainsKey(id))`, `observedExec.Add(id);` | [705–707](FastEval50K.cs#L705) · Keep observed execution IDs with established callback evidence. |
| §2.5 A · 13 | `observedOrders.Add(o.OrderId);` | [4461–4462](FastEval50K.cs#L4461) · Record non-null rows before callback duplicate filtering. |
| §2.5 A · 14 | `observedOrders.UnionWith(priorIds);`, `seedOrders.Add(id);` | [4678–4685](FastEval50K.cs#L4678) · Accumulate drill order IDs and require representation of prior identities seen here. |
| §2.5 A · 15 | `if (observedOrders.Contains(a.Id))` | [3945](FastEval50K.cs#L3945) · Remember observed terminal orders after successful replacement. |
| §2.5 A · 16 | `foreach (string id in observedExec)` | [3950–3952](FastEval50K.cs#L3950) · Retain observed executions for later checks, preserving the pre-entry exclusion. |
| §2.5 B · 17 | `priorOrders.UnionWith(initialOrders.Keys);`, `seedOrders.UnionWith(priorTerms.Keys);` | [1728–1729](FastEval50K.cs#L1728) · Distinguish known identities from those requiring representation. |
| §2.5 B · 18 | `return seedOrders.IsSubsetOf(represented);` | [205](FastEval50K.cs#L205) · Check the required set in HistoryComplete. |
| §2.5 C · 19 | `seenExecutions.TryGetValue(id, out var past)`, `!drillRows.ContainsKey(id)` | [642–664](FastEval50K.cs#L642) · Validate newly visible retired fills, retain their prior identity and commission, and skip current-fill handling. |
| §2.6 A · 20 | `same &= execution.ExecutionId == executionId &&`, `IdleFill(executionId, execution.Quantity,` | [2533–2538](FastEval50K.cs#L2533) · Compare retired duplicate objects as well as callback metadata. |
| §2.6 B · 21 | `bool firstOco = false, bool verifiedAverage = false)` | [394](FastEval50K.cs#L394) · Preserve strict comparison by default. |
| §2.6 B · 22 | `(a.Average.Equals(b.Average) \|\| verifiedAverage) &&` | [402–403](FastEval50K.cs#L402) · Accept a separately verified average while retaining the state and term checks. |
| §2.6 B · 23 | `private bool RetiredLink(OrderObservation a,`, `SameExecutionOrder(row, a, false, true);` | [280–288](FastEval50K.cs#L280) · Verify the retired average and attachment against the single fill. |
| §2.6 B · 24 | `link != null && RetiredLink(link, f) && link.Name == f.Name &&` | [273](FastEval50K.cs#L273) · Use that check on retired fills. |
| §3.3 · 25 | `public OrderState? FirstTerminal;`, `public int FirstCount;`, `public double FirstAverage, Limit;` | [850–852](FastEval50K.cs#L850) · Store evidence in the private FundedOrder type. |
| §3.3 · 26 | `private void FundedLimit(FundedOrder o, double limit)` | [1280–1290](FastEval50K.cs#L1280) · Retain nonzero target limits and flag invalid or conflicting values. |
| §3.3 · 27 | `FundedLimit(o, a.LimitPrice);`, `if (!o.FirstTerminal.HasValue)` | [1296–1337](FastEval50K.cs#L1296) · Inspect type, limit, counts and first terminal observations before the existing terminal guard. Keep the original comparison afterward. |
| §3.3 · 28 | `FundedLimit(item, limitPrice);` | [2095](FastEval50K.cs#L2095) · Check the callback argument independently. |
| §3.3 · 29 | `RememberFundedConflicts();` | [2325](FastEval50K.cs#L2325) · Inspect aliases on historical funded position updates. |
| §3.3 · 30 | `pSide * (price - item.Limit) < 0)` | [2426–2428](FastEval50K.cs#L2426) · Check execution price against the retained positive limit. |
| §4.3 · identifiers | `FastEval50K v39` | [1006](FastEval50K.cs#L1006), [3332](FastEval50K.cs#L3332) · Change only the two version numbers. |

## Exact literal audit

All 742 v38 string occurrences remain in order after the two substitutions. Nine additional occurrences bring v39 to 751. The table includes C# delimiters and preserves the trailing space in each identifier prefix.

| v39 line | v38 literal | v39 literal | Purpose |
| --- | --- | --- | --- |
| 397 left | added | `""` | Missing first OCO |
| 397 right | added | `""` | Missing second OCO |
| 466 | added | `""` | Invalid-price key for learned OCO reuse |
| 470 | added | `""` | Invalid-price key for saved OCO reuse |
| 649 | added | `""` | Invalid-price key for disputed retired execution |
| 1006 | `"FastEval50K v38, module "` at 893 | `"FastEval50K v39, module "` | DataLoaded Print |
| 1282 | added | `"Profit target"` | Limit helper name comparison |
| 1300 | added | `"Profit target"` | Alias type and price comparison |
| 3332 | `"FastEval50K v38, module "` at 3147 | `"FastEval50K v39, module "` | Live Note immediately before startup |
| 4055 | added | `"unexplained account history"` | Existing Hold reason after the cash read |
| 4067 | added | `"unexplained cash difference, reconcile account history"` | Existing Hold reason for a disputed first cash observation |

The only changed rendered message is `FastEval50K v39, module <id>, Calculate=OnBarClose` at both sites. No new log wording or logging path was introduced. The extra Hold calls reuse these exact emitted forms.

```text
HOLD: unexplained account history (no new entries until restart)
HOLD: unexplained cash difference, reconcile account history (no new entries until restart)
```

The existing status display can repeat either reason after `status HOLD: `. The existing additional-fault forms are `additional safety fault: unexplained account history` and `additional safety fault: unexplained cash difference, reconcile account history`. The [December 15 grammar](evidence_1215/log_grammar.py) matched the harness copy byte for byte. Both R133 builds passed the checks on the identifier, both reasons and six captured lines each, including the corresponding status messages. See `receipts/v39-faults133.log` and `receipts/hooked-faults133.log`.

## Scope and build

The namespace remains `NinjaTrader.NinjaScript.Strategies.FastEval`. The class, Name and state folder remain `FastEval50K`. Format 9 and all 29 NinjaScript properties are unchanged. Scheduled starts remain ineligible for [deferral](FastEval50K.cs#L5514). The [two-request ceiling](FastEval50K.cs#L5120), [exhaustion notice](FastEval50K.cs#L2299), [evaluation routine](FastEval50K.cs#L2964) and synchronous funded refusal in §3.4 MEDIUM are unchanged. No additional mechanism from §§2.7–2.9 was implemented.

The standalone offline C# 7.3 build compiled the strategy as the sole source against a separate substitute library with warnings treated as errors, exit 0. The [installed 8.1.9.1 receipt](v38_compile_receipt.txt) covers v38 only. Installed compilation, loaded-module verification and operational qualification of v39 remain separate. [Recovery](RECOVERY.md) covers first-save refusal, returning and missing evidence, closing exposure and retired duplicates.
