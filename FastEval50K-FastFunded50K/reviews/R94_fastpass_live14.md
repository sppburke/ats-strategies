# R94 — FastPass50K v17 fourteenth live-mode review

**I would install v17 for the evaluation regressions and flat-account tests. I would make another narrow live-order correction before the first one-micro calibration trade.**

The new DEMO evidence also changes my recommendation for subsequent observations. V17's unknown-fee calibration procedure remains appropriate. Its ordinary cash-confirmation design cannot automatically reconcile a positive round-turn charge when the executions consistently report zero commission.

All strategy line numbers below refer to [FastPass50K_v17.cs](FastPass50K_v17.cs).

## 1. Verification

I worked read-only, offline and without other agents. I compiled and exercised the delivered source in anonymous memory, using the supplied simulated NinjaTrader services and memory-backed file operations.

| Evidence | Independent result |
|---|---|
| V17 source SHA-256 | `a34db689bb725cb9e0420e3476d7dd3da29ce08f49d1eb6fe7897baa466ae85b` |
| `compile_SHA256SUMS` | **Exact match** |
| V16 source | Matches R93's reviewed digest |
| Supplied diff | Byte-for-byte match with regenerated diff |
| NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 28 retained |
| Durable record | Format 9, unchanged |

The `1B10BD7E…` digest in `compile_receipt.txt` identifies the installed DLL. The compilation qualification described as outstanding in the implementer's notes has since been completed.

### Independent test results

| Test | Result |
|---|---:|
| Delivered-source callback suite | **1,353 groups, 10,868 checks, zero failures** |
| Instrumented callback suite | **1,391 groups, 11,035 checks, zero failures** |
| Existing bracket permutations | 360 passed |
| Additional order and authorization probes on v17 | 82 passed, 120 failed |
| Additional cash-only posting scenarios on unmodified v17 | 324 behaved as predicted |
| Experimental corrections, extended ordinary suite | **1,963 groups, 14,300 checks, zero failures** |
| Experimental corrections, extended instrumented suite | **2,001 groups, 14,467 checks, zero failures** |
| Separate calibration-specific adverse and clean controls with corrections | 80 passed |
| V17 evaluation replays | Three exact matches |
| Experimentally corrected evaluation replays | Three exact matches |

The 120 failures include permutations of the same defects and simulated changes during platform getters. They do not represent 120 independent defects.

The experimental corrections compiled with C# 7.3 and warnings treated as errors against the offline services. They have not been compiled against the installed NT assemblies. I did not modify any delivered files.

## 2. Disposition of R93 §7 items 1–7

All seven original reproductions have been addressed. The remaining problems concern combinations of observations, independent callback evidence and the additional final queries.

| R93 item | Disposition | Evidence and remaining work |
|---|---|---|
| **1. Preserve contradictory protective prices and types during deduplication** | **Done** | Lines 1432–1435 and 2641–2646 compare the type and both prices and retain the refresh flag. The specified pre-binding contradictions now survive deduplication. |
| **2. Apply the unchanged first-ID exception consistently** | **Partly** | Lines 1437–1464 and 2767–2773 release the clean intervening observations. The exception can also release previously blocked cases involving contradictory callback arguments or subsequent protective snapshots. |
| **3. Preserve transient closing fills across unsuccessful FPX inspections** | **Partly** | Lines 2933–2970 and 3024–3047 fix the supplied active-leg cases. A pre-log closing fill can disappear, and previously settled handles are skipped during collection contention. |
| **4. Revalidate drill authorization and cash** | **Partly** | Lines 1002–1043 close R93's intervals. The new final option, cash and clock reads leave further intervals affecting prior commission amendments, Simulation authorization and account observations. |
| **5. Freeze managed cancellation evidence** | **Partly** | Lines 1064–1070 and 1129–1165 fix the specified callback and first-binding cases. A separately established callback handle can still change before the entry-return log. |
| **6. Validate the terminal callback handle separately** | **Partly** | Lines 1046–1058 correctly detect silent changes or loss of an established ID. They do not independently validate the callback handle's Market type and other identity fields. |
| **7. Restore the deferred missing-handle alarm** | **Done** | Lines 2800–2803 recover the earlier observation after the row disappears. The null, exceptional and successful-return controls passed. |

## 3. Live defects relevant to the planned steps

### 3.1 BLOCKER — The newly released first-ID path can dispatch FPX despite contrary protective evidence

**Lines 1129–1133, 1178–1197, 1437–1464, 2767–2798 and 2932–2944.**

This is the most important v17 regression.

I repeated the scheduled one-micro calibration using `VerifiedRoundTurn=-1` and an entry-side cash debit of $0.94.

1. Observe the protective object Working with a blank ID.
2. Assign its first ID and perform an intervening account inspection.
3. Establish its managed identity.
4. Introduce one of the adverse observations below.
5. Restore the apparent Working state and reach the ten-minute deadline.

| Observation | V16 FPX | V17 FPX | Corrected FPX |
|---|---:|---:|---:|
| Managed object shows Filled 1 during a Working callback, then reverts during logging | 0/8 | **8/8** | 0/8 |
| Callback quantity 2 while the mutable object shows 1 | 0/8 | **8/8** | 0/8 |
| Callback protective price differs by one tick | 0/8 | **8/8** | 0/8 |
| Independent account copy temporarily has the wrong order type after binding | 0/8 | **8/8** | 0/8 |
| Unchanged first-ID control | 0/8 | **8/8** | **8/8** |

These cover both directions, both protective legs and both entry-delivery timings.

V16 blocked this sequence because of its overly conservative first-ID treatment. V17 correctly removes that obstruction but exposes the underlying evidence losses. I also reproduced those losses on already identified orders in both versions.

The Filled case presents a competing-exit risk while execution and position updates are outstanding.

#### C# 7.3 correction

First, preserve the closing object's pre-log terminal and higher-fill evidence immediately after the successful closing-order validation at 1183.

```csharp
if (atCallback.Filled > filled ||
    (Terminal(atCallback.State) &&
     atCallback.State != orderState))
    ObserveUnbound(atCallback);
```

Second, retain the initial managed terms of the fixed protective orders used by these one-micro drills.

Add to `CloseState` at 133.

```csharp
public OrderObservation DrillTerms;
```

Before line 1184:

```csharp
if (c.Bracket && pType == 4)
{
    if (c.DrillTerms == null &&
        (orderState == OrderState.Working ||
         orderState == OrderState.Accepted))
        c.DrillTerms = atCallback;

    if (quantity != 1 ||
        atCallback.Quantity != quantity ||
        atCallback.Stop != stopPrice ||
        atCallback.Limit != limitPrice ||
        (c.DrillTerms != null &&
         !SameTerms(atCallback, c.DrillTerms)))
        ObserveUnbound(atCallback, true);
}
```

Before line 2776, preserve a contradictory account copy even after managed binding.

```csharp
if (match.DrillTerms != null &&
    (item.Quantity != 1 ||
     !SameTerms(item, match.DrillTerms) ||
     (Terminal(item.State) &&
      match.Ids.Count != 0 &&
      !match.Ids.Contains(item.Id))))
    ObserveUnbound(item, true);
```

Apply the same quantity and `SameTerms` test to the managed snapshot in `ClosingReady()` at 2806 and the frozen leg in `ProtectionSafe()` at 2933. Retain the observation with `RequireRefresh=true`. Set `wait` in the former and `dangerous=true` in the latter.

Use the terminal correction in §3.2 alongside this change.

I deliberately confined the fixed-term assumption to scheduled drills. Generalizing it to mutable multi-contract brackets requires separate qualification.

### 3.2 HIGH — The new terminal snapshot can certify the wrong protective terms

**Lines 1196 and 2786–2792. New v17 implementation defect.**

`TerminalLeg` is frozen from the mutable `Order` object. The actual callback supplies independent quantity, stop and limit values, which v17 logs but omits from its terminal comparison.

I reproduced both directions of failure.

- A cancellation callback supplies the correct protective price or quantity while the mutable object and account row agree on an incorrect value. V17 permits the emergency exit.
- The mutable object is temporarily wrong at callback time, then corrects to the actual callback terms. V17 retains the veto despite the subsequently correct refresh.

A contradictory leg with no proven ID can also be released by a newly appearing, unconfirmed ID on the reused reference.

#### C# 7.3 correction

Add this overload to `OrderObservation`.

```csharp
public OrderObservation(Order o, int qty,
    double stop, double limit, OrderType type) : this(o)
{
    Quantity = qty;
    Stop = stop;
    Limit = limit;
    Type = type;
}
```

Replace line 1196.

```csharp
if (c.Bracket)
{
    c.TerminalLeg = new OrderObservation(
        order, quantity, stopPrice, limitPrice,
        c.DrillTerms == null ? atCallback.Type :
        (c.Name == "Stop loss"
            ? OrderType.StopMarket
            : OrderType.Limit));

    if (c.DrillTerms != null)
        c.DrillTerms = c.TerminalLeg;
}
```

Add this disjunct to the refresh-conflict condition at 2789–2791.

```csharp
(match.DrillTerms != null &&
 (!match.Ids.Contains(item.Id) || item.Quantity != 1)) ||
```

Retain the existing OCO, settlement, visibility and execution requirements.

The combined experimental correction blocked the incorrect refreshes and released the corrected ones. It also preserved the inherited protective-alias controls.

### 3.3 BLOCKER — A previously settled closing handle can lose a transient fill during contention

**Lines 2687, 2932 and 3038–3046. Residual R93 §3.3 defect.**

The new protection inspection skips every `c.Settled` order before looking at the mutable handle.

I reproduced two sequences.

1. Both protective legs have reported Cancelled 0 and the shortage interval expires.
2. Alternatively, a first FPX reports Cancelled 0 and its 30-second refusal interval expires.
3. During the fourth quote read, the previously cancelled target or FPX object changes to Filled 1.
4. The account order collection is simultaneously busy.
5. The current submission is withheld.
6. The object returns to Cancelled 0 before the next audit, with the execution still outstanding.

**V17 submits the emergency FPX or the FPX retry on the next audit.**

Both directions reproduced both cases. With an available order collection, the contradictory observation was retained correctly.

#### C# 7.3 correction

Replace line 2932.

```csharp
if (c.Settled)
{
    var prior = new OrderObservation(c.Order);

    if (prior.State != c.State ||
        prior.Filled != c.Executed)
    {
        ObserveUnbound(prior, true);
        dangerous = true;
    }

    continue;
}

if (pex && c == attempt) continue;
```

The corrected version retained the adverse evidence independently of the account collection monitor. Clean contention still permitted a subsequent dispatch.

### 3.4 HIGH — The additional final entry queries reopen authorization intervals

**Lines 1008–1027. New v17 inspection intervals.**

The R93 cases at the original final option and fee reads are fixed.

I moved the simulated changes to the newly added queries.

| Change | V17 result |
|---|---|
| Previous execution commission amended during the fifth Simulation-name query | **Second entry submitted** |
| Previous execution replaced with a changed commission during the final cash query | **Second entry submitted** |
| Simulation option changes during the final cash query | **Entry submitted** |
| Silent cached cash change during the last clock query | **Entry submitted** |
| New exposure or working order during that clock query | **Entry submitted** |

Commission amendments were detected by the subsequent audit, after dispatch.

The clock mutation cases use the harness's playback-clock hook. I have not established that every simulated timing or settings mutation is possible on the running DEMO connection.

#### C# 7.3 correction

Immediately after 1017, before the existing scalar and cash-sequence tests:

```csharp
if (allowed && flat && type == 4)
{
    double last = ReadCash();
    CheckCommissions(true);

    allowed = ValidCash(last) &&
        Math.Abs(last - preCash) <= 0.005 &&
        DrillAllowed();

    flat = ExposureAgrees(true) &&
        ClosingReady(0, out _, out _, true);
}
```

Begin the scalar authorization at 1019 with:

```csharp
allowed = Connected() && !BacktestChain &&
    DrillSettingsValid() &&
    DrillAccount == liveAccount.Name;
```

Retain the nonblocking cash-sequence check and current lifecycle and parameter checks.

This withheld all 22 additional adverse dispatch cases. It closes the demonstrated intervals. Independent platform getters still cannot establish an atomic account snapshot.

Keep applied settings fixed during the rehearsal.

### 3.5 HIGH — The callback-established entry handle remains unobserved on a separate or null return

**Lines 1046–1071. Residual R93 §§3.5–3.6 defects.**

A synchronous Working callback can establish handle A. The managed entry method can subsequently return a different valid copy or null.

If A changes to CancelPending, Unknown, Filled or Cancelled immediately before return and reverts during the return log, line 1066 observes only `placed`.

I reproduced stale cancellation after 31 seconds on both directions and both return paths.

Separately, a terminal Cancelled 0 callback handle can silently become a Limit order while the returned copy remains a valid Market order. V17 retired the marker without HOLD. A previously blank callback ID silently becoming a new ID on a null return also escaped.

#### C# 7.3 correction

Extend the independent terminal check at 1046–1048.

```csharp
if (entryActive && entryTerminalState.HasValue &&
    entryOrder != null &&
    (entryOrder.Name != entryName ||
     entryOrder.Instrument != Instrument ||
     entryOrder.Quantity != qty ||
     !ExpectedAction(entryOrder, true) ||
     entryOrder.OrderType != OrderType.Market ||
     ((entryIds.Count != 0 ||
       !string.IsNullOrEmpty(entryOrder.OrderId)) &&
      !entryIds.Contains(entryOrder.OrderId))))
    LoseOwnership("conflicting managed entry return " +
        entryName);
```

Keep the existing `else if` validation of `placed`.

Replace 1064–1070.

```csharp
if (entryActive && !ownershipLost &&
    !entryTerminalState.HasValue)
{
    var handle = entryOrder == null ? null :
        new OrderObservation(entryOrder);

    var returned = placed == null ||
        object.ReferenceEquals(entryOrder, placed)
        ? null : new OrderObservation(placed);

    foreach (var obs in new[] { handle, returned })
        if (obs != null &&
            (VetoCancel(obs.State) ||
             Terminal(obs.State) ||
             obs.Filled > filledQty))
            ObserveUnbound(obs, VetoCancel(obs.State));
}
```

Freeze both observations before either can generate another log message.

The correction preserved the valid terminal identity and explicitly proven alias controls.

## 4. DEMO cash and commission evidence

### 4.1 What the new evidence establishes

Using the supplied observations:

| Item | Amount |
|---|---:|
| Starting cash | $50,000.00 |
| Current cash | $49,991.54 |
| Cash decrease | **$8.46** |
| Entry quantity | 9 |
| Apparent debit per micro | **$0.94** |
| Execution Commission and Fee fields | $0.00 |
| Gross realized PnL | $0.00 |

This is strong evidence of a cash posting outside the execution commission fields. Its attribution and the complete round-turn amount still require the closing evidence.

Two possibilities illustrate why the distinction matters.

| Posting behavior | Nine-micro total | Per-micro round turn |
|---|---:|---:|
| Entire charge collected at entry | $8.46 | $0.94 |
| Equal charge on both sides | $16.92 | $1.88 |

Neither amount should yet be configured as verified.

For the completed nine-micro trade, calculate gross PnL from the actual quantity-weighted execution prices.

```text
G = side × 2 × (sum(exit quantity × price)
                − sum(entry quantity × price))

R = (50000.00 + G − final cash) / 9
```

Include any independently documented unrelated cash postings in that reconciliation.

Also calculate the exit-side debit separately from the $49,991.54 observation. Preserve the three entry fills, every closing execution and all OCO dispositions.

### 4.2 First calibration trade with `VerifiedRoundTurn=-1`

**The existing procedure works for this purpose.**

Lines 1301, 1346 and 1381 accumulate `Execution.Commission`. A cash debit during the open trade does not itself interrupt ordinary position supervision.

Once the executions are reconciled and the trade is booked:

- Lines 2285–2286 set `expectedNetCash` to `NaN`.
- Line 2293 enters HOLD with `commission unverified`.
- Lines 2315–2316 still calculate the modeled result using `CostPerMicro`.
- Line 2390 prevents automatic confirmation.
- The recovery marker remains installed.

This is the desired calibration outcome even if every execution reports zero commission.

I independently reproduced it with the entry debit, synchronous and asynchronous entry delivery, both directions, stop, target and timed exits, and multiple hypothetical final charges.

The cash-only fee correction is **not required before the deliberately unverified calibration trade**. The live-order corrections in §3 are required first.

### 4.3 Subsequent ordinary trades

**Unmodified v17 cannot reconcile this posting model automatically.**

Suppose the measured round turn proves to be $1.88, execution commissions remain zero and a one-micro target earns $40 gross.

| Setting | Expected cash from $50,000 | Actual final cash | V17 result |
|---|---:|---:|---|
| `VerifiedRoundTurn=-1` | Unknown | $50,038.12 | Immediate calibration HOLD |
| `VerifiedRoundTurn=0` | $50,040.00 | $50,038.12 | Cash mismatch, marker retained, HOLD after 60 seconds |
| `VerifiedRoundTurn=1.88` | $50,038.12 | $50,038.12 | Immediate execution commission mismatch, marker retained |

There are **two independent fee comparisons**.

- Lines 2294–2295 issue the commission mismatch HOLD.
- Lines 2395–2396 prevent final confirmation even when the cash is exactly correct.

Both must be addressed.

Setting `VerifiedRoundTurn=0` is particularly unsafe as a workaround. I reproduced automatic retirement when an intermediate post-execution gross cash value matched the zero-fee expectation before the actual charge arrived.

`CostPerMicro=2` should remain unchanged. It controls modeled economics and sizing, independently of the actual cash charge.

### 4.4 Smallest correct cash-only adaptation

I recommend one explicit, default-disabled live property for the independently verified entry-side cash debit. Keep `VerifiedRoundTurn` as the independently measured total cash charge.

```csharp
[NinjaScriptProperty]
public double CashOnlyEntryPerMicro { get; set; }
```

Set its default to `-1`.

At validation, alongside line 2006:

```csharp
if (CashOnlyEntryPerMicro != -1 &&
    (!Finite(CashOnlyEntryPerMicro) ||
     CashOnlyEntryPerMicro < 0 ||
     !(VerifiedRoundTurn > 0) ||
     CashOnlyEntryPerMicro > VerifiedRoundTurn ||
     !DrillOnly || MaxMicros != 1 || Funded ||
     string.IsNullOrEmpty(DrillTimes)))
    Hold("invalid cash-only calibration");
```

Retain the existing exact DEMO account and Simulation authorization checks.

Add:

```csharp
private bool CashOnly
{
    get { return pType == 4 &&
        CashOnlyEntryPerMicro >= 0; }
}

private bool FeesAgree()
{
    return Finite(reportedFees) &&
        (CashOnly
            ? reportedFees == 0
            : Math.Abs(reportedFees -
                filledQty * VerifiedRoundTurn) <= 0.005);
}
```

Replace the fee mismatch expressions at **both** 2294 and 2395–2396 with `!FeesAgree()`.

Keep the existing expected cash calculation at 2285–2286.

At 2292, preserve the delayed entry-posting protection using the measured cash debit.

```csharp
double possibleEntry = CashOnly
    ? filledQty * CashOnlyEntryPerMicro
    : entryFees;

ambiguousCash = change < -0.005 &&
    change >= -possibleEntry - 0.005;
```

Without this last change, `entryFees` remains zero and the existing ambiguity protection becomes ineffective on this connection.

Retain all of the following:

- Execution identity, quantity and price checks.
- `CheckCommissions()` and amendment detection.
- A matching USD CashValue event after the last execution.
- Agreement between the event, cached cash and calculated net cash.
- The zero-net movement-and-return requirement.
- Flatness, OCO settlement, account ownership and final marker replacement checks.

The experimental version adds one property, bringing the total to 29. The evaluation engine and format-9 record remain unchanged.

### 4.5 Experimental cash results

With an illustrative $0.94 entry debit and $1.88 verified round turn:

| One-micro outcome | Actual net | Model net | Corrected behavior |
|---|---:|---:|---|
| 40-tick stop | −$21.88 | −$22.00 | Confirm |
| 80-tick target | +$38.12 | +$38.00 | Confirm |
| Four-tick favorable timed exit | +$0.12 | $0.00 | Confirm |
| Unchanged-price exit | −$1.88 | −$2.00 | Confirm with matching post-execution cash |
| Two-tick favorable exit | −$0.88 | −$1.00 | Manual reconciliation due to possible entry-side overlap |

The last case deliberately preserves the conservative ambiguity rule.

If $0.94 proves to be the entire round turn collected at entry, an unchanged-price exit would instead overlap the entry debit and require manual reconciliation.

The extended tests also retained the marker for missing post-execution events, cached-only changes, incorrect cash, amended commissions and unexpected positive execution fees.

**Do not automatically infer cash-only mode merely because a particular execution reports zero.** Enable it only after the connection's posting behavior has been independently established.

## 5. `BacktestChain=true`

**I found no v17 change reachable in the supported historical evaluation path that changes the regression.**

| Changed region | Evaluation effect |
|---|---|
| `CloseState.TerminalLeg`, 133 | Live closing ledger only |
| `SubmitLive()`, 1002–1072 | Excluded by the branch at 769 |
| `OnOrderUpdate()`, 1129–1196 | Historical branch returns at 1124 |
| `FirstId()`, `Remember()`, `CloseFor()` | Live order identity handling |
| `ObserveUnbound()` and `ClosingReady()` | Live supervision |
| `ProtectionSafe()` and `TrySubmitExit()` | Live protection and FPX handling |

Realtime chain mode remains refused at 393–397.

I independently replayed **2,670,437 observed primary bars across 1,965 trading dates** using the local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V17 baseline | 3,853 | 2,368 | 958 | 0 |
| V17 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V17 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all three runs | 3,853 each | 2,368 | 958 | 0 |

All ten modeled session-end entry cancellations matched.

The complete normalized CSV digest, including the header and final row, was:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared the three archived harness CSVs against the installed-v3 reference.

### Later

The following remain outside this installation's evaluation acceptance.

- Funded historical reuse of an earlier cancelled FPX identity and the resulting erroneous payout.
- Synchronous funded historical exit execution before managed return confirmation.
- Strict funded coverage failure on 10 September 2020.
- Temporary missing OCO evidence across multiple protective brackets.
- Full nine-micro qualification through actual exit executions, commission posting, cleanup and recovery.
- Broader qualification of mutable protective terms outside the fixed one-micro drill path.

## 6. Installation and DEMO reconciliation

I inspected the adjacent installation material for the R93 prerequisites.

| File | Current finding |
|---|---|
| `../install_1215/target.env` | Correct tentative v17 digest and identifying text |
| `../src/FastPass50K.cs` | Still `715f7b5c…`. The installation guard correctly refuses it |
| `../install_1215/install_1215.sh`, 141–163 | Updated to consume a completed-history reconciliation receipt |
| `../rehearsal/demo_reconcile.py`, 21–31, 55–82 | Now permits completed trades and prints the execution history and cash |
| `../rehearsal/fp_1_configure_v11.py`, 52 | Still sets `AccountStartBalance` to zero |
| Supplied original rehearsal settings, 57 | Still specifies 40 micros |

The reconciliation workflow has improved since R93. Its `READY TO REBASELINE` result still cannot establish the complete financial reconciliation by itself.

In particular, the script sums execution Commission and Fee fields, but does not independently compare the execution-derived gross result with the actual cash change. The new evidence demonstrates why this matters.

Before using that receipt:

1. Confirm all nine entry micros and all nine exits, terminal order states, all three OCO groups and account-wide flatness.
2. Disable v3 and verify that no subsequent order or execution remains outstanding.
3. Independently reconcile starting cash, gross proceeds, the $8.46 debit, exit-side charges and final USD cash.
4. Preserve the v3 source, state, logs and account evidence. Document the explicitly new simulation evaluation.
5. Use the **recorded final cash** as the explicit `AccountStartBalance` in the one-micro row.

Require the initial format-9 record to show zero confirmed profit, zero modeled profit, zero daily result, relative floor −$2,000, empty status and no outstanding recovery marker.

The final exit and cash evidence had not yet been supplied for this review. I cannot certify the completed DEMO reconciliation.

## 7. Installation decisions for Tuesday 15 December

| Planned activity | Unmodified v17 | Requirements |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the reviewed source digest, compile and verify the loaded build. Complete the installed baseline and extreme full-file comparisons with applied-parameter evidence. |
| **Flat-account tests** | **YES, conditional** | Complete §6. Use empty `DrillTimes`, `DrillOnly=true`, `MaxMicros=1`, evaluation mode, explicit starting cash and no outstanding orders or exposure. Establish the clean baseline before handoff testing. |
| **First one-micro calibration trade** | **NO** | Correct §§3.1–3.5. Hash and compile the corrected build, repeat callback qualification and installed regressions, pass the flat-account tests and demonstrate independent recovery. Use `VerifiedRoundTurn=-1`. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding requirements, successfully calibrate, reconcile the marked trade while stopped and implement §4.4 if positive charges remain absent from execution records. Restart with independently measured values. |

### First calibration configuration

| Setting | Required value |
|---|---|
| Connection | Simulation |
| Account | Exact dedicated DEMO identity |
| Instrument | Active MNQ 03-27 |
| Series | One-minute Last, matching ETH templates |
| `BacktestChain` | `false` |
| `Funded` | `false` |
| `DrillOnly` | `true` |
| `MaxMicros` | `1` |
| `DrillTimes` | One explicitly chosen Chicago time |
| `DrillSide` | Explicit `1` or `-1` |
| Stop / target / hold | 40 ticks / 80 ticks / 10 minutes |
| `VerifiedRoundTurn` | `-1` |
| `CashOnlyEntryPerMicro`, if added | `-1` |
| `CostPerMicro` | `2` |

Require an advancing successful heartbeat, demonstrated independent recovery authority and a designated recovery operator before exposure.

The intended calibration outcome remains a completed flat trade, an immediate unverified-commission HOLD, a retained recovery marker and independent stopped reconciliation.

## 8. Required fixes and final assessment

Before calibration:

1. Preserve contradictory protective callback arguments, mutable closing fills and post-binding term changes.
2. Construct terminal refresh evidence from the callback's actual terms and require proven protective identity.
3. Inspect previously settled closing handles despite account collection contention.
4. Close the demonstrated final drill authorization and prior-commission inspection intervals.
5. Freeze both managed entry handles before return logging and independently validate the terminal callback handle.

Before ordinary observations, additionally separate verified cash charges from reported execution commissions if the completed DEMO evidence confirms cash-only fees.

Retain R93's installation, baseline, manual-handoff and independent-recovery qualifications.

The changes can remain confined to live supervision and one explicit live fee setting. The historical evaluation engine needs no correction arising from this review.

**RESULT: READY FOR DRILLS AFTER FIXES**