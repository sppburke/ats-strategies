# FastEval50K v40 — Thirty-seventh live-mode review

**Prefer v40 to v39 for the next installation. Approve v40 for the evaluation regressions and conditional supervised flat-account tests. Withhold approval for the first one-micro calibration and ordinary supervised one-micro observations.**

Every requested R135 correction was applied correctly. The prescribed historical results are preserved. I found further defects involving reconciliation, historical inventory, legitimate differences between independent order representations, and retained execution evidence.

The most important remaining calibration defect can prevent the ten-minute exit of a correctly protected micro **without contradictory execution quantities, prices, identities or terminal states**.

I worked read-only, offline and without other agents. I compiled and exercised the delivered strategy and experimental C# 7.3 corrections in anonymous memory. No workspace files were changed.

All strategy line numbers below refer to [FastEval50K_v40.cs](FastEval50K_v40.cs).

## 1. Verification of the delivered corrections

### 1.1 Source and compiler identification

| Check | Result |
|---|---|
| Actual v39 source SHA-256 | `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a` |
| Actual v40 source SHA-256 | `bb0f4b29a28ec0f26af8c46032061cf31faab14a3b5e682f915898d79a358bf9` |
| [compile_SHA256SUMS](compile_SHA256SUMS) | **Exact match to v40 source** |
| Installed DLL SHA-256 in [compile_receipt.txt](compile_receipt.txt) | `991E5B78B37A536DED95E1FD353A8AF8EF6B357C071C4B9DAAB7C8099B01FDF3` |
| Installed compiler receipt | One source, zero errors, zero warnings, exit 0 |
| Supplied v39-to-v40 diff | Matches the actual source differences |
| Reconstruction from R135 | Exact below the six header lines |
| Namespace and class | Unchanged |
| State folder and format | `FastEval50K`, format 9 |
| NinjaScript properties | All 29 preserved |
| FPX ceiling and exhaustion notice | Unchanged |

The checksum file uses the compiler-input filename `FastEval50K.cs`. Its digest matches the reviewed `FastEval50K_v40.cs`.

The supplied receipt supersedes the earlier compilation qualifications in CHANGES.md and ANALYZER.md. I could verify the receipt and source identity here. I could not inspect the installed DLL or establish which module NinjaTrader actually loads.

### 1.2 Correction-by-correction disposition

I checked all 31 C# blocks in [R135](R135_thirty-sixth_review.md), including its harness-only correction, the inline substitutions, and the remaining diff.

| R135 correction | V40 lines | Disposition |
|---|---:|---|
| §2.1 Repeat inventory and cash checks on restart and rollover | 4252–4272 | **Applied correctly** |
| §2.2 A Establish weighted historical prices and validate cumulative quantities | 235–306 | **Applied correctly** |
| §2.2 A Invoke validation during initial inventory | 486–487 | **Applied correctly** |
| §2.2 B Reject established historical Market OCO collisions | 517–523 | **Applied correctly** |
| §2.2 R97 historical fixture correction | Harness R97.cs 145–146 | **Applied correctly** |
| §2.3 A Recognize proven historical averages and first OCO enrichment | 314, 341–368, 399, 695, 721–722, 4621 | **Applied correctly** |
| §2.3 B Permit matching independent copies following original reattachment | 698–704 | **Applied correctly** |
| §2.3 C Count current execution attachment representation | 189–190, 206–207, 748, 769–770, 797, 857 | **Applied correctly** |
| §2.4 Normalize absent signals at capture and comparison | 818, 956, 2411, 2649 | **Applied correctly** |
| §2.4 Normalize duplicate execution OCO | 2725–2726 | **Applied correctly** |
| §2.5 A Preserve preliminary execution visibility | 198–199, 851, 1878–1879, 1898–1899 | **Applied correctly** |
| §2.5 B Preserve historical orders observed during callbacks | 4666–4667 | **Applied correctly** |
| §2.6 A Retain proven retired prices and accept matching callback averages | 2356–2360, 4142–4144 | **Applied correctly** |
| §2.6 B Recheck original retired executions | 405–419, 423–424, 1869–1870 | **Applied correctly** |
| §2.6 C Preserve and compare execution timestamps | 157, 2731–2734, 2826 | **Applied correctly** |
| §3.3 HIGH Retain least favorable funded target execution | 1002–1003, 2598–2605 | **Applied correctly** |
| §3.3 HIGH Inspect earlier alias identity and late limits | 1451–1464, 1494–1496 | **Applied correctly** |
| §3.3 HIGH Repeat inspection during settlement | 1559 | **Applied correctly** |
| Build identifier at DataLoaded | 1157–1159 | **Applied correctly** |
| Build identifier at live startup | 3529–3531 | **Applied correctly** |

**No requested correction was partly applied or omitted.** The findings in §2 concern limitations of the proposed corrections and surrounding existing code.

### 1.3 Log compatibility

The literal audit passes.

- V39 contains 751 string literal occurrences.
- V40 contains 758.
- All 751 original occurrences remain in order after the two requested identifier substitutions.

The additional occurrences are exactly these.

| V40 line | Literal | Occurrences |
|---|---|---:|
| 818, 956, 2411, 2649, 2725 | `""` | 6 |
| 2598 | `"Profit target"` | 1 |

The only changed existing rendered message is the requested identifier, in both places.

```text
FastEval50K v40, module <id>, Calculate=OnBarClose
```

The additional literals are comparison and normalization values. They introduce no new logging path.

The extended reconciliation guard reuses the existing HOLD reasons.

```text
HOLD: unexplained account history (no new entries until restart)
HOLD: unexplained cash difference, reconcile account history (no new entries until restart)
```

I verified that the harness grammar matches [evidence_1215/log_grammar.py](evidence_1215/log_grammar.py) byte-for-byte. I exercised its actual predicates against the identifier, additional nonempty literal, HOLD and additional-fault forms.

| Grammar check | Result |
|---|---|
| Event candidate | None |
| Trade form | None |
| Embedded second timestamp | None |
| New line beginning with `connection` | None |
| Malformed rendered line | None |

The existing HOLD prefix remains intentional and continues to disqualify a clean interval.

### 1.4 Independent offline qualification

I compiled the strategy using the local Roslyn compiler with C# 7.3 and warnings treated as errors, the supplied NinjaTrader substitutes and memory-backed file operations.

| Exercise | Independently reproduced v40 result |
|---|---:|
| Ordinary callbacks | 10,741 groups / 93,277 assertions |
| Instrumented callbacks | 10,779 / 93,444 |
| Callback permutations | 360 per build |
| R122 | 472 / 4,648 |
| R124 | 762 / 7,164 |
| R126 | 702 / 5,743 |
| R128 | 922 / 7,773 |
| R130 | 1,143 / 7,670 |
| R131 | 886 / 6,494 |
| R133 | 782 / 6,600 |
| R135 ordinary | **908 / 8,542** |
| R135 instrumented | **908 / 8,542** |
| Startup | 72 / 566 |
| Historical delivery controls | 4 / 16 |

All passed.

The overnight 3 + 4 + 2 regression remains covered by 32 groups and 312 assertions in each complete callback build.

I also exercised 550 additional scenario variants and 96 dedicated restart and rollover variants. These distinguish the remaining defects from the cases already covered by R135.

The offline substitutions cannot establish actual Simulation callback frequency, Windows file-sharing characteristics or the installed module identity.

## 2. Remaining live defects

The following cases use at most one currently reserved micro and one current protective pair. The initial historical inventory includes the earlier nine-micro transaction.

The principal ordinary callback findings require neither simultaneous partial fills nor collection-monitor contention.

### 2.1 MEDIUM — Reconciliation can still save a disputed account view

**Lines 4229–4272 and 4298–4308.**

The R135 guard correctly repeats historical inventory and cash-event validation following `ReadCash()`.

It leaves the earlier position and service observations unrepeated.

I changed the position views or the price-service status during that cash read. The changed conditions remained present through reconciliation and were restored before the next successful audit.

| Dispute | V40 advanced saved date | Scheduled entries after restoration |
|---|---:|---:|
| Restart, position becomes nonflat | 16/16 | 8/8 |
| Restart, price service becomes Connecting | 16/16 | 8/8 |
| Rollover, position becomes nonflat | 16/16 | 8/8 |
| Rollover, price service becomes Connecting | 16/16 | 8/8 |

The other eight variants in each row used an empty schedule. None issued an authored order.

The fresh-folder equivalents also reproduced.

The service sequence requires ordinary asynchronous timing before notification. Actual new exposure on an independently isolated flat account additionally requires earlier activity, another fill or erroneous position evidence. A delayed display of existing exposure is sufficient for the software defect.

**Correction.** Inside the extended reconciliation guard, immediately after the successful `IdleHistory(false)` check at 4259, add

```csharp
if (!Connected() || !AccountFlat() || !ExposureAgrees())
{
    Hold("cannot reconcile until connected and flat");
    return false;
}
```

Keep the existing cash-event comparison after this addition.

The experimental correction withheld all 64 disputed restart and rollover advances. All 32 clean counterparts advanced normally, and only scheduled counterparts submitted.

This narrows a demonstrated sampling interval. It cannot make independent provider queries atomic.

### 2.2 HIGH — Initial Market OCO collisions can still depend on enumeration order

**Lines 308–338, 489–525.**

R135 compares Market order OCOs in `initialOrders`. An OCO learned exclusively from an execution attachment can remain in `learnedOco` while its corresponding order row retains an empty OCO.

A later attachment-only Market order can establish the same nonempty OCO without passing through the earlier uniqueness comparison.

I used the following initial inventory.

1. The historical entry order row has an empty OCO.
2. An independent entry execution attachment supplies a nonempty group.
3. The historical FPX order row is absent.
4. Its execution attachments supply that same group.

**All 16 variants reconciled and entered.**

All 16 controls with distinct groups also entered.

This requires conflicting historical group evidence. Ordinary visibility changes can determine which representation exposes the conflict.

There is a second, flat-qualification issue at 267–299. One unattached execution sets `complete=false` globally. Removing the four-micro entry execution while detaching the one-micro exit execution then permits reconciliation despite an aggregate quantity deficit that the unattached execution cannot explain.

All 16 variants saved their initial record. The existing subsequent authorization guard correctly prevented entry because an initial link remained unestablished.

#### Correction

Replace 517–523 with the following final validation after all attachment-only orders have been established.

```csharp
if (seed)
{
    string Group(OrderObservation a) =>
        learnedOco.TryGetValue(a.Id, out var g)
            ? g : a.Oco;

    long missing = 0;

    foreach (var a in initialOrders.Values)
    {
        missing += a.Filled;

        if (a.Type == OrderType.Market &&
            !string.IsNullOrEmpty(Group(a)))
            foreach (var b in initialOrders.Values)
                if (a.Id != b.Id && Group(a) == Group(b))
                    return false;
    }

    foreach (var f in initialExec.Values)
        missing -= f.Item1;

    if (missing > 0) return false;
}
```

Retain `SeedTotals()` and the existing per-order comparisons.

This preserves the permitted flat observation of a genuinely unattached execution where it can explain the aggregate deficit.

The experimental correction refused all 16 group collisions and all 16 unexplained aggregate deficits. Distinct-group controls and the inherited R133 never-attached controls passed.

**Independent inventory remains essential.** I also verified that changing the historical exit quantity and its executions consistently to eight while retaining the nine-micro entry allows authorization. The strategy cannot determine from those rows alone whether another closing execution was omitted from both sources.

For the supplied DEMO receipt, the independently established nine-in, nine-out inventory must remain an installation condition. I would avoid introducing a universal historical net-zero rule because account collections can contain only part of an earlier transaction history.

### 2.3 HIGH — Legitimate independent historical representations can disable the timed exit

**Lines 238–246, 341–368, 528–540, 687–712 and 725–777.**

This is the principal remaining calibration defect.

There are two independent comparison problems.

#### A. Proven averages remain subject to an exact second comparison

`ProvenAverage()` permits an absolute difference of `1e-6` for a historical multi-micro average.

`HistoryMatch()` uses that tolerance only when the original average was zero.

The historical entry has a weighted average approximately equal to `26435.22222222222`. A separate representation rounded to `26435.222222222` is independently correct within the strategy's stated tolerance.

Both values can pass the individual weighted-price check and subsequently fail comparison with each other.

A related problem occurs when a historical order row already supplies the correct average while an independent execution attachment still reports zero.

#### B. A reattached original and a matching independent copy can receive enrichment separately

R135 permits a matching replacement following genuine reattachment.

The comparison at 700–703 still requires an exact match between the retained order and the independent copy, including their availability of an average and first OCO.

I exercised the following open-micro cases.

| Historical representation during an otherwise protected trade | V40 timed FPXs | Experimental correction |
|---|---:|---:|
| Independent copy receives proven average from initially zero value | 16/16 | 16/16 |
| Independent copy rounds an existing correct weighted average | **0/16** | 16/16 |
| Independent replacement receives first consistent OCO | **0/16** | 16/16 |
| Original and copy receive matching OCO, only copy receives correct average | **0/16** | 16/16 |
| Original reattaches, copy receives first OCO | **0/16** | 16/16 |
| Original reattaches, copy receives correct average | **0/16** | 16/16 |
| Original reattaches, only original receives correct average | **0/16** | 16/16 |
| Incorrect average | 0/16 | 0/16 |
| Collision with current protection | 0/16 | 0/16 |
| Incorrect average after reattachment | 0/16 | 0/16 |

At initialization, v40 also refused all 16 rounded-average cases and all 16 cases with a correct order average and an independently unavailable attachment average.

These are reachable through asynchronous availability and independent representations of correct data. Their frequency on the installed provider remains undetermined.

#### Correction A — Compare independently proven averages

Replace the body of `HistoryMatch()` at 344–345.

```csharp
return SameExecutionOrder(a, b, firstOco,
    (a.Average == 0 || ProvenAverage(a)) &&
    (ProvenAverage(b) ||
     (b.Average == 0 &&
      !object.ReferenceEquals(a.Order, b.Order))));
```

This retains exact single-micro verification, the existing weighted-price tolerance and rejection of a previously established nonzero average disappearing on the same object.

#### Correction B — Verify enrichment against established identity

In `PriorLink()`, replace 698–711 with

```csharp
var retained = priorExec[id].Item5.Order;

if (retained == null)
    return false;

if (!initialExec.TryGetValue(id, out var first) ||
    first.Item3 == null)
    return false;

return (frozen == null ||
        HistoryMatch(frozen, a, true)) &&
    LinkAgrees(first.Item3,
        new OrderObservation(retained)) &&
    LinkAgrees(first.Item3, a);
```

Keep the preceding null-order and direct matching branches.

Both representations must independently match established historical evidence. The existing `LinkAgrees()` checks continue to reject conflicting learned groups.

An independent replacement still cannot supply the only attachment while the retained original remains detached.

All newly demonstrated clean cases then exited and completed their expected accounting. Verified cases retired. Unverified cases retained their recovery marker and produced the commission fault.

All 46 R111 supplemental groups and 364 checks passed, including the independent replacement veto.

### 2.4 MEDIUM, with HIGH entry consequences — Idle position callbacks can miss inventory disputes

**Lines 421–486, 2515–2523 and 5459–5474.**

An idle position callback checks the position arguments, supplied position object and current account position views.

It does not inspect the order and execution inventory.

I placed the disputed inventory in the account collections during a flat position callback, then restored the previous collection before the next ordinary audit.

| Evidence during the idle callback | V40 subsequent entries |
|---|---:|
| Historical manual cancellation absent | 16/16 |
| Historical execution absent | 16/16 |
| Additional Working order present | 16/16 |
| Previously callback-only zero-fill cancellation visible and then absent | 8/8 |
| Previously callback-only verified execution visible and then absent | 8/8 |

The last two cases follow a previous retirement.

The missing or returning historical rows require only asynchronous collection visibility. An additional genuine Working order requires earlier or unrelated activity. Its appearance during a flat update can precede its execution or the account-position change.

The scheduled bar itself received a clean snapshot. This is a failure to preserve separately observable evidence.

#### Correction

Permit `IdleHistory()` to use nonblocking acquisition during a position callback.

```csharp
private bool IdleHistory(bool seed, bool immediate = false)
```

Replace the execution lock at 429 with the following structure, retaining its existing enumeration body.

```csharp
var execRows = Account.Executions;

if (!System.Threading.Monitor.TryEnter(
        execRows, immediate ? 0 : -1))
    return false;

try
{
    foreach (Execution e in execRows)
    {
        // Existing execution enumeration body.
    }
}
finally
{
    System.Threading.Monitor.Exit(execRows);
}
```

Apply the equivalent change to the order lock at 463 using `Account.Orders` and `ordRows`.

After the idle exposure check at 2522 add

```csharp
if (State == State.Realtime && liveStarted && validated &&
    !terminating && DrillOnly && !entryActive && !held &&
    stateOk && !recoveryRequired && !awaitingCash &&
    position != null && position.Instrument == Instrument)
{
    try
    {
        if (!IdleHistory(false, true))
            Hold("unexplained account history");
    }
    catch
    {
        Hold("unexplained account history");
    }
}
```

All 64 demonstrated subsequent submissions were withheld.

This patch deliberately treats unavailable inventory during an idle position callback conservatively. It can cause an unnecessary HOLD under collection contention. That trade-off requires separate installed qualification.

### 2.5 HIGH — Original execution evidence can escape subsequent active supervision

**Lines 221–224, 405–451, 717–784, 1867–1904, 2157–2158 and 4071–4076.**

R135 correctly checks original retired executions during idle history and at reservation authorization.

Two gaps remain.

#### A. The original initial historical execution is discarded

`initialExec` retains quantity, price, attachment and commission, but it does not retain the execution object.

After a matching replacement becomes the visible account execution, an amendment to the original can escape comparison.

| Evidence behind unchanged replacement | V40 |
|---|---:|
| Original historical execution price amended while idle | 16/16 entered |
| Original historical execution price amended during trade | 16/16 timed exits, all eight verified cases retired |
| Original historical commission amended while idle with verified fees | 8/8 entered |

Price and commission amendments require changed provider evidence. The independent replacement itself can be ordinary.

#### B. An original retired execution is no longer checked after the next authorization

A matching replacement can become the next reservation's frozen execution.

The original strategy execution remains available in `seenExecutions`. `CheckDrillExecutions()` subsequently compares the replacement and the current collection, while the original historical execution receives only the separate commission check.

| Original execution amended behind matching replacement | V40 |
|---|---:|
| Price changed during protective setup | 8/8 second entries |
| Price changed during second trade | 8/8 second retirements |
| Execution ID changed during second trade | 8/8 second retirements |
| Attached order quantity changed during second trade | 8/8 second retirements |
| Attachment detached during second trade | 8/8 second retirements |
| Unchanged original control | 8/8 second retirements |

The detached attachment can reflect asynchronous availability. The other amendments require inconsistent evidence.

#### Correction A — Retain original initial executions

Change both tuple declarations at 221–224 to use

```csharp
Tuple<int, double, OrderObservation, double, Execution>
```

At 444–445 initialize the fifth item.

```csharp
initialExec.Add(id, Tuple.Create(
    e.Quantity, e.Price, link, PriorFee(e), e));
```

Extend the existing historical fee comparison at 447–448.

```csharp
(initialExec.TryGetValue(id, out var seedFill) &&
 (seedFill.Item4 != PriorFee(e) ||
  (!object.ReferenceEquals(e, seedFill.Item5) &&
   seedFill.Item4 != PriorFee(seedFill.Item5))))
```

This preserves the current fee-read count when the original remains the visible execution.

#### Correction B — Recheck both generations of originals

Change the signature of `RetiredIntact()` and insert the following loop before its existing `seenExecutions` loop.

```csharp
private bool RetiredIntact(bool priorFees = true)
{
    foreach (var p in initialExec)
    {
        var e = p.Value.Item5;

        if (entryActive && priorFees &&
            priorExec.TryGetValue(p.Key, out var snap) &&
            !object.ReferenceEquals(e, snap.Item5) &&
            p.Value.Item4 != PriorFee(e))
            earlyFee = true;

        if (e.ExecutionId != p.Key ||
            !IdleFill(p.Key, e.Quantity, e.Price,
                e.Order == null ? null :
                    new OrderObservation(e.Order)))
            return false;
    }

    // Existing seenExecutions loop follows.
```

Inside the existing `seenExecutions` loop, before 409, exclude the current reservation's executions.

```csharp
if (entryActive && drillRows.ContainsKey(p.Key))
    continue;
```

Keep the existing original-execution validation and final return.

#### Correction C — Withhold authorization and commitment while preserving supervision

At 720, before iterating through `priorTerms`, add

```csharp
if (!RetiredIntact(priorFees))
{
    invalidHistory = true;
    LatchFromWorker("unexplained account history");
}
```

At 2157 extend the existing veto.

```csharp
if (type == 4 &&
    (invalidHistory || earlyFee || !HistoryComplete()))
    changed = true;
```

At 4073–4075 extend the commitment guard.

```csharp
if (pType == 4 &&
    (invalidHistory || !HistoryComplete() ||
     drillTimeConflict || earlyFee || !SameDrillSetup()))
    return false;
```

The distinction here is operationally important. A disagreement confined to an older, superseded execution object should prevent another entry or automatic accounting commitment while preserving supervision of independently established current exposure.

The experimental correction withheld all demonstrated disputed entries and retirements. The protected current micro could still receive its timed FPX, with HOLD and the recovery marker preserved.

The unchanged-original controls continued to retire.

### 2.6 HIGH — A correct retired average can still disable the second timed exit

**Lines 341–346, 386–399, 2349–2361 and 2728–2734.**

R135 handles enrichment when an original zero average subsequently becomes available.

The reverse arrangement is also possible. The original execution and managed order already supply the correct single-micro average, while an independent account order or duplicate execution still carries zero.

| Correct retirement evidence | V40 |
|---|---:|
| Managed execution has correct average, independent account row has zero | 0/8 second entries |
| Independent execution replacement retains zero | 0/8 second entries |
| Matching duplicate with zero object average while idle | 0/8 second entries |
| Same matching duplicate during second trade | **0/8 second timed FPXs** |

The database quantity, execution price, callback identity, timestamp, action and terminal count agree in these cases.

These are independent availability differences. No incorrect supplied nonzero average is required.

**Correction.** Apply §2.3 A and replace the last two conditions of `RetiredLink()` at 392–393.

```csharp
(a.Average == 0 || a.Average == f.Price) &&
HistoryMatch(row, a);
```

Retain the condition on the saved row immediately above.

```csharp
(row.Average == 0 || row.Average == f.Price) &&
```

All 24 demonstrated second-entry cases then entered. All eight second-trade cases dispatched their timed FPX and retired successfully.

The inherited incorrect-average controls continued to be refused.

### 2.7 Remaining timing and economic limitations

I would retain the existing conservative controls in the following cases.

| Limitation | Lines | Reachability |
|---|---:|---|
| Service changes after the final successful sample | 2134–2184, 5352–5415 | Ordinary asynchronous timing |
| Stop-touch latch persists after quote recovery | 5106–5108, 5274–5278 | Ordinary quote and callback timing |
| Protective execution competes with an FPX | 5352–5415 | Ordinary execution race |
| Additional or split entry debits set the possible-close indication | 3837–3858 | Provider posting sequence |
| Commission amendment during the final cash read | 3794–3809 | Changed provider evidence |
| Incorrect verified-zero fees permit intermediate gross-cash confirmation | 3977–4001, 4109–4118 | Incorrect economic configuration |
| Original attachment established at reservation later disappears | 687–691, 725–735 | Visibility loss with unresolved attribution |
| Missing protective sibling or uncertain cancellation | 4461–4499 | Ordinary delayed or incomplete delivery |

An additional unconditional service getter would relocate the final observation interval. Automatically clearing the stop-touch indication could allow an FPX to compete with an already triggered stop.

The December 15 reconciliation establishes aggregate charges of $16.92 across nine micros. It does not establish the posting sequence or exact fee attribution of the planned one-micro trade.

The planned unverified calibration remains appropriate once the necessary code corrections and installation checks are complete.

### 2.8 Experimental qualification

I compiled the cumulative §2 corrections together with the funded correction described in §3.3.

The experimental build passed the following exercises.

- Both complete callback suites, including all 360 permutations per build.
- R122, R124, R126, R128, R130, R131, R133 and R135.
- Instrumented R135.
- All 72 startup groups and 566 assertions.
- All 46 supplemental R111 groups and 364 assertions.
- The additional 550 scenario variants and 96 restart/rollover variants, including the corrected and adverse comparisons described above.
- All five evaluation file comparisons.
- All six funded v10 file comparisons.

The stricter funded correction requires the historical fixture adjustment disclosed in §3.3. The live corrections preserve the inherited callback read-count controls.

These experimental corrections were exercised against offline substitutes. They have not been compiled against installed NinjaTrader assemblies.

### 2.9 Later qualification

Keep these cases separate from the immediate single-micro decision.

| Later case | Remaining qualification |
|---|---|
| Multiple current entry executions | Weighted historical evidence, distinct aliases, partial settlement and cancellation |
| Multiple protective pairs | Surviving OCO relationships and independent quantity allocation |
| Partial FPX across distinct entry prices | Remaining lot attribution |
| Collection-monitor contention | Visibility during unsuccessful nonblocking inspection |
| Worker-lock contention | Event publication during authorization and commitment |
| Concurrent callback delivery | Mutation while reading evidence and dispatching managed requests |
| Reconnection | Incomplete replay and ambiguous ownership |
| Multiple actual competing fills | Protective, FPX and independent platform liquidation interaction |

The successful overnight 3 + 4 + 2 regression remains useful evidence for its original failure sequence. General multi-fill and multi-pair qualification remains outstanding.

## 3. `BacktestChain=true`

### 3.1 Evaluation regression

**I found no v40 change capable of altering the prescribed evaluation regression.**

I regenerated the replay bars from the local MNQ archive, independently replayed v40 and compared the resulting file hashes against the supplied v40 and v39 receipts and LF-normalized installed-v3 reference.

| Configuration | V40 | Experimental corrections |
|---|---|---|
| Baseline | Identical | Identical |
| Documented extreme | Identical | Identical |
| Archived queue | Identical | Identical |
| Maximum cash-only | Identical | Identical |
| Installation queue, both fees 1,000,000 | Identical | Identical |

Every evaluation run produced the following results.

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

The new DataLoaded identifier is reachable in historical mode. The live inventory and retirement changes remain outside evaluation accounting.

The inherited exactly-once execution assumption remains at 3161–3189. I independently reproduced the duplicate-entry limitation in both directions. Repeating the same historical one-micro execution produces ledger quantity two and suppresses the trade row after one closing execution.

The reference replay contains no such duplicate delivery. I would preserve the evaluation routine for this installation.

### 3.2 Funded v10 reference

All six independently reproduced v40 trade and payout files matched their archived v39 counterparts byte-for-byte.

| Run | Bars | Trades | Payouts | Result |
|---|---:|---:|---:|---|
| Strict through September 9, 2020 | 465,835 | 431 | 0 | COMPLETE |
| Strict through December 8, 2026 | 466,963 | 432 | 0 | FAILED at September 10, 2020 |
| Diagnostic full range | 2,670,437 | **3,163** | **45** | COMPLETE with exceptions |

I independently compared the diagnostic results with [funded_chain_v10.csv](funded_chain_v10.csv) and [funded_payouts_v10.csv](funded_payouts_v10.csv).

All 37,956 shared trade values and 180 shared payout values agreed.

The four documented historical exceptions remain unchanged.

- September 10, 2020
- September 11, 2020
- October 23, 2020
- August 29, 2025

**The strict full-range run remains incomplete.** The diagnostic output depends on the four explicit allowances.

### 3.3 Additional funded-only HIGH defect — Earlier fill averages and incomplete target evidence can escape settlement

**Lines 1404–1496, 1557–1579, 2275–2307 and 2598–2622.**

The R135 correction successfully closes all of its demonstrated cases.

Several adjoining gaps remain.

1. `RememberFundedConflicts()` rejects a nonfinite object average, but a finite, incorrect average on a Working alias reporting the full quantity is forgotten if corrected before the terminal report.
2. A nonterminal callback's supplied average can be incorrect or nonfinite without being retained for comparison.
3. An alias can temporarily supply a nonempty OCO while the stored OCO remains empty. A later different OCO can become authoritative.
4. Target type validation depends on an already established nonzero limit. A temporary Market type before the first positive limit can escape the comparison.
5. A completely unspecified target limit and Market target type can reach successful settlement.
6. Individual funded execution prices are checked for finiteness and positivity without checking the MNQ tick grid.

I exercised a simulated v10 settlement boundary with 19 completed profitable trades, $4,370 accumulated profit and a final target execution.

| Historical evidence | V40 | Experimental correction |
|---|---|---|
| Correct target | COMPLETE, $500 | COMPLETE, $500 |
| Correct preterminal full-fill average | COMPLETE, $500 | COMPLETE, $500 |
| Incorrect full-fill average on Working alias | **COMPLETE, $500** | FAILED |
| Incorrect nonterminal callback average | **COMPLETE, $500** | FAILED |
| Nonfinite nonterminal callback average | **COMPLETE, $500** | FAILED |
| Temporary OCO while stored group is empty | **COMPLETE, $500** | FAILED |
| Temporary OCO followed by a different final group | **COMPLETE, $500** | FAILED |
| Temporary Market type before first positive limit | **COMPLETE, $500** | FAILED |
| Market target with no supplied limit | **COMPLETE, $500** | FAILED |
| Off-grid execution price | **COMPLETE with payment** | FAILED |

Both directions reproduced these outcomes.

The adverse cases require contradictory or incomplete simulated historical evidence. None occurred in the reference replay.

#### Correction A — Retain cumulative and supplied average evidence

Add to `FundedOrder` beside 1001.

```csharp
public string SeenOco, SeenId;
public int HighFill;
```

Add before `RememberFundedConflicts()`.

```csharp
private void FundedFillView(FundedOrder o,
    int n, double avg)
{
    o.HighFill = Math.Max(o.HighFill, n);

    if (avg == 0) return;

    if (!Finite(avg) || avg < 0)
        o.EvidenceConflict = true;

    if (n != o.Quantity) return;

    if (o.FirstAverage == 0)
        o.FirstAverage = avg;
    else if (Math.Abs(o.FirstAverage - avg) > 1e-6)
        o.EvidenceConflict = true;
}
```

After 2276 add

```csharp
FundedFillView(item, filled, averageFillPrice);
```

Inside the alias loop after 1449 add

```csharp
FundedFillView(o, a.Filled, a.AverageFillPrice);

if (!string.IsNullOrEmpty(a.OrderId))
{
    if (o.SeenId == null)
        o.SeenId = a.OrderId;
    else if (o.SeenId != a.OrderId)
        o.EvidenceConflict = true;
}

if (!string.IsNullOrEmpty(a.Oco))
{
    if (o.SeenOco == null)
        o.SeenOco = a.Oco;
    else if (o.SeenOco != a.Oco)
        o.EvidenceConflict = true;
}

if (o.Name == "Profit target" &&
    a.OrderType != OrderType.Limit)
    o.EvidenceConflict = true;
```

The full-quantity restriction avoids treating a legitimate partial weighted average as the completed average.

#### Correction B — Require final target evidence and valid execution prices

Extend the settlement predicate at 1564.

```csharp
!o.Settled || o.EvidenceConflict ||
o.HighFill > o.Executed ||
(o.SeenOco != null && o.SeenOco != o.Oco) ||
(o.SeenId != null && o.SeenId != o.Id) ||
(o.Name == "Profit target" &&
 o.Executed > 0 && o.Limit <= 0) ||
```

Before adding the execution value at 2608, add

```csharp
if (price % TickSize != 0)
    item.EvidenceConflict = true;
```

Retain the existing terminal, worst-price and late-limit checks.

The experimental correction withheld the newly disputed simulated payments and preserved the clean controls and all six funded v10 historical reference files.

#### Harness qualification

The stricter target requirement exposed 11 inherited clean controls whose stub-created targets default to `OrderType.Market` with no limit.

These comprise three cases in the complete callback suite and eight cases across R126, R128 and R130.

For successful historical target fixtures, establish the intended executable target before reporting it or making an alias.

```csharp
target.OrderType = OrderType.Limit;
target.LimitPrice = px;
```

I applied this adjustment only inside the experimental in-memory harness. The existing callback sequences and assertions then passed. Keep the original Market/zero-limit input as an explicit adverse historical control.

This funded correction should precede unrestricted funded historical qualification. It does not block the evaluation DEMO exercises.

### 3.4 Inherited funded MEDIUM defect

**Lines 1732–1742 and 2592–2593.**

A synchronous historical execution inside the managed exit call can precede binding of `fundedFpx`.

I reproduced the conservative refusal through the inherited historical controls.

A future funded correction should support provisional binding followed by mandatory reconciliation with the managed return if the installed Analyzer exhibits this ordering.

## 4. Installation decisions

These decisions cover strategy code alone.

| Activity | Unmodified v40 | Required first |
|---|---|---|
| **Evaluation regressions** | **YES** | No strategy correction required for the prescribed comparisons. |
| **Supervised flat-account tests** | **YES, conditional** | Empty schedule, fixed DrillOnly, independent inventory, position, service and cash verification, advancing audits and external confirmation of saved dates. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.5, including the original initial-execution checks. Install and qualify the identified successor on its own regressions and flat tests. |
| **Ordinary supervised one-micro observations** | **NO** | Correct §§2.1–2.6, then complete calibration, stopped reconciliation and independent verification of single-micro economics. |

**V40 is preferable to v39 for the next installation.**

It closes every demonstrated R135 case, improves legitimate historical enrichment handling and preserves the prescribed historical results.

### 4.1 Flat-account qualification

With fixed `DrillOnly=true` and empty `DrillTimes`, the reviewed configuration grants no authored entry authority.

The remaining reconciliation and inventory defects can compromise qualification evidence even with zero authored exposure.

For this DEMO account require:

- Independently confirmed starting cash of **$50,565.08**.
- Nine historical orders and five executions, including the zero-fill manual cancellation.
- The original 3 + 4 + 2 entry and 1 + 8 exit quantities and prices.
- Flat positions and no working orders across the dedicated account.
- Both order and price services connected throughout reconciliation.
- Confirmation that the previous `FastPass50K` instance is disabled.
- Correct loaded module, namespace, class, strategy name and new state folder.
- Two advancing successful audits following reconciliation and again after rollover.
- Successful manual handoff, shutdown and restart qualification.

For the Wednesday evening reopen, the expected reconciled trading date is **December 17, 2026**.

Preserve the old class and its files as evidence. Separate state folders provide separate locks, so external confirmation of cross-class exclusivity remains necessary.

### 4.2 Startup connection handling

The two December 15 records establish Connecting / Connecting notifications approximately 5.052 and 5.003 seconds after watchdog startup.

They do not establish contemporaneous live service values.

V40 preserves the first-timer check at 5615–5646 and the empty-schedule-only deferral at 5719–5724.

**No scheduled-start exemption is justified by the supplied evidence.**

Preserve Wednesday's installed v33 observations as separate evidence. Any subsequent startup-policy decision should use the captured notification and contemporaneous service values.

The scheduled calibration continues to require its own clean startup, completed first-timer check, connected services, advancing successful audits and no intervening HOLD or ownership fault.

### 4.3 Calibration configuration

The proposed configuration remains appropriate for a corrected, independently qualified successor.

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

I recommend `FastEval50K v41` in both identifying messages for the corrected successor.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at 5325–5328.

V40 records attempts at 5400–5411 before entering the managed API at 5414–5415. Null and throwing submissions consume attempts.

The exhaustion notice at 2482–2484 remains unchanged.

### 5.1 Defect-by-defect consequences

| Remaining defect or limitation | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Position changes during reconciliation | Saved date advances against a nonflat view | Subsequent entry alongside unrecognized exposure if the discrepancy disappears |
| §2.1 Service changes during reconciliation | Successful-looking reconciliation during unavailable service | Subsequent authorization following an unobserved interruption |
| §2.2 Historical Market OCO collision | Conflicting group attribution accepted | Unrecognized surviving protection or competing execution |
| §2.2 Unattached execution masks aggregate deficit | Incorrect flat qualification evidence | Scheduled authorization remains blocked by the missing initial link |
| §2.2 Consistently incomplete historical inventory | Incorrect transaction history accepted | Another micro if earlier exposure is also unrecognized |
| §2.3 Weighted-average representation difference | Unnecessary HOLD or permanent FPX veto | Original micro survives its ten-minute deadline |
| §2.3 Independent OCO enrichment | Timed FPX withheld | Continued exposure until protective or independent action |
| §2.3 Independent enrichment after reattachment | Correct evidence blocks the timed exit | Original micro remains open, potentially without effective protection |
| §2.4 Missing historical row during idle callback | A later reservation proceeds against disputed history | Additional exposure if the earlier settlement proves unreliable |
| §2.4 Working order visible only during idle callback | Subsequent entry despite observable unresolved activity | Earlier order can execute alongside the new micro |
| §2.4 Returning callback-only retired inventory | Newly observed historical evidence disappears without preventing another reservation | Additional activity against incomplete history |
| §2.5 Amended initial execution | Entry or verified retirement despite contradictory historical evidence | Later activity against an incorrectly reconciled account |
| §2.5 Amended initial commission | Incorrectly accepted verified historical economics | Subsequent reservations against an unreliable balance |
| §2.5 Original retired execution amended during setup | Second submission despite contradictory prior evidence | Additional micro against unresolved previous activity |
| §2.5 Original retired execution amended during second trade | Second marker clears despite disputed history | A further reservation against unreliable history |
| §2.6 Correct independent retired average while idle | Unnecessary HOLD | Lost observation opportunity |
| §2.6 Correct independent retired average during second trade | Ownership loss or permanent FPX veto | Second micro survives its deadline |
| §2.7 Service loss after sampling | Submission or commitment before notification | Surviving exposure, uncertain cancellation or competing liquidation |
| §2.7 Conservative stop-touch latch | Timed FPX withheld after quote recovery | Surviving micro under unresolved protective disposition |
| §2.7 Additional entry cash postings | Possible-close indication blocks FPX | Original micro remains open |
| §2.7 Late commission amendment or incorrect verified zero | Premature verified commitment | Subsequent activity against an unreliable balance |
| §2.7 Lost original attachment or unresolved sibling | Authored exit withheld | Surviving exposure pending independent reconciliation |
| §2.7 Competing protective execution | Protective leg and FPX both execute | Reversal by one micro with functioning OCO and reliable refusal evidence |

An omitted historical row, an amended observation or a representation difference alone does not create an additional execution. The larger exposure outcomes require the associated additional event.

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

V40 correctly implements R135 and is the preferable installation candidate for evaluation regressions and conditional supervised flat-account tests.

**Required before the first calibration**

- §2.1 — Repeat exposure and service verification during reconciliation.
- §2.2 — Validate learned historical Market groups and unexplained aggregate fill deficits.
- §2.3 — Recognize independently proven averages and consistent enrichment across original and replacement attachments.
- §2.4 — Preserve inventory disputes observable during idle position callbacks.
- §2.5 — Retain and recheck original execution evidence through authorization and commitment while preserving current exposure supervision.

**Additionally required before ordinary observations**

- §2.6 — Recognize independently unavailable retired averages when the supplied evidence otherwise agrees.
- Successful supervised calibration, stopped reconciliation and independent verification of single-micro fee postings.

The additional funded-only HIGH correction in §3.3 should precede unrestricted funded historical qualification. The inherited funded MEDIUM refusal remains separate.

**RESULT: READY FOR DRILLS AFTER FIXES**