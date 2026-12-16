# R105 — FastPass50K v28 twenty-fifth live-mode review

**All seven R104 strategy corrections and the build-identifying message were applied correctly.** The evaluation regression remains intact. I found additional one-micro failure cases and remaining weaknesses in the evening acceptance and recovery tools.

| Activity | Decision for unmodified v28 |
|---|---|
| Evaluation regressions | **YES**, after staging the reviewed build |
| Flat-account tests | **YES, conditional** on the installation and acceptance fixes below |
| First supervised one-micro calibration | **NO** |
| Ordinary supervised one-micro observations | **NO** |

The CAL reconciliation blocker remains open, although several of its original causes have been corrected.

I worked read-only, without network access or other agents. All additional strategy changes and experiments were performed in memory.

## 1. Verification of the delivered corrections

### 1.1 Source and compilation

The SHA256 of `FastPass50K_v28.cs` is

```text
4e30931a4081d648bf7cdd2f0ea12eea2b6a9da54c19549501126ee2958697e8
```

It matches both `compile_SHA256SUMS` and the adjacent compilation input.

I also verified the following.

- The supplied v27-to-v28 diff matches the actual source difference byte-for-byte.
- Reconstructing the R104 corrections and build message reproduces the delivered implementation after the introductory version comments.
- The harness archive passes its integrity check.
- All 29 NinjaScript properties and persistent format 9 are unchanged.
- The supplied NinjaTrader 8.1.9.1 compilation receipt reports one file, zero errors, zero warnings, exit 0 and a 151,552-byte output assembly.

The receipt's SHA256 beginning `1B10BD7E79F0C817` identifies the existing installed Custom DLL. It agrees with the adjacent pre-installation snapshot, which still contains v3. It does not establish that NinjaTrader has loaded v28.

### 1.2 Applied corrections

All strategy line references below refer to `FastPass50K_v28.cs`.

| R104 | Correction | v28 lines | Disposition |
|---|---|---:|---|
| §3.1 | Preserve unproven entry ID evidence at terminal cancellation | 3401–3410 | **Applied correctly** |
| §3.2 | Preserve early protective observations before managed acknowledgment | 3475–3479 | **Applied correctly** |
| §3.3 | Preserve active protective term and identity contradictions | 3481–3495 | **Applied correctly** |
| §3.4 | Detect replacement and missing execution attachments | 306–326 | **Applied correctly** |
| §3.5 | Preserve contradictory FPX refusal observations | 1521–1524, 3497–3509 | **Applied correctly** |
| §3.6 | Reject full-quantity Cancelled and Rejected observations | 211–215, 1469–1473 | **Applied correctly** |
| §3.7 | Check commissions at callback and return boundaries, including early cash-only evidence | 134, 291–295, 1221, 1610, 2892–2900, 3173–3208 | **Applied correctly** |
| §7.3 | Identify the loaded build, module and effective Calculate | 591–593, 2497–2500 | **Applied correctly** |

The build message is emitted in `State.DataLoaded` and again through exactly one `Note()` immediately before live startup. The effective Calculate value is read at runtime.

The expected message is

```text
FastPass50K v28, module <GUID>, Calculate=OnBarClose
```

### 1.3 Independent qualification

I compiled and exercised the supplied implementation through the offline C# harness, using an in-memory filesystem substitute.

| Test | Result |
|---|---:|
| C# 7.3 compilation against the separate simulated API | PASS, warnings treated as errors |
| Ordinary inherited suite | 8,445 groups, 67,365 assertions |
| Instrumented inherited suite | 8,483 groups, 67,532 assertions |
| Callback permutations | 360 in each suite |
| Comparison with supplied callback logs | Both byte-identical |
| Three supplemental suites | 33 groups, 336 assertions passed |
| R104-specific suite on v27 | 104 passed, 400 failed |
| R104-specific suite on v28 | 504 passed, 5,496 assertions |

The v27 failures reproduce the previously reported 368 disputed decisions and 32 delayed-entry marker failures. V28 corrects all of them.

## 2. Additional one-micro experiments

I exercised another 520 variants, including long and short entries, synchronous and asynchronous entry delivery, reversed protective-report order, unverified calibration fees and verified fee configurations.

These tests use one entry execution, one micro, one protective pair and available collection locks. Several deliberately inject temporary inconsistent account and provider observations.

| Additional observation | Disputed v28 decisions | With combined corrections below |
|---|---:|---:|
| Unproven working entry ID before terminal cancellation | 16 | 0 |
| Early protection with incomplete attribution | 96 | 0 |
| Current protective handle changes name or borrows an established ID | 48 | 0 |
| Conflicting settled protective OCO | 32 | 0 |
| Disputed FPX retry | 80 | 0 |
| Full-quantity PartFilled observation | 48 | 0 |
| Invalid same-trading-date execution times | 48 | 0 |
| Early reported commission changes | 16 | 0 |
| **Total** | **384** | **0** |

I delivered a delayed actual entry execution after each of the 48 affected zero-fill cancellation cases. **V28 had already cleared the recovery marker in all 48.** The experimental corrections retained it in all 48.

These are reproducible strategy decisions under injected conditions. Their frequency on the installed NinjaTrader Simulation connection remains unestablished. The tests do not establish that 384 competing orders would actually fill.

## 3. Remaining one-micro defects and C# 7.3 corrections

The following patches are cumulative. I tested them together. Line numbers refer to the original, unmodified v28 source.

### 3.1 HIGH — A working entry identity can disappear before cancellation

**Lines 2059–2072, 3396–3415, 3537–3542.**

A managed entry is working. A current-instrument position callback briefly exposes an independent working account row bearing the same entry signal and a different, unproven ID.

That row disappears before the cancellation timeout. The managed cancellation reports zero fills. V28 retires the reservation, after which a delayed entry execution arrives.

R104 §3.1 protects terminal observations. This case occurs earlier.

**Correction.** Immediately after `DrillOrder(a)` at 3399, retain the unproven account observation.

```csharp
if (accountRow && !entryTerminalState.HasValue &&
    !KnownEntry(a.Order, a.Id))
    ObserveUnbound(a);
```

An eventual legitimate managed callback can establish the identity. An unexplained disappearing ID continues to veto cancellation and retirement.

### 3.2 HIGH — Incompletely attributed early protection is forgotten

**Lines 3378–3381, 3450–3452, 3475–3479.**

Before the first managed protective report, a position callback can expose any of these observations.

- A working stop or target with missing `FromEntrySignal`.
- An Unknown stop with missing signal.
- A working protective order with the correct signal and missing name.

The observation disappears. After a confirmed coverage shortage, v28 can submit an emergency FPX.

When the managed entry is still reported unfilled, the same missing-name and missing-signal cases permit zero-fill cancellation and premature marker retirement.

**Correction A.** Extend the account-row selection at 3450–3451.

```csharp
if (o != null && (o.Name == entryName ||
    o.FromEntrySignal == entryName || DrillId(o.OrderId) ||
    (!Terminal(o.OrderState) &&
     (o.Name == "Stop loss" || o.Name == "Profit target" ||
      closes.Exists(c => c.Requested > 0 && c.Name == o.Name)))))
    list.Add(new OrderObservation(o));
```

**Correction B.** Replace the `unbound.Exists` expression at 3380–3381.

```csharp
unbound.Exists(a => a.Signal == entryName ||
    a.Name == "Stop loss" || a.Name == "Profit target"))
```

**Correction C.** Replace 3475–3479.

```csharp
if (i >= accountStart &&
    (a.Signal == entryName || !Terminal(a.State)) &&
    !closes.Exists(c => c.Name == a.Name &&
        c.Acknowledged && Proven(c, a.Order, a.Id)))
    ObserveUnbound(a);
```

The nonterminal restriction avoids importing unrelated historical terminal protective orders from the accepted v3 account history.

### 3.3 HIGH — Current managed closing handles can temporarily contradict established identity

**Lines 1893–1897, 3461–3469, 3481–3495.**

`Proven()` accepts a managed reference independently of its current ID. The active protective check also requires the expected name before examining the remaining terms.

Consequently, a working stop can briefly have the target's ID, the entry ID or an incorrect name during a position callback. After restoration, v28 proceeds with the timed FPX.

The same omission affects a refused FPX handle.

**Correction.** Insert before 3469.

```csharp
if (closes.Exists(c =>
    object.ReferenceEquals(c.Order, a.Order) &&
    (!c.Settled || c.Requested > 0) &&
    (c.Name != a.Name ||
     (DrillId(a.Id) && !c.Ids.Contains(a.Id)))))
    drillPrices[""] = double.NaN;
```

This preserves established legitimate aliases and the inherited restoration cases involving a temporary standalone ID.

### 3.4 HIGH — Settled protective OCO contradictions can disappear

**Lines 3485, 3505–3508, 3546–3554.**

After both protective cancellations, a settled leg's independent account row temporarily changes to a conflicting nonempty OCO. It disappears before the next audit.

V28 can submit an emergency FPX after the shortage interval.

A related case occurs after a completed FPX and both protective cancellations. A temporary contrary OCO on the account row, or the managed handle with its account row absent, permits verified retirement.

**Correction.** Add after the replacement in §3.2 C.

```csharp
foreach (var c in closes)
    if (c.Bracket && c.Settled && c.Name == a.Name &&
        !string.IsNullOrEmpty(c.Oco) &&
        !string.IsNullOrEmpty(a.Oco) && c.Oco != a.Oco)
    {
        if (i >= accountStart)
            ObserveUnbound(a, true);
        else if (object.ReferenceEquals(c.Order, a.Order))
            ObserveUnbound(c.TerminalLeg, true);
    }
```

The independent conflicting OCO remains contrary evidence. A managed-reference discrepancy requires independent terminal refresh.

### 3.5 HIGH — An FPX refusal can still become eligible for a disputed retry

**Lines 3497–3529, 3686–3692, 3993–4001.**

Following an FPX Cancelled-zero report, I injected these temporary observations before the retry interval elapsed.

- A Working account row with the FPX name and an unproven ID.
- A same-ID Cancelled-zero FPX with quantity two.
- A same-ID Cancelled-zero FPX with Limit type.
- A managed FPX handle temporarily borrowing a protective ID.
- A managed FPX whose changed name obscures a contradictory Rejected state.

After disappearance or restoration, v28 issues its second FPX.

Sections 3.2 and 3.3 cover incomplete identity. Add this check before `FreezeCloseFills` at 3425.

```csharp
private bool BadFpxRow(OrderObservation a)
{
    return pType == 4 && closes.Exists(c =>
        c.Requested > 0 && c.Name == a.Name &&
        (a.Type != OrderType.Market ||
         a.Quantity != c.Requested ||
         a.Signal != entryName ||
         a.Action != RequiredAction(false) ||
         a.Instrument != Instrument));
}
```

After the general account observation check at 3475, add

```csharp
if (i >= accountStart && BadFpxRow(a))
    ObserveUnbound(a, true);
```

Change the beginning of 3686 to

```csharp
bool refresh = duplicate || BadFpxRow(item) ||
    DrillLegConflict(match, item) ||
```

Retain the remainder of the existing expression.

The legitimate refusal controls, including null or thrown submissions subsequently resolved through actual terminal reports, continue to pass.

### 3.6 HIGH consequence, provider-dependent — PartFilled one of one is accepted

**Lines 211–215, 1469–1473, 3610.**

V28 rejects a full-quantity Cancelled or Rejected observation. It still accepts `PartFilled` with quantity one and filled one.

I reproduced this through the callback argument alone, the observed account object alone and both together, followed by an ordinary Filled report and one entry execution.

All three paths permit a subsequent timed FPX despite the earlier impossible quantity/state combination.

**Correction.** Extend the full-quantity state predicates at 214 and 1472 respectively.

```csharp
(a.State == OrderState.Cancelled ||
 a.State == OrderState.Rejected ||
 a.State == OrderState.PartFilled)
```

```csharp
(orderState == OrderState.Cancelled ||
 orderState == OrderState.Rejected ||
 orderState == OrderState.PartFilled)
```

Keep the existing drill, positive-quantity and full-quantity guards.

### 3.7 HIGH — Same-trading-date execution timestamps can displace the drill deadline

**Lines 1237, 1396–1402, 1778–1815, 2934, 2991.**

The trading-date validation permits considerable timestamp displacement within a single trading date.

For the planned 18:30 CT entry, I reproduced the following.

| Execution evidence | V28 result |
|---|---|
| Entry stamped 18:00 | Immediate timed FPX |
| Entry stamped 23:30 | Deadline becomes 23:40, with no timed exit at 18:40 |
| Exit stamped before entry | Verified retirement possible |
| Exit stamped in the future | Verified retirement possible |

The existing trading-date test does not catch these cases.

**Correction.** Retain the submission-based deadline when the execution clock is disputed. Continue supervising known exposure and prevent durable retirement until reconciliation.

Add fields near 134.

```csharp
private DateTime drillSent, drillEntryTime, drillCloseTime;
private bool drillTimeConflict;
```

Reset at 1222.

```csharp
drillTimeConflict = false;
drillEntryTime = drillCloseTime = DateTime.MinValue;
```

Replace 1237.

```csharp
if (type == 4)
    SetDrillDeadline(drillSent = ChicagoNow());
```

Replace 1807.

```csharp
drillEntryTime = ct;
if (ct < drillSent.AddSeconds(-2) ||
    ct > ChicagoNow().AddSeconds(2))
{
    drillTimeConflict = true;
    Hold("drill fill time disputed, using submission deadline");
}
else SetDrillDeadline(ct);
```

Insert before 1815.

```csharp
if (pType == 4)
{
    drillCloseTime = ct;
    if (ct > ChicagoNow().AddSeconds(2))
    {
        drillTimeConflict = true;
        Hold("closing execution in future");
    }
}
```

After the zero-fill return at 2912, add

```csharp
if (pType == 4 && drillCloseTime < drillEntryTime)
{
    drillTimeConflict = true;
    Hold("closing execution predates entry");
}
```

At the beginning of `CommitReady()`, add

```csharp
if (pType == 4 && drillTimeConflict) return false;
```

I selected two seconds as the clock tolerance, consistent with the existing entry-window allowance. That tolerance should be confirmed against the installed Simulation timestamps.

Checking entry/exit ordering at booking preserves legitimate reordered callback delivery.

### 3.8 HIGH for verified observations — Earlier reported commissions can be overwritten

**Lines 291–295, 1728–1729, 2892–2900, 2953–2977.**

R104 §3.7 correctly preserves the early cash-only contradiction. Verified execution-reported commission mode still has an earlier observation gap.

I exposed an independent execution row carrying a $1.50 entry commission before its managed callback. It then changed to $0.94. The managed entry and exit each reported $0.94, with matching $1.88 cash movement.

V28 retired the reservation. The same occurred with a provisional zero commission subsequently changed to $0.94.

**Correction.** Add near 134.

```csharp
private readonly Dictionary<string, double> firstFees =
    new Dictionary<string, double>();
```

Clear at 1222.

```csharp
firstFees.Clear();
```

Replace 291–295.

```csharp
if (VerifiedRoundTurn >= 0 &&
    !seenExecutions.ContainsKey(id))
{
    try
    {
        double fee = e.Commission;
        if ((CashOnly && fee != 0) ||
            (firstFees.TryGetValue(id, out var priorFee) &&
             priorFee != fee))
            earlyFee = true;
        firstFees[id] = fee;
    }
    catch (Exception) { earlyFee = true; }
}
```

Immediately after reading `commission` at 1729, add

```csharp
if (entryActive && pType == 4 &&
    executionId != null &&
    firstFees.TryGetValue(executionId, out var firstFee))
    earlyFee |= firstFee != commission;
```

Change 2894 to

```csharp
return !earlyFee &&
```

This conservatively treats an observed provisional commission amendment as requiring reconciliation. The unverified first-calibration configuration remains unaffected.

### 3.9 Qualification of the combined corrections

The combined experimental source passed:

- C# 7.3 compilation against the simulated API.
- Both complete inherited suites, with unchanged callback logs.
- All three supplemental suites.
- All selected additional decision checks.
- All 48 delayed-entry marker checks.
- All five historical replays.

**The experimental corrections have not been compiled against the installed NinjaTrader assemblies.** They require a successor build and installation qualification.

## 4. Worst simulated DEMO outcomes with the FPX ceiling

The ceiling remains effective.

Lines 3993–3996 enforce at most two requested FPXs per reservation. Lines 4042–4053 charge an attempt before calling NinjaTrader. A null return or exception consumes the attempt. An unresolved request prevents another submission.

The following assumes one original micro, one protective pair and no independent liquidation.

| Defect | Worst immediate DEMO outcome | Conditional consequence |
|---|---|---|
| §3.1 Working entry ID | One unrecognized open micro after the marker clears | Exposure can survive into another reservation |
| §3.2 Early protection | Missing recovery marker after a delayed entry, or emergency FPX competing with protection | One reversed micro, potentially two if both FPXs execute |
| §3.3 Managed handle identity | Timed FPX despite disputed closing identity | Competing closes and reversal |
| §3.4 Settled OCO | Exit against unreliable cancellation evidence, or incorrect verified cleanup | Reversal or loss of the recovery record |
| §3.5 FPX refusal | Second FPX while the first request's disposition is disputed | One reversed micro from two FPXs, two with a protective fill |
| §3.6 Full PartFilled | Timed exit based on an inconsistent fill history | Incorrect attribution or competing liquidation if provider evidence is unreliable |
| §3.7 Execution time | Immediate premature exit, one micro remaining open past the intended deadline, or false verified settlement | Extended exposure and possible competing close |
| §3.8 Reported commissions | Verified marker clears despite conflicting fee evidence | Incorrect accounting, fee qualification or subsequent sizing. No extra order directly results |

For an original long micro:

| Closing fills | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring an additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reports and functioning OCO, at most one FPX actually executes. The maximum competing-close reversal under those assumptions is one micro.

The planned 40-tick stop represents $20 gross movement on the original MNQ micro. It cannot establish a loss limit on an unprotected reversal. The FPX limit also cannot constrain independent platform orders or exposure across subsequent reservations.

## 5. `BacktestChain=true`

**I found no change capable of altering the evaluation regression.**

The new build diagnostic at 591–593 is reachable. The additional live evidence handling and fee checks are excluded by the historical and live dispatch guards.

Relevant locations include 638–642, 712, 761, 1014, 1439, 1601, 1693 and 4180.

### Independent historical replay

I replayed five configurations against the installed v3 archive, including the actual extreme-settings queue with `CashOnlyEntryPerMicro=1000000`.

| Configuration | v28 | Combined experimental corrections |
|---|---|---|
| Evaluation baseline | Identical | Identical |
| Extreme settings | Identical | Identical |
| Queue-equivalent settings | Identical | Identical |
| Extreme cash-only setting | Identical | Identical |
| Installation queue settings | Identical | Identical |

Each replay produced:

| Measure | Result |
|---|---:|
| Bars | 2,670,437 |
| Trading dates | 1,965 |
| Trades | 3,853 |
| Trade fields | 53,942 |
| Evaluation accounts | 2,368 |
| Passes | 958 |
| Cancellations | 10 |

Every LF-normalized trade log matched `../install_1214/nt_chain_2.csv`.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The installed Analyzer baseline and extreme regressions remain necessary to qualify the installation.

## 6. Later qualification

Keep the following outside tonight's one-micro approval.

| Case | Further work |
|---|---|
| Multiple entry executions | Partial fills, remainder cancellation, weighted prices and execution attribution |
| Multiple protective pairs | Independent OCO histories and per-pair quantity allocation |
| Partial FPX across separate lots | Residual lot attribution |
| Account collection contention | Preserve observations when collection monitors are unavailable |
| Worker-lock contention | Remove platform property inspection through `BadOlderEntry()` during final worker-lock checks |
| Reconnection | Replay completeness, amendments and independent reconciliation |
| Changed Simulation authorization | Revalidate authorization after entry |
| Actual competing fills | Provider behavior, managed OCO and reversal recovery |

The previous manual Buy Limit demonstration remains sufficient for its original purpose.

## 7. Evening tools against R104

I compared the supplied tools with the adjacent operational copies. They agree, including the expected populated inspector and Close variants.

All supplied Python files parse successfully. The shell scripts pass Bash syntax checking.

### 7.1–7.11 Disposition

| R104 item | Disposition | Remaining material issue |
|---|---|---|
| §7.1 Installation staging | **Not corrected for v28** | Operational source and `target.env` still select v27 |
| §7.2 Existing row configuration and inspection | **Corrected for flat and calibration** | Verified observation configuration requires separate readback |
| §7.3 Installer and snapshot | **Partly corrected** | Snapshot checks and disk MVID implemented. Loaded Analyzer evidence remains missing |
| §7.4 Analyzer metadata | **Partly corrected** | Actual contract, dates and required applied parameter checks corrected. Missing actual grid values can pass |
| §7.5 State acceptance | **Partly corrected** | Incorrect stop, build, settings and marked-history combinations can pass |
| §7.6 Manual request and release | **Corrected** | Preserve stopped reconciliation and exclusive-lock prerequisites |
| §7.7 Jobs and rows | **Partly corrected** | Exact interruption implemented through an optimization-sensitive assertion |
| §7.8 Complete account reader | **Partly corrected** | Missing protective attribution and material values can pass |
| §7.9 FLAT reconciliation | **Partly corrected** | Historical commission, contract and average consistency remain incomplete |
| §7.9 CAL reconciliation | **Partly corrected — BLOCKER** | Wrong contract, timing, submission history and posting evidence can pass |
| §7.10 Cancellation | **Corrected** | Retains the initial terminal state |
| §7.10 Residual Close | **Partly corrected — HIGH** | Masked identity comparisons and uncertain confirmation outcomes |
| §7.11 Runbook v5 | **Partly corrected** | Emergency authority, interrupted enable and final acceptance need clarification |

### 7.1 Installation staging

`../src/FastPass50K.cs` and the operational `target.env` still select v27.

For an unchanged v28 regression installation, stage the reviewed v28 source and use

```bash
NEW=4e30931a4081d648bf7cdd2f0ea12eea2b6a9da54c19549501126ee2958697e8
CHECK='FastPass50K v28, module '
```

I verified the distinguishing compiled string.

For the corrected successor, use its own unique build identifier, source digest, DLL string and state-checker expectation.

If v28 is installed first, update the predecessor check for the subsequent installation and preserve the new format-9 files. Do not repeat the original v3 archival procedure against the newly established baseline.

### 7.2 Row configuration

The flat and calibration templates retain the intended settings.

The calibration remains long one micro, 18:30 CT, 40-tick stop, 80-tick target, ten-minute hold, `CostPerMicro=2`, both fee settings −1 and Simulation-only `DrillOnly`.

Both templates remain unsuitable for ordinary verified observations until the verified fee configuration is deliberately populated and independently read back.

### 7.3 Installer — loaded-build qualification remains incomplete

`install_1215.sh` 120–127 correctly replaces snapshot assertions with explicit failing comparisons.

`mvid.ps1` obtains the disk DLL's module version identifier. The new strategy message supplies the corresponding runtime identity.

Two remaining defects matter tonight.

1. **Analyzer build identification.** Runbook A1 still relies on compilation, refreshed picker presence and regression success. Identical historical results cannot establish the loaded version.
2. **Pipeline success.** At installer lines 78–84 and the runner-stop pipeline around 159, matching output can survive a failed command pipeline.

**Smallest fixes**

- Capture the fresh `State.DataLoaded` message from each Analyzer run. Require the exact candidate identifier, step-5 MVID and `Calculate=OnBarClose`.
- Require the corresponding live `Note()` immediately before startup.
- Apply explicit pipeline failure handling to every acceptance producer, including the MVID command. Avoid truncating a producer before checking its completion.

For example:

```bash
bash "$H/box_ps.sh" "$I/mvid.ps1" 60 |
    grep '^dll module version id: ' > "$I/05_mvid.txt" ||
    stop "DLL module version id read failed"
```

Also require exactly one valid GUID result.

### 7.4 Analyzer metadata

`check_meta.py` 50–53 and 67–69 correctly enforce actual contract, From/To and the applied cash-only setting.

I reproduced `META: OK` after removing the actual cash-only property-grid value, and again after removing the entire strategy-specific grid while preserving `params_applied`.

At 56–57, absent fields silently skip comparison.

**Smallest fix**

```python
for k, v in q["params"].items():
    key = GRID + k
    ok("property grid " + k,
       key in sa and same(sa[key], v),
       sa.get(key, "<absent>"))
```

Where a setting genuinely lacks a grid representation, require an equivalent effective readback.

The source fallback at 41–49 cannot establish the loaded Calculate value. Use the runtime message from §7.3. Reject relevant strategy errors recorded in `ntlog_errors` during the run.

### 7.5 State acceptance

The following R104 corrections work in the exercised normal paths.

- Empty and scheduled startup.
- Positive scheduled yardstick.
- Active-sample chronology.
- Previous startup and parsed stop.
- Expected stop recovery flag.
- Marked signal comparison.
- MANUAL ON preceding both heartbeat samples.
- The intended calibration completion and recovery state.

I exercised the checker using strategy-generated records and logs with controlled heartbeat and box times.

The following incorrect combinations still obtained PASS.

| Location | Incorrect accepted evidence | Smallest fix |
|---|---|---|
| 63–75 | Stopped heartbeat contains invalid timestamps or invalid flags but identical strings | Parse both samples, enforce valid chronology and required flag values, and require the documented seven-second interval |
| 97–111 | Clean stop carries a nonempty pending signal, or a marked stop carries the wrong signal | Compare parsed signal and recovery flag with the record, heartbeat, expected day and current reservation |
| 103–111 | Previous clean stop retains a stray pending signal | Require an empty signal for a clean predecessor |
| 112–125 | One correct build line followed by a different build immediately before startup | Require exactly one build line in the run preamble, immediately adjacent to startup, with mandatory expected MVID |
| 121–125 | `DefaultQuantity` and `ByStrategyPosition` | Require session-close enabled, 30 seconds, quantity `Strategy` and brackets `PerEntryExecution` |
| 137–153 | Unmarked acknowledgment with changed pretrade profit | Require the same unchanged baseline fields as clean startup |
| 144–152 | Multiple reservations with the record matching only the last marker | Require exactly one reservation for this scheduled exercise |
| 154–161 | Calibration completion accompanied by an additional safety fault | Separate expected commission HOLD from abnormal recovery and require matching submission and execution evidence |

A stopped emergency run with a genuine fault must still be identifiable as having relinquished submission authority. Give that outcome a separate unresolved-recovery verdict so it cannot be mistaken for clean settlement.

### 7.6 Manual request and release

**Corrected.**

Keep the existing requirements for affirmative acknowledgment, definitive shutdown where applicable, stopped reconciliation and exclusive instance-lock acquisition before release.

Request-file creation alone remains insufficient evidence of exclusive authority.

### 7.7 Enable interruption and job acceptance

The `box_ps.sh` pipeline-status correction works.

`enable_row.sh` correctly matches the supplied eleven-line `03_enable_b.txt` interruption during normal execution. It requires one acknowledged notice and the final ON inspection.

However, line 34 uses Python `assert`. Under optimized Python execution I reproduced acceptance of truncated or timeout evidence.

**Smallest fix**

```python
if len(L) != len(want) or not all(
        re.match(w, l) for w, l in zip(want, L)):
    raise SystemExit("not the documented interruption")
```

Keep the existing acknowledgment and final grid requirements.

### 7.8 Complete account reader

The shared reader blocks are consistent across all four consumers. The header, reread, numeric-integrity, PartFilled and flat-side corrections work.

`tabs_lib_block.py` 82–100 still permits missing material values.

A protective order with blank Name or OCO can survive the reader. Blank average, time or commission can also compare equal across repeated reads. Reconciliation subsequently converts a blank commission to zero.

**Smallest fix**

Require context-appropriate values for the identified drill orders and executions.

- Entry signal, leg names and protective OCO must be present where required.
- Filled orders require usable average prices.
- Executions require usable times and explicit numeric commission evidence.
- Preserve the explicitly accepted historical manual Buy Limit with its legitimate blank attribution fields.

The existing COMPLETE receipt establishes the supplied baseline view. It does not exercise these missing-value cases.

### 7.9 Reconciliation

#### FLAT — partly corrected

The supplied receipt contains 75 checks and 15 failures. Every failure concerns the old v3 record. The nine historical orders, five executions and $50,565.08 cash pass the implemented account checks.

An equivalent synthetic format-9 clean record passes.

The accepted archive terms and order-fill sums are substantially improved. I could still obtain reconciliation after changing the historical commission consistently in both views, changing the historical database contract, or changing the average.

**Smallest fix at `demo_reconcile2.py` 178–187 and 208–223**

Freeze the accepted historical fee values, contract identity, execution times and weighted fill averages. Require one known non-null database instrument and the corresponding normalized MNQ March 2027 instrument in every relevant UI row, including the manual order.

#### CAL — remaining BLOCKER

I exercised the actual reconciliation predicates against controlled account views and database results.

The following corrections work.

- The intended target and FPX cases pass.
- Incorrect database trading date and contract are rejected.
- Incorrect database execution/order average is rejected.
- FPX Buy, Limit entry and target execution below limit are rejected.
- A contradictory execution commission between the two sources is rejected.
- A changed second position or order is rejected.
- The second database read is implemented.
- Unverified posting is separately reported.

I nevertheless reproduced the following incorrect acceptances.

| Mutation | Current outcome |
|---|---|
| Stop displayed on ES MAR27 while its database row remains MNQ | RECONCILED |
| Incorrect displayed order average | RECONCILED |
| Displayed execution times one day early | RECONCILED |
| Both database executions moved before the scheduled entry within the same trading date | RECONCILED |
| Target exit with no run log | RECONCILED |
| Unresolved FPX `returned null` | RECONCILED |
| FPX submission uncertainty omitted from the returned-order comparison | RECONCILED |
| One returned FPX plus two additional uncertain submissions | RECONCILED |
| Entry order sharing the protective OCO | RECONCILED |
| Reported execution fees totaling $8 with $1.88 inferred cash charges | POSTING CONSISTENT |

Three corrections are required.

**A. Bind the trade to the actual R3 run.**

At 208–223 and 243–264, compare every order and execution instrument, displayed average, commission and timestamp with its database counterpart. Convert database UTC ticks to the displayed CT precision.

Require the actual scheduled submission, execution IDs, order IDs, terms and chronology within R3's observed interval. A trading-date check alone spans most of a day.

At 285, require exactly the two protective orders to own the expected OCO.

**B. Account for every FPX submission.**

At 270–276, require exactly one matching account log and the R3 startup-through-stop interval even when no FPX exists.

Parse actual submission outcomes, including returned order, returned null and submission uncertainty. Require at most two distinct attempts. Resolve every attempt against terminal acknowledgment and executions. An unresolved null or exception requires manual stopped reconciliation.

Exclude diagnostic `checking FPX...` messages from the submission count.

**C. Separate demonstrated fee posting from arithmetic.**

At 312–322, the present test establishes approximately twice the recorded debit. It does not establish the sequence or source of the cash postings.

Require preserved evidence of the entry debit, closing posting, stable final cash and consistency with the observed execution-commission model. Leave the result UNVERIFIED when those facts are unavailable.

Also extend `reconcile.sh`'s output filter to include `^POSTING`, which it currently suppresses.

A correctly identified trade can remain reconciled while its fee model is unverified. Ordinary verified observations must wait for the latter qualification.

### 7.10 Emergency helpers

#### Cancellation — corrected

`order_cancel_any.py` 160–169 and 212–216 retain and compare the initial terminal state correctly.

Keep the single-request rule and final independent order/execution checks.

#### Residual Close — HIGH

`pos_close.py` correctly leaves a newly encountered dialog open, returns `CONFIRMATION PENDING` with exit 3 and avoids automatically pressing an affirmative button.

The already-flat branch now passes through the final external checks.

Remaining problems reproduced with simulated controls follow.

| Location | Defect | Smallest fix |
|---|---|---|
| `pos_close.py` 245–264 | No expected confirmation appears, yet a subsequent flat view can return successful Close | Treat missing or multiple expected dialogs as unresolved until independently reconciled |
| `pos_close.py` 249–250 | The checked display is Flat, followed by a printed Long 1 display, and FLAT can still pass | Parse and use the same final display for the decision and printed evidence |
| `pos_close.py` 217–218 | DRYRUN can succeed with open orders | Require a separately verified zero-open-order view for recovery acceptance |
| `dialog_confirm.py` 27, 35–39 | Masking before comparison makes different DEMO numbers indistinguishable | Compare the raw exact account identity internally and mask only printed output |
| `dialog_confirm.py` 32–43 | Additional differently titled dialogs or a surviving original dialog can still produce CONFIRMED | Bind the original handle and parent, reject competing dialogs and require disappearance |

I reproduced an affirmative invocation with a different DEMO account number substituted into the expected confirmation text.

The helper must also recognize the affirmative Close format independently, reject unexpected instruments and instructions, and require a fresh exposure check before any further action.

**Until the real confirmation format and identity checks are demonstrated, use the independently supervised recovery route.** The existing dry-run receipt establishes initial flat selection only.

### 7.11 Runbook v5

The earlier R3 identification, missed-entry handling, B3 deadline and separate posting result are worthwhile corrections.

Make the following changes before use.

1. **A1** requires actual loaded Analyzer evidence under §7.3.
2. **A3/B2** treat an uncertain enable as potentially enabled. Inspect immediately and establish the actual current run.
3. **Every SE** consumes a fresh successful SR, including abort and emergency checks.
4. **B4** preserves every submission outcome, entry cash observation and subsequent posting, including null and uncertain FPXs.
5. **B5/B6** require the corrected marked-history, stopped-state and calibration reconciliation checks.
6. **Interrupted drill** follows the exclusive recovery sequence whenever entry submission or exposure is possible. Disabling alone does not complete the recovery.
7. **C1–C5** explicitly require disabled-row inspection, verified shutdown and final stopped reconciliation before residual Close and release. Preserve the acknowledged manual HOLD route for immediate exclusive intervention.
8. **Confirmation pending** is a distinct exit-3 outcome. No blind repeat is permitted.
9. **Fee qualification** requires the preserved posting evidence and stopped review.

## 8. Installation decisions for Tuesday 15 December

| Activity | Decision | Required changes first |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the exact reviewed source and digest. Correct §§7.3–7.4 acceptance. Complete installed compilation, loaded-build identification and both fresh identical comparisons |
| **Flat-account tests** | **YES, conditional** | Complete installation qualification and v3 archival. Correct §§7.5, 7.7, 7.8 and FLAT §7.9. Establish the clean format-9 baseline, exercise acknowledged handoff, stopped release and empty-schedule restart |
| **First supervised calibration** | **NO** | Correct §§3.1–3.7. Compile and qualify the corrected installed build. Complete the flat exercises, correct CAL §7.9 and the applicable §§7.5–7.11 issues, and establish a reliable independent recovery route |
| **Ordinary supervised observations** | **NO** | Complete the preceding requirements and §3.8. Successfully calibrate, reconcile while stopped, establish the actual fee model, install reconciled state and independently read back verified settings |

I recommend combining all eight strategy corrections into one successor build before installation. This avoids repeating installation qualification and changing the predecessor and archival handling mid-evening.

### Calibration acceptance

Retain the planned long one-micro Simulation exercise and the $50,565.08 pretrade baseline. The illustrative $0.94 entry debit and $1.88 round-turn charge still require independent confirmation.

A normally filled calibration should finish with independently established flat exposure, every order terminal and reconciled, `commission unverified` HOLD and the recovery marker retained.

Preserve the original baseline and the evidence through stopped reconciliation.

This review covers explicitly scheduled, continuously supervised `DrillOnly` observations. Ordinary strategy-generated signals outside that mode remain outside the qualification.

## 9. Conclusion

V28 correctly implements R104 and preserves the evaluation regression. The remaining strategy defects include a reproducible premature recovery-marker retirement, and the evening tools can still certify an incorrectly attributed calibration or an uncertain recovery.

Before exposure:

1. Apply §§3.1–3.7 and preferably §3.8 in the same successor.
2. Stage, compile and identify the actual loaded build.
3. Correct the installation, state and account acceptance gaps.
4. Complete the flat-account exercises.
5. Clear the CAL reconciliation blocker and establish dependable exclusive recovery.
6. Skip the evening calibration if these prerequisites cannot be completed before its cutoff.

**RESULT: READY FOR DRILLS AFTER FIXES**