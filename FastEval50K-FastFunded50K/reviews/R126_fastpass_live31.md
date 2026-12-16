# FastPass50K v34 — thirty-first live-mode review

**Prefer v34 to v33 for the next installation. Approve v34 for the historical regressions and supervised flat-account tests. Withhold approval for the first one-micro calibration and ordinary one-micro observations.**

All R124 corrections were applied correctly. The evaluation regression and funded v10 reference results are preserved.

I found additional authorization and recovery-marker defects. The most important involve cash, position and fill evidence becoming available during the last connection inspection. Several others require contradictory provider evidence.

All strategy line numbers below refer to `FastPass50K_v34.cs`.

## 1. Verification of the delivered corrections

The reviewed source has SHA256

```text
33d54864bf4c4c67fd10e4a336b1e73a9e149676085e94aaa94935f65ba29df2
```

**This matches `compile_SHA256SUMS` exactly**, accounting for the original filename `FastPass50K.cs`.

The installed compilation receipt reports zero errors, zero warnings, exit 0 and a 163,328-byte output assembly. The SHA256 beginning `991E5B78B37A536D` identifies the installed DLL. Loaded-module verification remains necessary.

I reconstructed the complete strategy body from v33 and R124’s 21 C# blocks. It matches the delivered v34 byte-for-byte below the six-line header. The supplied unified diff also matches the actual source difference. All 139 harness archive members passed integrity checking.

| R124 | Correction | V34 lines | Disposition |
|---|---|---:|---|
| §2.1 | Latch failed connection observations after the first check | 4698–4717 | **Applied correctly** |
| §2.2 | Additional protective quote and final cash, exposure and closing inspections | 4422–4430 | **Applied correctly** |
| §2.3 A | Refresh evidence before cancellation | 2277–2281 | **Applied correctly** |
| §2.3 B | Repeat the event and entry-evidence veto after connection inspection | 2321–2323 | **Applied correctly** |
| §2.4 A | Retain disputed terminal identities on older entry objects | 3672–3674 | **Applied correctly** |
| §2.4 B | Include older shared Working entry objects | 3675–3679 | **Applied correctly** |
| §2.5 | Retain disputed older account-shared FPX references | 3808–3815 | **Applied correctly** |
| §2.6 | Require independent corroboration of disputed protective references | 3817–3824 | **Applied correctly** |
| §2.7 A | Retain foreign position observations during capture | 3494–3497 | **Applied correctly** |
| §2.7 B | Check historical order and OCO identities attached to executions | 229–239 | **Applied correctly** |
| §2.7 C | Detect amendments to detached original historical executions | 313–331 | **Applied correctly** |
| §2.8 A | Retain original execution references and distinguish replacement fee reads | 145–148, 307–368, 1377–1380 | **Applied correctly** |
| §2.8 B | Separate final inspections from historical fee inspections | 3914–3920, 3944 | **Applied correctly** |
| §2.8 C | Refresh final drill entry authorization | 1458–1470 | **Applied correctly** |
| §2.8 D | Refresh verified commitment after historical fee reads | 2980–2993 | **Applied correctly** |
| §3.3 HIGH | Reject reuse of an earlier funded FPX tracker | 1150, 1155–1157 | **Applied correctly** |
| Identifier | Identify v34 in both build diagnostics | 699–701, 2726–2728 | **Applied correctly** |

All 29 NinjaScript properties, durable format 9, the live FPX ceiling and its exhaustion notice remain unchanged. The scheduled-start exemption remains excluded as requested.

### 1.1 Log compatibility

**No existing message changed apart from the two intended identifier substitutions.**

All 714 v33 string-literal occurrences remain in source order after those substitutions. V34 has 719 occurrences.

| V34 line | Additional literal or substitution | Assessment |
|---:|---|---|
| 238, 326 | `""` | Dictionary keys |
| 699, 2726 | `"FastPass50K v34, module "` | Compatible identifier |
| 1157 | `"Reused funded FPX"` | Historical Analyzer exception only |
| 2992 | `"drill changed on final fee read"` | Existing fault reason reused |
| 4707 | `"order or price connection unavailable"` | Existing connection-loss reason reused |

There is one important distinction concerning the literal prohibition in the brief. `Reused funded FPX` contains `FPX` and would be classified as a trading form if inserted into an evening account log. The required R124 funded guard throws this through `FailFundedRun()` exclusively in the historical funded path.

The repeated connection-loss reason also contains `order`. Its complete live messages use the existing HOLD and additional-fault wrappers.

I checked the actual message bodies against `evidence_1215/log_grammar.py`.

| Check | Result |
|---|---:|
| Connection updates | 86 |
| Deferred clearances | 7 |
| Updates containing unreadable-value fallback `?` | 4 |
| Malformed lines | 0 |
| Event candidates | 0 |
| Trading forms | 0 |
| Embedded timestamps | 0 |

The v34 identifier passed separately. The complete reused fault messages also passed the supplied event and trading classifiers.

**The live logging changes are compatible.** No new live message begins with `connection`. The historical exception is the sole genuinely new fault reason.

### 1.2 Independent qualification

I compiled the strategy using C# 7.3 Roslyn with warnings treated as errors, the supplied service substitutes and memory-backed file operations.

I repeated the main exercises with the cumulative experimental live corrections in §2.

| Exercise | Delivered v34 | Experimental live corrections |
|---|---:|---:|
| Ordinary callbacks | 10,741 groups, 93,277 assertions | Same |
| Instrumented callbacks | 10,779 groups, 93,444 assertions | Same |
| Callback permutations | 360 per suite | Same |
| Startup | 72 groups, 566 assertions | Same |
| R122 ordinary | 472 groups, 4,648 assertions | Same |
| R122 instrumented | 472 groups, 4,648 assertions | Same |
| R124 ordinary | 762 groups, 7,164 assertions | Same |
| R124 instrumented | 762 groups, 7,164 assertions | Same |
| Seven supplemental suites | 159 groups, 1,554 assertions | Same |

The ordinary and instrumented callback logs, R122 logs and R124 logs matched their archived receipts byte-for-byte. The inherited overnight 3 + 4 + 2 cases passed.

I also exercised additional timing, identity, settlement and historical-evidence cases using the December 16 evening fixture and December 17 trading date.

These establish strategy decisions under the offline service model. Actual NinjaTrader callback ordering, Windows filesystem behavior and competing executions remain machine qualification matters.

## 2. Remaining live defects

The following cases use one reserved micro, at most one protective pair and available account collection monitors.

### 2.1 MEDIUM — Idle audits can overlook changed cash

**Lines 1286–1294, 1324–1328, 3077–3100 and 4497–4504.**

An empty-schedule flat test can continue producing successful, unheld heartbeats after an unexplained cash change. Once the day has been reconciled, the idle branch ordinarily checks cash again only when awaiting cash or rolling dates.

I exercised the following flat-account cases with the calibration fee settings.

| Observation | V34 | Experimental correction |
|---|---|---|
| Cached cash falls by $0.94 | Successful unheld audits | HOLD |
| Debit event with unchanged cached balance | Successful unheld audits | HOLD |
| Invalid USD CashValue event | Successful unheld audits | HOLD |
| Matching baseline event | Successful unheld audits | Successful unheld audits |

The scheduled consequence is more significant. I sent the $50,564.14 event while the cache still showed $50,565.08, then delivered the scheduled bar.

V34 submitted all 16 entries. The reservation captured the already-advanced sequence and immediately reset the earlier money observations.

This requires unexplained account activity, an invalid value or event/cache disagreement. A normally isolated flat account with unchanged cash does not create the discrepancy.

**Correction.** Add before `ReadCash()` at 3125.

```csharp
private bool IdleCashMatches(double value)
{
    lock (cashLock)
        return ValidCash(value) &&
            Math.Abs(value - startBalance - confirmedProfit) <= 0.005 &&
            (cashSequence == 0 || (ValidCash(eventCash) &&
             Math.Abs(eventCash - value) <= 0.005));
}
```

Insert immediately before 4502.

```csharp
if (DrillOnly && validated && stateOk && !held && !awaitingCash &&
    !recoveryRequired && botDate == lastEodDate)
{
    double value = ReadCash();
    if (!IdleCashMatches(value))
        Hold("unexplained cash difference, reconcile account history");
}
```

Begin the condition at 1326 with

```csharp
if ((type == 4 && !IdleCashMatches(preCash)) || changed ||
```

Retain the remaining existing conditions.

The experimental correction withheld all 16 disputed entries.

I would still approve the empty-schedule flat tests because the independent cash comparison already required by the rehearsal procedure detects this condition, and the configuration has no entry authority.

### 2.2 HIGH — Final entry checks precede a potentially delayed service query

**Lines 1458–1497. Ordinary clock timing, with separate account and configuration anomalies.**

R124 §2.8 C correctly corrected the historical fee timing. The resulting final entry window, cash and exposure observations still precede `Connected()`.

I changed the service getter’s surrounding evidence after the ninth active-reservation cash read.

| Change during final service inspection | V34 entries | Experimental entries |
|---|---:|---:|
| Bar age advances from 119.99 to 120.01 seconds | 16 | 0 |
| Cached cash falls by $0.94 | 16 | 0 |
| Position becomes nonflat | 16 | 0 |
| Unexpected account execution appears | 16 | 0 |
| Connection option name ceases to be Simulation | 16 | 0 |

The clock boundary requires only delay. The exposure and cash variants require unrelated account activity or delayed evidence. The option-name variant requires a changed connection configuration or inconsistent binding evidence.

**Correction.** Replace lines 1466–1469 with

```csharp
    DrillAllowed();

finalBalance = ReadCash();
allowed = allowed && ValidCash(finalBalance) &&
    Math.Abs(finalBalance - preCash) <= 0.005 &&
    ExposureAgrees(true) &&
    InspectClosing(0, out _, out _, true, false) &&
    EntryWindow(type, date, true);
```

Keep the existing first part of the Boolean expression through line 1465, followed by the cash-sequence and managed-submission checks.

This places the refreshed clock and account observations after the existing Simulation authorization method.

### 2.3 HIGH — A cancellation can follow newly available fill evidence

**Lines 2275–2325. Ordinary asynchronous order, execution and cash timing.**

The new R124 event veto is effective when its specific flags are set.

`EntryEvidencePending()` does not itself inspect the managed order, newly added execution rows or cached cash. Those inspections have already finished when the final connection getter runs.

I exercised a Working, zero-fill entry that reached the 30-second cancellation threshold.

| Evidence appearing during the last service inspection | V34 cancellation requests | Experimental requests |
|---|---:|---:|
| Managed entry becomes Filled 1 | 16 | 0 |
| Cached entry debit appears | 16 | 0 |
| Entry execution appears in Account.Executions | 16 | 0 |
| Execution becomes visible during an intervening position observation | 16 | 0 |

The first three require no contradictory provider report. The account views can advance ahead of their corresponding strategy callbacks.

**Correction.** Move the last drill connection inspection ahead of the existing final drill evidence inspection.

At 2278 use

```csharp
(!Connected() || DrillCashVeto() || !ExposureAgrees(true) ||
```

At 2319 begin the existing condition with

```csharp
if ((pType != 4 && !Connected()) ||
    manualHold || disconnected || platformRecovery ||
    ownershipLost || terminating ||
```

Retain the continuation at 2320 and the R124 event veto at 2321–2323.

This preserves the final connection inspection for ordinary entries and ensures the drill subsequently validates its managed handle and account evidence.

### 2.4 HIGH — A scheduled FPX can compete with a newly visible protective fill

**Lines 4422–4435. Ordinary asynchronous Simulation timing.**

This is the most important remaining calibration defect.

V34 obtains seven protective quotes on a successful timed dispatch. After the seventh quote, the final evidence inspection still precedes a further service query.

I established a protected micro, with the entry debit already observed. The following changes occurred during the connection inspection following quote seven.

| Change | V34 disputed FPXs | Experimental FPXs |
|---|---:|---:|
| Cached cash becomes the completed-stop balance | 16 | 0 |
| Position views become flat | 16 | 0 |
| Independent protective account row becomes Filled 1 | 16 | 0 |
| Protective execution appears in the account collection | 16 | 0 |
| Protective fill captured by a position callback | 16 | 0 |

I repeated the account-row, execution and closing-cash cases following a clean refusal. V34 submitted all 48 disputed retries. The experimental correction withheld all 48.

In the intervening callback case, the protective fill was already retained as unresolved evidence when the strategy proceeded to request the exit.

**Correction.** Move line 4429 immediately before 4426. The resulting continuation is

```csharp
(closes.Exists(c => c.Bracket && !c.Settled) &&
 !ProtectionSafe(remaining)) ||
!Connected() ||
(DrillCashVeto() | !ExposureAgrees(true) |
 !InspectClosing(remaining, out inspect,
     out accounted, true, false)) ||
PlatformWindow(sentAt = ChicagoNow()))) ||
```

Keep the following close-hint, event and authorization checks unchanged.

The correction retains seven protective quote reads and the existing final liquidation clock check.

**Residual limitation.** These observations remain non-atomic. An account view, price or service status can advance after its final sample. Moving the service read changes which timing window remains. No finite repetition of these getters establishes an atomic relationship between a protective execution and a managed exit.

I would retain the existing clean target-touch recovery behavior. I would not add an eighth quote solely to pursue that residual race.

### 2.5 HIGH consequence — An older terminal entry can lose its identity after acknowledgment

**Lines 3671–3693 and 4169–4187. Inconsistent provider identity.**

R124 §2.4 covers the earlier terminal object before the managed terminal acknowledgment.

The post-acknowledgment condition still restricts the ID veto to the current managed object or an account row.

I exercised this sequence.

1. Establish two managed entry references with the same proven ID.
2. Deliver Cancelled 0 on the current reference while an independent account row still shows Working.
3. Remove that Working row.
4. Make the older detached terminal reference display a missing or changed ID during a position observation.
5. Restore the ID and use the older reference for the terminal managed and account reports.

V34 retired all 16 reservations using the restored managed reference. The correction retained all 16. A separate matching terminal row released all 16 controls.

**Correction.** At 3681–3683 use

```csharp
(accountRow || (!submittingEntry &&
 (Terminal(a.State) ||
  object.ReferenceEquals(a.Order, entryOrder)))) &&
!entryIds.Contains(a.Id)) ||
```

The `!submittingEntry` qualification matters. I retained it to preserve legitimate synchronous terminal ID aliases, including the R92 and R94 controls.

### 2.6 HIGH consequence — An older shared FPX can escape the snapshot refresh requirement

**Lines 3808–3815, 3923–3939, 4043–4050 and 4084–4090. Inconsistent provider identity.**

R124 §2.5 protects the earlier object when `FreezeCloseFills()` reads account rows.

`InspectClosing()` begins with `FreezeCloseFills(null, false)`. It collects its own account rows separately.

Consequently, an ID loss first visible during this later account inspection can produce a temporary wait without retaining the independent refresh requirement.

I used an earlier FPX as the account object, a newer same-ID managed handle and a Cancelled 0 refusal. After the initial capture, the earlier object's ID disappeared or changed before the subsequent account inspection. I restored the original ID before retry.

V34 allowed all 16 retries. The experimental correction withheld all 16 until an independent matching Cancelled 0 row arrived. Each control then released one retry.

**Correction.** Add this condition to `refresh` immediately before 4044.

```csharp
(pType == 4 && match.Requested > 0 &&
 match.Ids.Count != 0 &&
 !match.Ids.Contains(item.Id)) ||
```

The existing `ObservationResolved()` independent-reference check then applies to the retained contradiction.

### 2.7 HIGH — Protective callback arguments can contradict the unchanged managed object

**Lines 1692–1710, 3817–3824 and 4073–4076. Inconsistent provider evidence.**

The new independent-row machinery inspects mutable order observations. The separate callback arguments can themselves contradict those observations.

I established a Working protective order shared with the account, then delivered a further Working callback with either a two-micro quantity or a one-tick price discrepancy. The mutable object remained correct throughout.

Both legs subsequently cancelled at the original one-micro terms.

| Callback discrepancy | V34 shortage FPXs | Experimental FPXs |
|---|---:|---:|
| Quantity | 16 | 0 |
| Price | 16 | 0 |

The unchanged shared object was sufficient to resolve the contradiction in v34.

**Correction.** Immediately after computing `contrary` at 1706–1708, insert

```csharp
if (contrary)
    c.NeedsIndependentRow = true;
```

Keep the existing `ObserveUnbound()` call.

All 16 independent terminal refresh controls released the shortage exit. Clean cancellations continued to permit the emergency request.

### 2.8 HIGH consequence — Detached historical order objects remain unchecked

**Lines 143–148, 310–331 and 1347–1357. Amended or inconsistent historical evidence.**

R124 correctly retained the original historical execution references. The strategy also possesses original order references through `priorTerms`, but it does not revisit those objects when they disappear from `Account.Orders`.

I removed the historical manual Cancelled 0 order, amended its quantity, delivered a position observation, restored its original terms and returned it to the collection.

V34 submitted all 16 timed FPXs.

The amended quantity was observable on an already retained historical order reference. The experimental correction preserved that dispute.

**Correction.** Immediately before the `priorExec` loop at 313 add

```csharp
foreach (var old in priorTerms.Values)
    if (!SameExecutionOrder(old,
        new OrderObservation(old.Order)))
        drillPrices[""] = double.NaN;
```

This applies the existing historical terms comparison to the retained originals.

An amended historical order is an account-integrity concern. This experiment does not establish that an old cancelled order can execute again.

### 2.9 HIGH for zero-fill retirement, MEDIUM for verified economics — Final service inspection follows the last settlement evidence

**Lines 2963–3003. Late account observations and, separately, inconsistent execution evidence.**

The R124 §2.8 D correction handles the specified historical commission getter window.

The final `CanCommit()` obtains another service observation after the other validation reads. The subsequent locked `CommitReady()` checks internal state and flags, without repeating the account inspections.

I exercised both unfilled cancellations and verified completed trades.

| Change during final service inspection | V34 retirements | Experimental retirements |
|---|---:|---:|
| Zero-fill cancellation, cached entry debit appears | 16 | 0 |
| Zero-fill cancellation, position becomes nonflat | 16 | 0 |
| Zero-fill cancellation, execution appears | 16 | 0 |
| Verified trade, cached balance changes | 8 | 0 |
| Verified trade, current commission changes | 8 | 0 |
| Verified trade, retained execution price changes during capture | 8 | 0 |

All 16 clean zero-fill controls continued to retire.

The zero-fill execution and exposure cases require disagreement with the cancellation evidence. The cash-cache timing can occur ahead of an account event. An actual fee or price amendment requires changed provider evidence.

**Correction A.** Immediately before the second `CheckCommissions()` at 2969 insert

```csharp
if (pType == 4 && !Connected())
    throw new InvalidOperationException(
        "drill changed on final fee read");
```

Change `!CanCommit()` at 2977 to

```csharp
!CommitReady()
```

**Correction B.** Inside the existing verified historical block, immediately before 2982 add

```csharp
if (!Connected())
    throw new InvalidOperationException(
        "drill changed on final fee read");
```

Change `!CanCommit()` at 2990 to

```csharp
!CommitReady()
```

Leave the first `CanCommit()` at 2967, the conditional historical block, worker-lock sequence comparison and durable replacement unchanged.

This moves the corresponding service observations before the final fee and account evidence checks. It also preserves the original commission-read counts when no historical executions are present.

### 2.10 Later qualification

I would keep the following outside the present one-micro qualification.

| Later case | Remaining concern |
|---|---|
| Multiple entry executions | Execution-weighted lots and cancellation of a remaining quantity |
| Multiple protective pairs | Per-leg identity, OCO attribution and surviving coverage |
| Partial FPX across distinct entry prices | Ambiguous allocation of remaining protection |
| Account collection contention | Missed observations during nonblocking capture |
| Worker contention | `CommitReady()` calls `BadOlderEntry()` while worker locks are held, including mutable order-property reads |
| Concurrent callbacks | Evidence can change between authorization and the actual managed call |
| Provider reconnect | Replay completeness cannot be established from these portable callbacks |
| Competing executions | Protective OCO enforcement, platform liquidation and cancellation behavior |

The 32 overnight cases per callback build passed. They remain useful regression evidence for the 3 + 4 + 2 pattern.

I would also retain the established prohibition on treating unverified zero commissions as proof of zero actual cost. The incorrect verified-zero fixture can still accept an intermediate gross balance. The planned calibration uses both fee settings at −1 and preserves the recovery marker.

## 3. `BacktestChain=true`

### 3.1 Evaluation regression

**I found no v34 change capable of altering the specified evaluation regression.**

The identifying `Print()` at 699 is reachable. The evaluation branch at 820 returns before the live authorization gates. The new order-history, connection and settlement mechanisms stay outside historical evaluation trading.

I regenerated the historical input from the local MNQ archive and replayed all five configurations.

| Configuration | V34 versus installed-v3 reference | Experimental corrections |
|---|---|---|
| Baseline | Identical | Identical |
| Documented extreme | Identical | Identical |
| Archived queue | Identical | Identical |
| Maximum cash-only setting | Identical | Identical |
| Installation queue, both fees 1,000,000 | Identical | Identical |

Every replay produced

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

The common LF-normalized SHA256 is

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

One inherited qualification limit remains worth documenting. The evaluation routine at 2358–2375 assumes exactly-once historical executions. Replaying an identical one-micro entry execution twice produced a ledger quantity of two and suppressed the otherwise valid one-micro trade row in my control.

That requires duplicate historical delivery. It was absent from the reference replay, and I would leave the verified evaluation routine unchanged for this installation.

### 3.2 Funded v10 reference

**All six funded v10 trade and payout files matched the corresponding v33 receipts.**

| Run | Result |
|---|---|
| Strict through September 9, 2020 | 431 trades, zero payouts, exact prefix |
| Strict through December 8, 2026 | Failed after 466,963 bars at the incomplete September 10, 2020 session |
| Diagnostic full range | **3,163 trades, 45 payouts, zero shared-field differences** |

The full diagnostic comparison covered 37,956 shared trade values and 180 payout values.

The four historical data exceptions remain September 10–11 and October 23, 2020, and August 29, 2025.

The full diagnostic match does not establish strict historical completion.

### 3.3 Funded-only defects

The R124 HIGH correction works. A separate silent retry reusing the cancelled FPX identity now fails and withholds the disputed payout.

I found another inherited funded-only defect.

#### HIGH — Contradictory zero-fill refusal evidence can still permit a payout

**Lines 543–549, 974–982, 993–1008 and 1583–1597. Inconsistent historical provider evidence.**

I used FundedVersion 10 with its $2,000 reserve and the same $4,370 pre-trade profit and final $230 trade boundary.

The retry had a distinct identity. A subsequent protective target supplied the closing execution.

| Retry evidence | V34 result |
|---|---|
| Clean Cancelled 0 | COMPLETE, $500 payout |
| Cancelled 0 with nonzero terminal average | **COMPLETE, $500 payout** |
| Cancelled 0 callback while the managed retry displays Filled 1 | **COMPLETE, $500 payout** |
| Distinct silent retry | FAILED, payout withheld |

Both directions reproduced the outcomes.

`CheckFundedSettlement()` checks the terminal average against execution value only when `Executed > 0`. Final day settlement also accepts the tracker without checking a contrary Filled alias.

For the funded successor, extend the condition at 978 with

```csharp
if ((item.Executed == 0 && item.TerminalAverage != 0) ||
    !Finite(item.TerminalAverage) ||
```

Retain the existing continuation.

At 996 replace the final `fundedOrders.Exists()` expression with

```csharp
fundedOrders.Exists(o => !o.Settled ||
    (o.Name == "FPX" && o.Executed == 0 &&
     o.Aliases.Exists(a => a.Filled != 0 ||
         a.OrderState == OrderState.Filled ||
         a.AverageFillPrice != 0)))
```

The experimental guard withheld both disputed payouts and preserved the clean $500 payment in both directions. I also replayed the five evaluation configurations and all six funded v10 files with this guard alongside the live corrections. They remained identical.

#### MEDIUM — Synchronous historical FPX execution still fails conservatively

**Lines 1149–1158 and 1831–1832.**

An execution delivered inside the managed exit call can still precede the binding of `fundedFpx`, producing `Unbound funded FPX`.

This is the intentionally unchanged R124 MEDIUM issue. The supplied v10 control reproduced it in both directions.

Before unrestricted funded qualification, a successor should support provisional identity followed by mandatory managed-return reconciliation if this ordering occurs on the installed Analyzer.

Neither funded-only issue blocks the prescribed evaluation-mode DEMO installation.

## 4. Installation decisions

These decisions concern strategy code alone.

| Activity | Unmodified v34 | Required changes first |
|---|---|---|
| **Historical regressions** | **YES** | None for the prescribed evaluation and funded comparison exercises. Preserve the strict funded failure and diagnostic distinction. |
| **Supervised flat-account tests** | **YES** | None with `DrillOnly=true`, empty `DrillTimes` and independent confirmation of unchanged cash, positions and orders. Do not infer cash agreement solely from a successful heartbeat. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.8 and §2.9 A, compile the identified successor and complete its own installation, regression and flat-account qualification. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the calibration corrections and §2.9 B, followed by successful calibration and independent fee reconciliation. |

**V34 is preferable to v33 for the next installation.** It implements every requested correction, preserves the historical comparison results and closes the demonstrated R124 authorization and identity defects.

Keep the planned Wednesday v33 installation and diagnostic exercise separate. The two December 15 records show the Connecting / Connecting loss approximately five seconds after startup. They do not establish the connection-object values at callback time.

V34 retains precisely the v33 distinction between empty-schedule observation starts and scheduled trade-enabled starts. I recommend no scheduled-start exemption on the current evidence.

For the next successor incorporating the live corrections, I recommend **`FastPass50K v35`** in both identifying diagnostics.

The calibration configuration remains appropriate after qualification.

| Setting | Value |
|---|---:|
| Reconciled baseline | $50,565.08 |
| Scheduled Chicago bar | 18:30 |
| Direction | Long |
| MaxMicros | 1 |
| DrillOnly | True |
| Stop | 40 ticks |
| Target | 80 ticks |
| Hold | 10 minutes |
| CostPerMicro | 2 |
| VerifiedRoundTurn | −1 |
| CashOnlyEntryPerMicro | −1 |

A normally completed filled calibration must produce the `commission unverified` HOLD and retain its recovery marker through stopped reconciliation.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at **4366–4369**. Lines **4441–4456** charge the request before entering the managed API. Null and thrown submissions consume an attempt. The exhaustion notice remains at **1743–1745**.

| Defect | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Idle cash disagreement | Misleading successful flat audit or entry against unexplained cash | Incorrect baseline or an additional reservation during unreconciled account activity |
| §2.2 Final entry authorization | One entry outside the intended window or against changed account evidence | One additional micro alongside unrelated exposure |
| §2.3 Cancellation despite fill evidence | Cancellation races an actual entry fill | One unexpectedly open micro requiring independent recovery |
| §2.4 FPX despite closing evidence | Managed exit competes with a protective execution | One reversed micro with functioning OCO and reliable refusal evidence |
| §2.5 Older disputed entry | Recovery marker cleared despite unresolved terminal identity | One unrecognized micro following a delayed actual execution |
| §2.6 Older shared FPX | Retry after unreliable refusal evidence | Two reversed micros if both FPXs and one protective leg execute |
| §2.7 Contradictory protective callback | Emergency FPX authorized against disputed protection | Reversed exposure, surviving protection or premature verified settlement |
| §2.8 Detached historical order | FPX or commitment despite amended account history | Exposure or account records accepted against disputed identity evidence |
| §2.9 Final commitment | Premature retirement after a zero-fill cancellation or verified close | Unrecognized exposure, incorrect fee attribution or subsequent sizing |

The following arithmetic assumes an original long micro, one micro per actual closing execution, no independent platform liquidation and no subsequent reservation.

| Actual closing executions | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusals and functioning protective OCO, at most one FPX executes. A competing protective execution can still reverse the position by one micro.

The planned 40-tick stop represents $20 of gross movement on the original MNQ micro. The FPX request ceiling provides **no dollar-loss ceiling** for an unprotected reversal or surviving exposure.

The empty-schedule configuration has no authored entry authority. Its idle cash defect can invalidate qualification without independently establishing a position.

## Conclusion

V34 is a correctly implemented improvement over v33. Its historical results are preserved, and its startup handling remains appropriate for the planned diagnostic exercise.

I worked read-only, offline and without other agents. All experimental compilation, simulations and historical replays used anonymous memory. No workspace files were changed. The proposed corrections have not been compiled against the installed NinjaTrader assemblies.

**Required before calibration**

- §2.1 — Check idle and pre-reservation cash agreement.
- §2.2 — Refresh entry evidence and time after service authorization.
- §2.3 — Inspect fill evidence after the cancellation service check.
- §2.4 — Inspect closing evidence after the final FPX service check.
- §2.5 — Retain older post-acknowledgment terminal entry ID disputes.
- §2.6 — Require independent refresh for disputed FPX account snapshots.
- §2.7 — Require independent protective evidence after contrary callback arguments.
- §2.8 — Reinspect retained historical order references.
- §2.9 A — Protect zero-fill commitment from late account evidence.

**Additionally required before ordinary verified observations**

- §2.9 B — Refresh verified settlement evidence after the final service read.
- Successful supervised calibration and independent fee reconciliation.

**RESULT: READY FOR DRILLS AFTER FIXES**