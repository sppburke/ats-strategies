# Strategy2EnhancedIndep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on both recorded runs: byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

This standalone NinjaScript class implements the all-filters-off configuration of the January 2026 ATS Strategy 2 Enhanced edition. It uses the standard NinjaTrader 8 MACD, ADX and ADXR indicators. The evidence includes the author's posts, open Strategy 2 source, the supplied Analyzer panel and the two historical exports. The local Python simulation produced a byte-identical trade export for the complete shorter run and for the primary run's 1,055-trade warm-up-adjusted slice. The handoff is marked **blocked** because an initial preview of the reference replay documentation exposed an unrelated license fingerprint. [Findings](replica/Strategy2Enhanced/FINDINGS.md)

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table below.

## The rule

At each bar close after 20 loaded bars, evaluate MACD(12,26,9), ADX(14), and ADXR(10,14). The final bar of a session does not generate new entries when exit on session close is enabled.

```text
MACD >= MACD signal and ADX crosses above ADXR in one bar:
    EnterLong(DefaultQuantity, "LongEntry") if longs enabled and not already long.

MACD <= MACD signal and ADX crosses below ADXR in one bar:
    EnterShort(DefaultQuantity, "ShortEntry") if shorts enabled and not already short.
```

An opposing managed entry reverses the held position, producing `Close position` for its exit. Market orders fill at the next bar's open and use the fill bar's closing timestamp. A position remaining on the final bar exits through NinjaTrader's native `Exit on session close` handling.

## What is documented, what comes from the panel, and what was measured

| Element | Basis | Source |
|---|---|---|
| MACD uses 12, 26 and 9. ADX uses 14. | Documented and open-source. | [Original post:56–61](../content/strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md#L56) [Strategy2.cs:64–66](../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs#L64) |
| ADXR uses ADX(14) and averages its current and ten-bars-ago values. | Open-source and measured. Using a 14-bar lag from the prose drops primary conditional entries from 1,054 to 102. | [Original post:62](../content/strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md#L62) [@ADXR.cs:47–60](../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Indicators/@ADXR.cs#L47) |
| MACD level with ADX/ADXR crossing at lookback 1. | Documented, open-source and measured. Requiring the MACD to cross on the same bar instead gives 80/1,054 conditional entries. | [Original post:70–79](../content/strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md#L70) [Strategy2.cs:78–90](../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs#L78) [Enhanced post:47–51](../content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md#L47) |
| Both directions enabled and enhancements disabled by default. | Supplied Analyzer panel. The author explicitly describes the all-filters-off baseline. | [Enhanced post:132–136](../content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md#L132) [Strategy defaults](Strategy2EnhancedIndep.cs#L42) |
| On bar close, 20 required bars, standard historical fills, zero slippage, one entry per direction, exit on session close. | Supplied Analyzer settings and original source. The 30-second native session-close setting is from the open strategy. | [Strategy2.cs:40–57](../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs#L40) |
| `LongEntry`, `ShortEntry`, managed reversals, final-bar fills and session closes. | Measured on both trade exports. | Oracle characterization (`replica/Strategy2Enhanced/analysis/profile_oracles.txt`, regenerable, not committed) Replay (`replica/Strategy2Enhanced/analysis/replay.txt`, regenerable, not committed) |
| Window starts and indicator seeding. | Exact from a separate Analyzer start on the shorter oracle. The two exports differ on the shorter run's first trading day. | Replay (`replica/Strategy2Enhanced/analysis/replay.txt`, regenerable, not committed) |

## Behavior notes

- Use the platform clock on US Central and the instrument's CME US Index Futures ETH template. Regular 36-minute bars end at 17:36, 18:12, and so on up to 15:48. The last regular-session bar ends at 16:00 and is 12 minutes long. Scheduled early closes clip the last bar to their own end.
- An opposite signal can reverse on the same timestamp even on the last bar. The reversal happens at the final bar's open, and the new position exits at the bar's close. The two fills both carry the final-bar timestamp. A same-direction signal leaves the position open.
- The Analyzer starts the indicators from the first loaded bar of the requested range. The November 2025 run uses its own seed. Slicing a longer Analyzer run does not reproduce its first two entries.
- The enabled session filter is inclusive at both displayed times and supports a midnight-spanning interval. The week filter uses the bar's calendar day, grouped into 1–7, 8–14, 15–21, 22–28 and 29–31. The fixed stop and target use NinjaTrader's native ticks-from-fill handling. The optional daily gates reset per CME session, use closed strategy P&L and count each filled entry order once. Their enabled behavior is an independent reading of the post and has no oracle coverage. [Enhanced post:86–100](../content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md#L86) [Enhanced post:111–117](../content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md#L111)
- All panel fields are exposed, including the controls that require more evidence. Configuration rejects enabled HMM and adaptive direction because their score tables and direction mapping are unavailable. It also rejects enabled trigger trailing and drawdown because the available specification leaves the trailing activation/amendment mechanics, stop precedence and drawdown equity basis open. All four are off in both replay configurations. [Enhanced post:87–110](../content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md#L87) [Workflow §3](WORKFLOW.md#L141)

## Compile and run

1. Copy `Strategy2EnhancedIndep.cs` into `Documents\NinjaTrader 8\bin\Custom\Strategies\`.
2. Compile in the NinjaScript Editor on NT 8.1.7.2. The class uses standard NT8 indicators.
3. In Strategy Analyzer use Last, Minute 36, `<Use instrument settings>` trading hours, one contract and commission off. Compare both configurations in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy2Enhanced/RESULT.json), preserving each From and To date.

## Independent test cases

| # | Setup | Expected |
|---|---|---|
| T1 | Flat, MACD already above its signal, ADX crosses from below to above ADXR. | Submit `LongEntry`. Fill at the next bar's open and stamp it with the next bar's end. |
| T2 | Flat, MACD already below its signal and ADX crosses below ADXR. | Submit `ShortEntry` with the same fill convention. |
| T3 | MACD crosses above its signal while ADX stays above ADXR. | No entry. |
| T4 | A long is held and a qualified short signal fires. | `Close position` and `ShortEntry` at the same next-bar open and timestamp. |
| T5 | A qualified signal is generated on the penultimate bar with exit on session close enabled. | Fill at the last bar's open. Any open position exits at its close, even when both stamps are the same. |
| T6 | The setup first qualifies on the last bar. | Any held position closes natively. The setup produces no order in the next session. |
| T7 | A scheduled 12:15 early close with a held position and no reversal. | Exit at the 12:15 bar's close with the native label. |
| T8 | Longs disabled and an otherwise qualified long signal fires. | The long entry is suppressed. |
| T9 | Session filter enabled 08:30–15:00 and the signal stamp is 15:00 Central. | The session gate passes. A stamp after 15:00 fails. |
| T10 | Fixed stop and target enabled at default distances. | Native stops/targets 40/80 ticks from the entry fill. |

## Local verification (before the native runs)
| Comparison | Conditional next entry | Conditional exit by time, name and price | Identical free run | Net sim / oracle |
|---|---:|---:|---:|---:|
| Primary, 2022-12-21 09:48 to 2026-11-13 Central | 1,054/1,054 | 1,055/1,055 | 1,055/1,055 (100% recall and precision) | +$57,580 / +$57,580 |
| Entire secondary run, loaded bars from 2025-11-02 17:36 Central | 288/288 | 289/289 | 289/289 (100% recall and precision) | −$33,905 / −$33,905 |

The secondary CSV matches byte for byte using original row numbers. The primary local slice matches byte for byte when both slices are numbered from zero. The earlier primary history, native NT8 compilation, native exports and enabled enhancements remain unverified. Export checks (`replica/Strategy2Enhanced/analysis/verify_exports.txt`, regenerable, not committed) [Model derivation and alternative scores](replica/Strategy2Enhanced/FINDINGS.md)

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **2 of 2 runs match the keyed build**: 2 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy2EnhancedIndep` | `doc_Strategy2_Enhanced_LIC` | NQ 12-26 | Minute 36 | 01/01/2019–11/13/2026 | 2,159 | −$33,645 | `da478a48c985…` identical |
| `Strategy2EnhancedIndep` | `key_Strategy2_Enhanced_LIC_key` | NQ 12-26 | Minute 36 | 11/01/2025–11/13/2026 | 289 | −$33,905 | `d0ebfb6d6396…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
