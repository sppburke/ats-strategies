# Strategy5EnhancedIndep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on all 3 recorded runs: byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for ATS Strategy 5 Enhanced, published June 11, 2026 as `Strategy5_Enhanced_LIC`. It uses standard NT8 `MACD` and `RSS`, plus the author's open `DoubleStochasticsinput`. The implementation follows the published rule, open source and the Strategy Analyzer panel. Trade exports supplied the measurements. [Strategy 5 catalog:25](../strategies/strategy-5.md#L25)

**Local result.** The independent minute-bar replay matches all **3,818** 15-minute trades and all **418** 44-minute trades on timestamps, side, quantity, signal labels, prices, P&L and fees. Native NT8 compilation and replay are pending. The 5,451-trade Range 36 oracle requires native range data.

## The rule

At each primary bar close after the 50-bar guard, use MACD 12/26/9 and DoubleStochastics period 10 applied to RSS 10/40/5 of the close.

- Enter `Long` when MACD crosses above its average on either of the two most recent bar pairs and the current DoubleStochastics is at least 90. Enter `Short` on the mirrored cross when DoubleStochastics is at most 10.
- A compatible signal enters from flat. An opposing entry signal reverses a held position through the managed entry order. NT8 labels that trade's exit `Close position`.
- With no qualifying reversal, close a long on a one-bar MACD cross below its average, or a short on a one-bar cross above. The signal label is `MACD Exit`.
- Attach a 40-tick stop and 80-tick target measured from the fill. Standard historical fills and NT8's session-close exit are enabled. Slippage is two ticks.

## What is documented, what comes from the panel, what was measured

| Element | Status and source |
|---|---|
| MACD and RSS settings, DS on RSS | **Documented and panel.** MACD fast/slow/smooth 12/26/9 and RSS EMA1/EMA2/Length 10/40/5. The open source passes RSS as the DS input and supplies period 10. [January post:61](../content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md#L61), [January post:71](../content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md#L71), [Strategy5.cs:65](../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs#L65) |
| Entry lookback and DS thresholds | **Documented and panel.** The open source uses NT8's two-bar crossing window and inclusive thresholds. The strict thresholds in the 2021 prose tie on these data. [January post:63](../content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md#L63), [Strategy5.cs:81](../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs#L81), Panel (`replica/Strategy5Enhanced/analysis/profile.txt`, regenerable, not committed) |
| Reversal, MACD exit and re-entry | **Open source and measured.** Entry checks precede MACD exits. Reversal takes precedence when both qualify. A trade stopped on the fill bar can reuse the cross on the following evaluation. [Strategy5.cs:81](../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs#L81), [Strategy5.cs:95](../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs#L95), [Readings and scores](replica/Strategy5Enhanced/FINDINGS.md#fixed-readings-and-scores) |
| Stops, targets and session close | **Panel and measured.** The June post lists both brackets as default-on. The panel gives 40 and 80 ticks, and the replay confirms fill-relative prices and fill-bar activation. [June post:231](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L231), [June post:252](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L252), Panel (`replica/Strategy5Enhanced/analysis/profile.txt`, regenerable, not committed) |
| Entry and exit labels | **Measured.** `Long`, `Short` and `MACD Exit` are explicit. NT8 supplies `Close position`, `Stop loss`, `Profit target` and `Exit on session close`. Oracle census (`replica/Strategy5Enhanced/analysis/profile.txt`, regenerable, not committed) |
| Optional gates | **Documented and panel.** The June post lists session, week-of-month, trailing, daily and drawdown controls. Their exact triggered behavior cannot be identified from these default-off runs. [June post:84](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L84), [June post:231](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L231), Panel (`replica/Strategy5Enhanced/analysis/profile.txt`, regenerable, not committed) |
| Analyzer defaults | **Panel.** On-bar-close decisions follow the original code. The run uses Standard fills, no fill on limit touch, slippage 2, 50 required bars, 256 lookback, one entry per direction, AllEntries, GTC, session-close exits and strategy quantity 1. [Strategy5.cs:36](../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs#L36), Analyzer panel (`replica/Strategy5Enhanced/analysis/profile.txt`, regenerable, not committed) |

## Behavior that follows from the rule

- A MACD cross remains eligible on the next bar. If a bracket flattens the position during the first fill bar, the next bar-close evaluation may submit another entry from that same cross.
- On the second eligible bar, the MACD can have crossed back in the other direction. The source's lookback still finds the earlier cross. Requiring today's MACD to stay on the crossed side removes 185 correct conditional predictions in the stable 15-minute sample.
- An opposing qualifying entry uses NT8's managed reversal. An opposing MACD cross without a qualifying entry submits the named market exit. A fresh signal is eligible on a bar where a prior MACD exit filled.
- Stops, targets, same-bar fills and session exits go through NT8 in the C# strategy. The Python simulator's virtual high/low path, closing slippage cap and interrupted-session stamp handling are observations about historical fills and bars.

### Optional controls

The default-off options are functional independent readings. The session filter gates entries on platform time, includes the start, excludes the end and supports overnight windows. The week filter uses calendar days 1–7, 8–14, 15–21, 22–28 and 29–end. Daily entry limits count filled entry orders once and reset on the instrument's trading day. Daily P&L gates use realized strategy P&L. The drawdown gate uses peak-to-current cumulative realized return, computed by dividing each realized trade's P&L by its absolute entry notional. Gates apply to new entries and reversals, while exits stay active.

The trailing stop activates from the bar close at the configured favorable distance, starts at break-even, and advances in configured steps. It tightens an enabled fixed stop. With the fixed stop disabled it uses explicit managed exit orders. In that mode, an opposing entry signal flattens first when a resting exit order is active and a subsequent bar can qualify for entry. The three oracles leave the optional session, week, trailing, daily and drawdown options disabled.

## Clock

Use **US Central** and the instrument trading hours template. CME ETH minute bars are end-labelled and aligned to 17:00 Central. A market order submitted at bar N's close fills at N+1's open and is stamped with that fill bar's end time. Session start/end inputs use HHMMSS. The defaults `83000` and `150000` represent 08:30 and 15:00 platform time.

## Compile and run

1. Copy [Strategy5EnhancedIndep.cs](Strategy5EnhancedIndep.cs) to `Documents\NinjaTrader 8\bin\Custom\Strategies\`.
2. If the author's identical open indicator is absent from the install, copy [DoubleStochasticsinput.cs](DoubleStochasticsinput.cs) to `bin\Custom\Indicators\`. It is byte-identical to the open Strategy 5 archive member. Use the standard NT8 RSS indicator.
3. Compile in the NinjaScript Editor. Select `Strategy5EnhancedIndep` in Strategy Analyzer and use a run from [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy5Enhanced/RESULT.json). Use Last data, instrument trading hours, break at EOD, strategy quantity, no commission, and the default strategy inputs for these oracle comparisons.

## Independent test cases

| Case | Setup | Expected |
|---|---|---|
| T1 | Flat, current upcross, DS = 90 | Submit `Long`. Fill next bar at open plus two ticks, capped at its high. |
| T2 | Flat, previous-bar downcross, DS = 10 | Submit `Short`. Fill next bar at open minus two ticks, capped at its low. |
| T3 | The only upcross was two bars before the evaluated bar | No long order from that cross. |
| T4 | Upcross one bar ago, downcross now, DS above 90 | The long remains eligible through the two-bar lookback. |
| T5 | Long stopped on its fill bar and the same upcross is still in the window at that bar's close | The next bar can fill a second `Long`. |
| T6 | Open long sees a downcross, DS above 10, and no bracket hit | Submit `MACD Exit` for the next open. Shorts mirror this behavior. |
| T7 | Open long sees downcross and DS ≤ 10 | Submit a short reversal. The long closes as `Close position`, and a new `Short` is booked at the same stamp. |
| T8 | Long fills at 20,000.50 | Stop at 19,990.50 and target at 20,020.50. Both are eligible on the fill bar. The target requires penetration. |
| T9 | Remaining position on the final session bar | Exit is labelled `Exit on session close`, with adverse slippage capped by that bar. |
| T10 | Enabled session window 21:30–01:00 platform time | The 21:30 bar can signal. The 01:00 bar cannot open or reverse a trade. |
| T11 | Enabled trail with default steps, long position closes 30 favorable ticks from fill | The next stop is at break-even. A close 40 favorable ticks from fill locks 10 ticks, subject to existing protection. |
| T12 | A configured daily realized limit or trade count is reached | New entries and reversals are gated for that trading day. Existing risk exits stay active. |

## Local verification (before the native runs)
| Local comparison, full run dates | Conditional next entries | Exit-only replay | Independent entries shared | Identical executions | Net P&L per build |
|---|---:|---:|---:|---:|---:|
| NQ DEC26 Minute 15, 2023-01-01 → 2026-11-13 | 3,817/3,817 | 3,818/3,818 | 3,818/3,818 | 3,818/3,818 | −$97,135 |
| NQ 12-26 Minute 44, 2025-11-01 → 2026-11-13 | 417/417 | 418/418 | 418/418 | 418/418 | +$5,530 |

The checksums compare ten canonical execution fields in trade order. Native Analyzer CSV byte equality, including MAE/MFE, remains unverified. Range 36 replay also remains unverified because local one-minute data lack the intrabar tick sequence. [FINDINGS.md](replica/Strategy5Enhanced/FINDINGS.md), Local replay (`replica/Strategy5Enhanced/analysis/replay.txt`, regenerable, not committed)

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **3 of 3 runs match the keyed build**: 3 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy5EnhancedIndep` | `cmp_S5Enh_LIC_NQ15_key2` | NQ 12-26 | Minute 15 | 01/01/2023–11/13/2026 | 3,818 | −$97,135 | `86f88a76f1ef…` identical |
| `Strategy5EnhancedIndep` | `doc_Strategy5_Enhanced_LIC` | NQ 12-26 | Range 36 | 08/13/2026–11/13/2026 | 5,451 | −$94,835 | `edca70f6188d…` identical |
| `Strategy5EnhancedIndep` | `key_Strategy5_Enhanced_LIC_key` | NQ 12-26 | Minute 44 | 11/01/2025–11/13/2026 | 418 | +$5,530 | `0776ad544cb2…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
