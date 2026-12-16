# R96 — FastPass50K v19 sixteenth live-mode review

**I would install v19 for the evaluation regressions and conditional flat-account tests. I would withhold the first one-micro calibration trade pending four further live-order corrections.**

Every R95 correction was applied correctly. The additional defects described below are inherited behaviors. I reproduced the principal failures on both v18 and v19, including cases with one entry execution, one micro, one protective pair and no collection contention.

The most consequential finding is that an actual closing execution can already be present in `Account.Executions` while the strategy still authorizes another market exit.

All strategy line numbers refer to [FastPass50K_v19.cs](FastPass50K_v19.cs).

## 1. Verification and disposition of R95

I worked read-only, offline and without other agents. I compiled and exercised the source in anonymous memory using the supplied simulated NinjaTrader services and memory-backed file operations.

### 1.1 Source and compilation

| Evidence | Independent result |
|---|---|
| V19 source SHA-256 | `31626c3c11e1b77f08e0b328f3283fc42780b29b29863533eb6aacc0d8940142` |
| `compile_SHA256SUMS` | **Exact match** |
| V18 source SHA-256 | Matches R95's reviewed digest |
| Supplied diff | Byte-for-byte match with regenerated diff |
| NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 29 unchanged |
| Durable record | Format 9, unchanged |
| Harness archive integrity | Passed |

The `1B10BD7E…` digest in `compile_receipt.txt` identifies the installed DLL. The separate source checksum establishes the identity of the reviewed compiler input.

The new compilation receipt supersedes the outstanding compilation qualification in `CHANGES.md` and `ANALYZER.md`. Loaded-build verification on the test machine remains necessary.

### 1.2 Applied corrections

I independently reconstructed the source using the twelve C# snippets extracted from R95, including the fixture snippet, and compared it with the delivered files.

| R95 correction | Disposition | V19 evidence |
|---|---|---|
| §3.1 Defer retention logging | **Applied correctly** | 183–184, 2761–2764, 2966–2967. Evidence insertion and refresh merging remain synchronous. |
| §3.1 Reinspect contradictory repeated-terminal callbacks | **Applied correctly** | 1257–1260. Exact condition. |
| §3.2 Establish protective type independently of earlier Working reports | **Applied correctly** | 1242–1245. StopMarket and Limit selected as proposed. |
| §3.2 Establish terminal drill terms on the first cancellation | **Applied correctly** | 1271–1272. |
| §3.2 Compare settled managed OCO | **Applied correctly** | 2927–2930. |
| §3.2 Retain same-ID pre-binding quantity contradictions | **Applied correctly** | 1549–1555. |
| §3.3 Repeat cash, authorization, clock and commission inspections | **Applied correctly** | 1043–1049. Exact proposed sequence. |
| §3.4 Validate the frozen entry callback handle | **Applied correctly** | 1085–1098. Includes nonterminal regression and Market type. |
| §3.4 Require Market type before cancellation | **Applied correctly** | 1644–1648. |
| §3.2 Four inherited R90 fixture corrections | **Applied correctly** | `R90.cs` 182–185. Both directions and either protective leg. Existing assertions retained. |

**No substantive adaptation was made.** Every strategy byte after the six replacement header lines matches v18 with the eleven proposed strategy snippets inserted. The shared R90 fixture matches the previous harness with precisely the remaining snippet inserted.

### 1.3 Independent execution results

| Test | Result |
|---|---:|
| Delivered-source callback suite | **3,251 groups, 22,438 checks, zero failures** |
| Instrumented callback suite | **3,289 groups, 22,605 checks, zero failures** |
| Existing bracket permutations | 360 passed per build |
| R95 negative control on untouched v18 | 110 passes, 330 expected failures |
| R95 new groups on v19 | 440 passed |
| V19 evaluation replays | Four exact matches |
| Experimental corrections, ordinary suite | 3,251 groups passed |
| Experimental corrections, instrumented suite | 3,289 groups passed |
| Experimentally corrected evaluation replays | Four exact matches |

Both v19 callback logs matched the corresponding archived logs byte for byte.

I also ran additional adverse sequences involving account executions, distinct FPX returns, previously bound protective references, incomplete sibling evidence, entry identity and callback logging.

The experimental corrections below compiled offline as C# 7.3 with warnings treated as errors. They have not been compiled against the installed NT assemblies. No delivered files were modified.

## 2. Defects relevant to calibration and one-micro observations

### 2.1 BLOCKER — An account-visible execution does not veto a competing exit

**Lines 979–982, 2442–2473, 2797–2812, 3168–3195 and 3436–3451. Inherited.**

`CheckCommissions()` examines executions whose IDs are already in `seenExecutions`. It ignores a new execution whose strategy callback has not arrived.

The broader account-execution comparison exists in `AuditReconnect()`. It is diagnostic and runs only during reconnect recovery.

Consequently, the ordinary exit path has no equivalent veto.

I reproduced this sequence.

1. Fill one scheduled micro and establish a correct stop and target.
2. Add the protective closing execution to `Account.Executions`.
3. Leave the strategy execution callback, position updates and order-state updates outstanding.
4. Reach the scheduled exit deadline with the position views still agreeing with the original one-micro ledger.
5. V19 submits FPX.

The closing execution can identify the correct protective order, quantity, side and price. No invalid identifier, missing bracket, logging reversion or collection contention is necessary.

| Scenario | V19 | Experimental correction |
|---|---:|---:|
| Closing execution already visible | 16/16 FPX | 0/16 |
| Closing execution appears during fourth quote inspection | 16/16 FPX | 0/16 |
| Execution observed during an audit, then removed before the deadline | 16/16 FPX | 0/16 |
| Existing account execution silently changes quantity | 16/16 FPX | 0/16 |
| Unchanged controls | 16/16 FPX | 16/16 FPX |

These include both directions, either protective order, both entry-delivery timings and the unverified and illustrative cash-only configurations.

I also reproduced a zero-fill entry cancellation whose account execution was already visible. V19 could retire its marker before the entry execution callback arrived.

**This is a direct calibration concern.** A protective execution may already have flattened the actual account. Another closing market order creates reversal risk.

The harness establishes the strategy's behavior under this ordering. It cannot establish the frequency or duration of that ordering on the actual connection.

#### C# 7.3 correction

For the scheduled one-micro path, retain account execution evidence independently of the strategy callbacks.

Add beside `beforeEntry` at 126.

```csharp
private readonly Dictionary<string, double> drillPrices =
    new Dictionary<string, double>();

private bool ExecutionsAgree()
{
    if (!entryActive || pType != 4) return true;
    var rows = Account.Executions;
    if (!System.Threading.Monitor.TryEnter(rows, 0))
        return false;
    try
    {
        foreach (Execution e in rows)
        {
            string id = e?.ExecutionId;
            if (string.IsNullOrWhiteSpace(id)) return false;
            if (beforeEntry.Contains(id)) continue;

            double px;
            drillPrices[id] = e.Quantity == 1 &&
                (!drillPrices.TryGetValue(id, out px) ||
                 px == e.Price)
                ? e.Price : double.NaN;
        }
    }
    finally { System.Threading.Monitor.Exit(rows); }

    foreach (var p in drillPrices)
    {
        ExecutionStamp s;
        if (!seenExecutions.TryGetValue(p.Key, out s) ||
            s.Quantity != 1 || s.Price != p.Value)
            return false;
    }
    return true;
}
```

Clear `drillPrices` alongside `beforeEntry.Clear()` at 979.

Immediately after 2811 in `ClosingReady()`:

```csharp
if (!ExecutionsAgree())
    wait = "account executions unresolved";
```

Also immediately after `ClosingReady()` at 1633 in `RequestEntryCancellation()`, which deliberately ignores its general return value:

```csharp
if (!ExecutionsAgree()) return;
```

Retain the existing commission checks, callback attribution, order checks and exposure checks.

The dictionary preserves a previously observed execution even if its account row disappears. A subsequently matching callback resolves an ordinary delivery delay. A contradictory quantity or price requires reconciliation.

I verified release after the delayed protective callbacks, both with the execution row retained and after its disappearance.

### 2.2 BLOCKER — A separate FPX return or earlier managed reference can contain an unretained fill

**Lines 1177–1181, 1563–1565, 2909–2920, 3194–3208 and 3306–3319. Inherited.**

R95 correctly freezes the independent entry callback and return handles. The corresponding FPX path lacks that protection.

At 3207, an FPX return is remembered only if a callback has not already established `sent.Order`.

I reproduced:

1. Open one micro with one complete OCO pair.
2. Reach the deadline and submit FPX.
3. Receive a synchronous Cancelled 0 callback on handle A.
4. Return a distinct order B with the same proven identity, showing Filled 1.
5. Leave the corresponding closing execution and position updates outstanding.
6. Advance the refusal interval to 31 seconds.

V19 submits a **second FPX**. Handle B can remain Filled throughout.

A related failure occurs when a protective order receives a callback on a second same-ID reference. Both references remain in `c.References`, but `ClosingReady()` inspects only the most recently assigned `c.Order`.

I also reproduced loss of a peer fill during the initial `order ...` message at 1179. R95's deferred retention message works correctly. The earlier callback message still precedes inspection of the independent peer.

| Adverse observation | V19 premature submissions | Corrected |
|---|---:|---:|
| Distinct Filled FPX return | 16/16 retries | 0/16 |
| Same FPX handle reverts during return logging | 16/16 retries | 0/16 |
| Distinct CancelPending FPX return | 16/16 retries | 0/16 |
| Account Filled row disappears between synchronous FPX callbacks | 16/16 retries | 0/16 |
| Earlier protective reference shows Filled | 16/16 timed exits | 0/16 |
| Peer fill reverts during an ordinary cancellation callback log | 16/16 emergency exits | 0/16 |
| Peer fill reverts during a repeated cancellation callback log | 16/16 emergency exits | 0/16 |
| Clean FPX refusal | 16/16 legitimate retries | 16/16 |

No additional entry fill or second OCO pair is involved. The potential competing fill is on the existing closing order.

#### C# 7.3 correction

Extend the deferred-observation approach to all independently available closing references.

```csharp
private void FreezeCloseFills(
    Order result = null, bool readRows = true)
{
    if (!entryActive || pType != 4) return;

    var list = new List<OrderObservation>();
    foreach (CloseState c in closes)
        foreach (Order o in c.References)
            list.Add(new OrderObservation(o));

    if (result != null)
        list.Add(new OrderObservation(result));

    var rows = Account.Orders;
    if (readRows &&
        System.Threading.Monitor.TryEnter(rows, 0))
    {
        try
        {
            foreach (Order o in rows)
                if (o != null &&
                    o.FromEntrySignal == entryName)
                    list.Add(new OrderObservation(o));
        }
        finally { System.Threading.Monitor.Exit(rows); }
    }

    foreach (var a in list)
    {
        bool stale = object.ReferenceEquals(a.Order, result) &&
            (VetoCancel(a.State) ||
             (attempt.TerminalQty >= 0 &&
              !Terminal(a.State)));

        if (stale ||
            ((a.Filled > 0 || a.State == OrderState.Filled) &&
             !closes.Exists(c =>
                 c.Name == a.Name && c.Settled &&
                 c.State == a.State &&
                 c.Executed == a.Filled &&
                 Proven(c, a.Order, a.Id))))
            ObserveUnbound(a, stale);
    }
}
```

Use these insertion points.

| Location | Call |
|---|---|
| Immediately after 1177, before order callback logging | `FreezeCloseFills();` |
| Before the execution commission read at 1378 | `FreezeCloseFills();` |
| Before 2800, retaining earlier managed references during ordinary inspection | `FreezeCloseFills(null, false);` |
| Immediately after the FPX call at 3195, before any return processing or logging | `FreezeCloseFills(placed);` |

Keep `ObserveUnbound()` deferred as implemented by R95. Preserve the existing return identity validation.

The independent return cases involving Working or CancelPending released after a matching terminal account refresh. A retained Filled 1 observation continued to block a contradictory Cancelled 0 retry.

### 2.3 HIGH — Incomplete protective identity and missing sibling evidence can permit release

**Lines 1519–1523, 2708–2730, 2895–2903, 2923–2954 and 3074–3124. Inherited.**

There are two related problems.

#### A. Sibling verification begins only with a cancellation

`SiblingsResolved()` skips every protective state except Cancelled.

I opened one scheduled micro and supplied the Working target before the first observation of its intended stop. After the shortage interval, v19 sent an emergency FPX while the target remained Working.

Conversely, I supplied one protective leg, filled it, established flatness and posted the correct illustrative cash-only balance. The other intended leg's first report was still outstanding.

V19 retired the marker before receiving that sibling's disposition.

| Scenario | V19 | Corrected |
|---|---:|---:|
| Only target observed and still Working | 8/8 emergency FPX | 0/8 |
| One protective leg fills before first sibling evidence | 8/8 early retirements | 0/8 |
| Sibling subsequently reports matching cancellation | Already retired | 8/8 proper retirements |

A target's existence alone cannot establish that it will be cancelled when an emergency market exit executes.

#### B. Protective identity checks remain conditional

`DrillLegConflict()` checks an unproven ID only for a terminal observation. The new managed OCO check applies only after settlement. The full terminal account-row comparison is conditional on an existing refresh requirement.

I reproduced these cases with an otherwise correct pair.

| Disagreement | V19 behavior |
|---|---|
| Working managed ID silently changes | Timed FPX submitted |
| Working managed and account copies lose their OCO | Timed FPX submitted |
| Working leg retains a blank, unproven ID | Timed FPX submitted |
| Settled managed leg changes its entry signal, action or name | Emergency FPX submitted |
| Settled account copy loses its OCO | Emergency FPX or marker retirement permitted |
| Settled managed leg has the wrong action with correct cash | Marker retired |

The delivery and identity defects are separate from R95's first-terminal correction. That correction passes its specified cases.

#### C# 7.3 correction

Add a common protective identity comparison.

```csharp
private bool BadLeg(CloseState c, OrderObservation a)
{
    return pType == 4 && c.Bracket && a != null &&
        (a.Name != c.Name || a.Signal != entryName ||
         a.Instrument != Instrument ||
         a.Action != RequiredAction(false) ||
         ((c.Ids.Count != 0 ||
           !string.IsNullOrEmpty(a.Id)) &&
          !c.Ids.Contains(a.Id)) ||
         string.IsNullOrEmpty(c.Oco) ||
         a.Oco != c.Oco);
}
```

Immediately after 2922:

```csharp
if (BadLeg(c, managed) || BadLeg(c, row))
    wait = "unproven protective identity " + c.Name;
```

Replace line 2712 in `SiblingsResolved()`.

```csharp
if (!c.Bracket || !c.Acknowledged || pTg <= 0)
    continue;

if (pType == 4 && c.Ids.Count == 0)
{
    if (Expired(siblingAge, SettleSeconds))
        Hold("unproven protective ID");
    return false;
}

if (c.State != OrderState.Cancelled &&
    (pType != 4 ||
     (!string.IsNullOrEmpty(c.Oco) &&
      closes.Exists(o =>
          o.Bracket && o.Acknowledged &&
          o.Name != c.Name && o.Oco == c.Oco))))
    continue;
```

Retain the existing remaining sibling checks.

This preserves automatic emergency liquidation when both legs are proven cancelled and when no bracket has been observed. A single surviving or incompletely identified leg requires reconciliation.

The corrected ordinary controls released after the missing callback, ID or OCO was supplied.

**Operational consequence:** an incomplete pair can leave an exposed position waiting for independent intervention. The recovery operator must be ready for that outcome.

### 2.4 HIGH — Entry and terminal callback evidence can still be accepted inconsistently

**Lines 1177–1219, 1246–1261, 1493–1496, 1633–1665, 2814–2847 and 2956–2968. Inherited.**

R95's entry-return and Market-type cancellation checks are correct. The same identity requirements are missing from parts of the asynchronous and retirement paths.

I reproduced:

- A Working Market entry has a distinct same-ID account copy showing Limit. V19 cancels the managed entry after 31 seconds.
- An asynchronous Cancelled 0 callback arrives on a Limit handle. V19 can retire the entry without HOLD.
- A previously filled entry silently changes its Market type, quantity or ID. After a correctly settled bracket and matching cash, v19 retires the marker.
- A terminal callback reports Cancelled 0 while its mutable object still shows Working. The object returns to Cancelled during the initial callback log. V19 can release without a terminal account refresh.

The last behavior also affects protective cancellations and refused FPX orders.

For example, the tested protective cases permitted emergency FPX in all eight direction, leg and entry-timing combinations when a repeated cancellation's Working observation reverted during logging.

#### C# 7.3 correction

First, preserve a terminal callback's contradictory nonterminal object observation. Insert before 1200, after the existing retired-order and validity checks.

```csharp
if (pType == 4 && Terminal(orderState) &&
    !Terminal(atCallback.State))
    ObserveUnbound(atCallback, true);
```

Add the entry comparison.

```csharp
private bool BadDrillEntry(OrderObservation a)
{
    return pType == 4 &&
        (a.Name != entryName ||
         a.Instrument != Instrument ||
         a.Action != RequiredAction(true) ||
         a.Type != OrderType.Market ||
         a.Quantity != pN ||
         !string.IsNullOrEmpty(a.Signal));
}
```

At 1202, include `BadDrillEntry(atCallback)` in the existing conflicting-entry condition.

Immediately after 2836:

```csharp
if (BadDrillEntry(item))
{
    ObserveUnbound(item, true);
    wait = "entry terms unresolved";
}
```

Before 2962:

```csharp
var h = entryOrder == null
    ? null : new OrderObservation(entryOrder);

bool badHandle = pType == 4 && h != null &&
    (BadDrillEntry(h) ||
     ((entryIds.Count != 0 ||
       !string.IsNullOrEmpty(h.Id)) &&
      !entryIds.Contains(h.Id)));

if (badHandle)
    wait = "entry identity unresolved";
```

Begin the existing refresh expression with:

```csharp
bool entryRefreshed = entryVisible &&
    !BadDrillEntry(entrySeen) && !badHandle &&
    entrySeen.Type == OrderType.Market &&
    entryOrder.OrderType == OrderType.Market &&
```

Keep the rest of its existing ID and settlement conditions.

These changes preserved the inherited valid alias, delayed callback, separate-return, cancellation and R93 refresh tests.

### 2.5 Conditional residual risk — The last entry getters remain non-atomic

**Lines 1043–1058.**

R95's proposed additional inspection sequence closes every demonstrated R95 interval.

I also moved the simulated changes to the new eighth Simulation-name inspection and the following clock inspection.

- A silent cached-cash change during the eighth option read can still permit entry.
- A Simulation-name mutation during the following playback-clock read can still permit entry.

The cash-event, exposure and existing prior-execution controls continue to work.

A bounded additional check after 1049 closed these particular simulated changes in my experimental build.

```csharp
allowed = allowed &&
    EntryWindow(type, date) && DrillAllowed();

last = ReadCash();
allowed = allowed && ValidCash(last) &&
    Math.Abs(last - preCash) <= 0.005;
```

Keep the subsequent exposure, order, sequence and lifecycle checks.

**I classify this separately from the four required corrections.** This is the last-observation race explicitly acknowledged in R95. Additional getter repetitions simply move that boundary. The playback-clock mutation also depends on the simulated hook.

I would retain immutable settings, a dedicated account, a single selected calibration time and independent supervision. I would not make another sequence of getter repetitions a prerequisite for that controlled calibration.

### 2.6 Combined correction qualification

The combined experimental build included §§2.1–2.4 and the optional bounded check in §2.5.

In addition to the full inherited suites, I exercised 96 delayed-evidence cases covering:

- Account executions arriving before callbacks, including subsequent disappearance.
- Previously unseen protective siblings.
- Blank and silently changed protective IDs.
- Missing active and terminal OCO evidence.
- Wrong managed closing action.
- Changed entry identity and type.
- Separate Working and CancelPending FPX returns.

On both v18 and v19, all 96 permitted the premature action or retirement being tested.

**The experimental build withheld all 96 and subsequently released all 96 after matching evidence arrived.**

The corrected terminal-callback logging cases also waited for the required terminal refresh. Clean cancellations, clean timed FPX and ordinary refusal retries remained available.

These are offline simulated results. Windows filesystem behavior, actual provider sequencing and independent recovery authority still require test-machine qualification.

## 3. Cash-only calibration

I found no additional fee-arithmetic correction required for the specified charging model.

The implementation continues to separate the modeled cost, measured round-turn charge and measured entry-side cash debit.

The new retirement cases in §§2.1, 2.3 and 2.4 reproduced even when the cash-only arithmetic was correct.

For calibration retain:

```text
VerifiedRoundTurn     = -1
CashOnlyEntryPerMicro = -1
CostPerMicro          = 2
```

The expected completed calibration outcome remains flat exposure, reconciled closing orders, `commission unverified` HOLD and a retained recovery marker.

The previous $8.46 debit over nine entry micros suggests an entry debit of $0.94 per micro. It does not establish the total round-turn charge.

For subsequent supervised observations, use measured fees after stopped reconciliation. The illustrative $0.94/$1.88 inputs remain hypothetical.

Never configure verified zero solely because execution commissions report zero.

## 4. `BacktestChain=true`

**I found no v19 change reachable in the supported historical evaluation path that changes the evaluation regression.**

| Changed region | Historical evaluation effect |
|---|---|
| Evidence queue, 183–184 | Empty allocation only |
| Entry authorization and return, 1043–1098 | Live submission excluded at 781 |
| Protective callback handling, 1242–1272 | Historical branch returns at 1172 |
| Protective binding, 1549–1555 | Live closing-order supervision only |
| Entry cancellation, 1644–1648 | Live only |
| Deferred logging and closing inspection, 2761–2764, 2927–2930, 2966–2967 | Live only |

The historical execution branch returns at 1371. Realtime chain mode remains refused at 405–408. The signals, sizing, yardstick, account replacement, historical exit accounting and CSV serialization are unchanged.

### Independent full evaluation replay

I replayed **2,670,437 observed primary bars across 1,965 trading dates** from the local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V19 baseline | 3,853 | 2,368 | 958 | 0 |
| V19 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V19 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V19 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four runs | 3,853 each | 2,368 | 958 | 0 |

All ten modeled session-end entry cancellations matched in every run.

The normalized complete CSV SHA-256 was:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared the four archived v19 harness CSVs with their v18 counterparts and the installed-v3 reference.

The evaluation regression needs no strategy correction arising from this review.

## 5. Later — before multi-micro operation

The following remain outside the proposed one-micro qualification.

| Issue | Additional qualification needed |
|---|---|
| Temporary missing OCO across several protective pairs | Distinguish independent brackets from ambiguous aliases |
| Partial FPX allocation with different entry prices | Establish residual lot attribution |
| Nine-micro 3 + 4 + 2 execution pattern | Complete closing, cash posting, commission, cleanup and restart qualification |
| Protective resizing and replacements | Generalize scheduled fixed-term checks to variable quantities |
| Account execution reconciliation | Generalize §2.1 beyond one execution per side, including partial fills and corrections |
| Collection contention | Exercise execution, order and position monitor contention with the additional evidence inspections |
| Provider-specific ordering and reconnect | Validate the actual simulated connection's delivery, amendment and recovery behavior |

Separate funded Analyzer limitations remain outstanding, including cancelled FPX identity reuse, synchronous historical exit before return confirmation and strict coverage failure on 10 September 2020.

Those funded issues do not change the evaluation regression decision.

The four findings in §§2.1–2.4 belong **before calibration**. None requires the multi-micro conditions above.

## 6. Installation and account prerequisites

I inspected the adjacent installation and rehearsal material read-only.

| File | Current finding |
|---|---|
| `../install_1215/target.env` | Correct v19 digest and identifying text |
| `../src/FastPass50K.cs` | Still `715f7b5c…`. Installation guard at line 23 correctly refuses it |
| `FastPass50K_v3_installed.cs` | Matches the installation script's expected previous digest |
| `../rehearsal/fp_1_configure_v18.py` | One-micro settings remain compatible with v19 |
| `../rehearsal/fp_2_press_ok_v18.py` | Corresponding settings and placeholders |
| `../install_1215/12_reconcile.txt` | Absent at review time |
| Original supplied rehearsal configuration | Still specifies 40 micros |

The reviewed v19 source must be staged before the installation script can proceed. The corrected source will require its own digest and loaded-build identifying text.

The v18 rehearsal copies remain usable because v19 retained the same properties. Supply the reconciled starting cash, selected side and appropriate schedule consistently in both copies.

Before establishing the new DEMO baseline:

1. Confirm all nine previous entry micros and nine exits, all three OCO dispositions, account-wide flatness and absence of outstanding orders.
2. Stop v3 and preserve its source, records, logs and execution evidence.
3. Reconstruct gross proceeds, entry debits, closing charges and final USD cash.
4. Use the recorded final cash as the explicit `AccountStartBalance`.
5. Verify the initial format-9 record has zero confirmed profit, zero model profit, zero daily result, relative floor −$2,000, empty status and no recovery marker.

The reconciliation script's completion message alone cannot establish the terminal order dispositions or financial reconciliation.

## 7. Installation decisions for Tuesday 15 December, 16:00 CT

| Planned activity | Unmodified v19 | Requirements |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the reviewed digest, verify the installed build and run full baseline and extreme comparisons with applied-settings evidence. |
| **Flat-account tests** | **YES, conditional** | Complete §6. Use empty `DrillTimes`, `DrillOnly=true`, `MaxMicros=1`, evaluation mode, explicit starting cash and both fee settings at −1. Establish a clean baseline before manual handoff tests. |
| **First one-micro calibration trade** | **NO** | Correct §§2.1–2.4. Hash and compile the corrected source, repeat callback qualification and installed regressions, complete flat-account tests and demonstrate independent recovery authority. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding corrections and qualifications, calibration and stopped reconciliation. Configure independently measured fees matching the actual posting model. |

The first exposed calibration configuration remains:

| Setting | Required value |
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

Require an advancing successful heartbeat, demonstrated manual handoff, verified independent order control and a designated recovery operator before exposure.

## 8. Required fixes and final assessment

**R95 is fully implemented.** No correction to the implementer's transcription or fixture adaptations is required.

Before calibration, make these four further corrections:

1. **Retain unmatched account execution evidence** and veto competing exits, cancellation and retirement until the corresponding callback ledger agrees.
2. **Freeze independent closing references and FPX returns**, including fills visible before callback logging and during synchronous closing callbacks.
3. **Require complete protective identity and sibling evidence**, including active and settled orders, missing OCO, unproven IDs and a sibling whose first report remains outstanding.
4. **Extend entry identity and terminal contradiction checks** through asynchronous callbacks, account copies, cancellation and final retirement.

Retain the R95 corrections, inherited assertions, evaluation engine and fee model. Add the demonstrated adverse cases and clean release controls to the harness.

The additional final-getter observation in §2.5 remains a bounded platform limitation. I would avoid another review cycle devoted solely to moving that last inspection boundary.

V19 can proceed to regression and flat-account qualification once the staging and account prerequisites are satisfied. The competing-execution cases prevent approval for exposure in its current form.

RESULT: READY FOR DRILLS AFTER FIXES