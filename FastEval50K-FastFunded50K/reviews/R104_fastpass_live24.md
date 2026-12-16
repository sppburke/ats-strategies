# R104 — FastPass50K v27 twenty-fourth live-mode review

**Approve v27 for installation qualification and the evaluation regressions. Approve flat-account testing after the operational acceptance fixes below. Withhold the first calibration trade and ordinary verified observations.**

All six R103 strategy corrections were applied correctly. The two-request FPX ceiling remains intact. The historical evaluation regression is unchanged.

I found additional one-micro evidence-handling defects. The corrected evening tools also retain several ways to certify an incorrect state, particularly during calibration reconciliation.

I worked read-only, offline and without other agents. Compilation, callback experiments, simulated file operations and historical replays used anonymous memory. No workspace, installation or account changes were made.

All strategy line numbers below refer to `FastPass50K_v27.cs`.

## 1. Verification of the delivered corrections

### 1.1 Source and compilation

| Evidence | Independent result |
|---|---|
| V27 source SHA-256 | `510705b985cbf46f4f9821b638017642594a0d65ffa4890cedd285ae8bcde933` |
| `compile_SHA256SUMS` | **Exact match** |
| V26 source | Matches the R103 reviewed digest |
| Supplied diff | Byte-for-byte match |
| NT 8.1.9.1 compiler receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| Harness archive integrity | Passed |
| NinjaScript properties | All 29 unchanged |
| Durable state | Format 9 unchanged |

The `1B10BD7E…` hash in `compile_receipt.txt` identifies the installed DLL. I independently matched it to the adjacent December 15 build snapshot, which still contains the installed v3 source.

The new receipt supersedes the outstanding v27 compilation qualification described in `CHANGES.md`. Installed compilation and verification of the subsequently loaded build remain necessary.

### 1.2 Applied corrections

I reconstructed v27 from the untouched v26 source and all nine C# fences in R103 §3. Every byte after the six header lines matches.

| R103 correction | Disposition | V27 lines |
|---|---|---|
| §3.1 Known account order IDs and changed attribution | **Applied correctly** | 3364–3369, 3396–3398, 3407–3413, 3505–3511 |
| §3.2 Entry regression at cancellation return | **Applied correctly** | 3346–3356, 3417 |
| §3.3 Active protective account terms | **Applied correctly** | 3421–3430 |
| §3.4 Independent position argument | **Applied correctly** | 1565–1585 |
| §3.5 Changed execution attachment | **Applied correctly** | 297–303 |
| §3.6 Final observations and commissions | **Applied correctly** | 1565–1595 |

I found no unauthorized strategy change.

### 1.3 Independent qualification

| Test | Result |
|---|---:|
| Delivered ordinary suite | **7,941 groups, 61,869 checks, zero failures** |
| Delivered instrumented suite | **7,979 groups, 62,036 checks, zero failures** |
| Bracket permutations | 360 per build |
| Fresh historical evaluation replays | Five exact matches |
| Experimental corrected ordinary suite | 7,941 groups passed |
| Experimental corrected instrumented suite | 7,979 groups passed |
| Experimental corrected supplementary suites | 15 groups, 182 checks passed |
| Experimental corrected historical replays | Five exact matches |

Both delivered callback logs matched their archived receipts byte for byte. The combined experimental corrections below also reproduced both logs.

I independently compiled the delivered strategy and the combined corrections under C# 7.3 with warnings treated as errors, including standalone compilation against separately compiled simulated services.

The simulated filesystem implements exclusive access, missing-directory failures, temporary files and replacement. Actual Windows sharing behavior remains an installed-test requirement.

## 2. FPX ceiling and additional experiments

The independent ceiling remains effective at **3925–3928**.

- Each authored FPX consumes an attempt before managed submission at 3974–3985.
- An unsettled attempt prevents another request.
- Null and throwing submissions consume attempts.
- The 30-second refusal interval remains effective.
- The exhaustion notice remains at 1535–1541.
- Retirement clears the collection at 3016.

I found no alternative live FPX submission bypass.

### Additional one-micro experiments

I used the 18:30 Chicago schedule, December 16 trading date, $50,565.08 baseline, both directions, synchronous and asynchronous entry reporting, alternative protective ordering and both applicable fee configurations.

| Finding | Disputed v27 decisions | With combined corrections |
|---|---:|---:|
| §3.1 Unproven entry ID | 32 retirements, 16 first FPXs | 0 |
| §3.2 Early protective account observations | 32 first FPXs | 0 |
| §3.3 Active protective identity and terms | 80 first FPXs | 0 |
| §3.4 Replaced execution attachment | 112 first FPXs | 0 |
| §3.5 FPX refusal contradictions | 32 retries | 0 |
| §3.6 Full-quantity cancellations | 16 first FPXs, 8 retirements | 0 |
| §3.7 Commission observations | 40 verified retirements | 0 |
| **Total** | **368** | **0** |

I separately delivered an actual delayed one-micro entry execution after each of the 32 disputed zero-fill retirements. V27 had cleared the marker in all 32. The experimental corrections retained it in all 32.

These are injected observation sequences. Several require inconsistent or transient provider evidence. They establish the strategy's decisions under those conditions. I cannot establish how frequently the installed Simulation service produces them.

## 3. Remaining one-micro defects and C# 7.3 corrections

The following corrections are cumulative. I tested them together.

### 3.1 HIGH — An unproven entry ID can disappear at cancellation return

**Lines 3346–3361, 3377–3378 and 3415–3419.**

R103 correctly added checks for a regressed entry state and malformed Market terms.

`BadDrillEntry()` does not inspect the order ID. `FreezeEntry()` can therefore miss an otherwise consistent terminal observation carrying a new, unproven ID.

I reproduced three cases.

| Observation | V27 result |
|---|---|
| Cancelled-zero managed entry acquires another ID before `CancelOrder()` returns, then reverts during logging | Reservation retired |
| Independent Cancelled-zero account copy carries an unproven ID at cancellation return, then disappears | Reservation retired |
| Previously filled entry account copy acquires an unproven ID during a position callback, then disappears | Timed FPX dispatched |

The delayed-entry follow-ups produced a genuine open micro, lost ownership and an absent durable marker.

**Correction**

At 3351 insert the additional condition immediately after `VetoCancel(a.State) ||`:

```csharp
(entryTerminalState.HasValue && entryIds.Count != 0 &&
 (accountRow || (!submittingEntry &&
  object.ReferenceEquals(a.Order, entryOrder))) &&
 !entryIds.Contains(a.Id)) ||
```

Keep the remainder of the existing veto.

The distinction matters. A broader test incorrectly blocked legitimate confirmed aliases during entry submission and the inherited superseded-entry recovery cases.

### 3.2 HIGH — A protective pair observed before its first managed report can be forgotten

**Lines 3395–3398 and 3421–3441.**

This is the most consequential newly reproduced closing-order case.

1. One entry execution establishes one open micro.
2. The position callback sees a Working stop, or both Working protective legs, with the correct signal.
3. Neither protective managed callback has arrived.
4. The account rows disappear before the next audit.
5. The strategy reaches the confirmed protection-shortage interval.

V27 dispatched the emergency FPX in all 32 variants.

The account observation has identified possible competing closing orders. The new §3.3 check requires an already established `CloseState`, and the existing general retention condition excludes these Working observations once `filledQty` is positive.

**Correction**

Immediately before 3421 add:

```csharp
if (i >= accountStart && a.Signal == entryName &&
    (a.Name == "Stop loss" || a.Name == "Profit target") &&
    !closes.Exists(c => c.Name == a.Name &&
        c.Acknowledged && Proven(c, a.Order, a.Id)))
    ObserveUnbound(a);
```

Use the existing resolution mechanism. A subsequent genuine callback can establish the identity.

This preserves the emergency FPX route when no protective order has ever been observed.

### 3.3 HIGH — Active protective contradictions remain incomplete

**Lines 3421–3430.**

The R103 correction covers independent account quantity, type, price, OCO and identity discrepancies.

It excludes the current managed protective reference and omits action and instrument from this particular observation check.

I temporarily changed each of the following during a current-instrument position callback, then restored it before the subsequent audit.

| Temporary observation | V27 timed FPX |
|---|---:|
| Current managed protective quantity 2 | 16/16 |
| Current managed protective type Market | 16/16 |
| Current managed protective OCO changed | 16/16 |
| Independent protective account action changed to the entry action | 16/16 |
| Independent protective account instrument changed | 16/16 |

There remained one actual protective pair and one entry execution.

**Correction**

Replace 3421–3430:

```csharp
if (closes.Exists(c =>
    (i >= accountStart ||
     object.ReferenceEquals(c.Order, a.Order)) &&
    c.Bracket && c.Name == a.Name &&
    c.DrillTerms != null && !c.Settled &&
    (a.Instrument != Instrument ||
     a.Signal != entryName ||
     a.Action != RequiredAction(false) ||
     DrillLegConflict(c, a) ||
     (!string.IsNullOrEmpty(c.Oco) &&
      !string.IsNullOrEmpty(a.Oco) &&
      a.Oco != c.Oco) ||
     (c.Ids.Count != 0 &&
      !Proven(c, a.Order, a.Id)))))
    ObserveUnbound(a, true);
```

Retain the current-reference restriction. Applying the new retention rule to every superseded protective reference broke inherited legitimate restoration tests.

### 3.4 HIGH consequence, provider-dependent — Other replacement attachment contradictions are still temporary

**Lines 171–199 and 297–325.**

R103 §3.5 correctly calls `DrillOrder()` on a replacement order attached to a retained execution.

That makes impossible cumulative counts, certain averages and Market OCO discrepancies persistent.

A broader `RowMatches()` failure can still disappear after the original attachment returns.

I removed the independent account execution row and changed the retained entry execution's attachment for one audit.

| Replacement observation | V27 timed FPX after restoration |
|---|---:|
| Cancelled 0 | 16/16 |
| Wrong action | 16/16 |
| Unproven order ID | 16/16 |
| Quantity 2 | 16/16 |
| Limit type | 16/16 |
| Wrong entry attribution | 16/16 |
| Missing attachment | 16/16 |

**Correction**

Keep line 297 and replace 298–303:

```csharp
if (seenExecutions.TryGetValue(id, out var stamp))
{
    var o = stamp.Execution.Order;
    if (object.ReferenceEquals(stamp.Order, o)) continue;

    if (o == null)
    {
        drillPrices[id] = double.NaN;
        continue;
    }

    var a = new OrderObservation(o);
    DrillOrder(a);

    if (!RowMatches(a, stamp) &&
        !earlyAliases.Exists(x =>
            x.Item1 == id &&
            SameExecutionOrder(x.Item2, a)))
        earlyAliases.Add(Tuple.Create(id, a));
}
```

This reuses the existing frozen execution-order comparisons. A subsequent genuine alias can establish identity where the retained observation permits it.

The null-attachment case deliberately requires independent reconciliation.

### 3.5 HIGH — FPX refusal evidence can change before the retry

**Lines 1482–1489 and 3432–3441.**

Two additional refusal cases produced a second FPX.

- The first FPX reported Cancelled 0 through an order callback whose object identified a Limit order. The object returned to Market before retry.
- Following a Cancelled-zero refusal, the current managed FPX briefly showed Rejected during a position callback. It returned to Cancelled before retry.

Both produced 16 disputed retries.

The distinction between Cancelled and Rejected matters because the configured realtime error handling can introduce platform recovery.

**Correction A**

Immediately before 1488 add:

```csharp
if (pType == 4 && c.Requested > 0 &&
    (atCallback.Quantity != c.Requested ||
     atCallback.Type != OrderType.Market))
    ObserveUnbound(atCallback, true);
```

**Correction B**

At 3433 replace the existing account-only terminal condition:

```csharp
(i >= accountStart && Terminal(a.State) &&
```

with:

```csharp
((i >= accountStart || closes.Exists(c =>
       c.Requested > 0 &&
       object.ReferenceEquals(c.Order, a.Order))) &&
  Terminal(a.State) &&
```

Keep the existing continuation through 3441.

This preserves the independently returned FPX reference recovery cases from R98 and the restored managed-identity controls from R97.

### 3.6 HIGH consequence, lower-confidence occurrence — Full-quantity cancellations can be treated as coherent fills

**Lines 210–211, 1436–1443, 1464–1470 and 1522–1533.**

The strategy rejects Filled with an incomplete quantity.

It permits the converse contradiction on the one-micro drill.

I supplied consistent Cancelled 1 callback and account snapshots together with one genuine execution.

- A Cancelled 1 entry permitted 16 timed FPXs.
- A Cancelled 1 timed closing order permitted eight verified retirements.

The evening reconciliation correctly requires Cancelled 0 for these one-micro orders. The strategy should withhold automatic decisions on the same contradiction.

**Correction**

Replace the test at 210:

```csharp
if (a.Filled < 0 || a.Filled > a.Quantity ||
    (a.Quantity > 0 && a.Filled == a.Quantity &&
     (a.State == OrderState.Cancelled ||
      a.State == OrderState.Rejected)))
    drillPrices[""] = double.NaN;
```

Immediately before 1442 add the independent callback-argument check:

```csharp
if (pType == 4 && filled == quantity &&
    quantity > 0 &&
    (orderState == OrderState.Cancelled ||
     orderState == OrderState.Rejected))
    drillPrices[""] = double.NaN;
```

`DrillOrder()` already restricts the first correction to active drills.

I have no evidence that the installed Simulation service normally publishes these terminal combinations.

### 3.7 HIGH for verified observations — Commission amendments remain observable outside position callbacks

**Lines 246–295, 1417–1423, 1587–1594, 1699–1704, 2860–2865, 3138–3158 and 3986–3988.**

R103 §3.6 correctly added commission inspection to position callbacks.

Equivalent observation gaps remain during other callbacks and managed returns.

I exercised five cash-only cases.

| Transient evidence | V27 verified retirements |
|---|---:|
| Entry commission amendment visible at a subsequent order callback | 8/8 |
| Entry commission amendment during a duplicate closing execution callback | 8/8 |
| Entry commission amendment visible at FPX return | 8/8 |
| Nonzero account execution commission before its zero-commission strategy callback | 8/8 |
| Closing commission amendment visible during a subsequent order callback | 8/8 |

All finished flat with matching final cash.

The first calibration remains protected by the unverified-fee HOLD. This correction is required before verified observations.

**Correction A — Share commission inspection across callback boundaries**

Change the signature at 3138 to:

```csharp
private void CaptureBoundary(
    string origin = "drill boundary")
```

At 3145 use:

```csharp
CaptureCallbackViews(origin);
```

Replace 3153–3158:

```csharp
private void CaptureCallbackViews(
    string origin = "drill callback")
{
    if (!entryActive || pType != 4) return;

    if (exitQty == 0)
    {
        CaptureDrillViews();
        DrillCashVeto();
    }

    if (VerifiedRoundTurn >= 0)
    {
        try { CheckCommissions(true); }
        catch (Exception)
        {
            CommissionChanged(origin);
        }
    }
}
```

At 1572 use:

```csharp
CaptureBoundary("position update");
```

Remove the now-duplicated commission block at 1587–1594.

**Correction B — Preserve the early cash-only commission observation**

Add alongside the drill fields near 134:

```csharp
private bool earlyFee;
```

Reset immediately before 1195:

```csharp
earlyFee = false;
```

Immediately after 286 add:

```csharp
if (CashOnly && !seenExecutions.ContainsKey(id))
{
    try { earlyFee |= e.Commission != 0; }
    catch (Exception) { earlyFee = true; }
}
```

Replace `FeesAgree()` at 2860–2865:

```csharp
private bool FeesAgree()
{
    return !(CashOnly && earlyFee) &&
        Finite(reportedFees) &&
        (CashOnly
            ? reportedFees == 0
            : Math.Abs(reportedFees -
                filledQty * VerifiedRoundTurn) <= 0.005);
}
```

This preserves the original reported-fee sum and allows supervision of known exposure to continue.

### 3.8 Qualification of the combined changes

All seven corrections compiled together under C# 7.3 against the simulated API.

They withheld all 368 selected disputed decisions and retained all 32 delayed-entry markers. Both complete inherited callback logs remained identical, including the legitimate alias, delayed-evidence, restored-reference and refusal controls.

The corrected source also passed both supplementary suites and all five historical replays.

**The experimental corrections have not been compiled against the installed NinjaTrader assemblies.**

## 4. Worst simulated DEMO outcomes

The following assumes one original micro, one intended protective pair, functioning OCO unless otherwise stated and no independent liquidation.

| Defect | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §3.1 Entry ID | One unrecognized open micro with the recovery marker cleared. Reproduced in the delayed-execution tests | Additional exposure across a later reservation, or a competing timed close |
| §3.2 Early protection | Emergency FPX competes with an existing protective order | Up to two reversed micros if both FPXs execute alongside one protective fill |
| §3.3 Protective identity | Incorrect or disputed protection, or an FPX against a protective closing transition | Up to two reversed micros under competing fills |
| §3.4 Execution attachment | Timed FPX proceeds despite contradictory evidence about the original entry | Incorrect exposure attribution or a competing close, potentially two reversed micros |
| §3.5 FPX refusal | Second FPX competes with a disputed first request | One reversed micro from both FPXs, or two with a protective fill. Platform recovery introduces additional independent exposure risk |
| §3.6 Full cancellation | Incorrect terminal attribution permits an exit or confirmed retirement | Competing close or incorrect durable settlement |
| §3.7 Commission amendments | Verified marker clears despite a conflicting fee history | Incorrect fee qualification, confirmed accounting or subsequent sizing. No additional closing request arises directly |

### Reversal arithmetic

For an original long micro:

| Executed closing orders | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reporting and functioning OCO, at most one FPX actually executes. The maximum competing-exit consequence under those assumptions is one reversed micro.

The 40-tick stop represents $20 gross movement on the original MNQ micro. It provides no loss ceiling on an unprotected reversal.

The FPX ceiling cannot guarantee liquidation, constrain independent platform actions or bound exposure across separate reservations.

## 5. `BacktestChain=true`

**No evaluation-engine correction is required.**

I found no v27 change reachable through the supported historical evaluation path that changes its results.

| Region | Evaluation effect |
|---|---|
| Live submission | Historical branch bypasses `SubmitLive()` at 988 |
| Order callback | Returns at 1412 |
| Position callback | Returns at 1563 |
| Execution callback | Returns at 1664 |
| Changed attachment and protective checks | Restricted to live drill supervision |
| `SafeWatch()` | Rejects chain mode at 4112 |
| Historical signals, sizing, exits, accounting and CSV | Unchanged |

Realtime chain mode remains refused at 612–616.

### Independent evaluation replay

I replayed 2,670,437 primary bars across 1,965 trading dates for each configuration.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V27 baseline | 3,853 | 2,368 | 958 | 0 |
| V27 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V27 archived queue extreme | 3,853 | 2,368 | 958 | 0 |
| V27 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| V27 actual revised installation extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all five | 3,853 each | 2,368 | 958 | 0 |

Every replay reproduced ten session-end entry cancellations.

The normalized CSV SHA-256 remains:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

There is one documentation discrepancy. `ANALYZER.md` and the harness queue replay retain `CashOnlyEntryPerMicro=-1`. The revised installation extreme queue uses `1000000`. I tested that exact additional setting independently.

The inherited funded coverage and settlement limitations remain separate.

## 6. Later qualification

Keep these outside tonight's one-micro approval.

| Case | Further qualification |
|---|---|
| Multiple entry executions | Partial fills, remainder cancellation, weighted prices and execution attribution |
| Multiple protective pairs | Independent per-pair OCO histories and quantity allocation |
| Partial FPX across distinct entry lots | Residual lot attribution |
| Account collection contention | Preservation of observations when a collection monitor is unavailable |
| Worker-lock contention | Remove platform property inspection through `BadOlderEntry()` during the final worker-lock checks |
| Reconnection | Replay completeness, amendments and independent recovery |
| Changing Simulation authorization | Revalidate connection authorization after entry |
| Actual competing fills | Provider acceptance, managed OCO behavior and reversal recovery |

The previous independent manual Buy Limit demonstration remains sufficient for its original purpose. I found no reason to repeat that order.

## 7. Evening tools against R103

I compared the supplied tools with their corresponding adjacent operational copies. They agree. The operational `_off` inspector and populated `pos_close_close.py` contain the expected substitutions.

All supplied Python files parse successfully. The shell scripts pass Bash syntax checking.

### 7.1–7.11 Disposition

| R103 item | Disposition | Remaining issue |
|---|---|---|
| §7.1 Installation staging | **Not corrected for v27** | Operational source and `target.env` select v26 |
| §7.2 Earlier operational corrections | **Partly corrected** | Both row templates remain correct. Acceptance gaps below |
| §7.3 Installer and snapshot | **Partly corrected** | Snapshot comparisons implemented. Independent loaded-build identification remains missing |
| §7.4 Analyzer metadata | **Partly corrected** | Actual instrument and date contradictions pass. Calculate comes from source |
| §7.5 State acceptance | **Partly corrected** | Genuine startup and marked handoff work. Incorrect schedule, run history and chronology can pass |
| §7.6 Manual request and release | **Corrected** | Retain the existing operational prerequisites |
| §7.7 Jobs and rows | **Partly corrected** | Grid enforcement works. Confirmation exception remains too permissive |
| §7.8 Complete reader | **Partly corrected** | New material fields compared, but missing attribution and impossible state combinations can pass |
| §7.9 FLAT reconciliation | **Substantially corrected** | Historical material consistency still incomplete |
| §7.9 CAL reconciliation | **Partly corrected — BLOCKER** | Correct FPX naming works. Wrong trade attribution, contradictory second view and unposted cash can pass |
| §7.10 Cancellation | **Partly corrected** | Contradictory terminal transitions can pass |
| §7.10 Residual Close | **Partly corrected — HIGH** | Ambiguous affirmative dialogs and regressed final displays can pass |
| §7.11 Runbook v4 | **Partly corrected** | Acceptance criteria and abort handling require the changes below |

### 7.1 Installation staging

Both `../src/FastPass50K.cs` and the operational `target.env` select:

```text
2fa6c1482e6296de687ecd2b6f39de02f39569eb4e40bba607764c88d29cd152
```

That is v26.

For installation of unmodified v27, stage its exact source and use:

```bash
NEW=510705b985cbf46f4f9821b638017642594a0d65ffa4890cedd285ae8bcde933
CHECK='position update'
```

I verified that this UTF-16 literal occurs in the separately compiled v27 strategy and is absent from the separately compiled v26 strategy.

It is a relatively generic literal within a shared DLL. Use it only as supporting evidence.

For the corrected successor, use its own digest and preferably a unique build-identifying literal.

The old v3 archive still matches the installer's `OLD` hash.

If v27 is installed first, update the previous-source guard for the successor. Preserve the original v3 archive and do not repeat step 12 against an established format-9 account.

### 7.3 Installer

`install_1215.sh` lines 112–129 correctly enforce the build snapshot result and compare the snapshot source digest with `NEW` and DLL digest with the step-5 digest.

I verified both the snapshot producer's relative path and the actual snapshot JSON structure.

The earlier path-collision BLOCKER remains cleared.

**Remaining loaded-build gap**

The runbook at line 14 treats in-process compilation, presence in the refreshed Analyzer picker and successful regressions as evidence of the loaded version.

V26 and v27 have identical evaluation output and identical strategy properties. Those observations cannot distinguish them.

**Smallest fix:** obtain the loaded strategy module's version identifier and compare it with the installed DLL's module version identifier. Alternatively, add a uniquely versioned runtime message in the successor's `State.DataLoaded`, recording the effective Calculate value as well.

For example:

```csharp
Print("FastPass50K R104 candidate 1, module " +
    typeof(FastPass50K).Module.ModuleVersionId +
    ", Calculate=" + Calculate);
```

Use the exact reviewed candidate identifier. Capture this evidence from the fresh Analyzer and the live row.

The additional diagnostic is separate from my tested strategy corrections.

Also replace the snapshot's Python `assert` statements at 122–123 with explicit failing comparisons so optimized Python execution cannot suppress the checks.

### 7.4 Analyzer metadata

`check_meta.py` lines 16–65.

The following improvements work.

- Future timestamps outside the allowed clock tolerance are rejected.
- Recorded strategy properties and the selected base settings are compared.
- Incorrect bar values, explicit Calculate discrepancies and incorrect cash-only values are rejected.
- Both queues include `CashOnlyEntryPerMicro`.
- The installation attempt suffix includes the date and milliseconds.

I tested the actual checker using metadata derived from the adjacent genuine Analyzer receipt.

| Discrepancy | Result |
|---|---|
| Incorrect property-grid bar value | Rejected |
| Incorrect property-grid cash-only setting | Rejected |
| Explicit Calculate other than OnBarClose | Rejected |
| Materially future finish | Rejected |
| Actual instrument changed to ES MAR27 | **META: OK** |
| Actual end date changed to December 1 | **META: OK** |

**Smallest fix**

Add the actual instrument and date checks immediately after the existing property-grid checks:

```python
ok("actual MNQ contract",
   sa.get("textBox") in ("MNQ DEC26", "MNQ 12-26"))

for key, field in (("From", "from"), ("To", "to")):
    actual = "NinjaScriptBasePropertyGridEditorPDEX_" + key
    ok("actual " + key, sa.get(actual) == q[field])
```

These are the column identifiers in the adjacent genuine metadata.

The source inspection at 44–49 establishes the intended default Calculate assignment. It cannot independently establish the effective runtime value. Obtain that evidence as described in §7.3.

Add `CashOnlyEntryPerMicro` to both `params_required` lists as well. The downstream comparison already checks its application.

### 7.5 State acceptance — original startup BLOCKER cleared

`state_eval.py` lines 54–127 and `state_read.ps1` lines 6–36.

I exercised the actual checker against record, heartbeat and log messages generated by the simulated v27 strategy, with the account masked in the same form as the operational reader.

| Experiment | Result |
|---|---|
| Genuine empty-schedule startup | PASS |
| Genuine clean restart | PASS |
| Genuine scheduled calibration startup | PASS |
| Genuine clean manual handoff | PASS |
| Genuine marked manual handoff | PASS |
| Normal unverified calibration completion | PASS |
| Matching shutdown | PASS |
| Substituted shutdown run ID | Rejected |
| Scheduled run supplied as `flat_start` | **PASS** |
| Unrelated `--prev-run` supplied | **PASS** |
| Dispatch timestamps years old with recent audit completions | **PASS** |
| Wrong `pendingSignal` in marked handoff | **PASS** |
| Shutdown recovery flag contradicting the marked record | **PASS** |

The simulated heartbeat samples were generated by successive watchdog calls. The PowerShell seven-second delay itself was not exercised on Windows.

#### A. Empty schedule and effective settings

Lines 97–99 check the drill line only when `--drill` is supplied.

Consequently A4 and A11 can certify a scheduled row.

For `flat_start` and `clean_restart`, collect the drill authorization messages in the selected startup interval.

- Without `--drill`, require zero authorization messages.
- With `--drill`, require exactly one matching message.
- Require the expected settings lines after the optional authorization and before startup.
- Require `MaxMicros 1`, unknown fees for tonight, and the appropriate active-contract and trading status.
- Require a positive yardstick for B3. A zero yardstick prevents the entry at strategy line 951.

Continue the independent configuration comparison for DrillOnly, direction, quantities, stop, target and hold.

#### B. Heartbeat chronology

At 66–69 the lower freshness bound applies to the audit completion. A much older dispatch can pass. The second sample also uses the first box time for its lower bound.

Use each sample's own acquisition time:

```python
for d, c, now in ((d1, c1, now1), (d2, c2, now2)):
    ok("fresh dispatch and completed audit",
       None not in (d, c, now) and
       now - timedelta(seconds=60) <= d <= c <=
       now + timedelta(seconds=2))

ok("successive audits",
   None not in (d1, c1, d2, c2) and
   d1 <= c1 < d2 <= c2)
```

Require valid box timestamps and the actual sampling interval for stopped checks too.

For manual acknowledgment, require the detected `MANUAL ON` time to belong to this intervention and precede both qualifying audit samples. Repeat sampling when the first heartbeat still belongs to the previous state.

#### C. Previous run and shutdown

Lines 74–76 require only that the provided previous run differ from the current one.

Require that the immediately preceding startup and stopped-run evidence identify `--prev-run`, with no intervening startup.

At 90–96 parse the full shutdown message emitted at strategy lines 655–656. Compare its recovery flag, pending signal, stateOk, validated and run ID with the expected stopped state.

An unclean shutdown should remain available as evidence of a fault. It must not receive a clean rehearsal verdict.

#### D. Marked handoff and completion

At 119 and 125, a nonempty signal is sufficient.

Require the actual reservation's signal from the current run's `recovery marker installed for` line. Match it to the record and, where available, the entry and execution evidence.

Require unchanged pre-trade confirmed profit, model profit and daily P&L in the clean and marked rehearsal records.

The whole-log reader and second box clock are correctly implemented.

### 7.6 Manual request and release — corrected

The request and release helpers retain the accepted protections.

- Exact format and account check.
- Exclusive sibling gate.
- CreateNew switch and durable flush.
- Matching file stems and unique required files.
- Existing instance lock held exclusively throughout stopped release.
- Stationary heartbeat for 20 seconds.
- Removal of only the switch.

Keep the A8–A9 stopped-run and reconciliation prerequisites before release.

### 7.7 Job acceptance and row handling

The inspector now enforces the expected count, first-row identity, target state and every other row off at `fp_3_inspect.py` 368–379.

The operational ON and OFF variants have the correct substitutions.

The whole-pipeline status checks in `row_setup.sh`, `reconcile.sh` and the installer jobs are improvements. Runner startup and `alive after wait: 0` are now checked.

Both row templates remain appropriate for tonight's flat and unverified calibration configurations.

**Remaining HIGH issue — Order Confirmation interruption**

`enable_row.sh` 17–25 accepts the three familiar enable messages without requiring the exact documented failure ending. The acknowledgment check also accepts `windows 0` after the interruption.

The genuine previous receipt includes all of the following:

- One dispatched enable click.
- Only the Order Confirmation interruption.
- Complete scan showing the expected enabled target and all others off.
- Rollback blocked by that same confirmation.
- Target still on after rollback.
- The specific enable-validation STOP.
- Final `[exit 1]`.
- Independent acknowledgment of exactly one recognized notice.

**Smallest fix:** require that entire exception sequence, reject any timeout or additional failure, and require `windows 1` followed by `acknowledged; still open: False` for that branch. Permit `windows 0` only on the clean enable-success branch.

Keep the independent ON inspection.

In `box_ps.sh` line 9, capture `$?` immediately after the pipeline instead of `PIPESTATUS[0]`. Require successful SR collection before evaluating its output.

### 7.8 Complete account reader — partly corrected

All four embedded readers match `tabs_lib_block.py` byte for byte.

The current receipt supports successful enumeration of nine orders, five executions, zero positions and $50,565.08 cash.

The improved reader rejects several previously accepted blank or malformed values. It still permits material omissions.

| Location | Remaining defect | Smallest fix |
|---|---|---|
| 6–15, 46–52 | Order OCO and execution Name are reread but absent from `REQ`. Missing columns can compare as two absent values | Require exactly one of every material header |
| 81–98 | Blank protective name or OCO can pass | Require protective attribution where the order belongs to the drill. Preserve valid empty manual-order fields |
| 97–98 | PartFilled 0 and PartFilled equal to the full quantity pass | Require `0 < filled < quantity` |
| 65–66 | An asserted Long or Short with quantity zero can be ignored as flat | Require a consistent flat representation or reject the row |
| 73–75 | Commas are removed before validating integer syntax | Accept digits or correctly grouped thousands only |

I reproduced the accepted PartFilled contradictions and missing protective OCO using the supplied predicate.

Include execution commission, order average and timestamps in the material reread when those values will be used to certify calibration.

Regenerate all four embedded readers after correction.

### 7.9 Reconciliation — CAL BLOCKER

I exercised the actual `run()` predicate with in-memory database, account-view and record substitutes. The tests used the historical baseline IDs and the one-micro calibration structure.

#### FLAT

The supplied receipt's 15 failures remain consistent with the old v3 record. Its other 37 checks pass.

A synthetic correct format-9 baseline passed the current checker.

However, changing the historical Filled 9 entry to Filled 8 in both the database and order tab, while retaining all nine execution units, also passed FLAT reconciliation.

The cumulative-execution comparison at 238–241 applies only to new CAL orders.

**Smallest fix:** apply the cumulative-fill comparison to the complete order history in both modes. Compare the historical baseline terms and execution quantities with the accepted archive, including the additional zero-fill manual order.

#### CAL — results

| Supplied evidence | Actual result |
|---|---|
| Correct target settlement | RECONCILED |
| Correct `FPX4_<pendingSignal>` settlement | RECONCILED |
| Correct refused FPX followed by target | RECONCILED |
| Incorrect protective OCO | Rejected |
| Closing execution before entry | Rejected |
| Extra Filled FPX without execution | Rejected |
| Entry submitted as Limit | **RECONCILED** |
| Stop belongs to ES MAR27 | **RECONCILED** |
| Closing execution named Stop loss but closing order is Profit target | **RECONCILED** |
| FPX order is Buy Limit despite Sell execution | **RECONCILED** |
| Target executes below its limit | **RECONCILED** |
| Execution database timestamps moved to the preceding day | **RECONCILED** |
| Order average contradicts execution | **RECONCILED** |
| Execution-tab commission contradicts database | **RECONCILED** |
| $40 gross target with unchanged baseline cash on both reads | **RECONCILED** |
| Second account view contains a new open position | **RECONCILED** |

The FPX naming BLOCKER from R103 is corrected. These remaining false positives prevent CAL acceptance.

#### A. Database and account identity

`demo_reconcile2.py` 152–153 and 179–194.

The queries do not retrieve instrument identity. The comparisons omit material time, order average and execution fee evidence.

Retrieve the database instrument identifier for both tables and resolve it using the installed database schema. Compare the actual contract and timestamps with the tab and recorded trading interval.

For every new execution require:

```python
o = byid.get(str(r[8]))
ok("execution matches its order",
   o is not None and
   r[7] == o[1] and
   DBACTION.get(o[2]) ==
       {0: "Buy", 1: "Sell"}.get(r[10]))
```

Compare the one-micro filled order average with its execution price, and reconcile the displayed execution commission with the database's commission and fee representation.

#### B. Calibration order terms and FPX attempts

At 220 require the entry order to be Market.

For every identified FPX require:

```python
ok("FPX is Sell 1 Market",
   DBACTION.get(o[2]) == "Sell" and
   DBTYPE.get(o[3]) == "Market" and
   o[4] == 1)
```

Require the scheduled contract on **every** new order and execution.

For the target require:

```python
if kind == "target":
    ok("target respects limit", x[4] >= xo[8])
```

Require finite positive on-tick execution prices.

Match the set of FPX attempts to the actual current-run submission evidence, including returned orders, null submissions, uncertain requests and refused attempts. The current count of database FPX orders cannot establish the number of authored requests.

Preserve the current correct positive-attempt naming and the two-request maximum.

#### C. Second view and final cash

At 249 the code discards the second complete account view except for its cash value.

Retain that view and require:

- Identical order and execution identities and material terms.
- Zero nonterminal orders.
- Zero signed exposure.
- Agreement with refreshed database evidence.
- Stable cash.
- Independent confirmation of completed fee posting.

The unchanged-baseline target experiment still calculated $40 in apparent charges, exactly the failure R103 identified.

Stable intermediate cash can remain stable for 15 seconds.

**Smallest safe operational fix:** split settlement identity and fee qualification. Return a separate `POSTING UNVERIFIED` outcome until the independently captured entry debit, closing execution, account cash postings and settled balance support the result.

Do not permit ordinary verified observations from the present `RECONCILED` result alone.

### 7.10 Emergency helpers

#### Cancellation — HIGH

`order_cancel_any.py` 149–158 and 190–208.

The new helper correctly rechecks the Cancel column, button, selected account and ID. It compares the final order identity and execution quantities.

There is a gap when the order is already terminal on the first inspection. `state` remains `None`, so the final predicate accepts a different terminal disposition.

I reproduced:

| Initial observation | Final observation | Result |
|---|---|---|
| Cancelled 0 | Filled 1, matching final executions | **TERMINAL** |
| Filled 1 | Cancelled 0, matching final zero executions | **TERMINAL** |
| Cancelled 0 | Rejected 0 | **TERMINAL** |

The first case can represent a late fill requiring a fresh exposure decision. The second loses an already observed execution quantity.

**Smallest fix**

At 156 retain the initial terminal disposition:

```python
if mine[0]["State"] in TERMINAL:
    state = mine[0]["State"]
    initial_filled = _int(mine[0]["Filled"], "initial fills")
    outcome = "already terminal (%s); nothing requested" % state
```

Add a corresponding final check:

```python
stable_terminal = (
    mine[0]["State"] not in TERMINAL or
    (final[0]["State"] == mine[0]["State"] and
     tab_filled == initial_filled)
)
```

Evaluate this only after establishing a unique final row. Require it in `good`.

Include Name and OCO in the pre-invocation material comparison at 162.

A changed terminal observation should require reconciliation and a new position decision. Keep the single-request rule.

#### Residual Close — HIGH

`pos_close.py` 217–218 and 229–264.

The previous sign, contradictory-side, competing-order, account-prefix and missing-confirmation defects are corrected.

I exercised `run()` with simulated controls.

| Observation | Result |
|---|---|
| Expected `DEMO123`, dialog contains `DEMO1234` | Rejected |
| Close dialog identifies the intended account and contract plus another account and contract | **Confirmed** |
| `Cannot close DEMO123 MNQ MAR27. Retry?` | **Confirmed** |
| Basic Entry briefly Flat, then Long 1 at the printed final read | **FLAT** |
| Already-flat path with a surviving window | **Success** |

The confirmation test establishes token presence. It does not establish a unique affirmative close instruction.

**Smallest fixes**

1. Match an independently recognized confirmation title, exact complete message format and expected affirmative button. Reject additional accounts, instruments, conflicting instructions and error dialogs.
2. Do not interpret the first historical Flat observation as final. Require `display(win) == ("Flat", 0)` again immediately before closing the window.
3. Route the already-flat path through the final independent position, surviving-order and remaining-window checks.
4. Treat any additional confirmation or uncertain submission as unresolved.

The dry-run receipt establishes initial flat selection only.

A reliable independently operated recovery route remains an acceptable alternative to the automated Close helper. I would use that route until the real confirmation format is established.

### 7.11 Runbook v4

The overall sequence is substantially improved.

Make the following changes before relying on it tonight.

| Stage | Required change |
|---|---|
| A1 | Stage the reviewed candidate. Require independent loaded-module and effective Calculate evidence |
| A3 | Accept only the complete documented confirmation interruption, followed by its actual acknowledgment |
| A4–A11 | Enforce the empty schedule, settings, sample chronology, previous-run correlation and complete shutdown evidence |
| A5/A9 | Require the corrected historical fill reconciliation and format-9 baseline |
| B2–B3 | Record R3 as soon as its startup is observed. Enforce the actual one-micro settings, authorized schedule and positive yardstick |
| B3 abort | At the deadline, obtain acknowledged authority or definitive disable promptly. Do not let an outstanding long-running helper delay the intervention |
| B4 | Continue direct supervision. Record every authored FPX request and actual account posting |
| B5 | Retain independent flatness and terminal-order verification |
| B6 | Require corrected CAL identity, second-view and posting evidence |
| C1 | Match the marked signal to the actual reservation and both heartbeat samples to the intervention |
| C3–C5 | Use corrected helpers or established independent controls. Disable and verify shutdown before final stopped reconciliation |

At line 39 replace the generic `fp_4_disable + fp_3_inspect` reference with the populated `disable_row.sh` procedure. The supplied generic inspector still contains its substitution placeholder.

If B3 fails before R3 can be identified, establish the actual current run or definitive absence of submission authority independently. Do not substitute the previously recorded R2.

Preserve the missed-entry instruction. The calibration schedule must never be left enabled for the next trading date.

## 8. Installation decisions for Tuesday 15 December

| Activity | Unmodified v27 | Required prerequisites |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the exact reviewed candidate, digest and distinguishing text. Complete installed compilation, loaded-build identification, corrected metadata acceptance and both fresh comparisons |
| **Flat-account tests** | **YES, conditional** | Complete installation qualification and v3 archival. Correct §§7.5, 7.7 and the FLAT acceptance gaps in §§7.8–7.9. Establish the clean format-9 baseline, acknowledged handoff, stopped release and empty-schedule restart |
| **First supervised one-micro calibration this evening** | **NO** | Correct §§3.1–3.6. Compile and qualify that corrected installed build. Complete the flat exercise and applicable operational corrections in §§7.5 and 7.7–7.11, including a reliable independent recovery route |
| **Ordinary supervised one-micro observations** | **NO** | Complete all preceding requirements and §3.7. Successfully calibrate and reconcile while stopped, establish the actual fee model, install reconciled state and independently read back the verified fee settings |

I recommend incorporating all seven strategy corrections into one successor build before installation. This avoids qualifying two installed builds and modifying the installer between them.

If the corrected candidate cannot complete qualification in time, proceed with installation qualification and permitted flat testing only. Skip the scheduled calibration.

### Calibration economics

Retain the planned long one-micro entry, 40-tick stop, 80-tick target, ten-minute hold, both fee settings at −1 and `CostPerMicro=2`.

| Event | Gross | Illustrative cash |
|---|---:|---:|
| Baseline | — | $50,565.08 |
| Entry debit only | — | $50,564.14 |
| Stop without slippage | −$20.00 | $50,543.20 |
| Target without improvement | +$40.00 | $50,603.20 |
| Timed exit at entry | $0.00 | $50,563.20 |

These illustrations use the previously inferred $0.94 entry debit and $1.88 round-turn charge. The one-micro calibration must independently establish both.

A successfully filled calibration should finish with independently confirmed flat exposure, all orders reconciled, `commission unverified` HOLD and the recovery marker retained.

Preserve the original $50,565.08 baseline through stopped reconciliation.

This approval covers explicitly scheduled, continuously supervised `DrillOnly` Simulation observations. Ordinary strategy-generated signals outside that mode remain outside this qualification.

## 9. Conclusion

**All six R103 strategy corrections are implemented correctly. The original startup and FPX-naming BLOCKERs are cleared. The FPX ceiling and historical evaluation regression remain intact.**

The remaining prerequisites are:

1. Stage and independently identify the intended loaded build.
2. Correct entry-ID, early protection, active protective evidence, replacement attachment, FPX refusal and full-cancellation handling before exposure.
3. Correct the remaining commission observations before verified trading.
4. Strengthen the state checker's schedule, chronology, run and reservation acceptance.
5. Complete the Analyzer metadata, confirmation-interruption and account-reader checks.
6. Correct historical and calibration reconciliation, including the second account view and independent posting evidence.
7. Correct the emergency helpers or establish reliable independent recovery controls.
8. Complete installed regressions and the flat handoff, release and restart exercise.

The combined experimental strategy corrections withheld all 368 disputed decisions and retained all 32 delayed-entry markers while preserving both complete callback logs and all five evaluation comparisons.

**The 16:00 installation may proceed for qualification after staging the intended build. Keep the calibration row disabled until the applicable corrections and installed tests pass.**

RESULT: READY FOR DRILLS AFTER FIXES