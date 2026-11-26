# Strategy131Indep Round 2 findings

> **Superseded (2026-11-26).** Round 4 recovered the entry rule, and its class reproduces the keyed build at the recorded settings: [Strategy131Indep.md](../../Strategy131Indep.md). This record is kept as written; links to the class page now lead to the clone's page, and the earlier classes are in the repository history.

> **Native results.** This round-2 record analysed the native runs of the first version (2026-11-24). Its revision changed comments only and was not run. Round 3 (2026-11-25) then replaced the class: *Native verification* in [Strategy131Indep.md](../../Strategy131Indep.md) measures that revision, and [FINDINGS_R3.md](FINDINGS_R3.md) records it.

**Round 2 is partial.** The native five-minute replay reproduces all 144 long-run and 28 short-run candidate rows. Starting the same replay from the keyed entries reproduces all 76 long-run and 14 short-run exits, including MAE and MFE. The entry gate remains unresolved. Across 195 entry readings, none improved the long run while retaining every shared keyed trade. The C# revision is comments only and retains the validated Force-slope reversal.

## Native trade comparison

| Candidate run | Keyed trades | Candidate trades | Exact keyed rows | Extras | Missing | Entry recall | Entry precision |
|---|---:|---:|---:|---:|---:|---:|---:|
| `rep_Strategy131Indep_Min5_v3_0` | 76 | 144 | 70 | 74 | 6 | 92.11% | 48.61% |
| `rep_Strategy131Indep_Min5_v3_1` | 14 | 28 | 14 | 14 | 0 | 100.00% | 50.00% |

Identity is entry timestamp and side. An exact row agrees on all other export fields apart from the row index, including instrument, quantity, entry/exit prices and names, P&L, commission, points, MAE, MFE and mode. Every observed entry and exit in both versions is priced at its native fill bar open. The 14 short-run keyed rows also occur in the long run. The two displayed windows therefore overlap. Long-run trade ledger with all 76 keyed rows and 74 native extras (`replica/Strategy131/analysis_r2/rep_Strategy131Indep_Min5_v3_0_ledger.csv`, regenerable, not committed) · Short-run ledger with all 14 keyed rows and 14 native extras (`replica/Strategy131/analysis_r2/rep_Strategy131Indep_Min5_v3_1_ledger.csv`, regenerable, not committed)

### First divergence in the 2019–2026 run

Both exports start with the same long on January 3, 2019 at 21:40 CT. The first extra is candidate row 1 on **January 24, 2019 at 21:40 CT**. The next keyed entry is March 12 at 21:40 CT.

| CurrentBar | Close stamp CT | Open / high / low / close | Volume | Candidate decision |
|---:|---|---|---:|---|
| 4648 | 21:25 | 10409.25 / 10409.50 / 10405.25 / 10406.00 | 569 | The first slot's long setup fails because Force and MACD slopes and the close change are negative. |
| 4649 | 21:30 | 10406.00 / 10409.50 / 10405.75 / 10408.50 | 439 | The second slot's setup is long. Force is +496.362 and rises +92.483, the MACD line is +4.575 and rises +0.067, the close rises +2.50 and ADX is 35.411. |
| 4650 | 21:35 | 10408.25 / 10410.25 / 10407.75 / 10409.75 | 227 | The second slot is open. The candidate evaluates bar 4649 and submits `FMA_Long` with its Minute delta bypass. |
| 4651 | 21:40 | 10409.75 / 10411.50 / 10408.75 / 10410.50 | 335 | Long fills at 10409.75. The now-visible lagged Force change at bar 4650 is −28.348, so the candidate submits `FMA_RevExitLong`. |
| 4652 | 21:45 | 10410.75 / 10446.50 / 10410.25 / 10432.50 | 3913 | Exit fills at 10410.75 for +$20. |

The candidate's setup and submission rules account for the extra. The keyed export is flat on this date. The submission candle and close change both favor the candidate long, so a strict opposite price-signed proxy would suppress this one order. Those readings also suppress keyed orders elsewhere. Full first-divergence bars and indicators (`replica/Strategy131/analysis_r2/rep_Strategy131Indep_Min5_v3_0_first_divergence_bars.csv`, regenerable, not committed)

### First divergence in the 2025–2026 run

Both exports start with the same long on November 4, 2025 at 21:40 CT. The first extra is candidate row 1 on **November 6, 2025 at 21:40 CT**. The next keyed entry is November 30 at 21:35 CT.

| CurrentBar | Close stamp CT | Open / high / low / close | Volume | Candidate decision |
|---:|---|---|---:|---|
| 483049 | 21:25 | 26271.50 / 26285.25 / 26263.25 / 26285.25 | 452 | The first slot's short setup fails because Force and MACD slopes and the close change are positive. |
| 483050 | 21:30 | 26285.50 / 26289.00 / 26273.00 / 26279.50 | 447 | The second slot's setup is short. Force is −1918.922 and falls −100.204, the MACD line is −10.672 and falls −0.321, the close falls −5.75 and ADX is 33.528. |
| 483051 | 21:35 | 26278.25 / 26289.50 / 26272.25 / 26278.25 | 693 | The second slot is open. The candidate evaluates bar 483050 and submits `FMA_Short` with its Minute delta bypass. |
| 483052 | 21:40 | 26278.00 / 26282.50 / 26268.25 / 26275.25 | 265 | Short fills at 26278.00. The now-visible lagged Force change at bar 483051 is +140.356, so the candidate submits `FMA_RevExitShort`. |
| 483053 | 21:45 | 26275.50 / 26278.25 / 26262.50 / 26265.75 | 336 | Exit fills at 26275.50 for +$50. |

The keyed export is flat on this date. The submission candle is neutral while the close change favors the candidate short. A strict opposite candle or close-change reading would suppress this order too, with the same loss of keyed entries elsewhere. These two first extras occur after last keyed trades of opposite outcomes, a loss in 2019 and a win in 2025. Full first-divergence bars and indicators (`replica/Strategy131/analysis_r2/rep_Strategy131Indep_Min5_v3_1_first_divergence_bars.csv`, regenerable, not committed)

### Six displaced fills

Every keyed entry passes the candidate's original signal conditions when evaluated independently of position state. For each missing keyed row, both same-side setups qualify. The candidate submits at 21:30 and fills at 21:35, then hits its open-position branch at 21:35, the submission close for the keyed 21:40 fill. Each early fill counts as one extra. Each pair has the same reversal name, 21:45 exit stamp and exit price.

| Calendar date CT | Side | Keyed row | Earlier candidate row | Shared exit price |
|---|---|---:|---:|---:|
| 2019-09-05 | Short | 5 | 17 | 11511.25 |
| 2020-10-12 | Short | 17 | 36 | 15683.75 |
| 2021-01-28 | Short | 21 | 45 | 16654.75 |
| 2021-07-07 | Short | 24 | 53 | 18430.25 |
| 2021-07-20 | Short | 25 | 54 | 18361.25 |
| 2023-02-28 | Long | 38 | 75 | 15513.00 |

The other 68 long-run extras and all 14 short-run extras occur on dates without a keyed entry. The candidate's broad admission rule causes every discrepancy. The available evidence identifies which candidate gate passes but leaves the keyed rule that suppresses the extra orders unresolved. Per-row setup and collision diagnostics (`replica/Strategy131/analysis_r2/audit.txt`, regenerable, not committed)

## Side, slot, calendar and state

| Breakdown, CT | 2019–2026 keyed | 2019–2026 extras | 2025–2026 keyed | 2025–2026 extras |
|---|---:|---:|---:|---:|
| Long / short | 36 / 40 | 33 / 41 | 5 / 9 | 6 / 8 |
| 21:35 / 21:40 | 41 / 35 | 38 / 36 | 8 / 6 | 4 / 10 |
| Sunday / Mon–Thu | 19 / 57 | 17 / 57 | 7 / 7 | 5 / 9 |
| Shortened exchange session | 5 | 2 | 2 | 0 |
| Immediately after shortened session | 4 | 8 | 2 | 2 |
| Prior exchange session had a keyed trade | 0 | 3 | 0 | 1 |
| Last completed keyed trade was a win / loss | 36 / 38 | 34 / 39 | 7 / 6 | 5 / 9 |

- Long-run extras occur on every represented weekday, at both fill stamps and in every year. Calendar-year counts for 2019–2026 are **16, 8, 11, 7, 3, 8, 12, 9**. Keyed counts are **9, 10, 10, 7, 11, 8, 10, 11**. The short run has more extras in the carry slot, while the full sample is almost evenly split.
- Holiday screening uses the native session's last bar relative to the usual close for its weekday and year, plus gaps to the immediately preceding exchange session. The five keyed shortened-session dates are 2021-11-25, 2022-07-04, 2023-02-20, 2026-01-19 and 2026-07-03. The extras are on 2019-11-29 and 2025-05-26. The trade date follows the CME evening open. The entry itself occurs on the preceding calendar evening. Both groups also contain trades after shortened sessions. Full clustering and trade dates (`replica/Strategy131/analysis_r2/clusters.json`, regenerable, not committed)
- Each native export already has at most one entry per CME session. Calendar midnight, the 16:00 clock, the overnight-window start and the CME session boundary yield the same counts under the existing opening/carry gate. A full-window scan capped at one per CME session still predicts 1,116 and 144 trades. The calendar-midnight cap predicts 1,323 and 178, since midnight can split the same overnight window.
- Every keyed trade follows a session with no keyed entry. So do 71 of 74 primary extras and 13 of 14 shorter extras. A one-session cooldown on the free-running candidate leaves 136 and 26 trades and displaces three otherwise exact primary rows. Both prior-session win and loss controls also lose primary matches. The last-completed-trade study includes the initial no-history slot and one primary flat outcome in each group. State replay scores (`replica/Strategy131/analysis_r2/reading_scores.csv`, regenerable, not committed)

## Minute delta and fixed readings

The July post gives the overnight deployment and its table specifies NQ Order Flow Volumetric five-minute bars. Both audit panels show ordinary Minute 5, Last market data, `RequireOppositeDelta = true`, Force 14, MACD 12/26/9, ADX 14 with floor 30, and the 200-tick initial stop, trigger and trail. The post withholds the entry mechanics. Published deployment · Deployment table

True historical bid/ask delta needs aggressor-classified trade ticks. A NinjaScript strategy on Minute bars can add a one-tick series and update a hosted Order Flow Cumulative Delta indicator in Bid Ask mode, or add a secondary Volumetric series and read its bar delta. Historical Bid Ask classification requires suitable tick data with the bid/ask at the trade. Minute OHLCV combines all trade volume and cannot recover that classification. The panel and trade lists establish neither a secondary input nor the actual fallback. At a neutral default of zero, strict `side * delta < 0` rejects every order, while `side * delta <= 0` reproduces the current candidate in both runs.

Selected results below use **exact keyed rows / all predicted trades**. Indicator offsets are relative to the order submission close. Filter scores always run forward from the Analyzer start date, so a filter can change which of the two slots is available.

| Fixed reading | 2019–2026 | 2025–2026 |
|---|---:|---:|
| Baseline or inclusive zero delta | 70 / 144 | 14 / 28 |
| Strict zero delta | 0 / 0 | 0 / 0 |
| Opening slot only | 41 / 79 | 8 / 12 |
| Carry slot only | 35 / 86 | 6 / 17 |
| Strict opposite candle-signed volume [0] | 45 / 83 | 11 / 19 |
| Strict opposite close-change-signed volume [0] | 42 / 81 | 10 / 18 |
| Strict opposite range-location-signed volume [0] | 50 / 90 | 10 / 18 |
| Opposite cumulative range-weighted volume [0], calendar-day reset | 43 / 65 | 8 / 11 |
| Opposite change in signed Force input [0] | 65 / 133 | 13 / 26 |
| Opposite one-minute candle-signed volume [0], bypass before coverage | 53 / 116 | 10 / 17 |
| Opposite Force slope [0] | 66 / 127 | 11 / 24 |
| Setup turns on | 56 / 119 | 10 / 23 |
| Setup candle closes on the directional half of its range | 66 / 136 | 14 / 27 |
| Setup MACD line on its directional side of its signal line | 52 / 103 | 11 / 19 |
| ADX rising on submission | 61 / 128 | 10 / 20 |
| One per CME session, calendar date, 16:00 reset or overnight window | 70 / 144 | 14 / 28 |
| At least one intervening exchange session | 67 / 136 | 14 / 26 |
| Block the session immediately after a win | 68 / 141 | 14 / 27 |
| Block the session immediately after a loss | 69 / 139 | 14 / 27 |
| Whole window with a CME session cap | 70 / 1,116 | 14 / 144 |
| Whole window with a calendar-midnight cap | 49 / 1,323 | 11 / 178 |
| Whole window without cap | 70 / 3,582 | 14 / 555 |
| Existing reversal replay from keyed fills | 76 / 76 | 14 / 14 |

The one-minute proxy matches 22 of 40 covered primary keyed rows and 10 of 14 shorter keyed rows. One-minute OHLCV supplies another proxy, and native five-minute bars supply all actual setup inputs, prices and fills. Scores for alternative exits use injected keyed fills. Opposite Force slope, opposite Force or MACD slope, and loss of setup all tie on the full forced-entry test. The existing Force-slope rule is sufficient to reproduce the original 40/40 result and all earlier keyed exits. The audit exits provide no sample to distinguish those ties or characterize stop priority on hypothetical traces. [Written fixed readings](analysis_r2/READINGS.md) · All 198 readings and scores per run (`replica/Strategy131/analysis_r2/reading_scores.csv`, regenerable, not committed)

## Predicted outcome and reproduction

The supplied C# file is expected to produce the same native exports as the current candidate, covering 70/76 and 14/14 exact keyed rows. The remaining discrepancy is 74 extras and six displaced fills in the long run, plus 14 extras in the short run. Native verification here uses the supplied candidate exports and a Python replay. The comment-only revision was checked against the original C# and was not rebuilt in NinjaTrader from this workspace.

From the Round 2 directory, run the analysis with Python 3 and its standard library.

```sh
python3 -B analysis_r2/audit.py > analysis_r2/audit.txt
python3 -B analysis_r2/score_readings.py > analysis_r2/score_readings.txt
python3 -B analysis_r2/write_result.py
```

Only allowlisted, non-sensitive audit fields were used from the parameter panels. Archived sources were read as text. All runs and comparisons were local. [Machine-readable result](../../../../ats-strategies-backtests/2026-11-24-replication/round2/R2_131/RESULT.json)
