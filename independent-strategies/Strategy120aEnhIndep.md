# Strategy120aEnhIndep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on all 20 recorded runs (1 of them against the keyed build as re-run on 2026-11-24, which no longer reproduces its own 2026-11-17 export there): byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaScript for the July 2026 Strategy 120a Enhanced
(`Strategy120a_Enhanced_LIC`). The implementation uses NinjaTrader's standard
ATR, managed orders and historical fill engine. The June independent supplies
the starting bracket model. [Strategy120aIndep.cs:57](Strategy120aIndep.cs#L57)

The primary local replay matches 996 of 997 trades and every entry. All 996
trades before the truncated final session match. The separate short NQ run
matches all 266 trades, including start-up. Native compilation and full-window
export comparison remain outstanding. The deliverable is marked blocked
under the task's hard rules because a documentation excerpt surfaced a
truncated licensing fingerprint in tool output.

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table below.

## The rule

At each bar close on the platform clock:

```text
if long enabled, flat, and no submission has been made on the current date:
    if both bar closes have the same date and previous clock < entry time <= current clock:
        stop   = round_to_tick(signal close - StopAtrMult   × ATR(AtrPeriod))
        target = round_to_tick(signal close + TargetAtrMult × ATR(AtrPeriod))
        if CurrentBar < AtrPeriod:
            use FallbackStopTicks and FallbackTargetTicks from the fill
        submit BuyOpen and remember the submission date
```

Exit through the stop, target or native exit on session close. Standard fills,
two ticks of slippage, and trade-through limit handling apply.

## What is documented, what comes from the panel, and what was measured

| Element | Evidence | Status |
|---|---|---|
| One trade per day | [June post:3](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L3) | Documented for June. The primary Enhanced export has one trade on each of 2,028 traded dates. |
| Cash-open entry and 60-minute bars | [June post:177](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L177), [June post:185](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L185) | Documented. The Enhanced primary panel uses 08:30 Central. The short NQ panel uses 09:30 on the same platform. |
| July returning engine | [July release:95](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L95), [WORKFLOW.md:143](WORKFLOW.md#L143), [KEY-FREE-DEPLOYMENT.md:62](../KEY-FREE-DEPLOYMENT.md#L62) | The July release identifies 120a as a returning engine. |
| Same-date clock crossing and one submission per date | Replay output:6 (`replica/Strategy120aEnh/analysis/replay.txt`, regenerable, not committed), [Readings](replica/Strategy120aEnh/analysis/READINGS.md) | Chosen reading, 996/996 conditional primary entries. Two intraday gates and the nominal bar interval also tie locally. |
| EnableLong true, EnableShort false | Primary panel (`replica/Strategy120aEnh/analysis/oracles.txt`, regenerable, not committed) | Panel. All audited entries are one-contract longs labeled `BuyOpen`. |
| ATR(14), stop 4× and target 1.5× | Primary panel (`replica/Strategy120aEnh/analysis/oracles.txt`, regenerable, not committed), [Strategy120aIndep.cs:79](Strategy120aIndep.cs#L79), Replay output:17 (`replica/Strategy120aEnh/analysis/replay.txt`, regenerable, not committed) | Panel values. The signal bar's close is the inherited and measured bracket base. |
| Fallback 640/240 ticks | Primary panel (`replica/Strategy120aEnh/analysis/oracles.txt`, regenerable, not committed), [Strategy120aIndep.cs:73](Strategy120aIndep.cs#L73) | Panel values. The June early-bar guard is retained. The scored local entries use ATR. |
| MaxBarsInTrade 5 | Primary panel (`replica/Strategy120aEnh/analysis/oracles.txt`, regenerable, not committed), Replay output:5 (`replica/Strategy120aEnh/analysis/replay.txt`, regenerable, not committed) | Panel property only. 311 local primary trades exit more than five elapsed bars after entry. |
| EnableRegimeFilter false and RegimeEmaPeriod 50 | Primary panel (`replica/Strategy120aEnh/analysis/oracles.txt`, regenerable, not committed), [June post:83](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L83) | Panel properties only. The June article describes the filter concept for its other variants. Enhanced behavior with this switch enabled is unknown. |
| `BuyOpen`, `Stop loss`, `Profit target`, `Exit on session close` | Oracle counts (`replica/Strategy120aEnh/analysis/oracles.txt`, regenerable, not committed) | Measured labels. NinjaTrader supplies the three exit names. |

## Behavior notes

- The 08:00 to 09:00 bar-close pair crosses 08:30. The historical market fill
  is in the 09:00 to 10:00 bar and carries its 10:00 label.
- A Sunday re-open whose previous bar was on Friday fails the same-date test.
  A trade closing on the entry bar still consumes that date.
- On the 08:30 early close of 2025-01-09, the threshold is reached at the
  session end. Standard exit-on-session-close processing drops that order.
  The date remains used, including when the evening session opens.
- The 09:30 setting documented for Eastern produces an 11:00 historical
  fill stamp when used on the Central platform with these bars. That is the
  setting observed in the short NQ run.
- Short entry and enabled regime-filter behavior are unverified and have no
  implementation. The panel retains those properties for traceability.

## Compile and run

1. Copy `Strategy120aEnhIndep.cs` into
   `Documents\NinjaTrader 8\bin\Custom\Strategies\`, then compile in the
   NinjaScript Editor on NT 8.1.7.2.
2. In Strategy Analyzer, select a US Central platform clock, Minute 60, Last
   market data, `<Use instrument settings>`, stable session enabled and
   commissions off. The source supplies Standard fills, two ticks of
   slippage, zero bars required, one entry per direction, AllEntries, GTC and
   the native session-close exit.
3. Use the instrument, dates and panel settings in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy120aEnh/RESULT.json).
   The primary run uses NQ December 2026 and 08:30. The short NQ run uses the
   same contract and 09:30.

## Independent test cases

| Case | Setup | Expected |
|---|---|---|
| Morning | Flat at 08:00 and 09:00 on the same calendar date, entry clock 08:30 | Submit `BuyOpen` at 09:00. Historical fill stamped 10:00. |
| Sunday after a holiday | Prior market bar is from Friday and below 08:30. Sunday reopens at 17:00. | No evening submission. Monday morning can cross between 08:00 and 09:00. |
| Skip re-entry | A same-day position exits at its target during the 10:00 bar. | No second submission that date. |
| Early close | 2025-01-09, 08:30 final daytime bar | No completed trade that date. |
| Brackets | Signal close C and ATR A | Stop C − 4A and target C + 1.5A, rounded to tick. |
| Fallback | First eligible signal with `CurrentBar < AtrPeriod` | Stop 640 ticks and target 240 ticks from the fill. |
| Time in trade | The 10:00 long remains inside its bracket until a normal close. | Native session exit at 16:00 under the audited template despite `MaxBarsInTrade=5`. |
| Short-window clock | Central platform, `EntryHour=9`, `EntryMinute=30` | Signal 10:00, historical fill stamped 11:00. |
| Target touch | A bar's high equals the long target and the stop is untouched. | The limit stays working with `IsFillLimitOnTouch=false`. |

## Local verification (before the native runs)
Source review and a local Python replay of the fixed reading are complete.
Primary recall and precision are both 100%. The warm scoring window starts
2022-12-29 20:00 Central, with the first scored entry on December 30, and
includes the truncated 2026-11-13 session. In that window the replay net is
$73,065 versus $73,365 before commissions. Removing the one session whose
16:00 minute is missing gives $76,590 on each side. See [FINDINGS.md](replica/Strategy120aEnh/FINDINGS.md)
for the fill checks, alternative readings, cross-instrument results and the
scope of the exactness claim.

## Round 2 revision (2026-11-24)

The first candidate matched 19 of the 20 keyed runs byte for byte in NinjaTrader. The twentieth (NG, 60-minute) had one extra trade on 2026-01-23 and a profit target two ticks apart on 2026-01-26 (2,024 vs 2,023 trades). A second pass examined NG with NinjaTrader's own bars and left the logic unchanged; its edits are comments only:

- Documented both strategies’ dependence on native bar availability in the delivered C# files. Source edits are comment-only.
- Verified all 40 native export pairs and reproduced both NG residuals with the delivered Python bar replay and conditional byte projections.

Evidence and every reading scored: [FINDINGS_R2.md](replica/Strategy120aEnh/FINDINGS_R2.md). The *Native verification* table below is for the revised class.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **20 of 20 runs match the keyed build**: 20 with a byte-identical `trades.csv` (SHA-256 of the export).

1 of these matches the keyed build as re-run on 2026-11-24. The keyed build itself, re-run with the same settings, no longer reproduces its own 2026-11-17 export there, so that export cannot decide the match. Re-run the same way as the 2026-11-17 exports (one 17-market basket, same settings), each keyed build reproduces them on every other market compared and differs only on NG, on 2026-01-23 and 2026-01-26. That points to NinjaTrader's stored NG history for those days; the 2026-11-17 bars are not available to confirm it. For 120a Enhanced the basket re-run exported 10 of the 17 markets: 9 match the 2026-11-17 export and NG matches this class. Each such row names the re-run.

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy120aEnhIndep` | `doc_Strategy120a_Enhanced_LIC` | NQ 12-26 | Minute 60 | 01/01/2019–11/13/2026 | 2,028 | +$78,160 | `845600a78437…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC` | ES 12-26 | Minute 60 | 01/01/2019–11/13/2026 | 2,030 | −$2,238 | `d8322eeb90e5…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__6B` | 6B DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,023 | −$37,844 | `5210ad05688d…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__6E` | 6E DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,023 | −$65,619 | `e12bd2e4c4c6…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__6J` | 6J DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,023 | −$73,050 | `517bbd89cd59…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__CL` | CL DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,029 | −$55,250 | `3010fcf81cae…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__ES` | ES DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,030 | −$2,238 | `d8322eeb90e5…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__GC` | GC DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,023 | −$164,800 | `07d7233c8918…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__HG` | HG DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,023 | −$58,400 | `cc82859d36fe…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__NG` | NG DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,024 (re-run) | −$58,090 | `6d6f1b139308…` identical to the keyed build re-run on 2026-11-24 (`bsk2_K_120aEnh_1124__NG` — its NG slice of a 17-market basket re-run, the same way as the export, 2,024 trades); the keyed build's own 2026-11-17 export differs (2,024 vs 2,023 trades) |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__NQ` | NQ DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,028 | +$78,160 | `845600a78437…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__RTY` | RTY DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,022 | −$17,765 | `641691aecd7b…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__SI` | SI DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,023 | −$331,350 | `17d80c400ed9…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__YM` | YM DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,022 | +$19,570 | `6746ab7a3737…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__ZB` | ZB DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,025 | −$200,750 | `ad8008e19807…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__ZC` | ZC DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 1,946 | −$79,312 | `a10006a951b9…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__ZN` | ZN DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 2,025 | −$111,547 | `e942d34195b3…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__ZS` | ZS JAN27 | Minute 60 | 01/01/2019–11/13/2026 | 1,948 | −$103,025 | `b9b980efab65…` identical |
| `Strategy120aEnhIndep` | `fit_Strategy120a_Enhanced_LIC__ZW` | ZW DEC26 | Minute 60 | 01/01/2019–11/13/2026 | 1,949 | −$88,738 | `ed88c0aa3803…` identical |
| `Strategy120aEnhIndep` | `key_Strategy120a_Enhanced_LIC_key` | NQ 12-26 | Minute 60 | 11/01/2025–11/13/2026 | 266 | +$29,440 | `c3fd3cd68fd6…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
