# R103 — FastPass50K v26 twenty-third live-mode review

**Approve v26 for installation qualification and the evaluation regressions. Approve flat-account testing once the operational acceptance checks are corrected. Withhold the first calibration trade and ordinary verified observations.**

All six R102 strategy corrections were applied correctly. The FPX ceiling remains effective, and the historical evaluation regression is intact.

I found further one-micro evidence-handling defects and two particularly important operational problems.

- The new state checker rejects genuine v26 startup evidence and cannot acknowledge a manual handoff during a marked trade.
- The CAL reconciliation rejects a correctly named v26 timed exit while accepting several contradictory trade histories.

I worked read-only, offline and without other agents. Compilation, additional callback experiments, simulated file operations and fresh historical replays used anonymous memory. No workspace, installation or account changes were made.

All strategy line numbers below refer to [FastPass50K_v26.cs](FastPass50K_v26.cs).

## 1. Verification of the delivered corrections

### 1.1 Source identity

| Evidence | Independent result |
|---|---|
| V26 source SHA-256 | `2fa6c1482e6296de687ecd2b6f39de02f39569eb4e40bba607764c88d29cd152` |
| `compile_SHA256SUMS` | **Exact match** |
| V25 source | Matches the R102 reviewed digest |
| Supplied diff | Byte-for-byte match |
| NT 8.1.9.1 compiler receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| Harness archive integrity | Passed |
| NinjaScript properties | All 29 unchanged |
| Durable state | Format 9 unchanged |

The `1B10BD7E…` hash in [compile_receipt.txt](compile_receipt.txt) identifies the installed DLL. The separate compiler-input checksum matches the delivered v26 source.

The new compiler receipt supersedes the outstanding v26 compilation qualification in `CHANGES.md` and `ANALYZER.md`. Installed compilation and verification of the subsequently loaded build remain necessary.

### 1.2 Applied corrections

I reconstructed v26 from v25, all 11 C# fences in R102 §3 and its five inline replacements. Every byte after the six header lines matches.

| R102 correction | Disposition | V26 lines |
|---|---|---|
| §3.1 Entry and cancellation return observations | **Applied correctly** | 1298–1302, 2042–2043, 3112–3125 |
| §3.2 Position callbacks and throwing FPX submissions | **Applied correctly** | 1564, 3947–3951 |
| §3.3 Market-order OCO consistency | **Applied correctly** | 201–225, 1190, 1315, 1435, 3322, 3368, 3456 |
| §3.4 Impossible execution-attached cumulative fills | **Applied correctly** | 178 |
| §3.5 On-tick executions and exact protective prices | **Applied correctly** | 302–303, 3721–3723 |
| §3.6 Cash observation after the final clock query | **Applied correctly** | 3898–3903 |

The inherited harness inputs match v25, apart from the intended R102 selection and invocation changes in `Cases.cs`.

I found no unauthorized strategy change.

### 1.3 Independent qualification

| Test | Result |
|---|---:|
| Delivered-source ordinary suite | **7,546 groups, 57,896 checks, zero failures** |
| Delivered-source instrumented suite | **7,584 groups, 58,063 checks, zero failures** |
| Bracket permutations | 360 per build |
| R102 disputed decisions reproduced on untouched v25 | 284 |
| R102 groups passing on v26 | 340 |
| Fresh historical evaluation replays | Four exact matches |
| Experimental corrected ordinary suite | 7,546 groups passed |
| Experimental corrected instrumented suite | 7,584 groups passed |
| Experimental corrected evaluation replays | Four exact matches |

Both delivered-source callback logs matched the archived logs byte for byte. Both experimental corrected logs also matched them.

I independently compiled the delivered source and the combined corrections below under C# 7.3 with warnings treated as errors, with each strategy compiled as the sole strategy source against separately compiled simulated services.

The callback experiments simulated file operations, including exclusive access and state replacement. They cannot establish actual Windows sharing behavior.

## 2. FPX ceiling and additional experiments

The independent ceiling at **3864–3867** remains sound.

- Each authored FPX consumes a request before submission at 3913–3924.
- An unsettled request prevents another request.
- Null and throwing submissions consume an attempt.
- The 30-second refusal interval remains effective.
- The exhaustion notice remains at 1527–1533.
- Retirement clears the collection at 2990.

I found no alternative live FPX submission bypass.

### Additional one-micro experiments

I used the evening schedule, $50,565.08 baseline, both directions, both fee configurations where applicable, synchronous and asynchronous entry reporting, and alternative protective ordering.

The following table counts the disputed decisions in a selected set of additional experiments.

| Finding | Disputed v26 decisions | With combined corrections |
|---|---:|---:|
| §3.1 Known account order loses attribution | 32 cancellations, 16 first FPXs, 16 retries, 16 retirements | 0 |
| §3.2 Entry regression at an observation boundary | 16 first FPXs, 32 retirements | 0 |
| §3.3 Active protective terms during a position callback | 64 first FPXs | 0 |
| §3.4 Independent position argument | 16 first FPXs, 16 retirements | 0 |
| §3.5 Changed execution attachment without an account row | 16 first FPXs | 0 |
| §3.6 Final position and fee observations | 56 verified retirements | 0 |
| **Total** | **296** | **0** |

These are injected observation sequences. Several require inconsistent, delayed or temporarily malformed provider evidence. I have no evidence that the installed Simulation service will produce every such sequence.

The tests establish the strategy's decisions when those observations occur. They do not establish the frequency of those observations or actual acceptance of competing exits.

## 3. Remaining one-micro defects and C# 7.3 corrections

The following corrections are cumulative.

### 3.1 HIGH — A known account order can disappear from supervision when its attribution changes

**Lines 3357–3360 and 3447–3450.**

`FreezeCloseFills()` selects account orders using the entry name or `FromEntrySignal`.

`ClosingReady()` additionally recognizes established closing orders, but `Matches()` requires the name to agree before checking the proven reference or ID.

Consequently, a terminal account row with an already established order ID can escape both inspections if its name and signal are missing.

I reproduced all of the following.

| Account observation | V26 outcome |
|---|---|
| Working managed entry, same-ID account row Filled 1 with blank name | Cancellation requested |
| Cancelled-zero entry, same-ID account row Filled 1 with blank name | Reservation retired |
| Cancelled-zero FPX, same-ID account row Filled 1 with blank name and signal | Second FPX submitted |
| Protective fill visible with missing signal only during a position callback | First FPX submitted |

The FPX case requires no second entry execution, additional protective pair or collection contention.

The account row in that experiment remained present through the retry.

**Correction**

Add before line 3333:

```csharp
private bool DrillId(string id)
{
    return pType == 4 && !string.IsNullOrWhiteSpace(id) &&
        (entryIds.Contains(id) ||
         closes.Exists(c => c.Ids.Contains(id)));
}
```

At line 3359 extend the account selection:

```csharp
if (o != null && (o.Name == entryName ||
    o.FromEntrySignal == entryName || DrillId(o.OrderId)))
    list.Add(new OrderObservation(o));
```

Immediately after line 3368 retain an attribution contradiction on a known account ID:

```csharp
if (i >= accountStart && DrillId(a.Id) &&
    (entryIds.Contains(a.Id) ? a.Name != entryName :
     !closes.Exists(c =>
         c.Ids.Contains(a.Id) && c.Name == a.Name &&
         (a.Signal == entryName ||
          (!c.Bracket && c.Requested == 0)))))
    drillPrices[""] = double.NaN;
```

At line 3448 include the known-ID test:

```csharp
if (!Terminal(o.OrderState) ||
    o.FromEntrySignal == entryName ||
    o.Name == entryName || DrillId(o.OrderId) ||
    closes.Exists(c => Matches(c, o) ||
        (!c.Bracket && c.Name == o.Name &&
         c.Name != "Exit on session close")))
    orders.Add(new OrderObservation(o));
```

This uses IDs already established by the strategy. It does not grant ownership to an unidentified account order.

### 3.2 HIGH — Cancellation return can still lose a regressed entry state or identity

**Lines 2042–2045 and 3320–3331.**

R102 §3.1 correctly added `CaptureBoundary()` at cancellation return.

There is a remaining gap inside `FreezeEntry()`.

A synchronous cancellation callback establishes Cancelled 0. Before `CancelOrder()` returns, the current managed order becomes Working again, or changes from Market to Limit.

Neither observation necessarily creates an unresolved entry record. The current handle is specifically excluded from the `BadDrillEntry()` test inside `FreezeEntry()`.

I restored the handle during the subsequent cancellation log. V26 retired all 32 disputed reservations.

I also supplied an independent account entry that regressed to Working during a position callback and disappeared before the next audit. V26 permitted 16 timed exits.

In a further long-side experiment I delivered one genuine entry execution after each of three disputed zero-fill retirements.

| Evidence before delayed execution | V26 after execution | Corrected |
|---|---|---|
| Same-ID account fill with missing name | Long 1, ownership lost, marker absent | Marker retained |
| Working entry at cancellation return | Long 1, ownership lost, marker absent | Marker retained |
| Independent position argument showing Long 1 | Long 1, ownership lost, marker absent | Marker retained |

The clean Cancelled-zero control retired normally on both versions.

**Correction**

Replace the signature and veto calculation at 3320–3325:

```csharp
private void FreezeEntry(
    OrderObservation a, bool accountRow = false)
{
    DrillOrder(a);

    bool veto = VetoCancel(a.State) ||
        ((!object.ReferenceEquals(a.Order, entryOrder) ||
          entryTerminalState.HasValue) && BadDrillEntry(a)) ||
        (entryTerminalState.HasValue && !Terminal(a.State) &&
         (object.ReferenceEquals(a.Order, entryOrder) ||
          accountRow));
```

Keep the existing remainder of the function.

At line 3371 use:

```csharp
FreezeEntry(a, true);
```

Keep the existing call at 3340 unchanged.

The distinction preserves legitimate superseded handles. It also preserves the existing explicit loss-of-ownership handling for a malformed current Working entry before cancellation.

### 3.3 HIGH — Active protective terms can change during a callback without leaving evidence

**Lines 3365–3405.**

R102 §3.2 correctly calls `CaptureBoundary()` in the position callback.

`FreezeCloseFills()` retains protective cancellations, terminal dispositions, fill indications and certain stale references. An independent Working protective account row can nevertheless have inconsistent active terms during that callback without leaving a retained observation.

I started with one established protective pair and separately changed the independent account row during the position callback.

| Temporary account observation | V26 timed FPX |
|---|---:|
| Quantity 2 instead of the established 1 | 16/16 |
| Market instead of the protective order type | 16/16 |
| Different nonempty OCO | 16/16 |
| Unproven independent order ID | 16/16 |

The actual managed pair remained one stop and one target. The disputed quantity was a contradictory account report.

I restored the account row before the next audit.

**Correction**

Immediately before line 3375, after the entry branch:

```csharp
if (i >= accountStart && closes.Exists(c =>
    c.Bracket && c.Name == a.Name &&
    c.DrillTerms != null && !c.Settled &&
    (DrillLegConflict(c, a) ||
     (!string.IsNullOrEmpty(c.Oco) &&
      !string.IsNullOrEmpty(a.Oco) &&
      a.Oco != c.Oco) ||
     (c.Ids.Count != 0 &&
      !Proven(c, a.Order, a.Id)))))
    ObserveUnbound(a, true);
```

Preserve `Proven()` here. A simple ID-membership test incorrectly blocks the inherited R97 legitimate alias cases.

Likewise, retain the nonempty-OCO condition. The inherited R96 delayed active-OCO recovery must continue to work.

This correction can withhold an otherwise useful FPX until the protective identity is resolved. That increases the importance of independent supervision.

### 3.4 HIGH consequence, provider-dependent — The independent position object is ignored

**Lines 1557–1569.**

`OnPositionUpdate()` examines the callback's signed quantity and the three position properties sampled through `CaptureBoundary()`.

It uses the supplied `position` object only to check its instrument.

I independently supplied the following combinations using a separate current-instrument position object.

1. The callback quantity and ordinary properties remain Long 1, but the supplied position object shows Flat.
2. The callback quantity and ordinary properties show Flat, but the supplied position object shows Long 1 before Cancelled 0.

V26 permitted 16 timed FPXs in the first group and 16 zero-fill retirements in the second.

The existing tests where the callback object is the strategy property remain protected. The additional defect requires the supplied object to carry independent evidence.

**Correction**

Use the combined position-callback replacement in §3.6.

It samples the supplied object's signed position and preserves the existing initial-lag behavior when an open property has not yet been established.

### 3.5 HIGH consequence, lower-confidence occurrence — A changed execution attachment can be forgotten

**Lines 246–323, particularly 310–313.**

The R102 impossible-fill check in `RowMatches()` works correctly.

A remaining distinction concerns a retained execution whose current `Execution.Order` is replaced while the execution itself is absent from `Account.Executions`.

I exercised this sequence.

1. Establish one valid entry execution.
2. Remove its independent account execution row.
3. Replace its attached order with a same-ID copy reporting cumulative Filled 2 against Quantity 1.
4. Run an audit.
5. Restore the original attachment.
6. Reach the timed exit.

The disputed audit fails `RowMatches()`. The failure at 313 is temporary. No impossible-count observation is necessarily retained.

All 16 variants submitted FPX after restoration.

**Correction**

Immediately before line 297:

```csharp
foreach (var id in drillRows.Keys)
    if (seenExecutions.TryGetValue(id, out var stamp) &&
        stamp.Execution.Order != null &&
        !object.ReferenceEquals(
            stamp.Order, stamp.Execution.Order))
        DrillOrder(
            new OrderObservation(stamp.Execution.Order));
```

This reuses the existing sticky average, cumulative-fill and Market-OCO checks before enumerating `drillPrices`.

Keep the existing `RowMatches()` inspections.

### 3.6 HIGH for verified observations — Final position callbacks omit order evidence and fee amendments

**Lines 1557–1569, 2892–2923 and 3127–3132.**

Once `exitQty` is nonzero, the position callback bypasses `CaptureBoundary()` altogether.

That is too early to stop freezing order and execution evidence. A closing execution can have been applied while the recovery marker still awaits final cash and order confirmation.

I exercised a filled timed exit, both protective cancellations, flat exposure and subsequently matching verified cash.

During the intervening position callback I separately supplied the following evidence.

- A nonzero average on a cancelled sibling.
- A changed entry OCO.
- An impossible protective cumulative fill.
- A changed attachment on the retained entry execution.
- A commission amendment on the original execution.
- A commission amendment on its replacement account copy.

I also supplied an amended replacement commission during an earlier open-position callback and restored it before settlement.

These seven groups permitted 56 verified retirements.

The clean verified controls continued to retire with the correction.

The fee case matters particularly for `CashOnlyEntryPerMicro`. That configuration requires execution commissions to remain zero.

**Combined correction for §§3.4 and 3.6**

Replace lines 1557–1569:

```csharp
if (State == State.Realtime && entryActive && pType == 4 &&
    position != null && position.Instrument == Instrument)
{
    int q = SignedQuantity(marketPosition, quantity);
    int current = SignedQuantity(
        position.MarketPosition, position.Quantity);

    CaptureBoundary();

    if (exitQty == 0)
    {
        if (q != 0 || current != 0)
            drillPositionSeen = true;

        if ((q != pSide ||
             (current != pSide &&
              (current != 0 || openViews != 0))) &&
            (drillPositionSeen ||
             filledQty > 0 || entryReported > 0))
            closeHint = true;
    }

    if (CashOnly)
    {
        try { CheckCommissions(true); }
        catch (Exception)
        {
            CommissionChanged("position update");
        }
    }
}
```

Retain the reconnect and `submittingEntry` handling immediately afterward.

`CaptureBoundary()` already separates order inspection from the exposure and cash observations that cease after the closing fill.

The additional commission check uses the existing immediate collection inspection and fee-conflict mechanism. For production diagnostics, a distinct fee-read failure message would be preferable to the conservative catch shown above.

### 3.7 Qualification of the combined corrections

The combined experimental source passed both complete callback suites, reproduced their archived logs and passed the four historical evaluation comparisons.

The new disputed decisions were withheld. Clean cancellation, ordinary protected timed exits, legitimate delayed aliases, clean refusal retries and ordinary verified settlement remained functional.

These corrections have **not** been compiled against the installed NinjaTrader assemblies.

## 4. Worst simulated DEMO outcomes

The following assumes one original micro, one intended protective pair, functioning OCO unless otherwise stated, and no unrelated liquidation.

| Defect | Worst immediate simulated consequence | Conditional larger consequence |
|---|---|---|
| §3.1 Lost account attribution | A zero-fill reservation clears despite an actual entry, or an FPX competes with a completed exit. | Two reversed micros if both FPXs execute alongside a protective fill. A cleared reservation can also compromise future entry authorization. |
| §3.2 Regressed entry | One unrecognized open micro with the durable marker cleared. This occurred in the delayed-execution experiment. | A subsequent reservation could add exposure if the original position remains invisible. |
| §3.3 Protective terms | An FPX competes with a disputed protective order. Alternatively, actual protection may differ from the apparent coverage. | Two reversed micros under competing fills. An unresolved original position can also remain exposed. |
| §3.4 Independent position | An already completed close is followed by FPX, or a genuine entry remains unrecognized after retirement. | One or two reversed micros, or additional exposure across reservations. |
| §3.5 Execution attachment | FPX proceeds against contradictory entry execution evidence. | Incorrect exposure attribution and potentially two reversed micros under the competing-fill assumptions. |
| §3.6 Final evidence and fees | A verified marker clears despite contradictory settlement or commission history. | Incorrect confirmed profit, fee qualification and future sizing. The defect alone creates no additional closing request. |

### Reversal arithmetic

For an original long micro:

| Executed closing orders | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective execution and one FPX | −1 |
| One protective execution and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reporting and functioning OCO, at most one FPX actually executes. The maximum competing-exit consequence under those assumptions is one reversed micro.

The configured 40-tick stop represents $20 gross movement on the original MNQ micro. It provides no loss ceiling for an unprotected reversal.

The FPX ceiling also cannot ensure liquidation or bound exposure across independently authorized reservations.

## 5. `BacktestChain=true`

**No evaluation-engine correction is required.**

I found no v26 change reachable through the supported historical evaluation path that changes its result.

| Region | Historical evaluation effect |
|---|---|
| New drill OCO dictionary | Allocation only |
| Execution and order evidence | Live drill branches only |
| Entry submission | Historical branch bypasses `SubmitLive()` at 980 |
| Order callback | Returns at 1404 |
| Position callback | Returns at 1555 |
| Execution callback | Returns at 1638 |
| Exact protective prices and cash | Live supervision only |
| `SafeWatch()` | Rejects chain mode at 4051 |
| Historical signals, exits, accounting and CSV | Unchanged |

Realtime chain mode remains refused at 604–608.

### Independent evaluation replay

I replayed 2,670,437 primary bars across 1,965 trading dates for each configuration, using the local MNQ cache and the supplied historical driver.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V26 baseline | 3,853 | 2,368 | 958 | 0 |
| V26 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V26 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V26 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four | 3,853 each | 2,368 | 958 | 0 |

Every replay reproduced ten session-end entry cancellations.

The common normalized CSV SHA-256 remains:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

All four delivered CSVs also match the installed-v3 archive after line-ending normalization.

The inherited funded coverage and settlement limitations documented in [ANALYZER.md](ANALYZER.md) remain separate. They do not change this evaluation finding.

## 6. Later qualification

Keep the following outside tonight's one-micro approval.

| Case | Further qualification |
|---|---|
| Multiple entry executions | Partial fills, remainder cancellation and weighted averages |
| Multiple protective pairs | Per-pair identity, attribution and OCO histories |
| Partial FPX across different lots | Residual lot attribution |
| Account collection contention | Preservation of transient observations when collection monitors are unavailable |
| Worker-lock contention | Remove property inspection through `BadOlderEntry()` during final worker-lock checks |
| Reconnection | Replay completeness, amendments and independent recovery |
| Changing Simulation authorization | Revalidate connection authorization after entry |
| Actual competing fills | Provider acceptance, managed OCO behavior and independent reversal recovery |

Preserve the legitimate delayed-execution controls, corrected identity recovery and two-request FPX ceiling.

I found no reason to repeat the independent manual Buy Limit demonstration accepted in R101 §8.

## 7. Installation and evening tools

I compared the supplied tools with the adjacent operational copies. The corresponding files agree. The populated `pos_close_close.py` contains the reviewed implementation with `MODE="CLOSE"`.

All supplied Python files parse successfully. The shell scripts pass Bash syntax checking.

### 7.1–7.11 Disposition

| R102 item | Disposition | Finding |
|---|---|---|
| §7.1 Installation staging | **Not corrected for v26** | Both the operational source and `target.env` still select v25 |
| §7.2 Earlier operational corrections | **Partly corrected** | Manual request and row templates are sound. Remaining acceptance gaps are detailed below |
| §7.3 Installer path collision | **Corrected** | Paper configuration isolated in a subshell. Build snapshot return code enforced |
| §7.4 Analyzer metadata and freshness | **Partly corrected** | Main checks implemented. Contradictory actual settings can still pass |
| §7.5 State acceptance | **Partly corrected — BLOCKER** | Genuine startup fails. Marked handoff fails. Wrong-run shutdown can pass |
| §7.6 Manual request and release | **Corrected** | Same-stem file checks, retained gate, exclusive lock and 20-second heartbeat check |
| §7.7 Job results and other rows | **Partly corrected** | Last-line checks improved. Pipeline failures and inspection-only exit status remain incomplete |
| §7.8 Complete account reader | **Partly corrected** | Material fields reread, but important blank and unstable fields still pass |
| §7.9 FLAT reconciliation | **Substantially corrected** | Account, record, baseline, uniqueness and terminal checks implemented. Material cross-comparison remains incomplete |
| §7.9 CAL reconciliation | **Partly corrected — BLOCKER** | Incorrect live FPX naming and incomplete order/execution attribution |
| §7.10 Cancellation | **Partly corrected** | Improved pre-click checks. Contradictory final fills can still pass |
| §7.10 Residual Close | **Partly corrected — HIGH** | Improved preflight. Confirmation and flat-result gaps remain |
| §7.11 Runbook v3 | **Partly corrected** | Good overall sequence. Startup, expected confirmation interruption and marked emergency handoff need correction |

### 7.1 Installation staging

The operational files currently select:

```text
32ad3e5093f9a09a31abd77f2d63c3562eb8ae64a0240e43ba0e29f130a0ce96
```

That is v25.

For installation of unmodified v26, stage its exact source and use:

```bash
NEW=2fa6c1482e6296de687ecd2b6f39de02f39569eb4e40bba607764c88d29cd152
CHECK='drill observation failed: '
```

I verified that the distinguishing text is present in v26 and absent from v25.

For the corrected successor, use its own digest and distinguishing compiled text.

The v3 archive matches the installer's `OLD` hash. The earlier removal receipt confirms 270 rows, zero DEMO FastPass50K rows and no enabled accounts.

If installing an intermediate version first, amend the previous-source guard at installer lines 23 and 56 for the subsequent upgrade. Preserve the original v3 archive and avoid repeating step 12 against an established format-9 account.

### 7.3 Installer — previous BLOCKER cleared

[install_1215.sh](evening_tools/install_1215.sh), lines 91–100 and 112–117.

The subshell at 93 correctly isolates the paper configuration from the installer's `B`, `T`, `R`, `U` and functions.

The actual paper configuration selects the March 2027 ES chart.

The build snapshot at 113–114 now requires successful completion.

Two remaining acceptance improvements matter tonight.

- Compare the captured snapshot's `Strategies/FastPass50K.cs` digest with `NEW` and its DLL digest with the step-5 DLL digest.
- Obtain independent evidence that the running NinjaTrader instance loaded the intended build.

The disk text and hash checks alone cannot establish the second point.

For the successor build, an explicit version-identifying startup log line would simplify this qualification considerably.

### 7.4 Analyzer metadata — HIGH

[check_meta.py](evening_tools/check_meta.py), lines 16–46.

The R102 timestamp parsing, bar period, bar type, trading hours, fill resolution, base-setting, strategy-class, tick-replay, Last and Backtest checks are present.

The checker also passed the genuine adjacent installed-v3 metadata and queue.

I repeated the negative tests using synthetic metadata.

| Supplied discrepancy | Result |
|---|---|
| Incorrect applied bar value | Rejected |
| Incorrect applied slippage | Rejected |
| Malformed start timestamp | Rejected |
| Incorrect applied DrillOnly | Rejected |
| Explicit Calculate other than OnBarClose | Rejected |
| Contradictory `settings_actual` containing five-minute bars, slippage 44 and DrillOnly false | **META: OK** |
| Unrecorded Calculate | **META: OK** |
| Future start and finish timestamps | **META: OK** |

The `Calculate` qualification needs care. Both adjacent v3 metadata files omit that editor, so requiring its presence unconditionally would break the existing runner.

**Smallest fix**

- Compare the relevant `settings_actual` fields against the queued and applied values whenever present.
- Require an independent OnBarClose readback if the runner omits Calculate.
- Verify the intended `CashOnlyEntryPerMicro` value. The current installation queues omit that property.
- Reject materially future timestamps.
- Use a date plus high-resolution timestamp or UUID for the attempt suffix. The current `HHMMSS` suffix at installer line 123 is an improvement but is reusable.

Retain the two complete 14-field comparisons.

### 7.5 State acceptance — BLOCKER

[state_eval.py](evening_tools/state_eval.py), lines 7–12 and 49–93.

The duplicate-key checks, 17-key shape, FundedVersion, both heartbeat flags and most run-correlation checks are implemented.

I exercised the actual checker against state, heartbeat and log evidence emitted by the simulated v26 strategy.

| Experiment | Actual result |
|---|---|
| Genuine empty-schedule startup | **FAIL** |
| Genuine 18:30 calibration startup | **FAIL** |
| Genuine acknowledged manual HOLD during a marked trade | **FAIL** |
| Normal unverified calibration completion | PASS |
| Matching stopped run | PASS |
| Different run ID substituted in shutdown line | **PASS** |
| Marked record with recoveryRequired falsely cleared in both handoff heartbeats | **PASS** |

#### A. Startup evidence is searched in the wrong interval

The actual strategy emits the following sequence.

| V26 line | Message |
|---|---|
| 2432 | `Simulation drills enabled` when scheduled |
| 2438 | Settings |
| 2442 | `startup ... run=...` |
| 2460 | `live on ...` |
| 2467 | `watchdog started ... run=...` |

The checker identifies `watchdog started` and then uses:

```python
mine = logs[start_idx:]
```

Both the live-on message and drill authorization precede that index.

Consequently A4, A11 and B3 cannot pass normally.

**Smallest fix:** identify the matching `startup` line and matching subsequent watchdog start. Include the current startup's preceding settings and optional drill message, bounded by the prior run's termination or the beginning of the log.

Require the exact current startup account, contract, connected order and price services, flat status, stateOk and recovery flag.

A more durable solution is to include the run ID on the strategy's drill and live-on lines.

Always read from before the current startup. The default last-40-lines selection in [state_read.ps1](evening_tools/state_read.ps1) can lose the necessary startup evidence during calibration.

#### B. Emergency acknowledgment rejects the required marked state

The hard-coded `handoff_ack` expects `recoveryRequired=False`.

That is correct for A7. During C1, after a calibration entry, the correct value is normally True.

Add a marked handoff option, for example:

```python
if a.stage == "handoff_ack" and a.marked:
    want["recoveryRequired"] = "True"
    ok("marked recovery record",
       rec.get("status") == "RECOVERY" and
       rec.get("recoveryRequired") == "1" and
       rec.get("pendingDate") == a.day and
       bool(rec.get("pendingSignal")))
```

Define `--marked` as a Boolean argument. Require the corresponding clean-record checks for the unmarked A7 handoff.

Continue requiring the switch and matching acknowledgment in both cases.

#### C. Shutdown correlation is incomplete

Line 68 accepts any `watchdog stopped` substring following the selected startup.

Use the exact run suffix:

```python
stopped = any(
    "watchdog stopped," in line and
    line.rstrip().endswith("run=" + run)
    for line in mine
)
```

Reject an intervening startup belonging to another run.

Also require `--prev-run` for `clean_restart`, check both heartbeat samples' dispatch/completion chronology and freshness, and require `pendingDate == a.day` for `cal_done`.

Capture a second box-clock UTC timestamp after the seven-second sampling interval. The first timestamp alone cannot bound both samples precisely.

### 7.6 Manual request and release — corrected

[manual_on.ps1](evening_tools/manual_on.ps1) retains the correct gate, exact format/account check, `CreateNew` request and durable flush.

[manual_release.ps1](evening_tools/manual_release.ps1), lines 7–31, now checks:

- Exactly one switch and record with matching stems.
- Exactly one matching heartbeat, lock and log.
- Existence of the retained gate.
- Exclusive access to the existing instance lock.
- Stationary heartbeat for 20 seconds.
- Removal of only the manual switch under that lock.

The required R102 correction is implemented.

Keep the A8–A9 stopped-run and reconciliation requirements before release. Actual Windows sharing behavior still requires the flat rehearsal.

### 7.7 Job acceptance and strategy rows

I independently evaluated both row templates with the intended substitutions.

| Setting | Flat | Calibration |
|---|---|---|
| Configuration entries | 46 | 46 |
| Instrument | MNQ 03-27 | MNQ 03-27 |
| AccountStartBalance | 50565.08 | 50565.08 |
| BacktestChain | False | False |
| Funded | False | False |
| DrillOnly | True | True |
| MaxMicros | 1 | 1 |
| DrillTimes | Empty | 18:30 |
| DrillSide | 1 | 1 |
| Stop / target / hold | 40 / 80 / 10 | 40 / 80 / 10 |
| Both fee settings | −1 | −1 |
| CostPerMicro | 2 | 2 |

Both templates agree exactly.

**Job results.** The new `job_ok` correctly rejects the actual `job.sh` timeout line and requires the final nonempty line to equal `[exit 0]`.

However, `row_setup.sh` lines 23 and 29 inspect only `PIPESTATUS[0]`. `reconcile.sh` line 13 discards the pipeline status. Several installer jobs also discard it.

With `pipefail` already enabled, capture `$?` immediately after each pipeline and require zero before accepting the output. Apply this to the Analyzer launch at installer line 136 as well. Require confirmation that the runner stopped at line 142.

**Other rows.** The corrected `other_rows_clear` at line 394 of the enable and disable helpers properly includes the other DEMO row.

The same expression in [fp_3_inspect.py](evening_tools/fp_3_inspect.py) is unreachable. Inspection returns at line 371.

The inspection prints the correct facts but can exit successfully with another row enabled.

Require the inspector to enforce the expected row count, target state, target index, and every other row off. Alternatively, retain the explicit human comparison of the complete inspection output at every enable and disable.

**Confirmation interruption.** The previous actual enable receipt ends `[exit 1]` because the expected Order Confirmation notice interrupts validation and rollback.

The runbook's blanket successful-job rule conflicts with that known sequence. Permit only that exact documented interruption, acknowledge the recognized notice, and require the subsequent independent complete inspection. Any different failure remains unresolved.

### 7.8 Complete reader — HIGH

[tabs_lib_block.py](evening_tools/tabs_lib_block.py), lines 6–16 and 45–70.

I verified that all four embedded copies contain the identical shared block.

The second scan now compares account identity, order state, fills, prices, quantities and signed positions. Connected Simulation status and duplicate position identities are checked.

The new receipt supports successful enumeration of nine orders, five executions, zero positions and $50,565.08 cash.

Two gaps remain.

1. An order or execution field can be blank on both reads.
2. The repeated material list omits order Name and OCO, and execution Name and E/X.

Using mocked grid reads, I obtained acceptance with blank order action, quantity, limit or state, a blank execution price, and changing OCO or execution name.

**Smallest fix**

- Require nonblank account, instrument, action, state, type, quantity and applicable prices.
- Parse quantities and cumulative fills as bounded integers.
- Require finite positive execution prices and quantities and recognized actions.
- Require and reread OCO, Name and the relevant execution attribution fields.
- Allow legitimate empty Market-order OCO and historical manual-order names.
- Reject incompatible state/fill combinations.

Regenerate all four embedded readers from the corrected block.

The independent account view remains a sequence of observations across tabs. Repeat it after transitions until the orders, executions and signed exposure agree.

### 7.9 Reconciliation — CAL BLOCKER

[demo_reconcile2.py](evening_tools/demo_reconcile2.py), lines 116–209.

#### FLAT

The new receipt contains 52 checks and 15 failures. All 15 displayed failures are explained by the legacy v3 record and its absent format-9 fields.

The checks for baseline IDs, database uniqueness, unchanged cash, terminal orders, zero positions and absent new activity passed.

That is useful pre-install evidence. It does not establish the future format-9 baseline.

#### CAL

I ran the supplied reconciliation predicate with synthetic database and account-view substitutes.

| Supplied evidence | Actual result |
|---|---|
| Correct target settlement | RECONCILED |
| Correct live `FPX1_<pendingSignal>` settlement | **NOT RECONCILED** |
| Correct refused `FPX1_<pendingSignal>` followed by target | **NOT RECONCILED** |
| Both protective orders share an unrelated OCO | **RECONCILED** |
| Exit precedes entry | **RECONCILED** |
| Stop has incorrect action, type, quantity and price | **RECONCILED** |
| Entry order Cancelled 0 despite entry execution | **RECONCILED** |
| Additional Filled FPX without its execution | **RECONCILED** |
| Closing execution tab says Buy | **RECONCILED** |
| Marked record has incorrect daily P&L | **RECONCILED** |

**A. Wrong FPX naming**

V26 line 3880 constructs:

```csharp
"FPX" + (exitAttempt + 1).ToString(Inv) +
    "_" + entryName
```

The reconciliation at 181 and 190 accepts only the literal `FPX`, which is the observed historical v3 name.

Use exact current-reservation attribution:

```python
pattern = re.compile(
    r"FPX([1-9][0-9]*)_" + re.escape(sig))

fpx = [
    o for o in new_od
    if pattern.fullmatch(o[1] or "")
]

fpx_ids = {str(o[0]) for o in fpx}
```

Identify a timed closer by membership in `fpx_ids`. Require distinct attempt names, at most two requests, and agreement with the actual request log.

Do not assume that every reservation restarts the numerical attempt suffix.

**B. Order and execution consistency**

For each new order, require the database and tab to agree on account, instrument, name, action, type, quantity, state, cumulative fills and applicable prices.

Require cumulative fills to equal the sum of the matched executions:

```python
for o in new_od:
    fills = sum(
        r[3] for r in new_ex
        if str(r[8]) == str(o[0]))

    ok("order fills match executions " + str(o[0]),
       o[4] == 1 and o[5] == fills and
       ((DBSTATE.get(o[6]) == "Filled" and fills == 1) or
        (DBSTATE.get(o[6]) == "Cancelled" and fills == 0)))
```

Continue refusing unfamiliar database terminal values until independently established.

Additionally require:

- Entry precedes closing execution.
- Both execution tab actions agree with the database and the intended Buy 1 / Sell 1 sequence.
- The entry and closing orders are distinct.
- Exactly the entry and actual closer are Filled.
- Every other order is conclusively cancelled or independently verified as a zero-fill refusal.
- Stop and target are Sell 1, with the correct types and original entry price minus 10 and plus 20 points, respectively.
- Both protective orders are attributed to the actual entry execution.

The supplied v3 evidence shows protective OCO equal to the corresponding entry execution ID. Verify that relationship on the installed v26 Simulation path. If the provider uses another representation, establish the link independently through the strategy order log.

Include the relevant instrument and time information in the database comparison.

**C. Marked record and calibration cash**

Require the unchanged pre-trade confirmed profit, model profit and daily P&L in the retained recovery record for this particular calibration.

A single cash observation cannot establish completed fee posting. I supplied an otherwise valid $40 target settlement with unchanged baseline cash. The predicate reported reconciliation and calculated $40 charges.

Require stable final cash and independent posting evidence before accepting the measured charges. Do not hard-code $1.88 as successful calibration.

### 7.10 Emergency cancellation and residual Close

#### Cancellation — HIGH

[order_cancel_any.py](evening_tools/order_cancel_any.py), lines 123–169.

The refreshed target comparison, recognized open-state check, single invocation and final complete view are improvements.

The final predicate still accepts a terminal label with impossible fills.

I supplied an initial Cancelled-zero order, a final Filled-zero order, zero database execution quantity and a contradictory tab execution of one. It returned `RESULT: TERMINAL`.

The conversion at 161 also silently truncates fractional values through `int(float(...))`.

**Smallest fix**

- Require exactly one Cancel column as well as one button.
- Recheck the target's ID and account at the selected cell immediately before invocation.
- Preserve and compare the final order's material identity.
- Parse quantities strictly.
- Require Filled to mean the entire quantity, and Cancelled or Rejected to have a valid smaller cumulative quantity.
- Require the same cumulative fills in the final order, tab executions and database executions.
- Reject contradictory terminal observations.

Keep the single-request and no-blind-retry behavior.

#### Residual Close — HIGH

[pos_close.py](evening_tools/pos_close.py), lines 147–230.

The improved preflight checks the account, contract, signed exposure and competing orders again before pressing Close.

The dry-run receipt demonstrates successful initial flat selection.

I exercised the actual `run()` using mocked controls.

| Observation | Result |
|---|---|
| Flat position with an outstanding Working order | **FLAT already** |
| Close pressed, no confirmation appeared, subsequent flat displays | **FLAT** |
| Expected account `DEMO123`, dialog says `DEMO1234` | **Confirmation accepted** |
| Basic Entry display `Long -1` | **Parsed as Long 1** |
| Basic Entry display `Long 1 Short` | **Parsed as Long 1** |
| Numeric display `1` without a side | Correctly rejected |

The confirmation test at 205 remains substring-based. The confirmation loop can expire without recording a successful confirmation.

**Smallest fix**

1. Refuse outstanding orders before the early flat return at 184.
2. Reject conflicting numeric signs and contradictory side labels.
3. Require exactly one recognized, unambiguous confirmation with exact account and contract tokens and the intended close action.
4. Track `confirmed = False` and set it only after the recognized confirmation succeeds.
5. Treat an absent confirmation, additional dialog or ambiguous response as an uncertain result.
6. Require explicit final Basic Entry flatness, independent flatness and zero surviving orders.

The final acceptance should include:

```python
good = (
    pressed and confirmed and basic_flat and
    after == ("Flat", 0) and
    not nonterm and not left
)
```

Handle the already-flat path separately after verifying that no unresolved orders remain.

An uncertain result can mean the platform already acted. Reinspect before any further action.

A reliable independently operated recovery route remains an acceptable alternative to relying on the automated Close helper. An actual emergency Close demonstration is unnecessary solely for qualification.

### 7.11 Runbook v3

[RUNBOOK_1215_evening.md](evening_tools/RUNBOOK_1215_evening.md) now contains the intended overall sequence and appropriately requires continuous supervision.

Make the following changes.

| Stage | Required change |
|---|---|
| A1 | Require the intended loaded build, recorded snapshot digests and complete Analyzer acceptance |
| A3 | Document the exact expected Order Confirmation interruption and require successful acknowledgment and independent inspection |
| A4–A11 | Use the corrected startup interval, both fresh heartbeat samples, exact run transition and exact stopped-run acceptance |
| B2–B3 | Require the current calibration startup and schedule evidence. If unqualified by 18:25, secure manual HOLD promptly and verify disable before the entry window |
| B4 | Retain direct continuous supervision and record all order IDs, OCO, actual entry debit and every FPX attempt |
| B5 | Independently establish flatness and terminal orders. The heartbeat flags and commission warning alone cannot establish flatness |
| B6 | Require exact stopped-run correlation and corrected CAL reconciliation |
| C1 | Record a fresh request UTC for this intervention and use marked handoff acceptance where applicable |
| C3–C5 | Use corrected emergency helpers or independently operated controls. Resolve every platform and strategy liquidation request before another Close |

Preserve the missed-entry disable instruction and separate stopped reconciliation for emergency outcomes.

## 8. Installation decisions for Tuesday 15 December

| Activity | Unmodified v26 | What must happen first |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the reviewed v26 source, digest and distinguishing text. Complete installed compilation, loaded-build verification and both fresh comparisons with the stronger metadata acceptance. |
| **Flat-account tests** | **YES, conditional** | Complete installation qualification and v3 archival. Correct §7.5 startup and shutdown acceptance and §7.7 job/inspection handling. Establish the reconciled format-9 baseline, empty schedule, acknowledged handoff, stopped release and clean restart. |
| **First supervised one-micro calibration** | **NO** | Correct §§3.1–3.5 and qualify the corrected installed build. Complete the flat exercise and operational corrections in §§7.5 and 7.7–7.11, including marked handoff, complete observations, reliable recovery controls and CAL reconciliation. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding requirements and §3.6. Successfully calibrate, reconcile while stopped, verify the actual fee model, install reconciled state and independently read back the verified settings on the new row. |

I recommend incorporating all six strategy corrections in one successor build. That avoids a second installed qualification between calibration and verified observations.

### Calibration economics

Keep the planned long one-micro entry, 40-tick stop, 80-tick target, ten-minute hold, both fee settings at −1 and `CostPerMicro=2`.

| Event | Gross | Illustrative cash |
|---|---:|---:|
| Starting balance | — | $50,565.08 |
| Entry debit only | — | $50,564.14 |
| Stop without slippage | −$20.00 | $50,543.20 |
| Target without improvement | +$40.00 | $50,603.20 |
| Timed exit at entry | $0.00 | $50,563.20 |

The prior nine-micro evidence supports investigating a $0.94 entry debit and $1.88 round-turn charge.

A successfully filled calibration should finish with independently confirmed flat exposure, all orders reconciled, `commission unverified` HOLD and the recovery marker retained.

Preserve the original $50,565.08 baseline through stopped reconciliation. Use `VerifiedRoundTurn=1.88` and `CashOnlyEntryPerMicro=0.94` only if the actual one-micro evidence supports both values.

This approval framework covers explicitly scheduled, continuously supervised `DrillOnly` Simulation observations. Ordinary strategy-generated signals outside that mode remain outside this qualification.

## 9. Conclusion

**All R102 strategy corrections are implemented correctly. The previous installer path BLOCKER is cleared. The evaluation regression and FPX ceiling remain intact.**

The remaining prerequisites are:

1. Stage the intended source, digest and distinguishing compiled text.
2. Correct the known-ID, entry regression, active protective evidence, position-argument and execution-attachment defects before exposure.
3. Correct the final position and commission observations before verified trading.
4. Correct startup, marked handoff and stopped-run acceptance.
5. Strengthen Analyzer metadata, job and account-view acceptance.
6. Correct live FPX attribution, order-fill reconciliation and final calibration cash qualification.
7. Correct the emergency helpers or establish reliable independent recovery controls.
8. Complete installed regressions and the flat handoff, release and restart exercise.

The experimental strategy corrections withheld all 296 selected additional disputed decisions while preserving both callback logs and all four evaluation comparisons.

**The 16:00 installation can proceed for qualification after staging the intended build. Keep the calibration row disabled until the applicable strategy and operational corrections have passed.**

RESULT: READY FOR DRILLS AFTER FIXES