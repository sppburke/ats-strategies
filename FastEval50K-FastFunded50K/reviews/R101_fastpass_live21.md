# R101 — FastPass50K v24 twenty-first live-mode review

**Approve v24 for installation for the evaluation regressions and flat-account tests. Withhold the first calibration trade pending the corrections in §§3.1–3.4. Complete §3.5 before ordinary verified observations.**

All six R100 corrections were applied correctly. The FPX ceiling remains effective. The evaluation regression is intact. **I accept the independent manual order-control demonstration.** There is no need to repeat that order.

I found further one-micro cases involving transient exposure observations, cash evidence, independent order averages and execution identity. Several require inconsistent provider observations. Their frequency on the actual Simulation connection is unknown.

I worked read-only, offline and without other agents. Independent compilation, callback experiments and historical replays used anonymous memory. No workspace files were changed.

All strategy line numbers refer to [FastPass50K_v24.cs](FastPass50K_v24.cs).

## 1. Verification of the delivered corrections

### 1.1 Source identity

| Evidence | Independent result |
|---|---|
| V24 source SHA-256 | `e6b3ff64c5311a06d1434871cc68d1ec2f5807151ccc080b435421acdc45d4c9` |
| `compile_SHA256SUMS` | **Exact match** |
| V23 source | Matches the R100 reviewed digest |
| Supplied diff | Byte-for-byte match |
| NT 8.1.9.1 compiler receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 29 unchanged |
| Durable record | Format 9, unchanged |
| Harness archive integrity | Passed |
| Inherited harness inputs | Match the v23 archive |

The `1B10BD7E…` digest in [compile_receipt.txt](compile_receipt.txt) identifies the installed DLL. The separate compiler-input checksum matches the exact v24 source.

The v24 compiler receipt supersedes the outstanding compilation qualification in `CHANGES.md` and `ANALYZER.md`. Verification of the subsequently installed and loaded build remains necessary.

### 1.2 Applied corrections

I reconstructed the v24 body from the untouched v23 source and the 29 C# blocks in R100 §3. Every byte after the six header lines matches.

| R100 correction | Disposition | V24 lines |
|---|---|---|
| §3.1 Entry cancellation and zero-fill evidence | **Applied correctly** | 1939–1942, 1957–1958, 3579–3580, 3961–3968 |
| §3.2 Position observations | **Applied correctly** | 1509, 3055–3068, 3106, 3858 |
| §3.3A Invalid cash events | **Applied correctly** | 103, 1081, 2707, 2727, 3809 |
| §3.3B First calibration debit | **Applied correctly** | 2669–2670 |
| §3.4 Protective cancellation, stale references and FPX account evidence | **Applied correctly** | 1426–1431, 3271, 3285–3297, 3311 |
| §3.5 Execution orders, aliases, duplicates and averages | **Applied correctly** | 140–196, 238, 309–316, 1138, 1372–1380, 1591–1615 |
| §3.6 Terminal protective prices | **Applied correctly** | 3530–3536 |

I found no unauthorized strategy change.

### 1.3 Independent qualification

| Test | Result |
|---|---:|
| Delivered-source ordinary suite | **6,832 groups, 50,324 checks, zero failures** |
| Delivered-source instrumented suite | **6,870 groups, 50,491 checks, zero failures** |
| Bracket permutations | 360 per build |
| R100 cases against untouched v23 | 476 adverse cases reproduced |
| R100 cases against v24 | All 777 passed |
| Delivered-source evaluation replays | Four exact matches |
| Additional evening-session scenarios | 10 passed |
| Additional adverse decisions prevented by the proposed corrections | **308** |

Both delivered-source callback logs matched their archived receipts byte for byte.

I also compiled v24 as the sole strategy source against a separately compiled simulated API under C# 7.3, with warnings treated as errors.

For the additional evening tests, I used the reconciled balance, nine historical orders, five historical executions, the December 15–16 trading-date transition, flat handoff, stopped release, empty-schedule restart and an 18:30 primary-bar entry. I exercised stop, improved target, FPX, clean refusal followed by retry, and missing-bracket cases in both fee configurations.

The expected outcomes passed.

## 2. FPX ceiling and additional findings

The independent limit at 3771–3774 remains sound.

- Each authored FPX has positive `Requested`.
- The request is recorded at 3818–3822 before managed submission.
- `pex` prevents duplication of an outstanding request.
- Null and throwing submissions consume an attempt.
- Clean refusal retains the 30-second interval.
- The second-refusal exhaustion notice at 1472–1478 remains effective.
- Retirement clears the collection at 2933.

I found no alternative live FPX submission bypassing the ceiling.

### Additional one-micro experiments

I ran a further 364 parameter variants using the simulated services and the planned evening schedule and balance.

These include both sides, synchronous and asynchronous entry reporting, alternative protective ordering, unverified and illustrative verified cash-only settings, and clean controls.

| Finding | V24 premature FPXs or retries | V24 unsafe cancellations | V24 premature retirements | With corrections |
|---|---:|---:|---:|---:|
| §3.1 Callback and audit observations | 144 | 0 | 16 | 0 |
| §3.2 Invalid event obscuring valid cached cash | 16 | 0 | 0 | 0 |
| §3.3 Independent fill evidence and averages | 56 | 24 | 24 | 0 |
| §3.4 Execution-order OCO | 16 | 0 | 8 | 0 |
| §3.5 Target execution price | 0 | 0 | 4 | 0 |
| **Total** | **232** | **24** | **52** | **0** |

The 48 clean controls retained their intended decisions. Eight additional adverse variants were already blocked by v24.

These are parameterized demonstrations of strategy decisions. They do not establish that the Simulation provider will produce the disputed sequences or execute competing orders.

## 3. Remaining one-micro defects and C# 7.3 corrections

The following corrections are cumulative.

### 3.1 HIGH — Exposure observations can still disappear during callbacks and logging

**Lines 1348–1353, 1502–1518, 1590–1619, 3828–3849, 3855–3879 and 3952.**

R100 §3.2 correctly captures contrary position properties at ordinary audit entry.

Two gaps remain.

First, an order callback logs before reaching the ordinary audit. An execution callback reads commission and logs before reaching that audit. The duplicate execution path can return without an ordinary audit at all.

Second, synchronous callbacks inside an FPX or `CancelOrder()` reach `SafeWatch()` while `watching` is true. Line 3952 schedules another pass and immediately returns. An exposure observation can disappear before that pass.

I reproduced the following.

| Observation | V24 outcome |
|---|---:|
| Flat properties restored during order logging | 16 FPXs |
| Completed cash posting restored during order logging | 16 FPXs |
| Flat properties restored during duplicate execution commission inspection | 16 FPXs |
| Completed cash posting restored during that inspection | 16 FPXs |
| Completed cached posting visible during position callback | 16 FPXs |
| Completed cached posting disappears during audit logging | 16 FPXs |
| Flat properties inside synchronous FPX refusal | 16 retries |
| Completed cached posting inside synchronous FPX refusal | 16 retries |
| Contrary position or cash at FPX return, restored during return logging | 16 retries |
| Position or debit inside synchronous entry cancellation, followed by Cancelled 0 | 16 retirements |

For example, the account can briefly show the completed stop balance of $50,543.20 during an FPX refusal callback. When the open-account views return and the first request remains recorded as Cancelled 0, v24 permits the second FPX after the refusal interval.

**Correction**

Add immediately before 3055:

```csharp
private void CaptureCallbackViews()
{
    if (!entryActive || pType != 4 || exitQty != 0) return;
    CaptureDrillViews();
    DrillCashVeto();
}
```

Insert immediately before 1350, immediately before 1618 and immediately after 3830:

```csharp
CaptureCallbackViews();
```

Replace 1509, retaining the surrounding current-instrument and active-drill conditions:

```csharp
CaptureCallbackViews();
```

Replace 3858:

```csharp
CaptureCallbackViews();
```

Retain the existing checks at 3879 and 3964–3965.

This captures the additional observations without nesting order decisions. The clean synchronous refusal still permitted one legitimate retry.

### 3.2 HIGH — An invalid event can hide a valid cached closing debit

**Lines 2694–2715 and 2727–2735.**

The R100 invalid-event veto works.

However, `DrillCashVeto()` currently checks `drillInvalidEvent` before calling `DrillCache(cached)`.

That loses independently valid evidence when the event and cached account balance disagree.

I reproduced this sequence.

1. Open one micro and observe the illustrative $0.94 entry debit.
2. Deliver an invalid USD CashValue event.
3. Make the completed stop balance of $50,543.20 available through `Account.Get`.
4. Run an audit.
5. Restore the previous valid entry balance through a subsequent event.
6. Reach the timed exit.

V24 submitted all 16 FPXs. Ordinary HOLD remained latched, which permits risk-reducing exits.

The strategy actually read the contrary cached value at step 4. It discarded that observation before evaluating its significance.

**Correction**

Move line 2713 immediately before 2707:

```csharp
DrillCache(cached);

if (!ValidCash(cached) || drillInvalidEvent)
{
    Hold("drill cash unavailable, verify exposure");
    return true;
}

return closeHint;
```

`DrillCache()` already rejects invalid values.

The subsequent valid-event recovery controls continued to pass when no contrary cached movement had occurred.

### 3.3 HIGH — Independent order averages and zero-quantity fill indications remain unchecked

**Lines 171–195, 249–272, 1252–1290, 1372–1380, 3241–3250, 3285–3324 and 3372–3425.**

The R100 average correction validates execution-attached orders and nonzero callback averages accompanying `filled == 1`.

It leaves three related gaps.

- An independent account order can have a contradictory average although the execution-attached order is correct.
- A nonzero fill average can accompany a zero cumulative fill.
- A callback can indicate `PartFilled` while reporting zero cumulative quantity. The independent object and subsequent callback can both show Working.

The last two are inconsistent reports. A one-micro reservation cannot have an economically meaningful fractional contract fill.

I would retain these indications until a genuine execution resolves them.

| Observation | V24 outcome |
|---|---:|
| Working entry with nonzero object average and zero fills | 8 cancellations |
| Working entry with nonzero callback average only | 8 cancellations |
| PartFilled entry callback reporting zero | 8 cancellations |
| Nonzero average followed by Cancelled 0 | 8 retirements |
| PartFilled indication followed by Cancelled 0 | 8 retirements |
| Independent filled entry row has different average | 16 FPXs |
| Working protective account row has nonzero average | 16 FPXs |
| Cancelled-zero FPX has nonzero average | 16 retries |
| PartFilled-zero protective callback followed by Working | 8 FPXs |
| Independent closing row has different average | 8 verified retirements |

The stop callback already vetoes some of the PartFilled-zero variants through `Triggered`.

**Correction**

Use the existing `drillAverages` dictionary. A zero value in this dictionary will represent an unresolved fill indication without a reported price.

Add before 198:

```csharp
private void DrillFill(string name, OrderState state, double avg)
{
    if (pType != 4 || !entryActive ||
        (avg == 0 && state != OrderState.PartFilled))
        return;

    name = name ?? "";
    double old;

    if (drillAverages.TryGetValue(name, out old) && old != 0)
    {
        if (avg != 0 && avg != old)
            drillPrices[""] = double.NaN;
        return;
    }

    drillAverages[name] = avg;
}
```

Replace 179:

```csharp
avg != 0 && avg != s.Price))
```

Immediately before 249:

```csharp
var missing = new HashSet<string>(drillAverages.Keys);
```

Immediately before 259, following the existing execution validation:

```csharp
missing.Remove(s.Name);
```

Replace 272:

```csharp
return missing.Count == 0;
```

Immediately before 1256:

```csharp
if (entryActive && type == 4)
    foreach (var a in new[] { handle, returned })
        if (a != null)
            DrillFill(a.Name, a.State, a.Average);
```

Replace 1372–1380:

```csharp
DrillFill(atCallback.Name, orderState, averageFillPrice);
DrillFill(atCallback.Name, atCallback.State, atCallback.Average);
```

Immediately before 3243 and immediately before 3288:

```csharp
DrillFill(a.Name, a.State, a.Average);
```

Immediately before 3373:

```csharp
if (pType == 4)
    foreach (var item in orders)
        DrillFill(item.Name, item.State, item.Average);
```

The existing reset at 1138 remains sufficient.

This correction preserves legitimate delayed execution delivery. The matching execution can resolve the preliminary indication. A nonzero average inconsistent with that execution prevents release.

The dictionary remains appropriate only for the stipulated one-micro, one-pair drill.

### 3.4 HIGH — An execution replacement can change a Market order's OCO

**Lines 171–195, 230–232, 1633–1641 and 1793–1815.**

`ExecutionStamp` retains the original OCO. Duplicate execution callbacks compare against it.

`RowMatches()` does not perform the equivalent comparison for a replacement execution's attached entry or FPX Market order.

The protective-order OCO checks added previously cover a different branch.

I retained the established execution ID, order ID, price, quantity, instrument, name, signal, action and type. I changed only the attached Market order's OCO on an independent replacement execution.

| Replacement | V24 | Corrected |
|---|---:|---:|
| Entry execution | 16 timed FPXs | 0 |
| Executed FPX with reconciled closing orders and cash | 8 verified retirements | 0 |

This finding requires contradictory order attribution. I consider it less likely than a straightforward callback-ordering problem.

**Correction**

Immediately after 173, inside the existing rejection condition:

```csharp
(a.Type == OrderType.Market &&
 (a.Oco ?? "") != (s.Oco ?? "")) ||
```

This compares the replacement with the established execution evidence and treats null and empty OCO consistently.

The existing protective OCO checks remain unchanged.

### 3.5 MEDIUM for calibration, HIGH for verified observations — A target execution can violate its own limit

**Lines 1624–1628, 2788–2793, 3530–3536 and 3628–3631.**

R100 §3.6 correctly validates the terminal protective **order price** against the original lot.

There is a separate execution-price discrepancy.

For a long entry at 20,000 with an 80-tick profit target, the target limit is 20,020. An execution reported at 20,019.75 is one tick worse than that sell limit.

I supplied matching order terms, execution average, execution price and final cash for that adverse execution. V24 accepted all four verified variants and cleared the marker.

A properly honored limit order should exclude this outcome. This is an integrity check against inconsistent execution evidence. I have no evidence of the actual Simulation provider executing such a trade.

**Correction**

Immediately before 3530, inside the settled branch:

```csharp
if (pType == 4 && remaining == 0 && lots.Count == 1 &&
    c.Name == "Profit target" && realized.Exists(f =>
        f.Close == c &&
        pSide * (f.Price - lots[0].Target) < 0))
    wait = "target executed through its limit";
```

Preserve stop slippage and legitimate target improvement.

A filled calibration already retains its recovery marker because commissions are unverified. This correction becomes mandatory for verified retirement.

### 3.6 Qualification of the combined corrections

I compiled all five corrections together under C# 7.3 with warnings treated as errors against the simulated API.

The combined corrections prevented all 308 additional disputed decisions.

There is an important inherited fixture issue. The universal target-limit check correctly rejected some older tests that report four ticks of profit on an 80-tick target.

| Experimental build | Original fixtures | Economically consistent fixtures |
|---|---:|---:|
| Ordinary | 16 failures | **6,832 groups passed** |
| Instrumented | 28 failures | **6,870 groups passed** |

I corrected the affected experimental fixture inputs in memory.

| Harness file | Lines | Adjustment |
|---|---|---|
| `Cases.cs` | 472–473 | Target execution 20020, cash 50040 |
| `Regression.cs` | 191–192 | Same |
| `R90.cs` | 98–99, 241–242 | Target execution `20000 + 20 * side`, cash 50040 |
| `Hooks.cs` | 149, 164, 188–189, 206, 223 | Consistent target execution and corresponding cash |

The tests retained their original assertions and fault injections. Both corrected callback logs matched the supplied receipts byte for byte.

I would carry those fixture corrections forward with §3.5.

All four historical evaluation replays also passed with the combined strategy corrections.

These experimental changes have not been compiled against the installed NinjaTrader assemblies.

## 4. Worst outcomes on the simulated DEMO account

The following assumes one original micro, one intended protective pair, the existing two-request ceiling and no unrelated liquidation activity.

| Defect | Worst immediate simulated consequence | Conditional larger consequence |
|---|---|---|
| **3.1 Callback and audit observations** | An entry reservation can retire while an unrecognized micro remains open. Alternatively, an FPX or retry competes with a completed protective exit. | Two reversed micros if both FPXs execute alongside one protective execution. A false retirement can also expose later reservations. |
| **3.2 Hidden cached closing debit** | A completed stop is followed by another exit, leaving a reversed micro. | Two reversed micros under the same competing-fill assumptions. |
| **3.3 Fill indications and averages** | An unsafe cancellation, an unrecognized open micro after zero-fill retirement, a competing FPX, or verified retirement against contradictory execution economics. | Two reversed micros from competing exits. Incorrect retirement can also affect subsequent observations. |
| **3.4 Market-order OCO** | The strategy accepts an incorrectly attributed execution and can submit another close or clear a disputed marker. | Two reversed micros if the attribution error permits competing executions. |
| **3.5 Target execution price** | An impossible or incorrectly attributed target fill is accepted into the verified performance record. | Incorrect measurement and subsequent accounting. The defect itself submits no additional order. |

### Reversal arithmetic

For an original long micro:

| Executed closing orders | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective execution and one FPX | −1 |
| One protective execution and both FPXs | **−2** |
| Both protective legs and both FPXs, with additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reporting, only one of the two FPXs can actually execute. Under that condition and functioning OCO, the competing-exit consequence is at most one reversed micro.

The configured 40-tick stop represents $20 gross movement on the original micro. It provides no guaranteed dollar-loss ceiling for a reversed, unprotected position.

The FPX ceiling also cannot guarantee liquidation. Exhaustion, an unresolved sibling or conflicting evidence can leave the original micro exposed pending independent intervention.

I demonstrated erroneous strategy decisions under simulated services. I did not demonstrate competing fills on the actual Simulation service.

## 5. `BacktestChain=true`

**No evaluation-engine correction is required.**

I found no v24 change reachable through the supported historical evaluation path that changes its regression.

| Changed region | Historical evaluation effect |
|---|---|
| Additional average dictionary and event flag | Initialization only |
| Reservation preparation | Live branch selected at 929 |
| Order evidence | Historical callback returns at 1343 |
| Position observations | Historical callback returns at 1500 |
| Execution validation | Historical callback returns at 1583 |
| Cash and marker handling | Live services |
| Protective supervision and FPX | `SafeWatch()` rejects chain mode at 3951 |
| Historical `ExitPosition()` | Unchanged |
| Historical execution accounting | Unchanged |

Realtime chain mode remains refused at 553–557.

### Independent evaluation replay

I replayed the local MNQ cache through the supplied driver under simulated services, covering **2,670,437 primary bars and 1,965 trading dates**.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V24 baseline | 3,853 | 2,368 | 958 | 0 |
| V24 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V24 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V24 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four runs | 3,853 each | 2,368 | 958 | 0 |

Every replay reproduced the ten session-end entry cancellations.

The complete normalized CSV SHA-256 remained:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared the four archived v24 CSVs against the installed-v3 archive.

The inherited funded Analyzer limitations remain separate, including cancelled FPX identity reuse, synchronous execution before managed-return confirmation and the strict coverage failure on 10 September 2020.

## 6. Later qualification

The following remain outside the planned single-execution, one-micro observations.

| Case | Further qualification |
|---|---|
| Multiple entry executions | Partial-fill reconciliation, cancellation of genuine remainders and weighted averages |
| Multiple protective pairs | Per-pair identity, OCO replacement and execution-average tracking |
| Partial FPX across different entry prices | Residual lot attribution |
| Collection contention | Preservation of evidence when account monitors cannot be acquired |
| Worker-lock behavior | `CommitReady()` can inspect NT order properties through `BadOlderEntry()` while holding the final worker locks at 2640–2645 |
| Provider reconnect | Replay completeness, amendments and independent recovery |
| Changing connection authorization | Revalidation of the Simulation configuration after entry |
| Competing fills | Actual Simulation acceptance, OCO enforcement and reversal recovery |

All 32 inherited overnight groups passed in both delivered-source builds.

I would preserve the inherited legitimate same-ID entry replacement behavior. An initial experimental restriction requiring terminal account refresh for every superseded Working entry handle interfered with established clean controls. I excluded that restriction from the recommended corrections.

I would also preserve the clean target-touch recovery behavior, FPX ceiling, refusal interval and exhaustion notice.

The additional observations cannot establish an atomic provider snapshot. A final interval between observing the provider and submitting an order remains unavoidable.

## 7. Installation and operational prerequisites

### 7.1 Current staging

I rechecked the adjacent installer and source near the end of the review.

| File | Finding |
|---|---|
| `../install_1215/target.env` | Still selects v23 |
| `../src/FastPass50K.cs` | Exact reviewed v23 digest |
| `FastPass50K_v3_installed.cs` | Matches the installer's expected previous-source digest |
| `../install_1215/12_reconcile.txt` | Identical to the supplied reconciliation |
| `../install_1215/01b_check_after_remove.txt` | 270 rows, zero DEMO FastPass50K rows, no enabled accounts |
| V18 rehearsal templates | Match the adjacent operational copies |
| Installer step 12 | Now positively checks both file moves and the absence of remaining active DEMO files |

**The current installer would install v23.**

For installation of unmodified v24, stage the exact reviewed file in `../src/FastPass50K.cs` and change `target.env` to:

```bash
NEW=e6b3ff64c5311a06d1434871cc68d1ec2f5807151ccc080b435421acdc45d4c9
CHECK='unexpected terminal protection price'
```

I confirmed this distinguishing text occurs in v24 and is absent from v23 and the supplied installed-v3 source.

For a subsequent corrected build, use its actual source digest and a distinguishing string unique to that build.

If installing v24 before its successor, update the previous-source guard at installer lines 20 and 53 for the intervening installed version. Preserve the original v3 archive. Do not repeat the v3 file migration against an established format-9 account.

### 7.2 Installed evaluation comparisons

The two supplied evaluation queues and the complete CSV comparison remain suitable.

The installer checks the `RESULT: IDENTICAL` messages. Its metadata retrieval at lines 124–125 does not enforce successful retrieval or applied-parameter equality.

Require fresh metadata from both runs, correct instrument and dates, successful status, every requested setting applied and empty `params_missing`. Inspect the complete JSON files because the console preview is truncated.

The historical instrument remains MNQ 12-26 for regression. The live rehearsal uses active MNQ 03-27.

## 8. Independent order control

### 8.1 Evidence decision

**Accepted for the minimum supervised Simulation calibration prerequisite in R100 §8.**

| R100 condition | Evidence | Decision |
|---|---|---|
| Owner approval | Supplied authorization for the independent rehearsal and residual-position recovery | Pass |
| Same dedicated simulated account and instrument | DEMO, Simulation, MNQ MAR27 | Pass |
| No competing strategy authority | FastPass50K row removed, VORB switched off | Pass |
| Independent submission | Buy Limit 1 at 25957.00, confirmed at 09:55:37 | Pass |
| Genuine Working order | ID `747786120089`, Working, Filled 0 | Pass |
| Independent cancellation | Orders tab Cancel cell invoked at 09:56:12 | Pass |
| Terminal cancellation | Same ID, Cancelled, Filled 0 | Pass |
| Independent execution check | Database execution count for the ID = 0 | Pass |
| Account reconciliation | Flat, zero nonterminal orders, five prior executions, $50,565.08 | Pass |
| Designated recovery authority | Operator authorized to close verified residual DEMO exposure | Pass |

I compared the pre-submission account view in `../rehearsal/1215_tabs_full_1000.txt` with the two supplied post-submission views.

The eight preceding orders, all five execution records, positions and account cash agree exactly across the three views.

| Observation | Before submission | Working | After cancellation |
|---|---:|---:|---:|
| Orders | 8 | 9 | 9 |
| Nonterminal orders | 0 | 1 | 0 |
| Positions | 0 | 0 | 0 |
| Executions | 5 | 5 | 5 |
| Cash | $50,565.08 | $50,565.08 | $50,565.08 |

The actual submission price differed appropriately from the dry-run price because the observed market had moved.

I accept the completed demonstration despite its occurring before the flat handoff rehearsal. The same-account evidence is sufficient. The flat handoff and restart exercise remains outstanding.

The demonstration establishes successful manual submission and cancellation. Actual residual-position liquidation, cancellation of managed protective orders and disconnected-provider recovery remain unproven.

The cancelled manual order can remain in history. It requires no deletion, adoption, new baseline or special recovery marker.

### 8.2 Two limitations in the manual-order helpers

These do not invalidate the successful recorded demonstration.

- `manual_order.py` lines 129–134 check Buy, MNQ and a price substring in the confirmation. The automatic predicate does not establish every field in the confirmation. The retained actual confirmation text supplies the missing evidence for this demonstration.
- `order_cancel.py` lines 89–92 attempt a click after an exception from Invoke. An exception can leave the actual dispatch outcome uncertain. For future use, inspect the order again before issuing another cancellation request.

Most importantly, `order_cancel.py` is specific to the independently submitted manual Buy Limit. It requires the corresponding type, side, price, quantity and empty strategy field at lines 79–81.

**It cannot serve as the general emergency cancellation helper for FastPass50K orders.**

## 9. Evening procedure and helpers

I found two versions of the evening procedure. The supplied [RUNBOOK_1215_evening.md](order_control_1215/RUNBOOK_1215_evening.md) is older than the adjacent operational copy in `../rehearsal`.

The newer copy already addresses several R100 findings.

| Issue | Supplied copy | Newer operational copy |
|---|---|---|
| V24 live-on log text | Incorrect v3 wording | Corrected |
| December 16 trading-date check | Missing | Added |
| Reconciliation | V3-specific helper | `demo_reconcile2.py` |
| Account inspection during exposure | Four-row preview | `tabs_full.py` |
| Continuous supervision | Approximately 30-second polling | Explicitly required |
| Manual order demonstration | Outstanding placeholder | Recorded as complete |
| Residual-position authority | Notification only | Added |

Use the newer operational copy after incorporating the following corrections.

### 9.1 Handoff request

[manual_on.ps1](order_control_1215/manual_on.ps1) correctly implements the essential exclusive-gate protocol.

- `FileShare.None` on the sibling gate.
- `CreateNew` for the switch.
- Durable flush.
- Disposal of both streams.
- Completion message only after disposal.

The weak point is identity validation at lines 6–10.

The expression `(?m)^format=9` also accepts a value beginning with 9. A unique matching filename alone cannot establish the record's account identity.

Require the exact format line and account identity derived from the verified filename:

```powershell
$acct = [IO.Path]::GetFileNameWithoutExtension($recs[0].Name)
if ($text -cnotmatch '(?m)^format=9\r?$') {
    throw 'Expected format 9'
}
if ($text -cnotmatch ('(?m)^account=' +
    [regex]::Escape($acct) + '\r?$')) {
    throw 'Record account mismatch'
}
```

For the flat rehearsal, independently establish a clean baseline before invoking the request.

Keep the ability to request manual HOLD during an actual marked trade. A recovery marker is precisely when the handoff can be needed.

### 9.2 State reader and acknowledgment

[manual_state.ps1](order_control_1215/manual_state.ps1) is useful for observation. It lists the required files, reads the heartbeat and record, and retrieves log lines.

It needs stricter acceptance criteria.

- Require exactly one record, corresponding heartbeat and log for the same verified account.
- Reject missing, unreadable or incomplete heartbeat data.
- Record the active run ID before requesting handoff.
- Compare at least two successive heartbeat samples.
- Use the UTC timestamps for request and acknowledgment correlation. Strategy log prefixes use `DateTime.Now` at 4180, so the reader's Chicago assumption depends on the host timezone.
- Avoid relying on the last twelve log lines when an acknowledgment may have scrolled out of that selection.

The required heartbeat states are:

| Stage | completed | held | manualHold | stateOk | validated | recoveryRequired |
|---|---|---|---|---|---|---|
| Clean flat startup | True | False | False | True | True | False |
| Acknowledged flat handoff | True | True | True | True | True | False |
| Clean restart | True | False | False | True | True | False |
| Completed unverified calibration | True | True | False* | True | True | True |

\* Unless an independent handoff has also been requested.

Require advancing `dispatchUtc` and `lastCompletedAuditUtc`, correlated with the current run.

The expected detection message remains:

```text
MANUAL ON UTC ... <account>.manual, run=<id>, HOLD,
no authored orders until reconciliation and restart
```

A request-creation message alone does not establish detection.

### 9.3 Release helper — correction required

[manual_release.ps1](order_control_1215/manual_release.ps1) lines 7–13 contain a fail-open condition.

```powershell
if ($hb.Count -eq 1) {
    ...
}
Remove-Item -LiteralPath $m[0].FullName
```

With zero or multiple heartbeat files, the helper skips the test and proceeds with removal. A single heartbeat could also belong to a different DEMO filename.

Additionally, a heartbeat stationary for twenty seconds can indicate a stalled dispatcher.

**Before using automatic release**, require all of the following:

1. The exact strategy row is disabled.
2. The current run's `watchdog stopped` line has been observed.
3. The matching record and heartbeat have been identified.
4. The account and record have been independently reconciled.
5. The matching instance lock can be opened exclusively.
6. The heartbeat remains stationary.
7. The verified switch is removed while holding that instance lock.

The essential additional PowerShell guard is:

```powershell
$stem = [IO.Path]::GetFileNameWithoutExtension($m[0].Name)
$heartbeat = Join-Path $d ($stem + '.txt.heartbeat')
$lockPath = Join-Path $d ($stem + '.lock')

if (-not (Test-Path -LiteralPath $heartbeat -PathType Leaf)) {
    throw 'Matching heartbeat missing'
}

$owner = [IO.FileStream]::new(
    $lockPath, [IO.FileMode]::Open,
    [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
try {
    $t0 = (Get-Item -LiteralPath $heartbeat).LastWriteTimeUtc
    Start-Sleep -Seconds 20
    $t1 = (Get-Item -LiteralPath $heartbeat).LastWriteTimeUtc
    if ($t1 -ne $t0) { throw 'Heartbeat changed' }

    Remove-Item -LiteralPath $m[0].FullName
}
finally {
    $owner.Dispose()
}
```

Retain the stopped-run and reconciliation checks before this block. Reject ambiguous DEMO file sets. Preserve `.lock` and `.manual.gate`.

I have reviewed this PowerShell statically. Its Windows sharing behavior still needs the actual flat rehearsal.

### 9.4 Row setup and enable

The supplied [row_setup.sh](order_control_1215/row_setup.sh) and both V18 templates are suitable for the planned flat and calibration configurations.

I checked both placeholder substitutions independently.

| Setting | Flat | Calibration |
|---|---|---|
| Instrument | MNQ 03-27 | MNQ 03-27 |
| `AccountStartBalance` | 50565.08 | 50565.08 |
| `BacktestChain` | False | False |
| `Funded` | False | False |
| `DrillOnly` | True | True |
| `MaxMicros` | 1 | 1 |
| `DrillTimes` | Empty | 18:30 |
| `DrillSide` | 1 | 1 |
| Stop / target / hold | 40 / 80 / 10 | 40 / 80 / 10 |
| Both fee settings | −1 | −1 |
| `CostPerMicro` | 2 | 2 |

The templates verify the pre-save configuration and the disabled top row. Both use the correct 271-row expectation.

Three improvements are warranted:

- Require successful job exit statuses at `row_setup.sh` lines 20 and 23, in addition to the existing output checks. Reject a `STOP` or timeout even if a preceding output line matched.
- Compare `DrillTimes` and `DrillAccount` exactly during readback. The generic string comparison removes punctuation.
- After the expected confirmation-modal interruption, explicitly run `fp_3_inspect.py` and verify the complete strategy scan. Require exactly the intended FastPass50K row enabled and the VORB row still off.

The earlier enable receipt shows that the modal can prevent rollback while leaving the row enabled. Treat an interrupted enable as an uncertain operation until independently inspected.

**Add a clean empty-schedule restart before removing the flat-test row.** After release, enable that same empty-schedule row again, verify a new run ID and clean heartbeat, disable it, and confirm clean shutdown. Then remove it and prepare the calibration row.

The current V18 templates hard-code both fee settings to −1. A separate verified-setting preparation and readback will be needed for ordinary observations.

### 9.5 Complete account view

[tabs_full.py](order_control_1215/tabs_full.py) is a substantial improvement over `conf_ok.py`. Its actual morning receipts establish complete enumeration of the account views inspected.

For ongoing recovery decisions, strengthen the following checks.

| Lines | Issue | Required behavior |
|---|---|---|
| 39–42 | Header count and mandatory columns are unchecked | Verify column count and required account, quantity, state and ID headers |
| 45–58 | Rows are accumulated across scrolling snapshots | Reject changed row counts, duplicate or unstable identities and incomplete scans |
| 60–61 | Unrecognized account columns can exclude every row | Require positive exact account identification |
| 72 | An incomplete read only prints a warning | Return failure |
| 82 | Blank position quantity is treated as zero | Treat an unreadable position as unresolved |
| 83–86 | Complete read can coexist with missing account cash | Require exactly one Simulation account row and valid cash |

Use unfiltered account-wide views across instruments. After any order transition, repeat the complete inspection until the relevant order IDs, executions and signed exposure agree.

The full scan remains a sequence of observations and can span new fills. Continuous supervision and immediate access to the platform remain necessary.

### 9.6 New reconciliation helper

I found `../rehearsal/demo_reconcile2.py` and its 09:58 receipt.

The helper correctly preserves the five baseline executions, excludes the nine prior orders, calculates signed gross from subsequent executions and reads `start=` from the record.

Its current completion predicate at lines 111–113 is too permissive for an acceptance decision.

In particular:

```python
(start is None or abs(start - BASE_CASH) < 0.005)
```

permits a missing or unreadable baseline.

The predicate also does not require all nine historical orders, an exact current format-9 record, expected new execution counts, unchanged flat-test cash, agreement of tab and database execution identities, or terminal disposition of every new database order.

Use it as an evidence collector until those checks are added.

For the flat test, require:

- Exactly one matching format-9 record with all 17 keys.
- `start=50565.08`, relative floor −2000 and empty status.
- Zero confirmed profit, model profit and daily P&L.
- `recoveryRequired=0` and empty pending fields.
- All balance dates reconciled to **2026-12-16** after the evening reopen.
- Five baseline executions, nine baseline orders and no new executions or orders.
- Cash $50,565.08, no positions, no nonterminal orders.

For the calibration, require one identified new entry execution and one identified closing execution under the planned assumptions, independently verified protective dispositions, and signed arithmetic from those new executions.

The 09:58 `NOT RECONCILED` result is expected because the old v3 record still has `start=50000`.

### 9.7 Emergency recovery instructions

The newer runbook's residual-position authorization is useful. Its direction to cancel any remaining working order using `order_cancel.py` is unsuitable for a strategy-generated order.

I also reviewed the adjacent `pos_close.py` and its flat dry-run receipt.

The dry run establishes that Basic Entry can select the expected account and contract and display Flat. The actual Close operation remains untested.

The implementation at lines 75–103 should reject an unreadable or unrecognized position display, revalidate the precise instrument and signed exposure immediately before acting, require an unambiguous confirmation, and treat an unresolved post-action position as failure. A blank display cannot certify flatness.

The evening runbook should explicitly incorporate the recovery sequence in [RECOVERY.md](RECOVERY.md) §§2–6.

1. Establish exclusive recovery authority through the acknowledged gate or definitive shutdown.
2. Inspect every entry, protective order, FPX and platform liquidation request.
3. Resolve outstanding requests and recheck execution quantities after every transition.
4. Use the authorized independent route for verified residual exposure.
5. Confirm flatness and the absence of surviving orders independently.
6. Preserve the recovery marker and evidence until stopped reconciliation is complete.

A pending cancellation or an unacknowledged FPX can still affect exposure. Avoid competing liquidation instructions.

The operator's authorization satisfies the residual-position authority condition. An actual emergency position close is unnecessary as a prerequisite to this simulated calibration.

## 10. Installation decisions for Tuesday 15 December, 16:00 CT

| Activity | Unmodified v24 | Exactly what must happen first |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the v24 digest and distinguishing string. Verify installed compilation, loaded-build identity and fresh applied-settings evidence. Run both installed comparisons. |
| **Flat-account tests** | **YES, conditional** | Confirm preservation of v3 files, establish the clean $50,565.08 format-9 baseline, use empty DrillTimes, verify complete account views and correct the release procedure before removing the manual switch. Demonstrate shutdown and clean empty-schedule restart. |
| **First supervised one-micro calibration** | **NO** | Correct §§3.1–3.4. Hash and compile the corrected build, repeat callback qualification and installed evaluation comparisons, complete the flat exercise, and incorporate the operational safeguards in §9. Independent manual-order evidence is already accepted. |
| **Ordinary supervised one-micro observations** | **NO** | Complete all preceding requirements and §3.5. Successfully calibrate, reconcile while stopped, establish the actual posting model and verify the corresponding fee settings on the new row. |

I recommend incorporating all five strategy corrections into the same next build.

### Calibration economics

Keep both fee settings at −1 for the first calibration. Retain `CostPerMicro=2`.

At the observed nine-micro charge rate, illustrative one-micro outcomes would be:

| Event | Gross | Illustrative settled cash |
|---|---:|---:|
| Entry-side debit only | — | $50,564.14 |
| 40-tick stop without slippage | −$20.00 | $50,543.20 |
| 80-tick target without improvement | +$40.00 | $50,603.20 |
| Timed exit at entry price | $0.00 | $50,563.20 |

These are comparison values. Measure the actual entry posting and settled round-turn charge independently.

The expected successful filled calibration remains flat exposure, reconciled closing orders, `commission unverified` HOLD and a retained recovery marker.

Before subsequent observations, independently establish whether `VerifiedRoundTurn=1.88` and `CashOnlyEntryPerMicro=0.94` accurately describe the one-micro cash behavior. Preserve the original baseline and install reconciled state only while stopped.

This review covers explicitly scheduled `DrillOnly` Simulation observations. Ordinary strategy-generated signals outside that mode do not receive all the `pType == 4` safeguards reviewed here.

## 11. Required fixes and conclusion

**R100 is fully implemented. The FPX ceiling remains effective, the evaluation regression is intact, and the independent manual-order demonstration is accepted.**

Before calibration:

1. Capture position and cached cash evidence during order and execution callbacks, synchronous cancellation and FPX processing.
2. Preserve valid cached cash movements even while the latest cash event is invalid.
3. Validate independent order averages and unresolved zero-quantity fill indications.
4. Validate Market execution-order OCO consistency.
5. Complete the operational handoff, release, account-inspection and recovery corrections in §9.

Before ordinary verified observations, additionally validate target executions against their original limit and correct the affected historical test fixtures.

The combined experimental corrections prevented all 308 additional disputed decisions, restored both complete callback logs with economically consistent fixtures and reproduced all four evaluation comparisons.

**The 16:00 installation can proceed for regression and flat-account qualification. Keep the calibration row disabled until the applicable fixes and operational prerequisites are complete.**

RESULT: READY FOR DRILLS AFTER FIXES