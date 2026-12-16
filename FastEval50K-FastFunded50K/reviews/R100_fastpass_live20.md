# R100 — FastPass50K v23 twentieth live-mode review

**Install v23 for the evaluation regressions and flat-account tests. Withhold the first calibration trade pending the corrections in §§3.1–3.5 below. Complete §3.6 before ordinary verified observations.**

All six R99 corrections were applied correctly. The FPX ceiling remains effective. The historical evaluation regression is intact.

I found additional one-micro cases in which evidence of a possible fill, cancellation, closing transaction or inconsistent execution can escape the decision checks. Several require inconsistent or transient provider observations. Their actual frequency on the Simulation connection is unknown.

I worked read-only, offline and without other agents. Compilation, simulated file operations, additional callback experiments and historical replays used anonymous memory. I changed no workspace files.

All strategy line numbers refer to [FastPass50K_v23.cs](FastPass50K_v23.cs).

## 1. Verification of the delivered corrections

### 1.1 Source identity

| Evidence | Independent result |
|---|---|
| V23 source SHA-256 | `5cfafbaa4382867e54174ae0e15decc22fa2b75ebd7114d053339dcea257c2a9` |
| `compile_SHA256SUMS` | **Exact match** |
| V22 source SHA-256 | Matches R99's reviewed digest |
| Supplied diff | Byte-for-byte match |
| NT 8.1.9.1 compiler receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 29 unchanged |
| Durable record | Format 9, unchanged |
| Harness archive integrity | Passed |
| Inherited harness inputs | Match the v22 archive |

The `1B10BD7E…` digest in [compile_receipt.txt](compile_receipt.txt) identifies the installed DLL. The separate compiler-input digest matches the exact v23 source under review.

The receipt supersedes the outstanding installed-compilation qualification in `CHANGES.md` and `ANALYZER.md`. Verification of the subsequently loaded build remains necessary.

### 1.2 Applied corrections

I reconstructed v23 from the untouched v22 source and the 27 C# blocks in R99 §3, including movement of the existing cash veto. Every byte after the six header lines matches.

| R99 correction | Disposition | V23 lines |
|---|---|---|
| §3.1 Entry evidence and earlier entry identity | **Applied correctly** | 102–104, 1042–1043, 1887, 2808–2809, 3130–3150, 3283–3288 |
| §3.2 Position regression before ledger alignment | **Applied correctly** | 1452–1454, 3007–3016 |
| §3.3 Cached cash, debit bounds and final quote ordering | **Applied correctly** | 2593–2640, 2824, 3701–3706, 3775 |
| §3.4 Protective cancellation evidence and earlier references | **Applied correctly** | 3203–3209, 3378–3380, 3422–3427 |
| §3.5 Preliminary aliases, attached orders and callback execution validation | **Applied correctly** | 140–148, 197–225, 1099, 1536–1551, 1582–1595 |
| §3.6 Settlement revalidation after the final fee inspection | **Applied correctly** | 2554–2574 |

I found no unauthorized strategy change.

### 1.3 Independent qualification

| Test | Result |
|---|---:|
| Delivered-source ordinary suite | **6,055 groups, 43,988 checks, zero failures** |
| Delivered-source instrumented suite | **6,093 groups, 44,155 checks, zero failures** |
| Bracket permutations | 360 per build |
| R99 groups | All 824 passed per build |
| Overnight groups | All 32 passed per build |
| Delivered-source evaluation replays | Four exact matches |
| Experimentally corrected ordinary suite | 6,055 groups passed |
| Experimentally corrected instrumented suite | 6,093 groups passed |
| Experimentally corrected evaluation replays | Four exact matches |
| Additional adverse decisions prevented | **476** |

Both delivered-source callback logs and both experimentally corrected callback logs matched their archived receipts byte for byte.

The experimental corrections below compiled together under C# 7.3 with warnings treated as errors against the simulated API. They have not been compiled against the installed NT assemblies.

## 2. FPX ceiling and additional findings

The independent FPX limit at 3668–3671 remains sound.

- Each authored FPX has positive `Requested`.
- The request is recorded at 3715–3719 before managed submission.
- `pex` prevents an outstanding request from being duplicated.
- Null and throwing submissions consume an attempt.
- The refusal interval remains 30 seconds.
- The second-refusal exhaustion notice remains effective.
- Retirement clears the collection at 2859.

I found no alternative live FPX submission bypassing the ceiling.

### Additional one-micro experiments

These experiments used scheduled drills, one reserved micro, one intended protective pair and no collection contention. Some stopped at the disputed cancellation or retirement before delivery of the delayed genuine entry execution.

| Finding | V23 premature FPXs | V23 unsafe cancellations | V23 premature retirements | Corrected |
|---|---:|---:|---:|---:|
| §3.1 Entry decisions | 0 | 72 | 32 | 0 |
| §3.2 Position observations | 64 | 0 | 0 | 0 |
| §3.3 Cash evidence | 36 | 0 | 0 | 0 |
| §3.4 Protective and FPX observations | 80 | 0 | 0 | 0 |
| §3.5 Execution evidence and fill averages | 112 | 0 | 72 | 0 |
| §3.6 Terminal protection prices | 0 | 0 | 8 | 0 |
| **Total** | **292** | **72** | **112** | **0** |

The additional experiments include adverse variants, clean controls, recovery controls and startup-history tests. The table counts distinct adverse parameter combinations, excluding repeated demonstrations during recovery testing.

These counts are evidence of reachable decisions. They are not estimates of incident frequency or predictions of actual competing fills.

## 3. Remaining one-micro defects and C# 7.3 corrections

The following corrections are cumulative.

### 3.1 HIGH — Entry cancellation and zero-fill retirement can still use incomplete evidence

**Lines 1867–1915, 3473–3490, 3775–3809 and 3852–3858.**

Three related gaps remain.

1. `RequestEntryCancellation()` refreshes orders and executions after acquiring the gate. It does not refresh cash or position evidence there.
2. During synchronous entry submission, `SafeWatch()` inspects closing orders without sampling cash or position properties.
3. The current entry identity check permits an empty ID when no ID has been established. A whitespace ID can itself become established.

I reproduced the following.

| Observation | V23 | Corrected |
|---|---:|---:|
| Cached entry debit appears during the 30-second alarm log | 16 cancellations | 0 |
| Invalid cached cash at cancellation | 16 cancellations | 0 |
| Empty or whitespace entry ID | 32 cancellations | 0 |
| Entry debit appears and disappears inside synchronous submission | 8 cancellations | 0 |
| Whitespace-ID entry reports Cancelled 0 | 16 retirements | 0 |
| Transient cash or position evidence during synchronous submission, followed by Cancelled 0 | 16 retirements | 0 |

The last case is significant. The strategy was given an opportunity to inspect the account while evidence of exposure existed. It subsequently accepted the zero-fill outcome.

**Correction**

Immediately before 1874, inside the existing gate:

```csharp
if (pType == 4 &&
    (DrillCashVeto() || !ExposureAgrees(true) ||
     string.IsNullOrWhiteSpace(entryOrder.OrderId)))
    return;
```

Replace 1887:

```csharp
(drillInvalidEvent || EntryEvidencePending() ||
 BadOlderEntry() || filledQty >= pN ||
```

Replace 3477:

```csharp
(BadDrillEntry(h) ||
 (filledQty == 0 && string.IsNullOrWhiteSpace(h.Id)) ||
```

Replace 3857 with the following block, retaining the existing condition at 3856:

```csharp
{
    if (pType == 4)
    {
        DrillCashVeto();
        CaptureDrillViews();
    }
    ClosingReady(filledQty - exitQty, out inspect, out accounted);
}
```

`CaptureDrillViews()` and `drillInvalidEvent` are supplied below.

The corrected clean Working entry remained cancellable. An initially blank ID subsequently established by a genuine callback also permitted cancellation and retirement.

### 3.2 HIGH — An open position callback can conceal a contrary position property

**Lines 1445–1459, 2981–3029 and 3754–3805.**

R99 correctly remembers regressions in previously established position views.

However, the callback path only establishes the strategy bit when the callback and current property agree. It does not process a disagreement using the same regression rules.

I reproduced this sequence.

1. The entry execution is applied and the three open views agree.
2. An open position callback arrives.
3. The strategy property already shows flat.
4. The callback code reads the property but does not retain the discrepancy.
5. The open property returns before the next ordinary audit.
6. V23 submits the timed FPX.

| Observation | V23 timed FPX | Corrected |
|---|---:|---:|
| Strategy property flat during open callback | 16 | 0 |
| Opposite strategy position during open callback | 16 | 0 |
| Direct account position disappears during open callback | 16 | 0 |
| Flat properties at audit entry restored during commission inspection | 16 | 0 |

**Correction**

Replace the declaration at 2981 with the following, keeping the existing method body following it.

```csharp
private void CaptureDrillViews()
{
    if (!entryActive || pType != 4 || exitQty != 0) return;

    try { ReadExposure(true, true); }
    catch { closeHint = drillPositionSeen = true; }
}

private bool ExposureAgrees(bool immediate = false)
{
    return ReadExposure(immediate, false);
}

private bool ReadExposure(bool immediate, bool captureOnly)
```

Immediately before 3019, after the existing `openViews` processing:

```csharp
if (captureOnly) return agree;
```

Replace 1452–1454:

```csharp
if (q == pSide) CaptureDrillViews();
```

Immediately after 3754:

```csharp
CaptureDrillViews();
```

This shares the existing three-view regression calculation without starting discrepancy timers or issuing ordinary exposure diagnostics during the extra observation.

The original initial-lag and staggered-delivery controls passed.

### 3.3 HIGH — Invalid cash events and a first large calibration debit can permit FPX

**Lines 2590–2661, 3702–3706 and 3775.**

There are two distinct problems.

#### A. Invalid account events

`CashUpdate()` records invalid cash in `invalidCashSequence`, but `ObserveDrillCash()` immediately returns for invalid values.

The invalid sequence is subsequently considered for zero-fill confirmation. It does not veto an FPX against an otherwise valid cached balance.

I supplied zero and NaN USD CashValue events while retaining the previous valid cache.

V23 submitted all 32 timed FPXs.

#### B. The first calibration debit

R99 expressly retained this qualification boundary. The newly reconciled DEMO history provides an opportunity to narrow it.

With both fee settings at −1, the first negative cash movement has no magnitude bound at 2602–2603.

I reproduced a stop execution whose complete cash posting arrived before the strategy received the delayed closing execution or updated positions. There had been no separately observed entry debit.

For the planned account, the equivalent arithmetic is

- Starting cash of $50,565.08.
- One 40-tick MNQ stop loss of $20 gross.
- Charges of $1.88.
- Final cash of $50,543.20.

The first observed debit is $21.88.

V23 treats that observation as potentially an entry debit and submits FPX while the other views still show the open micro. All four unverified stop variants reproduced this. The verified controls correctly withheld FPX.

**Correction**

Replace 103:

```csharp
private volatile bool drillMoneySeen, drillInvalidEvent;
```

Reset beside 1042 inside the existing cash lock:

```csharp
drillInvalidEvent = false;
```

Immediately before 2654:

```csharp
drillInvalidEvent = !ValidCash(value);
```

Replace 2634:

```csharp
if (!ValidCash(cached) || drillInvalidEvent)
```

Replace 3706:

```csharp
(pType == 4 && (closeHint || drillInvalidEvent)) ||
```

After computing `maxDebit` at 2596–2597:

```csharp
if (pType == 4 && VerifiedRoundTurn < 0)
    maxDebit = 1.88;
```

**The $1.88 threshold is my proposed DEMO-specific calibration precaution.** It uses the previously observed entire round-turn charge as a conservative entry-debit limit. It does not establish the new trade's fees, change the booking calculation or authorize automatic calibration retirement.

Keep both fee properties at −1 for calibration.

A first debit inside that threshold can still be ambiguous. A genuinely different posting model can cause a conservative exit veto requiring independent intervention.

The corrected tests accepted a subsequent valid cash event following an invalid event, with ordinary HOLD still latched. The inherited lagging-cache controls also passed.

### 3.4 HIGH — Protective callback cancellation evidence and contradictory FPX account evidence can disappear

**Lines 1375–1429, 3181–3229 and 3410–3451.**

R99 §3.4 correctly captures protective cancellation evidence from account rows and earlier mutable references.

The independent callback arguments remain a gap.

A protective callback can report `CancelPending`, `CancelSubmitted` or `Unknown` although the mutable `Order` object already shows Working. A later Working callback replaces `c.State`. No retained cancellation observation necessarily remains.

| Observation | V23 premature FPX | Corrected |
|---|---:|---:|
| Callback-only CancelPending followed by Working | 16 | 0 |
| Callback-only CancelSubmitted followed by Working | 16 | 0 |
| Callback-only Unknown followed by Working | 16 | 0 |
| Earlier protective reference remains Working after both cancellations, terminal account row disappears | 16 | 0 |
| Independent FPX account row shows Rejected after Cancelled 0, then disappears during a fee read | 16 retries | 0 |

The Unknown case already sets ordinary HOLD. That HOLD permits risk-reducing exits, so it does not prevent the demonstrated FPX.

**Correction**

Immediately after 1375:

```csharp
if (drill &&
    (VetoCancel(orderState) || VetoCancel(atCallback.State)))
    ObserveUnbound(
        new OrderObservation(atCallback, quantity, stopPrice,
            limitPrice, atCallback.Type, orderState, filled),
        true);
```

Immediately after 3181, before adding the independent account rows:

```csharp
int accountStart = list.Count;
```

Replace 3195–3196:

```csharp
for (int i = 0; i < list.Count; ++i)
{
    var a = list[i];
```

Replace 3203, retaining the existing continuation beginning at 3204:

```csharp
if (((a.Name == "Stop loss" || a.Name == "Profit target") ||
     (i >= accountStart && Terminal(a.State) &&
      closes.Exists(c =>
          c.Requested > 0 && c.Name == a.Name))) &&
```

Replace 3217:

```csharp
(c.Requested > 0 || c.Bracket) &&
```

The account-row distinction is intentional. It preserves the inherited R98 control in which a corrected independent FPX return can legitimately restore retry eligibility.

The corrected strategy also accepts matching terminal account evidence for stale same-ID protective references. A genuinely executed sibling can still complete the expected calibration HOLD or verified retirement.

### 3.5 HIGH — Execution-order terms, duplicate callback objects and fill averages can escape validation

**Lines 143–152, 182–232, 1332–1357, 1536–1579 and 1642–1648.**

R99 §3.5 correctly retains additional preliminary order IDs and validates first callback execution objects.

The following cases remain.

- Two preliminary observations use the same execution ID and order ID, but the second has a different order type or quantity.
- A duplicate callback supplies the same execution arguments but an independently conflicting execution object.
- A replacement execution carries an attached order reporting Cancelled 0 despite the execution itself establishing a fill.
- A closing execution carries a conflicting protective OCO, quantity or order type.
- A nonzero terminal fill average disagrees with the sole execution price.

The last condition is particularly straightforward for one micro. There is no multi-fill averaging ambiguity.

| Observation | V23 premature FPX | V23 premature retirement | Corrected |
|---|---:|---:|---:|
| Same-ID preliminary entry changes type or quantity | 32 | 0 | 0 |
| Duplicate callback object changes price or entry type | 32 | 0 | 0 |
| Replacement entry execution attached to Cancelled 0 | 16 | 0 | 0 |
| Entry average disagrees with execution | 32 | 0 | 0 |
| Closing execution replacement has conflicting OCO, type, quantity or terminal state | 0 | 32 | 0 |
| Second preliminary closing order changes OCO, type or quantity | 0 | 24 | 0 |
| Closing average disagrees with execution | 0 | 16 | 0 |

**Correction**

Add before 140:

```csharp
private readonly Dictionary<string, double> drillAverages =
    new Dictionary<string, double>();
```

Clear beside 1098:

```csharp
drillAverages.Clear();
```

Replace 272:

```csharp
public readonly double Stop, Limit, Average;
```

Add inside the original `OrderObservation(Order o)` constructor before 279:

```csharp
Average = o.AverageFillPrice;
```

Immediately before 1332:

```csharp
if (pType == 4 && filled == 1 && averageFillPrice != 0)
{
    double old;
    if (drillAverages.TryGetValue(atCallback.Name, out old) &&
        old != averageFillPrice)
        drillPrices[""] = double.NaN;
    else
        drillAverages[atCallback.Name] = averageFillPrice;
}
```

Replace `RowMatches()` at 143–153 with these three methods:

```csharp
private static bool SameExecutionOrder(
    OrderObservation a, OrderObservation b)
{
    return a.Id == b.Id && a.Oco == b.Oco &&
        a.Name == b.Name && a.Instrument == b.Instrument &&
        a.Signal == b.Signal && a.Action == b.Action &&
        a.Quantity == b.Quantity && a.Filled == b.Filled &&
        a.State == b.State && a.Average.Equals(b.Average) &&
        SameTerms(a, b);
}

private void KeepExecutionOrder(string id, Order o)
{
    if (seenExecutions.ContainsKey(id)) return;

    var a = new OrderObservation(o);

    if (!drillRows.TryGetValue(id, out var first))
        drillRows.Add(id, a);
    else if (!SameExecutionOrder(first, a) &&
        !earlyAliases.Exists(x =>
            x.Item1 == id && SameExecutionOrder(x.Item2, a)))
        earlyAliases.Add(Tuple.Create(id, a));
}

private bool RowMatches(OrderObservation a, ExecutionStamp s)
{
    if (a.Instrument != Instrument || a.Name != s.Name ||
        a.Signal != s.Signal || a.Action != s.Action ||
        string.IsNullOrWhiteSpace(a.Id) || a.Quantity != 1 ||
        (Terminal(a.State) && a.Filled != s.Quantity) ||
        (a.Average != 0 && a.Average != s.Price) ||
        (drillAverages.TryGetValue(s.Name, out var avg) &&
         avg != s.Price))
        return false;

    if (a.Name == entryName)
        return !BadDrillEntry(a) &&
            (!Terminal(a.State) ||
             !entryTerminalState.HasValue ||
             entryTerminalState == a.State) &&
            (a.Id == s.ObjectId ||
             a.Id == s.CallbackOrderId ||
             entryIds.Contains(a.Id));

    return closes.Exists(c =>
        c.Name == a.Name && c.Ids.Contains(a.Id) &&
        !BadLeg(c, a) && !DrillLegConflict(c, a) &&
        (!Terminal(a.State) || !c.Settled ||
         c.State == a.State));
}
```

Replace 195–201:

```csharp
KeepExecutionOrder(id, o);
```

Replace 1540–1541:

```csharp
KeepExecutionOrder(executionId, o);
```

Immediately before 1536, following `FreezeCloseFills()`:

```csharp
ExecutionStamp duplicate;
if (pType == 4 && entryActive && o != null &&
    !string.IsNullOrWhiteSpace(executionId) &&
    drillRows.ContainsKey(executionId) &&
    seenExecutions.TryGetValue(executionId, out duplicate) &&
    (execution.ExecutionId != executionId ||
     execution.Quantity != quantity ||
     execution.Price != price ||
     !RowMatches(new OrderObservation(o), duplicate)))
    drillPrices[executionId] = double.NaN;
```

The corrected controls accepted genuine duplicate callbacks, valid replacement execution rows, matching nonzero averages and independently proven preliminary aliases.

This correction relies on the scheduled one-micro restriction. The average dictionary keyed by order name would require a different design for multiple protective pairs.

### 3.6 HIGH for verified observations — Terminal protection can be validated against its own changed price

**Lines 1376–1408, 3434–3451, 3543–3555 and 3812–3819.**

The final fee-read correction works as proposed.

There is a separate settlement issue.

`c.DrillTerms` is replaced by `c.TerminalLeg` when the terminal callback arrives. The account row and managed handle can agree with those new terms even though they differ from the original authored bracket.

While exposure remains, `ProtectionSafe()` compares active protection with the expected lot prices. Once the closing execution has been applied and remaining exposure is zero, that check is bypassed.

I changed the terminal stop or target order price by one tick, supplied consistent terminal copies, reconciled the actual closing execution and posted the correct illustrative cash.

V23 retired all eight verified variants.

This concerns the actual **order price**. Ordinary stop execution slippage and target price improvement remain permissible.

**Correction**

Inside the settled branch immediately before 3436:

```csharp
if (pType == 4 && c.Bracket &&
    remaining == 0 && filledQty == 1 &&
    (c.TerminalLeg == null || lots.Count != 1 ||
     !(c.Name == "Stop loss"
        ? AtPrice(c.TerminalLeg.Stop, lots[0].Stop)
        : AtPrice(c.TerminalLeg.Limit, lots[0].Target))))
    wait = "unexpected terminal protection price";
```

The corrected controls accepted the original protective prices and valid execution prices.

The planned unverified filled calibration already cannot automatically retire. This particular correction becomes mandatory before verified observations.

## 4. Worst outcomes on the simulated DEMO account

The following assumes one original micro, one intended protective pair, the existing two-request FPX ceiling and no unrelated liquidation activity.

| Defect | Worst credible immediate outcome | Conditional larger consequence |
|---|---|---|
| **3.1 Entry evidence and identity** | A reservation retires as zero-fill while one unrecognized micro remains open. A redundant cancellation can also disrupt recovery. | A later reservation could add exposure if the earlier exposure remains invisible. |
| **3.2 Position regression** | A completed protective close is followed by an FPX, leaving one reversed micro. | Two reversed micros if both FPXs execute alongside the protective close. |
| **3.3 Cash evidence** | A completed stop posting or invalid cash event fails to prevent a competing exit. The account can reverse and calibration evidence becomes unreliable. | Two reversed micros under the same competing-fill assumptions. |
| **3.4 Protective and FPX observations** | An FPX competes with unresolved protection, or a retry competes with an earlier apparently refused FPX. | Two reversed micros with functioning OCO and both FPXs executing. |
| **3.5 Execution evidence and averages** | An incorrect exposure or fill price is accepted. A competing close can reverse the account, or a verified record can be installed against contradictory execution evidence. | Two reversed micros from competing exits. Incorrect retirement can also affect later reservations. |
| **3.6 Terminal protection price** | The marker clears despite a bracket-price discrepancy. A drill with different effective protection can be counted as a valid observation. | Incorrect risk measurements and misleading subsequent accounting. This defect alone does not submit an additional order. |

### Reversal arithmetic

For an original long micro:

| Closing executions | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective execution and one FPX | −1 |
| One protective execution and both FPXs | **−2** |
| Both protective legs and both FPXs, if OCO also fails | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reporting, only one FPX of the two can actually execute. Under that condition and functioning OCO, the competing-exit consequence is at most one reversed micro.

The configured stop represents $20 gross movement on the original micro. It does not cap the loss on a subsequently reversed, unprotected position.

Exhaustion can also leave the original micro exposed indefinitely pending protective execution or independent intervention. The notice does not itself liquidate the account.

I demonstrated strategy decisions against simulated services. I did not demonstrate competing fills on the actual NT Simulation service.

Under the stipulated dedicated Simulation DEMO configuration, these are simulated exposure, measurement and recovery risks. I found no demonstrated route to real-money trading.

## 5. `BacktestChain=true`

**No evaluation-engine correction is required.**

I found no v23 change reachable through the supported historical evaluation path that changes its regression.

| Changed region | Historical evaluation effect |
|---|---|
| New fields and alias collection | Initialization only |
| Reservation preparation | Live branch selected at 891 |
| Order evidence | Historical order callback returns at 1303 |
| Position observations | Historical position callback returns at 1443 |
| Execution validation | Historical execution callback returns at 1528 |
| Cash and durable state | Live-only services |
| Protective supervision and FPX | Live watchdog, rejected in chain mode at 3847 |
| Historical `ExitPosition()` | Unchanged |
| Historical execution accounting | Unchanged |

Realtime chain mode remains refused at 515–518.

### Independent full evaluation replay

I replayed the local MNQ cache using the supplied driver under simulated services, covering **2,670,437 primary bars and 1,965 trading dates**.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V23 baseline | 3,853 | 2,368 | 958 | 0 |
| V23 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V23 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V23 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four runs | 3,853 each | 2,368 | 958 | 0 |

Every replay reproduced the ten session-end entry cancellations.

The normalized complete CSV SHA-256 remained:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared the four archived v23 CSVs with the installed-v3 archive.

The inherited funded Analyzer limitations remain separate, including cancelled FPX identity reuse, synchronous execution before managed-return confirmation and the strict coverage failure on 10 September 2020.

## 6. Later qualification

The following cases remain outside the one-micro findings above.

| Case | Remaining qualification |
|---|---|
| Multiple entry executions | Partial-fill reconciliation, cancellation of actual remainders and cumulative average validation |
| Multiple protective pairs | OCO identity, legitimate replacements and per-pair execution evidence |
| Partial FPX across different entry prices | Residual lot attribution |
| Collection contention | Preservation of observations when collection monitors cannot be acquired |
| Worker-lock behavior | `CommitReady()` now calls `BadOlderEntry()`, which can inspect NT order properties inside the final worker locks at 2569–2574 |
| Provider reconnect | Actual replay completeness, amendments and independent recovery |
| Connection identity changes after entry | Requalification of exit and cancellation authority if the bound Simulation configuration changes |
| Competing fills | Actual Simulation acceptance, OCO enforcement and reversal recovery |

The last connection case is outside tonight's stipulated fixed configuration. In an additional experiment, changing the connection option name after entry did not prevent a timed exit. `Connected()` checks the bound account and connection references and connection statuses. It does not repeat the Simulation name authorization for exits.

All 32 inherited overnight groups passed in both delivered-source builds. The actual overnight account history has now also been reconciled.

I would preserve the existing clean target-touch recovery behavior, the FPX ceiling and the exhaustion notice.

The additional checks cannot establish an atomic provider snapshot. There will always be an interval between the final provider observation and submission.

## 7. Installation and rehearsal evidence

### 7.1 Current staging

I rechecked the installation material at the end of the review. The staging changed during the review and now correctly selects v23.

| File | Finding |
|---|---|
| `../install_1215/target.env` | Correct v23 digest and distinguishing text |
| `../src/FastPass50K.cs` | Exact v23 source digest |
| `FastPass50K_v3_installed.cs` | Matches the installer's expected previous source |
| `../install_1215/12_reconcile.txt` | Identical to the supplied reconciliation receipt |
| `../install_1215/01b_check_after_remove.txt` | 270 rows, zero DEMO FastPass50K rows, no enabled accounts |
| Both v18 rehearsal templates | Match the adjacent operational copies |
| `../rehearsal/row_setup.sh` | Substitutes and checks all three template placeholders |

**The source-staging prerequisite identified in R99 has been satisfied for v23.**

If v23 is installed first and a corrected build follows, update the installer's previous-source guard at lines 20 and 53. It presently accepts the v3 digest or the selected new digest. An intervening installed v23 would otherwise cause the subsequent replacement to be refused.

Preserve the source and build evidence for both installations.

### 7.2 DEMO reconciliation

I accept the supplied v3 reconciliation for establishing the new rehearsal baseline.

| Evidence | Result |
|---|---:|
| Entry executions | 3 + 4 + 2 = 9 |
| Closing executions | 1 + 8 = 9 |
| OCO groups | 3 |
| Protective orders cancelled | 6 |
| Gross profit | $582.00 |
| Execution commissions and fees | $0.00 |
| Actual total charges | $16.92 |
| Actual round-turn charge per micro | $1.88 |
| Final settled cash | **$50,565.08** |
| DEMO positions | 0 |
| Working DEMO orders | 0 |
| Enabled DEMO strategies | 0 |

The arithmetic agrees.

```text
50,000.00 + 582.00 − 16.92 = 50,565.08
```

The switch-off at 08:33 and removal at 09:04 are separately evidenced. The removal reduced the grid from 271 to 270 rows with every other row unchanged and disabled.

### 7.3 Two operational corrections

I found two issues in the adjacent rehearsal procedure that matter tonight.

**First, the existing reconciliation helper is still specific to v3.**

`../rehearsal/demo_reconcile.py` lines 84–103 search the active `.log` for `start balance`.

V23 emits `live on {instrument}, start {balance}` at 2332.

After step 12 moves the v3 log aside, the helper can report `cash arithmetic incomplete` even when the new account is correctly reconciled. Additionally, its arithmetic includes the entire historical execution collection and applies a single direction across that collection.

For tonight's post-install reconciliation:

- Read the explicit baseline from the format-9 record.
- Preserve the five previously reconciled execution IDs.
- Calculate the new trade's gross and charges from the subsequent execution IDs only.
- Use the signed side of the actual new trade.
- Verify all terminal order dispositions independently.

The existing script remains useful for collecting raw evidence.

**Second, the recovery operator needs a complete account view.**

`../rehearsal/conf_ok.py` line 28 reads only the first four order, position and execution rows.

The DEMO account already has eight historical orders. A four-row display cannot independently certify the absence of surviving orders.

Use an account-filtered complete inspection for recovery decisions. The approximately 30-second polling in the evening runbook should supplement continuous operator supervision. The strategy can report unresolved protection after 15 seconds.

I would also positively verify step 12's file moves. The installer prints the PowerShell result at line 163 without enforcing successful completion of the move.

## 8. Independently verified order control

### Which evidence is sufficient?

| Evidence | Decision |
|---|---|
| Proven strategy-row switch-off | Necessary evidence of strategy control. Insufficient by itself for independent order control. |
| **(a) Inspect enabled Cancel and Close actions during calibration** | **Insufficient as the prerequisite.** Useful supplementary evidence during the trade. |
| **(b) Independently submit and cancel a manual DEMO limit before calibration** | **Sufficient for the minimum simulated calibration prerequisite**, subject to the conditions below. |

I would accept **(b)** together with the demonstrated row switch-off, successful manual handoff rehearsal and an authorized operator able to manage any verified residual position.

Candidate (a) has two limitations. It supplies evidence only after exposure has already been accepted, and enabled UI Automation actions establish availability without establishing successful execution of the operation.

Candidate (b) demonstrates that the independent account-order route actually works from submission through terminal cancellation.

It still does not demonstrate an actual position liquidation, cancellation of an NT-managed protective order or operation under a disconnected provider. Those remain explicit qualification limits.

### Conditions for accepting (b)

Use the same dedicated Simulation account and intended MNQ instrument, with the strategy disabled and no competing submission authority.

Retain evidence of:

1. Manual submission and the independently identified order ID.
2. A genuinely accepted or Working order.
3. The independent cancellation request.
4. Terminal `Cancelled`, cumulative fill zero.
5. No execution against that order ID.
6. Flat positions, no outstanding orders and unchanged settled cash.
7. A designated recovery operator with authority to resolve exposure independently.

A distant limit can still execute or be rejected. A rejection does not demonstrate cancellation capability. An unexpected execution requires stopped reconciliation before proceeding.

The owner's approval expressly covers one calibration trade. Establish that it also covers the separate manual order-control rehearsal before submitting that order.

I would perform this evidence step **after the flat-account handoff test and before enabling the calibration row**.

If the recovery arrangement allows only row switch-off followed by notification to an unavailable owner, neither candidate establishes adequate independent residual-position control.

### What happens on the next v23 startup?

**A correctly cancelled manual limit order with zero fills and unchanged cash does not poison the account for v23.**

The relevant code is:

| Lines | Behavior |
|---|---|
| 2286–2296 | Prior use is established from strategy files |
| 2311–2323 | Startup checks state, connectivity and account-wide flatness |
| 3032–3050 | AccountFlat rejects positions and nonterminal orders |
| 4000–4003 | Cancelled, Filled and Rejected are terminal states |
| 1096–1103 | Existing execution IDs are captured before an entry |
| 3272–3275 | Unrelated terminal historical orders are excluded from current closing-order inspection |
| 2916–2964 | Reconciliation checks the saved baseline and confirmed cash |

The cancelled manual order:

- Is not adopted.
- Is not cancelled again.
- Creates no strategy execution or closing ledger entry.
- Does not require a recovery marker.
- Does not require deleting the format-9 record or changing the baseline.
- Does not interfere with a later authorized drill.

I independently tested this using the reconciled $50,565.08 balance, five historical execution rows, eight historical v3 orders and a ninth manual order.

| Manual order state | Fresh reconciled startup | Restart after flat handoff |
|---|---|---|
| Cancelled 0 | Accepted | Accepted |
| Working | HOLD, no submission | HOLD, no submission |
| CancelPending | HOLD, no submission | HOLD, no submission |
| Unknown | HOLD, no submission | HOLD, no submission |

I tested both unverified calibration and verified cash-only configurations, giving 16 startup-history cases.

The accepted cases completed the expected scheduled entry and protective closure. Unverified calibration retained the marker and reported commission uncertainty. The verified cases retired correctly.

A manual order that actually fills is a different case. V23 does not reconstruct arbitrary prior manual trading history from the database. Any execution or unexplained cash change requires independent reconciliation.

## 9. Installation decisions for Tuesday 15 December, 16:00 CT

| Activity | Unmodified v23 | Exactly what must happen first |
|---|---|---|
| **Evaluation regressions** | **YES** | Install the staged reviewed source, verify compilation and loaded-build identity, then run both installed evaluation comparisons and verify the applied settings. |
| **Flat-account tests** | **YES, conditional** | Verify the v3 files were preserved and moved aside. Establish the clean format-9 baseline at $50,565.08. Use empty DrillTimes and demonstrate the manual handoff, shutdown and restart. Correct the post-install reconciliation procedure described in §7.3. |
| **First supervised one-micro calibration** | **NO** | Correct §§3.1–3.5, compile and hash the corrected build, repeat callback qualification and installed regressions, complete the flat tests and establish independent order control using §8. |
| **Ordinary supervised one-micro observations** | **NO** | Complete all preceding requirements and §3.6. Successfully calibrate, reconcile while stopped and apply independently established charges consistent with the observed posting model. |

I recommend incorporating all six corrections into the same next build. The combined experimental version passed the inherited qualification.

### Calibration configuration

Retain the planned settings.

| Setting | Required value |
|---|---|
| Connection and account | Simulation, exact dedicated DEMO identity |
| Instrument | Active MNQ 03-27 |
| Series | One-minute Last, matching ETH templates |
| `BacktestChain` / `Funded` | `false` / `false` |
| `AccountStartBalance` | **50565.08** |
| `FloorOverride` | 0 |
| `DrillOnly` / `MaxMicros` | `true` / `1` |
| `DrillTimes` | One explicitly selected Chicago time |
| `DrillSide` | Explicit `1` or `-1` |
| Stop / target / hold | 40 ticks / 80 ticks / 10 minutes |
| `VerifiedRoundTurn` | `-1` |
| `CashOnlyEntryPerMicro` | `-1` |
| `CostPerMicro` | `2` |

For the evening session, verify that the reconciled Chicago trading date has advanced to **16 December 2026** after the 17:00 reopen.

Require an advancing successful heartbeat, continuous supervision and demonstrated independent recovery authority.

The expected completed calibration remains flat exposure, fully reconciled closing orders, `commission unverified` HOLD and a retained recovery marker.

For subsequent verified observations, the current evidence supports investigating `VerifiedRoundTurn=1.88` and `CashOnlyEntryPerMicro=0.94`. Establish the single-micro entry posting and final settled charge during calibration before applying them.

This review covers scheduled Simulation drills. Ordinary strategy-generated signals outside `DrillOnly` do not receive all the `pType == 4` safeguards reviewed here.

## 10. Required fixes and final assessment

**R99 is fully implemented. The FPX limit and exhaustion notice work. The evaluation regression remains intact. The v23 source is correctly staged, and the old DEMO account has been reconciled.**

Before calibration:

1. Refresh entry evidence during synchronous submission and immediately before cancellation. Reject blank entry identities for cancellation and zero-fill retirement.
2. Preserve contrary position views during callbacks and at audit entry.
3. Veto invalid cash events and excessive first calibration debits.
4. Retain protective cancellation callback evidence, stale protective references and contradictory terminal FPX account rows.
5. Validate same-ID preliminary order changes, duplicate execution objects, attached closing-order terms and single-fill averages.

Before ordinary verified observations, additionally:

6. Compare settled protective order prices with the originally requested lot protection.

Operationally, correct the post-install reconciliation procedure and complete the independent manual submission/cancellation demonstration before exposing the account.

The combined experimental correction prevented all 476 additional adverse decisions, preserved both complete inherited callback logs and reproduced all four evaluation replays.

The 16:00 installation can proceed for regression and flat-account qualification. Keep the calibration row disabled until the applicable corrections and independent-control prerequisites are complete.

RESULT: READY FOR DRILLS AFTER FIXES