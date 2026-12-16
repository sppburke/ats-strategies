# FastFunded50K v1 — first code review

**Approve the single diagnostic Analyzer check on the box. Withhold live approval.**

The fork implements the requested two-level preset correctly. I independently reproduced both historical chains, including all 90 payout rows across the candidate and control. The R124 §3.3 HIGH correction works as specified.

I found additional inherited accounting defects involving split executions, conflicting order evidence and initialization of a previously used funded account. None affected the supplied historical comparison. They matter before broader funded qualification.

All strategy line numbers below refer to [FastFunded50K.cs](FastFunded50K.cs).

## 1. Source and compilation verification

The reviewed source SHA-256 is

```text
3c613183867a1892c216c3e8fec55555da8ccc5991fd52f3b841e96726b25b27
```

It matches `compile_SHA256SUMS` and the source in the original offline compilation package exactly.

The v33 base matches `BASE.txt` and R124.

```text
f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd
```

The compilation receipt reports one file, zero errors, zero warnings, exit 0 and a 160,768-byte output assembly.

The separate `991E5B78…` hash in the receipt identifies the installed `NinjaTrader.Custom.dll` used as a compilation reference. I verified that interpretation against the compilation script. It does not establish the identity of a subsequently loaded FastFunded50K build.

I also compiled v1 alone and together with v33 against the supplied simulated services using Roslyn C# 7.3 with warnings treated as errors. Both succeeded.

### 1.1 Complete difference audit

The supplied unified diff matches the actual source difference across all 14 hunks. I independently applied the seven anchored replacements in memory and verified the remaining difference against the harness's `fork.diff`.

| V1 lines | Difference | Assessment |
|---|---|---|
| 1–6, 23–25 | Header, removal of evaluation summary, new class | Requested |
| 511 | Second risk fraction | Patch 1 |
| 596 | Strategy Name | Requested |
| 632–633 | Removed selector default assignments | Requested |
| 652–654 | DataLoaded build identifier and type | Requested |
| 660–661 | Preset validation and exception text | Patches 2–3 |
| 684 | Default Analyzer directory | Appropriate separation |
| 991 | Initial 7.5% risk fraction | Patch 4 |
| 994–995 | Locked 10% risk fraction | Patch 5 |
| 1018 | Risk fraction selected by floor lock | Patch 6 |
| 1105–1113 | Reused FPX rejection | Exact R124 correction |
| 2548 | Live state directory | Requested |
| 2665–2667 | Live build identifier and type | Requested |
| 4845 | Default export directory in property description | Corresponding documentation |
| 4888–4890 | Fixed private getters replacing both selectors | Requested |

Patch 7 changes the description of the subsequently removed `FundedVersion` property. Its absence from the finished source is correct.

The two changes extending beyond the six named account files are the default Analyzer directory at **684** and its displayed example at **4845**. Both are appropriate.

**No unexplained executable difference.** The order handling, connection handling, recovery, drills, two-request FPX ceiling and exhaustion notice remain inherited.

The evaluation description at 597 and evaluation wording at 4850 remain misleading. They were deliberately preserved under the brief's minimal-change requirement.

## 2. Independent historical reproduction

I verified all 76 checksums in `harness_ff1.zip`, the original v33 harness, the reference inputs and the raw MNQ archive.

I regenerated the binary bar stream from the local raw data. Its SHA-256 matched the archived input receipt.

I then independently ran:

- Both C# strategies through the supplied historical driver.
- The Python signal and funded reference models, including `chain_two()`.
- The supplied comparison logic and the stricter full-coverage comparison.
- The R124 scenarios, sizing checks and simulated startup/isolation checks.

Compilation products, generated bars, simulated filesystem operations and CSV exports were held in anonymous memory. I used the original strategy sources for the delivered-build tests.

### 2.1 Results

| Measure | FastFunded50K v1 | FastPass50K v33, preset 10 |
|---|---:|---:|
| Primary bars | 2,670,437 | 2,670,437 |
| Trading dates | 1,965 | 1,965 |
| Trades | **3,173** | **3,163** |
| Accounts | 1 | 1 |
| Payouts | **45** | **45** |
| Gross simulated payouts | **$110,612.00** | **$110,617.00** |
| Shared trade values | 38,076 | 37,956 |
| Shared payout values | 180 | 180 |
| Differences | **0** | **0** |
| Session-end cancellations | 10 | 10 |

The Python models independently regenerated the same reference values.

All 12 replay CSVs and 40 R124 scenario CSVs matched the archived receipts byte for byte. The six v10 replay CSVs also matched the original v33 harness.

### 2.2 Trade comparison

| Comparison | V11 | V10 |
|---|---:|---:|
| Matching entry timestamps | 3,173 | 3,163 |
| Only C# | 0 | 0 |
| Only reference | 0 | 0 |
| Side | 100% | 100% |
| Micros | 100% | 100% |
| Entry price | 100% | 100% |
| Exit time | 100% | 100% |
| Exit price | 100% | 100% |
| Strategy | 100% | 100% |
| Account | 100% | 100% |
| Balance after trade | 100% | 100% |
| Matching payout dates and amounts | 45/45 | 45/45 |

Exit reason, stop ticks, floor, payout account and post-payout balance also matched exactly.

The stricter comparison matters because `ref/compare_funded.py` truncates to the earlier final entry timestamp. The harness's additional comparison checks both complete tails, unique keys and row order.

### 2.3 Strict versus diagnostic completion

| Run | V11 | V10 |
|---|---|---|
| Strict through 2020-09-09 | COMPLETE, 441 trades | COMPLETE, 431 trades |
| Strict full | FAILED, 442 trades | FAILED, 432 trades |
| Diagnostic full | COMPLETE, 3,173 trades | COMPLETE, 3,163 trades |

Both strict full runs stopped after 466,963 bars with `Incomplete funded session on 2020-09-10`. Both withheld settlement.

The four diagnostic exceptions were exactly:

- September 10–11, 2020
- October 23, 2020
- August 29, 2025

**ANALYZER.md is accurate.** Its full-range success is diagnostic qualification. Strict full-range completion remains unestablished.

One reproducibility detail is that the review folder uses `FastPass50K_v33.cs` and omits `harness.zip`. The documented commands assume the implementation-folder layout. I located and hash-verified the original harness locally.

## 3. Preset 11 and accounting rules

### 3.1 Preset selection

The implementation at 984–1024 agrees with `ref/funded_two.py` at the reference settings.

| Setting | Verified value |
|---|---|
| Night Strategy 6 | Disabled |
| Open VORB | Enabled |
| Midday VBreak2 | Enabled |
| Stop shares | 30% open, 20% midday |
| Target | 2R, capped by native target |
| Risk below lock | 7.5% |
| Risk at or above lock | 10% |
| Minimum quantity | One affordable micro |
| Maximum quantity | 40 default |
| Daily profit entry cutoff | $300 |
| Daily loss cutoff | Disabled |
| Sizing margin | $100 |
| Stuck-room threshold | Below $400 at day rollover |
| Payout reserve | $2,000 |
| Payout buffer | $2,100 |

The threshold uses `floorRel >= FloorLock`, exactly as required. At the default settings, a closing profit of exactly $2,100 locks the floor at +$100.

V11 produced 413 trades below lock and 2,760 at lock. The first locked-floor trade entered on August 25, 2020 at 10:01 Chicago.

### 3.2 Boundary tests

I ran an additional 1,980 sizing combinations and 1,785 payout eligibility combinations against the delivered strategy.

The ordinary boundaries passed.

| Case | Observed |
|---|---|
| $2,000 room, 50-tick stop, below lock | 6 micros |
| Same room and stop, at lock | 8 micros |
| $126 room, 50-tick stop | No entry |
| $127 room, 50-tick stop | 1 micro |
| $299.50 daily profit | Entry eligible |
| $300 daily profit | Entry refused |
| Negative daily profit | No loss-cutoff refusal |
| $399.50 room at rollover | New account |
| $400 room at rollover | Existing account retained |
| $4,599.50 accumulated profit | Insufficient payout amount |
| $4,600 with qualifying cycle | $500 payout, $4,100 retained |
| Best day exactly 40% | Eligible |
| Best day over 40% | Ineligible |
| First and subsequent payout ceilings | $2,000 and $2,500 |

The floor ratchet, cycle reset and new-account reset also passed.

Two distinctions are intentional. The minimum-one rule can exceed the nominal percentage risk when a smaller quantity is impossible. The $300 rule prevents subsequent entries and allows a closing trade to take daily profit above $300.

## 4. Separation

### 4.1 Account files

**The normal state paths are independent.**

`PreparePaths()` at 2546–2554 constructs the root from `Globals.UserDataDir` and `FastFunded50K`.

| File | Relative name |
|---|---|
| Account record | `<stem>.txt` |
| Log | `<stem>.log` |
| Heartbeat | `<stem>.txt.heartbeat` |
| Instance lock | `<stem>.lock` |
| Manual switch | `<stem>.manual` |
| Exclusive gate | `<stem>.manual.gate` |

Temporary records and format-8 backups inherit the same root.

I reproduced the same-account isolation fixture. All six pre-existing FastPass files remained unchanged. The funded instance created its own record, recognized its own manual switch and latched HOLD.

The separate locks also mean that neither strategy prevents the other strategy from being enabled on the same account identity. They provide independent instance protection.

### 4.2 MEDIUM — Explicit Analyzer export paths defeat absolute file isolation

**Lines 681–692 and 4845–4846. Inherited.**

A nonempty `TradeLogPath` bypasses the default directory. The strategy opens it for replacement without checking the extension.

In the memory-backed filesystem, I supplied the sibling strategy's `DEMO1.manual` as the Analyzer export path. V1 created that file containing the trade CSV header.

Consequently, an incorrectly configured export can create the other strategy's manual switch or overwrite an available record, log or heartbeat. The supplied queue has no such override.

A small additional guard before line 688 would protect the normal state-file suffixes.

```csharp
if (!string.Equals(Path.GetExtension(path), ".csv",
        StringComparison.OrdinalIgnoreCase))
    throw new ArgumentException(
        "TradeLogPath must be a CSV file");
```

Apply the equivalent restriction to both strategies for reciprocal protection. For absolute directory isolation, also reject explicit exports into the sibling strategy's directory.

### 4.3 Log identification

The build identifiers are correct at 652 and 2665.

The inherited Output and chart labels still say `FastPass50K` at 678, 701, 740, 4802, 4811 and 4830.

I checked the local evening tools. The state reader and manual-switch scripts explicitly select the FastPass directory. The state evaluator requires evaluation mode, preset 10 and a FastPass build identifier.

The funded build line passed the shared log grammar without being classified as a trading or startup event. It did not match the FastPass build pattern.

**Directory-based evening checks remain separated.** Shared Output, chart labels and generic substring searches can still be ambiguous. Capture each Analyzer run separately and identify it by its exact build line and module.

### 4.4 Properties

The fixed getters at 4889–4890 have no setter or backing field.

I verified 27 remaining NinjaScript properties, with the original selectors absent. I also tested records containing evaluation mode and preset 10. Both were rejected.

`ProfitTarget`, `ShareNight`, `ShareOpen` and `ShareMidday` cannot select the evaluation engine or override the funded preset shares. Scheduled drills and cash-only calibration remain unavailable.

`FloorLock`, `TrailingDrawdown`, `MaxMicros` and `CostPerMicro` remain adjustable. Changing them can alter the economics while the strategy still identifies itself as preset 11. This is consistent with the brief's property-preservation requirement.

## 5. Funded defects and proposed corrections

The following additional cases were exercised against the delivered C# source using the offline callbacks. The proposed changes were tested separately in memory. No source files were changed.

### 5.1 R124 §3.3 — HIGH corrected, MEDIUM retained

**Lines 1101–1114 and 1778–1779.**

The requested guard is present exactly where specified.

| Final evidence, both directions | V33 preset 10 | V1 preset 11 |
|---|---|---|
| Cancelled FPX ID reused | Erroneous $500 | FAILED, $0 |
| Distinct silent retry | FAILED, $0 | FAILED, $0 |
| Distinct retry filled | COMPLETE, $500 | COMPLETE, $500 |
| Distinct retry Working inside call, filled afterward | COMPLETE, $500 | COMPLETE, $500 |
| Execution before managed return | FAILED, $0 | FAILED, $0 |

The HIGH correction is effective.

The remaining MEDIUM defect still produces `Unbound funded FPX`. It fails conservatively. Leave it unchanged for this check, as requested. If the installed Analyzer exhibits that ordering, a successor needs provisional binding and mandatory reconciliation with the returned order.

### 5.2 HIGH — Split-fill arithmetic changes payout eligibility and the day cap

**Lines 1786–1803, 2311–2328, 972–977 and 1003.**

`BacktestExecution()` computes profit by subtracting two execution-weighted averages and multiplying back by quantity. The divisions introduce rounding errors even when every execution is on a valid MNQ tick.

I reproduced both directions.

| Exact economics | V1 internal result | Consequence |
|---|---:|---|
| Three micros, $230 net, starting at $4,370 | $4,599.999999999993 | COMPLETE, $500 payout missed |
| Thirteen micros, $300 net | $299.99999999998545 | Additional entry authorized |

The first case used a 20,000 entry and long exit fills of two at 20,039.25 and one at 20,039.50. Gross profit was exactly $236.

The accumulated entry and exit values are already available. Replace line 2316 with:

```csharp
double pnl = pos * (exitValue - fundedEntryValue) * pv
           - filledQty * CostPerMicro;
```

Keep the average prices for CSV presentation.

The experimental correction restored the $500 payout and blocked the additional entry in both directions. It preserved every delivered replay CSV.

### 5.3 HIGH — A different entry identity can settle an unacknowledged submission

**Lines 899–923, 1087–1094, 1546–1547 and 1769–1779.**

The historical entry call discards the returned `Order`. Subsequent cancellation and execution recognition uses the entry name without establishing that the returned identity was accounted for.

I reproduced a payable final day followed by an entry submission with no acknowledgment. A different order object carrying the same signal and a different ID reported Cancelled 0.

V1 cleared `pen`, reported COMPLETE and paid $500. I also reproduced acceptance of a different-ID entry fill.

The historical entry should register the managed return, with the same identity requirements used for subsequent callbacks.

Replace 1093–1094 with:

```csharp
Order sent;
try
{
    sent = side > 0
        ? EnterLong(0, pN, entryName)
        : EnterShort(0, pN, entryName);
}
catch
{
    fundedRunFailed = true;
    throw;
}

if (sent == null || sent.Name != entryName ||
    sent.Instrument != Instrument ||
    !ExpectedAction(sent, true) || sent.Quantity != pN)
    FailFundedRun("Unconfirmed funded entry");

FundedOrderFor(sent, sent.OrderId, pN);
```

Inside the `found == null` block at 914, before creating a new row, add:

```csharp
if (order.Name == entryName &&
    fundedOrders.Exists(r => r.Name == entryName))
    FailFundedRun("Conflicting funded entry");
```

This allows a matching row created synchronously during submission and rejects a second independent identity for that entry.

### 5.4 HIGH — Contradictory historical order evidence can still authorize payout

**Lines 927–935, 946–962 and 1529–1544.**

The historical ledger accepts several inconsistent observations that the live drill machinery specifically treats as disputed.

I reproduced the following independently, long and short, using otherwise payable final-day evidence.

| Contradiction | V1 |
|---|---|
| Cancelled 0 FPX with nonzero average | COMPLETE, $500 |
| PartFilled 0 followed by Cancelled 0 | COMPLETE, $500 |
| Cancelled 1 of 1 with an execution | COMPLETE, $500 |
| Cancelled 0 callback followed by a returned object showing Filled 1 | COMPLETE, $500 |

These require inconsistent or incomplete callback evidence. They did not occur in the recorded replay.

Add before the existing evidence check at 1530:

```csharp
if ((filled == 0 &&
     (averageFillPrice != 0 ||
      orderState == OrderState.PartFilled)) ||
    (filled == quantity &&
     (orderState == OrderState.PartFilled ||
      orderState == OrderState.Cancelled ||
      orderState == OrderState.Rejected)))
    FailFundedRun("Conflicting funded fill count");
```

Before the settled-date shortcut at 951, reconcile retained order aliases against the terminal ledger.

```csharp
foreach (var row in fundedOrders)
    foreach (var a in row.Aliases)
        if (a.Filled > row.Reported ||
            (row.Reported == 0 &&
             a.AverageFillPrice != 0) ||
            (Terminal(a.OrderState) &&
             (a.OrderState != row.TerminalState ||
              a.Filled != row.Reported)))
            return false;
```

The experimental changes withheld all four disputed payments and retained the clean same-ID alias control.

### 5.5 HIGH consequence — Throwing FPX submission can escape the failure latch

**Lines 1104–1113 and 2325.**

If the managed exit throws, the code never reaches its return validation. A later protective fill can clear `pex` without creating an FPX ledger row.

I caught the simulated submission exception, delivered the protective target fill and completed the final bars. V1 reported COMPLETE and paid $500 in both directions.

This requires callback processing to continue following the exception. Actual installed behavior remains to be established.

Preserve the existing R124 identity guard and latch submission exceptions.

```csharp
Order sent;
int countBefore = fundedOrders.Count;
try
{
    sent = pos > 0
        ? ExitLong(0, q, "FPX", entryName)
        : ExitShort(0, q, "FPX", entryName);
}
catch
{
    fundedRunFailed = true;
    throw;
}
```

Retain the existing validation and binding immediately afterward.

### 5.6 MEDIUM — Legitimate partial entry cancellation fails conservatively

**Lines 935, 1546–1547, 1775–1777 and 2306.**

For a three-micro entry, I filled one micro, cancelled the remainder with cumulative fill one and delivered the corresponding one-micro target.

The entry remains pending because cancellation clears `pen` only for zero fills. The actual close is rejected as `Ambiguous historical partial fill`.

After establishing entry identity under §5.3, add to `CheckFundedSettlement()` after its existing settlement and average checks:

```csharp
if (item.Name == entryName &&
    item.Quantity == pN &&
    item.TerminalState == OrderState.Cancelled &&
    item.Executed > 0)
    pen = false;
```

The experimental correction settled this case correctly. More complicated partial-fill permutations still need qualification.

### 5.7 HIGH for used-account startup — Missing daily history can bypass funded restrictions

**Lines 2778–2783, 3251–3275 and 3299–3330. Live simulation path only.**

A first startup with no record and an explicit floor override can initialize an already-used account with `dayPnl=0`. `BeginDay()` also skips the new-day stuck-room decision on that first initialization.

I reproduced these simulated startup outcomes.

| Initial condition | V1 |
|---|---|
| $300 profit already earned today, floor override $48,000 | New entry accepted |
| $350 room remaining, explicit floor override | New entry accepted |
| Saved same-day record with $300 daily profit | Entry correctly refused |
| Valid next-day rollover | Daily profit reset correctly |

The missing record cannot determine which portion of accumulated profit belongs to today.

A conservative correction is to require reconciled state for used-account initialization. Replace the condition at 3308 with:

```csharp
if (first && (Math.Abs(real) > 0.005 ||
              FloorOverride > 0 ||
              AccountStartBalance == 0))
{
    Hold("funded startup requires reconciled balance, floor and daily history");
    return false;
}
```

This deliberately restricts automatic initialization using the current balance or an override. A verified state-import procedure would be preferable if those startup options must remain supported.

Live payout handling itself is informational at 3334–3336. It does not calculate or authorize automatic payouts. A simulated external balance adjustment requires reconciliation.

### 5.8 Additional funded validation gaps

| Severity | Lines | Reproduced condition | Small correction |
|---|---|---|---|
| MEDIUM | 1753–1774 | An off-tick execution and a same-day exit timestamp preceding entry both reached COMPLETE | Reject `price % TickSize != 0` and closing `time < entryTime` |
| MEDIUM | 785–790, 738–739 | A secondary bar early on the final date satisfied the secondary-date test despite missing the remaining secondary bars | Retain the final secondary Chicago timestamp and require equality with `sessionEnd` if full secondary closure is required |
| HIGH under nonreference settings | 970–977 | `TrailingDrawdown=400`, `FloorLock=5000` allowed a $500 payout leaving $4,100 against a $4,200 floor | Require `amt >= PayoutMin && x - amt > floorRel` |

The last finding cannot occur with the reference floor lock of +$100. The fixed payout buffer is safe under those defaults.

I tested the combined experimental corrections in memory. All original v1 replay and R124 scenario CSVs remained byte-identical. These corrections have not been compiled against the installed NinjaTrader assemblies.

## 6. Analyzer queue

**[queue_fastfunded50k_v1.json](queue_fastfunded50k_v1.json) is a valid single diagnostic job.**

| Setting | Verified |
|---|---|
| Strategy | FastFunded50K |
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

Every requested parameter exists. The Boolean mapping and required-parameter list are correct. Neither removed selector appears.

Two operational details deserve attention.

1. The raw queue omits `capture_output`. The local runner saves NinjaScript Output when that field is enabled. Enable it for the actual attempt or capture Output separately.
2. The existing `install_1216.sh` FastPass wrapper requires an explicit `TradeLogPath`, and `check_meta.py` expects FastPass identifiers. The v1 job is valid for the general runner, but those evaluation-specific wrappers require adaptation before reuse.

For the box comparison, require fresh CSVs, effective reference settings, the correct loaded module, successful callbacks and the completion message:

```text
FastFunded50K v1, module <GUID>, Calculate=OnBarClose
```

```text
FastPass50K: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True
```

The exception flag may differ if the installed history contains additional session closes. Reconcile the actual exception markers.

Reject any callback exception, `Unbound funded FPX`, `Reused funded FPX`, missing completion or unmatched trade/payout row. A COMPLETE message alone is insufficient.

## 7. Required v34 work before live use

FastFunded50K must absorb the applicable corrections from [R124 §2](reviews/R124_code_review_v33.md).

| R124 section | Required correction |
|---|---|
| 2.1 | Permanently latch failed post-startup connectivity observations, including getter failures |
| 2.2 | Refresh protective prices, cash, exposure, closing evidence and connectivity before FPX dispatch |
| 2.3 | Recheck entry-fill evidence before cancellation |
| 2.4 | Retain disputed identities on older managed entry references |
| 2.5 | Retain disputes on earlier FPX references shared with the account |
| 2.6 | Require independent protective evidence after identity, OCO, quantity or price disputes |
| 2.7 A | Retain foreign exposure observed during capture |
| 2.7 B | Include historical order IDs and OCO identities attached to executions |
| 2.7 C | Retain original historical execution references and detect detached amendments |
| 2.8 A–B | Separate historical-fee inspection from final order and execution inspection |
| 2.8 C–D | Refresh entry authorization and verified cash/commission commitment |

There is an important integration qualification. Many R124 protections are specifically gated by `pType == 4`, while funded trading uses types 2 and 3. Porting those corrections without assessing their applicability to ordinary funded entries would leave substantial gaps.

R124 §2.9's multiple fills, multiple protective pairs, partial FPX, concurrency, reconnection and competing-execution cases also remain material for a strategy capable of sizing up to 40 micros.

The inherited two-request FPX ceiling remains intact at 4284–4287, with the exhaustion notice at 1690–1692.

## Conclusion

The requested fork is faithful, the preset is correct at the reference settings, the compilation source matches, and the reported diagnostic comparison is independently reproducible.

The additional defects warrant correction before unrestricted funded accounting qualification and live use. The specified box comparison remains worthwhile on the exact reviewed build, particularly to determine installed callback ordering and compare actual Analyzer fills against the reference.

I worked read-only, offline and without other agents. No workspace files were changed. No installed NinjaTrader run or live operation was performed.

**RESULT: READY FOR THE ANALYZER CHECK**