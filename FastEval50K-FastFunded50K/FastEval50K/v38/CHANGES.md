# FastEval50K v38

[Strategy](FastEval50K.cs) · [R131](R131_thirty-fourth_review.md) · [Scenario results](SCENARIOS.md) · [Historical comparisons](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v38_harness.zip)

All 39 C# blocks in R131 §§2.1–2.6 and §3.3 HIGH fit v37 as written. The only placement choices were the locations of fields and helpers, indentation and blank lines. The surrounding braces, resets, calls, substitutions and removal below follow the review's prose. No identifier or expression needed an equivalent implementation. The harness's `source.py` reconstructs the entire file below the six-line header from the verified original, review blocks, prose edits and version substitutions, then compares the bytes.

| Source | SHA-256 |
| --- | --- |
| [v37 original](FastEval50K_v37_original.cs), verified against [v37 compiler input](v37_compile_SHA256SUMS) | `6f4700027bd0ca797aa4bd30de9cff7b52f13207210076855251670202249949` |
| [v38](FastEval50K.cs) | `550efd26a21d1160f7a15fa1a5748a07a33e3fdc1a25bf3746422d356be9feaf` |

## Applied review items

Numbers count the C# fences in reading order. The middle column quotes the relevant part of each snippet or the requested inline edit. Line links refer to v38.

| R131 item · block | Reviewed text | Placement and effect |
| --- | --- | --- |
| §2.1 · 1 | `private bool invalidHistory;` | [168](FastEval50K.cs#L168), [1568](FastEval50K.cs#L1568) · Keep an independent flag and reset it after clearing prior terms. |
| §2.1 · 2 | `if (old == null)`, `!priorOrders.Add(a.Id)` | [1573–1588](FastEval50K.cs#L1573) · Retain a dispute for null, nonterminal, blank-ID or duplicate orders. Add terms only once. |
| §2.1 · 3 | `string.IsNullOrWhiteSpace(e?.ExecutionId)`, `beforeEntry.Contains(e.ExecutionId)` | [1594–1609](FastEval50K.cs#L1594) · Wrap the execution loop, preserve the tuple and close both scopes. |
| §2.1 · 4 | `invalidHistory \|\| !PriorAllowed()` | [1644](FastEval50K.cs#L1644) · Refuse after the durable marker and before protective setup. |
| §2.1 · 5 | `var oldRows = new HashSet<string>();` | [4246](FastEval50K.cs#L4246) · Count historical IDs during callback capture. |
| §2.1 · 6 | `!oldRows.Add(o.OrderId)`, `drillPrices[""] = double.NaN;` | [4252–4263](FastEval50K.cs#L4252) · Check duplicates before filtering unchanged rows. Preserve the existing filter and addition. |
| §2.2 C · 7 | `private bool HistoryComplete()` | [182–200](FastEval50K.cs#L182) · Require prior execution IDs and orders represented by rows or frozen attachments. |
| §2.2 C · 8 | `priorOrders.UnionWith(seedOrders);` | [1557–1561](FastEval50K.cs#L1557) · Retain represented order identities after validation. |
| §2.2 C · 9 | `: !IdleOrder(new OrderObservation(o))` | [4207–4214](FastEval50K.cs#L4207) · Compare returning orders with the idle observation when no reservation row existed. |
| §2.2 C · 10 | `lastExecRows = ids;` | [599](FastEval50K.cs#L599) · Publish the completed enumeration inside the monitor. |
| §2.2 C · 11 | `if (pType == 4 && !priorIds.Add(o.OrderId) &&` | [4457–4459](FastEval50K.cs#L4457) · Count all current order IDs and retain the prior-ID duplicate veto. |
| §2.2 C · 12 | `lastOrderRows = priorIds;` | [4468](FastEval50K.cs#L4468) · Publish inside the order monitor after enumeration. |
| §2.2 C · 13 | `earlyFee \|\| !HistoryComplete()` | [1805–1806](FastEval50K.cs#L1805) · Check completeness before submission. |
| §2.2 C · 14 | `!HistoryComplete() \|\| drillTimeConflict` | [3691–3694](FastEval50K.cs#L3691) · Require completeness before commitment. An omission alone can recover while supervision continues. |
| §2.3 A · 15 | `private bool LinkAgrees(OrderObservation old,` | [222–250](FastEval50K.cs#L222) · Learn the first nonempty attachment OCO by ID and check for conflicting links or initial collisions. |
| §2.3 A · 16 | `LinkAgrees(e.Item3, link);` | [257](FastEval50K.cs#L257) · Apply the comparison to startup executions and preserve permitted detachment. |
| §2.3 B · 17 | `seedFill.Item4 != PriorFee(e)` | [299–302](FastEval50K.cs#L299) · Compare verified historical commissions during idle inspection. |
| §2.3 C · 18 | `!awaitingCash && !recoveryRequired)` | [5040–5050](FastEval50K.cs#L5040) · Check history and cash on the first rollover audit before reconciliation. |
| §2.4 · 19 | `private readonly HashSet<string> retiredExecRows =` | [216–217](FastEval50K.cs#L216) · Track observed retired execution rows. |
| §2.4 · 20 | `link != null && IdleOrder(link) && link.Name == f.Name &&` | [261](FastEval50K.cs#L261) · Require saved terminal terms on retired attachments. |
| §2.4 · 21 | `else if (seenExecutions.ContainsKey(id))` | [303–304](FastEval50K.cs#L303) · Remember validated execution rows that become visible later. |
| §2.4 · 22 | `if (!retiredExecRows.IsSubsetOf(ids))` | [311–312](FastEval50K.cs#L311) · Require continued idle representation. |
| §2.4 · 23 | `seedOrders.Add(a.Id);` | [335–336](FastEval50K.cs#L335) · Remember later validated order rows. |
| §2.4 · 24 | `if (!retiredExecRows.IsSubsetOf(beforeEntry))` | [1535–1536](FastEval50K.cs#L1535) · Recheck retired executions in the next snapshot. |
| §2.4 · 25 | `if (lastOrderRows.Contains(a.Id))`, `if (!beforeEntry.Contains(id))` | [3756–3767](FastEval50K.cs#L3756) · After a successful save, retain terminal observations and require the rows actually observed. |
| §2.4 · 26 | `quantity != atCallback.Quantity`, `stopPrice != atCallback.Stop`, `limitPrice != atCallback.Limit` | [1998–2000](FastEval50K.cs#L1998) · Compare retired callback arguments separately from the object. |
| §2.5 A · 27 | `try { return ReadExposure(true, true); }` | [2141–2145](FastEval50K.cs#L2141) · Inspect the idle position views and treat exceptions as disagreement. |
| §2.5 A · 28 | `!IdleViewsAgree()))` | [2161–2165](FastEval50K.cs#L2161) · Retain an idle ownership fault even for a flat callback. |
| §2.5 B · 29 | `pex \|\| exitQty > 0 \|\| protectiveFill;` | [170–173](FastEval50K.cs#L170), [1569](FastEval50K.cs#L1569) · Define ClosingDrill and reset the protective flag alongside invalidHistory. |
| §2.5 B · 30 | `a.Filled > 0 \|\| a.State == OrderState.Filled` | [408–410](FastEval50K.cs#L408) · Remember protective order observations. |
| §2.5 B · 31 | `if (pType == 4 && atCallback.Signal == entryName &&` | [1967–1971](FastEval50K.cs#L1967) · Capture fill evidence from callback arguments or the frozen object before sampling positions. |
| §2.5 B · 32 | `if (pType == 4 && signal == entryName && quantity > 0)` | [2280–2281](FastEval50K.cs#L2280) · Retain execution evidence before FreezeCloseFills. |
| §2.5 B · guards | `ClosingDrill`, `foreign` | [2175](FastEval50K.cs#L2175), [3989–3993](FastEval50K.cs#L3989) · Replace both old guards and test foreign exposure directly inside the closing guard. |
| §2.6 · 33 | `private bool authorizedOnly;`, `private int authorizedSide, authorizedStop, authorizedTarget;` | [76–77](FastEval50K.cs#L76) · Add the four requested configuration fields. |
| §2.6 · 34 | `authorizedOnly = DrillOnly;` through `authorizedCost = CostPerMicro;` | [1445–1451](FastEval50K.cs#L1445), [1622–1623](FastEval50K.cs#L1622) · Bind terms at configuration and remove v37 lines 1481–1486 that recaptured economics at reservation. |
| §2.6 · 35 | `authorizedOnly && DrillOnly && !Funded && MaxMicros == 1 &&` | [79–89](FastEval50K.cs#L79) · Extend SameDrillSetup through side, stop, target, schedule and hold. Keep all three economic comparisons. |
| §2.6 · 36 | `if ((authorizedOnly \|\| DrillOnly) && type != 4)` | [1327–1328](FastEval50K.cs#L1327) · Suppress ordinary decisions on a run configured for drills. |
| §2.6 · submission | `(authorizedOnly \|\| DrillOnly)`, `authorizedOnly \|\|` | [1616](FastEval50K.cs#L1616), [1823](FastEval50K.cs#L1823) · Preserve the same restriction at both ordinary submission checks. |
| §3.3 HIGH · 37 | `private void RememberFundedConflicts()` | [1167–1196](FastEval50K.cs#L1167) · Check every retained alias of terminal historical funded orders, including quantity, identity, state, fills and supplied averages. |
| §3.3 HIGH · 38 | `filled == 0 \|\| filled == quantity` | [1924–1926](FastEval50K.cs#L1924) · Retain contradictory PartFilled counts immediately after assigning Reported. |
| §3.3 HIGH · call | `RememberFundedConflicts()` | [1954](FastEval50K.cs#L1954) · Run after the terminal block inside the historical funded order branch. |
| §3.3 HIGH · 39 | `time < entryTime`, `pSide * (price - o.LimitPrice) < 0`, `RememberFundedConflicts();` | [2243–2251](FastEval50K.cs#L2243) · Retain reversed chronology, adverse through-limit targets and alias conflicts after the settlement check. |
| §4.3 · identifier | `FastEval50K v38` | [893](FastEval50K.cs#L893), [3147](FastEval50K.cs#L3147) · Change only the two build prefixes. |

## Exact literal audit

V37 contained 738 string literal occurrences. All 738 remain in order after the two prefix substitutions. Four additional occurrences bring the total to 742. Quotes below are the C# delimiters. The space before the closing quote in the first two rows is part of the value.

| Location | Previous literal | v38 literal | Use |
| --- | --- | --- | --- |
| 815 → 893 | `"FastEval50K v37, module "` | `"FastEval50K v38, module "` | DataLoaded Print |
| 2976 → 3147 | `"FastEval50K v37, module "` | `"FastEval50K v38, module "` | Live Note immediately before startup |
| 1184, left operand | added | `""` | Alias OCO fallback |
| 1184, right operand | added | `""` | Retained OCO fallback |
| 2245 | added | `"Profit target"` | Historical target name comparison |
| 4256 | added | `""` | Existing invalid-price key for a duplicate prior order |

The only changed rendered message is `FastEval50K v38, module <id>, Calculate=OnBarClose` in both locations. There is no new log text. The identifier and recorded fault forms passed the [evening grammar](evidence_1215/log_grammar.py). The live test log in `receipts/v38-idle.log` contains `FastEval50K v38, module 562a746e-5267-4a74-868e-02eeb65c52c8, Calculate=OnBarClose`. Module IDs vary by build. The pre-existing scheduled skip can still render a HOLD reason through its existing trading form.

## Boundaries and verification

The namespace remains `NinjaTrader.NinjaScript.Strategies.FastEval`, class and Name remain `FastEval50K`, and the folder, format 9 and all 29 public NinjaScript properties are unchanged. The [two-request limit](FastEval50K.cs#L4901), [exhaustion notice](FastEval50K.cs#L2126), first-timer check and [empty-schedule deferral](FastEval50K.cs#L5295) are unchanged. A scheduled start remains ineligible. No strategy changes were made for §§2.7–2.9 or the §3.4 MEDIUM synchronous funded refusal.

Roslyn C# 7.3 compiled the strategy alone against the offline service library with warnings treated as errors, exit 0. The [installed compile receipt](v37_compile_receipt.txt) covers v37 only. The archive includes the source reconstruction, standalone and callback build receipts, historical comparisons and both R131 callback runs. [RECOVERY.md](RECOVERY.md) reflects the changed timing of refusals, history requirements, closing evidence and configuration checks. Installed compilation, module verification and supervised qualification remain separate.
