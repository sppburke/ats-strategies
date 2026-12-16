# FastEval50K v38 — thirty-fifth live-mode review

**Prefer v38 to v37 for the next installation. Approve v38 for the evaluation regressions and conditional supervised flat-account tests. Withhold approval for the first one-micro calibration and ordinary supervised one-micro observations.**

All requested R131 changes were applied correctly. The historical comparisons pass. I found additional live defects, including circumstances in which unchanged historical evidence returning to the account collection prevents the timed exit of an otherwise correctly protected micro.

I worked read-only, offline and without other agents. The additional compilation, callback tests, experimental corrections and historical replays used anonymous memory. No workspace files were changed.

## 1. Verification of the delivered corrections

### 1.1 Source and compilation

| Check | Result |
|---|---|
| Supplied v37 source SHA256 | Matches the original identified in `CHANGES.md` |
| Supplied v38 source SHA256 | **Matches `compile_SHA256SUMS`** |
| `v37_to_v38.diff` | Matches the independently generated source diff, excluding file headers |
| R131 reconstruction | All 39 C# blocks and associated inline changes reproduce the delivered source below its header byte-for-byte |
| Public NinjaScript properties | All 29 preserved |
| Namespace, class, strategy name, state folder | Unchanged from v37 |
| State format | 9, unchanged |
| FPX ceiling and exhaustion notice | Unchanged |
| Startup connection handling | Unchanged |

The independently calculated SHA256 of `FastEval50K_v38.cs` is

```text
550efd26a21d1160f7a15fa1a5748a07a33e3fdc1a25bf3746422d356be9feaf
```

The supplied NinjaTrader 8.1.9.1 compilation receipt reports one file, zero errors, zero warnings and exit 0.

Its SHA256 line identifies the installed DLL.

```text
991E5B78B37A536DED95E1FD353A8AF8EF6B357C071C4B9DAAB7C8099B01FDF3
```

The source checksum and DLL checksum serve different purposes. I verified the source checksum independently. The DLL itself is unavailable here for independent hashing or module inspection.

### 1.2 Correction-by-correction disposition

Line numbers throughout this review refer to `FastEval50K_v38.cs`.

| R131 correction | V38 lines | Disposition |
|---|---|---|
| §2.1 Preserve null, unidentified, nonterminal and duplicate reservation evidence | 168, 1564–1610, 1644–1648 | **Applied correctly** |
| §2.1 Count historical duplicates before callback filtering | 4243–4266 | **Applied correctly** |
| §2.2 Record historical execution and order inventory | 182–200, 599, 4454–4469 | **Applied correctly** |
| §2.2 Preserve represented identities and recognize unchanged returning orders | 1557–1561, 4207–4214 | **Applied correctly** |
| §2.2 Require history completeness at authorization and commitment | 1805–1806, 3691–3694 | **Applied correctly** |
| §2.3 A Learn historical attachment OCO and compare subsequent values | 222–257 | **Applied correctly** |
| §2.3 B Compare verified initial commissions during idle audits | 299–302 | **Applied correctly** |
| §2.3 C Audit inventory on the first rollover bar | 5040–5050 | **Applied correctly** |
| §2.4 Preserve retired execution and order membership | 216–217, 303–312, 335–336, 1535–1536, 3756–3767 | **Applied correctly** |
| §2.4 Compare retired execution attachments with saved terminal terms | 259–265 | **Applied correctly** |
| §2.4 Compare retired callback quantity and protective prices | 1996–2005 | **Applied correctly** |
| §2.5 A Inspect idle exposure views during position callbacks | 2141–2165 | **Applied correctly** |
| §2.5 B Retain identifiable protective closing evidence and opposite exposure | 170–173, 408–410, 1569, 1967–1971, 2175–2180, 2280–2281, 3989–3996 | **Applied correctly** |
| §2.6 Bind drill configuration and economics at configuration time | 76–89, 1443–1453, 1622–1623 | **Applied correctly** |
| §2.6 Preserve drill-only suppression and final authorization | 1327–1328, 1616, 1813–1827 | **Applied correctly** |
| §3.3 HIGH Retain funded terminal alias contradictions | 1167–1196, 1954 | **Applied correctly** |
| §3.3 HIGH Reject impossible historical PartFilled counts | 1924–1926 | **Applied correctly** |
| §3.3 HIGH Check historical exit chronology and adverse target prices | 2243–2251 | **Applied correctly** |
| §4.3 Change both identifying messages to v38 | 893–895, 3147–3149 | **Applied correctly** |

**No requested correction was partly applied or omitted.** The remaining findings concern cases that my R131 corrections did not completely cover.

### 1.3 Log compatibility

The literal audit passes.

- V37 contains 738 string literal occurrences.
- V38 contains 742.
- All 738 original occurrences remain in order after the two authorized version substitutions.

The complete difference is as follows.

| V38 line | Literal | Use |
|---|---|---|
| 893 | `"FastEval50K v38, module "` | Updated DataLoaded identifier |
| 1184 | `""` twice | Historical OCO normalization |
| 2245 | `"Profit target"` | Historical name comparison |
| 3147 | `"FastEval50K v38, module "` | Updated live identifier |
| 4256 | `""` | Invalid-price dictionary key |

**No existing log message changed except the requested version number. There is no additional emitted log text.**

The two identifiers render as

```text
FastEval50K v38, module <GUID>, Calculate=OnBarClose
```

I checked the supplied `evidence_1215/log_grammar.py` directly. Its archived counterpart is identical.

| Archived diagnostic sample | Lines | Malformed | Classified as trading |
|---|---:|---:|---:|
| Connection diagnostics | 93 | 0 | 0 |
| V38 idle diagnostics | 4 | 0 | 0 |
| V38 R128 faults | 8 | 0 | 0 |
| V38 R130 faults | 17 | 0 | 0 |

The changed identifier contains no event keyword, trade form or embedded timestamp, and does not begin with `connection`.

The existing connection diagnostics and HOLD paths retain their previous forms.

### 1.4 Independent offline qualification

I used the locally installed Roslyn compiler with C# 7.3, warnings treated as errors, the supplied platform substitutes and memory-backed file operations.

| Exercise | Delivered v38 result |
|---|---:|
| Ordinary callback suite | 10,741 groups / 93,277 assertions |
| Instrumented callback suite | 10,779 / 93,444 |
| Callback permutations | 360 per build |
| Startup | 72 / 566 |
| R122 | 472 / 4,648 |
| R124 | 762 / 7,164 |
| R126 | 702 / 5,743 |
| R128 | 922 / 7,773 |
| R130 | 1,143 / 7,670 |
| R131 | **886 / 6,494** |
| Seven supplemental suites | 159 / 1,554 |
| Historical delivery controls | 4 / 16 |

Both complete callback logs matched the archived results byte-for-byte. The R131 ordinary and instrumented runs also matched their receipts.

The R131 negative control on v37 reproduced 612 adverse results and 274 shared passes.

The overnight 3 + 4 + 2 sequence remains covered by 32 groups and 312 assertions per callback build.

These results establish behavior under the offline service model. They cannot establish the actual installed Simulation callback sequence, Windows file-sharing behavior or loaded strategy module.

## 2. Remaining live defects

The following findings use at most one reserved micro and one protective pair. None of the reproductions requires collection-monitor contention.

I distinguish normal asynchronous visibility from inconsistent evidence. The latter tests establish the strategy's response if a contradiction occurs. They do not establish its frequency on the installed connection.

### 2.1 MEDIUM — The first reconciliation can certify a disputed initial observation

**Lines 3160–3178, 3514–3526 and 3835–3901.**

V38 correctly checks rollover inventory. The first reconciliation of a fresh state folder follows a different path.

`StartLive()` seeds history, subscribes to cash updates and invokes `Reconcile()`. The initial reconciliation skips `IdleCashMatches()` while `lastEodDate` is `DateTime.MinValue`. It also performs no second inventory comparison after its cash read.

I introduced a discrepancy during that read.

| Scenario | V38 initial state saved | V38 subsequent result |
|---|---:|---|
| Historical manual cancellation disappears, then returns before the first watchdog audit | 16/16 | All eight scheduled variants entered |
| Contrary cash event followed by the correct event, cache unchanged | 16/16 | First subsequent audit established HOLD |
| Clean initial reconciliation | 16/16 | Correct |

The disputed cases produced the initial successful session message.

The missing cancellation requires only collection timing. The cash case requires a contrary event, which could reflect delayed delivery or unexplained activity.

This is particularly relevant to the first installation under the new strategy name and folder.

**Correction.** Immediately after the declaration of `first` at 3864, repeat the inventory comparison and check any already-delivered cash dispute.

```csharp
if (first && DrillOnly)
{
    if (!IdleHistory(false))
    {
        Hold("unexplained account history");
        return false;
    }

    bool bad;
    lock (cashLock)
        bad = idleDisputed || (cashSequence != 0 &&
            (!ValidCash(eventCash) ||
             Math.Abs(eventCash - cash) > 0.005));

    if (bad)
    {
        Hold("unexplained cash difference, reconcile account history");
        return false;
    }
}
```

The experimental correction refused the initial save in all 32 disputed cases and preserved all 16 clean initializations.

A refusal on a fresh folder can leave evidence of prior use without a saved state record. The existing stopped-reconciliation procedure applies.

### 2.2 HIGH — Initial orders and their attached executions can establish incompatible histories

**Lines 225–257, 277–339 and 1527–1561.**

The initial inventory independently records the attached order of each execution and the account's terminal order rows.

Subsequent comparisons can establish that each observation remains unchanged while overlooking that they disagreed from the beginning.

I kept the historical nine-order, five-execution inventory and supplied an independent attached order for one original execution.

| Initial contradiction | V38 submissions |
|---|---:|
| Execution attachment reports quantity 10, historical order reports 9 | 16/16 |
| Execution attachment reports Cancelled 0 against an actual historical fill | 16/16 |
| Historical market-entry attachment already shares an unrelated protective OCO | 16/16 |

A further case concerns delayed OCO enrichment.

I assigned the same new nonempty OCO to two distinct initially empty historical market-order attachments. The original order rows had empty OCOs.

**All 16 variants entered.**

`LinkAgrees()` checks `initialOrders` for collisions. It does not compare the other OCO values already learned solely from execution attachments.

I also demonstrated that a learned historical OCO could disappear from the attachments before reservation and subsequently be reused by the new protective pair. All 16 variants dispatched an FPX. All eight verified variants retired.

These contradictory identities require inconsistent or materially amended provider evidence. First availability of an OCO alone can be ordinary enrichment.

#### Correction A — Compare the initial inventories

Before the return at 339, add

```csharp
if (seed)
    foreach (var e in initialExec.Values)
    {
        var a = e.Item3;

        if (e.Item1 <= 0 || !Finite(e.Item2) || e.Item2 <= 0)
            return false;

        if (a == null) continue;

        if (string.IsNullOrWhiteSpace(a.Id))
            return false;

        if (initialOrders.TryGetValue(a.Id, out var row))
        {
            if (!LinkAgrees(row, a) || a.Filled < e.Item1)
                return false;
        }
        else if (Terminal(a.State))
        {
            if (a.Filled < e.Item1 || a.Filled > a.Quantity)
                return false;

            initialOrders.Add(a.Id, a);
            seedOrders.Add(a.Id);
        }
    }
```

This also establishes comparable terms for a terminal historical order initially represented solely by a valid attachment.

For scheduled authorization, change 1532 to

```csharp
if (!priorExec.ContainsKey(id) || initialExec[id].Item3 == null)
```

This last condition is a deliberate conservative qualification choice. A historical execution that has never supplied an order attachment lacks a previously established order identity against which a later attachment can be compared.

A previously established attachment may still be temporarily absent under the R130 rules.

#### Correction B — Preserve learned OCO uniqueness

Enclose the existing collision search at 244–246 in the following block.

```csharp
{
    foreach (var pair in learnedOco)
        if (pair.Key != link.Id && pair.Value == link.Oco)
            return false;

    foreach (var other in initialOrders.Values)
        if (other.Id != link.Id && other.Oco == link.Oco)
            return false;
}
```

In `DrillOrder()`, before 412, check the retained identities even when an attachment is currently absent.

```csharp
if (!string.IsNullOrEmpty(a.Oco))
{
    if (learnedOco.ContainsValue(a.Oco))
        drillPrices[""] = double.NaN;

    foreach (var saved in initialOrders.Values)
        if (saved.Oco == a.Oco)
            drillPrices[""] = double.NaN;
}
```

The experimental version withheld all demonstrated incompatible initial submissions and prevented the learned-group collision from authorizing the timed exit.

Independent verification of the complete historical inventory remains necessary. These checks cannot establish the presence of an entire trade absent from both supplied collections.

### 2.3 HIGH — An unchanged historical attachment returning during the trade can disable the timed exit

**Lines 225–257, 342–354, 501–557, 1527–1561 and 4207–4214.**

This is the principal remaining ordinary collection-visibility defect for the first calibration.

R131 §2.2 correctly addressed a disappearing historical order that remains represented by its execution attachments. The reciprocal case remains.

An attachment can be present and correct at startup, absent at reservation while the associated historical order remains independently represented, and then return unchanged while the micro is open.

The frozen comparison at 510–513 treats its return as a permanent execution discrepancy.

I also tested the initial order row being absent from startup while its valid terminal attachments remained available.

| Observation during an otherwise protected micro | V38 timed FPXs | Experimental correction |
|---|---:|---:|
| Clean control | 16/16 | 16/16 |
| R131 unchanged historical order return | 16/16 | 16/16 |
| Previously established attachment returns on its original execution | **0/16** | 16/16 |
| Terminal order absent at startup returns unchanged | **0/16** | 16/16 |
| Empty historical OCO becomes null | **0/16** | 16/16 |
| First nonempty historical attachment OCO becomes available | **0/16** | 16/16 |
| Previously attached original execution loses its attachment during the trade | 0/16 | 0/16 |

The first four returning-evidence cases need no contradictory quantity, price, action or terminal state.

The unchanged attachment return and empty/null OCO equivalence are especially important. They can leave the original micro open beyond the authorized ten-minute interval despite an otherwise healthy protective pair.

**Correction.** Normalize empty and null OCO in `SameExecutionOrder()` at 347.

```csharp
((a.Oco ?? "") == (b.Oco ?? "") ||
```

Add before 490

```csharp
private bool PriorLink(string id, OrderObservation frozen,
    Order order)
{
    if (order == null)
        return frozen == null;

    var a = new OrderObservation(order);

    if (frozen != null && SameExecutionOrder(frozen, a))
        return true;

    if (!object.ReferenceEquals(order, priorExec[id].Item5.Order))
        return false;

    if (!initialExec.TryGetValue(id, out var first) ||
        first.Item3 == null)
        return false;

    return (frozen == null || string.IsNullOrEmpty(frozen.Oco)) &&
        LinkAgrees(first.Item3, a);
}
```

Replace 510–513 with

```csharp
!PriorLink(pair.Key, frozen.Item3, priorOrder))
```

Replace 546–549 with

```csharp
!PriorLink(id, b.Item3, o))
```

Apply the initial terminal-order representation from §2.2 A as well.

**An important qualification emerged during testing.** My first experimental version allowed the returning attachment on an independent replacement execution even while the retained original remained detached. That failed the earlier R111 `added` supplemental control in both directions.

The reference check in the version above preserves that earlier veto. Both R111 adverse controls then passed alongside the new genuine-return controls.

I would retain the existing conservative response to loss of a previously attached original while the micro is active. R124 explicitly tests that adverse observation. Disappearance of a complete order link during the reservation remains a reason for independent intervention.

### 2.4 HIGH — A protective execution visible in the account collection can precede the new closing guard

**Lines 170–173, 521–599, 2167–2193 and 3989–4012.**

R131 §2.5 correctly sets `protectiveFill` from protective order observations and strategy execution callbacks.

An additional ordinary delivery order is possible.

1. The protective execution becomes visible in `Account.Executions`.
2. The order handles and account order row still show Working.
3. A position callback reports opposite exposure.
4. The protective order report and genuine strategy execution arrive.
5. The position views become flat.

`CheckDrillExecutions()` can retain the newly visible protective execution without setting `protectiveFill`.

The opposite position then establishes `closeHint`, while the stronger `ClosingDrill` ownership check remains inactive.

| Evidence preceding the opposite position | V38 immediate ownership loss | V38 verified retirements |
|---|---:|---:|
| Protective account order row already Filled | 16/16 | 0/8 |
| Protective execution row visible first | **0/16** | **8/8** |

The account-execution-first sequence can occur through ordinary asynchronous visibility. A genuine opposite position on a dedicated one-micro account additionally requires another fill or erroneous position evidence.

The calibration variants retained their markers through unverified economics. They still missed the immediate ownership fault.

**Correction.** After obtaining `o` at 530, add

```csharp
if (o != null && o.FromEntrySignal == entryName &&
    e.Quantity > 0)
    protectiveFill = true;
```

The experimental correction established ownership loss in all 16 execution-first cases and withheld all eight disputed verified commitments.

It preserved the inherited opposite-view controls that precede any identifiable closing evidence.

### 2.5 HIGH — Retirement remembers the last collection snapshots and can misclassify newly visible retired rows

**Lines 182–200, 493–599, 1527–1561, 1699–1705, 3756–3767, 4207–4266 and 4444–4470.**

This finding has two distinct consequences for repeated one-micro observations.

#### A. Previously visible inventory can disappear before retirement

R131 §2.4 records `lastOrderRows` and `lastExecRows` after successful commitment.

Those sets contain the last enumeration. They do not establish which rows were visible earlier during the reservation.

I removed previously observed evidence before the final confirmation, then delivered another scheduled primary bar.

| Missing evidence | V38 first reservation retired | V38 second entries |
|---|---:|---:|
| Previously visible zero-fill entry | 16/16 | **16/16** |
| Previously visible verified entry execution | 8/8 | **8/8** |
| Previously visible cancelled stop | 8/8 | **8/8** |

These cases require only changes in collection visibility.

The zero-fill case can arise during calibration qualification even before any successful calibration trade.

#### B. A callback-only retirement can later disable another micro's exit

I first completed a reservation whose relevant account row had never been visible. Its managed callback and other evidence satisfied the existing callback-only controls.

I then allowed that unchanged historical row to become visible during the next reservation.

| Newly visible evidence | V38 result |
|---|---|
| Unchanged retired Cancelled 0 entry order appears while second micro is open | 0/16 timed FPXs, ownership lost |
| Same order appears during second protective setup | 0/16 second submissions |
| Unchanged retired execution appears while second micro is open | 0/8 timed FPXs, dictionary exception |
| Same execution appears during second protective setup | 0/8 second submissions, dictionary exception |
| Clean second reservation | 16/16 timed FPXs |
| Changed retired entry order | 0/16 timed FPXs, appropriate veto |

The exception has a specific source.

`seenExecutions` survives retirement. `drillRows` is cleared at 1701. `KeepExecutionOrder()` returns immediately for a previously seen execution ID. The later comparison at 634 indexes `drillRows[p.Key]`, which has no entry for that old ID.

The account can consequently remain exposed while successive watchdog audits encounter the same missing dictionary key.

This requires no inconsistent provider evidence.

#### Correction A — Remember observed inventory across the reservation

Add

```csharp
private readonly HashSet<string> observedOrders =
    new HashSet<string>();

private readonly HashSet<string> observedExec =
    new HashSet<string>();
```

Clear both sets immediately after 1567.

Before 599, add

```csharp
foreach (string id in ids)
    if (seenExecutions.ContainsKey(id))
        observedExec.Add(id);
```

This restricts the retained requirement to executions observed with established callback evidence.

At 4254, before the duplicate check, add

```csharp
if (o != null)
    observedOrders.Add(o.OrderId);
```

Before 4468, add

```csharp
if (pType == 4)
{
    observedOrders.UnionWith(priorIds);

    foreach (string id in priorIds)
        if (priorOrders.Contains(id))
            seedOrders.Add(id);
}
```

At 3760 use

```csharp
if (observedOrders.Contains(a.Id))
```

At 3765 use

```csharp
foreach (string id in observedExec)
```

Keep the existing `!beforeEntry.Contains(id)` condition.

This preserves the requirement for subsequent authorization after successful retirement.

I tested a stronger alternative that required all previously visible zero-fill rows to remain present during commitment itself. It broke 72 inherited cases, including clean zero-fill cancellation controls from R103–R106.

I recommend the narrower correction above. It preserves the established callback-only settlement behavior and prevents a further reservation against the missing inventory.

#### Correction B — Distinguish known retired identities from required visible identities

At 1560 replace the union with

```csharp
priorOrders.UnionWith(initialOrders.Keys);
seedOrders.UnionWith(priorTerms.Keys);
```

At 199 return

```csharp
return seedOrders.IsSubsetOf(represented);
```

`priorOrders` now includes known callback-only terminal identities. `seedOrders` remains the set requiring representation.

This allows `NewDrillRow()` to use its existing `IdleOrder()` fallback when an unchanged retired order becomes visible later.

#### Correction C — Process a late retired execution as historical evidence

Before 560, add

```csharp
if (seenExecutions.TryGetValue(id, out var past) &&
    !drillRows.ContainsKey(id))
{
    var link = o == null ? null : new OrderObservation(o);

    if (!ids.Add(id) ||
        !IdleFill(id, e.Quantity, e.Price, link))
        drillPrices[""] = double.NaN;
    else
    {
        retiredExecRows.Add(id);
        beforeEntry.Add(id);

        priorExec.Add(id, Tuple.Create(
            e.Quantity, e.Price, link,
            past.Commission, e));

        if (priorFees && PriorFee(e) != past.Commission)
            earlyFee = true;
    }

    continue;
}
```

The experimental corrections produced the following results.

- All 32 missing-inventory cases withheld their second entries.
- All 16 unchanged late order returns permitted the second micro's timed exit.
- All eight unchanged late execution returns permitted the timed exit without an exception.
- All 24 late setup variants permitted the correctly authorized second entry.
- Every changed-order and changed-execution control retained its veto.

A changed retired commission still establishes a fee fault. Existing exposure continues to receive supervision.

### 2.6 HIGH consequence — Retired duplicate executions bypass material object checks

**Lines 252–271, 2284–2293 and 2337–2359.**

The duplicate execution comparison is comprehensive for an active drill whose execution ID remains in `drillRows`.

After retirement, the existing duplicate path compares callback metadata but can omit the material terms of the supplied execution and its attached order.

I replayed a retired execution with unchanged callback arguments and changed individual object fields.

| Duplicate retired evidence | V38 second entries | Experimental correction |
|---|---:|---:|
| Execution object price changed by one tick | 8/8 | 0/8 |
| Execution object quantity changed to two | 8/8 | 0/8 |
| Attached order quantity changed to two | 8/8 | 0/8 |
| Entirely matching duplicate | 8/8 | 8/8 |

The adverse cases require contradictory provider evidence.

There is a reciprocal ordinary visibility problem. A retired managed order may have supplied zero as its unavailable average, while its execution attachment subsequently supplies the correct single-execution price.

All eight verified variants retired but then rejected their next reservation despite the newly supplied average agreeing with the sole execution.

**Correction A.** Before the existing final duplicate comparison at 2355, add

```csharp
if (authorizedOnly &&
    (retired.Contains(prior.Name) ||
     retired.Contains(prior.Signal)))
    same &= execution.ExecutionId == executionId &&
        IdleFill(executionId, execution.Quantity,
            execution.Price, new OrderObservation(o));
```

**Correction B.** Permit only independently verified enrichment of a previously unavailable retired average.

Extend the signature at 344.

```csharp
bool firstOco = false, bool verifiedAverage = false)
```

At 352 use

```csharp
a.State == b.State &&
(a.Average.Equals(b.Average) || verifiedAverage) &&
```

Add before 268

```csharp
private bool RetiredLink(OrderObservation a,
    ExecutionStamp f)
{
    return !string.IsNullOrWhiteSpace(a.Id) &&
        initialOrders.TryGetValue(a.Id, out var row) &&
        (row.Average == 0 || row.Average == f.Price) &&
        (a.Average == row.Average || a.Average == f.Price) &&
        SameExecutionOrder(row, a, false, true);
}
```

At 261 use

```csharp
link != null && RetiredLink(link, f) && link.Name == f.Name &&
```

The correction preserved the earlier adverse average and terminal-term tests. All eight newly supplied correct-average controls permitted their next reservation.

### 2.7 Remaining timing and economics limitations

The inherited R128 service-interval and final-fee controls remain reproducible.

| Operation | Service changes before notification | Loss callback delivered |
|---|---|---|
| Entry | Submission possible | Withheld |
| Entry cancellation | Request possible | Withheld |
| Timed FPX | Request possible | Withheld |
| Verified retirement | Commitment possible | Withheld |

A commission amendment during the final cached balance getter can still escape the preceding commission inspection.

Service notification timing can be ordinary. A commission amendment requires changing provider evidence.

The incorrect verified-zero controls also continue to demonstrate premature retirement against intermediate gross cash.

The December 15 receipt establishes $16.92 in aggregate charges across nine micros despite zero recorded execution commissions. It cannot independently establish the posting behavior of one micro.

I recommend retaining the existing service-loss latch, protective quote checks, FPX limit and continuous-supervision requirement. Another unconditional service getter would relocate the remaining sampling interval.

I would also preserve the conservative stop-touch behavior. A quote reaching the stop can prevent a timed FPX even if the quote subsequently recedes. Independent confirmation of the protective disposition remains necessary.

### 2.8 Experimental qualification of the corrections

I compiled the cumulative live corrections above together with the funded correction in §3.3, using C# 7.3 in memory.

The corrected experimental version passed:

- Both complete callback suites, including all 360 permutations per build.
- R122, R124, R126, R128, R130 and R131 in both callback builds.
- All 72 startup groups and 566 assertions.
- All seven supplemental suites.
- The historical delivery controls.
- The inherited funded and intermediate-cash limitation controls.
- All five evaluation comparisons and all six funded v10 file comparisons.

The corrected version retained the existing R96 and R97 delayed-execution qualification, the R103–R106 zero-fill releases and the R111 independent replacement-attachment veto.

No inherited assertion changes were needed for the final experimental version.

These proposed corrections have not been compiled against the installed NinjaTrader assemblies.

### 2.9 Later qualification

Keep these cases separate from the present single-micro decision.

| Later case | Remaining concern |
|---|---|
| Multiple separate entry fills | Cumulative evidence, weighted lots and cancellation authority |
| Multiple protective pairs | Independent identities and surviving OCO coverage |
| Partial FPX across different execution prices | Attribution of the remaining protection |
| Account collection contention | Missing evidence during nonblocking capture |
| Worker lock contention | Mutable platform evidence during final checks |
| Concurrent callback delivery | Changes during authorization and dispatch |
| Reconnection | Incomplete execution and order replay |
| Competing actual closing executions | Interaction between protective orders, FPX and platform liquidation |

The overnight regression remains useful evidence for its original 3 + 4 + 2 failure sequence. It does not establish unrestricted multi-fill qualification.

## 3. `BacktestChain=true`

### 3.1 Evaluation regression

**I found no v38 change capable of altering the prescribed historical evaluation results.**

I regenerated the replay input from the local MNQ archive and independently replayed both v37 and v38.

| Configuration | V38 versus v37 | Experimental corrections |
|---|---|---|
| Baseline | Identical | Identical |
| Documented extreme | Identical | Identical |
| Archived queue | Identical | Identical |
| Maximum cash-only | Identical | Identical |
| Installation queue, both fee settings 1,000,000 | Identical | Identical |

Every configuration produced

| Measure | Result |
|---|---:|
| Primary bars | 2,670,437 |
| Trading dates | 1,965 |
| Trades | **3,853** |
| Trade fields | 53,942 |
| Evaluation accounts | 2,368 |
| Passes | 958 |
| Session-end cancellations | 10 |
| Changed trade fields | **0** |

The common LF-normalized SHA256 remains

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

All five files also matched the installed-v3 reference after line-ending normalization.

The new DataLoaded identifier is reachable. The live inventory, retirement, exposure and authorization changes do not participate in historical evaluation accounting.

The inherited exactly-once execution assumption remains at 2779–2814.

The separate duplicate-delivery controls again demonstrated that repeating the same one-micro historical entry execution can double the ledger quantity and suppress the subsequent trade row.

That sequence was absent from the reference replay. I would leave the evaluation accounting routine unchanged for this installation.

### 3.2 Funded v10 historical reference

All six v38 trade and payout files matched fresh v37 output and the archived corresponding receipts byte-for-byte.

| Run | Bars | Trades | Payouts | Result |
|---|---:|---:|---:|---|
| Strict through September 9, 2020 | 465,835 | 431 | 0 | COMPLETE |
| Strict through December 8, 2026 | 466,963 | 432 | 0 | FAILED at September 10, 2020 |
| Diagnostic full range | 2,670,437 | **3,163** | **45** | COMPLETE with exceptions |

I independently compared the diagnostic output against `funded_chain_v10.csv` and `funded_payouts_v10.csv`.

All 37,956 shared trade values and 180 shared payout values agreed.

The four documented historical exceptions remain:

- September 10, 2020
- September 11, 2020
- October 23, 2020
- August 29, 2025

The strict full-range run remains incomplete.

### 3.3 Additional funded-only HIGH defect — Earlier contradictory aliases and supplied target limits can escape settlement

**Lines 732–742, 1140–1196, 1913–1954, 2151–2155 and 2235–2251.**

R131 §3.3 correctly protects its 20 adverse simulated payout cases.

There are remaining gaps in the historical funded evidence comparisons.

1. `RememberFundedConflicts()` skips an item until its terminal callback has been recorded.
2. A supplied terminal average can be forgotten if the callback average is zero and the alias changes before execution settlement.
3. Impossible counts on nonterminal aliases can disappear before settlement.
4. The target check uses the execution object's current type and limit. It does not independently retain the callback limit or the other aliases' limits.
5. A transient terminal disagreement visible during a historical position callback receives no alias inspection.

I exercised the same v10 simulation boundary used in R131, with $4,370 prior simulated profit, a $230 final simulated trade and a possible $500 simulated payout.

| Historical evidence | V38 | Experimental guard |
|---|---|---|
| Matching target reports and execution | COMPLETE, $500 | COMPLETE, $500 |
| Target callback reports a stricter limit than the execution object | COMPLETE, $500 | FAILED |
| Independent target alias supplies the stricter limit | COMPLETE, $500 | FAILED |
| Execution arrives first with its order temporarily Cancelled 0 | COMPLETE, $500 | FAILED |
| Incorrect transient terminal alias average with zero callback average | COMPLETE, $500 | FAILED |
| Working alias temporarily reports two fills against quantity one | COMPLETE, $500 | FAILED |
| PartFilled alias temporarily reports zero | COMPLETE, $500 | FAILED |
| Execution object temporarily supplies a nonfinite target limit | COMPLETE, $500 | FAILED |
| Target object changes from Limit to Market | COMPLETE, $500 | FAILED |
| Through-limit execution accompanied by type change | COMPLETE, $500 | FAILED |
| Terminal average changes only during the position callback | COMPLETE, $500 | FAILED |

Both directions reproduced every result.

The adverse cases require contradictory historical provider evidence. None was present in the actual reference replay.

**Correction.** Add these fields to `FundedOrder` beside 739.

```csharp
public OrderState? FirstTerminal;
public int FirstCount;
public double FirstAverage, Limit;
```

Before 1167 add

```csharp
private void FundedLimit(FundedOrder o, double limit)
{
    if (o.Name != "Profit target" || limit == 0)
        return;

    if (!Finite(limit) || limit < 0 ||
        (o.Limit != 0 && o.Limit != limit))
        o.EvidenceConflict = true;
    else
        o.Limit = limit;
}
```

Inside `RememberFundedConflicts()`, before the existing terminal-state guard at 1171, add

```csharp
foreach (var a in o.Aliases)
{
    FundedLimit(o, a.LimitPrice);

    if ((o.Name == "Profit target" && o.Limit != 0 &&
         (a.OrderType != OrderType.Limit ||
          a.LimitPrice != o.Limit)) ||
        a.Filled < 0 || a.Filled > o.Quantity ||
        (a.OrderState == OrderState.PartFilled &&
         (a.Filled == 0 || a.Filled == o.Quantity)))
        o.EvidenceConflict = true;

    if (!Terminal(a.OrderState))
        continue;

    if (!o.FirstTerminal.HasValue)
    {
        o.FirstTerminal = a.OrderState;
        o.FirstCount = a.Filled;
    }

    if (a.AverageFillPrice != 0 && o.FirstAverage == 0)
        o.FirstAverage = a.AverageFillPrice;

    if (a.OrderState != o.FirstTerminal ||
        a.Filled != o.FirstCount ||
        (a.AverageFillPrice != 0 &&
         Math.Abs(a.AverageFillPrice -
             o.FirstAverage) > 1e-6))
        o.EvidenceConflict = true;
}

if (o.FirstTerminal.HasValue &&
    o.TerminalState.HasValue &&
    (o.FirstTerminal != o.TerminalState ||
     o.FirstCount != o.Reported ||
     (o.FirstAverage != 0 &&
      (!Finite(o.FirstAverage) || o.Reported == 0 ||
       (o.Settled &&
        Math.Abs(o.Value / o.Executed -
            o.FirstAverage) > 1e-6)))))
    o.EvidenceConflict = true;
```

Keep the existing terminal alias comparison following this addition.

Immediately after 1923 add

```csharp
FundedLimit(item, limitPrice);
```

Inside the historical funded position branch, before 2153, add

```csharp
RememberFundedConflicts();
```

Following 2251 add

```csharp
if (item.Limit > 0 &&
    pSide * (price - item.Limit) < 0)
    item.EvidenceConflict = true;
```

The experimental guard withheld all 20 additional disputed simulated payments and preserved both clean payments. All six funded v10 comparison files remained identical.

The guard is conservative about convergence of historical target aliases and supplied prices. Installed Analyzer qualification should explicitly check this behavior before unrestricted reliance on funded historical settlement.

### 3.4 Inherited funded MEDIUM defect

**Lines 1390–1403 and 2235–2236.**

A synchronous historical execution delivered inside the managed exit call can precede binding of `fundedFpx`.

I reproduced the conservative refusal in both directions.

A future funded correction should support provisional binding with mandatory managed-return reconciliation if the installed Analyzer exhibits this sequence.

Neither funded-only defect blocks the evaluation DEMO exercises.

## 4. Installation decisions

These decisions concern the strategy code alone. I interpret ordinary supervised one-micro observations as the scheduled, verified one-micro drill runs following successful calibration.

| Activity | Unmodified v38 | Required first |
|---|---|---|
| **Evaluation regressions** | **YES** | No strategy correction for the prescribed comparisons. Preserve the distinction between strict and diagnostic funded runs. |
| **Supervised flat-account tests** | **YES, conditional** | Empty schedule, fixed `DrillOnly=true`, independently verified baseline, history, exposure and successful advancing audits. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.4. Install and qualify the identified successor on its own regressions and flat-account tests. |
| **Ordinary supervised one-micro observations** | **NO** | Correct §§2.1–2.6, complete calibration and stopped reconciliation, and independently establish actual single-micro charges and posting behavior. |

**V38 is preferable to v37 for the next installation.**

It closes every demonstrated R131 defect, preserves the historical results and materially improves both reservation and retirement checks.

The remaining findings do not justify reverting to v37.

### 4.1 Flat-account qualification

With fixed `DrillOnly=true` and empty `DrillTimes`, the reviewed configuration grants no authored entry authority.

The additional inventory problems can compromise qualification evidence even when exposure remains zero.

For this DEMO account require:

- Independently confirmed starting cash of $50,565.08.
- Independent confirmation of the nine historical orders, five executions, associated material terms and manual zero-fill cancellation.
- Flat positions and no working orders across the dedicated account.
- Exclusive strategy ownership, including confirmation that the previous `FastPass50K` instance is disabled.
- Correct loaded module, class, strategy name and new `FastEval50K` state folder.
- Successful reconciliation for the current trading date.
- Two advancing successful audits after reconciliation, including after rollover.
- Successful manual handoff, shutdown and restart qualification.

For Wednesday's December 16 evening reopen, the reconciled trading date is December 17, 2026.

Preserve the previous strategy class and its files as evidence. The two state folders provide independent locks and therefore require external cross-class exclusion.

### 4.2 Startup connection handling

The two December 15 records establish Connecting / Connecting notifications approximately 5.052 and 5.003 seconds after watchdog startup.

They do not establish the connection object's contemporaneous live values.

V38 preserves the first-timer check at 5192–5223 and the empty-schedule-only deferral guard at 5295–5300.

**No scheduled-start exemption is justified by the supplied evidence.**

Keep the installed v33 Wednesday diagnostic observations separate from the successor's qualification.

The scheduled calibration requires its own clean startup, connected services, completed first-timer check, advancing successful audits and no intervening HOLD or ownership fault.

### 4.3 Calibration configuration

The proposed configuration remains appropriate for a corrected and independently qualified successor.

| Setting | Value |
|---|---:|
| Chicago scheduled bar | 18:30 |
| Direction | Long |
| MaxMicros | 1 |
| DrillOnly | True |
| Stop | 40 ticks |
| Target | 80 ticks |
| Hold | 10 minutes |
| CostPerMicro | 2 |
| VerifiedRoundTurn | −1 |
| CashOnlyEntryPerMicro | −1 |

A normally completed filled calibration must establish the `commission unverified` HOLD and retain the recovery marker through stopped reconciliation.

I recommend `FastEval50K v39` in both identifying diagnostics for the corrected successor.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at 4901–4904.

Attempts are recorded at 4976–4987, before entering the managed API at 4990–4991. Null and throwing submissions consume attempts.

The exhaustion notice at 2126–2128 remains unchanged.

### 5.1 Defect-by-defect consequences

| Remaining defect or limitation | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Initial inventory omission | Successful initial record and session message against incomplete evidence | Subsequent entry after the discrepancy disappears |
| §2.1 Initial cash dispute | Successful initial record before subsequent HOLD | Misleading qualification evidence, with no authored exposure in the empty-schedule test |
| §2.2 Incompatible initial attachment | Entry against conflicting historical order and fill evidence | One additional micro alongside unrecognized activity |
| §2.2 Learned historical OCO collision | FPX or verified retirement despite conflicting group identity | Incorrect attribution of surviving protection or another closing execution |
| §2.3 Unchanged historical attachment return | Timed FPX permanently blocked | Original micro survives the ten-minute deadline, potentially without effective protection |
| §2.3 Initial order row returns | Ownership loss prevents authored liquidation | Original micro remains open until independent or platform action |
| §2.3 Empty/null OCO or first OCO enrichment | Correct protection becomes unusable for the timed-exit decision | Original micro remains exposed |
| §2.4 Execution-first protective closing interval | Opposite exposure evidence forgotten and verified marker cleared | Undetected reversed micro and potential subsequent authorization |
| §2.5 Missing previously observed zero-fill entry | Second reservation against incomplete past evidence | Two same-direction micros if the earlier cancellation proves unreliable and both entries fill |
| §2.5 Missing retired execution or protective row | Subsequent entry after premature inventory qualification | Unrecognized exposure, surviving protection or competing closing activity |
| §2.5 Late unchanged retired order | Ownership loss disables the current timed FPX | Second micro remains open |
| §2.5 Late unchanged retired execution | Repeated dictionary failure disables successful supervision | Open micro survives the deadline with unreliable automated monitoring |
| §2.6 Contradictory duplicate retired execution | New reservation despite conflicting past execution evidence | Additional exposure against an incorrectly reconciled prior trade |
| §2.6 Correct delayed retired average | Unnecessary HOLD preventing the next observation | Lost qualification opportunity, with no new exposure from the refusal |
| §2.7 Service loss after sampling | Entry, cancellation, FPX or retirement occurs before loss notification | Surviving exposure, uncertain cancellation or competing liquidation |
| §2.7 Late fee amendment or incorrect verified zero | Incorrect verified commitment | Subsequent operation using an unreliable balance |
| §2.7 Conservative stop-touch latch | Timed FPX withheld while the market has recovered | Original micro remains open under potentially unresolved stop protection |
| §2.7 Competing protective execution | Protective leg and FPX both execute | Reversal by one micro under functioning OCO and reliable prior-refusal evidence |

The exposure consequences in the last column require the associated additional event. A disappearing historical row alone does not create an execution.

### 5.2 Position arithmetic

For one original long micro, one micro per closing execution, no independent platform liquidation and no subsequent reservation:

| Actual closing executions | Final signed position |
|---|---:|
| None | +1 |
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusals, at most one FPX executes. A competing protective execution can still reverse the original micro despite functioning OCO.

Two executed FPXs require additional contradictory refusal or execution evidence.

The request ceiling applies to a single reservation. It does not constrain unrelated account activity, independent platform liquidation or a subsequent reservation after premature retirement.

The planned MNQ stop represents $20 of gross movement on the original micro. The target represents $40.

**The FPX ceiling provides no dollar-loss bound for surviving exposure or an unprotected reversal.**

## Conclusion

V38 is a correctly implemented improvement over v37. Its source reconstruction, compiler-input hash, identifiers, literal audit, supplied grammar and historical comparisons pass review.

**Required before the first calibration**

- §2.1 — Recheck disputed initial cash and history before the first durable reconciliation.
- §2.2 — Cross-check initial order and execution identities and preserve learned OCO uniqueness.
- §2.3 — Recognize proven unchanged historical returns without releasing contradictory replacement evidence.
- §2.4 — Recognize protective closing executions visible in the account collection before their strategy callbacks.

**Additionally required before ordinary repeated observations**

- §2.5 — Preserve previously observed retired inventory and correctly classify newly visible retired evidence.
- §2.6 — Validate duplicate retired execution objects and permit independently proven average enrichment.
- Successful supervised calibration, stopped reconciliation and independent verification of single-micro fee postings.

The additional funded-only HIGH correction in §3.3 should precede unrestricted funded historical qualification. The inherited funded MEDIUM refusal remains separate.

**RESULT: READY FOR DRILLS AFTER FIXES**