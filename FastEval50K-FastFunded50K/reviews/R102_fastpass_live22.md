# R102 — FastPass50K v25 twenty-second live-mode review

**Approve v25 for the evaluation regressions and flat-account qualification. Withhold the first supervised calibration trade pending the strategy and operational corrections below.**

All five R101 strategy corrections and the fixture corrections were applied correctly. The FPX ceiling remains effective. The historical evaluation regression is intact.

I found further one-micro evidence-handling defects, an installer path error, and several operational checks that can report success incorrectly.

I worked read-only, offline and without other agents. Compilation, callback experiments and historical replay used anonymous memory. I made no workspace, installation or account changes.

All strategy line numbers below refer to [FastPass50K_v25.cs](FastPass50K_v25.cs).

## 1. Verification of the delivered corrections

### 1.1 Source identity

| Evidence | Independent result |
|---|---|
| V25 source SHA-256 | `32ad3e5093f9a09a31abd77f2d63c3562eb8ae64a0240e43ba0e29f130a0ce96` |
| `compile_SHA256SUMS` | **Exact match** |
| V24 source | Matches the R101 reviewed digest |
| Supplied diff | Byte-for-byte match |
| NT 8.1.9.1 compiler receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| Harness archive integrity | Passed |
| NinjaScript properties | All 29 unchanged |
| Durable state | Format 9 unchanged |

The `1B10BD7E…` hash in [compile_receipt.txt](compile_receipt.txt) identifies the installed DLL. The separate compiler-input checksum matches the delivered v25 source.

The new receipt supersedes the outstanding source-compilation qualification in `CHANGES.md` and `ANALYZER.md`. Installed compilation and verification of the subsequently loaded build remain necessary.

### 1.2 Applied corrections

I reconstructed the strategy from v24 and all 16 C# blocks in R101 §3. Every byte after the six header lines matches.

| R101 correction | Disposition | V25 lines |
|---|---|---|
| §3.1 Callback and audit exposure observations | **Applied correctly** | 1378, 1531, 1640, 3078–3083, 3873, 3901 |
| §3.2 Valid cached cash during an invalid event | **Applied correctly** | 2730–2738 |
| §3.3 Independent averages and unresolved fill indications | **Applied correctly** | 181, 200–217, 270, 281, 295, 1279–1282, 1401–1402, 3273, 3319, 3405–3407 |
| §3.4 Market execution-order OCO | **Applied correctly** | 174–175 |
| §3.5 Target execution price | **Applied correctly** | 3566–3570 |
| §3.6 Economically consistent fixtures | **Applied correctly** | All 14 previously specified input lines |

I compared the inherited harness inputs with the adjacent v24 archive. The fixture changes preserve their assertions and fault injections.

I found no unauthorized strategy change.

### 1.3 Independent qualification

| Test | Result |
|---|---:|
| Delivered-source ordinary suite | **7,206 groups, 54,544 checks, zero failures** |
| Delivered-source instrumented suite | **7,244 groups, 54,711 checks, zero failures** |
| Bracket permutations | 360 per build |
| R101 adverse decisions reproduced on untouched v24 | 308 |
| R101 groups passing on v25 | 374 |
| Evening-session scenarios | 10 passed |
| Fresh historical evaluation replays | Four exact matches |
| Experimental corrected ordinary suite | 7,206 groups passed |
| Experimental corrected instrumented suite | 7,244 groups passed |

Both delivered-source callback logs matched the supplied receipts byte for byte. Both experimental corrected logs also matched them.

I independently compiled v25 and the proposed combined correction under C# 7.3, treating warnings as errors, with the strategy as the sole source against a separately compiled simulated API.

The callback experiments used an in-memory substitute for filesystem operations, including simulated exclusive access, state replacement and missing-directory errors. They cannot establish actual Windows file-sharing behavior.

## 2. FPX ceiling and additional findings

The independent ceiling at **3813–3816** remains sound.

- Each authored FPX consumes a request before managed submission.
- An unsettled request prevents another request.
- Null and throwing submissions consume an attempt.
- The 30-second clean-refusal interval remains effective.
- The second-refusal exhaustion notice remains at 1494–1500.
- Retirement clears the collection at 2956.

I found no alternative live submission bypass.

### Additional one-micro experiments

I exercised 340 additional parameter combinations using the evening schedule, the $50,565.08 baseline, both directions, both fee configurations where applicable, synchronous and asynchronous entry reporting, and alternative protective ordering.

| Finding | Disputed v25 decisions | With corrections |
|---|---:|---:|
| §3.1 Entry and cancellation return observations | 32 retirements | 0 |
| §3.2 Position callbacks and throwing exits | 48 first FPXs, 48 retries | 0 |
| §3.3 Market-order OCO across independent observations | 4 cancellations, 32 first FPXs, 16 retries, 8 retirements | 0 |
| §3.4 Impossible attached-order fill counts | 32 first FPXs | 0 |
| §3.5 Off-tick economics and protective prices | 16 first FPXs, 32 retirements | 0 |
| §3.6 Last clock and cached cash | 16 first FPXs | 0 |
| **Total** | **284** | **0** |

The other 56 variants preserved their previous decisions, including existing vetoes and legitimate callback-only execution evidence.

These are demonstrations of strategy decisions under injected observations. Several require contradictory provider data. I have no evidence that the actual Simulation connection will generate those contradictions or execute competing exits.

## 3. Remaining one-micro defects and C# 7.3 corrections

The following corrections are cumulative.

### 3.1 HIGH — Entry and cancellation return can lose evidence before logging

**Lines 1267–1319 and 2008–2011.**

R101 §3.1 correctly samples callback entry, watchdog entry and normal FPX return.

Two other managed-call boundaries remain uncovered.

1. The entry call returns after a synchronous Cancelled 0 callback.
2. An entry cancellation returns after a synchronous Cancelled 0 callback.

In either case, account evidence can become visible after the callback and disappear during the subsequent return log.

I separately supplied a position, an entry debit, an independent order average and an account execution in that interval.

| Boundary | V25 premature retirements |
|---|---:|
| Entry return | 16/16 |
| Cancellation return | 16/16 |

A representative case begins with a Working entry. At 30 seconds the strategy requests cancellation. The callback reports Cancelled 0. Before `CancelOrder()` returns, the account shows the entry debit. The printing hook restores the original balance during `cancellation requested`.

V25 retires the reservation.

**Correction**

Add before line 3078:

```csharp
private void CaptureBoundary()
{
    if (!entryActive || pType != 4) return;

    try
    {
        FreezeCloseFills();
        CaptureCallbackViews();
    }
    catch (Exception e)
    {
        LoseOwnership("drill observation failed: " + e.Message);
    }
}
```

Replace line 1269:

```csharp
finally
{
    submittingEntry = false;
    CaptureBoundary();
}
```

Replace line 2009:

```csharp
try { CancelOrder(entryOrder); }
finally { CaptureBoundary(); }
```

Keep the existing managed-handle and returned-object observations. They provide independent identity evidence.

### 3.2 HIGH — Position callbacks omit order evidence, and throwing FPXs omit return observations

**Lines 1524–1540 and 3868–3894.**

A current-instrument position callback samples position properties and cash. It does not freeze execution and order observations unless another audit happens to run.

I made each of the following independently visible during that callback, then restored the previous account view.

- An account closing execution awaiting its strategy callback.
- A nonzero average on a Working protective row.
- A protective cancellation.
- An independent Rejected FPX account row following a Cancelled 0 callback.

V25 permitted 48 first FPXs and 16 retries.

There is also an exception path at 3894. An FPX can synchronously report a refusal, expose contrary position or cash evidence and then throw. The ordinary HOLD permits subsequent risk-reducing actions. Return logging can erase the disputed observation before the next audit.

All 32 throwing-submission variants permitted a retry.

**Correction**

Using the helper from §3.1, replace line 1531:

```csharp
CaptureBoundary();
```

Replace line 3894:

```csharp
catch (Exception e)
{
    CaptureBoundary();
    Hold(sent.Name + " submission uncertain: " + e.Message);
}
```

Retain the existing normal-return checks at 3872–3873.

The clean refusal, legitimate retry and exhaustion controls still pass.

### 3.3 HIGH — Market-order OCO consistency stops at the execution-order boundary

**Lines 171–197, 1279–1282, 1401–1402, 1779–1788, 1816–1837, 3273, 3319 and 3405–3407.**

R101 §3.4 correctly compares the attached Market order of an execution replacement with the execution stamp.

Independent account orders and other managed observations can still disagree about the Market order's OCO.

I reproduced these cases.

| Observation | V25 outcome |
|---|---:|
| Working entry account copy has another OCO | 4 cancellations |
| Filled entry account copy has another OCO | 16 FPXs |
| Entry OCO changes during an audit and reverts | 16 FPXs |
| Cancelled-zero FPX account copy has another OCO | 16 retries |
| Executed FPX account copy has another OCO | 8 verified retirements |

All other order terms and execution evidence agreed.

The transient case is particularly relevant to the current design. `ExecutionsAgree()` can reject the changed current attachment during one audit, yet the original observation is subsequently accepted again after restoration.

**Correction**

Record consistent Market-order OCO evidence across the drill's observations. The entry signal and authored FPX names are unique in the stipulated scope.

Add before line 200:

```csharp
private readonly Dictionary<string, string> drillOco =
    new Dictionary<string, string>();

private void DrillOrder(OrderObservation a)
{
    if (!entryActive || pType != 4) return;

    DrillFill(a.Name, a.State, a.Average);

    if (a.Filled < 0 || a.Filled > a.Quantity)
        drillPrices[""] = double.NaN;

    if (a.Name != entryName &&
        !closes.Exists(c =>
            c.Requested > 0 && c.Name == a.Name))
        return;

    string oco = a.Oco ?? "";

    if (drillOco.TryGetValue(a.Name, out var old) &&
        old != oco)
        drillPrices[""] = double.NaN;
    else
        drillOco[a.Name] = oco;
}
```

Immediately after line 1161:

```csharp
drillOco.Clear();
```

Make the following replacements.

| Line | Replacement |
|---|---|
| 1282 | `DrillOrder(a);` |
| 1402 | `DrillOrder(atCallback);` |
| 3273 | `DrillOrder(a);` |
| 3319 | `DrillOrder(a);` |
| 3407 | `DrillOrder(item);` |

Keep line 1401. The callback's independent average remains necessary.

This preserves null/empty OCO equivalence and avoids imposing a universal empty-OCO requirement.

### 3.4 HIGH — Impossible cumulative fills on execution-attached orders

**Lines 173–181 and 246–253.**

`RowMatches()` requires an attached order quantity of one. It compares cumulative fills with the execution quantity when the attached order is terminal.

A nonterminal replacement can report an impossible cumulative fill and still pass.

I replaced the independent entry execution with a matching execution whose attached order retained all the established terms and identifiers.

| Attached order | V25 outcome |
|---|---:|
| Working, Quantity 1, Filled −1 | 16 FPXs |
| Working, Quantity 1, Filled 2 | 16 FPXs |

The execution itself remained Quantity 1. These are inconsistent reports concerning one execution, rather than genuine multi-fill scenarios.

**Correction**

Immediately before line 178, inside the rejection condition:

```csharp
a.Filled < 0 || a.Filled > a.Quantity ||
```

The additional check in `DrillOrder()` above covers ordinary independent and managed observations.

Continue accepting legitimate delayed nonterminal order state when its quantities are possible.

### 3.5 MEDIUM for calibration, HIGH for verified observations — Off-tick single fills and protective prices

**Lines 274–279, 1647–1648, 1706–1710, 3566–3578 and 3670–3672.**

The R101 target-limit correction works for the specified one-tick violation. It preserves improved target executions and stop slippage.

Two related discrepancies remain.

- A single MNQ execution can report an off-tick price.
- `AtPrice()` accepts a protective price difference smaller than half a tick.

For example, a long entry at 20,000 has an intended target of 20,020. A reported target order at 20,020.10 satisfies the existing tolerance. An execution at 20,020 passes the original-lot execution test while violating the reported sell limit.

I also tested an off-tick entry, off-tick target improvement, off-tick stop slippage, and an improved execution against an off-tick target order.

V25 permitted 16 timed exits and 32 verified retirements across these variants.

These cases require malformed single-fill price evidence. The actual Simulation provider has not demonstrated such behavior.

**Correction**

At line 275, extend the execution rejection:

```csharp
s.Quantity != 1 || s.Price != p.Value ||
s.Price % TickSize != 0 ||
```

Replace the return in `AtPrice()` at line 3672:

```csharp
return Finite(a) && Finite(b) && a > 0 && b > 0 &&
    (pType == 4 ? a == b :
        Math.Abs(a - b) < TickSize * 0.5);
```

Exact comparison is appropriate here because the reviewed instrument has a 0.25 tick, verified at startup, and the drill has one execution per fill.

Do not extend this single-execution price restriction to weighted multi-fill averages.

### 3.6 HIGH consequence, lower-confidence occurrence — Last clock query follows the last cash read

**Lines 3845–3851.**

The cash check at 3847 correctly follows the final quote getter. The subsequent `PlatformWindow()` still calls `ChicagoNow()` before submission.

Using the harness's clock getter, I made the completed closing balance become available after the final cash read and during that last clock observation. Positions and closing-order reports remained open.

All 16 variants submitted an FPX.

There is an important qualification. The installed Simulation path ordinarily obtains system UTC at line 992. My injection used the simulated playback clock at 991. The experiment establishes the ordering gap. It does not establish that the production clock getter causes account updates.

**Correction**

At line 3849, change the beginning of the non-short-circuit group to:

```csharp
(PlatformWindow() | DrillCashVeto() |
 !ExposureAgrees(true) |
 !ClosingReady(remaining, out inspect, out accounted, true) |
 !ProtectionSafe(remaining, false, quote)) ||
```

Retain the existing check at 3847.

I recommend this small additional check in the same build. It cannot make independent provider observations atomic.

### 3.7 Qualification of the combined corrections

I compiled the cumulative corrections above together and repeated both callback suites and all four evaluation replays.

| Test | Experimental corrected result |
|---|---:|
| Ordinary callback suite | 7,206 groups, 54,544 checks |
| Instrumented callback suite | 7,244 groups, 54,711 checks |
| Additional disputed decisions | 0 of 284 |
| Other additional variants | 56 unchanged |
| Evaluation comparisons | Four identical |

No inherited fixture adjustment was necessary.

These experimental corrections have **not** been compiled against the installed NinjaTrader assemblies.

## 4. Worst outcomes on the simulated DEMO account

The following assumes the original position is one micro, functioning protective OCO unless expressly stated, one intended pair and no independent or platform liquidation.

| Defect | Worst immediate simulated consequence | Conditional larger consequence |
|---|---|---|
| §3.1 Entry and cancellation return | The marker clears while an unrecognized entry may remain open. A later entry execution can arrive after ownership was retired. | An additional reservation may subsequently be authorized against incorrect history. The FPX ceiling cannot bound exposure across reservations. |
| §3.2 Position callback or throwing FPX | Another close competes with an actual closing fill. A reversed micro can remain unprotected. | Two reversed micros if both FPXs execute alongside one protective fill. |
| §3.3 Market-order OCO | An incorrectly associated order can be cancelled, an FPX can compete with another exit, or a disputed verified trade can retire. | Two reversed micros under competing-fill assumptions. Incorrect retirement can compromise subsequent observations. |
| §3.4 Impossible cumulative fills | An FPX proceeds despite conflicting evidence about the entry's actual fill history. | An unrecognized entry or competing close, potentially two reversed micros under the same assumptions. |
| §3.5 Off-tick economics | A malformed entry can be treated as protected, or an impossible closing price can enter verified accounting. | Incorrect realized results and sizing. The price defect alone creates no extra closing request. |
| §3.6 Last cash observation | A completed protective exit is followed by an FPX against stale exposure. | One reversed micro, or two if the earlier apparently refused request also executes. |

### Reversal arithmetic

For an original long micro:

| Executed closing orders | Final signed position |
|---|---:|
| One FPX | 0 |
| Two FPXs | −1 |
| One protective execution and one FPX | −1 |
| One protective execution and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reporting, functioning OCO and no independent liquidation, at most one FPX actually executes. In that case the competing-exit consequence is one reversed micro.

The configured 40-tick stop represents $20 gross movement on the original MNQ micro. It does not bound the loss on an unprotected reversal.

The FPX limit also cannot guarantee liquidation. Unresolved evidence or exhausted requests can leave the original position open.

## 5. `BacktestChain=true`

**No evaluation-engine correction is required.**

I found no v25 strategy change reachable through the supported historical evaluation path that changes its result.

| Region | Historical evaluation effect |
|---|---|
| Execution-order and average validation | Live branches only |
| Entry submission | Historical branch bypasses `SubmitLive()` at 952 |
| Order callback | Returns at 1371 |
| Position callback | Returns at 1522 |
| Execution callback | Returns at 1605 |
| Cash, protective evidence and retirement | Live supervision only |
| `SafeWatch()` | Rejects chain mode at 3994 |
| Historical exits, accounting, sizing and CSV | Unchanged |

Realtime chain mode remains refused at 576–580.

### Independent evaluation replay

I replayed **2,670,437 primary bars across 1,965 trading dates** for each configuration.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V25 baseline | 3,853 | 2,368 | 958 | 0 |
| V25 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V25 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V25 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four | 3,853 each | 2,368 | 958 | 0 |

Every replay reproduced ten session-end entry cancellations.

The normalized CSV SHA-256 remains:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also compared all four archived v25 CSVs with the v24 receipts and installed-v3 reference.

The inherited funded Analyzer limitations remain separate, including cancelled FPX identity reuse, synchronous execution before managed-return confirmation and the strict coverage failure on September 10, 2020.

## 6. Later qualification

I would retain the existing restrictions on these cases.

| Case | Further work |
|---|---|
| Multiple entry executions | Genuine partial fills, cancellation of remainders and weighted execution averages |
| Multiple protective pairs | Per-pair attribution, replacement identities and separate OCO histories |
| Partial FPX across different entry prices | Residual lot attribution |
| Account collection contention | Preservation of transient evidence when monitors cannot be acquired |
| Worker-lock contention | Remove NT property inspection through `BadOlderEntry()` during final worker-lock checks |
| Reconnection | Replay completeness, amendments and independent recovery |
| Changing Simulation authorization | Revalidate connection authorization after entry |
| Competing actual fills | Provider acceptance, managed OCO behavior and independent reversal recovery |

Preserve legitimate delayed execution delivery, clean same-ID replacement behavior, target-touch recovery and the two-request FPX ceiling.

I found no reason to repeat the independent manual Buy Limit demonstration accepted in R101 §8.

## 7. Installation and evening tools

I compared the supplied evening tools with their adjacent operational copies. The corresponding files agree. I also inspected the operational inspection, removal, confirmation and populated Close variants referenced by the runbook.

All supplied Python files parse successfully and the shell scripts pass Bash syntax checking.

### 7.1 Installation staging

The present installer still selects **v24**.

| File | Current state |
|---|---|
| `../install_1215/target.env` | V24 digest and distinguishing text |
| `../src/FastPass50K.cs` | Exact reviewed v24 source |
| Installed-v3 archive | Matches the installer's `OLD` digest |
| `01b_check_after_remove.txt` | 270 rows, no FastPass50K DEMO row and no enabled accounts |

For an installation of unmodified v25, stage its exact reviewed source and use:

```bash
NEW=32ad3e5093f9a09a31abd77f2d63c3562eb8ae64a0240e43ba0e29f130a0ce96
CHECK='target executed through its limit'
```

For the corrected successor use its own digest and unique compiled text.

If v25 is installed first, allow its digest in the subsequent previous-source guard. Preserve the original v3 archive and avoid repeating the v3 migration against an established format-9 account.

### 7.2 R101 operational corrections

| R101 item | Disposition | Finding |
|---|---|---|
| §7.2 Metadata retrieval | **Corrected** | Both downloads are mandatory and failures stop the installer. |
| §7.2 Freshness and applied settings | **Partly corrected** | Queued strategy parameters are checked, but a number of applied Analyzer settings and reliable freshness checks are missing. |
| §9.1 Manual request | **Corrected** | Exact format and account, exclusive gate, CreateNew, durable flush and disposal. Marked trades remain eligible. |
| §9.2 State and acknowledgment | **Partly corrected** | Two samples, heartbeat fields, same-stem files and stage flags are present. Prior-run correlation and freshness remain incomplete. |
| §9.3 Release | **Partly corrected** | The essential exclusive-lock and stationary matching-heartbeat guard is correct. Ambiguous additional files are incompletely rejected. |
| §9.4 Row setup | **Corrected for the specified changes** | Both jobs check their embedded exit codes and STOP lines. Exact DrillTimes and DrillAccount readback is implemented. |
| §9.4 Independent enable inspection | **Corrected in the runbook** | A3 requires the complete inspection and the second DEMO row off. |
| §9.4 Empty-schedule restart | **Corrected** | A11–A13 explicitly exercise restart, shutdown and removal. |
| §9.5 Complete account reader | **Partly corrected** | Required headers, row counts, repeated identities, exact account, numeric quantities and Simulation cash are checked. Important unstable-content cases remain. |
| §9.6 FLAT reconciliation | **Substantially corrected** | The prescribed baseline checks are present. Record identity and database uniqueness need strengthening. |
| §9.6 CAL reconciliation | **Partly corrected** | The current predicate cannot establish protective dispositions or correct trade attribution. |
| §9.7 General cancellation | **Partly corrected** | General order ID support and single invocation are correct. Final target validation remains incomplete. |
| §9.7 Residual Close | **Partly corrected** | Initial position agreement works. Confirmation and final acceptance remain unsafe. |
| §9.7 Emergency procedure | **Partly corrected** | The sequence is substantially improved. Explicit acknowledgment and uncertain-request handling remain necessary. |

### 7.3 BLOCKER — Installer step 7 overwrites the installer paths

[install_1215.sh](evening_tools/install_1215.sh), lines 89–94 and 134–137.

The installer defines:

```bash
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
```

Step 7 sources `$U/common.sh` in the current shell.

I inspected that actual dependency. Its first assignments redefine `B` as the paper-test box directory and redefine `T` as that directory's tools folder.

Consequently, step 10 attempts to run:

```text
.../2026-12-03-regime-research/paper/box/compare_full.py
```

That file does not exist. The required comparison program remains in the FastPass bot directory.

**Smallest fix:** isolate the sourced environment in a command substitution.

Replace line 89 with:

```bash
ATS_LABEL_TITLE=$(
    . "$U/common.sh"
    printf '%s' "$ATS_LABEL_TITLE"
) || stop "paper configuration unavailable"
```

This preserves the installer's original `B`, `T` and functions.

Also require successful completion of the build snapshot at line 107. The present pipeline prints its output without enforcing success.

The DLL text check and hash establish evidence about the DLL on disk. Continue verifying that the running NinjaTrader instance loaded the intended build.

### 7.4 HIGH — Analyzer metadata can certify the wrong settings

[check_meta.py](evening_tools/check_meta.py), lines 7–20.

The parameter loop is useful and checks the queued strategy parameters individually.

However, it does not verify the applied bar type, bar period, trading hours, fill resolution or the individual base settings.

I exercised the checker with synthetic metadata containing the correct strategy parameters and the following incorrect settings.

- Five-minute bars.
- High fill resolution.
- Different trading hours.
- Slippage 44.

It returned `META: OK`.

A malformed `started` value of `not a timestamp` also returned `META: OK` because line 8 uses a lexical comparison.

**Smallest fix:** parse timestamps and add applied-setting comparisons.

```python
from datetime import datetime

started = datetime.strptime(
    meta["started"], "%Y-%m-%d %H:%M:%S")
earliest = datetime.strptime(
    since, "%Y-%m-%d %H:%M")

ok("fresh", started >= earliest)

for key in ("bar_type", "bar_value",
            "trading_hours", "fill_resolution"):
    ok(key, same(meta.get(key + "_applied"), q[key]))

base = meta.get("base_settings_applied", {})
for key, value in q["base_settings"].items():
    ok(key, key in base and same(base[key], value))

ok("strategy", meta.get("param_class") ==
   [q["strategy_display"]])
ok("tick replay off",
   meta.get("tick_replay_applied") is False)
```

Move the `same()` definition before these checks. Verify Last, OnBarClose and Backtest from `settings_actual`.

The adjacent v3 metadata establishes the actual field names.

At installer lines 114–125, the two-minute allowance and reusable remote run IDs permit stale results on an immediate rerun. Use unique run IDs and CSV paths per attempt, or explicitly establish that both remote artifacts were freshly produced after the current launch.

Keep both complete 14-field comparisons.

### 7.5 HIGH — State acceptance can pass stale or contradictory evidence

[state_eval.py](evening_tools/state_eval.py), lines 13–52.

The heartbeat flag table is correctly transcribed.

The acceptance implementation still has several gaps.

- `setdefault()` silently accepts duplicate keys.
- Only the second heartbeat's flags are checked.
- There is no required previously recorded run ID.
- The printed `nowUtc` is unused.
- `handoff_ack` accepts any matching-run MANUAL ON substring.
- `clean_restart` accepts any log line containing the run ID, including a shutdown line.
- `cal_done` accepts a commission warning from an earlier run.
- The handoff stage does not require the matching `.manual` file.

I supplied synthetic evidence with advancing but five-day-old heartbeat samples, an unsuccessful first heartbeat, a duplicate record key and no manual switch.

The handoff checker returned **PASS**.

The restart checker also returned **PASS** with a shutdown line in place of the startup evidence.

**Smallest fix**

1. Reject duplicate record and heartbeat keys.
2. Require the complete expected heartbeat flags in both samples once the stage has settled.
3. Pass the previously recorded run ID to handoff and completion checks. Require a different run for restart.
4. Parse the embedded MANUAL ON UTC timestamp and verify the matching path and expected run.
5. Require recent, advancing completed audits, with dispatch and completion timestamps in chronological order.
6. Require the switch present for acknowledgment and absent for normal startup.
7. Require the current run's actual watchdog startup line. Bound completion messages to that run's log interval.

Record the UTC time immediately before requesting creation. Detection can occur before the helper prints its final completion message.

Use a fresh state read after detection if the first heartbeat still describes the preceding state.

The exact 17-key record check should also reject duplicate lines and validate `FundedVersion=10` for this rehearsal.

### 7.6 Manual request and release

[manual_on.ps1](evening_tools/manual_on.ps1) implements the requested correction correctly.

[manual_release.ps1](evening_tools/manual_release.ps1) implements the critical part of the R101 guard correctly. It opens the existing matching lock with `FileShare.None`, waits 20 seconds, verifies the matching heartbeat stayed stationary and removes the switch while retaining the lock.

The remaining gap is at lines 7–15. It counts switches and records but does not reject multiple DEMO heartbeats, locks or logs.

Add an exact same-stem file-set check before opening the owner stream:

```powershell
foreach ($suffix in @('txt.heartbeat', 'lock', 'log')) {
    $matches = @($all | Where-Object {
        $_.Name -cmatch ('^DEMO\d+\.' +
            [regex]::Escape($suffix) + '$')
    })
    if ($matches.Count -ne 1 -or
        $matches[0].Name -cne ($stem + '.' + $suffix)) {
        throw "Ambiguous or mismatched $suffix"
    }
}
```

Verify the retained gate exists. Keep the A8–A9 checks for the disabled row, exact stopped run and reconciliation before executing release.

Actual Windows sharing behavior still requires the flat rehearsal.

### 7.7 Row setup and enable

I independently evaluated both templates with the flat and calibration substitutions.

| Setting | Flat | Calibration |
|---|---|---|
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

Both templates contain 46 configuration entries. Their exact comparisons reject `1830` in place of `18:30` and reject altered account punctuation.

The operational `fp_3_inspect.py`, `conf_ok.py`, `fp_5_remove_old_remove.py` and `pos_close_close.py` exist in the adjacent rehearsal directory.

Two additional improvements matter.

**Job results.** At `row_setup.sh` lines 24 and 29, require the final line to equal `[exit 0]`. The present `grep` accepts that line anywhere. Capture the full pipeline result and reject explicit timeout messages. Apply the same rule to `reconcile.sh` and critical installer jobs.

**Enable and disable validation.** `fp_3_enable.py` around lines 395–418 excludes every DEMO row when checking `other_rows_clear`. This can allow an enabled VORB row through the automatic predicate.

Use:

```python
other_rows_clear = all(
    r.state is False for r in rows.values()
    if r.index != observed.index
)
```

Make the equivalent change in the disable helper.

Retain the explicit independent inspection after the expected confirmation interruption. Require the complete 271-row scan, FastPass50K alone enabled, VORB off and no unreadable rows.

The templates remain unsuitable for later verified observations until their fee settings and readback are updated separately.

### 7.8 HIGH — Complete account views still admit unstable content

[tabs_full.py](evening_tools/tabs_full.py), lines 41–82, and the copied readers in the reconciliation, cancellation and Close tools.

The morning receipt establishes successful enumeration of nine orders, five executions, zero positions and $50,565.08 cash.

The main remaining problem is that the second scan repeats only one identity column. An order can move from Working to Filled without changing ID. A position can change quantity or direction without changing instrument.

The current code can then report `RESULT: COMPLETE` using the earlier values.

The Positions key is also only the instrument. A replacement row from another account can retain that key.

**Smallest fix**

- Repeat the material fields of each row, including account identity.
- Compare order ID, account, instrument, action, state, quantity and fills.
- Compare execution ID, order ID, account, action, price and quantity.
- Compare position account, instrument, side and quantity.
- Require readable nonblank values and recognized signed-position sides.
- Reject duplicate position identities.
- Verify connected Simulation status as well as its connection name.

Use the same corrected reader in all four scripts.

A scan across several tabs remains a sequence of observations. Repeat it after every transition until order dispositions, execution totals and signed exposure agree.

The alternating jobs in B4 cannot themselves guarantee immediate reaction to a 15-second alarm. Maintain direct continuous platform supervision with independent controls available.

### 7.9 HIGH — Calibration reconciliation can report success for an unrelated trade

[demo_reconcile2.py](evening_tools/demo_reconcile2.py), lines 110–163.

The FLAT acceptance predicate is substantially improved. The morning failure is consistent with the expected legacy v3 record. No other displayed FLAT predicate failed.

The CAL predicate remains insufficient.

I ran the actual reconciliation function with synthetic database and account-view substitutes.

| Supplied evidence | Result |
|---|---|
| Two unrelated executions, no new database orders, clean unmarked record | **RECONCILED** |
| Database order Working, same tab ID Cancelled | **RECONCILED** |
| Four new executions, including two additional offsetting executions without entry or exit flags | **RECONCILED** |
| FLAT record for another DEMO stem, internally consistent but different from the database account | **RECONCILED** |

The main cause is that line 156 checks the tab state again. It never checks the database `OrderState` selected at line 112.

The two execution predicates also permit additional records, and no check establishes either protective disposition.

**Required corrections**

For both modes:

```python
ok("record belongs to selected account",
   len(recs) == 1 and
   recs[0].stem == ACCOUNT and
   rec.get("account") == ACCOUNT)

ok("unique database execution IDs",
   len(db_exec) == len(ex))
ok("unique database order IDs",
   len(db_orders) == len(od))
```

Require the specified trading date and compare material execution and order details across the database and tabs.

For CAL:

```python
ok("exactly two new executions", len(new_ex) == 2)
ok("one distinct entry and exit",
   len(entries) == len(exits) == 1 and
   entries[0][9] != exits[0][9] and
   entries[0][3] == exits[0][3] == 1)

ok("retained calibration marker",
   rec.get("status") == "RECOVERY" and
   rec.get("recoveryRequired") == "1" and
   rec.get("pendingDate") == DAY and
   bool(rec.get("pendingSignal")))
```

Additionally require:

- The planned long entry's execution and order name equal `pendingSignal`.
- The entry is Buy 1 and the close is Sell 1 on MNQ 03-27.
- Both execution order IDs exist among the new orders.
- Every database order is terminal and agrees with its tab state and cumulative fills.
- Exactly one identified stop and one identified target share the appropriate OCO and entry attribution.
- Their terminal outcomes agree with the actual closing execution.
- Every FPX, including any refused attempt, is independently accounted for.
- No unidentified additional order or execution exists.

The supplied historical receipts establish database state 1 for Cancelled and 2 for Filled. Verify any additional accepted terminal enum values from actual platform evidence.

Compute gross and charges only after those identity checks.

For emergency recovery involving additional orders, use a separate stopped reconciliation. A normal two-execution CAL predicate cannot certify every emergency outcome.

### 7.10 HIGH — Cancellation and residual Close helpers

#### General cancellation

[order_cancel_any.py](evening_tools/order_cancel_any.py) correctly supports a specified strategy order ID and makes only one invocation.

At lines 120–146, strengthen the pre-click and final checks.

- Compare the newly located row's account, ID and material terms with the original observation immediately before acting.
- Reject a pending cancellation, unreadable state or ambiguous Cancel cell.
- Verify the final complete view still contains exactly that ID with a consistent terminal state and cumulative fills.
- Reconcile executions against that order ID.

The present `good` predicate relies on the earlier polling result even when the final complete view disagrees.

Preserve the no-blind-retry behavior.

#### Residual Close

[pos_close.py](evening_tools/pos_close.py), lines 137–211.

The flat dry run is useful. It establishes that the initial contract, account and flat-position selection worked.

The actual Close path remains unsafe.

I exercised the supplied `run()` with mocked UI objects. It accepted the following confirmation text:

```text
Close MNQ DEC26 on wrong account?
```

It then returned `RESULT: FLAT` with a blank Basic Entry display and a Working order in the final account view.

The causes are specific.

| Lines | Defect |
|---|---|
| 137–146 | Ambiguous numeric displays can acquire an inferred side. |
| 157–176 | The initial account view's outstanding orders are discarded. The instrument is not reread immediately before Close. |
| 181–189 | The first dialog is selected, and substring matching accepts insufficient confirmation text. |
| 196–211 | The Basic Entry flat wait can expire without failure. Nonterminal orders are printed but do not prevent success. |

**Smallest acceptable fix**

1. Recheck the exact account, March 2027 contract and signed residual in both independent displays immediately before invoking Close.
2. Refuse automatic Close with unresolved competing orders.
3. Require exactly one recognized confirmation identifying the correct account, contract and intended close. Leave an ambiguous confirmation for the designated operator.
4. Require an explicit Flat display after the action.
5. Require independent flatness and no surviving orders in the final view.

The final predicate should include:

```python
good = (
    basic_flat_confirmed and
    after == ("Flat", 0) and
    not nonterm
)
```

Treat a missing confirmation or unexpected dialog as an uncertain outcome. Reinspect before considering another action.

The operator's existing authorization remains sufficient. An actual emergency Close demonstration is unnecessary as a prerequisite if a reliable independently operated recovery route is available.

### 7.11 Runbook corrections

[RUNBOOK_1215_evening.md](evening_tools/RUNBOOK_1215_evening.md) now contains the intended flat startup, reconciliation, handoff, stopped release, clean restart, removal and calibration sequence.

I would make five operational changes.

1. **A4–A11.** Require the correct current startup, contract, connected services, active contract, clean record, advancing heartbeat and verified run transition. Record the request UTC and correlate acknowledgment before release.
2. **B2–B3.** Require a new calibration run ID, explicit `Simulation drills enabled` line for the exact account and `18:30` schedule, successful inspection and clean reconciliation before the entry window. Abort if qualification runs late.
3. **B4.** Maintain direct supervision. Capture the actual entry-side cash posting, all executions, both protective IDs, OCO and every FPX request. A completed account-view scan alone is insufficient.
4. **B5–B6.** Independently establish flatness and terminal orders. After disable, require the calibration run's `watchdog stopped` line and stationary heartbeat before accepting stopped reconciliation.
5. **C1–C6.** Explicitly require acknowledged manual HOLD or definitive loss of strategy submission authority. Request creation alone cannot establish exclusive recovery authority. Resolve outstanding FPXs and platform liquidations before independent Close. Preserve the marker and use a separate emergency reconciliation when the ordinary CAL assumptions fail.

If the scheduled entry is missed or the drill is interrupted, disable and verify the row. Avoid leaving a recurring `18:30` schedule enabled unintentionally.

## 8. Installation decisions for Tuesday 15 December

| Activity | Unmodified v25 | What must happen first |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the v25 source and digest. Correct the installer path collision and metadata acceptance. Verify installed compilation, loaded build and both fresh complete comparisons. |
| **Flat-account tests** | **YES, conditional** | Complete installation qualification, preserve v3 files, establish the reconciled format-9 baseline and use empty DrillTimes. Strengthen state acceptance and release checks before accepting the handoff exercise. Demonstrate stopped release and clean restart. |
| **First supervised one-micro calibration** | **NO** | Correct §§3.1–3.4 and incorporate the final cash check in §3.6. Qualify the corrected source and installed build. Complete the flat exercise and operational corrections in §7, especially account inspection, recovery and reconciliation. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding requirements and §3.5. Successfully calibrate, reconcile while stopped, verify the actual fee model, install reconciled state and independently read back the verified settings on the new row. |

I recommend incorporating all the §3 corrections in one successor build. That avoids a second installed qualification between calibration and verified observations.

### Calibration economics

Keep both fee settings at −1 for the first calibration. Retain `CostPerMicro=2`.

| Event | Gross | Illustrative cash |
|---|---:|---:|
| Entry debit only | — | $50,564.14 |
| 40-tick stop without slippage | −$20.00 | $50,543.20 |
| 80-tick target without improvement | +$40.00 | $50,603.20 |
| Timed exit at entry price | $0.00 | $50,563.20 |

The prior nine-micro evidence suggests $0.94 entry-side and $1.88 round-turn charges. Measure the actual one-micro postings independently.

A successful filled calibration should end with flat exposure, all orders reconciled, `commission unverified` HOLD and the recovery marker retained.

Preserve the original $50,565.08 baseline through stopped reconciliation. Only use `VerifiedRoundTurn=1.88` and `CashOnlyEntryPerMicro=0.94` if the observed one-micro posting model supports both values.

This approval framework covers explicitly scheduled, continuously supervised `DrillOnly` Simulation observations. Ordinary strategy-generated signals outside that mode do not receive all the reviewed drill safeguards.

## 9. Conclusion

**All R101 corrections are implemented correctly. The evaluation engine and FPX ceiling remain intact. The previously accepted manual-order demonstration stands.**

Before exposure, complete these fixes:

- Capture evidence at entry and cancellation return, position callbacks and throwing FPX boundaries.
- Reconcile Market-order OCO across independent observations.
- Reject impossible execution-attached cumulative fills.
- Recheck cached cash after the final clock observation.
- Correct the installer environment collision and Analyzer metadata checks.
- Strengthen heartbeat acceptance, release identity, complete account inspections, calibration reconciliation and emergency order controls.
- Complete installed regression and flat-handoff qualification.

Before ordinary verified observations, additionally enforce single-fill tick economics and establish the actual calibrated fee model.

The combined experimental corrections prevented all 284 additional disputed decisions while preserving both callback logs and all four evaluation replays.

**The 16:00 installation can proceed for qualification after the installer corrections. Keep the calibration row disabled until the applicable strategy and operational fixes are complete.**

RESULT: READY FOR DRILLS AFTER FIXES