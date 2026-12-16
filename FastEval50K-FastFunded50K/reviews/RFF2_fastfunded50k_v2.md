# FastFunded50K v2 — second code review

**Approve the single diagnostic Analyzer check on the box. Withhold live approval and unrestricted historical accounting qualification.**

The funded transformation is faithful to v39. All six requested RFF1b corrections are implemented as specified. I independently reproduced the complete historical comparison, including the four documented exceptions.

I also reproduced R135's outstanding funded defect and found additional cases where contradictory evidence permits simulated payment or premature recovery clearance. These did not affect the recorded-data comparison.

All strategy line numbers below refer to [FastFunded50K.cs](FastFunded50K.cs).

## 1. Source and compilation verification

| Check | Result |
|---|---|
| Reviewed v39 SHA-256 | `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a` |
| Reviewed v1 SHA-256 | `3c613183867a1892c216c3e8fec55555da8ccc5991fd52f3b841e96726b25b27` |
| Reviewed v2 SHA-256 | `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4` |
| `compile_SHA256SUMS` | Exact match |
| Original offline compilation package source | Exact match |
| Installed-assembly compiler receipt | One file, zero errors, zero warnings, exit 0 |
| Output assembly | 177,152 bytes |
| Independent C# 7.3 compilation against simulated services | Passed alone and together with v39, warnings treated as errors |
| `v39_to_ff2.diff` | Exact match, 19 hunks |
| `ff1_to_ff2.diff` | Exact match, 79 hunks |

I checked the compilation script and original staged source. The separate `991E5B78…` hash in the receipt identifies the installed `NinjaTrader.Custom.dll` compilation reference.

The compilation wrapper's exit 1 is explained by its obsolete `95D82E68…` expected-build check. The underlying compiler succeeded.

The receipt supersedes the earlier statements in `CHANGES.md` and `ANALYZER.md` that installed-assembly compilation remained outstanding. The actual loaded funded module still requires verification on the box.

### 1.1 Complete difference audit

I independently applied all seven anchored replacements from `ref/apply_two_level.py` in memory. Each anchor occurred exactly once. The remaining difference matched the harness's `fork.diff` exactly.

| V2 lines | Difference | Assessment |
|---|---|---|
| 1–27 | Header, removal of evaluation summary, namespace and class | Requested |
| 856 | Second risk fraction | Preset edit 1 |
| 941 | Strategy Name | Requested |
| 978 | Removed selector default assignments | Requested |
| 997–999 | DataLoaded build identity | Requested |
| 1005–1006 | Preset validator and exception | Preset edits 2–3 |
| 1029 | Default Analyzer directory | Requested |
| 1033–1044 | Explicit CSV extension and sibling-directory checks | RFF1b §4.2 |
| 1273–1274 | Reject independent second entry identity | RFF1b §5.3 |
| 1454 | Initial 7.5% fraction | Preset edit 4 |
| 1457–1458 | Locked 10% fraction | Preset edit 5 |
| 1481 | Select fraction using `floorRel >= FloorLock` | Preset edit 6 |
| 1557–1575 | Historical submission exception latch, return validation and binding | RFF1b §5.3 |
| 1586–1605 | Historical FPX exception latch | RFF1b §5.5 |
| 2124–2131 | Contradictory callback counts | RFF1b §5.4 |
| 3026–3027 | Execution-total P&L | RFF1b §5.2 |
| 3259 | Funded state directory | Requested |
| 3376–3378 | Startup build identity | Requested |
| 4124–4130 | First-start restrictions | RFF1b §5.7 |
| 5767 | Export-path property description | Requested |
| 5810–5812 | Fixed private mode and preset getters | Requested |

Preset edit 7 updates the description of the subsequently removed selector. Its absence from the finished file is correct.

**No unexplained executable difference from v39.** The independent live order handling remains inherited.

The old evaluation description at 942, baseline help at 5772 and ordinary `FastEval50K` prefixes at 1023, 1058, 1097, 5724, 5733 and 5752 remain misleading. They are inherited and disclosed.

### 1.2 RFF1b correction disposition

| Item | Disposition | Verification |
|---|---|---|
| §4.2 | **Correctly applied** | All 64 invalid explicit exports refused before opening either writer. Both valid mixed-case CSV controls passed. |
| §5.2 | **Correctly applied** | Exact $230 and $300 split-fill boundaries in both directions. |
| §5.3 | **Correctly applied** | Different-ID cancellations and executions rejected. Matching synchronous return accepted. Null, malformed and throwing submissions failed. |
| §5.4 | **Correctly applied as specified** | All requested contradictions withheld payment. Existing v39 final alias comparison subsumes the proposed additional loop. Further transient-evidence defects remain below. |
| §5.5 | **Correctly applied** | Throwing FPX followed by protective execution remains FAILED. |
| §5.7 | **Correctly applied as specified** | All five prohibited initializations held. Same-day and rollover controls passed. |
| §5.6 | **Deliberately unchanged** | Legitimate partial entry cancellation still fails conservatively. |
| Inherited funded MEDIUM | **Deliberately unchanged** | Execution before FPX return still raises `Unbound funded FPX`. |

The inherited R124 reused-FPX HIGH guard remains effective at 1587 and 1602–1604.

For §4.2, the explicit-path protection is lexical. Filesystem aliases remain a limitation, as documented in `CHANGES.md`. The evaluation strategies received no reciprocal modification. Neither limitation affects this queue.

## 2. Independent historical reproduction

**The preset 11 reference is reproduced exactly.**

I verified all 243 harness manifest checksums, the reference inputs, the original v1 harness and the recorded MNQ archive. I regenerated the binary bars from the raw observations.

The regenerated stream was 128,204,556 bytes with SHA-256

```text
7ab0bdde2b6f977cdbde7d9ef191f84ce22035d1e6afb3da8bffa0651117c4f2
```

I ran both C# strategies through the supplied replay driver, the adverse cases, the supplied comparator and the stricter complete-row comparison. I independently regenerated the Python reference using the signal models and `chain_two()`.

All compilation products, simulated files, generated bars and exports were held in memory. The strategy source used for the delivered-build replay was unchanged. The simulated filesystem does not establish Windows filesystem sharing behavior.

### 2.1 Results

| Measure | V2 preset 11 | V33 preset 10 control |
|---|---:|---:|
| Primary bars | 2,670,437 | 2,670,437 |
| Trading dates | 1,965 | 1,965 |
| Trades | **3,173** | 3,163 |
| Accounts | 1 | 1 |
| Payouts | **45** | 45 |
| Gross simulated payouts | **$110,612.00** | $110,617.00 |
| Matching shared trade values | 38,076 | 37,956 |
| Matching shared payout values | 180 | 180 |
| Differences | **0** | **0** |
| Session-end cancellations | 10 | 10 |

All **212 regenerated CSVs** matched the archived receipts byte for byte. The 52 inherited replay and FPX CSVs also matched the v1 archive.

The independently regenerated Python trade and payout tables matched both supplied references exactly.

For v2, all 3,173 entry timestamps matched, with zero exclusive timestamps on either side. Side, quantity, entry, exit, exit time, strategy, account, balance, exit reason, stop ticks and floor matched exactly. All 45 payout dates, amounts, accounts and remaining balances matched.

The stricter comparison matters because `ref/compare_funded.py:7` truncates the trade comparison to the earlier final entry. The harness correctly checks both complete tails, row order and uniqueness.

### 2.2 Strict and diagnostic results

| Run | V2 outcome |
|---|---|
| Strict through 2020-09-09 | COMPLETE, 441 trades |
| Strict full range | FAILED, 442 trades, settlement withheld |
| Diagnostic full range | COMPLETE, 3,173 trades, 45 payouts |

The strict failure occurred after 466,963 primary bars with `Incomplete funded session on 2020-09-10`.

The diagnostic payout file contained exactly these markers.

| Missing session close | Flat rollover |
|---|---|
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

`ANALYZER.md` accurately describes these results.

### 2.3 Preset boundaries

The sizing implementation at 1447–1488 agrees with `ref/funded_two.py` at the reference settings.

- VORB produced 1,559 trades and VBreak2 produced 1,614.
- There were 413 trades below the lock and 2,760 at lock.
- The first locked-floor entry was August 25, 2020 at 10:01 Chicago.
- At $2,000 room and a 50-tick stop, sizing changed from six to eight micros at the lock.
- $126 room refused entry and $127 admitted one micro.
- $299 daily profit allowed another entry and $300 refused it.
- The 40-micro maximum, 2R target, native caps, night exclusion and configurable lock equality passed.

The preset remains fixed through private getters. Its other economic inputs remain configurable, consistent with the brief.

## 3. Remaining historical funded defects

The following adverse cases are separate from the recorded-data comparison.

I tested experimental C# 7.3 corrections in memory. The combined experimental build preserved all six v2 replay CSVs and passed the supplied adverse suite with the corrected R135 expectations.

### 3.1 HIGH — R135 late limits and transient identities remain open

**Lines 835–847, 1297–1368, 1392–1414 and 2451–2471. Inherited.**

I reproduced all 14 erroneous payments documented in `SCENARIOS.md`.

| Disputed evidence | Delivered v2 | Experimental correction |
|---|---|---|
| Stricter target limit first arrives after execution | COMPLETE, $500 | FAILED |
| Temporary alias quantity change | COMPLETE, $500 | FAILED |
| Temporary alias ID change | COMPLETE, $500 | FAILED |
| Temporary alias signal change | COMPLETE, $500 | FAILED |
| Temporary alias action change | COMPLETE, $500 | FAILED |
| Limit changes after final position callback | COMPLETE, $500 | FAILED |
| Order type changes after final position callback | COMPLETE, $500 | FAILED |

Both directions reproduced each result.

The exact correction is already supplied in [R135 §3.3](reviews/R135_code_review_v39.md#33-additional-funded-only-high-defect--late-limits-and-transient-alias-identities-can-escape-settlement) and `harness_ff2.zip → receipts/r135.diff`. I independently reconstructed that diff and ran it successfully.

The essential additions retain the worst executed target price and its direction, check alias identity before the terminal-state shortcut, compare late limits against retained executions, and repeat conflict inspection at settlement.

```csharp
// First statement in TrySettleFundedDay()
RememberFundedConflicts();
```

```csharp
// In RememberFundedConflicts(), after inspecting aliases
if (o.Side != 0 && o.Limit > 0 &&
    o.Side * (o.Worst - o.Limit) < 0)
    o.EvidenceConflict = true;
```

Apply all five R135 blocks together.

The implementation correctly identified that the supplied v39 stops at the R133 historical corrections. Omitting the subsequent R135 proposal is consistent with the requested source boundary.

### 3.2 HIGH — A contradictory managed return can disappear before inspection

**Lines 1279–1282, 1297–1314, 1575 and 1602–1605.**

This extends RFF1b §5.4 beyond its supplied fixture.

I reproduced the following in both directions.

1. A synchronous callback reports Cancelled 0.
2. The managed return shows Filled 1 with a nonzero average.
3. Before the next strategy callback, the returned object changes back to Cancelled 0.
4. The remaining final-day evidence is clean.

Both an additional entry and an FPX produced **COMPLETE and $500**.

The existing harness catches the contradiction when the returned object remains Filled until subsequent inspection. The object is retained by reference, so the contradictory return can disappear first.

I also reproduced a working FPX alias temporarily showing a positive fill or a nonzero average during a position callback, then reverting before zero-fill cancellation.

**Small correction.** Inspect the retained object immediately after each managed binding.

```csharp
// After line 1575
RememberFundedConflicts();

// After line 1605
RememberFundedConflicts();
```

Inside the alias loop after 1303, retain positive evidence even for nonterminal aliases.

```csharp
o.SawFill |= a.Filled > 0 ||
             a.AverageFillPrice != 0 ||
             a.OrderState == OrderState.Filled;

if ((a.Filled == 0 && a.AverageFillPrice != 0) ||
    (o.TerminalState.HasValue &&
     o.Reported == 0 && o.SawFill))
    o.EvidenceConflict = true;
```

The experimental combination withheld each disputed payment and preserved the clean controls.

### 3.3 HIGH — Intermediate cumulative averages can contradict executions

**Lines 1372–1381, 2137–2167 and 2456–2458.**

I used the three-micro split-payout fixture. The first two target executions were reported with an average ten points away from their actual execution price. The final cumulative average was corrected.

Both directions reached **COMPLETE and $500**.

The historical ledger validates terminal averages. An earlier nonterminal cumulative average can be discarded.

A compact correction retains cumulative claims and execution totals by fill count.

```csharp
// FundedOrder
public readonly Dictionary<int, double> Claimed =
    new Dictionary<int, double>();
public readonly Dictionary<int, double> Actual =
    new Dictionary<int, double>();
```

After 2138:

```csharp
if (filled > 0 && averageFillPrice != 0)
{
    if (!Finite(averageFillPrice) || averageFillPrice < 0 ||
        (item.Claimed.TryGetValue(filled, out double old) &&
         Math.Abs(old - averageFillPrice) > 1e-6))
        item.EvidenceConflict = true;

    item.Claimed[filled] = averageFillPrice;
}
```

After 2457:

```csharp
item.Actual[item.Executed] = item.Value / item.Executed;
```

During final conflict inspection:

```csharp
if (o.Settled)
    foreach (var p in o.Claimed)
        if (!o.Actual.TryGetValue(p.Key, out double avg) ||
            Math.Abs(avg - p.Value) > 1e-6)
            o.EvidenceConflict = true;
```

This conservatively requires corresponding cumulative execution evidence. Additional callback aggregation and ordering permutations need qualification.

### 3.4 HIGH consequence — Missing or incorrect order terms can settle

**Lines 1285–1295, 1303–1311, 1396–1412, 1570–1575 and 2438–2471.**

The target-type check depends on a supplied nonzero limit. Order terms are also incompletely checked against the authored instruction.

I reproduced payment in both directions with the following independent conditions.

- A profit target reported as Market with no limit.
- A profit target with no supplied limit throughout settlement.
- A target reporting a weaker limit than the instructed target.
- A purported stop execution on an order reporting Limit.
- A managed market entry returned as Limit.

I also observed acceptance of an entry with no order ID throughout its lifetime when the same reference was retained. The reference supplies some identity evidence, but independent identification remains unavailable.

Add to the settlement rejection predicate at 1396:

```csharp
string.IsNullOrWhiteSpace(o.Id) ||
(o.Executed > 0 && o.Name == "Profit target" &&
 !(o.Limit > 0)) ||
```

Add to the alias rejection predicate at 1398:

```csharp
(o.Name == "Profit target" &&
 a.OrderType != OrderType.Limit) ||
(o.Name == "Stop loss" &&
 a.OrderType != OrderType.StopMarket) ||
(o.Name.StartsWith("FP", StringComparison.Ordinal) &&
 a.OrderType != OrderType.Market) ||
```

For a single complete entry execution, also retain the instructed target price alongside the executed target and require equality with its supplied limit.

```csharp
item.Planned = epx + pSide * pTg * TickSize;
```

Apply that assignment only where a single complete entry execution establishes the basis. Multiple distinct entry prices require per-execution attribution.

The experimental checks withheld the disputed payments. Installed callback evidence should establish whether blank IDs or unavailable limits ever occur legitimately.

### 3.5 Remaining RFF1b §5.8 findings

| Severity | V2 lines | Independent result | Correction |
|---|---|---|---|
| MEDIUM | 2433–2437 | An execution one-half tick off the MNQ grid reached COMPLETE and paid | Reject `price % TickSize != 0` |
| Corrected by v39 | 2459–2465 | An exit timestamp preceding entry failed settlement | Retain existing check |
| MEDIUM | 1095, 1142–1148 | A single early secondary bar on the final date allowed COMPLETE and payment | Retain final secondary timestamp and verify the session close |
| HIGH under nonreference settings | 1433–1442 | Drawdown 400 and lock 5000 allowed $500 payment, leaving $4,100 against a $4,200 floor | Require remaining balance above the floor |

The secondary-series correction is small.

```csharp
// Field
private DateTime secondaryClose;

// After line 1147
secondaryClose = ToChicago(Times[1][0]);

// Additional termination refusal at line 1095
secondaryClose != sessionEnd ||
```

The payout correction at 1438 is:

```csharp
if (amt >= PayoutMin && x - amt > floorRel)
```

At the reference floor lock of +$100, the existing buffer and reserve protect the remaining balance. The nonreference defect cannot affect this queue with the required defaults.

### 3.6 Deliberate conservative failures

Both retained MEDIUM cases behaved as documented.

- **§5.6, lines 2171–2172, 2448–2450 and 3016.** Filling one of three micros and cancelling the remainder leaves `pen` set. Closing the actual position raises `Ambiguous historical partial fill`.
- **Inherited FPX ordering, lines 1585–1605 and 2452.** A synchronous execution before the managed exit returns raises `Unbound funded FPX`.

Both withhold settlement.

I would preserve these behaviors for the present check. If the installed Analyzer exhibits either ordering, the successor needs explicit partial-entry reconciliation or provisional FPX identity followed by mandatory managed-return reconciliation.

## 4. Ordinary funded live protection review

**`CHANGES.md` is substantially correct about the branch structure. Its analysis needs several qualifications and additional concrete failure cases.**

Types 2 and 3 are the ordinary funded entries. `DrillSettingsValid()` at 1624 requires `!Funded`. A scheduled type 4 drill is unreachable. `MaxMicros=1` does not activate its protections.

An empty `DrillOnly` schedule can exercise observation-mode startup and idle checks while suppressing ordinary entries.

### 4.1 Coverage audit

| R124 item | Ordinary funded coverage | Remaining limitation |
|---|---|---|
| §2.1 Connection | Correctly inherited at 5450–5487 and 5516–5591 | No ordinary startup deferral. Reconnection remains diagnostic. |
| §2.2 FPX authorization | Common gate, ownership, exposure, closing-order, quote, coverage and platform checks | Extra cash checks, quote refresh and closing hints are type 4. |
| §2.3 Cancellation | Current order, ID, unbound evidence and service checks | The common call at 2922 ignores its Boolean result. The execution check at 2923 returns true for ordinary trades. |
| §2.4 Entry references | Current handle and ID set | Older handle retention, independent confirmation and several identity checks are gated. |
| §2.5 FPX references | Closing references, callback quantities, terminal acknowledgement and request limits | Return-only alias retention and independent disputed-reference checks are gated. |
| §2.6 Protection | Quantity allocation across lots, active order comparisons, price checks and stop-touch latch | Ordinary OCO sibling enforcement is narrower than the description suggests. Terminal protection terms are insufficiently verified. |
| §2.7 A Exposure | Three signed position views during ordinary audits | Position callback evidence and transient exposure capture are incomplete. |
| §2.7 B–C History | Pre-entry execution IDs recorded and previously seen callback duplicates checked | The pre-entry IDs principally support reconnect diagnostics. Ordinary execution authorization lacks the drill's inventory and collision checks. |
| §2.8 A–B Fees | Retained and replacement execution commissions checked | A throwing commission getter can discard the ordinary execution callback itself. |
| §2.8 C Entry | Common reconciliation, marker, cash, clock, manual authority and flatness checks | A late cache change can escape. The final sequence lock can wait indefinitely. |
| §2.8 D Commitment | Cash event and cache, modeled results, terminal evidence and gated replacement | Extra final inspections, protective-pair requirements and detailed retirement evidence are gated. |

The two-request FPX ceiling at 5166–5169, 30-second refusal interval and exhaustion notice at 2341–2343 remain intact.

Ordinary HOLD permits some risk-reducing actions. Manual HOLD forbids new authored actions. That distinction remains important throughout these findings.

### 4.2 HIGH — Execution collection and callback conflicts can authorize competing actions

**Lines 569–571, 2505–2529, 2557–2603, 2917–2928, 4741 and 5196–5235.**

I ran additional three-micro simulations using ordinary type 2 long and type 3 short entries.

| Constructed evidence | Delivered v2 |
|---|---|
| Protective execution already present in `Account.Executions`, callback still pending | FPX submitted |
| Entry execution present in the collection before callback, cancellation requested | CancelOrder submitted |
| Full cumulative fill reported as PartFilled | CancelOrder submitted |
| Execution object quantity and price differ from callback arguments | Recovery cleared |
| Unproven execution order ID conflicting with the order object | Recovery cleared |
| Pre-entry execution ID reused by the new entry | FPX submitted |

The distinction in `CHANGES.md:80` needs emphasis. `beforeEntry` is populated for ordinary reservations, but the collision rejection at 2524 belongs to type 4. The ordinary reconnect inspection at 5633 cannot provide initial authorization protection.

Small common callback checks before accepting a new execution should include:

```csharp
if (execution.ExecutionId != executionId ||
    execution.Quantity != quantity ||
    execution.Price != price ||
    price % TickSize != 0)
{
    LoseOwnership("inconsistent execution evidence");
    return;
}
```

After handling genuine duplicate callbacks, reject a collision with pre-entry history.

```csharp
if (beforeEntry.Contains(executionId))
{
    LoseOwnership("reused prior execution identity");
    return;
}
```

Extend the proven cross-ID validation at 2590–2603 to ordinary trades.

The execution collection also needs a quantity-independent inspection. A minimal additional veto for newly visible executions is:

```csharp
private bool UnseenFill()
{
    var rows = Account.Executions;
    if (!System.Threading.Monitor.TryEnter(rows, 0))
        return true;

    try
    {
        var ids = new HashSet<string>();
        foreach (var e in rows)
        {
            if (string.IsNullOrWhiteSpace(e?.ExecutionId) ||
                !ids.Add(e.ExecutionId))
                return true;

            if (beforeEntry.Contains(e.ExecutionId))
                continue;

            if (!seenExecutions.TryGetValue(
                    e.ExecutionId, out var s) ||
                e.Quantity != s.Quantity ||
                e.Price != s.Price ||
                e.Order == null ||
                e.Order.OrderId != s.ObjectId ||
                e.Order.Name != s.Name ||
                e.Order.FromEntrySignal != s.Signal ||
                e.Order.OrderAction != s.Action ||
                e.Order.Instrument != Instrument)
                return true;
        }
        return false;
    }
    finally
    {
        System.Threading.Monitor.Exit(rows);
    }
}
```

Use it during ordinary closing inspection and immediately before cancellation, FPX dispatch and commitment.

Before 2973 also refuse cancellation when no proven remainder exists.

```csharp
if (filledQty >= pN || entryReported >= pN ||
    entryOrder.Filled >= pN || UnseenFill() ||
    !ExposureAgrees(true))
    return;
```

These are targeted guards. Complete historical inventory, alias enrichment, lost collection rows and partial-fill attribution still require the broader work described below.

### 4.3 HIGH — False zero-fill retirement and ignored late fill evidence

**Lines 2201–2223, 2230–2235, 3920–3939 and 4007–4009.**

Two independent simulations produced a second ordinary entry.

- Cancelled 0 with a nonzero average.
- Clean zero-fill retirement followed by a late terminal Filled report for that retired entry.

The second case occurs because `retiredEmpty.Add(entryName)` is restricted to type 4. The common callback branch subsequently returns without identifying the contradiction.

Apply the historical count-consistency principle to live callbacks before processing their ledger effects.

```csharp
if ((filled == 0 &&
     (averageFillPrice != 0 ||
      orderState == OrderState.PartFilled)) ||
    (filled == quantity &&
     (orderState == OrderState.Cancelled ||
      orderState == OrderState.Rejected ||
      orderState == OrderState.PartFilled)))
{
    LoseOwnership("disputed cumulative fills");
    return;
}
```

At 4008, retain zero-fill retirement evidence for every trade type.

```csharp
if (filledQty == 0)
    retiredEmpty.Add(entryName);
```

The experimental changes blocked both disputed second entries and preserved the clean zero-fill re-entry control.

### 4.4 HIGH — Ordinary protective evidence and final quote checks are insufficient

**Lines 2288–2306, 3924–3929, 4305–4343, 4904–4925 and 5200–5235.**

I reproduced the following in both ordinary trade types.

| Evidence | Delivered v2 |
|---|---|
| Working protective legs with missing OCO identity | FPX submitted |
| Target closes the position with no stop ever observed | Recovery cleared |
| Target executes one tick through its limit | Recovery cleared |
| Terminal target terms change | Recovery cleared |
| Market reaches the stop during the final clock read | FPX submitted using the earlier quote |
| Position callback reports flat, then open again before the ordinary audit | FPX submitted |
| Invalid cash event while the position remains open | FPX submitted |
| Managed FPX returns a Limit order | Return accepted without ownership loss |

The important qualification to `CHANGES.md:78` is at 4319–4325. Ordinary noncancelled protective legs bypass the sibling requirement. Matching quantities and prices cannot establish a functioning OCO relationship.

Small corrections include the following.

- At 3924, require both protective terminal legs for all targeted filled reservations.
- At 4312 and 4319–4325, require proven protective IDs and matching siblings for ordinary active brackets.
- At 4906–4918, extend target execution and terminal-price validation to ordinary single-lot reservations.
- At 5268, require `placed.OrderType == OrderType.Market` for every authored FPX.
- Retain unexpected flat-position evidence during ordinary callbacks.
- Refresh price and closing evidence after potentially changing getters.

For example, add this veto to the final FPX condition before 5232:

```csharp
drillInvalidEvent || closeHint ||
(pType != 4 &&
 (!ProtectionSafe(remaining) ||
  UnseenFill() ||
  !ExposureAgrees(true) ||
  !InspectClosing(remaining, out _, out _, true, false) ||
  !Connected() || PlatformWindow())) ||
```

Ordinary close hints need their own quantity-aware capture. A drill's one-micro assumptions are unsuitable for partially closed multi-micro reservations.

The experimental guards blocked the demonstrated disputed exits while retaining successful authorization of a clean three-micro timed exit.

No sequence of additional getters eliminates the final asynchronous interval. Preserve the stop-touch latch and the FPX request ceiling.

### 4.5 HIGH — Cash can change after entry or commitment validation

**Lines 1934–2014, 3620–3667, 3795–3802 and 4077–4149.**

I reproduced three ordinary cases.

1. An idle cash event reported $50,300 while the cache remained $50,000. An entry was accepted.
2. The cached balance changed from $50,000 to $48,001 during a service getter following the final ordinary entry cash sample. An entry was submitted.
3. A commission getter changed cached cash to $48,001 during final durable replacement. The recovery marker was cleared against the earlier balance.

These are simulated getter interleavings. The existing cash event sequence does not detect a cache change that has not yet generated an event.

At reconciliation, extend the idle event/cache consistency check to ordinary saved-state operation.

```csharp
if (!first && !IdleCashMatches(cash))
{
    Hold("cash event discrepancy");
    return false;
}
```

After ordinary entry authorization and before the final sequence check:

```csharp
if (type != 4)
{
    double last = ReadCash();
    allowed &= ValidCash(last) &&
        Math.Abs(last - preCash) <= 0.005 &&
        ExposureAgrees(true) &&
        InspectClosing(0, out _, out _, true, false) &&
        Connected();
}
```

Use a nonblocking final cash-sequence acquisition.

Before 3660, following the last commission pass:

```csharp
if (pType != 4)
{
    double final = ReadCash();
    if (!ValidCash(final) ||
        Math.Abs(final - expectedNetCash) > 0.005 ||
        !ExposureAgrees(true) ||
        !InspectClosing(0, out _, out _, true, false) ||
        !Connected())
        throw new InvalidOperationException(
            "late change during final commit");
}
```

These experimental changes blocked all three demonstrated interleavings.

Full qualification also requires durable retention of invalid and transient cash observations, final fee amendments and the R135 startup and rollover work.

### 4.6 HIGH — A throwing commission getter discards an ordinary execution

**Lines 2532–2541 and 2681.**

I delivered a valid three-micro entry execution with a throwing commission getter.

Both ordinary trade types entered HOLD with `filledQty=0`, despite the supplied three-micro position evidence. The outer exception handler loses ownership before the execution is recorded.

The existing inner catch is restricted to type 4.

Replace 2538 with:

```csharp
catch (Exception) when (entryActive)
{
    CommissionChanged(executionId);
}
```

Keep the initialized `double.NaN` commission and existing reconciliation restrictions.

The experimental change recorded all three entry micros, retained the recovery marker and held for fee reconciliation.

### 4.7 HIGH for used-account startup — Matching cash cannot prove fresh history

**Lines 3352–3359, 3389–3395, 4050–4062 and 4093–4130.**

The requested §5.7 fix works. A remaining ambiguity exists when the current balance exactly matches the configured baseline.

I supplied a fresh simulated state directory and existing terminal orders and executions. With matching $50,000 cash, ordinary startup initialized daily profit to zero and accepted an entry.

A previously used account can return to baseline after offsetting results on different days. Its daily profit and prior high-water floor cannot be reconstructed from that balance.

`RECOVERY.md:14` correctly warns about this. The ordinary code still permits automatic initialization in that condition.

A conservative additional guard before first reconciliation is:

```csharp
if (first)
{
    bool used;
    lock (Account.Orders)
        used = Account.Orders.Count != 0;
    lock (Account.Executions)
        used |= Account.Executions.Count != 0;

    if (used)
    {
        Hold("prior activity requires reconciliation");
        return false;
    }
}
```

Even empty collections cannot prove an unused account if the provider's history is incomplete. Previously used or uncertain fixtures need independently reconciled imported state.

I also reproduced entry on a fresh instance configured with `TrailingDrawdown=350`. The first-day status decision skips STUCK because `newDay` is false. At 4061, the conservative correction is:

```csharp
DecideStatus(newDay || Funded);
```

The latter condition is outside the reference configuration.

## 5. What must change before any live funded use

The requested live analysis is a good starting inventory. The additional findings above establish that several of its gaps are reachable in ordinary three-micro operation.

I would require a funded successor to complete the following work.

1. **Generalize callback evidence protection.** Validate execution objects, immutable identities, cumulative counts, prior history, duplicate timing, retired entries and late amendments for types 2 and 3.
2. **Generalize protective-order verification.** Retain earlier entry and exit references, require independent corroboration after disputes, enforce protective OCO relationships and validate target execution against the correctly attributed lot.
3. **Refresh dispatch authority.** Recheck closing execution visibility, exposure, cash, quote, service and clock before cancellation and FPX submission.
4. **Strengthen durable accounting.** Resolve startup and rollover history, cash-event discrepancies, commission getter failures, late fee changes and final replacement evidence.
5. **Address applicable R135 §§2.1–2.6 findings.** Several affect the drill-specific inventory machinery. Carry their intended invariants into the ordinary implementation.
6. **Qualify multi-micro operation independently.** Include separate entry executions at distinct prices, partial cancellation, several protective pairs, partial FPX, concurrent callbacks, lock contention, incomplete reconnect replay and competing closing executions.
7. **Establish the actual commission and cash-posting behavior.** `VerifiedRoundTurn=-1` remains the default. The strategy requires reconciliation after a fill under that setting. The historical `$2` model cost cannot establish the verified live fee setting.

Do not simply remove every `pType == 4` condition. Several helpers explicitly assume a single execution or quantity one. They require generalization around execution quantities and protective lots.

The experimental corrections above are targeted demonstrations. They passed the supplied offline v2 regressions and the specified additional controls. They have not established complete multi-fill correctness, concurrency safety or installed-platform qualification.

**Live funded approval remains withheld, including ordinary one-micro operation.**

## 6. Analyzer queue

[queue_fastfunded50k_v2.json](queue_fastfunded50k_v2.json) is a **correct single diagnostic job**.

I compared it with the original v1 queue. Only the run ID changed.

| Setting | Verified |
|---|---|
| Run ID | `fastfunded50k_v2` |
| Strategy | `FastFunded50K` |
| Instrument | MNQ 12-26 |
| Bars | Minute, 1 |
| Trading hours | Instrument settings |
| Backtest | One iteration |
| Range | May 5, 2019 through December 8, 2026 |
| Fill resolution | Standard |
| Slippage | 0 |
| Limit on touch | False |
| BacktestChain | True |
| FundedEndDate | 2026-12-08 |
| FundedDataExceptions | All four required dates |
| Timeout | 5,400 seconds |

All three required parameters exist at 5759–5760 and 5877–5882. The Boolean mapping is correct. Neither removed selector appears.

### Box acceptance conditions

Use the exact reviewed build for the comparison.

- Verify the loaded funded module and capture fresh NinjaScript Output. The queue omits `capture_output`.
- Confirm Last data, Tick Replay off, OnBarClose and the effective reference economic settings. The queue relies on strategy defaults for several of these.
- Collect both fresh CSVs from the funded directory.
- Preserve the diagnostic markers and reconcile any difference in installed session-close availability.
- Reject any callback exception, FAILED result, unconfirmed submission, `Unbound funded FPX`, `Reused funded FPX`, missing completion or comparison difference.

The required build identity is:

```text
FastFunded50K v2, module <GUID>, Calculate=OnBarClose
```

The expected completion message for the supplied history is:

```text
FastEval50K: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True
```

The inherited `FastEval50K` prefix is expected.

I also checked the existing `install_1216.sh` and `check_meta.py` wrappers. They retain evaluation-specific assumptions, including an explicit export path and FastPass build identity. The general queue is valid, but those wrappers need adaptation before reuse.

## Conclusion

V2 meets the requested fork specification. The compiler input matches the reviewed source. Every requested RFF1b correction is present, the intentionally retained failures remain conservative, and the historical reference comparison is independently reproducible.

The outstanding historical and ordinary live defects warrant a successor before broader qualification. They do not prevent the narrow installed Analyzer comparison on this exact build.

I worked read-only, offline and without other agents. No workspace files were changed. No installed Analyzer or live operation was performed.

**RESULT: READY FOR THE ANALYZER CHECK**