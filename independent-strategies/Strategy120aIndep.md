# Strategy120aIndep

Independent NinjaTrader 8 source for the June 2026 **Strategy 120a** release (`S120abc.zip`;
its compiled class is `Strategy120a_LIC`). The archive holds no source for 120a: the zip's only
`.cs` is NinjaTrader's empty generated-code wrapper beside the compiled `S120abc.dll`. This class
is written from the author's post and from the parameter panel the keyed build shows any
licensee in the Strategy Analyzer, and was then measured against the licensee's own backtest of
the keyed build. No build internals were opened. It uses the standard NT8 `ATR` only; no keyed
add-on. The author's archived files are untouched.

**Result: its trade export is SHA-256-identical to the keyed build's**: 2,443 trades,
NQ 12-26, 60-minute bars, 2019-01-01 → 2026-11-13 (see *Verification status*).

## The rule

At each 60-minute bar close (`Calculate.OnBarClose`), on the platform clock:

```
if flat and ToTime(Time[0]) >= EntryHour:EntryMinute and Time[0].Date != date of the last entry:
    stop   = Close[0] - StopAtrMult   * ATR(AtrPeriod)[0]      (rounded to the tick)
    target = Close[0] + TargetAtrMult * ATR(AtrPeriod)[0]
    (while CurrentBar < AtrPeriod, i.e. on the first AtrPeriod bars: FallbackStopTicks / FallbackTargetTicks from the fill)
    EnterLong("BuyOpen"); remember Time[0].Date
```

Exit on session close is on; Slippage 2 ticks; BarsRequiredToTrade 0; Standard fills.

## What is documented, what comes from the panel, what was measured

| Element | Source | Status |
|---|---|---|
| One trade per day | post subtitle "Up $15K … On One Trade Per Day" [post:3](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L3); "by far the most simplistic strategy" [post:59](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L59) | **Documented.** Implemented as one entry per *calendar date* of the bar-close time, the plain NinjaScript reading. The per-*session* reading fails the measurement (268/1,218 next entries predicted, against 1,218/1,218). |
| Entry at the 9:30 ET open; 8:30 on a Central platform | [post:177-179](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L177-L179); panel EntryHour 8, EntryMinute 30 | **Documented.** |
| 60-minute bars | [post:185](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L185) | **Documented.** |
| Long only | panel EnableLong True, EnableShort False | **Panel.** |
| ATR(14) stop 4×, target 1.5× | panel AtrPeriod 14, StopAtrMult 4, TargetAtrMult 1.5 | **Panel**; the price base is **measured**: the signal bar's close (all 659 local-window targets exact to the tick; a fill-price base matches 43). |
| Fallback 640 / 240 ticks | panel FallbackStopTicks, FallbackTargetTicks | **Panel**; applies only while `CurrentBar < AtrPeriod` (the first 14 bars at the default), i.e. the run's first trade (its 160.5-point stop is 640 ticks plus 2 ticks of slippage). |
| MaxBarsInTrade 5 | panel | **Not implemented**: it never binds on the recorded runs (534 of 1,219 local-window trades are held longer than 5 bars, up to 21; every exit is a stop, target or session close). |
| Regime filter (EMA 50) | panel EnableRegimeFilter False, RegimeEmaPeriod 50 | Off in 120a, and also off in the 120b and 120c readbacks, whose own switches are `EnableDStochFilter` (b) and `EnableDStochFlip` (c) with `DStochPeriod` 10; the post describes their "bad day" skip and flip [post:85](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L85). Not implemented. |
| Entry signal name `BuyOpen` | the keyed build's label in the Analyzer's Trades tab | Adopted so the two trade exports compare byte for byte; cosmetic. |

## Behaviour that follows from the rule (no extra code)

- **Evening entries.** The time test is a plain `>=` on the bar-close clock, so it also passes
  on the 18:00–23:00 Central bars. A calendar date with no entry yet therefore enters on the first
  bar of the evening session: every Sunday (Monday's session) and every day spent holding the
  previous evening's trade to the close. That is the source of the keyed build's evening entries,
  26.5 % of session first-entries (538 of 2,028).
- **Same-session re-entries.** A trade opened the previous evening (previous date) that exits
  during the day lets the strategy enter again on the next bar close: at most two entries per
  session (415 sessions of 2,028).
- **A session's last bar.** An entry submitted on a session's last bar is dropped by NinjaTrader
  (exit on session close), but the date is still used. 2025-01-09, the early-closed national day of
  mourning, is the one day in the local data that this decides.

## Clock

Run NinjaTrader on **US Central** with EntryHour/Minute 8:30, or on Eastern with 9:30, as the
author says [post:177-179](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L177-L179).
NinjaTrader stamps a historical market-order fill at the close of the bar it fills in (the bar
after the signal bar), so entries show one hour after the signal bar. This is fill-bar
stamping, not a time-zone shift: exits and session closes carry the same Central stamps.

## Compile and run

1. Copy `Strategy120aIndep.cs` into `Documents\NinjaTrader 8\bin\Custom\Strategies\`.
2. NinjaScript Editor → F5. No other file is needed (ATR is standard NT8).
3. Strategy Analyzer: NQ (the measured run used NQ 12-26, merged back-adjusted), Minute 60,
   trading hours `<Use instrument settings>` (CME US Index Futures ETH). The class's defaults
   already equal the keyed build's: Slippage 2, BarsRequiredToTrade 0, Standard fills, exit on
   session close, EntriesPerDirection 1, AllEntries.

## Independent test cases

| # | Test | Setup | Expected |
|---|---|---|---|
| T1 | Morning entry | Flat, no entry yet today, bar closing 09:00 Central | Long; fills at the next bar's open + 2 ticks; stamped 10:00 |
| T2 | No second same-date entry | Entered 09:00 today; target hit at 11:00 | No entry until the next date; this evening's bars (same date) are blocked |
| T3 | Sunday entry | Friday's trade closed; Sunday 17:00 session open | Long on the bar closing 18:00 Sunday |
| T4 | Evening chain | Evening entry (date D−1) held to the session close on D | Enters again at 18:00 on D (date D unused) |
| T5 | Re-entry after an overnight exit | Evening entry (D−1) stopped out at 03:00 on D | Next entry on the 09:00 bar of D (00:00–08:00 fail the time test) |
| T6 | Re-entry after an intraday exit | Evening entry (D−1) hits its target at 11:00 on D | Entry on the 11:00 bar close, stamped 12:00 |
| T7 | Stop/target base | Signal close C, ATR A | Target C + 1.5A (limit, no slippage); stop C − 4A, filled 2 ticks worse |
| T8 | Fallback | Signal on one of the first 14 bars (`CurrentBar` < 14) | Stop 640 ticks, target 240 ticks from the fill |
| T9 | Last-bar entry | Flat with an unused date on a session's last bar (an 08:30 early close) | Order dropped, date used; next entry at 09:00 on the next date |
| T10 | Session close | Position open on the session's last bar | Exit at that bar's close, 2 ticks slippage |

## Verification status

**Source + specification + native compile (N) + historical replay (R), 2026-11-24, a7-max
(NinjaTrader 8.1.7.2).** On NQ 12-26, 60-minute, 2019-01-01 → 2026-11-13, instrument trading
hours and identical Analyzer settings, the `trades.csv` of `Strategy120aIndep` is
**SHA-256-identical** (`eda26bc4…6eedf1`) to the keyed `Strategy120a_LIC` run of the same day and
to the 2026-11-17 audit run: 2,443 trades, +$160,880 before costs, PF 1.07, 64.6 % winners. A first
run named the entry `Buy` instead of `BuyOpen`; it matched every other column of all 2,443 rows.
The derivation is in [replica/entry_statemachine.py](replica/entry_statemachine.py) and
[replica/STRATEGY120a_FINDINGS.md](replica/STRATEGY120a_FINDINGS.md): rule variants are scored
against the keyed trades, conditional on the build's own position history. This rule predicts
1,218/1,218; dropping the last-bar date use gives 1,217; the per-session reading 268. Table and
run ids: [replay/RESULTS.md](replay/RESULTS.md).

**Scope.** This is the June 120a. The July **120a Enhanced** (`Strategy120a_Enhanced_LIC`, in the
licensed add-on) is a different build: same twelve-parameter panel, 2,028 trades on the same
settings. 120b and 120c add filters (`EnableDStochFilter` / `EnableDStochFlip`) that this class
does not implement.

**The other recorded runs (2026-11-24).** The keyed build's 17-market basket export (2019–2026, 8:30) and its NQ
2025–2026 export at the 9:30 default (322 trades) were also compared: this class matches 18 of those 19 byte for
byte. On NG it gives 2,433 trades against the export's 2,432, and exactly the keyed build's trades when that is
re-run on 2026-11-24; the keyed NG output changed between the dates, as for the other builds tested on NG
([replay/RESULTS.md](replay/RESULTS.md)). Set `EntryHour`/`EntryMinute` to each run's own value: the keyed build
ships 9:30 (the author's Eastern time), and this class defaults to 8:30 for a Central platform.
