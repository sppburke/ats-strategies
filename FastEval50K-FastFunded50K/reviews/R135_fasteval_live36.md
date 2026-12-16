# FastEval50K v39 — Thirty-sixth live-mode review

**Prefer v39 to v38 for the next installation. Approve v39 for the evaluation regressions and conditional supervised flat-account tests. Withhold approval for the first one-micro calibration and ordinary supervised one-micro observations.**

Every requested R133 correction was applied correctly. The historical comparisons remain unchanged. I found further defects involving reconciliation, historical inventory, legitimate enrichment of existing order evidence, retired executions and historical funded settlement.

I reproduced the principal findings and tested cumulative C# 7.3 corrections in memory. I worked read-only, offline and without other agents. No workspace files were changed.

All line numbers below refer to [FastEval50K_v39.cs](FastEval50K_v39.cs).

## 1. Verification of the delivered corrections

### 1.1 Source and compiler identification

| Check | Result |
|---|---|
| Actual v38 source SHA-256 | `550efd26a21d1160f7a15fa1a5748a07a33e3fdc1a25bf3746422d356be9feaf` |
| Actual v39 source SHA-256 | `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a` |
| `compile_SHA256SUMS` | **Exact match to v39 source** |
| Installed DLL SHA-256 in `compile_receipt.txt` | `991E5B78B37A536DED95E1FD353A8AF8EF6B357C071C4B9DAAB7C8099B01FDF3` |
| Installed compiler receipt | One source, zero errors, zero warnings, exit 0 |
| Supplied v38-to-v39 diff | Matches the actual source differences |
| Reconstruction from R133 | Exact below the six header lines |
| Namespace and class | Unchanged |
| State folder and format | `FastEval50K`, format 9 |
| NinjaScript properties | All 29 preserved |
| FPX ceiling and exhaustion notice | Unchanged |

The compiler-input checksum identifies the reviewed source. The separate DLL hash identifies the installed assembly recorded in the receipt.

The supplied receipt supersedes the earlier qualification statements in `CHANGES.md` and `ANALYZER.md` concerning compilation against the installed assemblies.

I could verify the receipt and source checksum here. I could not independently inspect the installed DLL or the module actually loaded by NinjaTrader.

### 1.2 Correction-by-correction disposition

I checked all 30 C# blocks in R133, the two inline set resets, the identifier substitutions and the remaining diff.

| R133 correction | V39 lines | Disposition |
|---|---:|---|
| §2.1 Repeat initial inventory comparison | 4051–4058 | **Applied correctly** |
| §2.1 Check initial cash events and disputes | 4059–4069 | **Applied correctly** |
| §2.2 A Validate initial executions and terminal attachments | 361–387 | **Applied correctly** |
| §2.2 A Require previously established attachment identity | 1699–1701 | **Applied correctly** |
| §2.2 B Compare learned historical OCO groups | 247–260 | **Applied correctly** |
| §2.2 B Check retained groups against current orders | 463–471 | **Applied correctly** |
| §2.3 Normalize null and empty OCO | 397–398 | **Applied correctly** |
| §2.3 Recognize established returning attachments | 551–571 | **Applied correctly** |
| §2.3 Check retained original and current collection independently | 590–593, 625–632 | **Applied correctly** |
| §2.4 Recognize protective execution before callback delivery | 612–614 | **Applied correctly** |
| §2.5 A Accumulate observed order and execution inventory | 188–192, 705–707, 4461–4462, 4678–4685 | **Applied correctly** |
| §2.5 A Reset reservation history and preserve retired requirements | 1735–1738, 3941–3952 | **Applied correctly** |
| §2.5 B Separate known identities from required visible identities | 194–205, 1725–1729 | **Applied correctly** |
| §2.5 C Recognize late retired executions | 642–664 | **Applied correctly** |
| §2.6 A Validate retired duplicate execution objects | 2533–2538 | **Applied correctly** |
| §2.6 B Permit independently verified retired averages | 273, 280–288, 394–404 | **Applied correctly** |
| §3.3 HIGH Retain terminal evidence and supplied target limits | 850–852, 1280–1337 | **Applied correctly** |
| §3.3 HIGH Check callback limit, position callback and execution price | 2095, 2325, 2426–2428 | **Applied correctly** |
| Build identifier at DataLoaded | 1006–1008 | **Applied correctly** |
| Build identifier at live startup | 3332–3334 | **Applied correctly** |

**No requested correction was partly applied or omitted.** The further defects below concern limitations of the proposed corrections themselves and surrounding existing code.

### 1.3 Log compatibility

The literal audit passes.

- V38 contains 742 string literal occurrences.
- V39 contains 751.
- All 742 original occurrences remain in order after the two requested identifier substitutions.

The additional occurrences are exactly these.

| V39 line | Literal | Occurrences |
|---|---|---:|
| 397, 466, 470, 649 | `""` | 5 |
| 1282, 1300 | `"Profit target"` | 2 |
| 4055 | `"unexplained account history"` | 1 |
| 4067 | `"unexplained cash difference, reconcile account history"` | 1 |

The only changed existing rendered message is the requested identifier, in both places.

```text
FastEval50K v39, module <id>, Calculate=OnBarClose
```

The additional HOLD calls reuse existing reasons and the existing logging path.

```text
HOLD: unexplained account history (no new entries until restart)
HOLD: unexplained cash difference, reconcile account history (no new entries until restart)
```

I checked the supplied `evidence_1215/log_grammar.py` against the harness copy and exercised its actual predicates on the captured identifier, HOLD, status and additional-fault forms.

All passed the applicable checks.

- No new event candidate.
- No new trade form.
- No embedded second timestamp.
- No new line beginning with `connection`.
- No additional prohibited keyword in the new reasons.

The existing HOLD prefix remains intentional. Its appearance continues to disqualify a clean interval.

### 1.4 Independent offline qualification

I compiled the strategy with the local Roslyn C# 7.3 compiler, warnings treated as errors, using the supplied NinjaTrader substitutes and memory-backed file operations.

| Exercise | Independently reproduced v39 result |
|---|---:|
| Ordinary callback suite | 10,741 groups / 93,277 assertions |
| Instrumented callback suite | 10,779 / 93,444 |
| Callback permutations | 360 per build |
| R122 | 472 / 4,648 |
| R124 | 762 / 7,164 |
| R126 | 702 / 5,743 |
| R128 | 922 / 7,773 |
| R130 | 1,143 / 7,670 |
| R131 | 886 / 6,494 |
| R133 ordinary | **782 / 6,600** |
| R133 instrumented | **782 / 6,600** |
| Startup | 72 / 566 |
| Seven supplemental suites | 159 / 1,554 |
| Historical delivery controls | 4 / 16 |

Both complete callback logs matched their archived results byte-for-byte. The ordinary R122–R133 logs and instrumented R133 log also matched.

The overnight 3 + 4 + 2 regression remains covered by 32 groups and 312 assertions in each complete callback build.

These tests establish behavior under the supplied offline model. They cannot establish actual Simulation connection delivery frequency, Windows file-sharing behavior or installed module identity.

## 2. Remaining live defects

The following findings use a maximum of one currently reserved micro and one protective pair. Historical evidence includes the actual composition of the earlier nine-micro trade.

The principal ordinary callback findings require no collection contention, simultaneous partial fills, reconnection or additional protective pair.

### 2.1 MEDIUM — Restart and rollover can still save an incomplete inventory

**Lines 3345–3359, 4020–4053, 4096–4108 and 5259–5269.**

The new R133 initial reconciliation check correctly protects a fresh folder.

A restart with an existing record takes the `first == false` path. A normal trading-date rollover takes that path as well.

`Reconcile()` reads cash after its exposure checks. The repeated inventory comparison at 4053 is restricted to the first reconciliation.

I removed the historical manual cancellation during that cash read, then restored it before the next successful watchdog audit.

| Scenario | V39 advanced the saved date | Subsequent scheduled entries |
|---|---:|---:|
| Existing record, restart | 16/16 | 8/8 |
| Existing record, rollover | 16/16 | 8/8 |

The other eight variants in each group had an empty schedule.

This requires only asynchronous collection visibility.

**Correction.** At 4051 extend the existing guard to the other startup and date-transition reconciliations.

```csharp
if (DrillOnly &&
    (first || date > lastEodDate || run == null))
```

Keep the existing body unchanged.

`run` is established after startup reconciliation at 3365.

The experimental correction withheld all 32 disputed date advances. It preserved the existing same-date reservation checks and their refusal stages.

### 2.2 HIGH — The initial inventory can contain internally impossible fill totals

**Lines 299–389 and 1695–1730.**

The R133 comparison verifies each execution separately against its attached order.

A nine-micro Filled order can therefore pass with executions totaling ten, eight or fewer micros, provided every individual execution fits within the reported cumulative quantity.

The order-row branch at 374 also lacks the upper-bound check applied to the attachment-only branch at 381.

An execution whose only attachment remains Working can pass through the fall-through after 379 without establishing a terminal historical order.

I exercised the following changes to the nine-order, five-execution baseline.

| Initial evidence | V39 scheduled entries |
|---|---:|
| Entry executions 3 + 4 + 3 against Filled 9 | 16/16 |
| Entry executions 3 + 3 + 2 against Filled 9 | 16/16 |
| Four-micro execution missing | 16/16 |
| Order quantity eight, reported filled nine | 16/16 |
| Filled order reporting ten against quantity nine | 16/16 |
| Filled order reporting eight against quantity nine | 16/16 |
| Historical order absent, sole attachment Working | 16/16 |
| Historical execution price off the MNQ tick grid | 16/16 |
| Incorrect nonzero weighted historical average | 16/16 |
| Historical market order already sharing a protective OCO | 16/16 |
| Manual Cancelled 1 against quantity one, without an execution | 16/16 |
| Correct weighted average control | 16/16 |

Missing inventory may result from ordinary visibility. The impossible counts, prices, conflicting averages and unrelated OCO identities require inconsistent provider evidence.

A historical execution missing from both visible sources remains fundamentally undetectable without an independent inventory reference.

#### Correction A — Validate totals and establish proven averages

The following helper also supports §2.3 and §2.6.

Add beside the existing historical dictionaries.

```csharp
private readonly Dictionary<string, double> basisById =
    new Dictionary<string, double>();

private bool ProvenAverage(OrderObservation a)
{
    return a.Filled > 0 && a.Average > 0 &&
        Finite(a.Average) &&
        !string.IsNullOrWhiteSpace(a.Id) &&
        basisById.TryGetValue(a.Id, out double px) &&
        (a.Filled == 1
            ? a.Average == px
            : Math.Abs(a.Average - px) <= 1e-6);
}

private bool SeedRow(OrderObservation a,
    Dictionary<string, long> counts, bool complete)
{
    counts.TryGetValue(a.Id, out long n);

    return a.Quantity > 0 &&
        n <= a.Filled && a.Filled <= a.Quantity &&
        (a.State == OrderState.Filled) ==
            (a.Filled == a.Quantity) &&
        (!complete || n == a.Filled) &&
        (a.Average == 0 ||
         (a.Filled > 0 && Finite(a.Average) &&
          a.Average > 0 &&
          (n != a.Filled || ProvenAverage(a))));
}

private bool SeedTotals()
{
    bool complete = true;
    var counts = new Dictionary<string, long>();
    var values = new Dictionary<string, double>();

    foreach (var f in initialExec.Values)
    {
        var a = f.Item3;

        if (a == null)
        {
            complete = false;
            continue;
        }

        if (!Terminal(a.State) ||
            string.IsNullOrWhiteSpace(a.Id) ||
            (a.Instrument == Instrument &&
             f.Item2 % TickSize != 0))
            return false;

        counts.TryGetValue(a.Id, out long n);
        values.TryGetValue(a.Id, out double v);
        counts[a.Id] = n + f.Item1;
        values[a.Id] = v + f.Item1 * f.Item2;
    }

    foreach (var p in counts)
        basisById.Add(p.Key, values[p.Key] / p.Value);

    foreach (var f in initialExec.Values)
        if (f.Item3 != null &&
            !SeedRow(f.Item3, counts, complete))
            return false;

    foreach (var a in initialOrders.Values)
        if (!SeedRow(a, counts, complete))
            return false;

    return true;
}
```

Immediately before 361 add

```csharp
if (seed && !SeedTotals())
    return false;
```

Retain the existing positive execution quantity and finite-price checks.

This preserves R133's choice to permit initial flat observation of a never-attached execution while refusing its subsequent scheduled authorization.

#### Correction B — Check already-established historical market OCOs

Before 389 add

```csharp
if (seed)
    foreach (var a in initialOrders.Values)
        if (a.Type == OrderType.Market &&
            !string.IsNullOrEmpty(a.Oco))
            foreach (var b in initialOrders.Values)
                if (a.Id != b.Id && a.Oco == b.Oco)
                    return false;
```

This permits the legitimate historical stop/target pairings.

All 176 adverse seed variants above were refused by the experimental corrections. All 16 correct-average controls entered.

**Harness qualification.** The stricter terminal rule exposes 48 inherited R97/R99 cases in which `Insert97()` creates a historical execution attached to the stub's default Working 0 order.

Keep this combination as an explicit adverse startup test. For the existing delayed and reused-ID tests, establish a consistent historical fixture immediately before `Account.Executions.Add(old)`.

```csharp
old.Order.OrderState = S.Filled;
old.Order.Filled = 1;
```

I made this change only in the experimental in-memory harness. The original timing, removal, reuse and assertion logic then passed.

### 2.3 HIGH — Legitimate historical enrichment can still disable the timed exit

**Lines 231–260, 290–293, 392–405, 551–571, 579–594 and 4414–4421.**

This is the principal remaining historical-visibility problem for the first calibration.

R133 §2.3 permits the first OCO on an independent historical execution attachment.

When that execution shares its order object with `Account.Orders`, the same legitimate enrichment reaches the strict comparison at 580 and the strict historical row comparison at 4419.

A second ordinary sequence supplies a previously unavailable zero average. The newly supplied average can agree exactly with the independently recorded weighted executions.

A third sequence concerns two separate matching copies of a genuinely returning historical order. The retained original is reattached correctly, and the account collection subsequently provides a matching independent execution copy.

The reference test at 562 rejects the second copy.

| Otherwise protected open micro | V39 timed FPXs | Experimental correction |
|---|---:|---:|
| Independent attachment receives first OCO | 16/16 | 16/16 |
| Shared historical order receives same first OCO | **0/16** | 16/16 |
| Historical row catches up with previously learned OCO | **0/16** | 16/16 |
| Correct weighted average appears on order row | **0/16** | 16/16 |
| Correct weighted average appears on execution attachment | **0/16** | 16/16 |
| Correct weighted average appears on shared object | **0/16** | 16/16 |
| Matching independent copy after original reattachment | **0/16** | 16/16 |
| Incorrect weighted average | 0/16 | 0/16 |
| Historical OCO collides with new protective pair | 0/16 | 0/16 |
| Previously attached original loses its link | 0/16 | 0/16 |

The clean failures require no inconsistent execution price, action, quantity or terminal state.

#### Correction A — Recognize independently verified historical averages

Add

```csharp
private bool HistoryMatch(OrderObservation a,
    OrderObservation b, bool firstOco = false)
{
    return SameExecutionOrder(a, b, firstOco,
        a.Average == 0 && ProvenAverage(b));
}

private bool InitialFillFor(string id)
{
    foreach (var f in initialExec.Values)
        if (f.Item3?.Id == id)
            return true;

    return false;
}

private bool HistoryOrder(OrderObservation old,
    OrderObservation a)
{
    if (HistoryMatch(old, a))
        return true;

    return old.Type == OrderType.Market &&
        old.Filled > 0 &&
        !string.IsNullOrWhiteSpace(old.Id) &&
        InitialFillFor(old.Id) &&
        LinkAgrees(old, a);
}
```

Make these substitutions.

| Line | Replacement |
|---:|---|
| 237 | `HistoryMatch(old, link, true)` |
| 293 | `HistoryOrder(old, a)` |
| 559 | `HistoryMatch(frozen, a)` |
| 580 | `HistoryOrder(old, new OrderObservation(old.Order))` |
| 4419 | `HistoryOrder(old, new OrderObservation(o))` |

Preserve the existing negations and surrounding conditions.

This keeps the historical OCO uniqueness checks in `LinkAgrees()` and limits first-OCO enrichment on order rows to previously executed historical market orders.

#### Correction B — Permit a proven copy after original reattachment

Replace 562–563 with

```csharp
var retained = priorExec[id].Item5.Order;

if (!object.ReferenceEquals(order, retained) &&
    (retained == null ||
     !SameExecutionOrder(
         new OrderObservation(retained), a)))
    return false;
```

Keep the existing checks against the established initial attachment at 565–570.

The earlier R111 independent replacement veto remains necessary. A replacement cannot supply the only attachment while the original remains detached.

The corrected version passed all 46 R111 supplemental groups.

#### Correction C — Count current attachment representation

`HistoryComplete()` currently derives execution-based order representation from the **frozen reservation attachments** at 201–203.

I removed the historical order row after restoring its original execution attachments, all of which had been absent at reservation.

All eight verified variants dispatched their timed FPX, completed the close and retained the marker unnecessarily.

Add

```csharp
private HashSet<string> lastLinks =
    new HashSet<string>();
```

Replace 199–203 with

```csharp
var represented = new HashSet<string>(lastOrderRows);
represented.UnionWith(lastLinks);
```

Inside the execution enumeration, beside 606, declare

```csharp
var links = new HashSet<string>();
```

In the `beforeEntry` branch add the current non-null attachment ID. In the successful late-retired branch add `link.Id`.

```csharp
if (o != null)
    links.Add(o.OrderId);
```

```csharp
links.Add(link.Id);
```

Publish `lastLinks = links;` immediately before 709.

Retain the existing complete execution comparison and `beforeEntry` subset requirement.

All eight verified representation-transfer cases then retired.

### 2.4 HIGH — Equivalent absent identifiers can cause loss of ownership during the calibration

**Lines 423–426, 669–675, 807, 2227, 2455 and 2530–2531.**

The new normalization in `SameExecutionOrder()` correctly equates null and empty OCO strings.

The active duplicate execution comparison still uses raw `prior.Oco == oco`.

I supplied an otherwise identical duplicate of the current one-micro entry execution, changing only its absent OCO representation from `""` to `null`.

**All 16 variants lost ownership and dispatched no timed FPX.**

There is a parallel inconsistency for the absent `FromEntrySignal` of a market entry. `BadDrillEntry()` already accepts either representation at 2693. Several other comparisons distinguish them.

| Equivalent absent signal representation | V39 timed FPXs | Experimental correction |
|---|---:|---:|
| Historical shared order | 0/16 | 16/16 |
| Historical independent attachment | 0/16 | 16/16 |
| Current entry object | 0/16 | 16/16 |
| Current execution attachment copy | 0/16 | 16/16 |
| Current duplicate execution | 0/16 | 16/16 |

These sequences require only differences in the representation of an absent optional field. Their actual frequency on the installed Simulation connection remains unestablished.

**Correction.** Normalize at capture and at the remaining direct comparisons.

```csharp
// 807
Signal = o.FromEntrySignal ?? "";

// 672
first.Signal != (o.FromEntrySignal ?? "") ||

// 2227
atCallback.Signal != (order.FromEntrySignal ?? "") ||

// 2455, signal initializer
signal = o?.FromEntrySignal ?? ""

// 2531
(prior.Oco ?? "") == (oco ?? "") &&
prior.Action == action;
```

Keep nonempty signals, OCO values and order identities strict.

This correction also avoids unnecessary ownership loss when an otherwise identical retired execution callback uses an empty OCO instead of null.

### 2.5 HIGH — Collection visibility before callback delivery can escape retirement history

**Lines 642–664, 705–709, 1695–1730, 3941–3952 and 4461–4466.**

R133 §2.5 correctly preserves an execution observed when a corresponding callback stamp already exists.

The new loop at 705–707 misses the reciprocal delivery order.

1. The current execution appears in `Account.Executions`.
2. A position callback observes it.
3. The execution disappears from the collection.
4. The genuine strategy execution arrives.
5. The verified trade completes normally.
6. The following scheduled reservation is requested.

All eight verified variants retired and entered again despite the previously observed missing execution.

There is a second gap for historical orders first seen exclusively during callback capture.

I completed a callback-only Cancelled 0 reservation. During a subsequent reservation its unchanged terminal order appeared only during a position callback and disappeared before `InspectClosing()`.

All 16 variants cleared the second marker despite the newly observed historical order being absent.

Both findings require only collection visibility changes.

#### Correction A — Preserve pre-callback execution visibility for subsequent authorization

Add

```csharp
private readonly HashSet<string> listedExec =
    new HashSet<string>();
```

Immediately before 705 add

```csharp
listedExec.UnionWith(ids);
```

Before 1703 add

```csharp
if (!listedExec.IsSubsetOf(beforeEntry))
    return false;
```

In the successful historical execution loop in `PriorAllowed()`, before 1720, add

```csharp
if (seenExecutions.ContainsKey(p.Key))
    retiredExecRows.Add(p.Key);
```

Keep the existing `observedExec` logic and its resets.

I tested the stronger alternative of adding every preliminary execution directly to `retiredExecRows` at retirement. That broke eight established R96 `vanished` controls by immediately holding after otherwise successful retirement.

The separate authorization requirement preserves those controls and prevents a new reservation while the earlier execution remains absent.

All eight newly demonstrated second submissions were withheld.

#### Correction B — Preserve historical orders seen during callback capture

Immediately before 4464 add

```csharp
if (o != null && priorOrders.Contains(o.OrderId))
    seedOrders.Add(o.OrderId);
```

The existing `HistoryComplete()` requirement then retains the second marker in all 16 demonstrated cases.

### 2.6 HIGH — Retired averages, original execution objects and timestamps remain incompletely checked

**Lines 149–157, 264–293, 551–594, 2168–2177, 2517–2541, 2629–2633 and 3925–3952.**

R133 §2.6 correctly fixes the tested duplicate object contradictions and accepts a delayed correct average on a retired execution attachment before the next reservation.

The same verified average can still be rejected when it reaches the independent account order, a duplicate terminal callback, or a previously frozen execution during the next trade.

| Evidence after a verified first trade | V39 result |
|---|---|
| Correct average supplied on historical account order | 0/8 second entries |
| Correct average supplied on historical terminal callback | 0/8 second entries |
| Correct average supplied only in terminal callback argument | 0/8 second entries |
| Correct average supplied on frozen execution during second trade | 0/8 second timed FPXs |
| Correct average supplied on order during second trade | 0/8 second timed FPXs |
| Correct average supplied on duplicate callback during second trade | 0/8 second timed FPXs |

These failures require ordinary delayed data availability.

I also supplied contradictory evidence after an otherwise completed first trade.

| Contradiction | V39 second entries |
|---|---:|
| Original execution price amended while a matching replacement remains visible | 8/8 |
| Original execution attachment quantity amended behind matching replacement | 8/8 |
| Original execution attachment removed behind matching replacement | 8/8 |
| Duplicate execution timestamp moved back one hour | 8/8 |

A changed duplicate timestamp during the second trade also permitted all eight second timed exits.

The price, quantity and time amendments require inconsistent evidence. Disappearance of the retained attachment can be asynchronous.

#### Correction A — Preserve the proven one-micro execution price

Immediately before 3945 add

```csharp
if (a.Filled == 1)
    basisById[a.Id] =
        a.Name == entryName ? epx : exitValue;
```

This is restricted to the one-micro drill observations collected in `done`.

Use the historical comparison helpers from §2.3.

At 2175–2176 accept the supplied callback average only when it independently agrees with the known single execution.

```csharp
(averageFillPrice != 0 &&
 averageFillPrice != atCallback.Average &&
 !(atCallback.Average == 0 && filled == 1 &&
   basisById.TryGetValue(atCallback.Id, out var proven) &&
   averageFillPrice == proven))
```

All demonstrated correct-average cases then permitted their entry or timed exit. The incorrect-average controls remained vetoed.

#### Correction B — Recheck retained originals

Add

```csharp
private bool RetiredIntact()
{
    foreach (var p in seenExecutions)
    {
        var e = p.Value.Execution;

        if (e.ExecutionId != p.Key ||
            e.Order == null ||
            !IdleFill(p.Key, e.Quantity, e.Price,
                new OrderObservation(e.Order)))
            return false;
    }

    return true;
}
```

At the beginning of `IdleHistory()` add

```csharp
if (!seed && !RetiredIntact())
    return false;
```

At the beginning of `PriorAllowed()` add

```csharp
if (!RetiredIntact())
    return false;
```

Retain the independent collection and commission checks.

The experimental version refused all 24 demonstrated original-object disputes.

#### Correction C — Preserve execution time across retirement

Add to `ExecutionStamp`

```csharp
public DateTime Time;
```

Set it in the initializer at 2629.

```csharp
Time = ct,
```

Extend the retired duplicate check at 2536.

```csharp
same &= ToChicago(time) == prior.Time &&
    execution.ExecutionId == executionId &&
    IdleFill(executionId, execution.Quantity,
        execution.Price, new OrderObservation(o));
```

All eight changed-time cases before the second reservation and all eight during the second reservation were then refused.

### 2.7 Existing timing and economic limitations

I would retain the existing conservative controls for the following cases.

| Limitation | Reachability |
|---|---|
| Service changes after the final successful sample and before notification | Ordinary asynchronous service timing |
| Stop-touch latch remains after the quote recovers | Ordinary market and callback timing |
| Protection and FPX can execute competitively | Ordinary execution race |
| Commission amendment during the final cached cash getter | Changed provider evidence |
| Incorrect verified-zero configuration retires against intermediate gross cash | Incorrect economic assumption |
| Loss of a previously attached original execution during the active reservation | Collection visibility change with unresolved attribution |

The R128 interval controls and R94 intermediate-cash controls remain reproducible.

Adding another unconditional service getter relocates the remaining sampling interval. Clearing the conservative stop latch could permit an FPX to compete with a triggered stop.

I recommend preserving both behaviors, the FPX limit and continuous supervision.

The December 15 receipt establishes aggregate charges of $16.92 over nine micros. It does not establish the exact posting sequence for the planned one-micro trade.

### 2.8 Experimental qualification of the corrections

I compiled the cumulative corrections above together with the funded correction in §3.3.

The experimental build passed:

- Both complete callback suites, including all 360 permutations per build, with the disclosed R97 historical fixture correction.
- R122, R124, R126, R128, R130, R131 and R133.
- Both R133 ordinary and instrumented runs.
- All 72 startup groups and 566 assertions.
- All 46 supplemental R111 groups and 364 assertions.
- All five evaluation file comparisons.
- All six funded v10 file comparisons.

The proposed corrections have been tested with offline substitutes. They have not been compiled against the installed NinjaTrader assemblies.

### 2.9 Later qualification

Keep these cases separate from the immediate single-micro decision.

| Later case | Remaining qualification |
|---|---|
| Multiple separate current entry fills | Weighted execution histories, distinct aliases and cumulative cancellation evidence |
| Multiple protective pairs | Independent surviving OCO groups and quantity allocation |
| Partial FPX at different entry prices | Attribution of remaining protection |
| Collection-monitor contention | Evidence visible only during unsuccessful nonblocking acquisition |
| Worker-lock contention | Event publication during final authorization and commitment |
| Concurrent callback delivery | Mutation of evidence during collection and managed dispatch |
| Reconnection | Incomplete replay and attribution |
| Multiple actual competing closing fills | Protective, FPX and platform liquidation interaction |

The successful overnight 3 + 4 + 2 regression remains valuable evidence for its original failure sequence. It does not establish general multi-fill qualification.

## 3. `BacktestChain=true`

### 3.1 Evaluation regression

**I found no v39 change capable of altering the prescribed evaluation regression.**

I regenerated the replay bars from the local MNQ archive and independently replayed v39. I compared the resulting files with the v39 receipts, archived v38 receipts and LF-normalized installed-v3 reference.

| Configuration | V39 comparison | Experimental corrections |
|---|---|---|
| Baseline | Identical | Identical |
| Documented extreme | Identical | Identical |
| Archived queue | Identical | Identical |
| Maximum cash-only | Identical | Identical |
| Installation queue, both fees 1,000,000 | Identical | Identical |

Every evaluation run produced:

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

The common LF-normalized SHA-256 is

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The new build identifier is reachable in historical mode. The live inventory and retirement corrections remain outside evaluation accounting.

The inherited exactly-once execution assumption remains at 2964 onward. The separate historical delivery tests reproduced the duplicate-entry problem in both directions. Repeating the same one-micro historical execution can produce ledger quantity two and suppress the trade row.

The reference replay contains no such duplicate delivery. I would preserve the evaluation routine for this installation.

### 3.2 Funded v10 historical reference

All six v39 trade and payout files matched their archived v38 counterparts byte-for-byte.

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

**The strict full-range run remains incomplete.** The diagnostic result depends on the four explicit allowances.

### 3.3 Additional funded-only HIGH defect — Late limits and transient alias identities can escape settlement

**Lines 1280–1364, 1387–1407, 2325 and 2413–2428.**

The new R133 guard correctly handles its 20 adverse funded cases.

Three gaps remain.

1. An execution can arrive before the first nonzero target limit. The later supplied limit is retained without comparing it against the already executed price.
2. An alias can temporarily supply contradictory quantity, identity, action or signal before the terminal callback. The new early inspection checks fill counts and target terms while the broader identity comparison remains below the terminal-state guard.
3. `TrySettleFundedDay()` does not repeat the target type and limit inspection. A change after the final position callback can escape the earlier comparison.

I exercised the same v10 simulated settlement boundary used by R133.

| Historical simulation evidence | V39 | Experimental correction |
|---|---|---|
| Clean target | COMPLETE, $500 | COMPLETE, $500 |
| Correct matching target limit arrives after execution | COMPLETE, $500 | COMPLETE, $500 |
| Stricter target limit first arrives after execution | **COMPLETE, $500** | FAILED |
| Independent alias temporarily reports quantity two | **COMPLETE, $500** | FAILED |
| Independent alias temporarily changes ID | **COMPLETE, $500** | FAILED |
| Independent alias temporarily changes signal | **COMPLETE, $500** | FAILED |
| Independent alias temporarily changes action | **COMPLETE, $500** | FAILED |
| Target limit changes after final position callback | **COMPLETE, $500** | FAILED |
| Target type changes after final position callback | **COMPLETE, $500** | FAILED |

Both directions reproduced these outcomes.

The adverse cases require contradictory simulated historical evidence. None occurred in the reference replay.

#### Correction

Add beside 852 in `FundedOrder`.

```csharp
public double Worst;
public int Side;
```

Before incrementing `item.Executed` at 2413 retain the least favorable executed target price.

```csharp
if (item.Name == "Profit target")
{
    if (item.Executed == 0 ||
        pSide * (price - item.Worst) < 0)
        item.Worst = price;

    item.Side = pSide;
}
```

In the alias loop immediately after 1298 add

```csharp
if (a.Quantity != o.Quantity ||
    a.Name != o.Name ||
    a.OrderAction != o.Action ||
    a.FromEntrySignal != o.Signal ||
    a.Instrument != Instrument ||
    (!string.IsNullOrEmpty(o.Id) &&
     !string.IsNullOrEmpty(a.OrderId) &&
     a.OrderId != o.Id) ||
    (!string.IsNullOrEmpty(o.Oco) &&
     !string.IsNullOrEmpty(a.Oco) &&
     a.Oco != o.Oco) ||
    (a.AverageFillPrice != 0 &&
     !Finite(a.AverageFillPrice)))
    o.EvidenceConflict = true;
```

Before 1328 add

```csharp
if (o.Side != 0 && o.Limit > 0 &&
    o.Side * (o.Worst - o.Limit) < 0)
    o.EvidenceConflict = true;
```

At the beginning of `TrySettleFundedDay()`, before 1389, add

```csharp
RememberFundedConflicts();
```

Retain the existing terminal and final settlement comparisons.

The experimental correction withheld all 14 newly disputed simulated payments, retained both directions of each clean control and preserved all six funded v10 reference files.

This correction should precede unrestricted funded historical qualification. It does not block the evaluation DEMO exercises.

### 3.4 Inherited funded MEDIUM defect

**Lines 1558–1570 and 2408–2409.**

A synchronous historical execution inside the managed exit call can precede binding of `fundedFpx`.

I reproduced the conservative refusal in both directions using the supplied limitations suite.

A future funded correction should support provisional binding followed by mandatory managed-return reconciliation if the installed Analyzer exhibits this callback sequence.

## 4. Installation decisions

These decisions cover strategy code alone.

| Activity | Unmodified v39 | Required first |
|---|---|---|
| **Evaluation regressions** | **YES** | No strategy correction required for the prescribed comparisons. |
| **Supervised flat-account tests** | **YES, conditional** | Empty schedule, fixed DrillOnly, independently verified inventory, cash and exposure, successful advancing audits and external verification of saved dates. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.4. Install and qualify the identified successor on its own regressions and flat-account tests. |
| **Ordinary supervised one-micro observations** | **NO** | Correct §§2.1–2.6, then complete calibration, stopped reconciliation and independent verification of single-micro economics. |

**V39 is preferable to v38 for the next installation.**

It closes every demonstrated R133 case, preserves the prescribed historical results and improves both historical inventory handling and protective execution recognition.

I would retain the v33 installation and Wednesday diagnostic observations as separate evidence.

### 4.1 Flat-account qualification

With fixed `DrillOnly=true` and empty `DrillTimes`, the reviewed configuration grants no authored entry authority.

The remaining inventory defects can compromise qualification evidence even with zero exposure.

For this DEMO account require:

- Starting cash independently confirmed at **$50,565.08**.
- Nine historical orders and five executions, including the manual zero-fill cancellation.
- The original 3 + 4 + 2 entry and 1 + 8 exit quantities and their prices.
- Flat positions and no working orders across the dedicated account.
- Confirmation that the previous `FastPass50K` instance is disabled.
- Correct loaded module, namespace, class, strategy name and new state folder.
- Successful reconciliation for the current trading date.
- Two advancing successful audits after reconciliation and again after rollover.
- Successful manual handoff, shutdown and restart qualification.

For the Wednesday evening reopen, the expected reconciled trading date is **December 17, 2026**.

Preserve the old class and files as evidence. The separate state folders create independent locks, so cross-class exclusivity still requires external confirmation.

### 4.2 Connection handling

The two December 15 records establish Connecting / Connecting notifications approximately 5.052 and 5.003 seconds after watchdog startup.

They do not establish contemporaneous live service values.

V39 preserves the first-timer check at 5409–5441 and the empty-schedule-only deferral at 5514–5519.

**No scheduled-start exemption is justified by the supplied evidence.**

The scheduled calibration requires its own clean startup, completed first-timer check, connected services, advancing successful audits and no intervening HOLD or ownership fault.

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

A normally completed filled calibration must produce the `commission unverified` HOLD and preserve its recovery marker through stopped reconciliation.

I recommend `FastEval50K v40` in both identifying messages for the corrected successor.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at 5120–5123.

V39 records attempts at 5195–5206 before entering the managed API at 5209–5210. Null and throwing submissions consume attempts.

The exhaustion notice at 2298–2300 remains unchanged.

### 5.1 Defect-by-defect consequences

| Remaining defect or limitation | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Restart inventory omission | Successful reconciliation against incomplete evidence | Later scheduled entry after the missing row returns |
| §2.1 Rollover inventory omission | Durable trading date advances despite missing history | Misleading qualification or subsequent entry |
| §2.2 Incorrect aggregate historical executions | Entry against incomplete or contradictory fill history | Additional micro alongside unrecognized activity |
| §2.2 Nonterminal or impossible historical order | Entry despite unresolved historical order evidence | Surviving earlier order may execute alongside the new reservation |
| §2.2 Incorrect historical price or average | Incorrect history accepted as baseline | Subsequent operation against unreliable reconciliation evidence |
| §2.2 Historical OCO collision | Conflicting group attribution accepted | Unrecognized surviving protection or competing execution |
| §2.3 Shared OCO enrichment | Ownership loss or permanent FPX veto | Original micro survives its ten-minute deadline |
| §2.3 Verified historical average enrichment | Correct historical evidence disables the timed FPX | Original micro remains open, potentially without effective protection |
| §2.3 Matching replacement after genuine reattachment | Timed FPX withheld | Continued exposure until protective or independent action |
| §2.3 Representation transfer | Correctly closed verified trade retains marker | Further observations blocked, with no new exposure from the refusal |
| §2.4 Equivalent absent OCO | Duplicate callback causes ownership loss | Open micro cannot receive its intended authored exit |
| §2.4 Equivalent absent entry signal | Ownership loss or unresolved execution evidence | Original micro survives the deadline |
| §2.5 Execution observed before callback then missing | Further reservation against incomplete history | Additional exposure if earlier settlement proves unreliable |
| §2.5 Previously invisible retired order seen only during callback | Marker clears despite missing historical evidence | Subsequent authorization against incomplete retirement history |
| §2.6 Correct retired average while idle | Unnecessary HOLD | Lost observation opportunity |
| §2.6 Correct retired average during second trade | Ownership loss or permanent FPX veto | Second micro remains open |
| §2.6 Amended retained execution | Further entry despite contradictory original evidence | Additional exposure against an incorrectly reconciled prior trade |
| §2.6 Changed retired execution time | Conflicting execution chronology accepted | Incorrect attribution or later reservation across an unresolved boundary |
| §2.7 Service loss after sampling | Entry, cancellation, FPX or commitment before notification | Uncertain cancellation, surviving exposure or competing liquidation |
| §2.7 Late fee amendment or incorrect verified zero | Premature verified commitment | Subsequent activity against an unreliable balance |
| §2.7 Conservative stop-touch latch | Timed FPX withheld after quote recovery | Surviving micro under unresolved protective disposition |
| §2.7 Competing protective execution | Protective leg and FPX both execute | Reversal by one micro with functioning OCO and reliable refusal evidence |

The conditional exposure outcomes require the associated additional event. An omitted historical row or changed representation alone does not create another execution.

### 5.2 Position arithmetic

For one original long micro, one micro per closing execution, no independent platform liquidation and no subsequent reservation:

| Actual closing executions | Final signed position |
|---|---:|
| None | +1 |
| One FPX | 0 |
| One protective leg | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusals, at most one FPX executes. A competing protective execution can still reverse the original micro despite functioning OCO.

Two executed FPXs require additional contradictory refusal or execution evidence.

The ceiling applies to one reservation. It does not constrain unrelated activity, independent platform liquidation or a subsequent reservation after premature retirement.

The planned MNQ stop represents $20 of gross movement on the original micro. The target represents $40.

**The FPX ceiling provides no dollar-loss bound for surviving exposure or an unprotected reversal.**

## Conclusion

V39 is a correctly implemented improvement over v38. Its source reconstruction, compiler-input checksum, identifier, literal audit, supplied grammar and historical comparisons pass review.

**Required before the first calibration**

- §2.1 — Recheck inventory during existing-record startup and date rollover.
- §2.2 — Validate aggregate historical fills, terminal consistency, weighted prices and established market OCO identities.
- §2.3 — Recognize proven historical enrichment, matching reattachments and current order representation.
- §2.4 — Normalize equivalent absent OCO and entry-signal representations consistently.

**Additionally required before ordinary observations**

- §2.5 — Retain preliminary execution visibility and callback-only historical order observations.
- §2.6 — Preserve proven retired averages, recheck original execution objects and retain execution timestamps.
- Successful supervised calibration, stopped reconciliation and independent verification of single-micro fee postings.

The additional funded-only HIGH correction in §3.3 should precede unrestricted funded historical qualification. The inherited funded MEDIUM refusal remains separate.

**RESULT: READY FOR DRILLS AFTER FIXES**