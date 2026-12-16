# R97 — FastPass50K v20 seventeenth live-mode review

**I would install v20 for the evaluation regressions and conditional flat-account tests. I would withhold the first one-micro calibration trade pending five further corrections. A sixth correction is needed before ordinary supervised observations with automatic retirement.**

Every R96 correction was applied correctly, including the optional §2.5 check.

For the owner's decision this morning, the most important finding is that **one micro is an entry-size limit, but it does not establish a one-micro maximum reversal under contradictory closing-order reports**. I reproduced four successive one-micro exit requests against one entry execution. This required contradictory reports and delayed execution evidence, but no additional entry fills, protective pairs or collection contention.

The harness establishes which orders the strategy requests. It cannot establish which competing orders NinjaTrader's Simulation service would accept and fill.

All strategy line numbers below refer to [FastPass50K_v20.cs](FastPass50K_v20.cs).

## 1. Verification of R96

### 1.1 Source and compilation

I worked read-only, offline and without other agents. I compiled and exercised the source in anonymous memory using the supplied simulated NinjaTrader services and memory-backed file operations.

| Evidence | Independent result |
|---|---|
| V20 source SHA-256 | `952cac0233036b75f1b0a162fd38872d8dfe072cdc84e6dcdbcc623db87c4d59` |
| `compile_SHA256SUMS` | **Exact match** |
| V19 source SHA-256 | Matches R96's reviewed digest |
| Supplied diff | Byte-for-byte match with regenerated diff |
| NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 29 unchanged |
| Durable record | Format 9, unchanged |
| Harness archive integrity | Passed |

The `1B10BD7E…` digest in `compile_receipt.txt` identifies the installed DLL. The separate compiler-input checksum establishes the identity of the reviewed source.

The new compile receipt supersedes the outstanding compilation qualification in `CHANGES.md` and `ANALYZER.md`. Loaded-build verification remains necessary.

### 1.2 Applied corrections

I independently reconstructed v20 from the v19 compiler input and the thirteen fenced C# blocks and six inline instructions in R96. Every byte after the six header lines matches.

| R96 correction | Disposition | V20 evidence |
|---|---|---|
| §2.1 Retain account execution evidence | **Applied correctly** | 127–161 |
| §2.1 Clear retained execution evidence at entry | **Applied correctly** | 1014–1015 |
| §2.1 Veto closing, retirement and entry cancellation | **Applied correctly** | 1705–1706, 2947–2948 |
| §2.2 Freeze independent closing references and returns | **Applied correctly** | 2856–2899 |
| §2.2 All four observation points | **Applied correctly** | 1220, 1425, 2934, 3354 |
| §2.3 A Require sibling evidence and protective IDs | **Applied correctly** | 2785–2801 |
| §2.3 B Check active and settled protective identity | **Applied correctly** | 1578–1589, 3065–3066 |
| §2.4 Preserve terminal callback contradictions | **Applied correctly** | 1243–1245 |
| §2.4 Extend entry identity checks | **Applied correctly** | 1248–1250, 1541–1550, 2974–2978, 3106–3123 |
| §2.5 Optional additional entry inspection | **Applied correctly** | 1086–1091 |
| §2.6 Combined qualification | **Applied correctly** | All 514 new harness groups, including the 96 delayed-evidence cases |

There is no implementation deviation requiring correction. The findings below concern limitations of the proposed corrections and inherited surrounding logic.

### 1.3 Independent execution results

| Test | Result |
|---|---:|
| Delivered-source ordinary callback suite | **3,765 groups, 25,912 checks, zero failures** |
| Instrumented callback suite | **3,803 groups, 26,079 checks, zero failures** |
| Bracket permutations | 360 passed per build |
| R96 negative control on untouched v19 | 102 passes, 412 expected failures |
| V20 evaluation replays | Four exact matches |
| Experimentally corrected ordinary suite | 3,765 groups passed |
| Experimentally corrected instrumented suite | 3,803 groups passed |
| Experimentally corrected evaluation replays | Four exact matches |

Both delivered-source callback logs matched their archived logs byte for byte. The corrected builds also reproduced those logs.

I additionally exercised independent entry and FPX references, transient account executions, cash and position updates preceding closing callbacks, cancellation after full execution, missing bracket evidence, conflicting IDs and repeated refusal retries.

The experimental corrections below compiled offline as C# 7.3 with warnings treated as errors. They have not been compiled against the installed NT assemblies. No delivered files were modified.

## 2. Defects relevant to one-micro operation

The tests use scheduled drills, one micro, one entry execution where filled, a single intended protective pair, and no collection contention. Some deliberately introduce contradictory provider observations. Their occurrence rates on the actual Simulation connection remain unknown.

### 2.1 BLOCKER — Account execution evidence can disappear during a callback

**Lines 130–160, 1220–1224, 1425–1427, 2856–2899, 3374–3402 and 3465–3478.**

R96's `ExecutionsAgree()` correctly preserves execution rows observed during `ClosingReady()`.

However, `FreezeCloseFills()` freezes orders without capturing the corresponding account execution collection. A synchronous callback during FPX submission also encounters the `watching` guard in `SafeWatch()`.

I reproduced the following sequence.

1. Establish one correctly protected micro.
2. Submit the timed FPX.
3. Make the protective closing execution visible in `Account.Executions`.
4. Deliver a synchronous Cancelled 0 FPX callback.
5. Remove the execution row before the submission returns.
6. Advance the refusal interval to 31 seconds.

V20 submits another FPX.

| Observation | V20 premature actions | Corrected |
|---|---:|---:|
| Execution disappears during synchronous refusal callback | 16/16 retries | 0/16 |
| Execution disappears during repeated refusal callback | 16/16 retries | 0/16 |
| Execution disappears during initial order logging | 16/16 timed exits | 0/16 |
| Execution disappears during duplicate execution commission read | 16/16 timed exits | 0/16 |
| Execution remains visible | 0/16 retries | 0/16 |

There are related identity gaps. A blank execution ID is rejected for that inspection but leaves no retained veto. Two account rows carrying the same execution ID, quantity and price can collapse into one dictionary entry even when one describes a different order.

A replacement account execution carrying the original entry execution ID and price with a protective order also permitted FPX.

#### C# 7.3 correction

Immediately after the early return in `FreezeCloseFills()` at 2859:

```csharp
if (readRows) ExecutionsAgree();
```

At the beginning of `LiveWatch()`, before 3376:

```csharp
ExecutionsAgree();
```

These calls collect evidence. Keep the existing authorization checks in `ClosingReady()` and `RequestEntryCancellation()`.

Inside the `try` at 136, before the execution loop:

```csharp
var ids = new HashSet<string>(StringComparer.Ordinal);
```

Replace lines 141–142 with:

```csharp
var o = e?.Order;
if (string.IsNullOrWhiteSpace(id) ||
    (beforeEntry.Contains(id) &&
     (o?.Name == entryName ||
      o?.FromEntrySignal == entryName)))
{
    drillPrices[""] = double.NaN;
    continue;
}

if (beforeEntry.Contains(id)) continue;

ExecutionStamp known;
if (!ids.Add(id) ||
    (seenExecutions.TryGetValue(id, out known) &&
     (o == null || known.Name != o.Name ||
      known.Signal != o.FromEntrySignal ||
      known.Action != o.OrderAction)))
{
    drillPrices[id] = double.NaN;
    continue;
}
```

Keep the existing price and quantity checks.

The empty dictionary key is an intentional permanent veto for unattributable evidence during that reservation. Such evidence requires stopped reconciliation.

The corrected delayed-execution cases released after the matching callback arrived, including the cases where the account row had disappeared.

### 2.2 BLOCKER — Independent order references can acquire a fill after the return snapshot

**Lines 1122–1162, 1529–1538, 2856–2899, 3051–3086 and 3354–3367.**

The new FPX return snapshot is correct at the instant of return.

A distinct valid return is still discarded at 3366 when a synchronous callback already supplied `sent.Order`.

I reproduced:

1. Submit FPX against one protected micro.
2. Receive a synchronous Working callback on A.
3. Return a distinct same-ID Working order B.
4. Subsequently B shows Filled 1 while A reports Cancelled 0.
5. Leave the corresponding execution callbacks outstanding.
6. Advance the refusal interval.

V20 sends another FPX while B remains Filled.

A related case occurs if B remains Working after A reports cancellation and there is no terminal account refresh.

The entry path has the same lifetime problem. `BindEntry()` replaces `entryOrder`. Earlier independent entry handles are no longer inspected. A previous handle can show Filled 1 while a different same-ID callback reports Cancelled 0, allowing zero-fill retirement.

| Adverse observation | V20 | Corrected |
|---|---:|---:|
| Distinct FPX return becomes Filled after return | 16/16 retries | 0/16 |
| Distinct FPX return remains Working after refusal | 16/16 retries | 0/16 |
| Earlier entry handle shows Filled | 16/16 early retirements | 0/16 |
| Distinct entry return shows Filled | 16/16 early retirements | 0/16 |
| Clean refusal | 16/16 valid retries | 16/16 valid retries |

**Repeated-attempt result:** I repeated the adverse FPX sequence through three refusal intervals. Each of 16 v20 cases issued four market-exit requests. Each corrected case issued one.

The harness still contained only the original entry execution and one intended protective pair. It did not execute four market exits.

#### C# 7.3 correction

Beside `entryOrder` at 108:

```csharp
private readonly List<Order> drillEntries =
    new List<Order>();
```

Clear it alongside `drillPrices.Clear()` at 1015.

Immediately after `entryOrder = order;` at 1531:

```csharp
if (pType == 4 && order != null &&
    !drillEntries.Exists(r =>
        object.ReferenceEquals(r, order)))
    drillEntries.Add(order);
```

Before the return snapshots at 1123:

```csharp
if (type == 4 && placed != null &&
    !drillEntries.Exists(r =>
        object.ReferenceEquals(r, placed)))
    drillEntries.Add(placed);
```

In `FreezeCloseFills()`, before constructing `list` at 2861:

```csharp
foreach (var o in drillEntries)
{
    var a = new OrderObservation(o);
    if (a.Filled > filledQty ||
        (a.State == OrderState.Filled &&
         !EntrySettled(a.State, a.Filled)))
        ObserveUnbound(a);
}
```

Immediately following the existing `else if` at 3366:

```csharp
else if (pType == 4 &&
         !sent.References.Exists(r =>
             object.ReferenceEquals(r, placed)))
    sent.References.Add(placed);
```

In `FreezeCloseFills()`, after computing `stale` and before its use at 2890:

```csharp
stale |= !Terminal(a.State) &&
    closes.Exists(c =>
        c.Requested > 0 &&
        c.TerminalQty >= 0 &&
        c.Name == a.Name &&
        Proven(c, a.Order, a.Id));
```

This preserves the primary managed reference while keeping the independent evidence available.

The corrected Working-return cases released after a matching terminal account refresh. Merely changing the earlier object back to Cancelled without that refresh remained insufficient.

### 2.3 HIGH — A closing position report or cash posting can precede every inspected closing view

**Lines 1339–1354, 2401–2422, 2724–2755, 2946–2949 and 3332–3336.**

`OnPositionUpdate()` uses its callback during reconnect and synchronous entry submission. During an ordinary open trade it does not retain a reported flat position.

`CashUpdate()` records changes for reconciliation, but the exit authorization does not consult those changes.

I separately tested:

- A strategy position callback reporting Flat 0 while the subsequently inspected position properties still show the original one micro.
- An entry-side cash debit followed by the complete protective exit posting while the order, execution and position callbacks are delayed.
- Both observations together.

With the usual illustrative cash-only inputs, the starting balance was $50,000, the entry balance $49,999.06, and the completed target balance $50,038.12 or stop balance $49,978.12.

| Evidence preceding the exit deadline | V20 timed FPX | Corrected |
|---|---:|---:|
| Flat position callback | 16/16 | 0/16 |
| Completed cash posting | 16/16 | 0/16 |
| Both | 16/16 | 0/16 |
| Normal unchanged entry debit | 16/16 | 16/16 |

These tests cover both directions, either protective leg, both entry timings and both calibration and illustrative verified-fee configurations.

The additional evidence should veto a competing close while unresolved. It cannot establish the closing price or authorize accounting without the execution callback.

#### C# 7.3 correction

Add a field beside the cash state:

```csharp
private volatile bool closeHint;
```

Replace line 963 with:

```csharp
lock (cashLock)
{
    preSequence = cashSequence;
    closeHint = false;
}
```

After the historical return in `OnPositionUpdate()`, before 1350:

```csharp
if (State == State.Realtime &&
    entryActive && pType == 4 &&
    filledQty > exitQty &&
    position != null &&
    position.Instrument == Instrument &&
    SignedQuantity(marketPosition, quantity) != pSide)
    closeHint = true;
```

In `CashUpdate()`, inside `cashLock`, before 2409:

```csharp
if (ValidCash(value) &&
    (value > preCash + 0.005 ||
     (cashMovedSequence > preSequence &&
      Math.Abs(value - eventCash) > 0.005) ||
     (CashOnly &&
      value < preCash - CashOnlyEntryPerMicro - 0.005)))
    closeHint = true;
```

After 2948 in `ClosingReady()`:

```csharp
if (pType == 4 && remaining > 0 && closeHint)
    wait = "possible close in position or cash update";
```

Include this additional veto in the final FPX condition immediately before line 3334:

```csharp
(pType == 4 && closeHint) ||
```

The corrected cases all subsequently completed their expected calibration HOLD or verified cash-only retirement when the matching closing callbacks arrived.

**Qualification:** This deliberately conservative check assumes the dedicated account and specified posting model. An unexplained second debit can require manual intervention. An unknown first debit during calibration cannot always be distinguished from an entry charge.

### 2.4 HIGH — Entry cancellation can be requested after the entire micro has executed

**Lines 1692–1738 and 3427–3430.**

The cancellation logic checks for a terminal entry callback, but does not establish that any unfilled quantity remains.

I delivered:

1. A Working market entry.
2. Its complete one-micro execution.
3. The correct native protective pair.
4. The complete protective exit execution.
5. No terminal entry order callback yet.

The condition at 3427 requests cancellation immediately because `filledQty > 0 && remaining == 0`.

V20 calls `CancelOrder()` against the already executed entry. The 30-second entry timeout is unnecessary in this sequence.

I also reproduced cancellation after the full entry execution with the position still open at 31 seconds, and cancellation when the mutable managed entry had acquired a nonempty `FromEntrySignal`.

Each occurred in all 16 exercised variants.

#### C# 7.3 correction

Before 1717:

```csharp
if (pType == 4 &&
    (filledQty >= pN ||
     entryReported >= pN ||
     entryOrder.Filled >= pN))
    return;
```

Add the missing signal comparison to the existing identity condition:

```csharp
if ((pType == 4 &&
     !string.IsNullOrEmpty(entryOrder.FromEntrySignal)) ||
    entryOrder.OrderType != OrderType.Market ||
```

Keep the remainder of that condition.

The corrected full-execution cases issued no cancellations. All 16 rapid protective-exit cases completed correctly after the delayed terminal entry report. Legitimate Working zero-fill cancellation remained available.

### 2.5 HIGH — Closing identity checks exclude refused FPX orders and cross-order ID collisions

**Lines 1578–1589, 1630–1637, 2788–2801, 3065–3084 and 3363–3366.**

`BadLeg()` applies only to protective orders. The FPX settlement path does not enforce the equivalent current identity and type checks.

I reproduced a retry after a refused FPX whose managed handle subsequently showed:

- The wrong closing action.
- An unproven order ID.
- Quantity two.
- A distinct returned Limit order.

Each permitted a retry in 16/16 variants.

I also supplied one stop and one target with the same order ID, or a protective order with the entry's ID. Both produced timed exits in 16/16 variants. Whitespace-only protective IDs and OCO strings also passed.

These are malformed or contradictory identity cases. They require no actual additional order fill. I have no evidence that the Simulation connection regularly produces such identities.

#### C# 7.3 correction

At the beginning of `BadLeg()`:

```csharp
if (pType == 4 && c.Requested > 0 &&
    c.Settled && a != null)
    return a.Name != c.Name ||
        a.Signal != entryName ||
        a.Instrument != Instrument ||
        a.Action != RequiredAction(false) ||
        a.Quantity != c.Requested ||
        a.Type != OrderType.Market ||
        string.IsNullOrWhiteSpace(a.Id) ||
        !c.Ids.Contains(a.Id);
```

Use `string.IsNullOrWhiteSpace(c.Oco)` instead of `string.IsNullOrEmpty(c.Oco)` at 1587.

Replace line 1635 in `Remember()`:

```csharp
if (pType == 4 && !string.IsNullOrWhiteSpace(id) &&
    (entryIds.Contains(id) ||
     closes.Exists(other =>
         other != c && other.Ids.Contains(id))))
    LoseOwnership("reused order ID " + id);

if (!string.IsNullOrEmpty(id) &&
    (pType != 4 || !string.IsNullOrWhiteSpace(id)))
    c.Ids.Add(id);
```

Before adding an ID in `BindEntry()` at 1532:

```csharp
if (pType == 4 &&
    !string.IsNullOrWhiteSpace(id) &&
    closes.Exists(c => c.Ids.Contains(id)))
    LoseOwnership("entry reused closing ID " + id);
```

Include the following in the FPX return rejection condition at 3363:

```csharp
(pType == 4 && placed.OrderType != OrderType.Market) ||
```

The combined correction blocked the demonstrated identity conflicts while retaining the existing valid alias and first-ID controls.

An initial experimental version treated every blank working ID as an immediate identity failure. That interfered with 64 inherited setup cases. The narrower correction above preserves the legitimate initial blank-ID sequence and the existing sibling veto.

### 2.6 HIGH for verified observations — Both protective legs can be absent at marker retirement

**Lines 2553–2561, 2781–2819 and 3425–3440.**

R96 correctly handles one observed leg whose sibling is missing.

There is still a zero-observed-leg case.

I delivered one entry execution, withheld both protective reports, allowed the normal 15-second shortage emergency FPX, filled that FPX, established flatness and posted the correct final cash.

V20 behaved as follows:

| Configuration | Result |
|---|---|
| Unverified calibration | 8/8 retained the recovery marker |
| Verified illustrative cash-only | **8/8 cleared the marker before either protective disposition** |
| Corrected verified cash-only | 8/8 retained the marker until both cancellations arrived |

The shortage HOLD remains latched in the original instance. Nevertheless, the durable record can indicate a completed trade while the two intended protective dispositions are still unknown.

This finding does **not** require withholding the emergency FPX when no protection is visible.

#### C# 7.3 correction

At the beginning of `CommitReady()`:

```csharp
if (pType == 4 && filledQty > 0 && pTg > 0 &&
    (!closes.Exists(c =>
        c.Name == "Stop loss" && c.Settled) ||
     !closes.Exists(c =>
        c.Name == "Profit target" && c.Settled)))
    return false;
```

Retain the existing settlement, identity, flatness and cash checks.

All corrected cases still submitted the emergency exit. All eight verified cases retired after the missing matching cancellations arrived.

This correction becomes necessary when verified fees permit automatic retirement. The planned first calibration already retains its marker because its commission is unverified.

## 3. Worst outcomes on the owner's simulated DEMO account

I distinguish the individual defect's immediate consequence from a sequence involving additional conflicting fills.

| Finding | Worst credible immediate outcome under the specified drill | Could it be worse? |
|---|---|---|
| **2.1 Lost account execution evidence** | The protective order has flattened the account. FPX executes against the stale ledger, leaving one reversed simulated micro until corrected. | Yes, if further contradictory refusals permit additional executable exits. |
| **2.2 Discarded independent references** | A competing FPX can reverse one micro. An overlooked entry fill can also leave one original micro active after false zero-fill retirement. | **Yes.** Repeated contradictory refusal sequences can authorize multiple exit attempts. This is the strongest evidence against asserting a one-micro absolute reversal limit. |
| **2.3 Early position or cash evidence ignored** | A closing fill has already flattened the account, followed by a competing FPX and a reversed simulated micro. | The single competing exit alone adds one micro. Further enlargement requires additional fills or independent liquidation activity. |
| **2.4 Cancellation after full execution** | A redundant cancellation can be ignored, refused or produce a recovery interruption. An open micro may require independent supervision or intervention. | The cancellation itself cannot add another micro. A larger position would require separate order activity. |
| **2.5 Closing identity conflicts** | An exit or retry is sent without reliable proof of the earlier order's disposition. One reversed micro or an unresolved original position is possible. | Yes, if the ambiguous order remains executable alongside further exits. |
| **2.6 Missing pair at retirement** | The account appears flat and the record is cleared while protective disposition remains unknown. A surviving protective order could subsequently create one reversed micro. | The planned unverified calibration retains its marker. Larger exposure requires additional executions or subsequent activity. |

### 3.1 What the repeated FPX experiment establishes

With one original long micro, three independently executable selling exits would leave two short micros if all three executed. Four would leave three short micros.

The corresponding short-entry case is symmetric.

I demonstrated the repeated **requests**, not those fills. A correctly enforced cancellation, managed-order restriction or provider-side rejection could prevent the additional exposure.

V20 does not contain an independent numerical limit on the number of refused FPX retries. It relies on the validity of the preceding settlement evidence and the 30-second refusal interval.

Consequently, I cannot certify a maximum reversal of one simulated micro.

### 3.2 Practical significance for this particular account

The owner's restrictions materially reduce the consequences:

- The account is a dedicated simulated DEMO account.
- The initial market entry is limited to one micro.
- The native stop and target provide independent protection for the original position once acknowledged.
- The operator can observe Orders, Executions and Positions throughout.
- A confirmed manual handoff prevents further strategy-authored order actions.

I found no demonstrated route from these callback defects to orders on another account or a real-money position under the specified account and connection configuration.

The material consequences are simulated exposure, potentially invalid calibration measurements, disruption of the drill and recovery work.

The native pair does not establish that a newly reversed position is protected. The manual switch cannot recall a request that already passed its gate.

**My recommendation remains to correct the demonstrated competing-order paths before exposure.** This is an engineering qualification decision for the controlled DEMO exercise. The financial consequences on a paid account would be materially different.

## 4. `BacktestChain=true`

**I found no v20 change reachable in the supported historical evaluation path that changes the evaluation regression.**

| Changed region | Historical evaluation effect |
|---|---|
| Execution evidence dictionary, 127–161 | Empty allocation only |
| Entry preparation and additional authorization, 1015, 1086–1091 | Live dispatch excluded at 816 |
| Order callback observations, 1220–1250 | Historical branch returns at 1214 |
| Execution callback observations, 1425 | Historical branch returns at 1418 |
| Entry and protective identity helpers | Live supervision only |
| Cancellation, sibling and closing inspections | Live supervision only |
| FPX return observation, 3354 | Live FPX only |

Realtime chain mode remains refused at 440–444. The historical execution accounting, signals, sizing, account replacement, yardstick and CSV serialization remain unchanged.

### Independent full evaluation replay

I replayed **2,670,437 observed primary bars across 1,965 trading dates** using the local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V20 baseline | 3,853 | 2,368 | 958 | 0 |
| V20 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V20 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V20 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four runs | 3,853 each | 2,368 | 958 | 0 |

All ten session-end entry cancellations matched in every run.

The normalized complete CSV SHA-256 was:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared all four archived v20 evaluation CSVs against the installed-v3 reference.

No evaluation-engine correction is required by this review.

## 5. Later qualification

The following remain separate from the one-micro findings.

| Issue | Qualification required |
|---|---|
| Several entry executions | Partial-fill accounting, protection allocation and residual cancellation |
| Several protective pairs | Independent OCO identity, ambiguous aliases, replacements and temporary missing OCO |
| Partial FPX with different entry prices | Residual lot attribution |
| Overnight 3 + 4 + 2 pattern | Complete exit, fee, cash, cleanup and restart qualification |
| Repeated competing fills | Establish actual provider enforcement and recovery behavior under overfill |
| Execution ID reuse across earlier trades | Reconcile historical account execution identity and provider amendments |
| Collection contention | Exercise the additional execution and order observations under monitor contention |
| Provider reconnect and delayed replay | Establish actual Simulation delivery and recovery behavior |

The existing funded Analyzer limitations also remain separate. These include cancelled FPX identity reuse, synchronous historical exit before return confirmation, and strict coverage failure on 10 September 2020.

The additional getter sequence in R96 §2.5 remains a bounded inspection improvement. I would not require another repetition of that sequence. Independent platform reads cannot make the entire authorization decision atomic.

## 6. Installation and account prerequisites

I inspected the adjacent installation and rehearsal material read-only.

| File | Current finding |
|---|---|
| `../install_1215/target.env` | Correct v20 source digest and identifying text |
| `../src/FastPass50K.cs` | Still `715f7b5c…`. The installation guard at line 23 will refuse it |
| `FastPass50K_v3_installed.cs` | Matches the expected previous installed digest |
| `../rehearsal/fp_1_configure_v18.py` | Compatible one-micro settings and placeholders |
| `../rehearsal/fp_2_press_ok_v18.py` | Corresponding settings and placeholders |
| `../install_1215/12_reconcile.txt` | Absent at review time |
| Supplied original rehearsal configuration | Still specifies 40 micros |

Stage the exact reviewed source before running the installer. A corrected build will need its own source digest, compiler receipt and distinguishing build text.

Before establishing the new rehearsal baseline:

1. Stop v3 and preserve its source, records, logs and execution evidence.
2. Confirm all nine previous entry micros and nine exits, all three OCO dispositions, account-wide flatness and absence of outstanding orders.
3. Reconstruct gross proceeds, actual charges and final settled USD cash.
4. Supply that cash consistently as the explicit `AccountStartBalance` in both rehearsal copies.
5. Verify the clean format-9 record, zero confirmed and modeled profit, zero daily result, relative floor −$2,000, empty status and no recovery marker.

The reconciliation script's completion message alone cannot establish every terminal order disposition.

## 7. Installation decisions for Tuesday 15 December, 16:00 CT

| Activity | Unmodified v20 | Exactly what must happen first |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the reviewed digest, verify the installed build, run baseline and extreme installed comparisons, preserve applied-settings evidence. |
| **Flat-account tests** | **YES, conditional** | Complete §6. Use empty `DrillTimes`, `DrillOnly=true`, `MaxMicros=1`, evaluation mode, explicit starting cash and both fee settings at −1. Establish the clean baseline before testing manual handoff. |
| **First one-micro calibration trade** | **NO** | Correct §§2.1–2.5. Hash and compile the corrected source, repeat callback qualification and installed regressions, complete flat-account tests and demonstrate independent recovery authority. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding work plus §2.6, the calibration and stopped reconciliation. Configure independently measured charges matching the observed posting model. |

For the first calibration retain:

| Setting | Value |
|---|---|
| Connection and account | Simulation, exact dedicated DEMO identity |
| Instrument | Active MNQ 03-27 |
| Series | One-minute Last, matching ETH templates |
| `BacktestChain` / `Funded` | `false` / `false` |
| `DrillOnly` / `MaxMicros` | `true` / `1` |
| `DrillTimes` | One explicitly selected Chicago time |
| `DrillSide` | Explicit `1` or `-1` |
| Stop / target / hold | 40 ticks / 80 ticks / 10 minutes |
| `VerifiedRoundTurn` | `-1` |
| `CashOnlyEntryPerMicro` | `-1` |
| `CostPerMicro` | `2` |

The expected completed calibration remains flat exposure, reconciled closing orders, `commission unverified` HOLD and a retained marker.

The previous $8.46 debit over nine micros suggests an entry-side debit of $0.94 per micro. It does not establish the complete round-turn charge. The illustrative $1.88 total remains hypothetical.

My one-micro qualification applies to scheduled Simulation drills. Ordinary strategy-generated signals outside `DrillOnly` do not receive all of the `pType == 4` protections reviewed here.

## 8. Required fixes and final assessment

**R96 is fully implemented.** The six findings concern additional reachable behavior.

Before the first calibration:

1. Retain transient account execution evidence across callback and audit boundaries, including invalid or contradictory execution identities.
2. Preserve independent entry and FPX references throughout the reservation and require resolution of contradictory closing references.
3. Veto competing exits when position callbacks or cash postings indicate a possible earlier close.
4. Prevent entry cancellation when the entire reservation has already executed or been reported filled.
5. Validate refused FPX identity and prevent cross-order ID collisions.

Before automatic retirement in subsequent verified observations:

6. Require terminal evidence for both intended protective legs, including when neither was observed before emergency liquidation.

The combined experimental correction passed both inherited suites and all four evaluation replays. The new adverse sequences and clean release controls should be added to the maintained harness.

The 16:00 installation window can proceed for regression and flat-account qualification once the staging and account prerequisites are satisfied. I would retain the exposure restriction until the applicable corrections are incorporated and qualified.

RESULT: READY FOR DRILLS AFTER FIXES