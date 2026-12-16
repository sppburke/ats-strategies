# R87 — FastPass50K v10 seventh live-mode review

**I would proceed with the offline, flat-account and supervised one-micro calibration work. I would postpone deliberate exposed order failures, interrupted trades and full-size operation. Funded mode remains unqualified.**

V10 fixes the original disappearing-FPX case, removes the unsafe automatic reconnect restoration, detects commission amendments during active trades and closes the local recovery-marker replacement race.

I found three new live regressions, additional gaps in the replacement logic and two funded historical accounting weaknesses. I reproduced the principal findings in an independent, in-memory C# callback harness.

## 1. Verification

I worked read-only and offline, without other agents. No strategy, settings, account or project files were changed.

| Evidence | Result |
|---|---|
| SHA-256 of `FastPass50K_v10.cs` | `6c94e3226ff252db85a7482191e210e807d3b7d4e78747ab47a82efc08a8c725` |
| Compiler-input `compile_SHA256SUMS` | **Exact match** |
| Implementation, archived I87 and compiler staging copies | Exact matches |
| NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| Supplied v9-to-v10 diff | Matches regenerated diff, excluding filename headers |
| V9 and v10 public properties | All 27 identical, including metadata, order and defaults |
| State reader and writer | Same 17 keys |

The `1B10BD7E…` digest is the installed DLL, as stated. The supplied receipt supersedes the earlier compilation limitations in `CHANGES.md` and `ANALYZER.md`. It establishes successful compilation against the installed assemblies. Installation and execution of v10 in NinjaTrader remain separate checks.

### Independent tests performed

I compiled the strategy in memory with Roslyn in C# 7.3 mode, using simulated NT objects, account collections and callback delivery. I substituted memory streams for persistent output and instrumented the commit point for the concurrency tests.

I also independently replayed the historical C# strategy and Python reference against the project's local MNQ minute data.

| Test | Result |
|---|---|
| Fresh Python evaluation against installed v3 | 3,853 trades, zero differing fields |
| Independent C# v10 evaluation replay | 3,853 trades, exact CSV match |
| C# v10 evaluation with extreme drill settings | Exact match |
| Stable-bracket callback permutations | 360 tested, zero competing FPX orders |
| R86 disappearing Filled FPX | Passed |
| R86 conflicting OCO identifiers | Passed |
| R86 cancellation versus rejection | Passed |
| Corrected duplicate, mutable and replaced execution fees | All blocked retirement |
| Cash, disconnect, termination and fee conflict before final commit | All preserved the recovery marker |
| Strict funded historical replay | Failed on 10 September 2020 |
| Separate funded settlement comparison | All four presets matched, subject to §4 below |

The implementer's original 3,928-check harness is unavailable. These are independent tests of the relevant behavior. They do not establish actual NT adapter timing, broker behavior or filesystem durability.

All C# line references below refer to `FastPass50K_v10.cs`.

---

## 2. Disposition of R86

The blocking column concerns the affected exposed failure drills. A funded-only blocker does not prevent an evaluation calibration trade.

### R86 section 8

| # | Requirement | V10 disposition | Blocks drills? |
|---|---|---|---|
| 1 | Preserve contradictory and disappearing order evidence | **Partly.** Original FPX scenario fixed at 2144–2187 and 2195–2341. A partial cancellation followed by contradictory Working evidence can still permit a retry. | **Yes** |
| 2 | Proven identities for temporary and amended orders | **Partly.** Close identities use established references and IDs. Entry identity still depends on a mutable ID. The new terminal FPX filter also collides across restarts. | **Yes** |
| 3 | Account-visible entry cancellation and terminal conflicts | **Partly.** Manual intervention alarm, duplicate detection and exact terminal checks implemented. New partial-entry cancellation regression and false ownership loss remain. | **Yes** |
| 4 | Trustworthy reconnect synchronization and interrupted-entry intent | **Done for the conservative manual-recovery solution.** No automatic restoration. Pending intention is retained. Actual provider replay remains unverified. | **Yes** for exposed interruption |
| 5 | Corrected commissions and final cash | **Partly.** Active-trade amendments detected. Idle amendments, zero-net ordering, zero-fill contradictions and provider finality remain. | **Yes** |
| 6 | Final recovery-marker commit race | **Done locally.** Lines 1747–1765 serialize replacement with the relevant worker publishers. | No for the original race |
| 7 | Chain warning and session-close handling | **Partly.** Chain startup interaction fixed. Overdue alarm added. Handoff can still be missed before a clock reversal. | **Yes** for abnormal session-close tests |
| 8 | Actual NT evaluation regression | **Not completed.** Compilation and independent offline C# regression passed. Actual v10 Analyzer execution is outstanding. | **Yes** before exposed failure qualification |

### Individual R86 findings

| R86 | V10 disposition and evidence | Blocks drills? |
|---|---|---|
| 3.1 | **Partly.** Frozen observations and the independent FPX veto work for the original case. A delayed partial execution exposes another hole. | **Yes** |
| 3.2 | **Done for closing-order OCO identity.** Lines 1124–1167, 2176–2186. A separate B sharing A's OCO remained unresolved after B disappeared and its object was mutated. | No for the original case |
| 3.3 | **Partly.** Lines 2222–2239 and 2286–2288 correctly distinguish an account row from a managed handle. I observed zero cancellations before proof and one afterward. The broader cancellation veto is excessive. | **Yes** |
| 3.4 | **Done for manual recovery.** Lines 1186–1190 and 2667–2745. An interrupted entry retained `exitWanted` after filling. Neither cash nor fresh-looking callbacks restored authority. | Exposed interruption remains restricted |
| 4.1 | **Partly.** Changed fees block `CommitReady()` at 1904–1912. An in-place amendment during idle time can escape the next-entry gate. | **Yes** |
| 4.3 | **Done locally.** Both locks were held at replacement. All four pre-lock event injections blocked it. Actual storage latency remains to be measured. | No for original defect |
| 4.4 | **Partly.** Exact terminal entry state retained, rejection handled before retired-order return. A stale nonterminal snapshot can now permanently invalidate otherwise recovered ownership. | **Yes** |
| 4.5 A | **Done.** Lines 358–364 return after `Print`, before creating live persistence artifacts. | No |
| 4.5 B | **Not completed operationally.** Legacy refusal and format-9 recovery fencing remain correct. The existing rehearsal state still needs reconciled migration or an explicitly authorized demo reset. | **Yes** on the existing DEMO |
| 5.1 | **Done for the specified installation.** Lines 712–749 and 870–876 enforce the exact account, connection and one-micro drill. Independent Simulation verification is still required. | No on verified DEMO |
| 5.2 | **Partly.** Configuration, cutoffs, overdue warning and session deadline retained. The handoff latch is conditional on reaching specific exit code. | **Yes** for abnormal timing |
| 5.3 | **Done.** Distinct fault logging, dispatcher time and completed-audit time remain implemented. | No |
| 6.2 | **Done for the original rollover and upper-bound defects.** Lines 435–440, 485–494 and 552–560. Missing final or entire sessions still require an external completion check. | Funded qualification only |
| 6.3 | **Partly.** The historical position callback fixes the original late-flat example. A subsequent order callback can overwrite contradictory position evidence. | Funded qualification only |
| 6.4 | **Done for the specified partial-close examples.** Closing three of four retained the reservation. Closing four or five failed before resetting it. Additional entry-overfill validation is needed. | Funded qualification only |

I accept preset 10 as an intentional owner-selected configuration. Its documentation at lines 585–590 accurately distinguishes the selected economics from the strict screening winner. I would leave it unchanged pending the owner's 15 December decision.

---

## 3. Live defects and proposed C# 7.3 patches

The following patches are integration proposals. I tested the principal changes together in memory, including the historical replay. They have not been compiled as a patched strategy against the installed NT assemblies.

### 3.1 HIGH — A previous instance's FPX can destroy current ownership

**New in v10. Lines 108, 2200–2203, 2241–2245 and 2493.**

`exitAttempt` starts at zero on each strategy instance. The first authored exit is consequently named `FPX1` again after restart.

The new terminal-order selection includes this expression:

```csharp
!c.Bracket && c.Name == o.Name &&
c.Name != "Exit on session close"
```

It selects an old terminal `FPX1` even when it belongs to a different entry signal. The subsequent signal validation calls `LoseOwnership()`.

I reproduced this with a previous instance's Filled FPX1, a new protected long, and a genuine working FPX1 that subsequently cancelled.

| Version | Ownership lost | Exit calls after retry became eligible |
|---|---:|---:|
| V9 | No | 2 |
| V10 | **Yes** | **1** |
| Patched v10 | No | 2 |

The current order can therefore lose its retry and retirement authority merely because NT retains earlier terminal order history.

**Patch:** give each live exit a globally distinguishable name using the already unique entry signal.

```csharp
CloseState sent = new CloseState
{
    Name = "FPX" + (++exitAttempt).ToString(Inv)
           + "_" + entryName,
    Requested = remaining
};
```

Update the corresponding diagnostic at line 2483. Preserve the historical `"FPX"` literal at 696–697.

This matters particularly when restarting after a calibration trade.

### 3.2 HIGH — Ordinary entry snapshot lag causes permanent ownership loss

**New in v10. Lines 2144–2157, 2207–2208 and 2232–2236.**

I reproduced this one-micro sequence.

1. The strategy receives Filled 1.
2. Its execution has not arrived, so the terminal observation is retained.
3. The account's separate order object still reports Working 0.
4. The execution arrives and all three position views agree.
5. The account row subsequently catches up to Filled 1.
6. The correct stop and target are working.
7. A timed exit is requested.

V10 permanently loses ownership at step 4. Even after every view agrees, the timed exit is suppressed.

| Version | Permanent ownership loss | Timed exit requested |
|---|---:|---:|
| V9 | No | Yes |
| V10 | **Yes** | **No** |
| Patched v10 | No | Yes |

The issue is treating every later nonterminal observation as an irreconcilable terminal contradiction.

Preserve an indefinite veto while the snapshots disagree. Allow an authoritative matching refresh to resolve ordinary lag.

Replace the conflict test in `ObserveUnbound()`:

```csharp
if (Terminal(prior.State) &&
    (item.Filled > prior.Filled ||
     (Terminal(item.State) &&
      (prior.State != item.State ||
       prior.Filled != item.Filled))))
{
    LoseOwnership("conflicting terminal observation "
                  + prior.Name + " " + prior.Id);
}
```

Combine this with the refresh requirements in the next finding.

A disappearing Working row without a matching refresh continued to block submission in my patched test.

### 3.3 BLOCKER — A Working FPX observation can be forgotten during partial settlement

**Residual R86 3.1 defect. Lines 1191–1196, 2271–2284 and 2313.**

The new pending-FPX branch still skips some relevant contradictory evidence.

I reproduced the following sequence.

| Step | Event |
|---|---|
| 1 | Own two micros and request FPX1 for two. |
| 2 | Strategy reports FPX1 Cancelled, one filled. Its execution is delayed. |
| 3 | The account reports the same FPX1 as Working, zero filled. |
| 4 | That account row disappears. |
| 5 | The delayed closing execution arrives. One micro remains. |
| 6 | The refusal interval expires and the remaining protection agrees. |

V10 submitted FPX2. The contradictory Working observation was gone.

The source records a nonterminal refresh requirement only when `match.Settled` is already true. Here the terminal callback has arrived but settlement is waiting for the execution.

This is a genuine competing-exit risk if the Working observation represented a still-executable remainder.

**Patch:** capture nonterminal evidence following a terminal report before the pending-FPX shortcut.

```csharp
if (match.TerminalQty >= 0 && !Terminal(item.State))
    ObserveUnbound(item, true);

if (match == attempt && pex)
    continue;
```

In `ObservationResolved()` require actual settlement for that refresh:

```csharp
return found != null &&
    (!item.RequireRefresh ||
     (found.Settled && visible.Contains(found))) &&
    found.Executed >= item.Filled &&
    (!Terminal(item.State) ||
     (found.Settled && found.State == item.State &&
      found.Executed == item.Filled));
```

Apply the same principle to entries at 2232–2236:

```csharp
if (!entryVisible || item.Filled > filledQty ||
    ((Terminal(item.State) || entryTerminalState.HasValue)
     && !EntrySettled(item.State, item.Filled)))
{
    ObserveUnbound(item,
        entryTerminalState.HasValue && !Terminal(item.State));
    wait = "entry snapshot pending " + item.State;
}
```

The patched test retained the observation and made exactly one exit call.

### 3.4 HIGH — A verified partially filled entry can escape cancellation

**New in v10. Lines 1201–1203, 2232–2238 and 2571–2575.**

The new cancellation condition rejects every retained entry observation.

```csharp
unbound.Exists(a => a.Name == entryName)
```

Consider a verified managed entry for ten contracts. The account and strategy order report four filled, but the execution callback for those four is delayed.

At the cutoff, there are six potentially fillable contracts. V10 retains the observation because its fill count exceeds the execution ledger. That same observation then suppresses cancellation.

I reproduced one cancellation request in v9 and zero in v10.

Preserve the observation as a veto against liquidation and retirement. Permit cancellation of a proven working remainder when its identity, action and requested quantity are established.

Replace the blanket veto with a narrower check, using the identity helper below.

```csharp
if (unbound.Exists(a => a.Name == entryName &&
    (!KnownEntry(a.Order, a.Id) || a.RequireRefresh ||
     (a.State != OrderState.Working &&
      a.State != OrderState.Accepted &&
      a.State != OrderState.PartFilled))))
{
    Hold("verify fills and cancel remainder manually now "
         + entryName);
    return;
}
```

Keep the remaining existing managed-handle, platform, connection, action and quantity checks.

My patched test requested cancellation once while preserving the unresolved execution evidence.

### 3.5 HIGH — Entry identity can be established by silent object mutation

**Residual identity defect. Lines 1119–1122, 2168–2174 and 2224–2225.**

Closing orders now have captured strategy aliases. Entries still compare observations against the current value of `entryOrder.OrderId`.

My test produced this sequence:

- An account-only Working entry B appeared and disappeared.
- A distinct managed object A reported Cancelled 0.
- The strategy correctly retained B initially.
- A's mutable `OrderId` changed silently to B, without another callback.
- V10 cleared the recovery marker.

That final mutation did not establish a strategy-confirmed alias.

Give entries their own captured identities.

```csharp
private readonly HashSet<string> entryIds =
    new HashSet<string>(StringComparer.Ordinal);

private bool KnownEntry(Order o, string id)
{
    return object.ReferenceEquals(entryOrder, o) ||
        (!string.IsNullOrEmpty(id) && entryIds.Contains(id));
}

private void BindEntry(Order o)
{
    entryOrder = o;
    if (o != null && !string.IsNullOrEmpty(o.OrderId))
        entryIds.Add(o.OrderId);
}
```

Clear `entryIds` at the beginning of a reservation. Use `BindEntry()` for accepted managed returns, order callbacks and execution callbacks. Replace the mutable-ID comparisons in entry validation and observation resolution with `KnownEntry()`.

Account observations must never add aliases.

The patched test retained B and refused clean retirement.

### 3.6 HIGH — A commission correction during idle time can precede another entry

**Gap in the new commission implementation. Lines 844, 1875–1897 and 2529–2546.**

`CheckCommissions()` correctly handles the three active-trade correction cases I tested.

The idle branch of `LiveWatch()` returns before calling it.

I completed a trade, confirmed cash and retired its marker. I then amended the existing execution's commission in place, leaving the displayed cash temporarily unchanged. A subsequent scheduled drill submitted another entry.

The correction was already observable before that submission.

Add the existing check to idle supervision and repeat it immediately before managed submission.

```csharp
// Idle LiveWatch, after checking for unexpected exposure.
CheckCommissions();
if (feeConflict) return;
```

```csharp
// SubmitLive, before the final DrillAllowed check.
CheckCommissions();
if (feeConflict || held) return;
```

Remove the unconditional `feeConflict = false` at line 844. A detected correction should require reconciliation of the instance.

Preserve the existing exception handling and exposure supervision. The patched test submitted zero subsequent entries.

A correction first arriving after a durable commit remains a provider-finality issue. No local check can eliminate that possibility.

### 3.7 HIGH — The zero-net improvement still accepts a stale baseline refresh

**Lines 1783–1794 and 1924–1930.**

The new movement requirement establishes that cash moved at some point after reservation. It does not establish when cash returned.

This sequence still retired in my test:

| Event | Cash |
|---|---:|
| Starting cash | $50,000.00 |
| Entry posting | $49,999.50 |
| Return to baseline before final execution | $50,000.00 |
| Final execution | — |
| Unchanged refresh | $50,000.00 |

The unchanged refresh qualifies even though the return occurred earlier.

Track the transition back to baseline.

```csharp
private long cashReturnSequence;
```

Inside `CashUpdate()`, before replacing `eventCash`:

```csharp
if (cashMovedSequence > preSequence &&
    ValidCash(eventCash) &&
    Math.Abs(eventCash - preCash) > 0.005 &&
    ValidCash(value) &&
    Math.Abs(value - preCash) <= 0.005)
{
    cashReturnSequence = cashSequence + 1;
}
```

Capture `cashReturnSequence` under the existing cash lock in `ConfirmTrade()`. For a zero-net trade require:

```csharp
if (Math.Abs(expectedNetCash - preCash) <= 0.005 &&
    returned <= executionSequence)
    return;
```

My patched tests rejected the stale refresh and accepted a genuine post-execution return following an entry-side debit.

#### Related inherited zero-fill defect

A Cancelled 0 entry can retire when `Account.Get()` remains at $50,000 while the latest cash event says $49,999. I reproduced that on both versions.

Add a zero-fill contradiction check:

```csharp
if (filledQty == 0 &&
    (moved > preSequence ||
     (sequence > preSequence &&
      (!ValidCash(update) ||
       Math.Abs(update - cash) > 0.005))))
    return;
```

Both cases still require provider-specific cash calibration.

### 3.8 HIGH — Session-close handoff is not always latched

**Lines 2455–2460, 2476–2481 and 2537–2544.**

The overdue warning works when known exposure survives the actual session end.

The earlier platform handoff is recorded only when execution reaches `PlatformWindow()` inside `TrySubmitExit()`.

I tested a target in `CancelPending` during the 30-second platform window. The order transition prevented the strategy from reaching `PlatformWindow()`. The clock subsequently moved back outside that window and the target returned to Working.

V10 submitted an authored exit.

The implementer's clock-reversal claim therefore depends on which path originally established the latch.

Call the existing method unconditionally on every active audit.

```csharp
// LiveWatch, before ApplyExecutions and any order veto.
PlatformWindow();
ApplyExecutions();
```

Keep the independent overdue-position alarm and all existing platform recovery checks.

The patched sequence submitted no authored exit.

### 3.9 Protection removal remains deliberately restricted

**Lines 2118–2141, 2309–2341 and 2362–2453.**

V10 retains the conservative sibling rule.

| Situation | Expected behavior |
|---|---|
| Cancelled stop, Working target | No FPX, eventual HOLD |
| Both legs confirmed Cancelled with established OCO | Emergency exit can become eligible |
| Missing or ambiguous OCO | Continued veto |
| Existing pending FPX | Independent protection supervision, no second FPX |
| Active partial stop or target | Continued closing-order veto |

I confirmed the cancelled-stop/working-target veto.

R83 drill 11 expects coordinated automatic liquidation. Cancelling only the stop cannot be treated as a test that is guaranteed to finish flat automatically. The operator needs an independent recovery procedure, including reconciliation of the surviving target.

---

## 4. BacktestChain and Analyzer regression

### 4.1 Evaluation

**I found no material change to the supported evaluation trading path.**

I compared the v9 and v10 source blocks directly and examined the installed v3 evaluation implementation.

| Chain-reachable change | Evaluation effect |
|---|---|
| Private fields and observation classes, 92–180 | Storage initialization only |
| Realtime refusal, 358–364 | Historical evaluation unaffected |
| Termination locking, 383–407 | Same evaluation writer closure |
| Secondary-series range check, 435–440 | Skipped when `Funded=false` |
| Primary session-end evidence, 474–479 | Funded only |
| Day settlement changes, 487–494, 552–560 | Funded only |
| Preset provenance, 585–587 | Comment only |
| New position callback, 992–1006 | Returns without changing evaluation state |
| Historical partial-close guard, 1015–1023 | Funded only |
| Connection callback changes, 2667 onward | Immediate chain-mode return |

The double stochastic, historical clock, defaults, Configure, DataLoaded, entry sizing, historical exits, historical execution accounting, Strategy 6, VORB, VBreak2 and property region are unchanged from v9.

My C# replay processed **2,670,437 observed primary bars over 1,965 dates**. I used the twin's fill conventions, including delayed secondary closes and gap-limit handling.

| Evaluation result | Trades | Accounts | Passes | Differing CSV fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| Fresh Python | 3,853 | 2,368 | 958 | 0 |
| C# v10 baseline | 3,853 | 2,368 | 958 | 0 |
| C# v10 extreme settings | 3,853 | 2,368 | 958 | 0 |
| Proposed fixes, both C# runs | 3,853 | 2,368 | 958 | 0 |

The normalized reference CSV SHA-256 is:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The final row opens 8 December 2026 at 09:48 and closes at 11:16, account 2,368, balance −$618.00, yardstick 508.6250.

**Actual NT regression still required.** Use the archived configuration with MNQ 12-26, one-minute Last, instrument trading hours, Standard fills, zero slippage, limit-on-touch disabled, 5 May 2019 through 8 December 2026, `ChainStart=2019-11-25`, `ProfitTarget=3000`, `MaxMicros=40`.

Repeat with extreme drill settings populated.

Compare the complete ordered files, all 14 fields and the tail. The parent comparison scripts truncate to the earlier last entry time and can conceal missing rows.

### 4.2 Does the missing session-end bar make funded comparison impossible?

**For an unmodified full-range v10 run on the available raw history, yes. For a meaningful comparison of the funded algorithms, no.**

I independently reproduced the failure.

V10 now requires exact equality between the last observed primary timestamp and the actual session-end timestamp before authorizing in-range settlement. It checks this on rollover even when the preceding account is already dead.

The raw MNQ cache contains these irregular dates.

| Trading date | Last bar CT | Observed minutes | Cash-session minutes |
|---|---|---:|---:|
| 10 Sep 2020 | 15:52 | 1,127 | 388 |
| 11 Sep 2020 | 15:52 | 1,358 | 390 |
| 23 Oct 2020 | 04:49 | 695 | 0 |
| 29 Aug 2025 | 19:01 the preceding evening | 121 | 0 |

The cache does not include the installed NT trading-hours calendar. I used the ordinary 16:00 end and the same candidate shortened-session times described in `ANALYZER.md`. Actual calendar verification remains necessary.

The first strict failure was **10 September 2020**, exactly as reported.

There is a further data-quality issue. The cache contains only **62 minutes on 23 January 2026**, yet it includes the 16:00 bar. V10's endpoint test accepts that date.

An endpoint check establishes that the endpoint exists. Interior completeness requires separate inspection.

#### What happens if the irregular dates are retained?

I ran two additional comparisons.

**First, a strict prefix ending 9 September 2020.** No session exceptions were allowed.

**Second, a diagnostic full-range replay.** I retained all original observed bars and allowed settlement on the four identified dates only after confirming the internal position, strategy position, entry/exit quantities and pending instructions were clear. I supplied no synthetic bars.

| Preset | Strict prefix trades | Full diagnostic trades | Payouts | Differences against Python |
|---|---:|---:|---:|---:|
| 0 | 315 | 3,109 | 31 | 0 |
| 1 | 315 | 3,109 | 31 | 0 |
| 5 | 318 | 1,972 | 38 | 0 |
| 10 | 431 | 3,163 | 45 | 0 |

I also freshly ran `funded.py` with the explicit C# preset parameters. Its `VERSIONS` dictionary remains empty. The fresh calculations matched the archived reference trades and payouts.

These results establish that the funded economics can be compared successfully. They do not qualify the incomplete history.

#### Safe treatment of an incomplete day

I recommend three distinct treatments.

1. **Qualification runs should remain strict.** Verify the installed trading-hours calendar, investigate the missing minutes and repair the historical source where possible. Regenerate both references from the same repaired data.

2. **Diagnostic parity runs may permit explicitly documented exceptions.** Require an identified date, subsequent trading-date evidence, verified flatness, no outstanding orders or executions, and a recorded explanation. Settle once and retain all original observed bars. Mark the resulting run as containing historical-data exceptions.

3. **An unresolved position or pending instruction across a data gap invalidates the run.** `funded.py` can close at the last observed price in `walk()` at line 50. That convention should not silently establish a verified NT fill.

Do not automatically redefine every last available bar as the session end. Do not silently discard an incomplete day, either. The first September date contains four funded trades under preset 0, and dropping it changes subsequent balances and sizing.

Do not insert synthetic tradable minute bars merely to satisfy the equality test. Such bars can change fills, indicator history, secondary aggregation and subsequent signals.

The implementer's synthetic-endpoint fixture is useful economic evidence. My separate replay reaches the same totals without adding those bars.

### 4.3 HIGH — Final funded position evidence can be overwritten

**Lines 546–550, 914, 992–1001 and 1025.**

The new `OnPositionUpdate()` handles the original late-flat case correctly.

I reproduced the five-day fixture and obtained one $500 payout, leaving $2,100. Teardown-only flatness earned nothing.

There is a converse failure.

1. The final historical position has qualified as flat.
2. A historical position callback reports Long 1 while the `Position` property still reads Flat.
3. Line 999 correctly invalidates completion.
4. An unrelated cancellation callback invokes `ObserveFundedCompletion()`.
5. That method rereads the stale flat property and restores completion.

My test then paid $500.

Retain the latest historical position callback's nonflat evidence until a subsequent flat position callback supersedes it.

```csharp
private bool lastFundedNonflat;
```

In the chain branch of `OnPositionUpdate()`:

```csharp
if (Funded && State == State.Historical)
{
    lastFundedNonflat =
        marketPosition != MarketPosition.Flat ||
        quantity != 0;

    if (fundedLastBar)
        ObserveFundedCompletion();
}
```

Require `!lastFundedNonflat` in `ObserveFundedCompletion()` and in the historical position test in `TrySettleFundedDay()`.

The patched test withheld the incorrect payout. Normal historical replay remained identical.

### 4.4 HIGH — Historical entry overfills remain unvalidated

**Inherited limitation in the newly guarded funded path. Lines 1015–1026 and 1243–1278.**

The new guard correctly rejects the R86 cases involving an exit exhausting an incomplete entry.

It does not reject an extra entry execution after the requested quantity has filled.

I supplied ten executions' worth of entry quantity, followed by one additional contract, then closed eleven. Funded accounting accepted the trade and settled the day with $418 profit.

Add a funded-only reservation check before `BacktestExecution()`:

```csharp
if (Funded && State == State.Historical &&
    (o == null || quantity <= 0 ||
     (o.Name == entryName
        ? (!pen || quantity > pN - filledQty)
        : pos == 0)))
{
    FailFundedRun("Unreserved funded fill");
}
```

Keep the existing partial-close guard.

Historical cancellation after a genuine partial entry also remains conservatively unsupported. The current `pen` flag can remain set even if the unfilled remainder was legitimately cancelled.

I would leave the verified evaluation handler unchanged.

### 4.5 Funded termination and the existing Analyzer queues

An incomplete **intermediate** session throws at rollover. An incomplete **final** session generally prints a warning and withholds the payout at 393–397. It does not necessarily mark the run failed. A dead account can bypass that warning entirely.

Require affirmative range-completion evidence before accepting either CSV as a qualification result.

I also inspected the local 15 December installation workflow.

- Both existing funded queue files omit `FundedEndDate`.
- The installation script runs funded presets 0 and 10 only.
- The comparison scripts do not enforce complete ordered-file equality.

Set `FundedEndDate="2026-12-08"` explicitly and require it to be applied. Run all four presets. Verify the final primary and secondary trading dates, including any evening bars belonging to 9 December.

The current reference has no payout on 8 December. An omitted final settlement can therefore escape a payout-CSV comparison. Retain the separate five-day final-payout fixture.

**Funded verdict — NOT QUALIFIED.**

The intentional preset-10 economics can remain. Outstanding requirements include actual NT comparisons, qualified history, final callback evidence, rejected ambiguous fills, funded cap persistence through recovery, and intended-provider cash and execution behavior.

---

## 5. All nineteen R83 drills

These verdicts apply to **unmodified v10**, with the restrictions shown. An intentionally injected failure remains confined to the harness unless expressly allowed below.

| # | R83 drill | Verdict | Permitted scope |
|---|---|---|---|
| 1 | Compile and reproduce evaluation | **Proceed** | Compilation accepted. Run actual NT baseline and extreme-settings regressions across all 3,853 rows. |
| 2 | Mode barrier and normal startup | **Proceed** | Empty disposable Simulation account, empty drill schedule. Verify chain refusal, correct live startup and legacy-state refusal. |
| 3 | Timer lifecycle | **Proceed** | Flat account, repeated enable/disable, no bars, dispatch failures and obsolete delegates. |
| 4 | Ownership and account lock | **Proceed** | Flat account, two instances, different expiries, retained lock and clean restart. Add prior terminal FPX history in the harness. |
| 5 | State-file integrity | **Proceed** | Disposable records only. Verify all 17 keys, marked v8 conversion, missing state, malformed records, legacy preservation and storage errors. |
| 6 | Pre-existing positions and orders | **Proceed** | Supervised DEMO, no scheduled entries. Existing independently protected one-micro position or working order must remain untouched. |
| 7 | Normal execution and stop behavior | **Proceed** | One supervised scheduled micro, after initial fee calibration. Observe ordinary stop, target and timed exits. Operator must be able to recover independently from the snapshot-lag defect. |
| 8 | Cash and commission | **Proceed** | First exposed trade should be the calibration observation. Delayed, contradictory, frozen and amended evidence belongs in the harness. |
| 9 | Partial entries and cancellation ordering | **Harness only** | Ten-contract sequences, delayed execution behind a partial fill, terminal lag and cancellation cutoff. Require the original $120 modeled-loss fixture. |
| 10 | Partial exits and normal OCO | **Harness only** | Include contradictory Working after partial FPX cancellation and subsequent disappearance. Verify surviving quantity and no competing exit. |
| 11 | Deliberate protection removal | **Postpone** | Working sibling can indefinitely veto liquidation. Fix the order-evidence regressions and establish supervised recovery first. |
| 12 | Ignored orders and rejections | **Harness only** | Test rejected entry, stop, target and FPX, null returns, conflicting terminal rows and retired rejections. Actual platform `StopCancelClose` remains unverified. |
| 13 | Entry and exit timeouts | **Harness only** | Include the new suppressed-cancellation case, account-only entry, delayed execution and refusal-clock behavior. |
| 14 | Connection interruption | **Proceed** | Flat-account interruption only. Pending-entry and protected-position interruption remain postponed. Reconnect must preserve HOLD. |
| 15 | Restart during unresolved trade | **Harness only** | Construct marked records and interrupted histories. Verify no automatic re-entry or marker clearance. |
| 16 | Balance boundaries and overnight recovery | **Harness only** | Floor, room, replacement, pass, corrected fees, zero-net refresh, zero-fill contradiction and concurrent commit cases. |
| 17 | Timed exits, shortened sessions and rollover | **Proceed** | Ordinary clock/configuration checks and supervised one-micro timed exits. Use harness for clock reversal, missing bars, failed platform close and anomalous rollover. |
| 18 | Funded regression and restart | **Proceed** | Historical comparisons, synthetic fixtures and disposable persisted-state tests. No funded exposure or qualification approval. |
| 19 | Full-settings endurance | **Postpone** | Requires earlier drills, actual NT regression, provider qualification and resolution of the live blockers. |

### Exact permitted DEMO scope

Use the independently verified, dedicated **Simulation** connection's DEMO account. The existing rehearsal account is acceptable only after its state and actual account history have been reconciled.

| Setting | Required rehearsal value |
|---|---|
| Instrument | Active MNQ contract, currently configured as MNQ 03-27 in the supplied rehearsal |
| Bars | One-minute Last, instrument trading hours |
| History | 300 days |
| `BacktestChain` | `false` |
| `Funded` | `false` |
| `MaxMicros` | **1** |
| `AccountStartBalance` | Preserve established baseline. Use 0 only for an explicitly reconciled fresh demo baseline |
| `ProfitTarget` | 3000 for the existing evaluation rehearsal |
| `CostPerMicro` | 2.00 |
| `DrillAccount` | Exact verified ASCII `DEMO` plus digits |
| `DrillOnly` | **`true`** |
| `DrillTimes` | One deliberately chosen Chicago `HH:mm` initially |
| `DrillSide` | Explicit `1` or `-1` |
| `DrillStopTicks` | 40 |
| `DrillTargetTicks` | 80 |
| `DrillHoldMinutes` | 10 |
| `VerifiedRoundTurn` | **−1 initially** |
| `TraceOrders` | `true` |
| Session liquidation | Enabled, 30 seconds |
| Other execution settings | OnBarClose, WaitUntilFlat, GTC, Strategy quantity, PerEntryExecution, StopCancelClose |

The chosen drill time is a primary-bar closing time. The schedule repeats on subsequent eligible trading dates while enabled.

**Calibration comes first.** If actual fees and posting order have not already been established independently, permit one ordinary calibration round trip with `VerifiedRoundTurn=-1`. Expect HOLD and a retained recovery marker after a fill. I confirmed this behavior in the harness.

Reconcile actual execution fees, gross proceeds, cash postings and terminal order cleanup before setting the verified per-micro round-turn amount. The Simulation account's fee behavior must be measured independently of the stated Lucid commission.

Only then proceed to additional normal one-micro observations. Keep direct manual access to Orders, Executions and Positions throughout.

The supplied configuration script still specifies `MaxMicros=40` and lacks the v10 drill settings. The existing installation script's step 12 archives legacy demo records and re-enables the strategy without establishing the one-micro drill configuration. **Do not use that enable sequence unchanged for this rehearsal.**

### Funded qualification scope

Keep the funded work separate.

- Run historical presets 0, 1, 5 and the owner's 10 with the full reference sizing settings.
- Check every shared trade and payout field, complete lengths, account transitions and final range completion.
- Exercise the $520 × 5 payout, $399.50/$400 room boundary, floor breach and multiple payout cycles.
- Verify persisted daily caps after clean restart and after manually reconciled interrupted trades.
- Establish the intended provider's commission, native protection and execution-recovery behavior before funded exposure.

Simulation DEMO results alone cannot establish the behavior of the intended paid connection.

---

## 6. Final assessment

I would retain the historical evaluation engine, full-room sizing policy, pre-entry marker, exact drill binding, manual reconnect policy, local commit serialization and owner-selected funded economics.

**Required before exposed order-failure drills:**

1. Make live FPX names unique across strategy restarts.
2. Preserve contradictory partial-FPX evidence and allow ordinary delayed snapshots to reconcile without permanent ownership loss.
3. Capture proven entry aliases and restore cancellation of verified working remainders.
4. Close the idle commission, zero-net transition and zero-fill cash gaps. Calibrate actual provider posting behavior.
5. Latch platform handoff independently of closing-order vetoes.
6. Reconcile the rehearsal state and enforce the exact one-micro, `DrillOnly` configuration.
7. Complete the actual NT v10 evaluation regression and establish independent manual recovery for protection removal and connection interruption.

Funded qualification additionally requires the historical completion and fill checks in §4, qualified session data and actual NT trade/payout comparisons.

The independent patched replay preserved all 3,853 evaluation trades and all 360 stable-bracket permutations. That supports making these corrections without changing the verified evaluation economics.

**RESULT: READY FOR DRILLS AFTER FIXES**