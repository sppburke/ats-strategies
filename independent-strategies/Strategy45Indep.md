# Strategy45Indep

> **Superseded on 2026-11-24 for parity with the licensed editions.** Three exact clones now exist,
> one per June build: [Strategy4EnhancedIndep](Strategy4EnhancedIndep.md),
> [Strategy5EnhancedIndep](Strategy5EnhancedIndep.md) and [Strategy4455Indep](Strategy4455Indep.md).
> Each reproduces its keyed build's `trades.csv` byte for byte in NinjaTrader on every recorded run
> (3 of 3 each; for 4 and 5 Enhanced these include the Range 36 runs). This class stays as the earlier signal-core
> approximation; its replay against the keyed builds is in [replay/RESULTS.md](replay/RESULTS.md).
>
> **Prototype behavior checked 2026-12-02.** The Mode4 gate compares minutes since midnight
> with 200 and 1500. Its default window runs from 03:20 through the end of the platform day,
> including the Mode4 branch of ModeAny. Each trail update tests the current bar’s level
> against the entry price alone, so successive proposed stops can loosen. The trading logic
> never reads `MaxDailyTrades`, `DailyStopLoss`, `DailyProfitTarget` or `DrawdownLimit`.
> [Catalogue entry](CATALOGUE.md#strategy45indep-superseded) · [Class source](Strategy45Indep.cs).

Independent NinjaTrader 8 source implementing the **documented signal modes** of the June 2026
release (Strategy 4 Enhanced / Strategy 5 Enhanced / Strategy 4455, 2026-06-11 post). One
class, four modes, distinct class name, no keyed dependency. The author's archived files are
untouched.

## Modes and their authority

| Mode | Signal | Authority |
|---|---|---|
| `Mode4` | MACD(12,26,9) line cross of signal line **and** ADX(14) > 25 **and** ADX[0] > ADX[2], window 02:00–15:00 platform time | The free 2021-01-14 post (lines 45–81) specifies both directions, periods, thresholds and hours and says "You can test the strategy by duplicating backtest results." The 2026-06-11 post says the original ideas are still there. The June ZIP is compiled, so this is the **b-class** independent spec for the Mode4 signal core. |
| `Mode5` | `CrossAbove(MACD.Default, MACD.Avg, 2) && DoubleStochasticsinput(RSS(Close,10,40,5), 10)[0] >= 90` → long; `CrossBelow(…,2) && … <= 10` → short | The open `Strategy5.cs` (byte-verified against its ZIP) plus the free 2021-01-14 post (lookback 2; RSS 10/40/5; DS ≥ 90 / ≤ 10). This is the **a-class** original — the strongest evidence in the family. |
| `ModeAnd` | The strict combined entry printed verbatim in the June post (lines 125–151): MACD cross + DoubleStochastics threshold + ADX above threshold + ADX rising | **Documented verbatim** for both directions; the printed pseudocode is the specification. |
| `ModeAny` | `Mode4 OR Mode5` fires | Documented as "either engine can trigger"; the OR composition is the natural reading, flagged below. |

## Dependencies

- `Strategy45Indep.cs` (this directory)
- `DoubleStochasticsinput.cs` (this directory — byte-identical copy of the Strategy 5
  package member; also present in the W4 package)
- Standard NT8 indicators: `MACD`, `ADX`, `RSS`, `EMA`, `MAX`, `MIN`, `SMA`
  (`RSS` and `DoubleStochasticsinput` internally use the standard EMA/RSI/SMA/MAX/MIN).
- No licensed VWAP, BlockVolume, Auction Translator, Bar Frequency Curve or portfolio
  manager is in the call chain.

Compile: copy both `.cs` files into `Documents\NinjaTrader 8\bin\Custom\Strategies\`
(`DoubleStochasticsinput.cs` may alternatively go in `bin\Custom\Indicators\`), NinjaScript
Editor → F5. If a standard NT8 `RSS`/indicator of the same class name was already added to
the install, do not add a duplicate — the package ships them only for inspection.

Bar and clock settings: the post's backtests were NQ minute bars over Apr 26–Jun 8, 2026,
optimized 1–60 min; use Minute bars on the instrument's trading hours, Standard fills,
US Central platform clock for Mode4's 02:00–15:00 window (the post's times are platform
time). `BarsRequiredToTrade = 20` matches the archived Strategy5 setup; with the 55-period
RSS/EMA warmup, expect no signals until roughly bar 45.

## Exits, stops, targets, trailing, daily halts — what is documented vs chosen

- **Exits.** Documented per mode: Mode5's exit is the MACD cross in the opposite direction
  (Strategy5.cs sets 3/4). Mode4 has no published exit rule beyond the signal; I use the
  same cross-based reversal for all modes: a firing signal in the opposite direction
  reverses the position (AllEntries handling). This is the **chosen** shared design, because
  both component signals are cross-based and the June post says the enhanced versions keep
  the original ideas inside a common settings template.
- **Stops/targets.** The June post: "All strategies come with take profit and stop loss as
  TRUE in default. I set these to FALSE for all backtests shown above." So the class
  defaults `StopLossPoints`/`TakeProfitPoints` to 0 (off), matching the **published
  backtest conditions**; set them to replicate a stop/target run. Which of the two release
  defaults (TRUE) or the backtest setting (FALSE) you want is a choice the post makes easy
  to switch — the defaults below are the backtest ones.
- **Trailing stop / daily profit target / daily stop loss / max daily trades / drawdown
  limit.** The post lists these as enhanced controls (lines 231–252) but gives no values or
  algorithms beyond names; the enhanced *defaults* are not published. `TrailingStopPoints`
  is implemented with the simplest scheme that only tightens (long: trail =
  `High[0] − TrailingStopPoints`, ratcheted so it never falls below `Position.AveragePrice`
  plus half a tick; short: mirror). Daily profit target / daily stop loss / max daily trades
  / drawdown limit are declared parameters disabled at 0. Enabling any of them creates a
  documented **independent variant** with its own behavior — not a claim about the licensed
  edition's settings.
- **ModeAnd lookback.** The printed spec says "MACD crosses above its signal line" without a
  lookback; I used the 1-bar cross in `ModeAnd` (the post's pseudocode is the spec) and the
  2-bar lookback in `Mode5` (the source says so). `Mode4` uses a 2-bar cross consistent with
  the family idiom.
- **Mode4 window edges.** 02:00 included, 15:00 excluded (post: "only trades between 2am
  and 3pm"). Platform time; on a Central clock that is 03:00–16:00 ET.
- **Warmup.** No NaN test is used; MACD/ADX/RSS/DSI warm up at 0, so every strict
  inequality (cross, ADX rise, DSI threshold) is false during warmup — no entries can fire
  before the indicators settle. `BarsRequiredToTrade = 20` matches the archived Strategy5.
- **Opposing simultaneous signals.** If both a long and a short condition were true on one
  bar (possible in `ModeAny` if the two engines disagree), the long is evaluated first and
  wins; this cannot occur in `Mode4`/`Mode5`/`ModeAnd` because their long/short conditions
  are mutually exclusive on a given bar.
- **Flat indicators.** `Mode4`/`ModeAnd` require a strict ADX rise (`ADX[0] > ADX[2]`), so a
  flat ADX fails; `Mode5` thresholds are inclusive (`>=`/`<=`), matching Strategy5.cs.
- **Reversals while a position is open** book the closed trade via the strategy's execution
  updates; session-close exit is ON (archived Strategy5 behavior).

## Independent test cases

| # | Test | Setup | Expected |
|---|---|---|---|
| T1 | Mode5 long entry | Bar N: MACD below Avg for bars N-2..N-1, above at N; DSI = 91 | Long entered at bar N close (CrossAbove lookback 2, DSI ≥ 90). |
| T2 | Mode5 cross too old | Cross happened at N-3; still above at N | No entry (lookback window is 2 bars). |
| T3 | Mode5 DSI boundary | Same cross, DSI = 90 | Entry (inclusive `>=`). DSI = 89.99 → no entry. |
| T4 | Mode5 flat DSI | DSI input series flat (RSS constant) → DSI holds previous value (indicator behavior) | Threshold decides; no NaN entries. |
| T5 | Mode4 rising ADX | ADX[2]=26, ADX[0]=27, cross up | Entry (27>25 and 27>26) inside window. |
| T6 | Mode4 flat ADX | ADX[2]=27, ADX[0]=27, cross up | No entry (rise test is strict). |
| T7 | Mode4 window edges | Cross at 01:59 / 02:00 / 14:59 / 15:00 | Blocked / entry / entry / blocked respectively. |
| T8 | ModeAnd strictness | MACD cross + DSI 92 but ADX 20 | No entry (all four conditions required). ADX 30 rising → entry. |
| T9 | ModeAny disagreement | Bar N satisfies only Mode5 | Entry (either fires). Bar N+1 satisfies only Mode4 → reverses/exits per position state. |
| T10 | Reversal | Long open; Mode5 short condition fires | One short order closes the long (AllEntries); the long trade is booked. |
| T11 | Opposing same bar (ModeAny only) | Long and short conditions both true | Long wins (evaluation order), documented. |
| T12 | Session close | Position open at last bar | Flattened at session close (IsExitOnSessionCloseStrategy true). |

Verification status: **source inspection + specification + native compile (N) + historical replay (R)**
(2026-11-23, a7-max). On NQ 15-min, 2023–2026: Mode5's entries are a near-exact subset of the keyed
`Strategy5_Enhanced_LIC` build (2,042 of 2,043 entry-times shared), and Mode4 overlaps the keyed
`Strategy4_Enhanced_LIC` build on 79 % of its entries — but each keyed build trades more (≈1.9× for Mode5)
and the P&L diverges. The June builds ship stop loss and take profit switched on (the post says its
backtests ran them off), while this class defaults them off, and the Analyzer's bars-required and slippage
defaults also differed between the pairs. So these modes reproduce the **documented signal core**, not the keyed builds
trade-for-trade; the keyed `Strategy4455_LIC` (740 trades) is more selective still and its intended
counterpart is ModeAnd/ModeAny (not yet replayed). The byte-verified `Strategy5.cs` remains the strongest
source-level check for Mode5. See [replay/RESULTS.md](replay/RESULTS.md).
