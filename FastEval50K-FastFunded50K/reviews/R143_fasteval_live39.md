# FastEval50K v42 — Thirty-ninth live-mode review

**Approve v42 for the evaluation regressions, supervised flat-account tests and first one-micro DEMO calibration. Require the small corrections in §3 before ordinary DEMO observations.**

All twenty disputed harness expectations are legitimate consequences of stricter safeguards. I accept the corrected fixtures. The implementer's sole reason for reporting `NOT COMPLETE` is resolved.

I independently found additional ordinary-path defects, including two that can authorize competing exits. I reproduced them and tested the corrections together in memory.

## 1. Implementation verification

### Source and compilation

The SHA-256 of `FastEval50K_v42.cs` matches `compile_SHA256SUMS` exactly.

```text
4d1c88b934f1b7d34d7215477be5d92ca807aba67ca57572bf15b6d87ccb8fb3
```

The supplied compilation receipt reports zero errors and zero warnings. Its separate output hash differs from the source hash, as expected.

The supplied diff matches the actual v41-to-v42 differences byte-for-byte. All 163 harness manifest checksums passed.

I independently compiled both versions using Roslyn C# 7.3 with warnings treated as errors and the supplied NinjaTrader substitutes. The combined experimental corrections also compiled successfully.

All work was read-only, offline and without other agents. Compiler output, historical replay files and callback-test storage used anonymous memory. For live callback testing I substituted an in-memory implementation of the filesystem operations, including exclusive file ownership. This does not establish Windows filesystem behavior.

### 1.1 Work-list disposition

Line numbers throughout this review refer to the delivered v42 source.

| Work item | V42 lines | Disposition | Finding |
|---|---:|---|---|
| A §4.1 / 2.1 Connection | 6689–6816 | Applied correctly | Startup policy preserved. Reconnect remains diagnostic. |
| A §4.1 / 2.2 FPX | 689–711, 6292–6432 | Partly | Repeated authority checks implemented. Residual bracket and cash defects remain. |
| A §4.1 / 2.3 Cancellation | 3928–4005 | Partly | Closing inspection and actual remainder now enforced. An explained partial close can still prevent cancellation. |
| A §4.1 / 2.4 Entry references | 471–495, 555–565, 3716–3739 | Applied correctly | Retained handles, proven IDs and independent corroboration implemented. |
| A §4.1 / 2.5 FPX references | 3818–3861, 6393–6423 | Applied correctly | Managed returns and separate synchronous aliases retained and checked. |
| A §4.1 / 2.6 Protection | 394–432, 580–613, 5429–5466 | Partly | Stronger pair and terminal checks. A filled leg can still leave a working sibling that is counted against another lot. |
| A §4.1 / 2.7 A Exposure | 616–629, 3324–3333, 5347–5355 | Partly | Exposure reductions retained. Delayed increasing position callbacks can produce a false permanent reduction. |
| A §4.1 / 2.7 B–C History | 957–1157, 1349–1509, 2565–2675 | Partly | Execution history substantially strengthened. Previously observed cancelled order rows can escape retention. |
| A §4.1 / 2.8 A–B Fees | 334–391, 3516–3528, 4961–4993 | Applied correctly | Throwing, amended and replacement commission evidence checked. |
| A §4.1 / 2.8 C Entry | 2684–2918 | Applied correctly | Final cash, flatness, inventory, clock, service and worker checks implemented. |
| A §4.1 / 2.8 D Commitment | 713–728, 4622–4726, 5000–5085 | Applied correctly | Repeated post-flush checks and locked replacement implemented. |
| A §4.2 Execution conflicts | 306–391, 436–469, 3473–3695 | Applied correctly | Object/callback agreement, ID collisions, cumulative averages and uncredited executions checked. |
| A §4.3 False empty retirement | 306–311, 3097–3119, 5096–5098 | Applied correctly | Impossible counts and late fills after zero retirement are rejected. |
| A §4.4 Protective evidence and quotes | 498–510, 580–613, 6173–6279 | Partly | Original RFF2 examples addressed. Additional stop-touch and sibling timing cases remain. |
| A §4.5 Cash | 639–711, 4807–4869, 5028–5056 | Partly | Entry and commitment changes addressed. Current cash authorization cannot distinguish a proven partial close from an unexplained movement. |
| A §4.6 Commission exception | 3516–3528, 3673–3695, 6480–6486 | Applied correctly | Valid execution quantity survives a throwing getter. |
| A §4.7 Used-account startup | 4409–4413, 5150, 5189–5229 | Applied correctly | Visible prior activity blocks first initialization. First funded day evaluates STUCK. |
| B §5.1 Callback evidence | 313–391, 3068–3176, 3540–3599 | Partly | Remaining retired-order visibility defect in §3.3. |
| B §5.2 Protective verification | 394–613, 5786–5818 | Partly | Remaining sibling, callback-state, initial binding and repeated reduction defects. |
| B §5.3 Dispatch | 689–711, 3928–3996, 6328–6376 | Partly | Strong general checks. Specific veto and false-veto corrections below. |
| B §5.4 Durable accounting | 957–1157, 4622–4739, 5000–5111 | Partly | Commitment itself is substantially improved. Preserve missing retired rows through the next authorization. |
| B §5.5 R135/R137 §§2.1–2.6 | 784–1157, 1349–1509, 5160–5259 | Partly | Weighted history, independent enrichment, originals and rollover applied. One order-visibility gap remains. |
| C R140 later batch and §§2.7–2.9 | 221–271, 498–711, 3885–3918, 6770–6816 | Partly | Contention and ambiguous allocation fail closed. Additional normal multi-fill sequences need the corrections below. |
| D Multi-micro qualification | `Multi42.cs`, `Boundary42.cs` | Applied correctly within the specified matrix | All 656 supplied cases pass. My additional scenarios extend its coverage. |

**A, B and C are substantially implemented. D is delivered and reproducible.** No work-list category was omitted wholesale.

### 1.2 Drill preservation and log compatibility

**PASS for the authorized type 4 path.** I found no newly introduced normal-path drill defect.

The new ordinary machinery is separated through `authorizedOnly`, `pType != 4` and the ordinary callback wrappers. The authorized drill retains the one-micro deadline, fee handling, Simulation restrictions, scheduling rules and historical checks.

The connection exemption remains restricted to the empty-schedule observation configuration. A scheduled start is still ineligible.

All 29 strategy properties, namespace, class, state directory and format 9 remain unchanged.

The FPX ceiling remains two requests per reservation at 6301–6304, with the 30-second refusal interval and exhaustion notice intact.

The string-token audit produced 763 v41 tokens and 791 v42 tokens.

| Exact addition or replacement | Count |
|---|---:|
| `FastEval50K v41, module ` → `FastEval50K v42, module ` | 2 |
| `incomplete account evidence` | 8 |
| `inconsistent trade evidence` | 3 |
| `prior activity requires reconciliation` | 1 |
| `unexplained account history` | 1 additional occurrence |
| `Stop loss` | 3 comparison occurrences |
| Empty string | 12 additional occurrences |

The existing `unconfirmed entry ID, verify and cancel the remainder manually now ` text moved unchanged.

**No existing diagnostic was rewritten**, apart from the required build identifiers at 1810 and 4396.

I checked the additions, fault wrappers and active waiting forms using the supplied `evidence_1215/log_grammar.py`. They passed. The harness grammar copy is identical to the supplied grammar.

### 1.3 Independent qualification

| Exercise | Groups | Assertions | Result |
|---|---:|---:|---|
| Corrected callback suite | 10,741 | 93,277 | PASS |
| Corrected instrumented suite | 10,779 | 93,444 | PASS |
| Startup | 72 | 566 | PASS |
| R135 | 908 | 8,542 | PASS |
| R137 | 700 | 6,078 | PASS |
| Multi42 | 520 | 2,356 | PASS |
| Boundary42 | 136 | 584 | PASS |
| Reconstructed Wednesday calibration, v41 | 195 | 2,921 | PASS |
| Reconstructed Wednesday calibration, v42 | 195 | 2,921 | PASS |

The corrected complete callback logs matched the archived v41 PASS logs byte-for-byte, including all 360 permutations in each build. The two reconstructed evening logs also matched byte-for-byte.

The Wednesday suite reconstructs R140's independent additional fixtures. The original independent executable matrix was not included, so exact identity with that earlier implementation cannot be established.

## 2. Ruling on the twenty changed expectations

I independently reproduced the original **14 failures in the normal harness and 20 failures in the instrumented harness**, including the six additional instrumentation failures.

I inspected the original cases, `fixtures42.py`, their actual callback evidence and the corrected controls.

| # | Original case | Ruling | Reason |
|---:|---|---|---|
| 1 | 3.5 return debit invalid baseline | Accept | An invalid cash event cannot be erased by subsequent valid observations. The original target price was also invalid. |
| 2 | R87.1 earlier FPX | Accept | Two unsupported historical fills reused one ID and appeared after startup. The replacement uses independently backed history at restart. |
| 3 | R87.2 entry lag pending sibling | Accept | CancelPending followed by Working cannot establish terminal resolution of the cancellation. |
| 4 | R87.4 verified remainder Working | Accept | Four reported fills had no corresponding execution or exposure evidence. |
| 5 | R87.4 verified remainder Accepted | Accept | Same missing execution evidence. |
| 6 | R87.4 verified remainder PartFilled | Accept | Same missing execution evidence. The corrected case proves the actual four-unit position. |
| 7 | R87.5 silent and then proven entry alias | Accept | The disputed managed object cannot independently corroborate its own restored identity. |
| 8 | R87.7 net real | Accept | A two-tick profitable fill was supplied against an 80-tick target. The corrected limit preserves the intended zero-net economics. |
| 9 | fee clean | Accept | The duplicate callback helper also inserted a second collection row with the same execution ID. Genuine callback redelivery remains accepted. |
| 10 | retry reset | Accept | The original target filled 19 points below its limit. The second reservation also reused the previous OCO. |
| 11 | balance −396 | Accept | A losing long exit cannot be a successful sell-limit target below its limit. Reclassification as a stop preserves the intended economics. |
| 12 | R89 3.2–3.3 operator tries during retire | Accept | Invalid target pricing prevented the test from reaching retirement. The corrected case exercises the actual gate. |
| 13 | R89 4.5 live duplicate copy confirmed | Accept | The original created duplicate collection evidence and supplied an invalid target price. |
| 14 | R89 4.5 live duplicate mutated original | Accept | In addition to the duplicate-row and price problems, the original managed identity actually changed. Continued recovery is appropriate. |
| 15 | Injected precommit cash | Accept | Invalid target pricing prevented arrival at the cash injection. The corrected case verifies marker retention. |
| 16 | Injected precommit disconnect | Accept | Same premature veto. The corrected disconnect reaches the intended boundary. |
| 17 | Injected precommit termination | Accept | Same premature veto. The corrected termination prevents replacement. |
| 18 | Injected precommit fee | Accept | Same premature veto. The corrected commission amendment prevents replacement. |
| 19 | Injected precommit manual | Accept | Same premature veto. The corrected manual intervention prevents replacement. |
| 20 | Commit locks | Accept | The original never reached the hook, leaving its worker references null. The corrected case demonstrates both replacement locks. |

**Disposition — 20 legitimate changes, zero regressions among those twenty.**

Retain both the original failing receipts and corrected fixtures in the archive. Do not weaken production checks to restore the superseded expectations.

## 3. Required ordinary-path corrections

I tested the following corrections cumulatively against the delivered code. The experimental build passed both complete corrected callback suites, all 656 new ordinary cases, startup, the reconstructed 195-case calibration and the historical comparisons.

I also ran 260 additional comparative scenario executions per build across types 2 and 3 and both directions, followed by separate partial-entry cancellation probes.

The following are local C# 7.3 changes. All line references use the original v42 numbering.

### 3.1 HIGH — A surviving sibling can be counted as protection for another lot

**Lines 580–613, 5429–5465 and 6173–6258.**

Two separately filled micros at the same price receive separate brackets. The first target fills, its stop remains Working, and the other pair is delayed or already cancelled.

The current logic can allocate the first pair's surviving stop to the remaining micro. It reports `stop coverage 1/1` and authorizes FPX while that stop can still execute.

I also reproduced the reciprocal stop-fill case, with a surviving target and an emergency exit after the shortage interval.

All sixteen adverse variants dispatched an FPX. The correction blocked all sixteen. The independently protected residual controls still dispatched.

**Correction.** At 596 replace the beginning of the target condition with:

```csharp
if (target != null && (b == null ||
    stop.Settled != target.Settled ||
    b.Quantity != a.Quantity ||
```

Keep the remainder of the condition unchanged.

Both legs of an OCO must have compatible settlement status before their group can be used to establish residual protection.

### 3.2 HIGH — Callback-only cancellation and stop touches can escape the veto

**Lines 498–510, 3205–3211 and 6525–6535.**

There are two separate delivery sequences.

- The protective callback reports CancelPending or Unknown while the mutable object already displays Working. A subsequent Working report releases FPX without terminal cancellation evidence.
- The stop arrives first. The executable quote reaches the stop while its target is still missing. The ordinary audit skips protection inspection, the quote recovers, the target arrives, and FPX is authorized despite the earlier touch.

Both sequences reproduced in both directions and trade types.

**Correction A.** At 3206 change only the condition selecting the existing cancellation-evidence block.

```csharp
if (c.Bracket &&
    (VetoCancel(orderState) || VetoCancel(atCallback.State)))
```

Keep the existing `ObserveUnbound` body.

**Correction B.** Extract the existing ordinary stop sampling at 503–510 into this helper.

```csharp
private void SampleOrdinaryStops()
{
    if (!closes.Exists(c => c.Name == "Stop loss" &&
        c.Terms != null && !c.Settled)) return;

    double q = pSide > 0 ? GetCurrentBid() : GetCurrentAsk();
    if (Finite(q) && q > 0)
        foreach (var c in closes)
            if (c.Name == "Stop loss" &&
                c.Terms != null && !c.Settled &&
                pSide * (q - c.Terms.Stop) <= 0)
                c.Triggered = true;
}
```

Replace 503–510 with:

```csharp
if (!watching || submittingEntry || pex)
    SampleOrdinaryStops();
```

Inside the early-return branch at 6525, immediately before `protectionAge.Reset()`:

```csharp
if (pType != 4 && !pex)
    SampleOrdinaryStops();
```

This preserves the normal authorization read sequence and records touches during incomplete inspection. The manual-intervention regression remains unchanged.

### 3.3 HIGH — Previously visible cancelled orders can disappear before retirement

**Lines 730–744, 533, 5855 and 5073–5080.**

`RetireViews()` populates `seedOrders` from the last account snapshot. Earlier observations are retained separately in `observedOrders`, but ordinary retirement does not use them.

I removed an already observed entry before its Cancelled 0 callback. V42 retired and submitted the next reservation. I also reproduced this after an observed stop disappeared before a valid target close.

These require collection visibility changes alone.

**Correction.** Replace 741 with:

```csharp
if (lastOrderRows.Contains(id) ||
    (id == a.Id && observedOrders.Contains(id)))
    seedOrders.Add(id);
```

The current terminal ID retains the earlier visibility requirement. Superseded aliases keep their existing treatment.

The correction blocked all eight disputed subsequent entries. A callback-only zero cancellation that never appeared in the account inventory still permits a subsequent reservation.

### 3.4 HIGH — Increasing position callbacks can be mistaken for completed exits

**Lines 616–629 and 3329–3330.**

A three-micro entry fills as one plus two. The cumulative entry report or execution stream reaches three before the earlier one-micro position callback arrives. The position callbacks subsequently progress from one to three.

V42 records `minimumClosed=2`. No units have closed. Even after the ledger, all position views and both protective pairs agree, the scheduled FPX remains blocked.

I reproduced sixteen delayed-position variants. All sixteen dispatched correctly with the correction.

**Correction.** Replace 625–626 with:

```csharp
bool prefix = open >= filledQty;
if (callback && !prefix && open > 0 && exitQty == 0)
{
    int cumulative = 0;
    foreach (var lot in lots)
        if ((cumulative += lot.Qty) == open)
        {
            prefix = true;
            break;
        }
}

if (callback &&
    (open == 0 || open < positionPeaks[index] || !prefix))
    minimumClosed = Math.Max(minimumClosed,
        Math.Max(entryReported, filledQty) - open);
```

Keep 627–628 unchanged.

The existing peak comparison still captures genuine reductions. Flat callbacks, wrong-side positions and excess quantities retain their vetoes.

### 3.5 HIGH — Legitimate repeated protective reductions lose exit authority

**Lines 394–407 and 455–456.**

I reproduced two normal partial-FPX sequences.

1. An interchangeable three-unit bracket reduces from three to two and then one as two FPX executions arrive. The earlier two-unit observation becomes permanently invalid because `ProvenView` accepts only the original and latest sizes.
2. A two-unit protective reduction arrives just before the corresponding one-unit FPX execution callback. `AcceptTerms` immediately loses ownership.

Both prevent a correctly sized retry after the refusal interval.

**Correction.** Add to `CloseState` after 1571:

```csharp
public readonly HashSet<int> Sizes = new HashSet<int>();
```

At 396 replace the initial quantity comparison with:

```csharp
if (!SameTerms(leg, report) ||
    (leg.Quantity != report.Quantity &&
     (!c.Bracket || leg.Quantity > report.Quantity)) ||
```

Keep the existing `c.Terms` comparison following that expression.

Replace 403–404 with:

```csharp
if (!c.Bracket ||
    report.Quantity > c.Terms.Quantity ||
    c.TerminalQty >= 0) return false;
```

Immediately before 406:

```csharp
c.Sizes.Add(report.Quantity);
```

Replace 455–456 with:

```csharp
if (c != null && c.Bracket &&
    !c.Sizes.Contains(a.Quantity))
    return false;
```

Keep the aggregate reduction check at 612:

```csharp
return reduced <= MarketClosed() &&
    (!complete || Array.TrueForAll(available, q => q == 0));
```

That existing check withholds authorization until the actual market-close quantity supports the reductions. An early report may wait for its execution without permanently invalidating the reservation.

The corrected build allowed one retry for the correct residual quantity in all eight cases. The distinct-price ambiguous allocation controls remained blocked.

### 3.6 HIGH — Legitimate first protective identity enrichment can disable the timed exit

**Lines 394–407, 421–424, 436–446 and 3808–3841.**

A Working protective object appears in the account collection with blank ID and OCO before its first genuine managed report. The same unchanged object subsequently receives both identifiers.

`FirstId()` recognizes this relationship during binding. The ordinary `fillViews` check separately rejects the original blank OCO forever.

The result was no timed exit or clean retirement despite subsequently proven protection.

**Correction.** Combine this with §3.5.

At 1602:

```csharp
public bool RequireRefresh, FirstBound;
```

Replace 399 with:

```csharp
if (c.Terms == null)
{
    c.OriginalQty = report.Quantity;
    if (c.Bracket && c.Ids.Contains(report.Id))
        foreach (var v in fillViews)
            if (!v.RequireRefresh &&
                FirstId(v, leg) && FirstId(v, report))
                v.FirstBound = true;
}
```

At 424 replace the OCO comparison with:

```csharp
(!a.FirstBound &&
 (c.Oco ?? "") != (a.Oco ?? ""))) return false;
```

Only earlier observations of the identical object satisfying the existing strict `FirstId` predicate receive this allowance.

The corrected cases accepted legitimate first enrichment. Different objects, conflicting initial groups, changed prices, missing IDs and subsequent identifier withdrawal remained blocked.

### 3.7 HIGH — An independently explained partial-close posting can prevent both cancellation and liquidation

**Lines 639–685, 689–710, 3946–3993 and 5870–5871.**

A micro closes at its actual target while two independently protected micros remain. The closing execution is credited, its sibling is cancelled, and a matching cash event arrives afterwards.

The strategy permanently sets `closeHint`. It cannot distinguish this already credited closing movement from another possible closing fill.

I also reproduced the flat-but-partially-filled entry case. One of three requested micros filled and closed. A valid post-execution cash posting arrived before the sibling cancellation. The remaining two-unit entry was never cancelled.

This is distinct from an unexplained split debit. The corrected release must require execution-backed cash, a post-execution event and the independently agreeing cache.

**Correction.** Add beside `minimumClosed` at 215:

```csharp
private bool partialCash;
```

Reset it in `ResetOrdinary()`:

```csharp
partialCash = false;
```

Add before `OrdinaryCashSafe`:

```csharp
private bool MatchedPartial(double value)
{
    if (exitQty == 0 || tradeBooked ||
        authorizedFee < 0 || feeConflict || earlyFee ||
        !Finite(reportedFees) ||
        reportedFees > filledQty * authorizedFee + 0.005 ||
        cashSequence <= executionSequence ||
        cashReturnSequence > preSequence ||
        !ValidCash(value) || !ValidCash(eventCash) ||
        Math.Abs(eventCash - value) > 0.005)
        return false;

    double net = preCash - reportedFees;
    foreach (var f in realized)
    {
        var c = f.Close;
        if (!c.Settled || c.Terms == null ||
            (!c.Bracket &&
             lots.Exists(l => l.Stop != lots[0].Stop)))
            return false;

        double basis = !c.Bracket ? epx :
            c.Name == "Stop loss"
                ? c.Terms.Stop + pSide * pSt * TickSize
                : c.Terms.Limit - pSide * pTg * TickSize;

        net += pSide * (f.Price - basis) * f.Qty * 2.0;
    }

    foreach (double v in observedCash)
        if (Math.Abs(v - preCash) > 0.005 &&
            Math.Abs(v - net) > 0.005 &&
            Math.Abs(v - preCash + entryFees) > 0.005)
            return false;

    return Math.Abs(net - value) <= 0.005 &&
        Math.Abs(net - preCash) > 0.005 &&
        (net > preCash ||
         net < preCash - entryFees - 0.005);
}
```

The `2.0` is the MNQ point value already enforced by DataLoaded at 1833–1834. It avoids another platform getter under `cashLock`.

Immediately after 678, while holding `cashLock`:

```csharp
partialCash = MatchedPartial(value);
```

At 680 replace the beginning of the return expression with:

```csharp
return !drillInvalidEvent &&
    (!dispatch || partialCash ||
```

Keep the existing remaining expression.

At 709 replace `!closeHint` with:

```csharp
(!closeHint || partialCash)
```

Replace 5870 with:

```csharp
if (remaining > 0 &&
    ((closeHint && (pType == 4 || !partialCash)) ||
     (pType != 4 && minimumClosed > exitQty)))
```

This preserves the original hint and permits a narrowly evidenced exception during authorization. It does not modify fee verification, durable commitment or the two-request ceiling.

The experimental cases released correctly attributed partial targets, stops and residual cancellations. Early cash, wrong amounts, unexplained split amounts, unverified fees, absent events, outstanding siblings, extra executions and fee amendments remained vetoed.

### 3.8 Combined correction verification

| Exercise | Experimental result |
|---|---|
| Roslyn C# 7.3 standalone with offline services | PASS |
| Corrected ordinary callbacks | 10,741 groups, 93,277 assertions |
| Corrected instrumented callbacks | 10,779 groups, 93,444 assertions |
| Multi42 and Boundary42 | 656 groups, 2,940 assertions |
| Startup | 72 groups, 566 assertions |
| Reconstructed Wednesday calibration | 195 groups, 2,921 assertions |
| Evaluation | All five comparisons identical |
| Funded v10 | All six output files identical |

The corrections above are recommendations tested together in memory. They have not been written into the delivered source or compiled against the installed NinjaTrader assemblies.

### Later list before real money

- Provider replacement objects with contradictory identities, disappearing attachments or simultaneous amendments.
- Repeated identities whose historical aliases disappear independently across provider snapshots.
- Split debit schedules, intermediate gross cash and multiple distinct partial cash postings requiring stopped reconciliation.
- Fee or service changes after the last successful sampling operation.
- Concurrent delivery during the managed call itself and recovery after a refused callback.
- Actual protective, FPX and platform fills that execute competitively despite correct authorization.
- Incomplete reconnect replay and independent reconstruction of missing execution history.
- Historical evaluation duplicate execution delivery.
- Funded historical synchronous FPX binding and contradictory reserved target-distance evidence.
- Installed-provider order states, Windows sharing semantics and sustained callback-load qualification.

## 4. `BacktestChain=true`

**No new evaluation or funded v10 trading regression.**

I regenerated the minute observations from the local `rawV_MNQ.npz` archive and ran fresh v41, delivered v42 and experimentally corrected v42 builds.

The live wrappers bypass ordinary ledger protection in historical chain mode. Historical authorization returns through 1931. Historical order and execution accounting retain their separate branches at 3011 and 3382.

The changed build identifier is intentional. I found no changed historical trading calculation.

### 4.1 Evaluation

Each run processed 2,670,437 primary bars over 1,965 trading dates.

| Configuration | Trades | Changed fields |
|---|---:|---:|
| Baseline | 3,853 | 0 / 53,942 |
| Documented extreme | 3,853 | 0 / 53,942 |
| Archived queue | 3,853 | 0 / 53,942 |
| Maximum cash-only | 3,853 | 0 / 53,942 |
| Installation queue | 3,853 | 0 / 53,942 |

Each produced 2,368 evaluation accounts, 958 passes and ten session-end cancellations.

All five outputs matched fresh v41, the archived receipts and the local installed reference after LF normalization.

Common SHA-256:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

### 4.2 Funded v10 historical simulation

| Run | Trades | Payout rows | Result |
|---|---:|---:|---|
| Strict through September 9, 2020 | 431 | 0 | COMPLETE |
| Strict full range | 432 | 0 | FAILED on September 10, 2020 |
| Diagnostic full range | 3,163 | 45 | COMPLETE with four exceptions |

All 37,956 shared trade values and 180 shared payout values matched the supplied v10 references.

The four diagnostic exceptions remain unchanged.

| Missing session end | Flat rollover |
|---|---|
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

Strict full-range completion remains unavailable. The diagnostic payout file contains four exception records in addition to its 45 simulated payout rows.

The inherited historical limitations identified by R140 remain separate from this ordinary live correction round.

## 5. Approval decision

These decisions distinguish the delivered v42 source from the experimentally corrected code.

| Activity | Delivered v42 | After §3 |
|---|---|---|
| Evaluation regressions | **YES** | **YES** |
| Supervised flat-account tests | **YES** | **YES** |
| First supervised one-micro DEMO calibration | **YES** | **YES** |
| Ordinary supervised one-micro DEMO observations | **NO** | **YES** |
| Ordinary supervised multi-micro DEMO observations | **NO** | **YES** |
| Real-money use | **NO** | **NO** |

### Tonight's calibration

Retain the already approved v41 installation for tonight. There is no calibration benefit requiring a last-minute replacement with v42.

The v42 authorized drill path also passes the strategy-code qualification. The existing conditions remain applicable, including independent confirmation of the 50,565.08 baseline, nine historical orders, five executions, connected services, flatness, advancing audits, manual handoff and the reconciled December 17 trading date.

The scheduled-start exemption remains unavailable.

### Ordinary observations

The §3 corrections are sufficient for my **strategy-code approval for supervised ordinary DEMO observations**.

Actual operation also requires the existing installation and calibration prerequisites. In particular, ordinary trades do not acquire the drill's cash-only authorization by setting `MaxMicros=1`.

If calibration establishes cash-only charges with zero execution commissions, the current ordinary fee-validation mechanism cannot automatically reconcile that posting model. Resolve that specific evidence before treating ordinary automatic accounting as qualified.

### What still separates v42 from real-money approval

Besides calibration and fee verification:

1. Incorporate the §3 corrections and obtain a matching installed-assembly compiler receipt, source checksum and loaded module identity.
2. Demonstrate ordinary one-micro callback delivery, protection, cancellation, timed liquidation and final reconciliation on the installed Simulation connection.
3. Demonstrate separate multi-micro entry prices, multiple protective groups, partial cancellation, residual FPX sizing and cleanup under actual provider delivery.
4. Establish observed behavior under connection loss, callback overlap, collection contention and exclusive manual intervention, including recovery from an uncertain outstanding request.
5. Complete the later qualification list to the extent required by observed provider behavior and obtain the owner's explicit full approval.

The funded successor must inherit the corrected shared live implementation and receive its own qualification after transformation.

The twenty legacy expectation changes require no further implementation work. The remaining ordinary DEMO code work is confined to §3.

RESULT: READY FOR ORDINARY DEMO OBSERVATIONS AFTER FIXES