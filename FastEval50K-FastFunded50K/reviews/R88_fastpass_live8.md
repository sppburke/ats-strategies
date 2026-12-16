# R88 — FastPass50K v11 eighth live-mode review

**I would proceed with the offline tests, flat-account drills and supervised one-micro calibration. I would still postpone deliberate protection removal, interruption with exposure and full-size operation. Funded mode remains unqualified.**

V11 fixes the exact R87 examples. I reproduced the principal fixes independently. I also found an order-evidence regression, remaining ways to discard contradictory observations, a submission-time race and a funded completion defect that can award an unearned payout.

The historical evaluation engine remains intact.

## 1. Verification

I worked read-only and offline, without other agents. I made no changes to the strategy, project, account or configuration files.

| Evidence | Result |
|---|---|
| SHA-256 of `FastPass50K_v11.cs` | `2a4ed23652f68260fd03f8a109615d47465cf327517a0b49781f086673731c79` |
| Compiler-input `compile_SHA256SUMS` | **Exact match** |
| Implementation, archived I88 and compiler staging copies | Exact matches |
| NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| Supplied v10-to-v11 diff | Matches regenerated diff, excluding filename headers |
| Existing public properties | All 27 retained with the same types, declaration order and defaults |
| New property | `FundedDataExceptions`, default empty |
| Account record | Format 9, same 17 keys |

The `1B10BD7E…` digest belongs to the installed DLL. The supplied v11 compilation evidence supersedes the earlier statements in `CHANGES.md` and `ANALYZER.md` that installed-assembly compilation was outstanding.

Compilation against the installed assemblies is established. Actual installation of this source and execution in NinjaTrader remain separate checks.

### Independent testing

I compiled the strategy in memory with Roslyn in C# 7.3 mode, using simulated NT services, account collections, callbacks and controlled clocks. I substituted memory-backed persistence for the live tests.

I also replayed the actual C# historical strategy against the local MNQ minute cache and freshly calculated the Python references.

| Test | Result |
|---|---|
| Python evaluation versus installed-v3 archive | 3,853 trades, zero differing fields |
| C# v11 evaluation | Exact archived CSV match |
| C# v11 extreme-settings evaluation | Exact archived CSV match |
| Stable bracket callback permutations | 360 tested, zero competing exits |
| R87 previous-instance FPX | Passed |
| R87 delayed entry snapshot | Passed |
| R87 disappearing partial FPX | Passed for the original sequence |
| R87 verified entry cancellation | Passed for the original sequence |
| R87 silent entry-ID mutation | Passed for the original sequence |
| R87 idle commission correction | Passed |
| R87 zero-net and zero-fill examples | Passed |
| R87 session handoff during order transition | Passed |
| Amended-ID and account-first order variants | **Failures reproduced** |
| Funded final settlement with unresolved orders | **Incorrect payout reproduced** |
| Strict funded historical replay | Failed on 10 September 2020 |
| Full diagnostic funded comparisons | All four presets matched |
| Proposed corrections, integrated offline replay | Evaluation and funded economics preserved |

The implementer's temporary harness is unavailable. I independently reconstructed the relevant cases. These tests cannot establish actual NT adapter behavior, native order persistence, execution finality or filesystem durability.

All C# line references below refer to `FastPass50K_v11.cs`.

---

## 2. Disposition of R87

The blocking column concerns the affected exposed failure drills. A funded-only defect does not prevent evaluation calibration.

### R87 section 6

| # | Requirement | V11 disposition | Blocks drills? |
|---|---|---|---|
| 1 | Unique live FPX names across restarts | **Done.** Lines 866, 2609–2632. Historical FPX unchanged. | No |
| 2 | Preserve contradictory FPX evidence and reconcile ordinary lag | **Partly.** Original cases fixed. Amended IDs, account-first managed observations and duplicate-row ordering can still defeat the veto. | **Yes** |
| 3 | Capture entry aliases and cancel verified remainders | **Partly.** Original mutation and cancellation cases fixed. Execution identity and cancellation-handle gaps remain. Prolonged position/execution disagreement can suppress cancellation. | **Yes** |
| 4 | Idle commissions, zero-net transitions, zero-fill contradictions and provider calibration | **Partly.** Original software examples fixed. Further cash-ordering cases and the final submission race remain. Actual calibration is outstanding. | **Yes** |
| 5 | Latch platform handoff independently of order vetoes | **Done.** Lines 2581–2586, 2667–2675. | No for the original defect |
| 6 | Reconcile demo state and enforce one-micro, drill-only configuration | **Partly.** Code gate implemented. Revised installation and separate rehearsal configuration verified. Actual account reconciliation and applied settings remain outstanding. | **Yes** on the existing DEMO |
| 7 | Actual NT evaluation regression and independent manual recovery | **Not completed operationally.** Compilation and independent replay passed. No actual v11 Analyzer result or demonstrated independent recovery procedure was supplied. | **Yes** |

### Individual R87 findings

| R87 | V11 disposition and evidence | Blocks drills? |
|---|---|---|
| 3.1 | **Done.** Old terminal FPX1 history no longer destroys current ownership. My v10 control lost ownership, v11 retained it. | No |
| 3.2 | **Done for the stated same-ID lag.** Lines 2255–2305, 2325–2358, 2437–2439. A matching terminal refresh permitted one exit. Disappearance retained the veto. | No for original case |
| 3.3 | **Partly.** Lines 2391–2418 fix the specified partial FPX sequence. Alternative account-first and amended-ID sequences still permit retry. | **Yes** |
| 3.4 | **Partly.** Lines 1293–1323 allow one cancellation for the verified partial remainder. A position discrepancy lasting 15 seconds can still remove that authority before the 30-second cancellation. | **Yes** for partial-entry faults |
| 3.5 | **Partly.** Captured entry IDs fix the original mutation. A mutable execution order can still confer an unrelated alias despite a different execution callback `orderId`. | **Yes** |
| 3.6 | **Done for idle amendments.** Lines 937–938, 1973–2003, 2657–2665. An amended fee prevented another entry. The placement of the new final check creates a separate race. | **Yes** for the race |
| 3.7 | **Partly.** Original stale baseline and contradictory cancellation examples fixed. A later debit followed by invalid cash can reuse an earlier qualifying return. | **Yes** for cash qualification |
| 3.8 | **Done.** Clock reversal after an audit inside the platform window produced zero authored exits. | No |
| 4.2 | **Partly.** Logged, explicitly listed, flat-rollover exceptions work on the reference history. Contradictory order identity and boundary timestamps can still defeat the outstanding-order test. | Funded only |
| 4.3 | **Done.** Lines 588–599, 1070–1078. Nonflat callback evidence survives unrelated order updates. A subsequent historical flat callback restores eligibility. | Funded only |
| 4.4 | **Partly.** Lines 1093–1104 reject the specified overfills and exhausted partial entries. Historical closing executions still lack sufficient identity/action validation. | Funded only |
| 4.5 | **Partly.** Range declarations, final primary endpoint, secondary date and dead-account failure reporting implemented. Ordinary settlement can still ignore outstanding orders. Existing queues remain incomplete. | Funded only |

I would retain the owner-selected preset 10 economics and the conservative manual-reconnect policy.

---

## 3. Live defects and proposed C# 7.3 corrections

The following are integration patches. I tested the principal changes together in memory. They have not been compiled as a patched strategy against the installed NT assemblies.

### 3.1 BLOCKER — A managed partial FPX observation can lose its refresh requirement

**New regression. Lines 2263–2277, 2391–2399 and 2411–2425.**

The relaxed terminal-conflict rule correctly permits ordinary snapshot lag. Its replacement does not consistently preserve contrary managed-order evidence.

I reproduced this sequence.

1. Own two micros and request FPX for two.
2. The account reports Cancelled 1 before the strategy receives its terminal callback.
3. That account row disappears.
4. The managed FPX object reports PartFilled 1. The execution is still delayed.
5. The strategy subsequently reports Cancelled 1.
6. Deliver the closing execution and establish protection for the remaining micro.
7. Wait 31 seconds without a matching terminal account refresh.

| Version | Ownership lost | FPX calls |
|---|---:|---:|
| V10 | Yes | 1 |
| V11 | No | **2** |
| Patched v11 | No | 1 |

The managed snapshot is retained at line 2418 without `RequireRefresh`. The special handling at 2414 requires a strategy terminal quantity that has not yet arrived.

Once executions catch up, the contradictory evidence disappears.

**Patch** the managed-order inspection at 2414.

```csharp
if (o != null && c.Requested > 0 &&
    !Terminal(o.OrderState))
{
    var managed = new OrderObservation(o);

    if (c.TerminalQty >= 0 || SawTerminal(managed))
        ObserveUnbound(managed, true);
}
```

Keep the existing subsequent inspection of cumulative and terminal fills.

This fixes the demonstrated regression while allowing a genuine matching refresh to release the veto.

### 3.2 BLOCKER — Terminal evidence does not follow proven aliases

**Lines 1200–1211, 1223–1239, 2255–2260, 2350 and 2397.**

`SawTerminal()` recognizes the same object or the same literal ID. Elsewhere, the strategy correctly recognizes multiple callback-proven IDs for one order.

The two definitions of identity disagree.

I reproduced this with a single micro.

| Step | Event |
|---|---|
| 1 | Establish managed order ID A. |
| 2 | Establish amended ID B through a valid callback on the managed reference. |
| 3 | A separate account row for A reports Cancelled 0. |
| 4 | A separate row for B subsequently reports Working 0. |
| 5 | Both account rows disappear. |
| 6 | The strategy reports Cancelled 0 for B. |

Results without any terminal account refresh:

| Case | V11 | Patched |
|---|---|---|
| Entry | **Recovery marker cleared** | Marker retained |
| FPX | **Second exit submitted** | One exit only |
| Same-ID control | Veto retained | Veto retained |

With a subsequent matching terminal account refresh, the patched controls successfully retired or retried.

The entry case is a regression from v10's conservative refusal. The FPX case is a residual identity gap.

**Patch** `SawTerminal()` so established aliases carry the terminal evidence.

```csharp
private bool SawTerminal(OrderObservation item)
{
    return unbound.Exists(a =>
        a.Name == item.Name && Terminal(a.State) &&
        (object.ReferenceEquals(a.Order, item.Order) ||
         (!string.IsNullOrEmpty(item.Id) &&
          a.Id == item.Id) ||
         (item.Name == entryName &&
          KnownEntry(a.Order, a.Id) &&
          KnownEntry(item.Order, item.Id)) ||
         closes.Exists(c =>
             c.Name == item.Name &&
             Proven(c, a.Order, a.Id) &&
             Proven(c, item.Order, item.Id))));
}
```

Apply the same principle to a managed entry displaying a contrary nonterminal state after an observed terminal account row.

```csharp
if (entryOrder != null &&
    !Terminal(entryOrder.OrderState))
{
    var managed = new OrderObservation(entryOrder);

    if (SawTerminal(managed))
        ObserveUnbound(managed, true);
}
```

Insert this before calculating `entryRefreshed`.

#### Duplicate account rows also depend on collection order

At line 2390, duplicate FPX rows establish a temporary wait without necessarily retaining the contradiction.

I presented Working 0 and Cancelled 0 for the same FPX in a single snapshot, then removed both rows before the strategy cancellation callback.

| Enumeration order | V11 FPX calls after retry interval |
|---|---:|
| Working, Cancelled | **2** |
| Cancelled, Working | 1 |
| Patched, either order | 1 |

Retain the duplicate evidence until an unambiguous refresh.

```csharp
if (!visible.Add(match))
{
    ObserveUnbound(item, true);
    wait = "duplicate account snapshot " + item.Id;
}
```

These changes matter directly to one-micro failure drills.

### 3.3 HIGH — Entry execution identity and cancellation remain vulnerable to mutation

**Lines 1086–1087, 1141–1149, 1200–1211 and 1293–1317.**

The original R87 silent-mutation case is fixed.

There is a remaining acquisition path for an unproven ID. `OnExecutionUpdate()` receives the explicit `orderId` parameter, but `BindEntry()` captures the mutable `execution.Order.OrderId` instead.

I supplied an account-only Working B, followed by the genuine managed entry A. During execution delivery the explicit callback ID remained A while the mutable managed object's ID temporarily read B.

V11 acquired B as an alias, removed the unresolved B observation and eventually cleared the marker. The control without mutation retained it.

Capture the identity associated with each callback once.

```csharp
private void BindEntry(Order order, string id)
{
    entryOrder = order;

    if (order != null && !string.IsNullOrEmpty(id))
        entryIds.Add(id);
}
```

Use the following sources.

| Location | Identity |
|---|---|
| Managed return, 948 | `BindEntry(placed, placed?.OrderId)` |
| Order callback, 1016–1022 | Capture `order.OrderId` once on callback entry and use that value for validation and binding |
| Execution callback, 1144–1149 | Use `KnownEntry(o, orderId)` and `BindEntry(o, orderId)` |

Do not promote a conflicting mutable ID through an execution parameter that identifies another order.

#### Cancellation of a silently changed handle

I also reproduced a ten-contract managed entry reporting four filled under A. The account retained A while the managed handle silently changed to an unproven ID.

V11 called `CancelOrder()` on the changed handle. V10 withheld cancellation.

The test establishes that the call was made. Actual routing by NT remains unverified.

Add this before line 1313.

```csharp
string handleId = entryOrder.OrderId;

if (!string.IsNullOrEmpty(handleId) &&
    !entryIds.Contains(handleId))
{
    Hold("unconfirmed entry ID, verify and cancel " +
         "the remainder manually");
    return;
}
```

My patched tests retained the independent B observation and withheld the unproven cancellation.

#### Remaining inherited cancellation limitation

When the order and all three position views already report four contracts but the execution ledger remains at zero, `ExposureAgrees()` permanently loses ownership after 15 seconds at 2201–2202.

The entry alarm occurs at 30 seconds.

| Delayed-execution fixture | Cancellation calls |
|---|---:|
| Position views still agree with ledger | 1 |
| Position views already show four for over 15 seconds | **0** |

This behavior predates v11. It limits the implementer's cancellation claim.

I would preserve the liquidation veto. Add an immediate, explicit manual-remainder intervention alarm when this discrepancy removes cancellation authority. Resolving automated cancellation in that state needs a separately verified ownership policy.

### 3.4 HIGH — The new commission scan runs after the last submission checks

**New exposure window. Lines 924–939 and 1981–2003.**

The final `CheckCommissions()` is useful, but it can inspect retained executions and acquire the account execution collection lock after the final cash, deadline and exposure checks.

I injected changes during that scan on a second scheduled trade.

| Change during final commission inspection | V11 submitted again | Patched |
|---|---:|---:|
| Cash changed by $100 | **Yes** | No |
| Clock advanced to session end | **Yes** | No |
| Authorized side changed from long to short | **Yes** | No |
| Termination began | **Yes** | No |

The side and termination injections are adversarial lifecycle tests. The cash and clock cases are particularly relevant if account collection access stalls.

**Patch** move the new commission inspection ahead of the existing final checks.

```csharp
CheckCommissions();

lock (cashLock)
    changed = preSequence != cashSequence;

if (changed || feeConflict || !Connected() ||
    !EntryWindow(type, date) || !AccountFlat() ||
    !ExposureAgrees() || held || terminating ||
    !liveStarted || !validated)
{
    Hold("entry aborted before submission, " +
         "recovery marker retained");
    return;
}
```

Retain the quantity, side, schedule and `DrillAllowed()` checks immediately afterward. Remove the later `CheckCommissions()` call at 937.

This closes the demonstrated scan interval. No local check can guarantee that an external provider will never change its state immediately after submission authorization.

### 3.5 HIGH — A later cash movement can reuse an earlier return to baseline

**Residual cash defect. Lines 1889–1894 and 2026–2042.**

V11 correctly distinguishes the original pre-execution baseline return from a post-execution return.

However, the qualifying return need not follow the **last** observed movement.

I reproduced this zero-net case.

| Event | Cash |
|---|---:|
| Baseline | $50,000.00 |
| Entry debit | $49,999.50 |
| Final execution | — |
| Valid return | $50,000.00 |
| Later debit | $49,999.00 |
| Invalid cash event | NaN |
| Baseline refresh | $50,000.00 |

The invalid event prevents the final refresh from recording a new transition. The previous `cashReturnSequence` still qualifies, and v11 clears the marker.

A zero-fill cancellation also retired after an invalid event followed by a valid baseline refresh.

**Patch** record invalid evidence and require the latest qualifying transition to follow both the final execution and subsequent movements.

```csharp
private long invalidCashSequence;
```

Inside `CashUpdate()`, after advancing the sequence:

```csharp
if (!ValidCash(value))
    invalidCashSequence = cashSequence;
```

Capture `invalidCashSequence` as `invalid` under the existing cash lock in `ConfirmTrade()`.

```csharp
if (filledQty == 0 &&
    (invalid > preSequence ||
     moved > preSequence ||
     (sequence > preSequence &&
      (!ValidCash(update) ||
       Math.Abs(update - cash) > 0.005))))
    return;
```

Replace the zero-net transition comparison with:

```csharp
Math.Abs(expectedNetCash - preCash) <= 0.005 &&
returned <= Math.Max(executionSequence, moved)
```

Both adversarial cases retained their markers in the corrected harness. A genuine zero-net return and an unchanged zero-fill cancellation still retired.

### 3.6 MEDIUM — An invalid first rehearsal configuration can block the corrected enable

**Newly triggered by the v11 rehearsal restrictions. Lines 1615–1629, 1646 and 1733–1737.**

On a fresh demo baseline, an invalid scheduled configuration such as `MaxMicros=40` creates the account lock and writes a HOLD log before returning without creating state.

The next enable, with the correct settings, detects prior use without state and refuses startup.

I reproduced both refusals using simulated persistence.

Prevalidate the new static rehearsal restrictions before creating account artifacts.

```csharp
// StartLive, before PreparePaths()
if (!string.IsNullOrEmpty(DrillTimes) &&
    !DrillSettingsValid())
    return;
```

Keep the subsequent connected-account authorization and schedule validation.

Do not weaken the missing-state safety check. A genuine missing record on an existing account still requires reconciliation.

---

## 4. BacktestChain and funded Analyzer

### 4.1 Evaluation regression

**I found no material change to the supported historical evaluation path.**

The relevant changes reachable with `BacktestChain=true` are as follows.

| Lines | Change | Evaluation effect |
|---|---|---|
| 95, 106, 177–193 | Additional state and order tracking | Initialization only |
| 330, 3073–3075, 3109–3111 | New property and explicit-side description | No effect on evaluation |
| 334 | Live TraceOrders assignment | Skipped in chain mode |
| 350–357 | Exception parsing | Funded only |
| 383–404 | Realtime refusal and invalid-instrument HOLD | Historical evaluation unaffected |
| 416–424 | Final funded completion | Funded only |
| 462–468 | Secondary date evidence | Funded only |
| 515–524, 575–613 | Rollover and diagnostic settlement | Funded only |
| 973–987 | Historical order tracking | Funded diagnostic only |
| 1074–1078 | Position evidence | Funded only |
| 1093–1104 | Reservation and execution checks | Funded only |

I directly compared the clock, historical entry and exit logic, `BacktestExecution`, funded sizing and economics, Strategy 6, VORB and VBreak2 methods. They are unchanged from v10.

My replay processed **2,670,437 observed primary bars across 1,965 trading dates**. It used the twin's fill conventions, including delayed secondary closes and gap-limit treatment.

| Evaluation run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| Fresh Python | 3,853 | 2,368 | 958 | 0 |
| C# v11 baseline | 3,853 | 2,368 | 958 | 0 |
| C# v11 extreme settings | 3,853 | 2,368 | 958 | 0 |
| Integrated proposed corrections, both configurations | 3,853 | 2,368 | 958 | 0 |

The normalized C# CSV SHA-256 matched the reference exactly.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The final trade opened 8 December 2026 at 09:48, closed at 11:16, account 2,368, balance −$618.00, yardstick 508.6250.

**Actual installed NT regression remains mandatory before exposed failure qualification.**

Use MNQ 12-26, one-minute Last, instrument trading hours, Standard fills, zero slippage, limit-on-touch disabled, 5 May 2019 through 8 December 2026, `ChainStart=2019-11-25`, `ProfitTarget=3000`, `MaxMicros=40`, `CostPerMicro=2`.

Repeat with the extreme drill and invalid funded-only settings documented in `ANALYZER.md`. Compare all 14 fields, ordered row counts and the complete tail.

### 4.2 Funded data exceptions and historical parity

The implementer's numerical claims are reproducible.

| Preset | Strict prefix trades through 9 Sep 2020 | Full diagnostic trades | Payouts | Shared-field differences |
|---|---:|---:|---:|---:|
| 0 | 315 | 3,109 | 31 | 0 |
| 1 | 315 | 3,109 | 31 | 0 |
| 5 | 318 | 1,972 | 38 | 0 |
| 10 | 431 | 3,163 | 45 | 0 |

I independently calculated the Python references using the explicit C# preset parameters. `funded.py` still has an empty `VERSIONS` dictionary.

The strict full-range C# replay failed at rollover from **10 September 2020**, as documented.

The four diagnostic dates were independently verified in the raw cache.

| Trading date | Last observed Chicago time | Observed minutes |
|---|---|---:|
| 10 Sep 2020 | 15:52 | 1,127 |
| 11 Sep 2020 | 15:52 | 1,358 |
| 23 Oct 2020 | 04:49 | 695 |
| 29 Aug 2025 | 19:01 preceding evening | 121 |

The diagnostic property value is:

```text
2020-09-10,2020-09-11,2020-10-23,2025-08-29
```

Each replay recorded exactly four exception lines. No synthetic bars were necessary.

Three qualifications remain important.

- The property accepts arbitrary valid dates. The four documented dates are an operator-controlled list. There is no hard-coded whitelist.
- The cache has only 62 observed minutes on 23 January 2026 despite retaining the 16:00 endpoint. The endpoint test cannot establish interior completeness or identify entirely absent sessions.
- The cache contains another **151 bars belonging to the 9 December trading date**. Including them left the evaluation CSV unchanged but correctly failed the declared funded range in my replay.

Verify the actual installed trading-hours calendar. My offline replay used the documented candidate shortened-session endpoints.

### 4.3 HIGH — Funded COMPLETE can include outstanding orders and an incorrect payout

**New completion defect. Lines 416–424, 595–612, 973–987 and 1104.**

Order tracking runs only when an exception list is configured. The outstanding-order check runs only when settling an incomplete date.

A complete session endpoint therefore bypasses that check even when the strategy has already recorded contradictory historical order evidence.

I constructed a funded account eligible for its first $500 payout.

| Final historical evidence | V11 result | Patched result |
|---|---|---|
| Flat, clean settlement | $500, COMPLETE | $500, COMPLETE |
| Working stop still outstanding | **$500, COMPLETE** | Withheld, FAILED |
| Filled order awaiting its execution | **$500, COMPLETE** | Withheld, FAILED |
| Nonflat position callback | Withheld | Withheld |
| Subsequent genuine flat callback | $500 | $500 |

The two incorrect payouts occurred in both strict and exception-enabled runs.

The same outstanding-order cases correctly failed a listed incomplete rollover.

**Patch** track historical funded orders in both modes.

At 973:

```csharp
if (Funded && State == State.Historical)
```

At 1104:

```csharp
FundedOrderFor(o).Executed += quantity;
```

At the beginning of `TrySettleFundedDay()`, before the settled-date shortcut:

```csharp
if (fundedOrders.Exists(o => !o.Settled))
    return false;
```

Retain the position callback latch, historical flatness test, equality of ledger quantities and pending-instruction checks.

My corrected replay preserved all four reference results.

This more conservative check must be tested against actual NT historical callback ordering, particularly cancellation of protective orders at session boundaries.

### 4.4 HIGH — Diagnostic order identity and date boundaries can authorize an invalid gap

**New diagnostic path. Lines 439–446, 575–584, 603–608 and 975–986.**

I reproduced three additional cases permitting settlement and a $500 payout.

| Case | Why v11 permits it |
|---|---|
| Working stop A and a distinct Cancelled stop B with the same ID, name and signal but different OCO | `FundedOrderFor()` merges them |
| Cancellation first arriving at exactly 17:00 Chicago | `Clock()` uses `clock > 1020` for bar-closing timestamps |
| Listed incomplete rollover with no declared `FundedEndDate` | No declared-range requirement at the exception branch |

The last case eventually fails final completion, but earlier diagnostic economic credit has already been issued.

**Patch** retain action and OCO evidence in `FundedOrder`.

```csharp
public string Oco;
public OrderAction Action;
```

Initialize both fields when adding an order. Before returning an existing match:

```csharp
if (item.Name != order.Name ||
    item.Signal != order.FromEntrySignal ||
    item.Action != order.OrderAction ||
    (!string.IsNullOrEmpty(item.Oco) &&
     !string.IsNullOrEmpty(order.Oco) &&
     item.Oco != order.Oco))
    FailFundedRun("Ambiguous funded order");

if (string.IsNullOrEmpty(item.Oco))
    item.Oco = order.Oco;
```

For funded order and execution callbacks use event-time trading-date classification.

```csharp
DateTime orderDate = TradingDateAt(ToChicago(time));
DateTime executionDate = TradingDateAt(ToChicago(time));
```

Leave the historical bar `Clock()` unchanged.

Require a declared end before exceptional settlement.

```csharp
if (requestedFundedEnd == DateTime.MinValue ||
    nextDate > requestedFundedEnd)
    return false;
```

All three adverse cases failed before payment in my corrected harness.

### 4.5 HIGH — Funded historical closing executions are insufficiently validated

**Residual inherited accounting issue. Lines 1093–1106 and 1346–1377.**

V11 rejected every specified R87 entry-overfill case I tested.

The reservation guard still treats essentially any differently named execution as a closing execution while a position exists.

I supplied a wrong-action Buy under a previous entry name against an existing long. In a second test I supplied a target with a foreign entry signal. Both could be booked as exits and reach funded COMPLETE when the simulated position subsequently reported flat.

This makes the historical fill validation incomplete.

Add funded-only checks before accounting.

```csharp
if (o == null || quantity <= 0 ||
    o.Instrument != Instrument ||
    !ExpectedAction(o, o.Name == entryName))
    FailFundedRun("Invalid funded execution");

bool sessionExit =
    o.Name == "Exit on session close" &&
    string.IsNullOrEmpty(o.FromEntrySignal);

if (o.Name != entryName && !sessionExit &&
    (o.FromEntrySignal != entryName ||
     (o.Name != "FPX" &&
      o.Name != "Stop loss" &&
      o.Name != "Profit target")))
    FailFundedRun("Unidentified funded exit");
```

Keep the existing reservation and partial-close checks.

The verified empty-signal platform close remains supported. The evaluation accounting handler remains unchanged.

A genuinely cancelled partial historical entry also remains conservatively unsupported because `pen` can stay set. I would continue treating that as an invalid comparison until partial historical accounting is expressly implemented.

### 4.6 Final payout and installation workflow

The independent five-day $520 fixture passed on v11 and the corrected strategy.

- Before final historical flatness, balance was $2,600 with no payout.
- Two historical flat notifications produced exactly one $500 payout.
- Remaining balance was $2,100.
- An unrelated order callback following contradictory nonflat position evidence did not restore payment eligibility.
- Missing secondary-date evidence failed completion, including for a dead account.

The existing installation workflow still needs separate attention.

I inspected the revised local `install_1215.sh` and associated queue files.

- Step 12 now archives legacy demo files without re-enabling the old row. That resolves the previous enable-sequence concern.
- Step 11 still runs only presets 0 and 10.
- Both funded queues still omit `FundedEndDate`.
- The evaluation queue lacks the required extreme-settings repeat.
- The comparison scripts still truncate to the earlier maximum entry timestamp and do not enforce complete ordered equality.
- The funded comparison reader does not handle the new diagnostic comment rows explicitly.

Require `FundedEndDate="2026-12-08"` to be applied, run all four presets, and verify the correct output files and completion messages. Check diagnostic comments individually before excluding them from payout comparisons.

**Funded verdict — NOT QUALIFIED.**

The economic parity evidence is strong. Qualification still requires corrected order accounting, verified history, actual NT regression, funded restart/cap evidence and intended-provider execution and cash behavior.

---

## 5. All nineteen R83 drills

These verdicts apply to **unmodified v11** within the stated limits.

| # | R83 drill | Verdict | Permitted scope |
|---|---|---|---|
| 1 | Compile and reproduce evaluation | **Proceed** | Accept compilation receipt. Run actual installed baseline and extreme-settings regressions across all 3,853 rows. |
| 2 | Mode barrier and normal startup | **Proceed** | Empty disposable Simulation account. Verify chain refusal, valid live startup, invalid drill settings and legacy-state refusal. |
| 3 | Timer lifecycle | **Proceed** | Flat account. Enable/disable, no bars, obsolete callbacks, heartbeat and dispatcher failures. |
| 4 | Ownership and lock | **Proceed** | Flat account, same account across instances and expiries, retained lock and clean restart. Include previous FPX history in harness. |
| 5 | State-file integrity | **Proceed** | Disposable records only. All 17 keys, malformed state, missing state, marked-format conversion and storage failures. Add invalid-first-enable case. |
| 6 | Pre-existing positions and orders | **Proceed** | No scheduled entry. Independently controlled, protected one-micro position or working order. Verify refusal without interference. |
| 7 | Normal execution and protection | **Proceed** | Supervised one-micro long and short observations after calibration. Ordinary stop, target and timed exits. Natural slot signals require a separate controlled configuration. |
| 8 | Cash and commission | **Proceed** | First exposed trade is the calibration observation. Delayed, frozen, invalid and corrected cash belongs in the harness. |
| 9 | Partial entries and cancellation | **Harness only** | Ten-contract sequences, delayed position/execution views, amended IDs, cancellation timing and the original $120 modeled-loss fixture. |
| 10 | Partial exits and OCO | **Harness only** | Partial FPX, duplicate snapshots in both orders, amended IDs, missing evidence, surviving quantities and normal OCO permutations. |
| 11 | Deliberate protection removal | **Postpone** | Working sibling can veto liquidation indefinitely. Remaining order-evidence defects and independent recovery requirements apply. |
| 12 | Ignored orders and rejections | **Harness only** | Rejected entry, stop, target and FPX, conflicting terminal reports, null returns and platform intervention. Actual `StopCancelClose` behavior remains unverified. |
| 13 | Entry and exit timeouts | **Harness only** | Include 15-second exposure disagreement before the 30-second entry alarm, unproven cancellation handles and delayed FPX acknowledgement. |
| 14 | Connection interruption | **Proceed** | Flat-account interruption only. Protected-position and pending-entry interruption remain postponed. Verify persistent HOLD. |
| 15 | Restart during unresolved trade | **Harness only** | Marked records, open and flat restart fixtures, interruption histories and preservation of recovery evidence. |
| 16 | Balance boundaries and overnight recovery | **Harness only** | Floors, room, pass threshold, replacement, invalid cash, amended fees, zero-net movement and commit ordering. |
| 17 | Timed exits, shortened sessions and rollover | **Proceed** | Ordinary one-micro timed exits and clock/configuration checks. Harness for clock reversal, missing bars, failed session liquidation and abnormal rollover. |
| 18 | Funded regression and restart | **Proceed** | Historical comparisons and disposable funded-state fixtures. No funded exposure. Add failed-settlement and contradictory-order tests. |
| 19 | Full-settings endurance | **Postpone** | Requires completion of earlier drills, actual NT regression, provider qualification and resolution of live blockers. |

---

## 6. Exact DEMO scope

The separate v11 rehearsal configuration in `../rehearsal/fp_1_configure_v11.py` correctly changes the maximum quantity and adds the scheduled-drill settings. The older configuration supplied in the review folder still specifies 40 micros.

Use the revised configuration, with its time and side placeholders explicitly completed and every applied value read back.

| Setting | Required value |
|---|---|
| Connection | Independently verified `Simulation` |
| Account | Dedicated exact ASCII `DEMO` plus digits, matching `DrillAccount` |
| Instrument | Active MNQ contract, MNQ 03-27 in the supplied rehearsal |
| Bars | One-minute Last, instrument trading hours |
| History | 300 days |
| `BacktestChain` | `false` |
| `Funded` | `false` |
| `MaxMicros` | **1** |
| `AccountStartBalance` | Preserve the established baseline. Zero only for a reconciled fresh demo baseline |
| `FloorOverride` | 0 unless independently reconciled |
| `ProfitTarget` | 3000 |
| `TrailingDrawdown` | 2000 |
| `FloorLock` | 100 |
| `CostPerMicro` | 2.00 |
| `DrillOnly` | **`true`** |
| `DrillTimes` | One deliberately chosen Chicago `HH:mm` |
| `DrillSide` | Explicit `1` or `-1` |
| `DrillStopTicks` | 40 |
| `DrillTargetTicks` | 80 |
| `DrillHoldMinutes` | 10 |
| `VerifiedRoundTurn` | **−1 initially** |
| `TraceOrders` | Enabled automatically in live Configure |
| Session liquidation | Enabled, 30 seconds |
| Execution settings | OnBarClose, WaitUntilFlat, GTC, Strategy quantity, PerEntryExecution, StopCancelClose |

I independently confirmed that the new gate refused incorrect maximum quantity, disabled DrillOnly, funded mode, side zero, a mismatched account and a mismatched connection name.

The schedule repeats on later eligible trading dates. Disable the rehearsal after the intended observation once the account is safe and reconciled.

**An empty `DrillTimes` disables scheduled drills. Keep `DrillOnly=true` during flat tests to suppress ordinary strategy entries as well.**

### Calibration comes first

Permit one ordinary supervised calibration round trip with `VerifiedRoundTurn=-1` after confirming the account and applied settings.

My harness confirmed that the unknown-fee trade enters HOLD and preserves its recovery marker.

Before another trade:

1. Establish actual execution fees on both sides.
2. Reconcile gross proceeds, fee postings and final USD cash.
3. Confirm all orders are terminal and all position views are flat.
4. Preserve the original record and reconcile the recovery marker, modeled balance, confirmed balance, floor and trading date.
5. Configure the measured per-micro round-turn amount.

Changing `VerifiedRoundTurn` alone does not clear an existing recovery marker.

Retain NinjaScript Output, TraceOrders, live log, Control Center log, Orders, Executions, Positions and cash-event history.

---

## 7. Explicit decisions on exposed drills 11, 14 and 15

### Drill 11 — Remove protection with one micro open

**Postpone on unmodified v11.**

The normal sibling behavior is now quite clear.

| Observed condition | Independent v11 result |
|---|---|
| Stop Cancelled, target Working | HOLD, zero FPX |
| Stop disappears without terminal callback | HOLD, zero FPX |
| Both legs confirmed Cancelled, established OCO | One emergency FPX after the shortage interval |
| Existing pending FPX, both legs cancelled | No second FPX |
| Target cancelled after the original sibling HOLD | Authored FPX can become eligible |

The last case is particularly important. **HOLD does not disable risk-reducing authored exits.**

Cancelling the surviving target manually and immediately sending a manual market close can therefore compete with an automatic FPX.

Before accepting this exposed drill, require:

- The order-evidence fixes in §§3.1–3.3.
- Completed calibration and ordinary one-micro protection observations.
- Actual installed evaluation regression.
- Demonstrated independent capability to establish current order and position status and coordinate recovery without two simultaneous liquidation authorities.
- A tested procedure for disabling or otherwise establishing that authored liquidation cannot compete with manual recovery.

The one-micro supervised version can then test the cancelled-stop behavior and coordinated recovery. The missing per-execution stop variant requires multiple fills and stays in the harness initially.

### Drill 14 — Interrupt connectivity with a protected micro open

**Flat interruption may proceed. Open-position interruption remains postponed.**

Lines 2817–2876 deliberately preserve `disconnected` and HOLD across reconnect.

I confirmed that an interrupted pending entry retained exit intent after its fill. I also confirmed that an interrupted exposed instance submitted no authored exit after apparent reconnection and retained the recovery marker even after simulated closing executions and cash.

That is the intended conservative behavior.

It also means that an order-service interruption can leave the operator without a usable liquidation path through the strategy.

An exposed interruption becomes acceptable only after:

- The live blockers and normal calibration requirements are satisfied.
- Existing stop and target protection is independently confirmed.
- The operator has demonstrated an unaffected means of observing and controlling the account during the particular interruption.
- The relevant simulator or provider has demonstrated what happens to working protection during that interruption.
- Reconnect leaves the strategy held until orders, executions, positions and cash are independently reconciled.

A price-only interruption with demonstrably unaffected order access is the first exposed variant I would consider.

The present Simulation connection cannot establish the intended paid adapter's native protection or replay behavior.

### Drill 15 — Restart with an unresolved one-micro trade

**Harness only for now.**

The durable fencing works as designed in my restart tests.

| Restart condition | Result |
|---|---|
| Marked record, position and bracket still open | HOLD, marker unchanged, no new orders |
| Marked record, account now flat | HOLD, marker unchanged, no new orders |

There is an important operational limitation.

At 1642–1646, restart refuses validation. The watchdog is never started. The new instance does not adopt the prior managed orders or resume protection supervision.

The marker prevents duplicate trading. It provides no autonomous recovery of the interrupted position.

Before accepting an actual exposed restart, establish independently:

1. What the specific NT disable, termination or crash mechanism does to working protection.
2. That the surviving account can be observed and controlled outside the interrupted strategy.
3. That executions occurring while disabled can be reconstructed completely, including fees and their trading dates.
4. That recovery preserves the original marker until actual flatness, order cleanup, cash and persisted balances are reconciled.

A supervised operator alone does not establish those capabilities. A demonstrated independent recovery route is essential.

---

## 8. Funded qualification scope

Keep funded qualification separate from the evaluation rehearsal.

Require all of the following before considering funded exposure.

- Correct historical order settlement, identity and date-boundary defects in §4.
- Verified historical data and installed session calendar.
- Strict full-range actual NT comparisons with `FundedDataExceptions` empty.
- Separate diagnostic parity runs for presets 0, 1, 5 and 10 using the four documented exceptions.
- Complete ordered trade and payout comparisons, account transitions and final range evidence.
- The five-day $520 payout fixture, $399.50/$400 room boundary, floor breach and multiple payout cycles.
- Verified daily-cap persistence through normal restart and manually reconciled interrupted trades.
- Intended-provider execution, fee, cash, protection and recovery behavior.

The historical diagnostic comparisons support the existing economic implementation. They do not qualify the incomplete data or live funded operation.

---

## 9. Final assessment

I would retain the evaluation engine, current sizing policy, unique FPX names, pre-entry marker, conservative reconnect handling, explicit drill restrictions, live tracing and owner-selected funded economics.

**Required before exposed order-failure drills:**

1. Preserve account-first managed FPX evidence, callback-proven alias relationships and duplicate-snapshot contradictions.
2. Capture execution callback IDs correctly and refuse cancellation through silently changed, unproven handles.
3. Move commission inspection ahead of the final submission checks and close the remaining cash-transition gaps.
4. Prevalidate static drill restrictions before creating fresh account artifacts.
5. Reconcile the dedicated rehearsal account, verify the applied one-micro settings and complete fee calibration.
6. Complete the actual installed NT evaluation regressions.
7. Establish independent, noncompeting manual recovery for protection removal, disconnection and interrupted strategy restart.

Funded qualification additionally requires the historical accounting corrections and operational evidence in §§4 and 8.

The proposed integrated corrections preserved all 3,853 evaluation trades, all 360 ordinary bracket permutations and the four funded diagnostic comparisons in my independent offline tests.

**RESULT: READY FOR DRILLS AFTER FIXES**