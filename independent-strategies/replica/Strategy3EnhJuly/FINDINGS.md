# July Strategy 3 Enhanced replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy3EnhJulyIndep.md](../../Strategy3EnhJulyIndep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

**Verdict: exact candidate for the tested defaults.** The independent rule reproduces all 1,961 primary local entries and every exit time and name. It matches 1,960 complete reconstructed trade rows, including MAE and MFE. The remaining row uses a 16:00 exit price on a day where the local minute file ends at 15:59. Native compilation and export comparison are pending.

## What the keyed oracle does

The primary 5-minute export starts at trade #0 on 2019-01-02 and contains 3,959 one-contract trades on 2,030 weekday sessions. The entry labels are `L` for all 1,999 longs and `S` for all 1,960 shorts. All exits fall into the following two groups.

- **1,929 reversals** under the label `Close position`. Each closes the old trade and opens the opposite side at the same timestamp and price. Every reversal fill is from 01:10 through 01:30 Central. These trades last 5–25 minutes, with 905 lasting one bar.
- **2,030 exits on session close**, one per traded date. The last entry can be as late as 01:30. The position typically closes at 16:00, with earlier times present on some dates.

Every traded date starts with an entry stamped 01:05. The number of dates with one through six trades is respectively 816, 693, 357, 139, 20 and 5. Quantity is one, commission is zero, and gross P&L is $20 per signed point. Full primary P&L is +$24,245. The shorter 5-minute run is a 526-row suffix and matches the full export in every field other than the trade index. The 30- and 60-minute exports have the same 997 dates and the same entry open on every date, with the same side on 546. Both contain one trade per date and every exit is a session close. The census (`replica/Strategy3EnhJuly/analysis/census.txt`, regenerable, not committed) gives the full timestamp, weekday, and holding-time distributions.

## Fixed rule readings and scores

The original post and open `Strategy3.cs:60-84` supply the close-based 14/10 PFE slope logic and the managed opposite-entry rule. Open W4 `Strategy3_A_Enhanced.cs:75-82` supplies the half-open time test and `:93-102` supplies the related wrapper's explicit flatten reading. The July panel supplies the clock endpoints, quantity, both-sides setting, disabled brackets, and bar minimum. The February session matrix comes from `content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md:148-172`. Its blocked band covers the whole July default gate. See [the strategy specification](../../Strategy3EnhJulyIndep.md) for full archive paths and line citations.

| Reading | Conditional next entries | Exit name, time and price | Free-running identical | Entry recall / precision | Free-running net |
|---|---:|---:|---:|---:|---:|
| A. Open PFE slope, 01:00 inclusive, 01:30 exclusive. Carry to session close. Cap every observed early close. | 1,960/1,960 | 1,959/1,961 | 1,959/1,961 | 100.00% / 100.00% | +$34,455 |
| B. A with 01:30 included. | 1,960/1,960 | 1,777/1,961 | 1,777/1,961 | 100.00% / 91.51% | −$34,925 |
| C. A with 01:00 excluded. | 950/1,960 | 1,959/1,961 | 949/1,961 | 48.44% / 55.10% | +$32,845 |
| D. A with the W4 wrapper's explicit flatten on the first out-of-window evaluation. | 1,960/1,960 | 950/1,961 | 950/1,961 | 100.00% / 100.00% | +$15,685 |
| E. A with the last eligible evaluation reserved for a flatten that fills at the boundary bar. | 1,778/1,960 | 950/1,961 | 768/1,961 | 90.72% / 100.00% | +$7,625 |
| F. A intersected with February's session matrix. | 0/1,960 | 1,009/1,961 | 0/1,961 | 0.00% / undefined | $0 |
| G. A with shorts requiring strictly falling PFE. | 1,960/1,960 | 1,959/1,961 | 1,959/1,961 | 100.00% / 100.00% | +$34,455 |
| A with quarter-hour early-close caps and normal bucketing for off-grid truncations. | **1,960/1,960** | **1,960/1,961** | **1,960/1,961** | **100.00% / 100.00%** | **+$34,455** |
| Same as the preceding row, through the prior session ending 2026-11-12. | **1,959/1,959** | **1,960/1,960** | **1,960/1,960** | **100.00% / 100.00%** | **+$43,185** |

The full local primary oracle net is +$34,755. Through November 12 its net is +$43,185. The comparisons use the same time, direction and bracket defaults throughout. The quarter-hour test changes the data aggregation only. It treats an irregular last print as the close of its ordinary bar bucket and leaves grid-aligned early closes capped. The equal-PFE alternatives yield the same score in this window. The implementation follows the open source's non-rising short branch.

### How the counts were measured

- **Conditional entry** starts with the oracle's preceding exit. For a reversal, test whether the signal at the close before the fill would have selected the opposite side. Otherwise start flat after the exit and search forward. The first in-scope trade is omitted from conditional counts. Extra orders are measured by free-running precision and the exit test, which is why the inclusive-end reading can have a perfect conditional-entry score and still generate 182 extra trades.
- **Conditional exit** starts with the oracle entry bar and side and independently predicts the first opposite order's fill or session-close fill. Exact means exit name, timestamp and price agree. Under the best reconstruction all 950 local reversals match, and 1,010 of 1,011 session exits match. The exit name and time match on all 1,961.
- **Free-running trade match** keys on entry timestamp and side. Exact comparison includes both timestamps, both fill prices, both labels, quantity, P&L and both excursions. All 1,961 primary entries also match at the fill bar's open. The replay uses the full NQ series as indicator input, with its first 300 5-minute bars used for warm-up. Instrument, zero commission and backtest mode are fixed in the exports. This comparison does not hash a simulated export.

### Other oracle windows

| Run | Comparison window | Conditional entries | Exact exits and complete trades | Net local / oracle |
|---|---|---:|---:|---:|
| Primary 5m | 2022-12-13 → 2026-11-13 | 1,960/1,960 | 1,960/1,961 | +$34,455 / +$34,755 |
| 30m | 2023-01-01 → 2026-11-13 | 996/996 | 996/997 | +$109,685 / +$109,385 |
| 60m | 2023-01-01 → 2026-11-13 | 996/996 | 996/997 | −$157,575 / −$157,875 |
| Shorter 5m | 2025-11-01 → 2026-11-13 | 525/525 | 525/526 | +$107,175 / +$107,475 |
| Both 88m audits | Available local history and shorter audit window | No usable CSV | 0 simulated trades, as reported by both audits | — |

All four usable runs have 100% entry recall and precision, with every fill price matching. Each replay is exact through 2026-11-12. The 88-minute no-trade result follows from bars at 00:20 and 01:48 around the gate under the supplied CME session alignment. The empty audits supply no trade stamps to verify the alignment directly.

### Data residuals and native scope

- **2023-04-05.** The local session stops printing at 13:03 with a close of 16375.75. The baseline capped that bar at 13:03. Keeping the normal bucket label yields 13:05, 13:30 and 14:00 on the three time frames, all matching the oracle at 16375.75. This reconstruction follows the data and standard aggregation. It requires no strategy branch for the date.
- **2026-11-13.** The local file's final price is 27912.25 on the 15:59 minute. All four keyed runs price the 16:00 session exit at 27927.25. The common 15-point gap explains the entire $300 difference per run, with opposite signs for longs and shorts. The source delegates this exit to NinjaTrader.
- **Native comparison.** The run matrix uses audit input `NQ 12-26`; the populated CSVs label that contract `NQ DEC26`. The 2019-to-December-2022 leading portion of the primary run requires native data. The six requested runs and their exact date inputs are in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy3EnhJuly/RESULT.json).
- **Alternate parameters.** Every supplied keyed trade list uses the observed behavior with the default gate and both directions. The candidate retains `FlattenAtWindowEnd` as a compatibility property and uses the measured carry. Changing that flag in the July binary remains untested. Enabled tick brackets follow standard managed NinjaScript semantics, with no corresponding keyed oracle for verification.

To reproduce the local study, run `python3 -B analysis/census.py`, `python3 -B analysis/replay.py`, and `python3 -B analysis/publish_result.py` from the working directory. Saved outputs are census.txt (`replica/Strategy3EnhJuly/analysis/census.txt`, regenerable, not committed), replay.txt (`replica/Strategy3EnhJuly/analysis/replay.txt`, regenerable, not committed), replay.json (`replica/Strategy3EnhJuly/analysis/replay.json`, regenerable, not committed), and result.txt (`replica/Strategy3EnhJuly/analysis/result.txt`, regenerable, not committed).
