# Strategy 131 Round 4 findings

> **Native results (2026-11-26).** NinjaTrader 8.1.9.1 ran this round's class on the four recorded runs and 22 probes of the keyed build. Twenty match: 15 with byte-identical exports and five where neither build trades. The six with `RequireOppositeDelta = false` contain every keyed trade plus 506 extra trades (the local replay below counts 618). The class is now the top-level clone: see *Native verification* in [Strategy131Indep.md](../../Strategy131Indep.md). Where the text below calls native runs pending, it predates those results.

**Verdict: partial.** The revised rule matches all four recorded runs and all 16 successful probes with `RequireOppositeDelta = true` in the Python replay. It also reproduces all **32,535 keyed rows** across the six delta-disabled probes, including exit prices and excursions, while producing **618 surplus trades**. The two initial direction attempts failed and contain stale exports. Native compilation and replay of this revision remain unverified. [Revised C# class](../../Strategy131Indep.cs) · [Per-run results](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/RESULT.json) · [Remaining row differences](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/filtered_differences.csv)

## The delta is a change between time-filtered closes

At each submission close, look back to the **two most recent earlier bars whose close stamps were inside the configured window**. Subtract the older close from the newer close. A long requires a strictly negative result and a short requires a strictly positive result. Each in-window close feeds this history, including during an open position. Bars outside the window leave the history alone. The same close-only rule reproduces the Minute and BidAsk Volumetric probes. [Fixed reading and alternatives](analysis_r4/READINGS.md) · [Scores on every valid run](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/filtered_scores.csv)

| Submission | Delta being tested |
|---|---|
| First close inside the window | Final close minus penultimate close of the preceding active window |
| Second close inside the window | First close of the new window minus final close of the preceding active window |
| Later consecutive closes | The ordinary close-to-close change on the setup bar, which already agrees with the entry side |

The last case makes opposition impossible. A clock that admits every bar has the same effect from the start of the trading history. On the supplied feeds the 17:05–17:00 window admits every bar, so it and `EnableTimeFilter = false` each produce zero trades with the delta switch enabled. Moving `StartTime` changes the first inside observation. Moving `EndTime` changes the preceding window's stored pair. Of the base and 22:00-end probes, 43 trades are shared, 33 are base-only and 21 are 22:00-end-only. The end-time change affects entry selection even on trades that finish well before either cutoff. [Replay comparison](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/filtered_log.txt) · [First-slot diagnostic](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/slot_diagnostics.txt)

On February 28, 2023, the preceding window's 01:20 and 01:25 closes were both 15521. The 21:30 submission sees zero delta and stays flat. The 21:30 close is 15520.75, so the 21:35 submission sees −0.25 and sends the long that fills at 21:40. This resolves that displaced fill and the other five in the long Minute record.

| Successful delta-enabled probe | Minute 2019–26 | Minute 2025–26 | Volumetric 2025–26 |
|---|---:|---:|---:|
| Base | 76/76 | 14/14 | 12/12 |
| Time filter off | 0/0 | 0/0 | 0/0 |
| 17:05–17:00 window | 0/0 | | 0/0 |
| ADX threshold 0 | 373/373 | | |
| Long / Short | 36/36 and 40/40 | | |
| Start 21:25 / 21:35 / 22:00 | 57/57, 65/65 and 60/60 | | |
| End 22:00 | 64/64 | | |
| Flatten off | 76/76 | | |

Cells show exact rows over keyed rows. Predicted totals agree in every cell. The four recorded runs match **76/76, 14/14, 12/12 and 3/3**, in export order. As comparisons, with the selected timing, native Volumetric bar delta yields 4 exact rows from 70 predicted in the 12-trade base probe, and differencing native cumulative delta yields 5 from 71. The replay identifies the filtered close rule without a bid/ask input. [Filtered-history score ledger](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/filtered_scores.csv)

## Entry, reversal and risk with the delta switch disabled

At submission close `[0]`, scan the entire enabled window, or the entire session when the time filter is off. The window includes its start and excludes its end. When flat, evaluate setup `[1]`. For a long, the EMA of `(Close − previous Close) × Volume`, its slope, the MACD line and its slope must all be positive. For a short, all four must be negative. ADX at `[1]` must reach the panel floor. The direction switch selects the allowed side. The class also checks setup-bar close change in the trade direction, which is implied by the retained Force level and slope for the tested EMA and positive volume. Entry is a market order at the next bar open in standard historical replay. The setup uses Force 14, MACD 12/26/9 and ADX 14 from the panel. [Entry and timing controls](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/engine_scores.csv)

- Exit to flat when either setup-bar Force slope or MACD line slope opposes the open position. Adding the MACD branch resolves three long all-session reversal rows beyond the Force-only reading.
- The first outside close after the enabled window queues `FMA_WinClose` when flattening is enabled. That order wins when both reversal and flattening trigger on the same bar. The default 01:30 boundary queues at 01:30 and fills at the open of the bar stamped 01:35. The long windowed delta-disabled export contains 160 such fills. The Analyzer handles session-close exits.
- Place the initial stop 200 ticks from the fill, using the panel setting. A favorable close at least 200 ticks from the fill arms the trail, which stays armed for the trade. The stop ratchets 200 ticks from the best favorable high or low achieved while managing the position. The replay counts complete held bars for excursions and includes the exit fill. On a stop bar, it uses the fill for the adverse move and carries forward the earlier MFE. The stop-bar treatment matches the excursions in the exports. [Risk scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/risk_scores.csv) · [Stop diagnostics](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/risk_diagnostics.txt) · [Final reversal scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/residual_scores.csv)

| Delta-disabled probe | Keyed rows | Predicted trades | Exact rows | Surplus | Missing keyed rows |
|---|---:|---:|---:|---:|---:|
| Minute 2019–26, window | 3,573 | 3,584 | 3,573 | 11 | 0 |
| Minute 2019–26, all session | 22,207 | 22,529 | 22,207 | 322 | 0 |
| Minute 2025–26, window | 552 | 555 | 552 | 3 | 0 |
| Minute 2025–26, all session | 2,946 | 3,093 | 2,946 | 147 | 0 |
| Volumetric 2025–26, window | 513 | 516 | 513 | 3 | 0 |
| Volumetric 2025–26, all session | 2,744 | 2,876 | 2,744 | 132 | 0 |

The surplus trades pass the lagged setup on the supplied bars while the replay is flat. In the long all-session probe, 318 of 322 follow a keyed trade in the same direction, and 280 of those follow a keyed trade whose MFE reached the trail trigger. For example, after the keyed short closes at 21:40 on March 18, 2020, the replay finds five more eligible shorts before the window ends. All of the supplied keyed entries and exits still match. The trade lists leave the missing suppression mechanism unresolved. Fixed stop/reversal re-entry delays and retaining a same-side block after a trail-sized move drop genuine keyed trades, so the class keeps ordinary flat-state entry handling. [Surplus entry diagnostics](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/extra_diagnostics.csv) · [Re-entry control scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/residual_scores.csv) · [Final discrepancy ledger](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/filtered_differences.csv)

## Export verification and scoring

The Minute base probes are byte-identical to both their November 17 keyed exports and the corresponding November 25 controls. The Volumetric base is byte-identical to the November 25 2025–26 keyed export. All four recorded copies also match their provenance exports. `FlattenAtWindowEnd = false` is byte-identical to the long Minute base. The initial `pr819` Long and Short attempts have error status, lack applied panel readback, and both contain a byte-identical copy of the 2,946-row short-window all-session delta-disabled export. The successful `pr819f` direction probes did apply the enumerated choices. The five zero-trade probes report zero in metadata and omit `trades.csv`. [Hash comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/export_hashes.json) · [Probe and recorded-run inventory](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/RESULT.json)

Scoring used native NT bar dumps and applied panel values. Row fidelity includes side, quantity, instrument, timestamps, prices, order names, P&L, commission, MAE, MFE, points and mode. Row index is ignored. The selected replay also checks order for each fully matching export. The July post supplies the overnight NQ Volumetric deployment and withholds the engine. Round 3 supplies the starting indicator and fill model. The metadata reader checks restricted field names before decoding allowlisted values. All inputs and analysis stayed local. [Author's July post](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L56) · [Round 3 findings](FINDINGS_R3.md) · [Volumetric dump source](../../../../ats-strategies-backtests/2026-11-24-replication/_tools/VolDump.cs)

**3,098 fixed readings** are recorded across the stages, with **78,982 per-run scores**, including the forced-entry risk comparisons and baselines repeated across stages. Periods, thresholds, stops and window times came from the panel and starting model. The comparison selected among fixed formulas and bar timings. [Reading definitions](analysis_r4/READINGS.md)

| Stage | Readings | Ledger |
|---|---:|---|
| Entry and exit setup | 28 | [Engine](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/engine_scores.csv) |
| Joint risk readings | 49 | [Risk](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/risk_scores.csv) |
| Window delta and fallback | 2,012 | [Delta](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/delta_scores.csv) |
| Earlier window and session context | 573 | [Context](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/context_scores.csv) |
| Boundary snapshots | 414 | [Boundary](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/boundary_scores.csv) |
| Filtered close history | 6 | [Filtered](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/filtered_scores.csv) |
| Residual engine checks | 16 | [Residual](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_131/analysis/residual_scores.csv) |

Run the standard-library Python stages from this directory. The package step validates the queue inventory, hashes, score coverage and the delivered class's defaults and panel.

```sh
python3 -B analysis/engine_pass.py > analysis/engine_log.txt
python3 -B analysis/inspect_risk.py > analysis/risk_diagnostics.txt
python3 -B analysis/risk_pass.py > analysis/risk_log.txt
python3 -B analysis/delta_pass.py > analysis/delta_log.txt
python3 -B analysis/context_pass.py > analysis/context_log.txt
python3 -B analysis/boundary_pass.py > analysis/boundary_log.txt
python3 -B analysis/inspect_delta.py > analysis/slot_diagnostics.txt
python3 -B analysis/residual_pass.py > analysis/residual_log.txt
python3 -B analysis/inspect_extras.py > analysis/extra_log.txt
python3 -B analysis/filtered_pass.py > analysis/filtered_log.txt
python3 -B analysis/write_result.py
```
