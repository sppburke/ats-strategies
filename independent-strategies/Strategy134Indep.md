# Strategy134Indep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on all 20 recorded runs: byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for the July 2026 ATS Strategy 134, `Strategy134_Enhanced_LIC`. The source uses the built-in `Swing` indicator. The July post places Strategy 134 in the early evening and withholds the mechanics. The implementation comes from the UI-visible settings, the archived open Swing and bounce examples, and tests of fixed readings against the trade exports. [July post:64](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L64) [July post:89](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L89)

The local model matches all 164 primary NQ trades in the covered period. This worktree run is void under the task's hard rule because a replay-format reference inadvertently surfaced an unrelated license fingerprint in tool output. [FINDINGS.md](replica/Strategy134/FINDINGS.md)

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table below.

## The rule

At each primary bar close after `BarsRequiredToTrade`, use the platform clock and the configured window. The default entry window is `17:30 <= time < 22:45` Central. Market orders fill at the next bar open in the Analyzer and carry that next bar's close timestamp.

```text
outside enabled window:
    if FlattenAtWindowEnd, submit the side-specific market exit when positioned
    return

support = Swing(SwingStrength).SwingLow[0]
resistance = Swing(SwingStrength).SwingHigh[0]

long:  exit as ExitLong  when Close[0] < support
short: exit as ExitShort when Close[0] > resistance

flat with both levels available:
    long  as BounceOffSupport        when Close[1] <= support    and Close[0] > support
    short as RejectionFromResistance when Close[1] >= resistance and Close[0] < resistance
```

Direction filters entries. Both closes in each comparison use the **current** confirmed swing level. The entry requires a strict reclaim and permits the earlier close to equal the level. Exit compares the close to the current adverse level with a strict inequality. Entries and exits are market orders. The platform's session-close flatten remains enabled.

## What is documented, what comes from the panel, and what was measured

| Element | Evidence | Status |
|---|---|---|
| Early-evening NQ deployment | [July post:89](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L89) [Strategy catalog:37](../strategies/strategy-134.md#L37) | Documented. The debut withholds entry and exit mechanics. |
| Window, enablement, flatten, size, direction and strength | [Primary meta.json:37](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy134_Enhanced_LIC/meta.json#L37) | Panel. `true`, `173000`, `224500`, `true`, `1`, `Both`, `5`. |
| 34-minute Last bars and Analyzer execution defaults | [Primary meta.json:44](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy134_Enhanced_LIC/meta.json#L44) [Primary meta.json:54](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy134_Enhanced_LIC/meta.json#L54) | Panel. Standard fills, zero slippage, 20 bars required, 256-bar max lookback, one entry per direction, AllEntries, session-close exit, strategy quantity, GTC. |
| Swing level semantics | [Standard @Swing.cs:129](../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs#L129) [Standard @Swing.cs:340](../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs#L340) | Open reference. Public `SwingLow` and `SwingHigh` series retain the last confirmed values. Native source calls the installed standard indicator. |
| Bounce and rejection readings | [WyckoffStrategy.cs:50](../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs#L50) [WyckoffStrategy.cs:74](../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs#L74) Analysis output (`replica/Strategy134/analysis/model_NQ.txt`, regenerable, not committed) | Open analogue and measured. The two-close reading (`E10`) predicts 163/163 next NQ entries and covers 164/164 oracle signal bars. The open example's wick reading (`E01`) predicts 70/163 next entries. |
| Exit against current adverse level | Analysis output (`replica/Strategy134/analysis/model_NQ.txt`, regenerable, not committed) ES output (`replica/Strategy134/analysis/model_ES.txt`, regenerable, not committed) | Measured. `X02` gets 164/164 NQ exits, including all 53 submitted inside the window. ES, YM and RTY distinguish the strict exit inequality from an inclusive one. |
| Window convention | [Strategy49_A_Enhanced.cs:95](../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy49_A_Enhanced.cs#L95) Window checks (`replica/Strategy134/analysis/window_replay.txt`, regenerable, not committed) | Open Wave 4 precedent for half-open and overnight windows. The four local series have zero bars stamped at the default boundaries. |
| Signal and exit names | [Primary trades.csv:1](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy134_Enhanced_LIC/trades.csv#L1) Oracle census (`replica/Strategy134/analysis/census.txt`, regenerable, not committed) | Measured. Names appear exactly as written in the rule. |

## Behaviour notes

- A close at 17:34 can submit the first entry, which the Analyzer stamps 18:08. A signal at 22:40 fills on the bar stamped 23:14. The 23:14 bar is outside the window and can submit the exit stamped 23:48.
- An exit fill at a bar open frees that same bar to submit the next entry at its close. The primary run shows 19 same-session re-entries stamped one bar after the preceding exit. All 29 same-session re-entries were in the same direction as the preceding trade.
- A newly confirmed swing affects both close comparisons. The comparison does not use a saved copy of the previous bar's Swing level.
- With the time filter enabled, bars outside the window run the flatten check and skip the signal rules. With the filter disabled, the signal rules can run throughout the session and the platform still applies its session-close setting. A custom window that crosses midnight uses the same inclusive-start, exclusive-end clock convention.

## Compile and run

1. Copy `Strategy134Indep.cs` to `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile with F5 in the NinjaScript Editor. It uses the standard NT8 Swing indicator.
2. Set the platform clock to US Central. In Strategy Analyzer choose `Strategy134Indep`, NQ 12-26, Last, Minute 34, the recorded date range, and `<Use instrument settings>`. Use merge back-adjusted history, Break at EOD on, commission off and strategy order quantity. The strategy sets the code-level execution defaults from the panel.
3. Use the replay dates and instruments in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy134/RESULT.json) for all saved oracles.

## Independent test cases

| # | Setup | Expected |
|---|---|---|
| T1 | Flat, eligible bar, confirmed support 100, previous close 100, current close 101 | Submit `BounceOffSupport`. Previous close equality qualifies. |
| T2 | Flat, eligible bar, support 100, previous close 101, low 99 and close 102 | The long condition fails. The wick alone cannot produce an entry. |
| T3 | Flat, resistance 120, previous close 121, current close 119 | Submit `RejectionFromResistance`. |
| T4 | Long, support 100, current close 100, next bar close 99 | Hold at equality. Submit `ExitLong` at 99. |
| T5 | Short, resistance was 120 at entry, current confirmed resistance is 122, current close 121 | Hold. Submit `ExitShort` when the close goes strictly above the current resistance. |
| T6 | A long signal at 22:40 and default flatten enabled | Entry stamped 23:14. Submit the exit at 23:14, stamped 23:48. |
| T7 | ES fit run starts 2023-01-02 at bar close 17:34, with the saved 20-bar minimum | The 19:16 short signal is ineligible. Bar index 20 first arrives at 04:54 on January 3. |
| T8 | A market exit fills at the next bar's open | MAE and MFE include that exit open, and the position has no exposure to the rest of the exit-fill bar's range. |

## Local verification (before the native runs)
The Python replay of NQ 12-26 Minute 34 from 2023-01-01 through 2026-11-13 reproduced **164/164** primary trades field for field, with no extra trades, for **+$25,915**. Locally generated CSVs matched both saved shorter NQ exports and the ES and YM fit exports byte for byte. RTY matched all 149 trades in its warmed overlap. Native NinjaTrader 8.1.7.2 compilation and that platform's export parity for all 368 primary trades are unverified. The local history covers 164 primary trades. [FINDINGS.md](replica/Strategy134/FINDINGS.md) Local replay output (`replica/Strategy134/analysis/window_replay.txt`, regenerable, not committed)

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **20 of 20 runs match the keyed build**: 20 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy134Indep` | `doc_Strategy134_Enhanced_LIC` | NQ 12-26 | Minute 34 | 01/01/2019–11/13/2026 | 368 | +$48,490 | `1b98b2758114…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC` | 6J 12-26 | Minute 34 | 01/01/2023–11/13/2026 | 362 | +$206 | `ddebcd4b413e…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__6B` | 6B DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 252 | +$988 | `e0c0d5246a39…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__6E` | 6E DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 258 | +$1,475 | `86f8531e98fd…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__6J` | 6J DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 362 | +$206 | `ddebcd4b413e…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__CL` | CL DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 210 | +$4,220 | `fec99bd2551c…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__ES` | ES DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 164 | −$9,075 | `4cc54315a7db…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__GC` | GC DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 275 | +$4,240 | `bf9b7c480bdb…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__HG` | HG DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 304 | +$5,762 | `020e0efe389d…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__NG` | NG DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 148 | +$1,480 | `4cdfb1c777be…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__NQ` | NQ DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 164 | +$25,915 | `ee7c8f5f5bfa…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__RTY` | RTY DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 167 | +$5,875 | `acba6f39196e…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__SI` | SI DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 297 | +$36,525 | `276b98a206db…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__YM` | YM DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 129 | +$510 | `b03be17a6c1a…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__ZB` | ZB DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 214 | −$1,156 | `f9f3ebae38bc…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__ZC` | ZC DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 120 | −$300 | `bb5a983a7de8…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__ZN` | ZN DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 219 | −$1,031 | `822ed953bbf1…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__ZS` | ZS JAN27 | Minute 34 | 01/01/2023–11/13/2026 | 127 | +$188 | `9b16be2552c9…` identical |
| `Strategy134Indep` | `fit2023_Strategy134_Enhanced_LIC__ZW` | ZW DEC26 | Minute 34 | 01/01/2023–11/13/2026 | 94 | +$525 | `36bea8303450…` identical |
| `Strategy134Indep` | `key_Strategy134_Enhanced_LIC_key` | NQ 12-26 | Minute 34 | 11/01/2025–11/13/2026 | 63 | +$17,520 | `69fe4ed42782…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
