# Catalogue of the open-source ATS strategies

**Which strategy for which future, with which settings?** See the [ranking for each future](../PER-FUTURE-RANKINGS.md) and the [basket for the $50 million pool](../PER-FUTURE-RESULTS.md) (13 December 2026).

Written 2026-12-02 21:04 Central by `optimized/tools/catalogue_ats.py`, from the decisions and run folders of the optimization study as they stood then. It is rewritten whenever a strategy is decided.

**What is in it.** Every open-source ATS strategy class. First the classes of this folder: the independent NinjaTrader 8 classes written here to do what the author's licensed builds do (the *replicas*), the *optimized* versions made from them (`optimized/`), the six classes written from published rules (`published-rules/`), and the indicators and research records beside them. Then [the author's own open-source classes](#the-authors-open-source-strategies), which have one page for each strategy number under [`catalogue/`](catalogue/README.md). For each class: its name, what it does, its versions, its figures and where to read more.

**What is not in it.** The author's licensed builds (compiled, run only with the reader's key; never opened here) are not open source and have no entry. The author's source releases are subscriber material: this catalogue describes them and links to the archived files, and the archive's generated catalog lists every post, file and forward-test row of a number ([`strategies/README.md`](../strategies/README.md)).

**How to read the figures.** Most optimization figures come from back-tests on historical bars. The 121A, 121B and 121C searches used a simulator on exported ticks. The 132 search used quotes from Market Replay sessions. None is a live result and none is advice. The [strategies written from published rules](#strategies-written-from-published-rules) use the per-future study's score and include separate 2025–2026 replays. The cost and score conventions below describe the replica and original-class bar studies. "After modeled costs" means the per-fill cost model of the study ([how the optimization was done](optimized/README.md#how-the-optimization-was-done)). Sharpe is the annualized Sharpe ratio of the daily net profit of one contract. A replica's recipe and its optimized version are measured in the same class on the same data, so the rows of one strategy can be compared with each other. The optimized settings were chosen on the same history the figures show, so they are not out-of-sample results; each section of the optimized folder gives the tests of that choice. The verdicts quote the study's *score*, a range-normalized Sharpe ratio averaged over NQ and ES (for the author's own classes over NQ, MNQ, ES and MES) and over the whole history and 2024 to 2026; it is not the plain Sharpe ratio of the tables. One contract means one base unit (a class that scales in or trades a pair holds more; its page says how many). The forward-test figures are the author's simulation on live data before costs and are not comparable with either.

**State.** Optimized and delivered: 115, 134, 2 Enhanced, 159, 210A, 5 Enhanced, 210B, 130, 4 Enhanced, 4455, 133, 101v2, 120a Enhanced (July), 3 Enhanced (February), 3 Enhanced (July), 120a (June), 131, 1 Enhanced, 112, 120b (June) and 120c (June). The queue is empty. Optimized outside the Strategy Analyzer, with short and weak evidence: 121 A, B and C and 132. The per-future study screened six published-rule classes on 18 futures. The screening recommended none; the accurate runs made later are in [their section](#strategies-written-from-published-rules). Two groups of classes have no optimized version; their entries say why. The author's own classes: 205 of 205 described, 204 with a decided optimized version (worked in descending order of the net Sharpe ratio of an earlier back-test study of this archive, Strategy 57 first); the remaining one, `ShowcaseFeed`, sends no orders. Four pairs of a delivered bar-close class and a micro contract have no run (the README of [`optimized-originals/`](optimized-originals/README.md) names them and says why).

## Index

| Strategy | Open-source versions | Compared with the licensed build | Optimized version | NQ: Sharpe, net $ a day (recipe → optimized) | ES: Sharpe, net $ a day (recipe → optimized) |
|---|---|---|---|---|---|
| [115](#strategy-115) | `Strategy115Indep`, `Strategy115Optimized` | 2026-11-24, 20/20 byte-identical exports across 17 markets. | `Strategy115Optimized`, label `s1c`; alternative `s2c` | 0.08, $8 → 1.10, $160 | −0.36, −$22 → 0.80, $60 |
| [134](#strategy-134) | `Strategy134Indep`, `Strategy134Optimized` | 2026-11-24, 20/20 byte-identical exports across 17 markets. | `Strategy134Optimized`, label `s1c`; alternative `s2` | 0.60, $17 → 0.59, $41 | −0.47, −$7 → 0.33, $11 |
| [2 Enhanced](#strategy-2-enhanced) | `Strategy2EnhancedIndep`, `Strategy2EnhancedOptimized` | 2026-11-24, 2/2 byte-identical NQ exports. | `Strategy2EnhancedOptimized`, label `s2` | −0.28, −$52 → 0.47, $9 | −0.40, −$42 → 0.96, $8 |
| [159](#strategy-159) | `Strategy159Indep`, `Strategy159Optimized` | 2026-11-24, the revised class produced 2/2 byte-identical NQ exports. | `Strategy159Optimized`, label `s2c` (weak evidence); alternative `s2` | −0.29, −$2 → 0.68, $52 | −1.09, −$2 → −0.39, −$15 |
| [210A](#strategy-210a) | `Strategy210AIndep`, `Strategy210AOptimized` | 2026-11-24, 2/2 byte-identical NQ exports. | `Strategy210AOptimized`, label `s2` | −2.14, −$124 → 0.74, $96 | −5.22, −$159 → −0.08, −$6 |
| [5 Enhanced](#strategy-5-enhanced) | `Strategy5EnhancedIndep`, `Strategy5EnhancedOptimized` | 2026-11-24, 3/3 byte-identical NQ exports, all ending 2026-11-13. | `Strategy5EnhancedOptimized`, label `s1b`; alternative `s2` | −0.55, −$49 → −0.11, −$9 | −0.09, −$5 → 0.53, $27 |
| [210B](#strategy-210b) | `Strategy210BIndep`, `Strategy210BOptimized` | 2026-11-24, 2/2 byte-identical NQ exports. | `Strategy210BOptimized`, label `s2` | −1.60, −$101 → 0.68, $112 | −4.24, −$143 → −0.03, −$3 |
| [130](#strategy-130) | `Strategy130Indep`, `Strategy130Optimized` | 2026-11-24, 2/2 byte-identical NQ exports. | `Strategy130Optimized`, label `s2` | −0.23, −$4 → 0.53, $8 | −0.40, −$8 → 0.14, $1 |
| [4 Enhanced](#strategy-4-enhanced) | `Strategy4EnhancedIndep`, `Strategy4EnhancedOptimized` | 2026-11-24, 3/3 byte-identical NQ exports, all ending 2026-11-13. | `Strategy4EnhancedOptimized`, label `s1` | 0.05, $8 → 0.41, $40 | −0.22, −$18 → −0.11, −$6 |
| [4455](#strategy-4455) | `Strategy4455Indep`, `Strategy4455Optimized` | 2026-11-24, 3/3 byte-identical NQ exports, all ending 2026-11-13. | `Strategy4455Optimized`, label `s1` | −0.19, −$16 → −0.01, −$0.2 | −0.45, −$23 → −0.20, −$4 |
| [133](#strategy-133) | `Strategy133Indep`, `Strategy133Optimized` | 2026-11-24, 2/2 byte-identical NQ exports. | `Strategy133Optimized`, label `s2` | −4.90, −$53 → −2.12, −$14 | −2.79, −$36 → −5.38, −$18 |
| [101v2](#strategy-101v2) | `Strategy101v2Indep`, `Strategy101v2Optimized` | Byte-identical NQ exports at four settings. | `Strategy101v2Optimized`, label `s2` (weak evidence) | −0.91, −$10 → −0.45, −$5 | −0.38, −$9 → −0.23, −$3 |
| [120a Enhanced (July)](#strategy-120a-enhanced-july) | `Strategy120aEnhIndep`, `Strategy120aEnhOptimized` | 2026-11-24, 20/20 byte-identical exports across 17 markets using the same-day licensed rerun for NG. | `Strategy120aEnhOptimized`, label `s1`; alternative `s2` | 0.22, $34 → 0.37, $63 | 0.16, $13 → 0.26, $25 |
| [3 Enhanced (February)](#strategy-3-enhanced-february) | `Strategy3EnhancedIndep`, `Strategy3EnhancedOptimized` | 2026-11-24, 22/22 recorded exports byte-identical. | `Strategy3EnhancedOptimized`, label `s1` | −3.61, −$151 → −0.25, −$14 | −0.82, −$56 → −1.45, −$41 |
| [3 Enhanced (July)](#strategy-3-enhanced-july) | `Strategy3EnhJulyIndep`, `Strategy3EnhJulyOptimized` | 2026-11-24, 6/6 recorded NQ comparisons agreed. | `Strategy3EnhJulyOptimized`, label `s2` | −0.21, −$57 → 0.46, $88 | −0.57, −$84 → 0.26, $28 |
| [120a (June)](#strategy-120a-june) | `Strategy120aIndep`, `Strategy120aOptimized` | 2026-11-24, 20 recorded comparisons across 17 markets. | `Strategy120aOptimized`, label `s1b` | 0.43, $75 → 0.68, $131 | 0.50, $49 → 0.65, $69 |
| [131](#strategy-131) | `Strategy131Indep`, `Strategy131Optimized` | 2026-11-26 on 8.1.9.1, all four NQ exports byte-identical, ending 2026-11-13. | `Strategy131Optimized`, label `s2`; alternative `s1b` | −0.42, −$1 → 0.57, $27 | −0.91, −$1 → −0.28, −$6 |
| [1 Enhanced](#strategy-1-enhanced) | `Strategy1EnhancedIndep`, `Strategy1EnhancedOptimized` | Playback comparisons. Gates off (2026-11-27): 36 of 36 executions of the licensed build equal over 17 days after one start-up exit. | `Strategy1EnhancedOptimized`, label `s1h` | 0.67, $61 → 0.63, $52 | 0.12, $6 → 0.26, $11 |
| [112](#strategy-112) | `Strategy112Indep`, `Strategy112Optimized` | Exact on the archived comparisons (2026-11-30, NinjaTrader 8.1.9.1). | `Strategy112Optimized`, label `s2` | −2.43, −$164 → 0.02, $1 | −0.57, −$44 → 0.49, $8 |
| [120b (June)](#strategy-120b-june) | `Strategy120bIndep`, `Strategy120bOptimized` | Partial. On NT8.1.9.1 on 2026-11-25/26, all 94 NQ windows matched the licensed trades completed before its error, 25 rows in total. | `Strategy120bOptimized`, label `s1h` (weak evidence); alternative `s1b` | −0.28, −$31 → 0.02, $2 | −0.32, −$20 → 0.17, $11 |
| [120c (June)](#strategy-120c-june) | `Strategy120cIndep`, `Strategy120cOptimized` | Partial. On NT8.1.9.1 on 2026-11-25/26, all 94 NQ windows matched 42 completed licensed rows in aggregate and the next fill's bar. | `Strategy120cOptimized`, label `s1` | −0.45, −$69 → −0.32, −$56 | −0.74, −$65 → −0.17, −$16 |
| [121 A, B and C](#121-a-b-and-c) | `Strategy121AIndep`, `Strategy121BIndep`, `Strategy121CIndep`, `Strategy121AOptimized`, `Strategy121BOptimized`, `Strategy121COptimized` | 2026-11-25, 2/2 byte-identical NQ exports. | `Strategy121AOptimized`, `Strategy121BOptimized`, `Strategy121COptimized` (weak evidence) | A −1.50, −$41 → −0.45, −$10; B −1.64, −$57 → 0.66, $17; C −2.48, −$63 → −0.35, −$7 (12 months) | A −9.42, −$166 → −1.79, −$32; B −6.86, −$114 → −0.92, −$12; C −6.15, −$85 → −1.68, −$18 (12 months) |
| [132](#132) | `Strategy132Indep`, `Strategy132Optimized` | Execution parity in Market Replay (2026-11-22 23:00 to 11-25 22:59 CT, NQ 12-26): 2,505 of 2,505 executions equal the licensed build's in order, time, order name, action, price and quantity in seven set-ups (time filter on with and without the flatten, off, long only, short only, one-minute volumetric bars, plain five-minute bars). | `Strategy132Optimized` (weak evidence) | 2.26, $491 → 0.35, $46 (60 sessions) | −5.82, −$712 → 2.75, $249 (60 sessions) |
| [Strategy182PortfolioAcceleration](#strategy182portfolioacceleration) | `Strategy182PortfolioAcceleration` | No licensed build available for comparison. | None recommended by the screening | see the entry | see the entry |
| [Strategy184PortfolioMomentum8](#strategy184portfoliomomentum8) | `Strategy184PortfolioMomentum8` | No licensed build available for comparison. | None recommended by the screening | see the entry | see the entry |
| [Strategy185PortfolioMomentum36](#strategy185portfoliomomentum36) | `Strategy185PortfolioMomentum36` | No licensed build available for comparison. | None recommended by the screening | see the entry | see the entry |
| [Strategy223WednesdayShort](#strategy223wednesdayshort) | `Strategy223WednesdayShort` | No licensed build available for comparison. | None recommended by the screening | see the entry | see the entry |
| [Strategy287AdaptiveCrude](#strategy287adaptivecrude) | `Strategy287AdaptiveCrude` | No licensed build available for comparison. | None recommended by the screening | see the entry | see the entry |
| [Strategy292ConfirmedFlow](#strategy292confirmedflow) | `Strategy292ConfirmedFlow` | No licensed build available for comparison. | None recommended by the screening | see the entry | see the entry |
| [Strategy45Indep (superseded)](#strategy45indep-superseded) | `Strategy45Indep` | Superseded, partial. For 2023-01-01 through 2026-11-13, Mode4 shared 796 of its 1,006 entry times with licensed 4's 1,238 trades. | none | | |
| [SessionPfeMomentum (superseded)](#sessionpfemomentum-superseded) | `SessionPfeMomentum` | Superseded, partial. On 2026-11-23, over 2023-01-01 through 2026-11-13, the February build shared 3,948 of the class's 4,596 entry times on 30-minute bars and 2,721 of 2,824 on 60-minute bars. | none | | |

The recipe is the replica's documented set-up (the *reference set-up*). The arrow goes from it to the delivered optimized version; both are after modeled costs with one contract. The micros and every other figure are in the entries.

## Replicas with an optimized version, or in the queue for one

In the order of the author's forward-test ranking, which is the order they were worked in; the replicas whose rules were found on 2026-11-30 come last.

### Strategy 115

Trades the slope of Polarized Fractal Efficiency during an afternoon window. A permitted change of direction reverses the position, and the window or session close can flatten it.

- **Entry rule:** At a primary bar close, rising PFE(Close,14,10) selects long. Flat or falling PFE selects short. If the selected side is allowed and differs from the held side, submit a Buy or Sell short market order for Quantity=1. Historical fill is at the next open.
- **Exits:** A permitted opposite entry reverses. FlattenAtWindowEnd=true sends a market exit on the first outside-window close while holding. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. The historical terminal bar is left to native session handling. There is no price stop or target.
- **Filters and limits:** BarsRequiredToTrade=20, EntriesPerDirection=1, Direction=Both with Long and Short alternatives. EnableTimeFilter=true, StartTime=123000 inclusive, EndTime=160000 exclusive, platform clock. Overnight windows wrap. At realized cumulative strategy P&L ≥ Maxpnl=50000000 or ≤ Minpnl=-50000000, a lifetime latch blocks new entries and reversals without forcing an exit.
- **Documented set-up:** 73-minute Last bars, NQ 12-26 primary comparison and the 17-market basket, instrument hours, merged back-adjusted history, US Central, IsStableSession=true, strategy quantity one, Standard fills, Slippage=0, commissions off.
- **Needs:** NinjaTrader PFE and SessionIterator. No local indicator file.
- **Limits:** The signal was recovered from trade lists. Binding P&L limits, altered direction and window settings, and live order handling were not verified.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy115Indep.cs:35-83`, `Strategy115Indep.cs:86-131`, `Strategy115Indep.md:28-53`, `Strategy115Indep.md:82-109`, `WORKFLOW.md:116`, `WORKFLOW.md:177`, `replay/RESULTS.md:218-232`.
- **Entry rule in one line** (as the optimization study records it): A rise in PFE(Close, 14, 10) selects a long entry or reversal. A flat or falling PFE selects a short entry or reversal.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 73-minute bars; `EnableTimeFilter` true, `StartTime` 123000, `EndTime` 160000, `FlattenAtWindowEnd` true, `Quantity` 1, `Direction` Both, `Maxpnl` 50000000, `Minpnl` −50000000; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy115Indep` ([`Strategy115Indep.cs`](Strategy115Indep.cs), [`Strategy115Indep.md`](Strategy115Indep.md)) | Independent source written here for: July 2026 Strategy 115 Enhanced add-on, Strategy115_Enhanced_LIC. The strategy debuted in Wave 3 in May. Needs no key | 2026-11-24, 20/20 byte-identical exports across 17 markets. NQ had 2,259 trades for 2019-01-01 through 2026-11-13 and 291 for 2025-11-01 through 2026-11-13. NG matched the same-day licensed rerun at 2,049 rather than the earlier 2,048. The paired 2026-11-26 NG reruns both returned 2,048. |
| Optimized, label `s1c` | `Strategy115Optimized` ([`Strategy115Optimized.cs`](optimized/Strategy115Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 1.39 against −0.13 for the reference set-up. [Section](optimized/README.md#strategy-115-strategy115optimized) |
| Capacity alternative, label `s2c` | `Strategy115Optimized` with other settings (listed in the section) | Not the class default: it earns more at the size the cost model accepts | Final score 1.25; settings and results in the [section](optimized/README.md#strategy-115-strategy115optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered |
|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 73 | 60 |
| `StartTime` | 123000 | 83000 |
| `EndTime` | 160000 | 120000 |
| `PfePeriod` | 14 | 20 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 2,236 | $8 | 0.08 | 0.22 | 1.02 | $58,836 |
| Replica's recipe (reference set-up) | MNQ | 2,142 | −$1 | −0.10 | 0.10 | 0.98 | $8,173 |
| Replica's recipe (reference set-up) | ES | 2,285 | −$22 | −0.36 | −0.69 | 0.93 | $72,877 |
| Replica's recipe (reference set-up) | MES | 1,408 | −$5 | −0.78 | −0.92 | 0.86 | $8,967 |
| Optimized `s1c` | NQ | 2,764 | $160 | 1.10 | 1.86 | 1.22 | $36,169 |
| Optimized `s1c` | MNQ | 2,655 | $15 | 1.00 | 1.76 | 1.20 | $3,802 |
| Optimized `s1c` | ES | 2,816 | $60 | 0.80 | 1.67 | 1.16 | $34,396 |
| Optimized `s1c` | MES | 1,767 | $5 | 0.57 | 1.32 | 1.10 | $3,342 |
| Capacity alternative `s2c` | NQ | 3,630 | $262 | 1.36 | 1.60 | 1.29 | $54,647 |
| Capacity alternative `s2c` | MNQ | 3,468 | $25 | 1.28 | 1.49 | 1.26 | $5,543 |
| Capacity alternative `s2c` | ES | 3,777 | $74 | 0.68 | 0.96 | 1.14 | $38,498 |
| Capacity alternative `s2c` | MES | 2,364 | $3 | 0.28 | 0.62 | 1.05 | $3,965 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 14 ($925 a day) / 16 ($96 a day) / 17 ($401 a day) / 6 ($14 a day); contracts within the model's participation limit 2 / 1 / 9 / 5. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-03 to 2026-11-13): 2,259 trades, 49% winners, $70,630. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1c`).** On the final comparison it scores 1.39 against −0.13 for the reference set-up: on NQ 0.88 over the whole history and 1.83 for 2024-26 (reference set-up: 0.18 and 0.30), on ES 0.84 and 2.00 (−0.33 and −0.67). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,695 together and 2024 to 2026 net $8,838. **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s2c` closes the day's last position at the close of the cash market, about 15:00 Central, and not at the end of the futures session. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 115" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Core, running since Jul 26 2026, 118 closed trades, 43% winners, profit factor 1.17, $16,180 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy115Indep.md`](Strategy115Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-115-strategy115optimized); [the author's posts and files](../strategies/strategy-115.md) in the archive's catalog.

### Strategy 134

Buys a close reclaiming confirmed swing support or sells a close falling back below confirmed swing resistance. It exits on a close breaking the adverse swing level or when its window or session ends.

- **Entry rule:** While flat at a primary bar close, require nonzero current SwingLow and SwingHigh from Swing(SwingStrength=5). Buy BounceOffSupport if prior Close ≤ current support and current Close > that same support. Otherwise sell RejectionFromResistance if prior Close ≥ current resistance and current Close < that same resistance. Quantity=1 at market for the next open.
- **Exits:** Within the window, exit a long when Close < current nonzero support or a short when Close > current nonzero resistance. Outside the enabled window FlattenAtWindowEnd=true sends the side-specific market exit. With flattening off, outside bars bypass swing exits too. The class returns after managing a held position. No same-decision reversal, fixed stop or target. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** BarsRequiredToTrade=20, Direction=Both with Long and Short alternatives. EnableTimeFilter=true, StartTime=173000 inclusive, EndTime=224500 exclusive, 17:30–22:45 CT. Windows can wrap midnight.
- **Documented set-up:** 34-minute Last bars, NQ 12-26 and the 17-market basket, US Central, instrument hours, merged back-adjusted, break at EOD on, strategy quantity, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off.
- **Needs:** NinjaTrader Swing on the primary series.
- **Limits:** The release withheld the mechanics. The local bars did not test the exact default window boundaries. Native verification covers the recorded settings.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy134Indep.cs:23-66`, `Strategy134Indep.cs:69-117`, `Strategy134Indep.md:26-56`, `Strategy134Indep.md:75-100`, `WORKFLOW.md:118`, `replay/RESULTS.md:124`.
- **Entry rule in one line** (as the optimization study records it): While flat, buy when the previous close was at or below confirmed Swing(5) support and the current close reclaims it. Sell short on the corresponding close back below resistance.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 34-minute bars; `EnableTimeFilter` true, `StartTime` 173000, `EndTime` 224500, `FlattenAtWindowEnd` true, `Quantity` 1, `Direction` Both, `SwingStrength` 5; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy134Indep` ([`Strategy134Indep.cs`](Strategy134Indep.cs), [`Strategy134Indep.md`](Strategy134Indep.md)) | Independent source written here for: July 2026 Strategy 134 add-on, Strategy134_Enhanced_LIC. Needs no key | 2026-11-24, 20/20 byte-identical exports across 17 markets. All ended 2026-11-13. The primary NQ run began 2019-01-01 and had 368 trades, the basket began 2023-01-01, and the shorter NQ run began 2025-11-01 and had 63 trades. |
| Optimized, label `s1c` | `Strategy134Optimized` ([`Strategy134Optimized.cs`](optimized/Strategy134Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.74 against −0.22 for the reference set-up. [Section](optimized/README.md#strategy-134-strategy134optimized) |
| Alternative, label `s2` | `Strategy134Optimized` with other settings (listed in the section) | Not the class default: it scores higher but holds trades longer than ten hours, which the reference set-up does not | Final score 1.18; settings and results in the [section](optimized/README.md#strategy-134-strategy134optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered |
|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 34 | 21 |
| `StartTime` | 173000 | 83000 |
| `EndTime` | 224500 | 104500 |
| `SwingStrength` | 5 | 7 |
| `PriorCloseBarsAgo` | 1 | 2 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 362 | $17 | 0.60 | 0.87 | 1.40 | $8,025 |
| Replica's recipe (reference set-up) | MNQ | 348 | $2 | 0.74 | 0.90 | 1.49 | $830 |
| Replica's recipe (reference set-up) | ES | 372 | −$7 | −0.47 | −1.27 | 0.76 | $18,460 |
| Replica's recipe (reference set-up) | MES | 208 | −$1 | −1.12 | −1.27 | 0.58 | $1,959 |
| Optimized `s1c` | NQ | 841 | $41 | 0.59 | 1.02 | 1.20 | $22,330 |
| Optimized `s1c` | MNQ | 797 | $4 | 0.52 | 1.04 | 1.17 | $2,143 |
| Optimized `s1c` | ES | 789 | $11 | 0.33 | 0.38 | 1.11 | $14,321 |
| Optimized `s1c` | MES | 520 | $0.3 | 0.09 | 0.14 | 1.03 | $1,713 |
| Alternative `s2` | NQ | 218 | $122 | 1.30 | 2.06 | 2.30 | $26,390 |
| Alternative `s2` | MNQ | 208 | $12 | 1.23 | 1.95 | 2.18 | $2,397 |
| Alternative `s2` | ES | 235 | $27 | 0.50 | 0.80 | 1.35 | $28,445 |
| Alternative `s2` | MES | 136 | $3 | 0.55 | 0.58 | 1.39 | $2,997 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 16 ($267 a day) / 18 ($26 a day) / 13 ($57 a day) / 2 ($0.3 a day); contracts within the model's participation limit 3 / 1 / 12 / 7. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-03 to 2026-11-10): 368 trades, 46% winners, $48,490. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1c`).** On the final comparison it scores 0.74 against −0.22 for the reference set-up: on NQ 0.66 over the whole history and 1.16 for 2024-26 (reference set-up: 0.53 and 0.79), on ES 0.42 and 0.71 (−0.66 and −1.53). In the walk-forward check of its study (the cash-hours sets of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.39 on NQ and −0.88 on ES in the years that followed. **A candidate that scores higher is not the default, because it carries trades overnight and the reference set-up does not:** `s2` scores 1.18, and 81% of its NQ trades and 79% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 134" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Incubator, running since Jul 26 2026, 22 closed trades, 50% winners, profit factor 2.89, $11,385 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy134Indep.md`](Strategy134Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-134-strategy134optimized); [the author's posts and files](../strategies/strategy-134.md) in the archive's catalog.

### Strategy 2 Enhanced

Trades an ADX crossover of ADXR when MACD agrees with its direction. At the defaults an eligible opposite entry reverses the position, and an open position exits at session close.

- **Entry rule:** At primary bar close use MACD(Close,12,26,9), ADX(Close,14) and ADXR(Close,10,14), the average of ADX now and ten bars earlier. Buy LongEntry if MACD line ≥ signal and ADX crosses above ADXR on this bar. Sell ShortEntry if MACD line ≤ signal and ADX crosses below ADXR on this bar. Submit DefaultQuantity=1 at market for next open if not already on the selected side.
- **Exits:** An eligible opposite order reverses. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. Optional fill-relative brackets are UseStopLoss=false, StopLossTicks=40 and UseTakeProfit=false, TakeProfitTicks=80. Daily limits gate entries. UseTrailingStop defaults to false. Setting it to true prevents the strategy from starting.
- **Filters and limits:** EnableLong=true, EnableShort=true and BarsRequiredToTrade=20. Live order handling uses StartBehavior=WaitUntilFlat and RealtimeErrorHandling=StopCancelClose. With session-close exits enabled, skip entry decisions on the final bar. A pending market entry or reversal can still fill at its open before the session-close exit. UseSessionFilter=false, SessionStartTime=08:30, SessionEndTime=15:00, both inclusive on the platform clock. UseWeekFilter=false and TradeWeek1 through TradeWeek5=true. UseDailyProfitTarget=false, DailyProfitTarget=1000 and UseDailyStopLoss=false, DailyStopLoss=500 latch on inclusive realized session limits. UseMaxDailyTrades=false, MaxDailyTrades=10 counts distinct filled entry orders per session. Configuration rejects enabling UseHMMFilter=false, UseAdaptiveDirection=false, UseTrailingStop=false or UseDrawdownLimit=false. Their inputs are HMMMode=TimeAndVolatility, MinRegimeScore=0, LongBiasThreshold=0.55, TrailTriggerTicks=30, TrailStepTicks=20 and MaxDrawdownPercent=5.
- **Documented set-up:** NQ 12-26 Last, 36-minute bars, instrument hours, US Central, one contract, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off. Each comparison started its own history.
- **Needs:** NinjaTrader MACD, ADX and ADXR.
- **Limits:** The comparison verifies the baseline. The learned regime model, adaptive direction, trail and drawdown features are unavailable. The documented original prose's 14-bar ADXR lag differs from the source's ten-bar lag.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy2EnhancedIndep.cs:53-124`, `Strategy2EnhancedIndep.cs:127-202`, `Strategy2EnhancedIndep.md:11-41`, `Strategy2EnhancedIndep.md:43-47`, `Strategy2EnhancedIndep.md:72-79`, `WORKFLOW.md:110`, `WORKFLOW.md:176`.
- **Entry rule in one line** (as the optimization study records it): Buy with MACD(12,26,9) at or above its average when ADX(14) crosses above ADXR(10,14) in one bar. Sell with MACD at or below its average on the downward ADX/ADXR cross.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 36-minute bars; `EnableLong` true, `EnableShort` true, `UseHMMFilter` false, `HMMMode` TimeAndVolatility, `MinRegimeScore` 0, `UseAdaptiveDirection` false, `LongBiasThreshold` 0.55, `UseWeekFilter` false, `TradeWeek1` true, `TradeWeek2` true, `TradeWeek3` true, `TradeWeek4` true, `TradeWeek5` true, `UseSessionFilter` false, `SessionStartTime` 08:30:00, `SessionEndTime` 15:00:00, `UseStopLoss` false, `StopLossTicks` 40, `UseTakeProfit` false, `TakeProfitTicks` 80, `UseTrailingStop` false, `TrailTriggerTicks` 30, `TrailStepTicks` 20, `UseDailyProfitTarget` false, `DailyProfitTarget` 1000, `UseDailyStopLoss` false, `DailyStopLoss` 500, `UseMaxDailyTrades` false, `MaxDailyTrades` 10, `UseDrawdownLimit` false, `MaxDrawdownPercent` 5; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy2EnhancedIndep` ([`Strategy2EnhancedIndep.cs`](Strategy2EnhancedIndep.cs), [`Strategy2EnhancedIndep.md`](Strategy2EnhancedIndep.md)) | Independent source written here for: January 2026 Strategy 2 Enhanced, Strategy2_Enhanced_LIC, at its shipped all-enhancements-off configuration. Needs no key | 2026-11-24, 2/2 byte-identical NQ exports. The windows from 2019-01-01 and 2025-11-01 through 2026-11-13 had 2,159 and 289 trades. |
| Optimized, label `s2` | `Strategy2EnhancedOptimized` ([`Strategy2EnhancedOptimized.cs`](optimized/Strategy2EnhancedOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.85 against −0.04 for the reference set-up. [Section](optimized/README.md#strategy-2-enhanced-strategy2enhancedoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 36 | 75 | 75 |
| `UseSessionFilter` | off | on | on |
| `UseStopLoss` | off | on | on |
| `StopLossTicks` | 40 | 280 | 56 |
| `UseTakeProfit` | off | on | on |
| `TakeProfitTicks` | 80 | 80 | 16 |
| `UseMaxDailyTrades` | off | on | on |
| `MaxDailyTrades` | 10 | 3 | 3 |
| `ADXPeriod` | 14 | 24 | 24 |
| `ADXRLag` | 10 | 6 | 6 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 2,131 | −$52 | −0.28 | −0.07 | 0.94 | $150,953 |
| Replica's recipe (reference set-up) | MNQ | 2,007 | −$3 | −0.15 | 0.30 | 0.97 | $13,990 |
| Replica's recipe (reference set-up) | ES | 2,104 | −$42 | −0.40 | 0.26 | 0.91 | $120,430 |
| Replica's recipe (reference set-up) | MES | 1,268 | −$5 | −0.42 | 0.06 | 0.91 | $8,842 |
| Optimized `s2` | NQ | 461 | $9 | 0.47 | −0.04 | 1.17 | $8,626 |
| Optimized `s2` | MNQ | 430 | $1 | 0.26 | 0.05 | 1.09 | $1,184 |
| Optimized `s2` | ES | 406 | $8 | 0.96 | 1.90 | 1.40 | $2,940 |
| Optimized `s2` | MES | 253 | $0.2 | 0.26 | 0.52 | 1.10 | $408 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 6 ($26 a day) / 3 ($1 a day) / 47 ($150 a day) / 3 ($0.4 a day); contracts within the model's participation limit 0 / 0 / 2 / 1. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-04 to 2026-11-12): 2,159 trades, 44% winners, −$33,645. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.85 against −0.04 for the reference set-up: on NQ 0.41 over the whole history and −0.06 for 2024-26 (reference set-up: −0.25 and −0.07), on ES 0.97 and 2.08 (−0.32 and 0.48). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$50 together and 2024 to 2026 net $358. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 2 Enhanced" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Core, running since Aug 21 2026, 1,820 closed trades, 38% winners, profit factor 1.05, $26,605 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy2EnhancedIndep.md`](Strategy2EnhancedIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-2-enhanced-strategy2enhancedoptimized); [the author's posts and files](../strategies/strategy-2.md) in the archive's catalog.

### Strategy 159

Chooses between trend-following and range trades during an overnight window. The recorded entries came from the mixed-regime rules. Positions have ATR stops, range trades also target the middle Bollinger band, and opposing signals can flatten or reverse.

- **Entry rule:** At bar close use RSI(RSIPeriod=14,3), EMA(FastEMAPeriod=20, SlowEMAPeriod=50), MACD(12,26,9) and Bollinger(BBStdDev=20, BBPeriod=73). In Mixed, PredictiveFactor=13 must exceed 10. Trend long requires fast > slow, Close > fast, MACD > 0 and > signal. Trend short mirrors it. Range long requires RSI < OversoldLevel=20 or Close < middle and RSI < OversoldLevel+10. Range short uses RSI > OverboughtLevel=80 or Close > middle and RSI > OverboughtLevel−10. In Bullish/Bearish, trend requires Close strictly beyond the current-inclusive BreakoutLookbackBars=9 high/low, directional MACD, and RSI < 90/> 10 respectively. In Range, require the RSI extreme, Close at or beyond the corresponding outer band, and distance from the middle greater than 0.15 times the band width. Submit an allocated different-side market order for the next open, trend first.
- **Exits:** An opposing alert requests a market exit even if allocated zero contracts. An allocated opposite entry can reverse at the same open. Tick-round the trend stop ATRStopMultiplierTrend=5 × ATR(ATRPeriod=14) beyond the signal close. For range trades, put the stop five signal-bar ATRs beyond the corresponding outer band and the target limit at the middle band. Round both prices to the instrument tick. Another allocation to the active signal refreshes its protection. FlattenAtWindowEnd=true requests a market exit outside the window at or after EndTime. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** EnableTimeFilter=true, StartTime=20000 inclusive, EndTime=50000 exclusive, platform clock. Warm-up is the maximum of BarsRequiredToTrade=20, BreakoutLookbackBars, SlowEMAPeriod and BBPeriod. Regime persists across dates. Use the preceding regime to select each playbook's profit factor, averaging its two factors in Mixed. Apply the gain-only, empty-history and nonpositive-factor rules before computing trendFactor/(trendFactor+rangeFactor). File closed results using the latest allocation's tags, including the incoming tags on a reversal. A share > 0.60 with RSI > 65 or < 35 proposes Bullish or Bearish. Otherwise 20 < RSI < 80 proposes Range and the remaining values propose Mixed. On each eligible comparison, switch on a disagreement if the counter is already three and reset it to one. Otherwise increment it up to three. BasePositionSize=1 is scaled by PositionSizingAdjustmentFactor=0.5 in Mixed, 0.5 in Range, otherwise 1. After rounding that size up, halve it for ATR > VolatilityThreshold=18 and again for RSI > 90 or < 10. Cap at MaxPositionSize=3, truncate and floor at one. Simultaneous signals split by trend share, rounding the trend allocation to nearest even at a tie.
- **Documented set-up:** NQ 12-26, five-minute Last, US Central, instrument hours, stable session, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off. All recorded quantities were one.
- **Needs:** NinjaTrader EMA, ATR, RSI, Bollinger, MACD, MAX and MIN, plus strategy closed-trade history.
- **Limits:** The trend breakout uses a current-inclusive extreme, and the literal 20-standard-deviation bands prevent the reactive range entries on the default setup. Initial history therefore matters. The band anchor was distinguished, but 3× and 5× range ATR offsets gave the same recorded exports. Multi-contract sizing and live management were unverified. RegimeSlopeThreshold=0.2 has no order effect. ShowOutputPanel=true controls diagnostic printing.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy159Indep.cs:21-30`, `Strategy159Indep.cs:54-124`, `Strategy159Indep.cs:128-215`, `Strategy159Indep.cs:217-298`, `Strategy159Indep.cs:300-355`, `Strategy159Indep.md:11-43`, `Strategy159Indep.md:64-81`, `WORKFLOW.md:119`, `replay/RESULTS.md:285`.
- **Entry rule in one line** (as the optimization study records it): In the Mixed regime, a trend buy requires close > EMA20 > EMA50 and positive MACD above its signal, with mirror comparisons for a short. The range playbook buys RSI(14) below 20 (below 30 when price is under the Bollinger middle), or sells above 80 (above 70 when price is over the middle).
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 5-minute bars; `PredictiveFactor` 13, `ShowOutputPanel` true, `EnableTimeFilter` true, `StartTime` 20000, `EndTime` 50000, `FlattenAtWindowEnd` true, `RSIPeriod` 14, `OverboughtLevel` 80, `OversoldLevel` 20, `BBPeriod` 73, `BBStdDev` 20, `ATRStopMultiplierRange` 5, `PositionSizingAdjustmentFactor` 0.5, `BasePositionSize` 1, `MaxPositionSize` 1, `BreakoutLookbackBars` 9, `ATRStopMultiplierTrend` 5, `LookbackPeriodForPerformance` 36, `FastEMAPeriod` 20, `SlowEMAPeriod` 50, `ATRPeriod` 14, `RegimeSlopeThreshold` 0.2, `VolatilityThreshold` 18; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy159Indep` ([`Strategy159Indep.cs`](Strategy159Indep.cs), [`Strategy159Indep.md`](Strategy159Indep.md)) | Independent source written here for: September 2026 Strategy 159, Thick Skin, Strategy159_LIC. Needs no key | 2026-11-24, the revised class produced 2/2 byte-identical NQ exports. The windows from 2019-01-01 and 2025-11-01 through 2026-11-13 had 250 and 78 trades. |
| Optimized, label `s2c` | `Strategy159Optimized` ([`Strategy159Optimized.cs`](optimized/Strategy159Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.38 against −0.39 for the reference set-up. **The section's verdict calls the evidence weak.** [Section](optimized/README.md#strategy-159-strategy159optimized) |
| Alternative, label `s2` | `Strategy159Optimized` with other settings (listed in the section) | Not the class default: it scores higher but holds trades longer than ten hours, which the reference set-up does not | Final score 0.56; settings and results in the [section](optimized/README.md#strategy-159-strategy159optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 5 | 8 | 8 |
| `MACDFast` | 12 | 17 | 17 |
| `TrendThreshold` | 0.6 | 1 | 1 |
| `ShowOutputPanel` | on | off | off |
| `StartTime` | 20000 | 83000 | 83000 |
| `EndTime` | 50000 | 150000 | 150000 |
| `VolatilityThreshold` | 18 | 18 | 3.6 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 244 | −$2 | −0.29 | 0.00 | 0.79 | $7,506 |
| Replica's recipe (reference set-up) | MNQ | 180 | −$1 | −1.10 | 0.00 | 0.22 | $2,126 |
| Replica's recipe (reference set-up) | ES | 95 | −$2 | −1.09 | 0.00 | 0.17 | $4,304 |
| Replica's recipe (reference set-up) | MES | n/a: the cost model could price none of its 2 trades | | | | | |
| Optimized `s2c` | NQ | 1,585 | $52 | 0.68 | 1.77 | 1.30 | $54,693 |
| Optimized `s2c` | MNQ | 1,548 | $5 | 0.67 | 1.11 | 1.29 | $3,788 |
| Optimized `s2c` | ES | 1,417 | −$15 | −0.39 | 0.21 | 0.85 | $62,288 |
| Optimized `s2c` | MES | 888 | −$3 | −0.75 | −0.16 | 0.73 | $6,081 |
| Alternative `s2` | NQ | 223 | $16 | 0.33 | 0.51 | 1.31 | $22,920 |
| Alternative `s2` | MNQ | 222 | −$1 | −0.19 | −0.09 | 0.86 | $5,253 |
| Alternative `s2` | ES | 173 | $7 | 0.26 | 0.87 | 1.27 | $13,531 |
| Alternative `s2` | MES | 120 | −$1 | −0.32 | −0.44 | 0.75 | $2,439 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 8 ($175 a day) / 10 ($21 a day) / 0 ($0 a day) / 0 ($0 a day); contracts within the model's participation limit 3 / 2 / 11 / 5. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-02 to 2022-04-19): 250 trades, 54% winners, $5,490. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2c`).** On the final comparison it scores 0.38 against −0.39 for the reference set-up: on NQ 0.33 over the whole history and 1.80 for 2024-26 (reference set-up: −0.58 and 0.00), on ES −0.59 and −0.00 (−0.96 and 0.00). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$30,754 on ES and −$4,260 on MES, against $105,085 on NQ and $10,011 on MNQ. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$50,177 together and 2023 to 2026 net $155,262. **The reference set-up stops trading in the back-test; the delivered version does not:** the reference set-up enters its last trade on NQ on 2022-04-19 and on ES on 2020-01-02; the delivered version enters its last trade on NQ on 2026-11-13 and on ES on 2026-11-13 (the runs end on 2026-11-13). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.79. **Started on other days, its result keeps its sign.** The class gives its contract to one of two playbooks by a weight worked out from its own closed trades, so a run's trades depend on the trades before them. **A candidate that scores higher is not the default, because it holds trades longer than ten hours and the reference set-up does not, which is the test of the holding rule:** `s2` scores 0.56, and 11% of its NQ trades and 10% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 13 hours). (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 159" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Incubator, running since Jul 31 2026, 13 closed trades, 85% winners, profit factor 10.17, $26,240 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy159Indep.md`](Strategy159Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-159-strategy159optimized); [the author's posts and files](../strategies/strategy-159.md) in the archive's catalog.

### Strategy 210A

Follows net close-to-close movement when average absolute movement lies inside an ATR band. It exits on a change in flow direction, an ATR bracket or the session close.

- **Entry rule:** At primary bar close while flat, net = Close[0] − Close[Window], Window=8. Activity is the sum of the absolute close changes over those bars divided by Window × current ATR(14). Require positive ATR and MinFlowAtr=0.55 ≤ activity ≤ MaxFlowAtr=1.5. Submit one NS_FlowLong market order for positive net or NS_FlowShort for negative net. Zero gives no entry. Historical fill is at the next open.
- **Exits:** From fill, stop distance is max(1 price point, StopAtrMult=1 × signal ATR), target distance TargetAtrMult=4 × signal ATR. Round distances to nearest tick, ties away from zero, minimum one tick. Strictly opposite net submits NS_FlowBreak before the entry gates. In the recorded historical handling it fills at the next open ahead of the bracket on that bar. Zero net holds. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** BarsRequiredToTrade=40 and at least Window prior closes. StartTime=93500 through EndTime=155500, inclusive CT. MaxTradesPerDay=6 attempts per platform date. Block new attempts when the day's realized P&L is at or below −DailyLossLimit (DailyLossLimit=1000) and on the final historical session bar. On the flow exit's historical fill bar, suppress and count an otherwise eligible entry at the close if that bar opened strictly safe of the old stop and traded strictly through the old target. Only that suppressed attempt arms a second charge on the immediately following bar, if a fresh attempt qualifies and its open is strictly beyond the same target. LaminarRe=99 and TurbulentRe=199 do not gate orders.
- **Documented set-up:** NQ 12-26, one-minute Last, CME US Index Futures ETH via instrument settings, US Central, stable session, one contract, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off.
- **Needs:** NinjaTrader ATR(14), primary closes and realized strategy trade history.
- **Limits:** The one-point stop floor and historical retry handling were inferred. Two other retry rules tied on the exports. Live order competition and other settings were not compared.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy210AIndep.cs:22-26`, `Strategy210AIndep.cs:39-87`, `Strategy210AIndep.cs:90-147`, `Strategy210AIndep.cs:150-189`, `Strategy210Indep.md:13-48`, `Strategy210Indep.md:74-93`, `WORKFLOW.md:120`.
- **Entry rule in one line** (as the optimization study records it): Follow the sign of the eight-bar net close change when mean absolute one-bar change divided by ATR(14) is between 0.55 and 1.5 inclusive. A zero net change skips entry.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 1-minute bars; `Window` 8, `LaminarRe` 99, `TurbulentRe` 199, `MinFlowAtr` 0.55, `MaxFlowAtr` 1.5, `StopAtrMult` 1, `TargetAtrMult` 4, `DailyLossLimit` 1000, `MaxTradesPerDay` 6, `StartTime` 93500, `EndTime` 155500; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy210AIndep` ([`Strategy210AIndep.cs`](Strategy210AIndep.cs), [`Strategy210Indep.md`](Strategy210Indep.md)) | Independent source written here for: October 2026 Strategy 210A Robust, Strategy210A_LIC. Needs no key | 2026-11-24, 2/2 byte-identical NQ exports. The windows from 2019-01-01 and 2025-11-01 through 2026-11-13 had 11,697 and 1,371 trades. |
| Optimized, label `s2` | `Strategy210AOptimized` ([`Strategy210AOptimized.cs`](optimized/Strategy210AOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.41 against −4.17 for the reference set-up. [Section](optimized/README.md#strategy-210a-strategy210aoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 1 | 60 | 60 |
| `AtrPeriod` | 14 | 8 | 8 |
| `MinimumStopPoints` | 1 | 1 | 0.2 |
| `StopAtrMult` | 1 | 1.5 | 1.5 |
| `TargetAtrMult` | 4 | 6 | 6 |
| `DailyLossLimit` | 1000 | 50000000 | 50000000 |
| `MaxTradesPerDay` | 6 | 4 | 4 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 11,571 | −$124 | −2.14 | −1.80 | 0.68 | $272,017 |
| Replica's recipe (reference set-up) | MNQ | 11,517 | −$20 | −3.32 | −2.64 | 0.56 | $41,129 |
| Replica's recipe (reference set-up) | ES | 12,002 | −$159 | −5.22 | −4.88 | 0.41 | $325,225 |
| Replica's recipe (reference set-up) | MES | 7,503 | −$24 | −7.24 | −7.32 | 0.30 | $30,831 |
| Optimized `s2` | NQ | 1,867 | $96 | 0.74 | 0.95 | 1.20 | $50,865 |
| Optimized `s2` | MNQ | 1,754 | $9 | 0.69 | 0.82 | 1.19 | $5,015 |
| Optimized `s2` | ES | 1,903 | −$6 | −0.08 | 0.41 | 0.98 | $52,804 |
| Optimized `s2` | MES | 1,209 | −$0.4 | −0.05 | 0.33 | 0.99 | $4,265 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 16 ($605 a day) / 15 ($55 a day) / 0 ($0 a day) / 0 ($0 a day); contracts within the model's participation limit 0 / 0 / 3 / 1. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-02 to 2026-11-13): 11,697 trades, 33% winners, −$27,390. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.41 against −4.17 for the reference set-up: on NQ 0.60 over the whole history and 0.91 for 2024-26 (reference set-up: −2.80 and −2.22), on ES −0.10 and 0.24 (−6.14 and −5.52). **It runs on 60-minute bars, where the reference set-up runs on one-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 60 times as much clock time; one that was changed as well covers its new number of the new bars. **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$12,024 on ES and −$495 on MES, against $194,402 on NQ and $17,498 on MNQ. **By the tests fixed before its grid ran, the evidence for this choice is weak.** The note written before this grid ran named three signs of weak evidence: a score above zero on NQ only, a score above zero only before 2024, and a choice at the 60-minute edge of the grid. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 210 A" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Core, running since Oct 02 2026, 155 closed trades, 35% winners, profit factor 1.35, $11,080 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy210Indep.md`](Strategy210Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-210a-strategy210aoptimized); [the author's posts and files](../strategies/strategy-210.md) in the archive's catalog.

### Strategy 5 Enhanced

Confirms a recent MACD crossover with double stochastics of RSS. An eligible opposite signal reverses, while a fresh adverse MACD cross alone can close the trade.

- **Entry rule:** At primary bar close, use MACD(MACDFast=12, MACDSlow=26, MACDSmooth=9) and DoubleStochasticsinput(RSS(Close, RSSPeriod=10, RSSSmooth=40, RSSSignal=5), DSPeriod=10). Buy when the MACD line crossed above its signal within CrossoverBars=2 and current K ≥ DSUpperThreshold=90. Sell short on a downcross within two bars with K ≤ DSLowerThreshold=10. AllowLongs=true, AllowShorts=true, DefaultQuantity=1. Submit at market for next open if not already on that side. The prior cross can still qualify after a cross back or a fill-bar exit.
- **Exits:** UseStopLoss=true, StopLossTicks=40 and UseTakeProfit=true, TakeProfitTicks=80 from fill. A qualified opposite entry takes precedence. Otherwise UseMACDExit=true exits at market on a one-bar opposing MACD cross. UseTrailingStop=false, TrailActivationTicks=30, TrailStepTicks=10. If enabled, move to breakeven at activation and tighten by completed steps. With trailing enabled and the fixed stop disabled, an opposite entry signal flattens first if the target is enabled or a trailing stop has been established. A later bar must qualify again. A target alone, with trailing disabled, permits a direct managed reversal. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** BarsRequiredToTrade=50. Live order handling uses StartBehavior=WaitUntilFlat and RealtimeErrorHandling=StopCancelClose. UseSessionFilter=false, SessionStartTime=83000 inclusive, SessionEndTime=150000 exclusive, platform time. UseWeekFilter=false, TradeWeek1 through TradeWeek5=true. UseDailyProfitTarget=false, DailyProfitTarget=2000, UseDailyStopLoss=false, DailyStopLoss=1000, UseMaxDailyTrades=false, MaxDailyTrades=10 use trading-day realized P&L and distinct filled entry orders. UseDrawdownLimit=false, MaxDrawdownPercent=5 compares 100 times the decline from the peak of summed trade returns, each trade's P&L divided by absolute entry notional.
- **Documented set-up:** NQ 12-26 Last, Range 36 and 15- and 44-minute bars, instrument hours, US Central, break at EOD, one contract, Standard fills, Slippage=2, IsFillLimitOnTouch=false, commissions off.
- **Needs:** NinjaTrader MACD and RSS. DoubleStochasticsinput.cs is the local copy from the author's open Strategy 5 package.
- **Limits:** The original prose uses strict K thresholds. The open source uses inclusive thresholds. Strict and inclusive thresholds tied in the scored portions of the two local minute-bar replays. The native comparisons used the inclusive implementation. The comparison used brackets on. Triggered behavior of the default-off options and live execution were not compared.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy5EnhancedIndep.cs:54-129`, `Strategy5EnhancedIndep.cs:137-224`, `Strategy5EnhancedIndep.cs:238-267`, `Strategy5EnhancedIndep.cs:271-320`, `Strategy5EnhancedIndep.md:20-51`, `Strategy5EnhancedIndep.md:78-86`, `WORKFLOW.md:114`.
- **Entry rule in one line** (as the optimization study records it): An upward MACD(12,26,9) cross within two bars requires a double stochastic(10) on RSS(10,40,5) of at least 90. A downward cross requires a reading of at most 10.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 33-minute bars; `MACDFast` 12, `MACDSlow` 26, `MACDSmooth` 9, `RSSPeriod` 10, `RSSSmooth` 40, `RSSSignal` 5, `DSPeriod` 10, `DSUpperThreshold` 90, `DSLowerThreshold` 10, `CrossoverBars` 2, `AllowLongs` true, `AllowShorts` true, `UseSessionFilter` true, `SessionStartTime` 73000, `SessionEndTime` 140000, `UseWeekFilter` false, `TradeWeek1` true, `TradeWeek2` true, `TradeWeek3` true, `TradeWeek4` true, `TradeWeek5` true, `UseStopLoss` false, `StopLossTicks` 40, `UseTakeProfit` false, `TakeProfitTicks` 80, `UseTrailingStop` false, `TrailActivationTicks` 30, `TrailStepTicks` 10, `UseMACDExit` true, `UseDailyProfitTarget` false, `DailyProfitTarget` 2000, `UseDailyStopLoss` false, `DailyStopLoss` 1000, `UseMaxDailyTrades` false, `MaxDailyTrades` 10, `UseDrawdownLimit` false, `MaxDrawdownPercent` 5; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy5EnhancedIndep` ([`Strategy5EnhancedIndep.cs`](Strategy5EnhancedIndep.cs), [`Strategy5EnhancedIndep.md`](Strategy5EnhancedIndep.md)) | Independent source written here for: June 11, 2026 Strategy 5 Enhanced, Strategy5_Enhanced_LIC. Needs no key | 2026-11-24, 3/3 byte-identical NQ exports, all ending 2026-11-13. Range 36 from 2026-08-13 had 5,451 trades, Minute 15 from 2023-01-01 had 3,818, and Minute 44 from 2025-11-01 had 418. |
| Optimized, label `s1b` | `Strategy5EnhancedOptimized` ([`Strategy5EnhancedOptimized.cs`](optimized/Strategy5EnhancedOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.39 against −0.48 for the reference set-up. [Section](optimized/README.md#strategy-5-enhanced-strategy5enhancedoptimized) |
| Alternative, label `s2` | `Strategy5EnhancedOptimized` with other settings (listed in the section) | Not the class default: it scores higher but holds trades longer than ten hours, which the reference set-up does not | Final score 0.41; settings and results in the [section](optimized/README.md#strategy-5-enhanced-strategy5enhancedoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 33 | 22 | 22 |
| `SessionStartTime` | 73000 | 23000 | 23000 |
| `SessionEndTime` | 140000 | 100000 | 100000 |
| `UseStopLoss` | off | on | on |
| `StopLossTicks` | 40 | 160 | 32 |
| `TakeProfitTicks` | 80 | 320 | 64 |
| `TrailActivationTicks` | 30 | 30 | 6 |
| `TrailStepTicks` | 10 | 10 | 2 |
| `UseMaxDailyTrades` | off | on | on |
| `MaxDailyTrades` | 10 | 1 | 1 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 736 | −$49 | −0.55 | −0.89 | 0.84 | $138,330 |
| Replica's recipe (reference set-up) | MNQ | 707 | −$5 | −0.51 | −0.83 | 0.85 | $13,525 |
| Replica's recipe (reference set-up) | ES | 736 | −$5 | −0.09 | −0.33 | 0.97 | $31,154 |
| Replica's recipe (reference set-up) | MES | 460 | −$0.2 | −0.04 | −0.66 | 0.99 | $3,832 |
| Optimized `s1b` | NQ | 1,118 | −$9 | −0.11 | 0.33 | 0.97 | $65,864 |
| Optimized `s1b` | MNQ | 1,077 | −$1 | −0.12 | 0.28 | 0.96 | $7,193 |
| Optimized `s1b` | ES | 1,172 | $27 | 0.53 | 0.93 | 1.18 | $16,853 |
| Optimized `s1b` | MES | 718 | $3 | 0.50 | 0.65 | 1.18 | $2,121 |
| Alternative `s2` | NQ | 544 | −$11 | −0.21 | 0.35 | 0.91 | $61,410 |
| Alternative `s2` | MNQ | 528 | −$2 | −0.32 | 0.20 | 0.87 | $6,538 |
| Alternative `s2` | ES | 589 | $20 | 0.62 | 0.97 | 1.30 | $11,516 |
| Alternative `s2` | MES | 363 | $2 | 0.52 | 0.66 | 1.24 | $1,259 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 0 ($0 a day) / 0 ($0 a day) / 16 ($177 a day) / 10 ($12 a day); contracts within the model's participation limit 0 / 0 / 1 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-03 to 2026-10-30): 747 trades, 40% winners, −$98,795. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.39 against −0.48 for the reference set-up: on NQ −0.32 over the whole history and 0.41 for 2024-26 (reference set-up: −0.44 and −0.91), on ES 0.50 and 0.97 (−0.21 and −0.38). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$18,947 on NQ and −$2,026 on MNQ, against $55,023 on ES and $3,666 on MES. **A candidate that scores higher is not the default, because it holds trades longer than ten hours and the reference set-up does not, which is the test of the holding rule:** `s2` scores 0.41, and 6% of its ES trades are held more than ten hours (reference set-up: none), none of them into the next calendar day (the longest lasts 13 hours). (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 5 Enhanced" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Core, running since Jul 27 2026, 123 closed trades, 39% winners, profit factor 1.56, $8,590 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy5EnhancedIndep.md`](Strategy5EnhancedIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-5-enhanced-strategy5enhancedoptimized); [the author's posts and files](../strategies/strategy-5.md) in the archive's catalog.

### Strategy 210B

Trades the direction of net price movement inside an ATR activity band, with optional signal inversion and additional one-contract entries. A wider ATR bracket, opposite flow or the session close ends the trade.

- **Entry rule:** At primary close compute net = Close[0] − Close[Window], Window=8. ReverseSignals=false leaves its sign unchanged. Require ATR(14) > 0 and the sum of absolute close changes divided by Window × ATR between MinFlowAtr=0.55 and MaxFlowAtr=1.5 inclusive. Positive net buys one NS_FlowLong, negative sells one NS_FlowShort, at market next open. Same-side additions are possible below MaxPyramidContracts=1 if that cap is raised.
- **Exits:** From fill, stop distance is max(1 price point, StopAtrMult=1.5 × signal ATR) and target distance TargetAtrMult=6 × signal ATR, rounded to nearest tick away from zero at ties, minimum one tick. Additions reuse the initial bracket distances per execution. Strictly opposing flow after any inversion submits NS_FlowBreak before the entry gates, including outside hours. Its historical next-open fill takes precedence over the bracket on that bar. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** BarsRequiredToTrade=40 and at least Window prior closes. StartTime=93500 through EndTime=155500 inclusive CT. MaxTradesPerDay=6 qualifying attempts per platform date, with entries blocked when the day's realized P&L is at or below −DailyLossLimit (DailyLossLimit=1000). Skip entries and additions on the last bar of each historical session. Evaluate flow exits first. Count the suppressed entry on the flow-exit fill bar. If that attempt was suppressed, count and suppress a second qualifying attempt on the immediately following bar when its open is strictly through the old target. CalendarCells=string.Empty permits all otherwise eligible weekday/hour combinations. EntriesPerDirection=100 is additionally limited by the position cap. LaminarRe=99 and TurbulentRe=198 are informational.
- **Documented set-up:** NQ 12-26, one-minute Last, CME US Index Futures ETH via instrument settings, US Central, stable session, one contract, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off.
- **Needs:** NinjaTrader ATR(14), primary closes and realized strategy trade history.
- **Limits:** Only the single-contract, non-inverted, unrestricted-calendar setup was verified. The historical retry rule tied with two alternatives. Multi-contract and live order handling were not compared.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy210BIndep.cs:24-28`, `Strategy210BIndep.cs:42-98`, `Strategy210BIndep.cs:101-165`, `Strategy210BIndep.cs:168-207`, `Strategy210Indep.md:13-48`, `Strategy210Indep.md:74-93`, `WORKFLOW.md:120`.
- **Entry rule in one line** (as the optimization study records it): Follow the sign of the eight-bar net close change when mean absolute one-bar change divided by ATR(14) is between 0.55 and 1.5 inclusive. A zero net change skips entry.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 1-minute bars; `Window` 8, `LaminarRe` 99, `TurbulentRe` 198, `MinFlowAtr` 0.55, `MaxFlowAtr` 1.5, `StopAtrMult` 1.5, `TargetAtrMult` 6, `DailyLossLimit` 1000, `MaxTradesPerDay` 6, `StartTime` 93500, `EndTime` 155500, `MaxPyramidContracts` 1, `ReverseSignals` false, `CalendarCells` ; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy210BIndep` ([`Strategy210BIndep.cs`](Strategy210BIndep.cs), [`Strategy210Indep.md`](Strategy210Indep.md)) | Independent source written here for: October 2026 Strategy 210B Ladder6, Strategy210B_LIC. Needs no key | 2026-11-24, 2/2 byte-identical NQ exports. The windows from 2019-01-01 and 2025-11-01 through 2026-11-13 had 11,555 and 1,342 trades. |
| Optimized, label `s2` | `Strategy210BOptimized` ([`Strategy210BOptimized.cs`](optimized/Strategy210BOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.57 against −3.30 for the reference set-up. [Section](optimized/README.md#strategy-210b-strategy210boptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 1 | 60 | 60 |
| `AtrPeriod` | 14 | 20 | 20 |
| `MinimumStopPoints` | 1 | 1 | 0.2 |
| `StopAtrMult` | 1.5 | 2.25 | 2.25 |
| `TargetAtrMult` | 6 | 9 | 9 |
| `DailyLossLimit` | 1000 | 50000000 | 50000000 |
| `StartTime` | 93500 | 20000 | 20000 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 11,429 | −$101 | −1.60 | −1.35 | 0.75 | $225,650 |
| Replica's recipe (reference set-up) | MNQ | 11,508 | −$19 | −2.77 | −2.34 | 0.61 | $37,445 |
| Replica's recipe (reference set-up) | ES | 11,972 | −$143 | −4.24 | −3.70 | 0.48 | $293,253 |
| Replica's recipe (reference set-up) | MES | 7,502 | −$23 | −6.20 | −5.76 | 0.35 | $29,973 |
| Optimized `s2` | NQ | 2,502 | $112 | 0.68 | 0.93 | 1.16 | $59,150 |
| Optimized `s2` | MNQ | 2,375 | $10 | 0.61 | 0.78 | 1.14 | $6,335 |
| Optimized `s2` | ES | 2,492 | −$3 | −0.03 | 0.73 | 0.99 | $78,703 |
| Optimized `s2` | MES | 1,580 | −$1 | −0.10 | 0.53 | 0.98 | $7,683 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 11 ($506 a day) / 10 ($45 a day) / 0 ($0 a day) / 0 ($0 a day); contracts within the model's participation limit 0 / 0 / 3 / 1. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-02 to 2026-11-13): 11,555 trades, 36% winners, −$6,940. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.57 against −3.30 for the reference set-up: on NQ 0.74 over the whole history and 0.97 for 2024-26 (reference set-up: −2.09 and −1.72), on ES 0.01 and 0.57 (−5.11 and −4.30). **It runs on 60-minute bars, where the reference set-up runs on one-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 60 times as much clock time; one that was changed as well covers its new number of the new bars. **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$5,490 on ES and −$1,313 on MES, against $228,802 on NQ and $19,816 on MNQ. **By the tests fixed before its grid ran, the evidence for this choice is weak.** The note written before this grid ran named three signs of weak evidence: a score above zero on NQ only, a score above zero only before 2024, and a choice at the 60-minute edge of the grid. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 210 B" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Core, running since Oct 05 2026, 151 closed trades, 34% winners, profit factor 1.27, $8,475 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy210Indep.md`](Strategy210Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-210b-strategy210boptimized); [the author's posts and files](../strategies/strategy-210.md) in the archive's catalog.

### Strategy 130

Trades midday MACD crossovers that clear a minimum MACD level and agree with the long moving average. A fixed stop becomes a trailing stop when price moves far enough in favor.

- **Entry rule:** While flat at bar close, use MACD(Close, MACDFast=12, MACDSlow=26, MACDSmooth=9) and SMA(Close, TrendFilterPeriod=200). Buy MACDLong when Close > SMA, MACD line > MACDThreshold=2, prior line ≤ prior signal and current line > signal. Sell MACDShort on the mirrored cross with Close < SMA and line < −MACDThreshold. Submit Quantity=1 at market for the next open.
- **Exits:** The 50-tick initial stop is active on the fill bar. If the position survives to that close, the fill bar's high or low counts toward trail activation. After TrailActivationTicks=100 favorable ticks, tighten the tick-rounded stop to TrailDistanceTicks=60 behind that extreme. If the new stop is already at or beyond the close, submit TrailCatchup at market for the next open. Manage it outside entry hours too. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. No target.
- **Filters and limits:** Direction=Both with LongOnly and ShortOnly alternatives. Require CurrentBar ≥ max(1, BarsRequiredToTrade=200, TrendFilterPeriod). SessionStartHour=12, SessionStartMinute=0, SessionEndHour=13, SessionEndMinute=30, both endpoints inclusive on the platform clock. Block entries when gross closed loss ticks ≥ DailyLossFloorTicks=50 or net closed ticks ≥ DailyProfitCeilingTicks=100, counted by calendar exit date and quantity.
- **Documented set-up:** NQ 12-26 merged back-adjusted Last, Tick 1000 and Minute 5, instrument hours, US Central, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off.
- **Needs:** NinjaTrader MACD, SMA, managed stops and closed-trade history. The tick-bar comparison used NinjaTrader's native tick bars.
- **Limits:** The release withheld the mechanics. Alternative daily-accounting interpretations fit the recorded settings. Other settings and live stop handling were not compared.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy130Indep.cs:49-99`, `Strategy130Indep.cs:104-142`, `Strategy130Indep.cs:145-216`, `Strategy130Indep.md:16-54`, `Strategy130Indep.md:68-74`, `Strategy130Indep.md:103-110`, `WORKFLOW.md:118`.
- **Entry rule in one line** (as the optimization study records it): Long requires an upward MACD(12,26,9) signal-line cross above +2 points and a close above SMA(200). Short requires a downward cross below −2 and a close below SMA(200).
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 5-minute bars; `Direction` Both, `Quantity` 1, `MACDFast` 12, `MACDSlow` 26, `MACDSmooth` 9, `MACDThreshold` 2, `TrendFilterPeriod` 200, `SessionStartHour` 12, `SessionStartMinute` 0, `SessionEndHour` 13, `SessionEndMinute` 30, `StopLossTicks` 50, `TrailActivationTicks` 100, `TrailDistanceTicks` 60, `DailyLossFloorTicks` 50, `DailyProfitCeilingTicks` 100; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy130Indep` ([`Strategy130Indep.cs`](Strategy130Indep.cs), [`Strategy130Indep.md`](Strategy130Indep.md)) | Independent source written here for: July 2026 Strategy 130 add-on, Strategy130_Enhanced_LIC. Needs no key | 2026-11-24, 2/2 byte-identical NQ exports. Tick 1000 had 48 trades for 2026-08-13 through 2026-11-13. Minute 5 had 91 for 2025-11-01 through 2026-11-13. |
| Optimized, label `s2` | `Strategy130Optimized` ([`Strategy130Optimized.cs`](optimized/Strategy130Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.81 against −0.37 for the reference set-up. [Section](optimized/README.md#strategy-130-strategy130optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 5 | 7 | 7 |
| `MACDThreshold` | 2 | 2 | 0.4 |
| `SessionEndHour` | 13 | 12 | 12 |
| `StopLossTicks` | 50 | 113 | 23 |
| `TrailActivationTicks` | 100 | 150 | 30 |
| `TrailDistanceTicks` | 60 | 75 | 15 |
| `DailyLossFloorTicks` | 50 | 38 | 8 |
| `DailyProfitCeilingTicks` | 100 | 250 | 50 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 728 | −$4 | −0.23 | −0.25 | 0.94 | $11,635 |
| Replica's recipe (reference set-up) | MNQ | 705 | −$0.4 | −0.26 | −0.19 | 0.93 | $1,365 |
| Replica's recipe (reference set-up) | ES | 376 | −$8 | −0.40 | −1.00 | 0.87 | $21,467 |
| Replica's recipe (reference set-up) | MES | 276 | −$1 | −0.40 | −0.92 | 0.88 | $1,842 |
| Optimized `s2` | NQ | 204 | $8 | 0.53 | 1.00 | 1.28 | $6,445 |
| Optimized `s2` | MNQ | 198 | $1 | 0.44 | 0.84 | 1.22 | $523 |
| Optimized `s2` | ES | 206 | $1 | 0.14 | 0.96 | 1.07 | $6,166 |
| Optimized `s2` | MES | 151 | −$0.1 | −0.07 | 0.64 | 0.97 | $652 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 11 ($36 a day) / 9 ($3 a day) / 3 ($2 a day) / 0 ($0 a day); contracts within the model's participation limit 0 / 0 / 9 / 5. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-02 to 2026-11-03): 732 trades, 35% winners, $10,920. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.81 against −0.37 for the reference set-up: on NQ 0.60 over the whole history and 1.15 for 2024-26 (reference set-up: −0.02 and −0.07), on ES 0.28 and 1.23 (−0.50 and −0.89). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$70 on MES, against $16,197 on NQ, $1,283 on MNQ and $2,170 on ES. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$3,697 together and 2023 to 2026 net $5,867. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 130" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Core, running since Jul 28 2026, 75 closed trades, 43% winners, profit factor 1.38, $4,595 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy130Indep.md`](Strategy130Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-130-strategy130optimized); [the author's posts and files](../strategies/strategy-130.md) in the archive's catalog.

### Strategy 4 Enhanced

Trades a fresh MACD crossover when ADX is both strong and rising. A qualifying opposite entry reverses the position, with a stop, target and session-close exit also active.

- **Entry rule:** At primary bar close, require ADX(ADXPeriod=14)[0] > ADXThreshold=25 and > ADX[2]. A one-bar cross of MACD(MACDFast=12, MACDSlow=26, MACDSmooth=9) line above its signal buys Long, below sells Short. AllowLongs=true, AllowShorts=true, DefaultQuantity=1. Submit at market for the next open when flat or opposite.
- **Exits:** A 40-tick stop-market and an 80-tick profit limit are active from the fill, including on the entry bar. The historical target requires penetration. An eligible opposite entry reverses. A bare adverse MACD cross has no separate exit. UseTrailingStop=false, TrailActivationTicks=30, TrailStepTicks=10. At the default trail distances, a favorable close of at least 30 ticks locks 20 ticks plus 10 for every full 10 ticks beyond activation, including on the first qualifying close. It modifies the fixed stop or uses a standalone stop-market. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** BarsRequiredToTrade=30. Live order handling uses StartBehavior=WaitUntilFlat and RealtimeErrorHandling=StopCancelClose. UseSessionFilter=false, SessionStartTime=08:30 inclusive, SessionEndTime=15:00 exclusive, platform time. UseWeekFilter=false, TradeWeek1 through TradeWeek5=true. Optional entry gates use trading-day realized P&L and filled orders: UseDailyProfitTarget=false, DailyProfitTarget=2000, UseDailyStopLoss=false, DailyStopLoss=1000, UseMaxDailyTrades=false, MaxDailyTrades=10. UseDrawdownLimit=false, MaxDrawdownPercent=5 measures decline from a positive cumulative realized-profit peak.
- **Documented set-up:** NQ 12-26 Last, Range 36 and 5- and 15-minute bars, instrument hours, US Central, break at EOD, one contract, Standard fills, Slippage=2, IsFillLimitOnTouch=false, commissions off.
- **Needs:** NinjaTrader MACD and ADX. Range 36 comparison used native range bars.
- **Limits:** The compared licensed defaults have brackets on. The June post's published backtests ran them off. Enabled optional controls and live behavior were not verified.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy4EnhancedIndep.cs:49-119`, `Strategy4EnhancedIndep.cs:130-181`, `Strategy4EnhancedIndep.cs:184-245`, `Strategy4EnhancedIndep.cs:248-274`, `Strategy4EnhancedIndep.md:11-47`, `Strategy4EnhancedIndep.md:72-80`, `WORKFLOW.md:113`, `replay/RESULTS.md:38-40`.
- **Entry rule in one line** (as the optimization study records it): The last bar must cross MACD(12,26,9) through its average, upward for a long or downward for a short. Both sides require ADX(14) above 25 and above its value two bars ago.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 33-minute bars; `MACDFast` 12, `MACDSlow` 26, `MACDSmooth` 9, `ADXPeriod` 14, `ADXThreshold` 25, `AllowLongs` true, `AllowShorts` true, `UseSessionFilter` false, `SessionStartTime` 08:30:00, `SessionEndTime` 15:00:00, `UseWeekFilter` false, `TradeWeek1` true, `TradeWeek2` true, `TradeWeek3` true, `TradeWeek4` true, `TradeWeek5` true, `UseStopLoss` false, `StopLossTicks` 40, `UseTakeProfit` false, `TakeProfitTicks` 80, `UseTrailingStop` false, `TrailActivationTicks` 30, `TrailStepTicks` 10, `UseDailyProfitTarget` false, `DailyProfitTarget` 2000, `UseDailyStopLoss` false, `DailyStopLoss` 1000, `UseMaxDailyTrades` false, `MaxDailyTrades` 10, `UseDrawdownLimit` false, `MaxDrawdownPercent` 5; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy4EnhancedIndep` ([`Strategy4EnhancedIndep.cs`](Strategy4EnhancedIndep.cs), [`Strategy4EnhancedIndep.md`](Strategy4EnhancedIndep.md)) | Independent source written here for: June 2026 Strategy 4 Enhanced, Strategy4_Enhanced_LIC. Needs no key | 2026-11-24, 3/3 byte-identical NQ exports, all ending 2026-11-13. Range 36 from 2026-08-13 had 1,664 trades, Minute 15 from 2023-01-01 had 1,238, and Minute 5 from 2025-11-01 had 1,048. |
| Optimized, label `s1` | `Strategy4EnhancedOptimized` ([`Strategy4EnhancedOptimized.cs`](optimized/Strategy4EnhancedOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.45 against −0.03 for the reference set-up. [Section](optimized/README.md#strategy-4-enhanced-strategy4enhancedoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 33 | 55 | 55 |
| `UseSessionFilter` | off | on | on |
| `SessionStartTime` | 08:30:00 | 02:00:00 | 02:00:00 |
| `SessionEndTime` | 15:00:00 | 08:30:00 | 08:30:00 |
| `StopLossTicks` | 40 | 40 | 8 |
| `TakeProfitTicks` | 80 | 80 | 16 |
| `TrailActivationTicks` | 30 | 30 | 6 |
| `TrailStepTicks` | 10 | 10 | 2 |
| `UseMaxDailyTrades` | off | on | on |
| `AdxRiseBars` | 2 | 3 | 3 |
| `CrossoverBars` | 1 | 2 | 2 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 1,253 | $8 | 0.05 | 0.40 | 1.02 | $98,672 |
| Replica's recipe (reference set-up) | MNQ | 1,201 | $1 | 0.09 | 0.36 | 1.03 | $10,600 |
| Replica's recipe (reference set-up) | ES | 1,196 | −$18 | −0.22 | −0.15 | 0.94 | $70,721 |
| Replica's recipe (reference set-up) | MES | 750 | −$2 | −0.19 | −0.11 | 0.95 | $5,053 |
| Optimized `s1` | NQ | 397 | $40 | 0.41 | 0.76 | 1.19 | $47,198 |
| Optimized `s1` | MNQ | 379 | $6 | 0.66 | 0.87 | 1.32 | $2,947 |
| Optimized `s1` | ES | 371 | −$6 | −0.11 | 1.16 | 0.95 | $72,558 |
| Optimized `s1` | MES | 257 | $2 | 0.35 | 1.13 | 1.16 | $3,009 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 25 ($383 a day) / 86 ($201 a day) / 0 ($0 a day) / 25 ($20 a day); contracts within the model's participation limit 0 / 0 / 0 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-03 to 2026-11-12): 1,266 trades, 40% winners, $32,095. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.45 against −0.03 for the reference set-up: on NQ 0.20 over the whole history and 0.51 for 2024-26 (reference set-up: −0.05 and 0.34), on ES −0.11 and 1.21 (−0.22 and −0.20). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$11,295 on ES, against $80,895 on NQ, $12,623 on MNQ and $2,663 on MES. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,144 together and 2024 to 2026 net $4,808. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 4 Enhanced" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Incubator, running since Jul 28 2026, 26 closed trades, 27% winners, profit factor 2.07, $4,265 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy4EnhancedIndep.md`](Strategy4EnhancedIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-4-enhanced-strategy4enhancedoptimized); [the author's posts and files](../strategies/strategy-4.md) in the archive's catalog.

### Strategy 4455

Combines the Strategy 4 ADX test and Strategy 5 double-stochastics test around one MACD crossover. Trades end by bracket, reversal, adverse MACD cross or session close.

- **Entry rule:** At primary bar close, a MACD(MACDFast=12, MACDSlow=26, MACDSmooth=9) cross above/below signal within CrossoverBars=2 supplies long/short direction. UseADXFilter=true requires ADX(ADXPeriod=14)[0] > ADXThreshold=25 and > ADX[2]. UseDoubleStochFilter=true requires DoubleStochasticsinput(RSS(Close, RSSPeriod=10, RSSSmooth=40, RSSSignal=5), DSPeriod=10) ≥ DSUpperThreshold=90 long or ≤ DSLowerThreshold=10 short. RequireAllFilters=true requires both. False accepts either enabled test, a lone enabled test governs, and disabling both leaves MACD alone. Submit DefaultQuantity=1 at market for next open when flat or opposite.
- **Exits:** An eligible reversal takes priority. Otherwise UseMACDExit=true closes a long on a fresh one-bar downcross or a short on an upcross. The 40-tick stop and 80-tick target can execute on the entry bar. After an intrabar exit, that bar's close can submit another entry if the recent cross and filters still qualify. UseTrailingStop=false, TrailActivationTicks=30, TrailStepTicks=10 moves to breakeven at activation if enabled and locks each further completed step, using a standalone stop when the fixed stop is off. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** BarsRequiredToTrade=50, AllowLongs=true and AllowShorts=true. Live order handling uses StartBehavior=WaitUntilFlat and RealtimeErrorHandling=StopCancelClose. UseSessionFilter=false, SessionStartTime=08:30 and SessionEndTime=15:00 both inclusive, platform time. UseWeekFilter=false, TradeWeek1 through TradeWeek5=true. Trading-day realized-result and filled-entry gates are UseDailyProfitTarget=false, DailyProfitTarget=2000, UseDailyStopLoss=false, DailyStopLoss=1000, UseMaxDailyTrades=false, MaxDailyTrades=10. UseDrawdownLimit=false, MaxDrawdownPercent=5 measures decline from a positive cumulative realized-profit peak.
- **Documented set-up:** NQ 12-26 Last, 5- and 15-minute bars, instrument hours, US Central, recorded session breaks, one contract, Standard fills, Slippage=2, IsFillLimitOnTouch=false, commissions off.
- **Needs:** NinjaTrader MACD, ADX and RSS, plus the local author-supplied DoubleStochasticsinput.cs.
- **Limits:** The compared configuration required both filters, with stop and target enabled. Alternative filter combinations, optional limits, trailing and live execution were not established by those runs.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy4455Indep.cs:45-129`, `Strategy4455Indep.cs:133-208`, `Strategy4455Indep.cs:211-272`, `Strategy4455Indep.md:11-25`, `Strategy4455Indep.md:40-53`, `Strategy4455Indep.md:79-87`, `WORKFLOW.md:115`.
- **Entry rule in one line** (as the optimization study records it): A MACD(12,26,9) cross within two bars requires both ADX(14) above 25 and rising versus two bars ago, and double stochastic(10) on RSS(10,40,5) at least 90 for a long or at most 10 for a short. The ADX trend test applies to both directions.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 33-minute bars; `MACDFast` 12, `MACDSlow` 26, `MACDSmooth` 9, `CrossoverBars` 2, `UseMACDExit` true, `UseDailyProfitTarget` false, `DailyProfitTarget` 2000, `UseDailyStopLoss` false, `DailyStopLoss` 1000, `UseMaxDailyTrades` false, `MaxDailyTrades` 10, `UseDrawdownLimit` false, `MaxDrawdownPercent` 5, `ADXPeriod` 14, `ADXThreshold` 25, `RSSPeriod` 10, `RSSSmooth` 40, `RSSSignal` 5, `DSPeriod` 10, `DSUpperThreshold` 90, `DSLowerThreshold` 10, `UseADXFilter` true, `UseDoubleStochFilter` true, `RequireAllFilters` true, `AllowLongs` true, `AllowShorts` true, `UseSessionFilter` false, `SessionStartTime` 08:30:00, `SessionEndTime` 15:00:00, `UseWeekFilter` false, `TradeWeek1` true, `TradeWeek2` true, `TradeWeek3` true, `TradeWeek4` true, `TradeWeek5` true, `UseStopLoss` false, `StopLossTicks` 40, `UseTakeProfit` false, `TakeProfitTicks` 80, `UseTrailingStop` false, `TrailActivationTicks` 30, `TrailStepTicks` 10; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy4455Indep` ([`Strategy4455Indep.cs`](Strategy4455Indep.cs), [`Strategy4455Indep.md`](Strategy4455Indep.md)) | Independent source written here for: June 2026 Strategy 4455, Strategy4455_LIC. Needs no key | 2026-11-24, 3/3 byte-identical NQ exports, all ending 2026-11-13. Minute 5 from 2019-01-01 and 2025-11-01 had 3,814 and 562 trades. Minute 15 from 2023-01-01 had 740. |
| Optimized, label `s1` | `Strategy4455Optimized` ([`Strategy4455Optimized.cs`](optimized/Strategy4455Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.25 against −0.29 for the reference set-up. [Section](optimized/README.md#strategy-4455-strategy4455optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 33 | 22 | 22 |
| `UseMACDExit` | on | off | off |
| `UseMaxDailyTrades` | off | on | on |
| `UseSessionFilter` | off | on | on |
| `SessionStartTime` | 08:30:00 | 17:00:00 | 17:00:00 |
| `SessionEndTime` | 15:00:00 | 22:00:00 | 22:00:00 |
| `StopLossTicks` | 40 | 40 | 8 |
| `TakeProfitTicks` | 80 | 80 | 16 |
| `UseTrailingStop` | off | on | on |
| `TrailActivationTicks` | 30 | 30 | 6 |
| `TrailStepTicks` | 10 | 10 | 2 |
| `AdxRiseBars` | 2 | 3 | 3 |
| `ExitCrossoverBars` | 1 | 2 | 2 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 705 | −$16 | −0.19 | −0.39 | 0.94 | $79,480 |
| Replica's recipe (reference set-up) | MNQ | 672 | −$2 | −0.21 | −0.38 | 0.93 | $7,489 |
| Replica's recipe (reference set-up) | ES | 660 | −$23 | −0.45 | −0.30 | 0.85 | $59,196 |
| Replica's recipe (reference set-up) | MES | 438 | −$4 | −0.65 | −0.93 | 0.80 | $5,748 |
| Optimized `s1` | NQ | 260 | −$0.2 | −0.01 | 0.38 | 0.99 | $22,999 |
| Optimized `s1` | MNQ | 259 | −$0.5 | −0.13 | 0.13 | 0.90 | $2,636 |
| Optimized `s1` | ES | 290 | −$4 | −0.20 | −0.29 | 0.83 | $15,585 |
| Optimized `s1` | MES | 194 | −$0.3 | −0.14 | −0.19 | 0.88 | $1,307 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day); contracts within the model's participation limit 0 / 0 / 0 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-03 to 2026-11-10): 713 trades, 39% winners, −$25,465. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.25 against −0.29 for the reference set-up: on NQ −0.08 over the whole history and 0.61 for 2024-26 (reference set-up: 0.03 and −0.41), on ES 0.04 and 0.40 (−0.46 and −0.30). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$458 on NQ, −$944 on MNQ, −$8,008 on ES and −$373 on MES. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 4455" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Core, running since Sep 29 2026, 120 closed trades, 35% winners, profit factor 1.05, $820 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy4455Indep.md`](Strategy4455Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-4455-strategy4455optimized); [the author's posts and files](../strategies/strategy-4455.md) in the archive's catalog.

### Strategy 133

Fades an evening bar when exactly one wick meets its four-tick Bollinger-band proximity test. A trade can end at its bracket, on a close reaching the middle band, or as the trading window ends.

- **Entry rule:** At a flat bar close, use BollingerPeriod=20, BollingerStdDev=1.5. Buy IceLong if Low ≤ lower band + LimitOffsetTicks=4 ticks, or sell IceShort if High ≥ upper band − the same offset. Exactly one test must pass. Submit a market order for OrderQuantity=1 at the qualifying close. Its historical fill is at the next open. The offset measures proximity to the band, not an entry limit price.
- **Exits:** Fill-relative StopOffsetTicks=16 and Target1Pct=40 ticks, both eligible on the entry bar. These conditions submit a market exit for the next open. The working target requires trade-through and can take precedence over the queued exit. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. UseTrailOnRunner=false is required.
- **Filters and limits:** Direction=Both. Start at index max(BarsRequiredToTrade=50, BollingerPeriod + BandwidthLookback=100 − 2), default 118. Require IceMinBars=1 consecutive qualifying widths. IceThresholdPct=100 admits every width. Below 100, use normalized width (upper−lower)/abs(middle), taking zero when middle is zero, and compare it inclusively with the stated lookback threshold. TradingStartTime=2145 and TradingEndTime=0 include 21:45 and midnight CT. FlattenTime=1500 truncates a window only if it contains that cutoff. MaxDailyLoss=0 and MaxDailyTrades=0 disable session loss and filled-entry caps. If a target is penetrated on the bar after a queued middle-band exit and the sole signal opposes the old side, Only the old side is eligible until a permitted same-side order is submitted or the restriction resets outside the window or at session start.
- **Documented set-up:** NQ 12-26 Last, Tick 150 and Minute 1, US Central, instrument hours, break at EOD, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off. The published figures refer to MNQ. Both recorded comparisons used NQ.
- **Needs:** NinjaTrader Bollinger and a locally calculated bandwidth series. The tick comparison used native tick bars.
- **Limits:** Configuration requires ReentryBars=2 and rejects enabling UseKeltnerSqueeze, UseKeltnerUpper, UseKeltnerLower, UseRSIFilter, UseDailyBias, UseFrostDepth, UseSonar, UseIceIntegrity, UseWickFilter, UseSeasonalFilter or UseTrailOnRunner, all false. The strategy also defaults ShowBollingerBands, ShowIceBackground, ShowHoleMarkers, ShowFillArrows and EnableAlerts to true. Chart output requires a chart, and fill alerts run in real time. Historical exit competition was inferred. The native verification supersedes the earlier local report.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy133Indep.cs:49-133`, `Strategy133Indep.cs:137-212`, `Strategy133Indep.cs:215-285`, `Strategy133Indep.md:3-42`, `Strategy133Indep.md:44-53`, `Strategy133Indep.md:73-80`, `WORKFLOW.md:118`.
- **Entry rule in one line** (as the optimization study records it): With qualifying Bollinger bandwidth, buy a wick within four ticks of the lower band or sell a wick within four ticks of the upper band. Exactly one side must qualify.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 27-minute bars; `Direction` Both, `BollingerPeriod` 20, `BollingerStdDev` 1.5, `BandwidthLookback` 100, `IceThresholdPct` 100, `UseKeltnerSqueeze` false, `KeltnerPeriod` 20, `KeltnerMultiplier` 1.5, `IceMinBars` 1, `UseKeltnerUpper` false, `UseKeltnerLower` false, `UseRSIFilter` false, `RSIPeriod` 14, `RSIOverbought` 70, `RSIOversold` 30, `UseDailyBias` false, `UseFrostDepth` false, `FrostATRPeriod` 14, `FrostThreshold` 35, `UseSonar` false, `SonarLookback` 20, `SonarMinPings` 2, `UseIceIntegrity` false, `IntegrityLookback` 8, `UseWickFilter` false, `MinWickPct` 40, `TradingStartTime` 2145, `TradingEndTime` 0, `FlattenTime` 1500, `UseSeasonalFilter` false, `SeasonalThresholdPct` 40, `OrderQuantity` 1, `LimitOffsetTicks` 4, `ReentryBars` 2, `StopOffsetTicks` 16, `Target1Pct` 40, `UseMidBandExit` true, `UseTrailOnRunner` false, `TrailStopTicks` 16, `MaxDailyLoss` 0, `MaxDailyTrades` 0, `ShowIceBackground` true, `ShowHoleMarkers` true, `ShowFillArrows` true, `ShowBollingerBands` true, `EnableAlerts` true; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy133Indep` ([`Strategy133Indep.cs`](Strategy133Indep.cs), [`Strategy133Indep.md`](Strategy133Indep.md)) | Independent source written here for: July 2026 Strategy 133 add-on, Strategy133_Enhanced_LIC. Needs no key | 2026-11-24, 2/2 byte-identical NQ exports. Tick 150 had 2,414 trades for 2026-08-13 through 2026-11-13. Minute 1 had 10,225 for 2025-11-01 through 2026-11-13. |
| Optimized, label `s2` | `Strategy133Optimized` ([`Strategy133Optimized.cs`](optimized/Strategy133Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score −3.36 against −4.17 for the reference set-up. [Section](optimized/README.md#strategy-133-strategy133optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 27 | 124 | 124 |
| `TradingStartTime` | 2145 | 1145 | 1145 |
| `TradingEndTime` | 0 | 1600 | 1600 |
| `FlattenTime` | 1500 | 1400 | 1400 |
| `LimitOffsetTicks` | 4 | 4 | 1 |
| `StopOffsetTicks` | 16 | 8 | 2 |
| `Target1Pct` | 40 | 75 | 15 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 2,784 | −$53 | −4.90 | −5.44 | 0.34 | $108,461 |
| Replica's recipe (reference set-up) | MNQ | 2,703 | −$7 | −5.86 | −6.66 | 0.27 | $12,927 |
| Replica's recipe (reference set-up) | ES | 1,948 | −$36 | −2.79 | −3.48 | 0.53 | $74,034 |
| Replica's recipe (reference set-up) | MES | 1,212 | −$6 | −4.60 | −4.94 | 0.34 | $8,063 |
| Optimized `s2` | NQ | 1,213 | −$14 | −2.12 | −2.32 | 0.61 | $28,400 |
| Optimized `s2` | MNQ | 1,160 | −$2 | −3.54 | −3.55 | 0.46 | $4,517 |
| Optimized `s2` | ES | 1,234 | −$18 | −5.38 | −5.79 | 0.35 | $37,129 |
| Optimized `s2` | MES | 794 | −$3 | −8.07 | −8.03 | 0.24 | $3,627 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day); contracts within the model's participation limit 2 / 1 / 9 / 5. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-04 to 2026-11-13): 2,802 trades, 30% winners, −$1,715. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −3.36 against −4.17 for the reference set-up: on NQ −1.61 over the whole history and −2.05 for 2024-26 (reference set-up: −4.56 and −5.31), on ES −4.37 and −5.41 (−3.22 and −3.60). **It runs on 124-minute bars, where the reference set-up runs on 27-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 4.59 times as much clock time; one that was changed as well covers its new number of the new bars. **Its final score is not above zero.** The score is the average of four risk-adjusted figures (NQ and ES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$28,286 on NQ and −$37,129 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 133 — 27 Min" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Incubator, running since Oct 08 2026, 13 closed trades, 54% winners, profit factor 1.14, $170 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy133Indep.md`](Strategy133Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-133-strategy133optimized); [the author's posts and files](../strategies/strategy-133.md) in the archive's catalog.

### Strategy 101v2

Trades a price move confirmed by three aligned EMAs, VWAP, RSI and increasing volume. A trade has a point-based stop and target, with a move to breakeven and a tightening stop on favorable closes.

- **Entry rule:** While flat, at bar close, buy when EMA8Period=8, EMA21Period=21 and EMA55Period=55 give fast > middle > slow, Close > VWAP, 40 < RSI(RSIPeriod=14, smoothing 1) < 70, Close > prior close and Volume > prior volume × VolumeThreshold=1.2. Sell short with fast < middle < slow, Close < VWAP, 30 < RSI < 60, Close < prior close and the same volume test. Submit a market order for DefaultQuantity=1, filled at the next historical open.
- **Exits:** From the signal close, set a stop RiskPerTradePoints=10 points away and a target RewardToRiskRatio=2.0 times that distance away. Within trading hours, a favorable close at least RiskPerTradePoints × TrailingStopTrigger=1.0 from the actual entry fill moves the stop to breakeven. Strictly beyond the trigger, calculate a stop RiskPerTradePoints × TrailingStopDistance behind the close and move it only if it tightens the existing stop. A risk halt requests a market flatten even outside the entry window. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=600.
- **Filters and limits:** BarsRequiredToTrade=60. The platform-clock window includes 09:30 and 15:50. TradeDirection=Both also supports LongsOnly and ShortsOnly. MinTimeBetweenTrades=15 minutes measures from submission. MaxDailyTrades=4 counts submissions by calendar date and can flatten the fourth position at the next check. Other coded halt tests are daily realized loss ≥ DailyLossLimit=600, consecutive losses ≥ MaxConsecutiveLosses=3, cumulative peak-to-current loss ≥ TrailingDrawdownLimit=2000, and positive daily realized profit as a percentage of positive cumulative profit > ConsistencyTarget=40.0.
- **Documented set-up:** NQ 12-26 minute bars, instrument trading hours, US Central platform clock, both directions, one contract, Standard historical fills, Slippage=1, IsFillLimitOnTouch=false, commissions off. The four settings used 30, 31 or 90 minutes.
- **Needs:** NinjaTrader EMA and RSI. VWAP() is supplied by the author's Strategy 101 package, not by standard NT8 or a file in this folder. Its open VWAPx.cs declares VWAP. The original native comparison bound to the licensed package's same-named indicator. A test copy using the open indicator matched at all four settings.
- **Limits:** The 2026-11-29 correction supersedes the document's expected halt tests. Realized accounting requires a Filled exit callback with marketPosition=Flat, although the cited NT8 guide lists Long and Short. Two tightened-limit checks on a copy that reproduced the default run returned its 841 trades byte for byte. The trades directly show failures of three limits. The conclusion about consistency comes from the shared accounting code. MaxDailyTrades operated. The four realized-result controls did not protect the historical run. The licensed lists establish the drawdown failure directly and do not settle its other three controls. Partial fills, one-sided settings and live behavior were not compared.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy101v2Indep.cs:93-151`, `Strategy101v2Indep.cs:155-311`, `Strategy101v2Indep.cs:313-374`, `Strategy101v2Indep.cs:388-490`, `Strategy101v2Indep.md:77-123`, `WORKFLOW.md:106`, `replay/RESULTS.md:30-56`.
- **Entry rule in one line** (as the optimization study records it): Long requires EMA8 > EMA21 > EMA55, a rising close above VWAP, RSI strictly between 40 and 70, and volume above 1.2 times the prior bar. Short reverses trend, close and momentum comparisons, uses RSI between 30 and 60, and keeps the same volume test.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 90-minute bars; `TradeDirection` Both, `RiskPerTradePoints` 10, `RewardToRiskRatio` 2, `DailyLossLimit` 600, `MaxDailyTrades` 4, `ConsistencyTarget` 40, `MaxConsecutiveLosses` 3, `MinTimeBetweenTrades` 15, `TrailingStopTrigger` 1, `TrailingStopDistance` 0.75, `TrailingDrawdownLimit` 2000, `EMA8Period` 8, `EMA21Period` 21, `EMA55Period` 55, `RSIPeriod` 14, `VolumeThreshold` 1.2; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy101v2Indep` ([`Strategy101v2Indep.cs`](Strategy101v2Indep.cs), [`Strategy101v2Indep.md`](Strategy101v2Indep.md)) | Independent source written here for: May 2026 Strategy 101v2, Strategy101v2_LIC, built from the author's open Strategy 101 entry rule and six documented v2 changes. Needs no key | Byte-identical NQ exports at four settings. On 2026-11-23, 30- and 90-minute runs for 2023-01-01 through 2026-11-13 had 612 and 391 trades. On 2026-11-24, 31- and 90-minute runs for 2025-11-01 through 2026-11-13 matched same-day Central-clock licensed reruns at 160 and 120 trades. The earlier audit recorded 224 and 81. Its Eastern clock is inferred. |
| Optimized, label `s2` | `Strategy101v2Optimized` ([`Strategy101v2Optimized.cs`](optimized/Strategy101v2Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score −0.19 against −0.46 for the reference set-up. **The section's verdict calls the evidence weak.** [Section](optimized/README.md#strategy-101v2-strategy101v2optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| `SessionEndHour` | 15 | 11 | 11 |
| `LongRsiLower` | 40 | 55 | 55 |
| `RiskPerTradePoints` | 10 | 10 | 5 |
| `RewardToRiskRatio` | 2 | 3 | 3 |
| `TrailingStopDistance` | 0.75 | 1.25 | 1.25 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 836 | −$10 | −0.91 | −1.05 | 0.81 | $22,999 |
| Replica's recipe (reference set-up) | MNQ | 650 | −$1 | −1.24 | −0.89 | 0.74 | $2,700 |
| Replica's recipe (reference set-up) | ES | 1,016 | −$9 | −0.38 | −0.65 | 0.91 | $22,104 |
| Replica's recipe (reference set-up) | MES | 486 | −$1 | −0.56 | −0.68 | 0.87 | $2,020 |
| Optimized `s2` | NQ | 519 | −$5 | −0.45 | −0.83 | 0.88 | $17,406 |
| Optimized `s2` | MNQ | 498 | −$1 | −0.98 | −1.06 | 0.76 | $2,472 |
| Optimized `s2` | ES | 553 | −$3 | −0.23 | −0.31 | 0.94 | $9,051 |
| Optimized `s2` | MES | 339 | −$1 | −0.55 | −0.52 | 0.86 | $1,190 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day); contracts within the model's participation limit 4 / 2 / 9 / 7. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-09 to 2026-11-12): 841 trades, 42% winners, $21,820. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −0.19 against −0.46 for the reference set-up: on NQ −0.10 over the whole history and −0.72 for 2024-26 (reference set-up: −0.59 and −0.87), on ES −0.09 and 0.17 (−0.26 and −0.13). **Its final score is not above zero.** The score is the average of four risk-adjusted figures (NQ and ES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$10,231 on NQ and −$6,533 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.60. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 101 V2" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Observe, running since Jul 27 2026, 8 closed trades, 12% winners, profit factor 0.18, −$1,290 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy101v2Indep.md`](Strategy101v2Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-101v2-strategy101v2optimized); [the author's posts and files](../strategies/strategy-101.md) in the archive's catalog.

### Strategy 120a Enhanced (July)

Buys when two consecutive bar closes on the same date straddle the entry time. An ATR stop, target or session close ends the position.

- **Entry rule:** While flat with EnableLong=true, require an unused platform date, both bars on that date, and previous bar time < EntryHour=8, EntryMinute=30 ≤ current bar time. Set the bracket, submit BuyOpen at the current close for DefaultQuantity=1, and reserve the date. An accepted historical entry fills on the next bar's open with the configured slippage. A submission at the session-ending threshold can be dropped and still reserve the date. A first evening bar after the threshold does not suffice.
- **Exits:** Tick-rounded stop at signal Close − StopAtrMult=4.0 × ATR(AtrPeriod=14), target at Close + TargetAtrMult=1.5 × ATR. Before bar index AtrPeriod, use FallbackStopTicks=640 and FallbackTargetTicks=240 from the fill. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. MaxBarsInTrade=5 is displayed but never tested.
- **Filters and limits:** BarsRequiredToTrade=0 with at least one prior bar, one submission per calendar date, EntriesPerDirection=1. EnableShort=false, EnableRegimeFilter=false and RegimeEmaPeriod=50 are exposed but unused. Changing them does not add shorts or an EMA gate.
- **Documented set-up:** 60-minute Last bars, NQ 12-26 and the 17-market comparison, instrument hours, stable sessions, US Central, one contract, Standard fills, Slippage=2, IsFillLimitOnTouch=false, commissions off. The long window used 08:30 CT and the short NQ window used 09:30 on the same clock.
- **Needs:** NinjaTrader ATR. The source does not instantiate an EMA.
- **Limits:** Only the recorded long configuration was verified. The short, regime-filter and five-bar panel settings supply no implemented behavior. Alternative clock tests tied on the local sample.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy120aEnhIndep.cs:28-70`, `Strategy120aEnhIndep.cs:74-105`, `Strategy120aEnhIndep.cs:123-163`, `Strategy120aEnhIndep.md:36-78`, `Strategy120aEnhIndep.md:113-140`, `WORKFLOW.md:117`, `replay/RESULTS.md:133-138`, `replay/RESULTS.md:227-232`.
- **Entry rule in one line** (as the optimization study records it): Enter long from flat once per calendar date when two consecutive closes on that date cross 08:30 CT, with the previous close before the threshold and the current close at or after it.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 60-minute bars; `AtrPeriod` 14, `StopAtrMult` 4, `TargetAtrMult` 1.5, `MaxBarsInTrade` 5, `EntryHour` 8, `EntryMinute` 30, `EnableLong` true, `EnableShort` false, `FallbackStopTicks` 640, `FallbackTargetTicks` 240, `EnableRegimeFilter` false, `RegimeEmaPeriod` 50; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy120aEnhIndep` ([`Strategy120aEnhIndep.cs`](Strategy120aEnhIndep.cs), [`Strategy120aEnhIndep.md`](Strategy120aEnhIndep.md)) | Independent source written here for: July 2026 Strategy 120a Enhanced add-on, Strategy120a_Enhanced_LIC. Needs no key | 2026-11-24, 20/20 byte-identical exports across 17 markets using the same-day licensed rerun for NG. NQ had 2,028 trades for 2019-01-01 through 2026-11-13 and 266 for 2025-11-01 through 2026-11-13. NG matched at 2,024 trades on November 24 and returned to the earlier 2,023-trade export on November 26. The two exports also differ in one exit price. |
| Optimized, label `s1` | `Strategy120aEnhOptimized` ([`Strategy120aEnhOptimized.cs`](optimized/Strategy120aEnhOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.39 against 0.14 for the reference set-up. [Section](optimized/README.md#strategy-120a-enhanced-july-strategy120aenhoptimized) |
| Capacity alternative, label `s2` | `Strategy120aEnhOptimized` with other settings (listed in the section) | Not the class default: it earns more at the size the cost model accepts | Final score 0.35; settings and results in the [section](optimized/README.md#strategy-120a-enhanced-july-strategy120aenhoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| `AtrPeriod` | 14 | 8 | 8 |
| `TargetAtrMult` | 1.5 | 2.25 | 2.25 |
| `FallbackStopTicks` | 640 | 640 | 128 |
| `FallbackTargetTicks` | 240 | 240 | 48 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 2,007 | $34 | 0.22 | 0.29 | 1.04 | $88,712 |
| Replica's recipe (reference set-up) | MNQ | 1,921 | $1 | 0.08 | 0.14 | 1.01 | $8,829 |
| Replica's recipe (reference set-up) | ES | 2,009 | $13 | 0.16 | 0.18 | 1.03 | $56,812 |
| Replica's recipe (reference set-up) | MES | 1,251 | −$2 | −0.18 | 0.05 | 0.97 | $4,131 |
| Optimized `s1` | NQ | 2,007 | $63 | 0.37 | 0.73 | 1.06 | $100,904 |
| Optimized `s1` | MNQ | 1,921 | $5 | 0.28 | 0.59 | 1.05 | $10,571 |
| Optimized `s1` | ES | 2,009 | $25 | 0.26 | 0.53 | 1.04 | $34,444 |
| Optimized `s1` | MES | 1,251 | $1 | 0.10 | 0.42 | 1.02 | $3,017 |
| Capacity alternative `s2` | NQ | 2,007 | $103 | 0.53 | 0.44 | 1.10 | $81,139 |
| Capacity alternative `s2` | MNQ | 1,921 | $10 | 0.48 | 0.37 | 1.09 | $8,202 |
| Capacity alternative `s2` | ES | 2,009 | $47 | 0.44 | 0.31 | 1.08 | $33,221 |
| Capacity alternative `s2` | MES | 1,252 | $2 | 0.19 | 0.23 | 1.03 | $3,211 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 7 ($203 a day) / 6 ($13 a day) / 10 ($100 a day) / 2 ($1 a day); contracts within the model's participation limit 0 / 0 / 2 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-02 to 2026-11-13): 2,028 trades, 64% winners, $78,160. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.39 against 0.14 for the reference set-up: on NQ 0.34 over the whole history and 0.73 for 2024-26 (reference set-up: 0.23 and 0.23), on ES 0.09 and 0.42 (0.02 and 0.07). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$31,303 together and 2023 to 2026 net $160,357. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$4,211 together and 2023 to 2026 net $13,948. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,142 together and 2024 to 2026 net $3,436. **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s2` scores 0.35 on the final comparison (delivered: 0.39). (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 120 A" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Qualified, running since Jul 28 2026, 31 closed trades, 64% winners, profit factor 0.94, −$2,625 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy120aEnhIndep.md`](Strategy120aEnhIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-120a-enhanced-july-strategy120aenhoptimized); [the author's posts and files](../strategies/strategy-120.md) in the archive's catalog.

### Strategy 3 Enhanced (February)

Trades PFE slope in direction-specific Central-time windows. A permitted opposite signal reverses the position. Fixed tick brackets and native session-close handling provide the other exits.

- **Entry rule:** At primary bar close, rising PFE(Close, PFEPeriod=14, PFESmoothing=10) selects long, otherwise short, including a flat reading. If the side is permitted and differs from the held side, submit a market entry using DefaultQuantity for the next open. The compared quantity was one.
- **Exits:** UseStopLoss=true, StopLossTicks=40 and UseTakeProfit=true, TakeProfitTicks=80 from fill, eligible on the fill bar. A qualifying opposite entry reverses. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. A change of window, daily cap or pause alone does not flatten.
- **Filters and limits:** BarsRequiredToTrade=20. Live order handling uses StartBehavior=WaitUntilFlat and RealtimeErrorHandling=StopCancelClose. With UseSessionFilter=true, half-open CT windows allow 02:00–04:00 long, 04:00–08:30 short, 08:30–12:00 either, 12:00–14:00 long and 14:00–16:00 short. MaxDailyTrades=20 counts filled entry orders. Block further entries for the date when realized net P&L falls by at least 1,000 from its start-of-date baseline. Net is the sum of separately accumulated gross gains and losses, with late prior-date trades assigned to the baseline. In real time, block entries while the consecutive-win count is at least three. A nonpositive completed trade or a new date resets the count. Historically, with the target enabled, a reversal followed by an immediate same-bar stop can suppress the current PFE direction only if the session permits that direction. The bar must strictly penetrate the old target and must either reach the old stop or put the old target at or beyond the new stop in the old favorable direction. An eligible opposite submission or date change clears suppression.
- **Documented set-up:** NQ 12-26 Last and the 17-market basket, instrument hours, US Central, IsStableSession=true, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off. Basket comparisons used 88-minute bars. Single-market NQ comparisons also used 30 and 60 minutes.
- **Needs:** NinjaTrader PFE and closed-trade history.
- **Limits:** UseVolExpansionFilter=false with VolExpansionThreshold=1.3, UseThinAirFilter=false with ThinAirPriceMoveMult=1.2 and ThinAirVolumeRatio=0.8, UseTrendCompression=false with TrendCompPFEMin=0.5 and TrendCompATRMax=1, and UseStopCascade=false with CascadeBarRangeMult=2 and CascadeRetracementMin=0.5 are archived panel fields without implemented signal tests. Real-time streak and order handling were not compared.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy3EnhancedIndep.cs:42-104`, `Strategy3EnhancedIndep.cs:118-200`, `Strategy3EnhancedIndep.cs:203-241`, `Strategy3EnhancedIndep.cs:296-346`, `Strategy3EnhancedIndep.md:49-59`, `Strategy3EnhancedIndep.md:94-121`, `WORKFLOW.md:111`, `replay/RESULTS.md:131-137`, `replay/RESULTS.md:227-232`.
- **Entry rule in one line** (as the optimization study records it): A rising close-based PFE(14,10) requests a long, and a flat or falling PFE requests a short. The fixed Central session matrix determines which direction may enter or reverse.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 88-minute bars; `PFEPeriod` 14, `PFESmoothing` 10, `UseStopLoss` true, `StopLossTicks` 40, `UseTakeProfit` true, `TakeProfitTicks` 80, `MaxDailyTrades` 20, `DailyLossLimit` 1000, `UseWinStreakPause` true, `WinStreakPauseAfter` 3, `UseSessionFilter` true, `UseVolExpansionFilter` false, `VolExpansionThreshold` 1.3, `UseThinAirFilter` false, `ThinAirPriceMoveMult` 1.2, `ThinAirVolumeRatio` 0.8, `UseTrendCompression` false, `TrendCompPFEMin` 0.5, `TrendCompATRMax` 1, `UseStopCascade` false, `CascadeBarRangeMult` 2, `CascadeRetracementMin` 0.5, `ShowSessionBackground` true, `ShowVolRegimeOnBars` true, `ShowEntryArrows` true, `ShowStatusOverlay` true, `ShowColorLegend` true, `ShowBarLabels` true; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy3EnhancedIndep` ([`Strategy3EnhancedIndep.cs`](Strategy3EnhancedIndep.cs), [`Strategy3EnhancedIndep.md`](Strategy3EnhancedIndep.md)) | Independent source written here for: February 2026 Strategy 3 Enhanced, Strategy3_Enhanced_LIC. Needs no key | 2026-11-24, 22/22 recorded exports byte-identical. Eighteen exports came from the 2019-01-01 basket and its market slices. Four single-market NQ runs covered 88 minutes from 2019-01-01 and 2025-11-01, and 30 and 60 minutes from 2023-01-01, all ending 2026-11-13. Both builds matched at 5,870 NG trades on November 24. On November 26 both returned to the November 17 result of 5,868 trades and again matched byte for byte. On 7 of 12 markets tested individually the licensed single-market trades differed from its basket trades. The class follows the basket. |
| Optimized, label `s1` | `Strategy3EnhancedOptimized` ([`Strategy3EnhancedOptimized.cs`](optimized/Strategy3EnhancedOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score −0.44 against −2.20 for the reference set-up. [Section](optimized/README.md#strategy-3-enhanced-february-strategy3enhancedoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 88 | 135 | 135 |
| `StopLossTicks` | 40 | 120 | 24 |
| `TakeProfitTicks` | 80 | 160 | 32 |
| `MaxDailyTrades` | 20 | 3 | 3 |
| `DailyLossLimit` | 1000 | 500 | 250 |
| `SessionStartTime` | 20000 | 10000 | 10000 |
| `FirstShortStartTime` | 40000 | 50000 | 50000 |
| `SecondLongStartTime` | 120000 | 110000 | 110000 |
| `SessionEndTime` | 160000 | 150000 | 150000 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 10,431 | −$151 | −3.61 | −4.39 | 0.57 | $312,690 |
| Replica's recipe (reference set-up) | MNQ | 10,200 | −$22 | −5.11 | −5.76 | 0.45 | $42,862 |
| Replica's recipe (reference set-up) | ES | 6,131 | −$56 | −0.82 | −0.84 | 0.88 | $162,071 |
| Replica's recipe (reference set-up) | MES | 5,091 | −$14 | −1.70 | −1.72 | 0.76 | $19,721 |
| Optimized `s1` | NQ | 3,442 | −$14 | −0.25 | 0.66 | 0.96 | $68,477 |
| Optimized `s1` | MNQ | 5,009 | −$6 | −0.84 | −0.44 | 0.88 | $12,446 |
| Optimized `s1` | ES | 3,430 | −$41 | −1.45 | −1.07 | 0.81 | $87,603 |
| Optimized `s1` | MES | 3,367 | −$10 | −2.73 | −2.62 | 0.66 | $12,693 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day); contracts within the model's participation limit 0 / 0 / 1 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-03 to 2026-11-13): 10,533 trades, 36% winners, $144,225. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1`).** On the final comparison it scores −0.44 against −2.20 for the reference set-up: on NQ −0.28 over the whole history and 0.55 for 2024-26 (reference set-up: −3.00 and −4.05), on ES −1.07 and −0.94 (−0.89 and −0.85). **Its final score is not above zero.** The score is the average of four risk-adjusted figures (NQ and ES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$29,153 on NQ and −$84,128 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). (The section has the whole verdict.)
- **Author's forward test:** atsforwardtest.com, as saved on 2026-11-17, has no row under this strategy's name.
- **Read more:** [`Strategy3EnhancedIndep.md`](Strategy3EnhancedIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-3-enhanced-february-strategy3enhancedoptimized); [the author's posts and files](../strategies/strategy-3.md) in the archive's catalog.

### Strategy 3 Enhanced (July)

Uses PFE slope to trade in a half-hour overnight window. The position may remain open after the window ends until an eligible reversal or session close.

- **Entry rule:** At a primary bar close, rising PFE(Close, PFEPeriod=14, PFESmoothing=10) selects L. Flat or falling selects S. Inside the window, submit a market order for Quantity=1 if Direction permits the side and it differs from the held position. Historical fill is at next open.
- **Exits:** A permitted opposite entry reverses. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. Optional fill-relative brackets use UseStopLoss=false, StopLossTicks=40 and UseTakeProfit=false, TakeProfitTicks=80. FlattenAtWindowEnd=true is exposed but does not flatten.
- **Filters and limits:** BarsRequiredToTrade=20 and Direction=Both, with Long and Short alternatives. Live order handling uses StartBehavior=WaitUntilFlat and RealtimeErrorHandling=StopCancelClose. EnableTimeFilter=true, StartTime=10000 inclusive, EndTime=13000 exclusive, 01:00–01:30 CT. The gate supports overnight wrapping. A disallowed opposite signal leaves the position open.
- **Documented set-up:** NQ 12-26 Last, 5-, 30-, 60- and 88-minute bars, CME US Index Futures ETH via instrument settings, US Central, one contract, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off.
- **Needs:** NinjaTrader PFE, calculated across the primary series.
- **Limits:** The 88-minute series had no eligible close within the gate. The recorded July behavior holds beyond the window despite the flatten flag. Enabled brackets and real-time fills were not verified.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy3EnhJulyIndep.cs:36-83`, `Strategy3EnhJulyIndep.cs:87-116`, `Strategy3EnhJulyIndep.md:9-45`, `Strategy3EnhJulyIndep.md:69-80`, `WORKFLOW.md:112`, `replay/RESULTS.md:116`.
- **Entry rule in one line** (as the optimization study records it): On an eligible bar close, rising PFE(14,10) requests a long and flat or falling PFE requests a short. An opposite signal can reverse the held position.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 32-minute bars; `EnableTimeFilter` true, `StartTime` 10000, `EndTime` 13000, `FlattenAtWindowEnd` true, `Quantity` 1, `Direction` Both, `UseStopLoss` false, `StopLossTicks` 40, `UseTakeProfit` false, `TakeProfitTicks` 80, `PFEPeriod` 14, `PFESmoothing` 10; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy3EnhJulyIndep` ([`Strategy3EnhJulyIndep.cs`](Strategy3EnhJulyIndep.cs), [`Strategy3EnhJulyIndep.md`](Strategy3EnhJulyIndep.md)) | Independent source written here for: July 2026 returning Strategy 3Enh, Strategy3Enh_Enhanced_LIC. Needs no key | 2026-11-24, 6/6 recorded NQ comparisons agreed. Four exports were byte-identical. For 2023-01-01 through 2026-11-13, 30 and 60 minutes each had 997 trades. Five minutes had 3,959 and 526 trades from 2019-01-01 and 2025-11-01 to the same end date. On 88 minutes neither build traded in either window. |
| Optimized, label `s2` | `Strategy3EnhJulyOptimized` ([`Strategy3EnhJulyOptimized.cs`](optimized/Strategy3EnhJulyOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.48 against −0.48 for the reference set-up. [Section](optimized/README.md#strategy-3-enhanced-july-strategy3enhjulyoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 32 | 47 | 47 |
| `StartTime` | 10000 | 90000 | 90000 |
| `EndTime` | 13000 | 113000 | 113000 |
| `StopLossTicks` | 40 | 120 | 24 |
| `TakeProfitTicks` | 80 | 240 | 48 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 2,010 | −$57 | −0.21 | −0.22 | 0.96 | $229,220 |
| Replica's recipe (reference set-up) | MNQ | 1,920 | −$9 | −0.32 | −0.29 | 0.94 | $26,497 |
| Replica's recipe (reference set-up) | ES | 2,012 | −$84 | −0.57 | −0.41 | 0.90 | $199,273 |
| Replica's recipe (reference set-up) | MES | 1,252 | −$10 | −0.58 | −0.41 | 0.90 | $14,354 |
| Optimized `s2` | NQ | 2,721 | $88 | 0.46 | 0.55 | 1.09 | $101,003 |
| Optimized `s2` | MNQ | 2,600 | $7 | 0.37 | 0.47 | 1.07 | $10,397 |
| Optimized `s2` | ES | 2,701 | $28 | 0.26 | 0.55 | 1.05 | $55,823 |
| Optimized `s2` | MES | 1,703 | $3 | 0.28 | 0.43 | 1.05 | $4,371 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 7 ($261 a day) / 6 ($20 a day) / 7 ($86 a day) / 5 ($8 a day); contracts within the model's participation limit 0 / 0 / 2 / 1. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-03 to 2026-11-13): 2,030 trades, 49% winners, −$39,485. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.48 against −0.48 for the reference set-up: on NQ 0.56 over the whole history and 0.79 for 2024-26 (reference set-up: −0.26 and −0.41), on ES 0.13 and 0.43 (−0.70 and −0.53). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.24 on NQ and −0.23 on ES in the years that followed. (The section has the whole verdict.)
- **Author's forward test:** atsforwardtest.com, as saved on 2026-11-17, has no row under this strategy's name.
- **Read more:** [`Strategy3EnhJulyIndep.md`](Strategy3EnhJulyIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-3-enhanced-july-strategy3enhjulyoptimized); [the author's posts and files](../strategies/strategy-3.md) in the archive's catalog.

### Strategy 120a (June)

Buys once per unused calendar date when a bar closes at or after the entry time. An ATR bracket or the session close ends the trade.

- **Entry rule:** With EnableLong=true and the position flat, submit the BuyOpen market order on the first eligible bar close at or after EntryHour=8, EntryMinute=30 on the platform clock. Mark that calendar date used on submission. On ordinary hourly bars a 09:00 CT decision fills at the next open, stamped 10:00 CT. A Sunday evening close also qualifies.
- **Exits:** Before submission, set tick-rounded prices at signal Close − StopAtrMult=4.0 × ATR(AtrPeriod=14) and Close + TargetAtrMult=1.5 × ATR. While CurrentBar < AtrPeriod, use fill-relative FallbackStopTicks=640 and FallbackTargetTicks=240. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. No holding-time exit.
- **Filters and limits:** BarsRequiredToTrade=0, EntriesPerDirection=1, long only. The date limit follows the platform calendar, so two different dates can produce entries in one exchange session. A submission dropped at session end still spends its date.
- **Documented set-up:** NQ 12-26, 60-minute merged back-adjusted bars, CME US Index Futures ETH via instrument settings, US Central, one contract, Standard fills, Slippage=2, IsFillLimitOnTouch=false, commissions off. Long-window runs used 08:30 CT, corresponding to the author's 09:30 ET. The short NQ comparison retained the licensed 09:30 panel setting on the Central clock.
- **Needs:** NinjaTrader ATR on the primary bars. No indicator determines entry.
- **Limits:** The licensed panel shows MaxBarsInTrade=5, a short switch and an optional EMA regime filter. This class implements none of them. Recorded positions regularly lasted more than five bars. The June and July editions have different entry timing.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy120aIndep.cs:48-81`, `Strategy120aIndep.cs:84-108`, `Strategy120aIndep.md:28-71`, `Strategy120aIndep.md:77-94`, `Strategy120aIndep.md:102-112`, `WORKFLOW.md:109`, `replay/RESULTS.md:58-69`, `replay/RESULTS.md:227-232`.
- **Entry rule in one line** (as the optimization study records it): When flat on an unused calendar date, enter long on the first eligible close at or after 08:30 CT. An evening close on a new trading session can satisfy the same calendar-date test.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 60-minute bars; `EntryHour` 8, `EntryMinute` 30, `AtrPeriod` 14, `StopAtrMult` 4, `TargetAtrMult` 1.5, `FallbackStopTicks` 640, `FallbackTargetTicks` 240, `EnableLong` true; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy120aIndep` ([`Strategy120aIndep.cs`](Strategy120aIndep.cs), [`Strategy120aIndep.md`](Strategy120aIndep.md)) | Independent source written here for: June 2026 Strategy 120a from S120abc, Strategy120a_LIC. Needs no key | 2026-11-24, 20 recorded comparisons across 17 markets. Nineteen original audit exports were byte-identical, including 2,443 NQ trades for 2019-01-01 through 2026-11-13 and 322 for 2025-11-01 through 2026-11-13. NG matched at 2,433 on November 24. The November 26 runs returned to the earlier 2,432-trade export. |
| Optimized, label `s1b` | `Strategy120aOptimized` ([`Strategy120aOptimized.cs`](optimized/Strategy120aOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.83 against 0.44 for the reference set-up. [Section](optimized/README.md#strategy-120a-june-strategy120aoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| `AtrPeriod` | 14 | 8 | 8 |
| `StopAtrMult` | 4 | 3 | 3 |
| `TargetAtrMult` | 1.5 | 2.25 | 2.25 |
| `FallbackStopTicks` | 640 | 640 | 128 |
| `FallbackTargetTicks` | 240 | 240 | 48 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 2,417 | $75 | 0.43 | 0.61 | 1.08 | $81,802 |
| Replica's recipe (reference set-up) | MNQ | 2,310 | $6 | 0.34 | 0.49 | 1.06 | $8,187 |
| Replica's recipe (reference set-up) | ES | 2,414 | $49 | 0.50 | 0.80 | 1.09 | $54,268 |
| Replica's recipe (reference set-up) | MES | 1,502 | $3 | 0.26 | 0.65 | 1.04 | $4,080 |
| Optimized `s1b` | NQ | 2,412 | $131 | 0.68 | 1.09 | 1.12 | $100,861 |
| Optimized `s1b` | MNQ | 2,303 | $11 | 0.55 | 0.86 | 1.10 | $10,709 |
| Optimized `s1b` | ES | 2,410 | $69 | 0.65 | 1.27 | 1.12 | $50,786 |
| Optimized `s1b` | MES | 1,502 | $7 | 0.61 | 1.06 | 1.10 | $3,282 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 17 ($881 a day) / 15 ($62 a day) / 35 ($915 a day) / 19 ($55 a day); contracts within the model's participation limit 0 / 0 / 0 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-01 to 2026-11-13): 2,443 trades, 65% winners, $160,880. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.83 against 0.44 for the reference set-up: on NQ 0.63 over the whole history and 1.22 for 2024-26 (reference set-up: 0.37 and 0.57), on ES 0.35 and 1.13 (0.24 and 0.60). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.26 on NQ and 0.09 on ES in the years that followed. (The section has the whole verdict.)
- **Author's forward test:** the row "Strategy 120 A" on atsforwardtest.com, as saved on 2026-11-17: evidence stage Qualified, running since Jul 28 2026, 31 closed trades, 64% winners, profit factor 0.94, −$2,625 (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy is). The site gives no settings, and that row is not a record of the settings here ([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).
- **Read more:** [`Strategy120aIndep.md`](Strategy120aIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-120a-june-strategy120aoptimized); [the author's posts and files](../strategies/strategy-120.md) in the archive's catalog.

### Strategy 131

Trades overnight strength or weakness in force, MACD and price after an opposing change between earlier in-window closes. A stop, adverse slope, window exit or session close ends the trade.

- **Entry rule:** At the submission close, use the preceding bar. Force is EMA(Volume × change in Close, ForcePeriod=14), seeded with zero raw force. Require ADX(AdxPeriod=14)[1] ≥ AdxThreshold=30. For long, force and MACD(MacdFast=12, MacdSlow=26, MacdSignal=9) line are positive at [1] and rising versus [2], and Close[1] > Close[2]. Short mirrors all three tests. RequireOppositeDelta=true additionally requires a negative change between the last two earlier in-window closes for long, positive for short. While flat, submit FMA_Long or FMA_Short, Quantity=1, at market for the next open.
- **Exits:** InitialStopTicks=200 from fill. With FlattenAtWindowEnd=true the first inside-to-outside transition sends FMA_WinClose. Otherwise either adverse lagged force or MACD slope sends FMA_RevExitLong or FMA_RevExitShort at market. If still holding, a favorable close ≥ TrailTriggerTicks=200 arms a tightening stop TrailDistanceTicks=200 behind the best favorable high or low since fill. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** BarsRequiredToTrade=40, Direction=Both with Long and Short alternatives. EnableTimeFilter=true, StartTime=213000 inclusive, EndTime=13000 exclusive, 21:30–01:30 CT. Disabled filtering or equal endpoints admit all times. In-window close history carries across sessions and updates during warm-up and held trades. On contiguous five-minute bars the default tests permit submissions only at 21:30 or 21:35.
- **Documented set-up:** NQ 12-26 Last, instrument hours, US Central, IsStableSession=true, Tick Replay off, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off. Compared ordinary Minute 5 and Volumetric Minute 5 with BidAsk delta and 1 tick per level.
- **Needs:** NinjaTrader EMA, MACD and ADX, with volume and closes. Order Flow+ and tick history are needed for the Volumetric setup. The opposite-delta calculation itself uses prices on both bar types.
- **Limits:** All six RequireOppositeDelta=false probes differed. The class included all 32,535 licensed trades and added 506. The additional licensed suppression remains unresolved.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy131Indep.cs:40-89`, `Strategy131Indep.cs:92-150`, `Strategy131Indep.cs:153-195`, `Strategy131Indep.md:9-36`, `Strategy131Indep.md:47-51`, `Strategy131Indep.md:63-101`, `WORKFLOW.md:122`, `replay/RESULTS.md:208`.
- **Entry rule in one line** (as the optimization study records it): Enter long from flat when prior Force and MACD are positive and rising, the prior close rose, prior ADX is at least 30, and the last change between two earlier in-window closes was negative. Shorts reverse the directional comparisons and keep the ADX threshold.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 5-minute bars; `EnableTimeFilter` true, `StartTime` 213000, `EndTime` 13000, `FlattenAtWindowEnd` true, `Quantity` 1, `Direction` Both, `InitialStopTicks` 200, `TrailTriggerTicks` 200, `TrailDistanceTicks` 200, `ForcePeriod` 14, `MacdFast` 12, `MacdSlow` 26, `MacdSignal` 9, `AdxPeriod` 14, `AdxThreshold` 30, `RequireOppositeDelta` true; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy131Indep` ([`Strategy131Indep.cs`](Strategy131Indep.cs), [`Strategy131Indep.md`](Strategy131Indep.md)) | Independent source written here for: July 2026 Strategy 131 add-on, Strategy131_Enhanced_LIC. This is the round-4 replacement for the earlier research class. Needs no key | 2026-11-26 on 8.1.9.1, all four NQ exports byte-identical, ending 2026-11-13. Minute runs from 2019-01-01 and 2025-11-01 had 76 and 14 trades. Volumetric runs from 2025-11-01 and 2026-08-13 had 12 and 3. Of 22 probes, 11 exports were byte-identical, including three controls, and five were empty on both sides. |
| Optimized, label `s2` | `Strategy131Optimized` ([`Strategy131Optimized.cs`](optimized/Strategy131Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.32 against −0.88 for the reference set-up. [Section](optimized/README.md#strategy-131-strategy131optimized) |
| Capacity alternative, label `s1b` | `Strategy131Optimized` with other settings (listed in the section) | Not the class default: it earns more at the size the cost model accepts | Final score −0.21; settings and results in the [section](optimized/README.md#strategy-131-strategy131optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 5 | 16 | 16 |
| `StartTime` | 213000 | 83000 | 83000 |
| `EndTime` | 13000 | 223000 | 223000 |
| `FlattenAtWindowEnd` | on | off | off |
| `InitialStopTicks` | 200 | 250 | 50 |
| `TrailTriggerTicks` | 200 | 200 | 40 |
| `TrailDistanceTicks` | 200 | 75 | 15 |
| `ForceChangeBars` | 1 | 2 | 2 |
| `SlopeComparisonBarsAgo` | 2 | 5 | 5 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 75 | −$1 | −0.42 | −0.78 | 0.62 | $2,820 |
| Replica's recipe (reference set-up) | MNQ | 64 | −$0.1 | −0.27 | −0.45 | 0.73 | $240 |
| Replica's recipe (reference set-up) | ES | 61 | −$1 | −0.91 | −0.70 | 0.34 | $2,718 |
| Replica's recipe (reference set-up) | MES | 35 | −$0.2 | −1.29 | −1.11 | 0.19 | $245 |
| Optimized `s2` | NQ | 1,825 | $27 | 0.57 | 1.12 | 1.16 | $32,580 |
| Optimized `s2` | MNQ | 1,765 | $1 | 0.26 | 0.91 | 1.07 | $3,946 |
| Optimized `s2` | ES | 1,701 | −$6 | −0.28 | −0.10 | 0.93 | $23,461 |
| Optimized `s2` | MES | 1,081 | −$1 | −0.44 | −0.34 | 0.90 | $1,996 |
| Capacity alternative `s1b` | NQ | 2,963 | $4 | 0.11 | 0.74 | 1.03 | $27,110 |
| Capacity alternative `s1b` | MNQ | 2,853 | −$1 | −0.36 | 0.42 | 0.92 | $4,547 |
| Capacity alternative `s1b` | ES | 2,852 | −$24 | −1.27 | −0.94 | 0.74 | $48,206 |
| Capacity alternative `s1b` | MES | 1,677 | −$3 | −1.46 | −1.23 | 0.71 | $4,227 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 2 ($36 a day) / 1 ($1 a day) / 0 ($0 a day) / 0 ($0 a day); contracts within the model's participation limit 0 / 0 / 1 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-03 to 2026-10-08): 76 trades, 47% winners, −$205. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.32 against −0.88 for the reference set-up: on NQ 0.43 over the whole history and 1.32 for 2024-26 (reference set-up: −0.77 and −0.87), on ES −0.40 and −0.05 (−1.16 and −0.73). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$13,213 on ES and −$1,412 on MES, against $54,265 on NQ and $2,328 on MNQ. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$7,489 together and 2023 to 2026 net $61,754. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$1,891 together and 2023 to 2026 net $4,219. **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1b` scores −0.21 on the final comparison (delivered: 0.32). (The section has the whole verdict.)
- **Author's forward test:** atsforwardtest.com, as saved on 2026-11-17, has no row under this strategy's name.
- **Read more:** [`Strategy131Indep.md`](Strategy131Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-131-strategy131optimized); [the author's posts and files](../strategies/strategy-131.md) in the archive's catalog.

### Strategy 1 Enhanced

Trades crosses of a 14-bar linear regression line and a 14-bar volume-weighted moving average, longs only by default, when the score of the hour of day plus a volatility score allows the entry, inside a session window and under a drawdown limit. It leaves on the opposite cross or at the session close.

- **Entry rule:** At the primary bar close after BarsRequiredToTrade=20, a one-bar CrossAbove of LinReg(Close,LinRegPeriod=14) over VWMA(Close,VWMAPeriod=14) asks for a long, CrossBelow for a short (AllowLongs=true, AllowShorts=false). Market order for DefaultQuantity=1 when the gates allow it.
- **Exits:** OnOppositeCross=ExitThenEnter leaves on every opposite cross (ExitLong, ExitShort) whatever the gates say and enters the other side on the same bar when that entry is allowed; ExitOnOppositeCross only leaves, ReverseOnEligibleCross leaves only with an allowed opposite entry, Hold ignores it. UseStopLoss=false (StopLossTicks=40), UseTakeProfit=false (TakeProfitTicks=80), UseTrailingStop=false, FlattenAtSessionFilterEnd=false, FlattenOnPnlLimit=false. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** UseSessionFilter=true, SessionStartTime=83000 inclusive to SessionEndTime=150000 exclusive, platform clock. UseHMMFilter=true, HMMFilterMode=TimeAndVolatility, MinHMMScore=1: the score of the signal bar is the hour's score (HourlyScores by the hour of its closing time: +2 for 0, 3, 4, 5, 6, 9, 11, 12, 15, 19 and 23, 0 for 16, −2 otherwise) plus a volatility score (ATR(14) over its own 20-bar average: above 1.2 +1, below 0.8 −1, otherwise 0; the implemented fit, other periods and cutoffs give the same decisions in the recorded rows). UseAdaptiveDirection=true: a long needs a score of 2 (AdaptiveLongMinScore). UseDrawdownLimit=true, MaxDrawdownPercent=9 of an equity of 100,000 plus realized results, the peak reset each calendar date, noticed only while in a position; it then stops entries and the exit on the opposite cross until the next date. UseWeekFilter=false; daily profit, loss and trade limits off.
- **Documented set-up:** NQ, 35-minute bars, the panel's defaults (the author's post of 2026-01-30). US Central platform clock. The Playback comparisons used NQ 12-26 35-minute bars (2026-11-08 to 11-25) and one-minute bars (2026-10-19 to 10-22), one contract.
- **Needs:** NinjaTrader LinReg, VWMA and ATR. The hour scores are in the class as measured; the author calls them learned from historical performance.
- **Limits:** Not seen in Playback: a crossing at a volatility ratio above 1.6 or below 0.73, hour 16 more than once, the 9% limit reached. Week filter, stop, target, trail and daily limits follow the documented conventions and were not compared (off at the defaults). The author's published back-test of the build (146 trades, $61,660) is not reproduced.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `replica/Strategy1Enhanced/Strategy1EnhancedIndep.cs:52-132`, `replica/Strategy1Enhanced/Strategy1EnhancedIndep.md`, `replay/RESULTS.md (Enhanced 1's gates and 132's rule), 2026-11-30`.
- **Entry rule in one line** (as the optimization study records it): The strategy seeks directional momentum when the linear regression of closing prices crosses the volume-weighted moving average. The cross sets the direction. The reference permits longs in the Central-time entry window when the combined hour and volatility score clears the adaptive long threshold and risk limits allow entry. An opposite cross can close the position even when the next entry is blocked.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 35-minute bars; `LinRegPeriod` 14, `VWMAPeriod` 14, `AllowLongs` true, `AllowShorts` false, `OnOppositeCross` ExitThenEnter, `UseHMMFilter` true, `HMMFilterMode` TimeAndVolatility, `MinHMMScore` 1, `UseAdaptiveDirection` true, `HourlyScores` 2,-2,-2,2,2,2,2,-2,-2,2,-2,2,2,-2,-2,2,0,-2,-2,2,-2,-2,-2,2, `AtrPeriod` 14, `AtrAveragePeriod` 20, `LowVolatilityRatio` 0.8, `HighVolatilityRatio` 1.2, `LowVolatilityScore` −1, `HighVolatilityScore` 1, `AdaptiveLongMinScore` 2, `OnMissingRegimeInput` BlockEntries, `UseWeekFilter` false, `TradeWeek1` true, `TradeWeek2` true, `TradeWeek3` true, `TradeWeek4` true, `TradeWeek5` true, `UseSessionFilter` true, `SessionStartTime` 83000, `SessionEndTime` 150000, `UseEasternClock` false, `FlattenAtSessionFilterEnd` false, `UseStopLoss` false, `StopLossTicks` 40, `UseTakeProfit` false, `TakeProfitTicks` 80, `UseTrailingStop` false, `TrailActivationTicks` 30, `TrailStepTicks` 10, `TrailDistanceTicks` 0, `UseDailyProfitTarget` false, `DailyProfitTarget` 2000, `UseDailyStopLoss` false, `DailyStopLoss` 900, `UseMaxDailyTrades` false, `MaxDailyTrades` 100, `UseDrawdownLimit` true, `MaxDrawdownPercent` 9, `StartingEquity` 100000, `OnMissingStartingEquity` BlockEntries, `RiskDay` SignalClockDate, `DrawdownResetPeriod` Daily, `IncludeOpenPnlInDrawdown` false, `DrawdownCheckedInPosition` true, `DrawdownStopsCrossExit` true, `FlattenOnPnlLimit` false; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy1EnhancedIndep` ([`Strategy1EnhancedIndep.cs`](replica/Strategy1Enhanced/Strategy1EnhancedIndep.cs), [`Strategy1EnhancedIndep.md`](replica/Strategy1Enhanced/Strategy1EnhancedIndep.md)) | Independent source written here for: January 30, 2026 Strategy 1 Enhanced, Strategy1_Enhanced_LIC. Needs no key | Playback comparisons. Gates off (2026-11-27): 36 of 36 executions of the licensed build equal over 17 days after one start-up exit. Gates on (2026-11-30): the model in the class has no mismatch over 12 rows of 158 long signals and two rows of 316 on one-minute bars and gives the 19 round trips of the panel's defaults; three rows of an earlier build of the class equal the licensed ones (86 of 86, 42 of 42; 38 of 38 in time, action, quantity and price); the rewritten class makes those 19 decisions in the Analyzer in that window. On 2026-12-01 it matched the licensed build on one-minute bars in Historical-mode Playback: 62 of 62 executions at the panel defaults and 478 of 478 in the two-direction gate test. With only the 1% drawdown limit, the class made 63 executions and the licensed build made 66, including the start-up difference (replay/RESULTS.md). The licensed build makes no trades in the Analyzer; the class does: 880 trades with the gates off, the open Strategy1's trades (2025-01-01 through 2026-01-31), 91 at the defaults (NQ 35-minute, same period, $31,995 before costs). |
| Optimized, label `s1h` | `Strategy1EnhancedOptimized` ([`Strategy1EnhancedOptimized.cs`](optimized/Strategy1EnhancedOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.81 against 0.28 for the reference set-up. [Section](optimized/README.md#strategy-1-enhanced-strategy1enhancedoptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 35 | 28 | 28 |
| `UseAdaptiveDirection` | on | off | off |
| `SessionStartTime` | 83000 | 23000 | 23000 |
| `UseStopLoss` | off | on | on |
| `StopLossTicks` | 40 | 200 | 40 |
| `TakeProfitTicks` | 80 | 400 | 80 |
| `TrailActivationTicks` | 30 | 30 | 6 |
| `TrailStepTicks` | 10 | 10 | 2 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 633 | $61 | 0.67 | 0.64 | 1.31 | $31,505 |
| Replica's recipe (reference set-up) | MNQ | 584 | $5 | 0.51 | 0.30 | 1.23 | $4,588 |
| Replica's recipe (reference set-up) | ES | 687 | $6 | 0.12 | −0.08 | 1.05 | $22,792 |
| Replica's recipe (reference set-up) | MES | 430 | $1 | 0.10 | −0.05 | 1.04 | $2,950 |
| Optimized `s1h` | NQ | 1,128 | $52 | 0.63 | 1.48 | 1.18 | $27,807 |
| Optimized `s1h` | MNQ | 1,092 | $5 | 0.61 | 1.52 | 1.18 | $2,832 |
| Optimized `s1h` | ES | 1,210 | $11 | 0.26 | 0.92 | 1.07 | $19,466 |
| Optimized `s1h` | MES | 702 | $1 | 0.17 | 0.51 | 1.04 | $1,555 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 11 ($234 a day) / 14 ($30 a day) / 4 ($22 a day) / 2 ($1 a day); contracts within the model's participation limit 0 / 0 / 1 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-02 to 2026-11-04): 634 trades, 54% winners, $137,790. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1h`).** On the final comparison it scores 0.81 against 0.28 for the reference set-up: on NQ 0.52 over the whole history and 1.63 for 2024-26 (reference set-up: 0.81 and 0.82), on ES 0.15 and 0.95 (−0.07 and −0.45). **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$1,463 together and 2023 to 2026 net $11,691. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$8,372 together and 2023 to 2026 net $30,223. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$797 together and 2024 to 2026 net $1,811. (The section has the whole verdict.)
- **Author's forward test:** atsforwardtest.com, as saved on 2026-11-17, has no row under this strategy's name.
- **Read more:** [`Strategy1EnhancedIndep.md`](replica/Strategy1Enhanced/Strategy1EnhancedIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-1-enhanced-strategy1enhancedoptimized); [the author's posts and files](../strategies/strategy-1.md) in the archive's catalog.

### Strategy 112

Measures how much energy the market has (narrow bars against their average, rising ranges, rising volume) and in which direction it points (rate of change, OBV, candle bodies). When the energy is above its threshold and rising and the direction is clear, it quotes a limit away from the close; the position has a stop, a target and the session close.

- **Entry rule:** With h = High - Low, SMA including the current bar and clip to 0..1, compression = clip(1 - (h/SMA(h,CompressionLookback))/CompressionThreshold), expansion = clip((SMA(h,min(ATRLookback,M))/SMA(h,ATRAvgLookback) - 0.8)/1.2), surge = clip((Volume/SMA(Volume,min(VolumeLookback,M)) - 0.8)/1.2). M is the largest of CompressionLookback (50), ATRAvgLookback (50) and OBVSmaPeriod (100). CompressionThreshold defaults to 0.4, ATRLookback to 14 and VolumeLookback to 20. The direction components are percent ROC (ROCPeriod=20) clipped to ±1, sign(OBV - SMA(OBV,OBVSmaPeriod)) and SMA(sign(Close - Open),BarStructureLookback=5) with its full lookback. ROC is zero when ROCPeriod ≥ M. The class also uses a ratio of 1 for a zero range or volume denominator and zero ROC for a nonpositive reference close. These last two fallbacks were unobserved. For components x and weights w, raw energy is sqrt(sum((w*x)²) / sum(w²)) and raw direction is sum(w*x) within their respective groups. Initial weights are (1, 1, 1) and (0.5, 0.3, 0.2). Both EMAs (StateSmoothBars=5) advance even on blocked bars. Entry requires a flat position, a bar other than the last of its session, energy above the current cutoff (initially MagnitudeThreshold=0.3) and above the previous bar, and |direction| ≥ DirectionThreshold=0.2. The side must be enabled. Quote Contracts (default 1) on the indicated side for the next bar, PolarLong at LongLimitOffsetTicks=12 below the close or PolarShort at ShortLimitOffsetTicks=6 above it. Zero offset gives a market order. Under Standard fills the price must strictly penetrate a limit, and the fill is clamped to the bar's range.
- **Exits:** Fill-relative LongStopTicks=25, ShortStopTicks=50, ProfitTargetTicks=330 (zero: none). BreakevenAtMFETicks=0 (off): when a completed bar reaches the distance, the stop moves to the average entry from the next bar. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. Varying MaxHoldMinutes (default 240) and BreakevenMinutes (default 0) had no observed effect. The class keeps them inactive.
- **Filters and limits:** First decision at bar M + BarsRequiredToTrade (120 by default). With EnableRegimeFilter=true, RegimePeriod=500 and RegimeTrendFollow=false, from bar 519 longs require a close at or below the SMA of closes and shorts a close at or above it. CooldownBarsAfterLoss=10, MaxDailyTrades=100 filled entries per date of the decision. EnableSessionFilter=false (13 to 17, US Central in these runs). AdaptiveEnabled and ErrorCorrectionMode default to false. With adaptation on, update after each batch of AdaptiveWindow=20 trades. With error correction on, q is the average win divided by the average absolute loss over the available history up to ErrorBufferSize=30 trades, excluding flats from both averages. With losses only, or losses and flats, q is zero. Without losses, skip the q tests. Apply the first qualifying change in order. A q below 0.8 raises the cutoff 15%. A batch win rate below AdaptiveMinWinRate=0.3 raises it 10%. A q above 1.5 and a batch win rate above 40% lower it 10%. A batch win rate above 50% lowers it 5%. Keep the cutoff between half and three times its initial value. EnableRotation defaults to false. When enabled, it updates weights using the raw components from the decision that supplied each filled quote, retaining up to RotationWindow=50 closed trades. LongCancelBars and ShortCancelBars have no effect. Since 2026-12-02 the independent class blocks further entries after its first session-close exit in historical and real-time processing. In Playback it and the licensed build made the same 156 executions and both stopped at that exit (Strategy112Indep.md).
- **Documented set-up:** Select the NQ 90-second series in the Analyzer and use one contract and the panel defaults (the author's post of 2026-04-22). Compared on NQ 12-26 90-second, 2-minute and 10-minute bars, instrument hours, US Central, Standard fills, Slippage=2, commissions off.
- **Needs:** NinjaTrader SMA and OBV, price and volume.
- **Limits:** Both NQ 12-26 Analyzer runs for the published window reproduced the seven figures in the joint-best 24-trade row, including 24 trades and +$9,050. Their trades fell in four trading sessions ending January 2, 5, 6 and 7, 2026, with 6, 7, 6 and 5 trades respectively. Their last exit was the January 7 session close at 16:00 CT, with 74 sessions left. The post describes continuous NQ, the image labels NQ 06-26, and the author's fills, roll history and exact end date are unknown. The publisher's forward test recorded 811 simulated trades over 113 days running and lost $11,255 before costs. It gives no session-close executions or restart history to establish real-time behavior. Partial fills and energy exactly at the cutoff remain untested.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy112Indep.cs`, `Strategy112Indep.md`, `replay/RESULTS.md (Strategy 112's rule), 2026-11-30`.
- **Entry rule in one line** (as the optimization study records it): Strategy 112 looks for a pullback entry as market activity builds in a clear direction. Its smoothed energy combines range compression, range expansion and a volume surge. Its smoothed direction combines clipped percentage rate of change, OBV relative to its average and signed bar bodies. Energy must rise above its previous value and clear its cutoff, and the absolute direction must clear its own cutoff. A qualifying close quotes a limit on the signaled side, subject to the regime filter and cooldown. With HaltAfterSessionExit true, the optimized class follows the replica and stops entering after its first session-close exit, including in real time as observed in Playback (2026-12-02, Strategy112Indep.md). The scored reference, grid and delivered default use false to allow later entries. The publisher’s forward-test restart history is unknown.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 2-minute bars; `CompressionLookback` 50, `CompressionThreshold` 0.4, `ATRLookback` 14, `ATRAvgLookback` 50, `VolumeLookback` 20, `ROCPeriod` 20, `OBVSmaPeriod` 100, `BarStructureLookback` 5, `MagnitudeThreshold` 0.3, `DirectionThreshold` 0.2, `AdaptiveEnabled` false, `AdaptiveWindow` 20, `AdaptiveMinWinRate` 0.3, `EnableRotation` false, `RotationWindow` 50, `ErrorCorrectionMode` false, `ErrorBufferSize` 30, `StateSmoothBars` 5, `EnableLongs` true, `EnableShorts` true, `LongStopTicks` 25, `ShortStopTicks` 50, `LongLimitOffsetTicks` 12, `ShortLimitOffsetTicks` 6, `LongCancelBars` 10, `ShortCancelBars` 3, `MaxHoldMinutes` 240, `BreakevenMinutes` 0, `Contracts` 1, `MaxDailyTrades` 100, `ProfitTargetTicks` 330, `BreakevenAtMFETicks` 0, `CooldownBarsAfterLoss` 10, `EnableSessionFilter` false, `SessionStartHour` 13, `SessionEndHour` 17, `EnableRegimeFilter` true, `RegimePeriod` 500, `RegimeTrendFollow` false; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy112Indep` ([`Strategy112Indep.cs`](Strategy112Indep.cs), [`Strategy112Indep.md`](Strategy112Indep.md)) | Independent source written here for: April 2026 Strategy 112 (108v2), Analyzer display name Strategy 112 LIC (108v2). Needs no key | Exact on the archived comparisons (2026-11-30, NinjaTrader 8.1.9.1). All 171 native runs matched, with 168 byte-identical exports and 3 empty pairs, 89,814 trades in total. The two recorded runs (90-second 2026-08-13 to 11-13, 72 trades, and 2-minute 2025-11-01 to 2026-11-13, 96 trades) and 169 probes cover all 39 panel settings, each varied at least once across the probes. Offline, 278,253 of 278,253 trades matched in 425 licensed runs. |
| Optimized, label `s2` | `Strategy112Optimized` ([`Strategy112Optimized.cs`](optimized/Strategy112Optimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.53 against −1.12 for the reference set-up. [Section](optimized/README.md#strategy-112-strategy112optimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 2 | 8 | 8 |
| `MagnitudeThreshold` | 0.3 | 0.6 | 0.6 |
| `DirectionThreshold` | 0.2 | 0.3 | 0.3 |
| `LongStopTicks` | 25 | 50 | 10 |
| `ShortStopTicks` | 50 | 94 | 19 |
| `LongLimitOffsetTicks` | 12 | 12 | 2 |
| `ShortLimitOffsetTicks` | 6 | 6 | 1 |
| `ProfitTargetTicks` | 330 | 494 | 98 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 7,659 | −$164 | −2.43 | −2.32 | 0.69 | $333,761 |
| Replica's recipe (reference set-up) | MNQ | 7,111 | −$21 | −3.12 | −3.03 | 0.63 | $40,931 |
| Replica's recipe (reference set-up) | ES | 2,558 | −$44 | −0.57 | −0.05 | 0.89 | $129,833 |
| Replica's recipe (reference set-up) | MES | 1,810 | −$9 | −1.09 | −1.09 | 0.82 | $15,089 |
| Optimized `s2` | NQ | 505 | $1 | 0.02 | 0.17 | 1.01 | $13,844 |
| Optimized `s2` | MNQ | 476 | −$2 | −0.61 | −1.14 | 0.80 | $3,763 |
| Optimized `s2` | ES | 466 | $8 | 0.49 | 1.12 | 1.20 | $6,196 |
| Optimized `s2` | MES | 318 | $0.1 | 0.07 | 0.50 | 1.03 | $988 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 1 ($1 a day) / 0 ($0 a day) / 17 ($55 a day) / 1 ($0.1 a day); contracts within the model's participation limit 0 / 0 / 2 / 2. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-01 to 2019-01-07): 21 trades, 10% winners, −$785. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.53 against −1.12 for the reference set-up: on NQ 0.07 over the whole history and 0.41 for 2024-26 (reference set-up: −2.00 and −1.91), on ES 0.47 and 1.18 (−0.68 and 0.12). **It runs on 8-minute bars, where the reference set-up runs on 2-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 4 times as much clock time; one that was changed as well covers its new number of the new bars. **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$3,335 on MNQ, against $1,043 on NQ, $16,013 on ES and $160 on MES. **On NQ this candidate earned its result in the earlier years:** 2019 to 2022 net $4,185 together and 2023 to 2026 net −$3,142. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$509 together and 2024 to 2026 net $670. (The section has the whole verdict.)
- **Author's forward test:** atsforwardtest.com, as saved on 2026-11-17, has no row under this strategy's name.
- **Read more:** [`Strategy112Indep.md`](Strategy112Indep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-112-strategy112optimized); [the author's posts and files](../strategies/strategy-112.md) in the archive's catalog.

### Strategy 120b (June)

Takes the opening trade only when the slope of daily double stochastics confirms its direction. The independent class manages an ATR bracket, a five-bar holding limit and a session-close exit.

- **Entry rule:** On a flat primary bar close at or after EntryHour=8, EntryMinute=30 platform time, choose long if EnableLong=true, otherwise short if EnableShort=false has been switched on. With EnableDStochFilter=true, compare K on the two most recent completed provider daily bars before the current trading day, using DStochPeriod=10. Require rising K for long or falling K for short. A failed or tied test spends the date without an order. A pass submits BuyOpen or SellOpen at market on the primary series for the platform's DefaultQuantity.
- **Exits:** Set the stop StopAtrMult=4.0 × ATR(AtrPeriod=14) adversely and the target TargetAtrMult=1.5 × ATR favorably from the primary signal close, rounded to ticks. An entry before bar index AtrPeriod would use a fill-relative 640/240-tick bracket. The default filter warm-up keeps the documented runs on the ATR-bracket path. MaxBarsInTrade=5 sends TimeExit at the close of the fifth primary bar after the fill bar, for the following open. Zero disables it. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** One decision per platform calendar date. BarsRequiredToTrade=0. With the filter on, wait DStochPeriod + 2 completed primary trading sessions, reserve the calendar date on which warm-up finishes, and require two earlier daily observations. Turning the filter off bypasses this warm-up. Both direction switches off block entry. Both on give long precedence.
- **Documented set-up:** NQ 12-26, 60-minute primary and provider Day(1) secondary, CME equity-index ETH instrument hours, US Central, 08:30 entry threshold, IsStableSession=true, Tick Replay off, Standard fills, Slippage=2, IsFillLimitOnTouch=false, commissions off.
- **Needs:** Strategy120DailyBase in Strategy120bIndep.cs, local author-supplied DoubleStochasticsinput, NinjaTrader ATR and SessionIterator. Daily price input uses daily high, low and close.
- **Limits:** The licensed build errors at the first close where a filled position is still open. Its stop bar establishes timing only, not side. Across b and c, 47 of 188 windows had completed trades and 141 compared only the stop bar. Subsequent trades and TimeExit have no licensed counterpart. The warm-up and tie convention are not uniquely determined. The licensed panel's disabled EMA regime filter is omitted.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy120bIndep.cs:12-33`, `Strategy120bIndep.cs:53-100`, `Strategy120bIndep.cs:104-171`, `Strategy120bIndep.cs:173-208`, `Strategy120bcIndep.md:3-23`, `Strategy120bcIndep.md:45-63`, `WORKFLOW.md:123`, `replay/RESULTS.md:209`.
- **Entry rule in one line** (as the optimization study records it): When flat on an unused calendar date, look for the first eligible 60-minute close at or after 08:30 CT and buy if the K line of DoubleStochastics on the two last completed daily bars rises; skip the day when it falls.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 60-minute bars; `EntryHour` 8, `EntryMinute` 30, `AtrPeriod` 14, `StopAtrMult` 4, `TargetAtrMult` 1.5, `FallbackStopTicks` 640, `FallbackTargetTicks` 240, `EnableLong` true, `EnableShort` false, `MaxBarsInTrade` 5, `EnableDStochFilter` true, `DStochPeriod` 10; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy120bIndep` ([`Strategy120bIndep.cs`](Strategy120bIndep.cs), [`Strategy120bcIndep.md`](Strategy120bcIndep.md)) | Independent source written here for: June 2026 Strategy 120b from S120abc, Strategy120b_LIC. Needs no key | Partial. On NT8.1.9.1 on 2026-11-25/26, all 94 NQ windows matched the licensed trades completed before its error, 25 rows in total. The next independent fill was stamped on the licensed stop bar in every window. Each window ran 45 days from the first of a month, January 2019 through October 2026. |
| Optimized, label `s1h` | `Strategy120bOptimized` ([`Strategy120bOptimized.cs`](optimized/Strategy120bOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.43 against −0.32 for the reference set-up. **The section's verdict calls the evidence weak.** [Section](optimized/README.md#strategy-120b-june-strategy120boptimized) |
| Alternative, label `s1b` | `Strategy120bOptimized` with other settings (listed in the section) | Not the class default: it scores higher but holds trades longer than ten hours, which the reference set-up does not | Final score 0.60; settings and results in the [section](optimized/README.md#strategy-120b-june-strategy120boptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 60 | 80 | 80 |
| `EntryHour` | 8 | 9 | 9 |
| `AtrPeriod` | 14 | 8 | 8 |
| `StopAtrMult` | 4 | 6 | 6 |
| `TargetAtrMult` | 1.5 | 2.25 | 2.25 |
| `FallbackStopTicks` | 640 | 640 | 128 |
| `FallbackTargetTicks` | 240 | 240 | 48 |
| `DStochPeriod` | 10 | 6 | 6 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 1,247 | −$31 | −0.28 | −0.20 | 0.93 | $109,151 |
| Replica's recipe (reference set-up) | MNQ | 1,198 | −$4 | −0.31 | −0.13 | 0.93 | $11,322 |
| Replica's recipe (reference set-up) | ES | 1,303 | −$20 | −0.32 | −0.54 | 0.93 | $92,239 |
| Replica's recipe (reference set-up) | MES | 795 | −$5 | −0.74 | −0.69 | 0.84 | $7,866 |
| Optimized `s1h` | NQ | 1,251 | $2 | 0.02 | 0.51 | 1.01 | $87,071 |
| Optimized `s1h` | MNQ | 1,203 | $0.01 | 0.00 | 0.45 | 1.00 | $8,803 |
| Optimized `s1h` | ES | 1,300 | $11 | 0.17 | 0.65 | 1.04 | $37,639 |
| Optimized `s1h` | MES | 789 | $1 | 0.20 | 0.50 | 1.05 | $2,806 |
| Alternative `s1b` | NQ | 1,245 | $43 | 0.35 | 0.99 | 1.09 | $69,168 |
| Alternative `s1b` | MNQ | 1,196 | $5 | 0.38 | 1.04 | 1.10 | $7,147 |
| Alternative `s1b` | ES | 1,290 | $19 | 0.28 | 0.89 | 1.07 | $32,655 |
| Alternative `s1b` | MES | 785 | $3 | 0.42 | 0.79 | 1.10 | $2,675 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 1 ($2 a day) / 1 ($0.01 a day) / 5 ($25 a day) / 4 ($3 a day); contracts within the model's participation limit 0 / 0 / 0 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-18 to 2026-11-13): 1,251 trades, 61% winners, −$58,580. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1h`).** On the final comparison it scores 0.43 against −0.32 for the reference set-up: on NQ 0.21 over the whole history and 0.69 for 2024-26 (reference set-up: −0.29 and −0.21), on ES 0.25 and 0.56 (−0.25 and −0.55). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$75,524 together and 2023 to 2026 net $80,490. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$7,178 together and 2023 to 2026 net $7,202. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$26,077 together and 2023 to 2026 net $48,177. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$963 together and 2024 to 2026 net $2,679. **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.52. **A candidate that scores higher is not the default, because it carries trades overnight and the reference set-up does not:** `s1b` scores 0.60, and 15% of its NQ trades and 15% of its ES trades are held more than ten hours (reference set-up: none and none), 383 of those 385 trades into the next calendar day. (The section has the whole verdict.)
- **Author's forward test:** atsforwardtest.com, as saved on 2026-11-17, has no row under this strategy's name.
- **Read more:** [`Strategy120bcIndep.md`](Strategy120bcIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-120b-june-strategy120boptimized); [the author's posts and files](../strategies/strategy-120.md) in the archive's catalog.

### Strategy 120c (June)

Uses daily double stochastics to choose whether to take or reverse the planned opening trade. An ATR bracket, holding-time exit or session close can end the independent trade.

- **Entry rule:** On a flat primary close at or after EntryHour=8, EntryMinute=30 platform time, the base side is long with EnableLong=true and EnableShort=false. With EnableDStochFlip=true, compare K from DStochPeriod=10 on two completed provider daily bars earlier than the primary trading day. Rising K confirms a planned long, falling K confirms a planned short. Failure, including equality, flips the side. Submit BuyOpen or SellOpen at market on the primary series for the platform's DefaultQuantity. A flipped short is possible with EnableShort=false.
- **Exits:** Set tick-rounded prices from the signal close, StopAtrMult=4.0 × ATR(AtrPeriod=14) against the trade and TargetAtrMult=1.5 × ATR in its favor. An entry before bar index AtrPeriod would use a fill-relative 640/240-tick bracket. The default flip warm-up keeps the documented runs on the ATR-bracket path. MaxBarsInTrade=5 sends TimeExit on the fifth primary close after the fill bar for the next open, disabled at zero. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** One decision per platform calendar date, BarsRequiredToTrade=0. With the flip enabled, wait DStochPeriod + 2 completed primary sessions, reserve the warm-up completion date, and require two earlier daily bars. Disabling the flip bypasses daily warm-up and uses the base side. Both direction switches off block orders. Both on give long precedence.
- **Documented set-up:** NQ 12-26, 60-minute primary and provider Day(1) secondary, CME equity-index ETH instrument hours, US Central, 08:30 threshold, IsStableSession=true, Tick Replay off, Standard fills, Slippage=2, IsFillLimitOnTouch=false, commissions off.
- **Needs:** Strategy120DailyBase in Strategy120bIndep.cs, local author-supplied DoubleStochasticsinput on daily prices, NinjaTrader ATR and SessionIterator.
- **Limits:** The licensed build errors at the first bar close with a position still open. The stop bar establishes timing only. There is no licensed check of the resulting side on that bar, five-bar exits or later trades. Daily-bar construction, tied K and warm-up have observationally equivalent alternatives. The disabled licensed EMA regime filter is omitted.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy120cIndep.cs:7-28`, `Strategy120bIndep.cs:53-100`, `Strategy120bIndep.cs:104-171`, `Strategy120bIndep.cs:173-208`, `Strategy120bcIndep.md:3-23`, `Strategy120bcIndep.md:45-63`, `WORKFLOW.md:123`, `replay/RESULTS.md:209`.
- **Entry rule in one line** (as the optimization study records it): When flat on an unused calendar date, look for the first eligible 60-minute close at or after 08:30 CT and buy if the K line of DoubleStochastics on the two last completed daily bars rises; sell short instead when it falls.
- **The documented recipe** (the *reference set-up* every optimized version is measured against): 60-minute bars; `EntryHour` 8, `EntryMinute` 30, `AtrPeriod` 14, `StopAtrMult` 4, `TargetAtrMult` 1.5, `FallbackStopTicks` 640, `FallbackTargetTicks` 240, `EnableLong` true, `EnableShort` false, `MaxBarsInTrade` 5, `EnableDStochFlip` true, `DStochPeriod` 10; every other setting at the replica's default.

**Versions**

| Version | Class and file | What it is | State |
|---|---|---|---|
| Replica | `Strategy120cIndep` ([`Strategy120cIndep.cs`](Strategy120cIndep.cs), [`Strategy120bcIndep.md`](Strategy120bcIndep.md)) | Independent source written here for: June 2026 Strategy 120c from S120abc, Strategy120c_LIC. Needs no key | Partial. On NT8.1.9.1 on 2026-11-25/26, all 94 NQ windows matched 42 completed licensed rows in aggregate and the next fill's bar. Windows ran 45 days from each month start, January 2019 through October 2026. July 2019 matched on repeat. The first licensed run recorded neither a trade nor an error. |
| Optimized, label `s1` | `Strategy120cOptimized` ([`Strategy120cOptimized.cs`](optimized/Strategy120cOptimized.cs)) | The replica's source under a new name, with default settings chosen by the study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: final score 0.21 against −0.43 for the reference set-up. [Section](optimized/README.md#strategy-120c-june-strategy120coptimized) |

**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 60 | 100 | 100 |
| `EntryHour` | 8 | 9 | 9 |
| `StopAtrMult` | 4 | 6 | 6 |
| `TargetAtrMult` | 1.5 | 2.25 | 2.25 |
| `FallbackStopTicks` | 640 | 640 | 128 |
| `FallbackTargetTicks` | 240 | 240 | 48 |
| `MaxBarsInTrade` | 5 | 3 | 3 |
| `DStochPeriod` | 10 | 6 | 6 |

**Figures** (back-tests, one contract, after modeled costs, to 2026-11-13, fills on one-minute bars)

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Replica's recipe (reference set-up) | NQ | 2,419 | −$69 | −0.45 | 0.03 | 0.93 | $209,766 |
| Replica's recipe (reference set-up) | MNQ | 2,312 | −$7 | −0.45 | 0.08 | 0.93 | $22,966 |
| Replica's recipe (reference set-up) | ES | 2,421 | −$65 | −0.74 | −0.73 | 0.88 | $201,464 |
| Replica's recipe (reference set-up) | MES | 1,508 | −$9 | −0.90 | −0.85 | 0.86 | $14,142 |
| Optimized `s1` | NQ | 2,420 | −$56 | −0.32 | 0.77 | 0.94 | $253,928 |
| Optimized `s1` | MNQ | 2,316 | −$6 | −0.32 | 0.76 | 0.95 | $26,568 |
| Optimized `s1` | ES | 2,422 | −$16 | −0.17 | 0.73 | 0.97 | $129,691 |
| Optimized `s1` | MES | 1,508 | $0.1 | 0.01 | 0.61 | 1.00 | $9,307 |

- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched 0 ($0 a day) / 0 ($0 a day) / 0 ($0 a day) / 1 ($0.1 a day); contracts within the model's participation limit 0 / 0 / 0 / 0. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for.
- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, 2019-01-18 to 2026-11-13): 2,430 trades, 59% winners, −$131,015. The class of `optimized/` at the reference set-up makes the same trade list (compared file against file).
- **Verdict of the study:** **Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.21 against −0.43 for the reference set-up: on NQ −0.49 over the whole history and 0.85 for 2024-26 (reference set-up: −0.51 and −0.06), on ES −0.25 and 0.71 (−0.53 and −0.62). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$113,024 on NQ, −$11,074 on MNQ and −$33,241 on ES, against $133 on MES. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$4,805 together and 2024 to 2026 net $4,938. (The section has the whole verdict.)
- **Author's forward test:** atsforwardtest.com, as saved on 2026-11-17, has no row under this strategy's name.
- **Read more:** [`Strategy120bcIndep.md`](Strategy120bcIndep.md) (the replica and how it was verified); [the optimized section](optimized/README.md#strategy-120c-june-strategy120coptimized); [the author's posts and files](../strategies/strategy-120.md) in the archive's catalog.

## Replicas optimized outside the Strategy Analyzer

NinjaTrader's Analyzer cannot search these four (Order Flow bars over a year of ticks; quote sizes). Their evidence is short; they are in no book and not in the capacity study.

### 121 A, B and C

**`Strategy121AIndep`**

Buys overnight exhaustion on 1,000-tick Volumetric bars when full-bar delta and delta since the bar's low are both positive at the close but the bar closes near its low. A bracket, the window end, a holding limit or the session close ends the trade.

- **Entry rule:** While flat at a primary bar close, require High > Low, (Close − Low)/(High − Low) ≤ CloseLocMax=0.34, BarDelta > 0 and DeltaSl > 0. DeltaSl is delta since the bar's low. Submit an ExhFade market buy, Quantity=1, for the next open.
- **Exits:** Fill-relative StopTicks=30 below and TargetTicks=160 above can execute on the entry bar. FlattenAtWindowEnd=true submits WinExit on the first held close outside the window. Otherwise MaxBarsInTrade=20 submits TimeStop on the twentieth held close, counting the fill bar as one. Both market exits fill at the next historical open. IsExitOnSessionCloseStrategy=true.
- **Filters and limits:** Direction=Long is the only direction. BarsRequiredToTrade=2. EnableTimeFilter=true, StartTime=14500 inclusive, EndTime=53000 exclusive, 01:45–05:30 CT. With session-close handling on, skip new entries on the session's final bar. A position still held at the callback goes through normal exit management. An intrabar bracket exit can free that close for a new signal.
- **Documented set-up:** NQ 12-26 merged back-adjusted, Order Flow Volumetric Tick 1000, BidAsk delta, 1 tick per level, instrument hours, US Central, Tick Replay off. Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off. Available tick history begins around 15:00 CT on 2025-11-21.
- **Needs:** Shared local Strategy121IndepBase. Reads native Volumetric bar fields directly. Requires NinjaTrader Order Flow+ and tick history.
- **Limits:** Historical settings with Tick Replay off only. The cause of the four changed dates was not isolated. The samples did not distinguish market-exit priority when both exits are due or all target gap-fill conventions.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy121AIndep.cs:6-16`, `Strategy121IndepBase.cs:23-59`, `Strategy121IndepBase.cs:63-105`, `Strategy121Indep.md:9-29`, `Strategy121Indep.md:70-77`, `WORKFLOW.md:121`, `replay/RESULTS.md:227-230`.

**`Strategy121BIndep`**

Buys near the low of a five-minute Volumetric bar when full-bar delta and delta since the low are positive. Its entry window runs across midnight. A bracket, timed exit or session close ends the position.

- **Entry rule:** At a primary close while flat, require positive high–low range, (Close − Low)/(High − Low) ≤ CloseLocMax=0.34, BarDelta > 0 and DeltaSl > 0. Submit ExhFade, a market buy of Quantity=1, for the next open.
- **Exits:** StopTicks=30 below the entry fill and TargetTicks=160 above it, eligible on the fill bar. FlattenAtWindowEnd=true sends WinExit on the first held close outside the window, ahead of TimeStop if both are due. MaxBarsInTrade=20 counts the entry fill bar as held close one. Market exits fill next open. IsExitOnSessionCloseStrategy=true.
- **Filters and limits:** Direction=Long only, BarsRequiredToTrade=2. EnableTimeFilter=true, StartTime=220000 inclusive, EndTime=14500 exclusive, 22:00–01:45 CT. With session-close handling on, skip new entries on the session's final bar. A position still held at the callback goes through normal exit management. A bracket fill before the close can make that bar eligible again.
- **Documented set-up:** NQ 12-26 merged back-adjusted, Order Flow Volumetric Minute 5, BidAsk delta, 1 tick per level, instrument hours, US Central, Tick Replay off, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off. Tick history begins around 15:00 CT on 2025-11-21.
- **Needs:** Shared local Strategy121IndepBase and native Volumetric bar fields. Requires NinjaTrader Order Flow+ and tick history.
- **Limits:** Recorded settings with Tick Replay off only. Same-close exit priority and target gap improvement were not uniquely determined by these trades.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy121BIndep.cs:6-16`, `Strategy121IndepBase.cs:23-59`, `Strategy121IndepBase.cs:63-105`, `Strategy121Indep.md:9-29`, `Strategy121Indep.md:70-79`, `WORKFLOW.md:121`, `replay/RESULTS.md:227-230`.

**`Strategy121CIndep`**

Buys morning exhaustion on five-minute Volumetric bars with positive delta and a close in the lower part of the range. The trade ends through a bracket, a window or holding-time exit, or the session close.

- **Entry rule:** At a primary close while flat, require High > Low, (Close − Low)/(High − Low) ≤ CloseLocMax=0.34, BarDelta > 0 and DeltaSl > 0. Submit the ExhFade market buy for Quantity=1 at the qualifying close. It fills at the next historical open.
- **Exits:** StopTicks=30 and TargetTicks=160 are measured from the fill and can execute on the fill bar. FlattenAtWindowEnd=true sends WinExit on the first held close outside the window. Otherwise MaxBarsInTrade=20 sends TimeStop on the twentieth held close, including the fill bar. Market exits fill next open. IsExitOnSessionCloseStrategy=true.
- **Filters and limits:** Direction=Long only, BarsRequiredToTrade=2. EnableTimeFilter=true, StartTime=94500 inclusive, EndTime=121500 exclusive, 09:45–12:15 CT. With session-close handling on, skip new entries on the session's final bar. A position still held at the callback goes through normal exit management. A position flattened intrabar may qualify again at that close.
- **Documented set-up:** NQ 12-26 merged back-adjusted, Order Flow Volumetric Minute 5, BidAsk delta, 1 tick per level, instrument hours, US Central, Tick Replay off, Standard fills, Slippage=0, IsFillLimitOnTouch=false, commissions off. Tick history begins around 15:00 CT on 2025-11-21.
- **Needs:** Shared local Strategy121IndepBase and native Volumetric bar fields. Requires NinjaTrader Order Flow+ and tick history.
- **Limits:** For 2026-10-13 through 2026-11-13 the licensed build had 28 entries with Tick Replay on versus 31 off, and all 28 corresponding exits changed. There was no independent Tick Replay comparison. Same-close market-exit priority and target gap handling were not uniquely determined.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy121CIndep.cs:6-16`, `Strategy121IndepBase.cs:23-59`, `Strategy121IndepBase.cs:63-105`, `Strategy121Indep.md:9-29`, `Strategy121Indep.md:70-81`, `WORKFLOW.md:121`, `replay/RESULTS.md:194`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Replica | `Strategy121AIndep` ([`Strategy121AIndep.cs`](Strategy121AIndep.cs), [`Strategy121IndepBase.cs`](Strategy121IndepBase.cs), [`Strategy121Indep.md`](Strategy121Indep.md)) | 2026-11-25, 2/2 byte-identical NQ exports. The windows from 2025-11-01 and 2026-08-13 through 2026-11-13 had 473 and 144 trades. Both builds still agreed on 8.1.9.1, although both long-window exports changed on four December 2025 dates. |
| Replica | `Strategy121BIndep` ([`Strategy121BIndep.cs`](Strategy121BIndep.cs), [`Strategy121IndepBase.cs`](Strategy121IndepBase.cs), [`Strategy121Indep.md`](Strategy121Indep.md)) | 2026-11-25, 2/2 byte-identical NQ exports. The windows from 2025-11-01 and 2026-08-13 through 2026-11-13 had 674 and 210 trades. The exports also held on 8.1.9.1. |
| Replica | `Strategy121CIndep` ([`Strategy121CIndep.cs`](Strategy121CIndep.cs), [`Strategy121IndepBase.cs`](Strategy121IndepBase.cs), [`Strategy121Indep.md`](Strategy121Indep.md)) | 2026-11-25, 2/2 byte-identical NQ exports. The windows from 2025-11-01 and 2026-08-13 through 2026-11-13 had 430 and 118 trades. Across A, B and C the six exports covered 2,049 trades. |
| Optimized | `Strategy121AOptimized` ([`optimized/tick-and-replay/Strategy121AOptimized.cs`](optimized/tick-and-replay/Strategy121AOptimized.cs)) | weak evidence; searched outside the Strategy Analyzer |
| Optimized | `Strategy121BOptimized` ([`optimized/tick-and-replay/Strategy121BOptimized.cs`](optimized/tick-and-replay/Strategy121BOptimized.cs)) | weak evidence; searched outside the Strategy Analyzer |
| Optimized | `Strategy121COptimized` ([`optimized/tick-and-replay/Strategy121COptimized.cs`](optimized/tick-and-replay/Strategy121COptimized.cs)) | weak evidence; searched outside the Strategy Analyzer |

Searched on twelve months of ticks with a simulator of the Order Flow bars, by a rule written before the search. **No set of any of the three makes money in both halves of the year on both minis**; every set scores below zero in its weaker half. The optimized B gains on NQ in both halves and loses on ES in both; A and C lose less than the replicas' settings, and that is all. Scores, figures on four markets and the tests: [`optimized/README.md`](optimized/README.md#studied-outside-the-strategy-analyzer-121a-121b-121c-and-132).

**Figures** (the table of [`optimized/README.md`](optimized/README.md#studied-outside-the-strategy-analyzer-121a-121b-121c-and-132), copied: one contract, after modeled costs; the replica's settings against the delivered ones):

| | Replica's settings | Delivered settings |
|---|---|---|
| **A** (overnight, 1,000-tick Order Flow bars, 01:45 to 05:30 Central) | 1,000 prints, 01:45 to 05:30, close in the lowest 34% of the bar, stop/target 30/160 ticks (ES 6/32), at most 20 bars | 1,500 prints, 01:45 to 05:30, close in the lowest 20% of the bar, stop/target 60/160 ticks (ES 12/32), at most 20 bars |
| score (first / second half) | −5.46 (−6.09 / −5.04) | −1.12 (−0.29 / −2.10) |
| NQ | −$10,240 net, −$41 a day, Sharpe −1.50, 483 trades, largest drawdown $13,685 | −$2,625 net, −$10 a day, Sharpe −0.45, 182 trades, largest drawdown $4,730 |
| ES | −$40,240 net, −$166 a day, Sharpe −9.42, 888 trades, largest drawdown $40,240 | −$7,765 net, −$32 a day, Sharpe −1.79, 328 trades, largest drawdown $11,538 |
| MNQ (own ticks, the mini's settings, after the choice) | −$6,259 net, −$25 a day, Sharpe −4.39, 1,626 trades, largest drawdown $6,467 | −$1,873 net, −$7 a day, Sharpe −1.56, 575 trades, largest drawdown $2,358 |
| MES (own ticks, the mini's settings, after the choice) | −$2,277 net, −$9 a day, Sharpe −5.83, 541 trades, largest drawdown $2,330 | −$1,061 net, −$4 a day, Sharpe −3.53, 172 trades, largest drawdown $1,119 |
| costs doubled | n/a | score −3.39 |
| bar sizes around the choice with a positive score | | 0 of 7 |
| chosen on the first half alone, read in the second | | score −3.05 |
| **B** (across midnight, 5-minute Order Flow bars, 22:00 to 01:45 Central) | 5 minutes, 22:00 to 01:45, close in the lowest 34% of the bar, stop/target 30/160 ticks (ES 6/32), at most 20 bars | 15 minutes, 22:00 to 01:45, close in the lowest 20% of the bar, stop/target 60/240 ticks (ES 12/48), at most 20 bars |
| score (first / second half) | −4.25 (−4.43 / −4.17) | −0.13 (−0.07 / −0.23) |
| NQ | −$14,380 net, −$57 a day, Sharpe −1.64, 683 trades, largest drawdown $17,005 | $4,390 net, $17 a day, Sharpe 0.66, 124 trades, largest drawdown $6,515 |
| ES | −$27,708 net, −$114 a day, Sharpe −6.86, 749 trades, largest drawdown $27,710 | −$2,938 net, −$12 a day, Sharpe −0.92, 145 trades, largest drawdown $5,230 |
| MNQ (own ticks, the mini's settings, after the choice) | −$1,440 net, −$6 a day, Sharpe −1.92, 574 trades, largest drawdown $1,621 | $307 net, $1 a day, Sharpe 0.54, 89 trades, largest drawdown $326 |
| MES (own ticks, the mini's settings, after the choice) | −$3,643 net, −$15 a day, Sharpe −9.38, 663 trades, largest drawdown $3,643 | −$727 net, −$3 a day, Sharpe −3.07, 111 trades, largest drawdown $727 |
| costs doubled | n/a | score −1.71 |
| bar sizes around the choice with a positive score | | 1 of 7 |
| chosen on the first half alone, read in the second | | score −1.12 |
| **C** (daytime, 5-minute Order Flow bars, 08:45 to 12:15 Central) | 5 minutes, 09:45 to 12:15, close in the lowest 34% of the bar, stop/target 30/160 ticks (ES 6/32), at most 20 bars | 15 minutes, 08:45 to 12:15, close in the lowest 20% of the bar, stop/target 60/160 ticks (ES 12/32), at most 20 bars, bar delta above 30 |
| score (first / second half) | −4.32 (−2.73 / −6.18) | −1.01 (−1.25 / −0.75) |
| NQ | −$15,775 net, −$63 a day, Sharpe −2.48, 429 trades, largest drawdown $17,785 | −$1,705 net, −$7 a day, Sharpe −0.35, 98 trades, largest drawdown $5,260 |
| ES | −$20,728 net, −$85 a day, Sharpe −6.15, 493 trades, largest drawdown $20,728 | −$4,268 net, −$18 a day, Sharpe −1.68, 121 trades, largest drawdown $4,460 |
| MNQ (own ticks, the mini's settings, after the choice) | −$1,453 net, −$6 a day, Sharpe −2.82, 289 trades, largest drawdown $1,481 | $367 net, $1 a day, Sharpe 1.09, 34 trades, largest drawdown $226 |
| MES (own ticks, the mini's settings, after the choice) | −$2,064 net, −$8 a day, Sharpe −8.06, 342 trades, largest drawdown $2,064 | −$404 net, −$2 a day, Sharpe −2.35, 57 trades, largest drawdown $404 |
| costs doubled | n/a | score −2.43 |
| bar sizes around the choice with a positive score | | 0 of 7 |
| chosen on the first half alone, read in the second | | score −3.28 |

### 132

At each bar close it compares the contracts shown at the best ask with those shown at the best bid: more at the ask, it goes long; more at the bid, it goes short; equal sizes, nothing. Always in the market on the last instruction inside its time window.

- **Entry rule:** At the primary bar close after BarsRequiredToTrade=20, in real time: GetCurrentAskVolume() greater than GetCurrentBidVolume() enters long or reverses to long, the opposite enters short or reverses to short, Quantity=1. Nothing of the bar itself is used.
- **Exits:** The opposite instruction reverses. With EnableTimeFilter and FlattenAtWindowEnd on, the first close outside the window leaves at market. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. No stop or target.
- **Filters and limits:** EnableTimeFilter=true, StartTime=94500 inclusive, EndTime=114500 exclusive, platform clock (US Central). Direction=Both with Long and Short alternatives; a one-sided setting ignores the other side's instruction and does not leave on it.
- **Documented set-up:** NQ, Order Flow Volumetric Minute 5, 09:45 to 11:45 US Central, one contract, both directions.
- **Needs:** Quote sizes in real time or in Market Replay. Any bar type; no indicator.
- **Limits:** No back-test is possible: NinjaTrader's historical data has no quote sizes. A rule that asks for a size ratio of at least 1.2 fits the records as well, and the replay delivered no depth. At 77% of the closes with unequal sizes the difference is one contract at one instant; how far two connections agree live has not been measured. Three replay days show no edge, and the author's forward test of it (113 days, 472 trades) lost $45,000 before costs.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `replica/Strategy132/Strategy132Indep.cs`, `replica/Strategy132/Strategy132Indep.md`, `replay/RESULTS.md (Enhanced 1's gates and 132's rule), 2026-11-30`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Replica | `Strategy132Indep` ([`Strategy132Indep.cs`](replica/Strategy132/Strategy132Indep.cs), [`Strategy132Indep.md`](replica/Strategy132/Strategy132Indep.md)) | Execution parity in Market Replay (2026-11-22 23:00 to 11-25 22:59 CT, NQ 12-26): 2,505 of 2,505 executions equal the licensed build's in order, time, order name, action, price and quantity in seven set-ups (time filter on with and without the flatten, off, long only, short only, one-minute volumetric bars, plain five-minute bars). The rule predicts all 1,041 entries of the licensed build's two unrestricted rows (4,140 one-minute and 828 five-minute closes), none extra. In the Analyzer neither makes a trade. |
| Optimized | `Strategy132Optimized` ([`optimized/tick-and-replay/Strategy132Optimized.cs`](optimized/tick-and-replay/Strategy132Optimized.cs)) | weak evidence; searched outside the Strategy Analyzer |

Searched on 60 Market Replay days (2026-09-03 to 2026-11-30; quote sizes have no history), 2,880 sets, by a rule written before the search. **Weak evidence**: three months, both micros lose at the same settings, the choice made on the first half alone scores 0.79 in the rest. Figures and tests: [`optimized/README.md`](optimized/README.md#studied-outside-the-strategy-analyzer-121a-121b-121c-and-132).

**Figures** (the table of [`optimized/README.md`](optimized/README.md#studied-outside-the-strategy-analyzer-121a-121b-121c-and-132), copied: one contract, after modeled costs; the replica's settings against the delivered ones):

| | Replica's settings | Delivered settings |
|---|---|---|
| settings | 5-minute bars, 09:45 to 11:45, both directions, difference 1 | 2-minute bars, 10:45 to 12:45, long only, difference 5 |
| score (first / second half) | −1.78 (−2.73 / −1.64) | 1.55 (0.71 / 2.19) |
| NQ | $29,435 net, $491 a session, Sharpe 2.26, 517 trades | $2,770 net, $46 a session, Sharpe 0.35, 32 trades; best five sessions $19,830 |
| ES | −$42,690 net, −$712 a session, Sharpe −5.82, 733 trades | $14,950 net, $249 a session, Sharpe 2.75, 60 trades; best five sessions $16,675 |
| MNQ (own replay, not part of the choice) | −$7,173 net, −$120 a session, Sharpe −6.00, 623 trades | −$1,018 net, −$17 a session, Sharpe −1.49, 53 trades |
| MES (own replay, 12 sessions only) | −$452 net, −$38 a session, Sharpe −6.49, 143 trades | −$126 net, −$11 a session, Sharpe −5.21, 11 trades |
| costs doubled (NQ / ES) | | $1,940 / $12,394 |
| sizes and quotes as Playback hands them over (NQ / ES) | | $930 (18 trades) / $9,125 (60) |
| fills 0.05, 0.25, 1 and 5 s after the trade (NQ / ES) | | $2,875 / $14,900, $2,605 / $14,925, $2,520 / $14,825, $2,420 / $14,738 |
| score by bar length | | 1 min 1.10, 2 min 1.55, 3 min 1.62, 4 min 1.35, 5 min 1.09 |
| chosen on the first 31 sessions alone | | 15-minute bars, 09:45 to 11:45, long only, difference 2: score 0.79 in the rest |

## Strategies written from published rules

These six NinjaTrader 8 classes implement rules the author published in December. No licensed build is available here for comparison. The [per-future study's addendum](../PER-FUTURE-OPTIMIZATION.md#published-rule-addendum--december-13-2026) tested the classes across 18 futures on December 13, 2026 using the study's screening method. **The screening recommended none on any future.** None made that study's list for full-history finalist testing. In the separate 2025–2026 replays, five of the seven selected settings lost money after modeled costs. The two that made money had Sharpe ratios below 0.05.

The screening tables report the best usable one-contract settings after modeled costs. The screening score averages full-history and 2024-onward Sharpe, then averages that value with those of scorable settings one step away in the search grid. The study used the best usable Stage 2 setting, or Stage 1 when Stage 2 had none. The ranking gave priority to settings with at least 20 trades per 252 eligible sessions. Rows below that trade floor are marked in the table. The CSV inputs cover 2023-05-15 to 2026-11-13. Their screening figures use the eligible session calendar, including sessions in cash outside that coverage. The [2025–2026 cash-start replays](../PER-FUTURE-OPTIMIZATION.md#pre-2025-selection-and-20252026-cash-start-replay) use settings selected retrospectively on data through 2024. The replays start flat and cover January 1, 2025 through December 8, 2026. The CSV-fed classes could generate signals through November 13, 2026. The study chose the rules and reference books retrospectively. The [published-rule README](published-rules/README.md) gives the setup and publication links.

**Accurate runs, December 13, 2026.** On every future where a class can be tested and trades often enough, its best setting then ran with High fill resolution, next to the other strategy versions ([ranking](../PER-FUTURE-RANKINGS.md), [all results](../PER-FUTURE-ALL-RESULTS.csv)). Of the 102 pairs, 86 lost money, 13 failed the 2021–2024 walk-forward test and 3 passed: `Strategy182PortfolioAcceleration` on CL (score 0.44, place 2 of 54 ranked there; the size limit is 0 contracts); `Strategy184PortfolioMomentum8` on NQ (score 0.14, place 39 of 55 ranked there; the size limit is 0 contracts); `Strategy184PortfolioMomentum8` on MNQ (score 0.08, place 34 of 55 ranked there). None of those that passed is the first of its future. First in the ranking of a future on which no strategy passed, so not to be traded: `Strategy223WednesdayShort` on UB (lost money). None is in the recommended basket.

### Strategy182PortfolioAcceleration

Trades in the direction of two successive gains or losses in hourly portfolio P&L when the newer move is larger.

- **Published rule:** The December 6 array description follows portfolio P&L when gains or losses accelerate.
- **Entry rule:** At each eligible chart close, sum realized portfolio P&L in each of two adjacent blocks of `ComparisonHours=6`. Buy if both sums are positive and the recent sum is greater. Sell short if both sums are negative and the recent sum is more negative. Other cases signal flat.
- **Exits:** A flat signal, missing input or the terminal session bar requests a market exit. An opposite signal uses a managed market reversal. NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and `ExitOnSessionCloseSeconds=30`.
- **Filters and limits:** Both blocks must fit in the same uninterrupted run of hourly input. At `ContractsPerEntry=1` and `MaxContracts=1`, the class holds at most one contract. Raising the cap allows additions on later same-direction signals up to the cap.
- **Documented set-up:** NQ with 60-minute Last bars and decisions at bar close. Use extended trading hours with sessions starting on whole UTC hours. Session ends on the reference instrument must also align to a whole UTC hour.
- **Needs:** [`PublishedPortfolioCsvStrategyBase.cs`](published-rules/PublishedPortfolioCsvStrategyBase.cs) and `seven_hourly.csv`, built from seven archived deployments. The hourly CSV is absent from the repository. To rebuild it, run `python3 prepare_archive_inputs.py "$ARCHIVE_ROOT" ./research-inputs` from `published-rules/` (`ARCHIVE_ROOT`: the folder of the back-tests of 17 November 2026) and set `InputCsvPath` to the absolute path of the resulting file. The standalone default is `InputCsvPath=""`. For a different book, use [`build_hourly_pnl.py`](published-rules/build_hourly_pnl.py) with a closed-trade ledger containing offset-aware timestamps and the interval of continuous observation.
- **Limits:** The published deployment used the author's forward-test book. The study uses a fixed, retrospectively chosen book of seven archived deployments on every tested future. The hourly matching and order handling are choices made here.
- **Source lines at commit `c714808d26c1`.** `published-rules/Strategy182PortfolioAcceleration.cs:1-3`, `published-rules/Strategy182PortfolioAcceleration.cs:10-37`, `published-rules/README.md:9-14`, `published-rules/prepare_archive_inputs.py:17-29`, `published-rules/prepare_archive_inputs.py:93-101`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:45-103`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:116-182`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:218-272`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:343-409`, `published-rules/README.md:20-24`, `published-rules/README.md:26-52`, `published-rules/README.md:83-88`, `published-rules/build_hourly_pnl.py:23-62`, `../PER-FUTURE-OPTIMIZATION.md:176-178`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Published-rule class | `Strategy182PortfolioAcceleration` ([`Strategy182PortfolioAcceleration.cs`](published-rules/Strategy182PortfolioAcceleration.cs)) | No licensed comparison. |
| Per-future files | [MNQ](../independent-strategies/per-future/MNQ/Strategy182PortfolioAcceleration_MNQ.cs), [ZN](../independent-strategies/per-future/ZN/Strategy182PortfolioAcceleration_ZN.cs), [ZF](../independent-strategies/per-future/ZF/Strategy182PortfolioAcceleration_ZF.cs), [ZT](../independent-strategies/per-future/ZT/Strategy182PortfolioAcceleration_ZT.cs), [ES](../independent-strategies/per-future/ES/Strategy182PortfolioAcceleration_ES.cs), [MES](../independent-strategies/per-future/MES/Strategy182PortfolioAcceleration_MES.cs), [TN](../independent-strategies/per-future/TN/Strategy182PortfolioAcceleration_TN.cs), [FGBL](../independent-strategies/per-future/FGBL/Strategy182PortfolioAcceleration_FGBL.cs), [CL](../independent-strategies/per-future/CL/Strategy182PortfolioAcceleration_CL.cs), [FGBM](../independent-strategies/per-future/FGBM/Strategy182PortfolioAcceleration_FGBM.cs), [NQ](../independent-strategies/per-future/NQ/Strategy182PortfolioAcceleration_NQ.cs), [UB](../independent-strategies/per-future/UB/Strategy182PortfolioAcceleration_UB.cs), [FGBS](../independent-strategies/per-future/FGBS/Strategy182PortfolioAcceleration_FGBS.cs), [ZB](../independent-strategies/per-future/ZB/Strategy182PortfolioAcceleration_ZB.cs), [FESX](../independent-strategies/per-future/FESX/Strategy182PortfolioAcceleration_FESX.cs), [ZQ](../independent-strategies/per-future/ZQ/Strategy182PortfolioAcceleration_ZQ.cs), [NG](../independent-strategies/per-future/NG/Strategy182PortfolioAcceleration_NG.cs) | Best usable screening settings. The screening recommended none. |
| Study manifest | [`PER-FUTURE-MANIFEST.addendum.json`](../PER-FUTURE-MANIFEST.addendum.json) | Settings, statistics and source hashes. |

**Figures** (best screening setting, full-history in-sample)

| Future | Screening evidence | Score | Sharpe | Trades a year | Net USD a day | Max drawdown (USD) |
|---|---|---:|---:|---:|---:|---:|
| MNQ | Stage 1 | 0.1480 | −0.2232 | 155.2 | −2.31 | 8,512.24 |
| ZN | Stage 1 | −3.9428 | −2.9585 | 154.8 | −24.88 | 49,720.87 |
| ZF | Stage 1 | −3.2363 | −2.6837 | 139.8 | −11.26 | 22,497.27 |
| ZT | Stage 1 | −3.5966 | −3.1155 | 155.5 | −13.70 | 27,437.12 |
| ES | Stage 1 | −0.3060 | −0.6215 | 154.9 | −31.51 | 63,250.36 |
| MES | Stage 1 | −0.5016 | −0.7890 | 155.7 | −4.02 | 7,974.12 |
| TN | Stage 1 | −3.2099 | −2.3804 | 155.2 | −25.45 | 51,115.48 |
| FGBL | Stage 1 | −1.8515 | −1.2850 | 95.1 | −10.57 | 21,769.89 |
| CL | Stage 2b | 0.5064 | 0.3402 | 130.0 | 14.04 | 22,022.82 |
| FGBM | Stage 1 | −3.0319 | −2.1877 | 95.1 | −10.03 | 19,862.79 |
| NQ | Stage 1 | 0.2501 | −0.1344 | 153.9 | −13.86 | 74,400.52 |
| UB | Stage 1 | −3.3287 | −2.7161 | 139.8 | −44.77 | 89,660.51 |
| FGBS | Stage 1 | −4.2150 | −3.5624 | 104.6 | −6.48 | 12,650.13 |
| ZB | Stage 1 | −3.7816 | −2.7089 | 154.8 | −44.79 | 89,263.03 |
| FESX | Stage 1 | −1.2089 | −0.8326 | 95.1 | −7.25 | 14,201.50 |
| ZQ | Stage 1 | −11.7701 | −8.3575 | 112.8 | −11.58 | 22,588.74 |
| NG | Stage 1 | −1.3432 | −0.8278 | 155.3 | −17.19 | 35,080.26 |
| ZC | All Stage 1 settings excluded for exits outside the dated trading-hours template | — | — | — | — | — |

**2025–2026 cash-start replay of the pre-2025 selection**

| Future | Pre-2025 score | Conditional 2021–2024 walk-forward Sharpe | Replay Sharpe | Replay net USD | Replay trades | Replay net USD a day | Replay max drawdown (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| CL | 0.1576 | 0.0339 | 0.0466 | 1,334.5200 | 646 | 2.67 | 20,924.44 |

### Strategy184PortfolioMomentum8

Uses hourly portfolio results to take long, short or flat positions on the chart instrument.

- **Published rule:** The December 6 array description follows eight-hour portfolio momentum when it clears a noise threshold.
- **Entry rule:** At each eligible chart close, sum portfolio P&L over `LookbackHours=8`. Estimate hourly noise as the sample standard deviation over `NoiseWindowHours=168`. Buy above the positive threshold and sell short below the negative threshold. The threshold magnitude is `NoiseMultiplier=1` times that deviation times the square root of the lookback in hours.
- **Exits:** A sum at or inside the threshold, missing input or the terminal session bar requests a market exit. An opposite signal uses a managed market reversal. NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and `ExitOnSessionCloseSeconds=30`.
- **Filters and limits:** The lookback and noise windows must both be complete. A signal needs contiguous hourly input. At `ContractsPerEntry=1` and `MaxContracts=1`, the class holds at most one contract. Raising the cap allows additions on later same-direction signals up to the cap.
- **Documented set-up:** NQ with 60-minute Last bars and decisions at bar close. Use extended trading hours with sessions starting on whole UTC hours. Session ends on the reference instrument must also align to a whole UTC hour.
- **Needs:** [`PublishedPortfolioCsvStrategyBase.cs`](published-rules/PublishedPortfolioCsvStrategyBase.cs) and `seven_hourly.csv`, built from seven archived deployments. The hourly CSV is absent from the repository. To rebuild it, run `python3 prepare_archive_inputs.py "$ARCHIVE_ROOT" ./research-inputs` from `published-rules/` (`ARCHIVE_ROOT`: the folder of the back-tests of 17 November 2026) and set `InputCsvPath` to the absolute path of the resulting file. The standalone default is `InputCsvPath=""`. For a different book, use [`build_hourly_pnl.py`](published-rules/build_hourly_pnl.py) with a closed-trade ledger containing offset-aware timestamps and the interval of continuous observation.
- **Limits:** The sample standard deviation, its estimation window and order handling are choices made here. The published deployment used the author's forward-test book. The study uses a fixed, retrospectively chosen book of seven archived deployments on every tested future.
- **Source lines at commit `c714808d26c1`.** `published-rules/Strategy184PortfolioMomentum8.cs:1-4`, `published-rules/Strategy184PortfolioMomentum8.cs:11-42`, `published-rules/README.md:9-14`, `published-rules/prepare_archive_inputs.py:17-29`, `published-rules/prepare_archive_inputs.py:93-101`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:45-103`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:116-182`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:218-272`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:343-409`, `published-rules/README.md:20-24`, `published-rules/README.md:26-52`, `published-rules/README.md:83-88`, `published-rules/build_hourly_pnl.py:23-62`, `../PER-FUTURE-OPTIMIZATION.md:176-178`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:205-211`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:411-428`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Published-rule class | `Strategy184PortfolioMomentum8` ([`Strategy184PortfolioMomentum8.cs`](published-rules/Strategy184PortfolioMomentum8.cs)) | No licensed comparison. |
| Per-future files | [MNQ](../independent-strategies/per-future/MNQ/Strategy184PortfolioMomentum8_MNQ.cs), [ZN](../independent-strategies/per-future/ZN/Strategy184PortfolioMomentum8_ZN.cs), [ZF](../independent-strategies/per-future/ZF/Strategy184PortfolioMomentum8_ZF.cs), [ZT](../independent-strategies/per-future/ZT/Strategy184PortfolioMomentum8_ZT.cs), [ES](../independent-strategies/per-future/ES/Strategy184PortfolioMomentum8_ES.cs), [MES](../independent-strategies/per-future/MES/Strategy184PortfolioMomentum8_MES.cs), [TN](../independent-strategies/per-future/TN/Strategy184PortfolioMomentum8_TN.cs), [FGBL](../independent-strategies/per-future/FGBL/Strategy184PortfolioMomentum8_FGBL.cs), [CL](../independent-strategies/per-future/CL/Strategy184PortfolioMomentum8_CL.cs), [FGBM](../independent-strategies/per-future/FGBM/Strategy184PortfolioMomentum8_FGBM.cs), [NQ](../independent-strategies/per-future/NQ/Strategy184PortfolioMomentum8_NQ.cs), [UB](../independent-strategies/per-future/UB/Strategy184PortfolioMomentum8_UB.cs), [FGBS](../independent-strategies/per-future/FGBS/Strategy184PortfolioMomentum8_FGBS.cs), [ZB](../independent-strategies/per-future/ZB/Strategy184PortfolioMomentum8_ZB.cs), [FESX](../independent-strategies/per-future/FESX/Strategy184PortfolioMomentum8_FESX.cs), [ZQ](../independent-strategies/per-future/ZQ/Strategy184PortfolioMomentum8_ZQ.cs), [NG](../independent-strategies/per-future/NG/Strategy184PortfolioMomentum8_NG.cs) | Best usable screening settings. The screening recommended none. |
| Study manifest | [`PER-FUTURE-MANIFEST.addendum.json`](../PER-FUTURE-MANIFEST.addendum.json) | Settings, statistics and source hashes. |

**Figures** (best screening setting, full-history in-sample)

| Future | Screening evidence | Score | Sharpe | Trades a year | Net USD a day | Max drawdown (USD) |
|---|---|---:|---:|---:|---:|---:|
| MNQ | Stage 1 | 0.1402 | 0.1065 | 97.0 | 1.00 | 5,784.94 |
| ZN | Stage 1 | −2.7414 | −2.0558 | 82.9 | −14.48 | 28,590.39 |
| ZF | Stage 1 | −2.3220 | −1.7775 | 76.1 | −7.73 | 15,254.30 |
| ZT | Stage 1 | −2.5835 | −2.0153 | 76.2 | −7.27 | 14,260.37 |
| ES | Stage 1 | −0.2012 | −0.1762 | 77.9 | −8.07 | 39,735.34 |
| MES | Stage 1 | −0.3186 | −0.2683 | 78.3 | −1.23 | 4,372.78 |
| TN | Stage 1 | −2.2460 | −1.7177 | 83.0 | −15.68 | 30,902.89 |
| FGBL | Stage 1 | −1.6670 | −1.1977 | 48.8 | −9.17 | 18,534.54 |
| CL | Stage 2b | 0.7922 | 0.4894 | 72.4 | 13.20 | 12,103.68 |
| FGBM | Stage 1 | −2.2591 | −1.7066 | 48.8 | −7.00 | 13,697.79 |
| NQ | Stage 1 | 0.1944 | 0.1571 | 96.7 | 14.77 | 56,895.32 |
| UB | Stage 1 | −2.0667 | −1.5631 | 82.9 | −29.45 | 58,127.04 |
| FGBS | Stage 1 | −2.9262 | −2.2045 | 48.8 | −3.31 | 6,438.26 |
| ZB | Stage 1 | −2.6259 | −1.9761 | 82.9 | −28.62 | 56,336.66 |
| FESX | Stage 1 | −0.7899 | −0.4043 | 44.9 | −3.34 | 9,026.42 |
| ZQ | Stage 1 | −8.9552 | −6.5510 | 66.9 | −6.67 | 13,019.93 |
| NG | Stage 1 | −1.1260 | −0.9909 | 70.5 | −16.58 | 36,804.54 |
| ZC | All Stage 1 settings excluded for exits outside the dated trading-hours template | — | — | — | — | — |

**2025–2026 cash-start replay of the pre-2025 selection**

| Future | Pre-2025 score | Conditional 2021–2024 walk-forward Sharpe | Replay Sharpe | Replay net USD | Replay trades | Replay net USD a day | Replay max drawdown (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| MNQ | 0.3406 | 0.3846 | −0.0352 | −292.1800 | 411 | −0.58 | 5,784.94 |
| NQ | 0.4221 | 0.4358 | 0.0223 | 1,847.6000 | 410 | 3.69 | 56,895.32 |

### Strategy185PortfolioMomentum36

Uses the same momentum rule and order handling as 184 with a longer lookback.

- **Published rule:** The December 6 array description specifies the longer, 36-hour version of the portfolio momentum rule.
- **Entry rule:** At each eligible chart close, sum portfolio P&L over `LookbackHours=36`. Estimate hourly noise as the sample standard deviation over `NoiseWindowHours=168`. Buy above the positive threshold and sell short below the negative threshold. The threshold magnitude is `NoiseMultiplier=1` times that deviation times the square root of the lookback in hours.
- **Exits:** A sum at or inside the threshold, missing input or the terminal session bar requests a market exit. An opposite signal uses a managed market reversal. NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and `ExitOnSessionCloseSeconds=30`.
- **Filters and limits:** The lookback and noise windows must both be complete. A signal needs contiguous hourly input. At `ContractsPerEntry=1` and `MaxContracts=1`, the class holds at most one contract. Raising the cap allows additions on later same-direction signals up to the cap.
- **Documented set-up:** NQ with 60-minute Last bars and decisions at bar close. Use extended trading hours with sessions starting on whole UTC hours. Session ends on the reference instrument must also align to a whole UTC hour.
- **Needs:** [`PublishedPortfolioCsvStrategyBase.cs`](published-rules/PublishedPortfolioCsvStrategyBase.cs), [`Strategy184PortfolioMomentum8.cs`](published-rules/Strategy184PortfolioMomentum8.cs), and `seven_hourly.csv`, built from seven archived deployments. The hourly CSV is absent from the repository. To rebuild it, run `python3 prepare_archive_inputs.py "$ARCHIVE_ROOT" ./research-inputs` from `published-rules/` (`ARCHIVE_ROOT`: the folder of the back-tests of 17 November 2026) and set `InputCsvPath` to the absolute path of the resulting file. The standalone default is `InputCsvPath=""`. For a different book, use [`build_hourly_pnl.py`](published-rules/build_hourly_pnl.py) with a closed-trade ledger containing offset-aware timestamps and the interval of continuous observation.
- **Limits:** The class inherits the noise estimate and order handling from 184. Those are choices made here. The published deployment used the author's forward-test book. The study uses a fixed, retrospectively chosen book of seven archived deployments on every tested future.
- **Source lines at commit `c714808d26c1`.** `published-rules/Strategy185PortfolioMomentum36.cs:1-13`, `published-rules/Strategy184PortfolioMomentum8.cs:1-4`, `published-rules/Strategy184PortfolioMomentum8.cs:11-42`, `published-rules/README.md:9-14`, `published-rules/prepare_archive_inputs.py:17-29`, `published-rules/prepare_archive_inputs.py:93-101`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:45-103`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:116-182`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:218-272`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:343-409`, `published-rules/README.md:20-24`, `published-rules/README.md:26-52`, `published-rules/README.md:83-88`, `published-rules/build_hourly_pnl.py:23-62`, `../PER-FUTURE-OPTIMIZATION.md:176-178`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:205-211`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:411-428`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Published-rule class | `Strategy185PortfolioMomentum36` ([`Strategy185PortfolioMomentum36.cs`](published-rules/Strategy185PortfolioMomentum36.cs)) | No licensed comparison. |
| Per-future files | [MNQ](../independent-strategies/per-future/MNQ/Strategy185PortfolioMomentum36_MNQ.cs), [ZN](../independent-strategies/per-future/ZN/Strategy185PortfolioMomentum36_ZN.cs), [ZF](../independent-strategies/per-future/ZF/Strategy185PortfolioMomentum36_ZF.cs), [ZT](../independent-strategies/per-future/ZT/Strategy185PortfolioMomentum36_ZT.cs), [ES](../independent-strategies/per-future/ES/Strategy185PortfolioMomentum36_ES.cs), [MES](../independent-strategies/per-future/MES/Strategy185PortfolioMomentum36_MES.cs), [TN](../independent-strategies/per-future/TN/Strategy185PortfolioMomentum36_TN.cs), [FGBL](../independent-strategies/per-future/FGBL/Strategy185PortfolioMomentum36_FGBL.cs), [CL](../independent-strategies/per-future/CL/Strategy185PortfolioMomentum36_CL.cs), [FGBM](../independent-strategies/per-future/FGBM/Strategy185PortfolioMomentum36_FGBM.cs), [NQ](../independent-strategies/per-future/NQ/Strategy185PortfolioMomentum36_NQ.cs), [UB](../independent-strategies/per-future/UB/Strategy185PortfolioMomentum36_UB.cs), [FGBS](../independent-strategies/per-future/FGBS/Strategy185PortfolioMomentum36_FGBS.cs), [ZB](../independent-strategies/per-future/ZB/Strategy185PortfolioMomentum36_ZB.cs), [FESX](../independent-strategies/per-future/FESX/Strategy185PortfolioMomentum36_FESX.cs), [ZQ](../independent-strategies/per-future/ZQ/Strategy185PortfolioMomentum36_ZQ.cs), [NG](../independent-strategies/per-future/NG/Strategy185PortfolioMomentum36_NG.cs) | Best usable screening settings. The screening recommended none. |
| Study manifest | [`PER-FUTURE-MANIFEST.addendum.json`](../PER-FUTURE-MANIFEST.addendum.json) | Settings, statistics and source hashes. |

**Figures** (best screening setting, full-history in-sample)

| Future | Screening evidence | Score | Sharpe | Trades a year | Net USD a day | Max drawdown (USD) |
|---|---|---:|---:|---:|---:|---:|
| MNQ | Stage 1 | 0.2633 | 0.1482 | 61.3 | 1.86 | 5,387.12 |
| ZN | Stage 1 | −1.7198 | −1.3358 | 58.1 | −9.87 | 19,820.77 |
| ZF | Stage 1 | −1.4614 | −1.3756 | 64.9 | −7.41 | 14,993.36 |
| ZT | Stage 1 | −1.7606 | −1.6305 | 64.9 | −7.60 | 14,913.09 |
| ES | Stage 1 | 0.1357 | 0.2150 | 45.8 | 13.08 | 23,360.96 |
| MES | Stage 1 | 0.0793 | 0.1737 | 46.1 | 1.06 | 2,502.47 |
| TN | Stage 2a | −0.6339 | −0.1828 | 32.6 | −1.04 | 6,487.19 |
| FGBL | Stage 1 | −0.8018 | −0.5760 | 50.1 | −5.65 | 14,232.71 |
| CL | Stage 2b | 0.7298 | 0.5712 | 95.8 | 17.19 | 15,882.26 |
| FGBM | Stage 1 | −1.4068 | −1.0905 | 50.1 | −5.95 | 12,539.17 |
| NQ | Stage 1 | 0.2826 | 0.1789 | 61.1 | 22.46 | 52,740.32 |
| UB | Stage 1 | −1.0815 | −0.7507 | 58.1 | −15.11 | 38,232.23 |
| FGBS | Stage 2a | −1.0986 | −0.6667 | 30.5 | −1.11 | 3,195.77 |
| ZB | Stage 1 | −1.4939 | −1.0688 | 58.1 | −16.28 | 34,117.53 |
| FESX | Stage 2b | 0.2421 | 0.3102 | 36.1 | 3.85 | 3,881.46 |
| ZQ | Stage 1 | −6.9344 | −4.9121 | 44.2 | −4.82 | 9,408.74 |
| NG | Stage 1 | −0.0106 | 0.3692 | 49.5 | 7.66 | 9,803.92 |
| ZC | All Stage 1 settings excluded for exits outside the dated trading-hours template | — | — | — | — | — |

**2025–2026 cash-start replay of the pre-2025 selection**

| Future | Pre-2025 score | Conditional 2021–2024 walk-forward Sharpe | Replay Sharpe | Replay net USD | Replay trades | Replay net USD a day | Replay max drawdown (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZF | 0.3190 | 0.0113 | −3.1954 | −13,087.2575 | 374 | −26.17 | 13,148.67 |
| TN | 0.1234 | 0.0069 | −3.2092 | −26,354.2350 | 407 | −52.60 | 26,689.73 |

### Strategy223WednesdayShort

Shorts the chart instrument during a weekly UTC window and targets flat outside it.

- **Published rule:** The December 6 array description calls for a multi-asset short from Wednesday 19:00 to 20:00 UTC and leaves the basket unspecified.
- **Entry rule:** At each one-minute bar close, convert the platform timestamp to UTC. If flat with no active entry or exit, submit a market short for `OrderQuantity=1` inside the window. The start is inclusive and the end is exclusive.
- **Exits:** Outside the window, cancel a working entry and flatten any short at market. The execution handler also rechecks the window to close a late fill. NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and `ExitOnSessionCloseSeconds=30`. There is no price stop or target.
- **Filters and limits:** `TradingDayUtc=Wednesday`, `StartHourUtc=19`, `StartMinuteUtc=0`, `DurationMinutes=60` and `BarsRequiredToTrade=0`. Skip fresh entries on the terminal session bar. An ambiguous or invalid platform timestamp signals flat.
- **Documented set-up:** One instrument per run on one-minute Last bars. The calendar uses UTC even when the platform runs on US Central time.
- **Needs:** NinjaTrader price bars and the platform time-zone setting.
- **Limits:** The repository chooses the chart instrument, order size and bar-close execution. A missing boundary bar can delay a historical market fill. Native session-close handling can leave the trade before the window ends.
- **Source lines at commit `c714808d26c1`.** `published-rules/Strategy223WednesdayShort.cs:1-8`, `published-rules/Strategy223WednesdayShort.cs:26-65`, `published-rules/Strategy223WednesdayShort.cs:76-126`, `published-rules/Strategy223WednesdayShort.cs:129-146`, `published-rules/README.md:9-18`, `../PER-FUTURE-OPTIMIZATION.md:176-178`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Published-rule class | `Strategy223WednesdayShort` ([`Strategy223WednesdayShort.cs`](published-rules/Strategy223WednesdayShort.cs)) | No licensed comparison. |
| Per-future files | [MNQ](../independent-strategies/per-future/MNQ/Strategy223WednesdayShort_MNQ.cs), [ZN](../independent-strategies/per-future/ZN/Strategy223WednesdayShort_ZN.cs), [ZF](../independent-strategies/per-future/ZF/Strategy223WednesdayShort_ZF.cs), [ZT](../independent-strategies/per-future/ZT/Strategy223WednesdayShort_ZT.cs), [ES](../independent-strategies/per-future/ES/Strategy223WednesdayShort_ES.cs), [MES](../independent-strategies/per-future/MES/Strategy223WednesdayShort_MES.cs), [TN](../independent-strategies/per-future/TN/Strategy223WednesdayShort_TN.cs), [FGBL](../independent-strategies/per-future/FGBL/Strategy223WednesdayShort_FGBL.cs), [CL](../independent-strategies/per-future/CL/Strategy223WednesdayShort_CL.cs), [FGBM](../independent-strategies/per-future/FGBM/Strategy223WednesdayShort_FGBM.cs), [NQ](../independent-strategies/per-future/NQ/Strategy223WednesdayShort_NQ.cs), [UB](../independent-strategies/per-future/UB/Strategy223WednesdayShort_UB.cs), [FGBS](../independent-strategies/per-future/FGBS/Strategy223WednesdayShort_FGBS.cs), [ZB](../independent-strategies/per-future/ZB/Strategy223WednesdayShort_ZB.cs), [FESX](../independent-strategies/per-future/FESX/Strategy223WednesdayShort_FESX.cs), [ZQ](../independent-strategies/per-future/ZQ/Strategy223WednesdayShort_ZQ.cs), [NG](../independent-strategies/per-future/NG/Strategy223WednesdayShort_NG.cs), [ZC](../independent-strategies/per-future/ZC/Strategy223WednesdayShort_ZC.cs) | Best usable screening settings. The screening recommended none. |
| Study manifest | [`PER-FUTURE-MANIFEST.addendum.json`](../PER-FUTURE-MANIFEST.addendum.json) | Settings, statistics and source hashes. |

**Figures** (best screening setting, full-history in-sample)

| Future | Screening evidence | Score | Sharpe | Trades a year | Net USD a day | Max drawdown (USD) |
|---|---|---:|---:|---:|---:|---:|
| MNQ | Stage 1 | 0.0643 | 0.2264 | 49.8 | 0.82 | 2,222.24 |
| ZN | Stage 1 | −1.1613 | −1.1270 | 50.2 | −5.18 | 11,334.62 |
| ZF | Stage 1 | −0.7840 | −0.8001 | 50.3 | −2.75 | 6,509.23 |
| ZT | Stage 2b | −0.6003 | −0.9059 | 50.1 | −3.13 | 7,281.82 |
| ES | Stage 1 | 0.1864 | −0.0478 | 49.8 | −0.98 | 15,342.38 |
| MES | Stage 1 | 0.0686 | −0.1895 | 49.7 | −0.39 | 1,731.95 |
| TN | Stage 2b | −0.4132 | −0.7402 | 50.1 | −5.57 | 15,055.58 |
| FGBL | Stage 2a | −0.1827 | −0.8951 | 50.5 | −4.57 | 10,600.91 |
| CL | Stage 1 | −0.4584 | 0.2725 | 50.3 | 3.23 | 7,606.00 |
| FGBM | Stage 1 | −1.8884 | −1.9029 | 50.5 | −4.55 | 8,904.08 |
| NQ | Stage 1 | 0.1549 | 0.3229 | 49.6 | 11.64 | 20,842.08 |
| UB | Stage 1 | −0.6162 | −0.3230 | 50.3 | −5.02 | 18,379.51 |
| FGBS | Stage 1 | −2.9456 | −2.8302 | 50.4 | −2.77 | 5,399.92 |
| ZB | Stage 1 | −1.1783 | −1.0151 | 50.2 | −8.58 | 18,464.70 |
| FESX | Stage 1 | −1.3368 | −1.0860 | 50.4 | −4.80 | 9,398.86 |
| ZQ | Stage 1 | −5.5046 | −4.4440 | 36.9 | −3.82 | 7,459.47 |
| NG | Stage 1 | −0.8610 | −0.3067 | 50.4 | −2.54 | 6,647.92 |
| ZC | Stage 1 | −3.3166 | −3.1190 | 51.3 | −5.69 | 10,911.68 |

**2025–2026 cash-start replay of the pre-2025 selection**

| Future | Pre-2025 score | Conditional 2021–2024 walk-forward Sharpe | Replay Sharpe | Replay net USD | Replay trades | Replay net USD a day | Replay max drawdown (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ES | 0.6194 | 0.3209 | −0.3250 | −5,246.3600 | 99 | −10.47 | 19,547.54 |
| MES | 0.5458 | 0.2650 | −0.4121 | −664.8700 | 99 | −1.33 | 2,016.43 |

### Strategy287AdaptiveCrude

Builds 25 signals from hourly P&L of a CL book and follows the candidate with the highest recent score.

- **Published rule:** The December 6 array description uses CL-strategy P&L to generate momentum signals and chooses a signal by recent performance.
- **Entry rule:** At each eligible close, sum `cl_pnl` over five lookbacks. Each is `LookbackBaseHours=3` times 1, 2, 4, 8 or 16. For each lookback, test five multipliers starting at `NoiseStart=0` and increasing by `NoiseStep=0.5`. The threshold is that multiplier times the sample standard deviation over `NoiseWindowHours=168` times the square root of the lookback. Positive and negative sums beyond the threshold signal long and short. A sum at or inside the threshold signals flat.
- **Exits:** A flat signal, missing input or the terminal session bar requests a market exit. An opposite signal uses a managed market reversal. NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and `ExitOnSessionCloseSeconds=30`.
- **Filters and limits:** Score each previously issued candidate by multiplying its direction by the following contiguous chart bar's close minus open. Skip rewards across breaks and gaps. Rank by summed gross points over the latest `TrainingBars=120` eligible rewards. Wait for `MinimumTrainingBars=24` rewards before trading. Ties favor the shorter lookback, then the smaller noise multiplier. Missing input or an incomplete signal window clears the training history, as does an invalid or partial hourly bar on CL. At `ContractsPerEntry=1` and `MaxContracts=1`, the class holds at most one contract. Raising the cap allows additions on later same-direction signals up to the cap.
- **Documented set-up:** CL with 60-minute Last bars and decisions at bar close. Use extended trading hours with sessions starting on whole UTC hours. Session ends on the reference instrument must also align to a whole UTC hour. On another future the signal input is still the CL book, and scoring uses the traded chart.
- **Needs:** [`PublishedPortfolioCsvStrategyBase.cs`](published-rules/PublishedPortfolioCsvStrategyBase.cs) and `cl_example_hourly.csv`, built from archived CL runs of Strategies 3, 30 and 31. The hourly CSV is absent from the repository. To rebuild it, run `python3 prepare_archive_inputs.py "$ARCHIVE_ROOT" ./research-inputs` from `published-rules/` (`ARCHIVE_ROOT`: the folder of the back-tests of 17 November 2026) and set `InputCsvPath` to the absolute path of the resulting file. The standalone default is `InputCsvPath=""`. For a different book, use [`build_hourly_pnl.py`](published-rules/build_hourly_pnl.py) with `--cl-feed`, a closed-trade ledger with offset-aware timestamps, and the interval of continuous observation.
- **Limits:** The grid, sample deviation, training length, tie rule and use of gross chart points are choices made here. The study uses an illustrative CL book. The candidate score excludes commissions and slippage.
- **Source lines at commit `c714808d26c1`.** `published-rules/Strategy287AdaptiveCrude.cs:1-7`, `published-rules/Strategy287AdaptiveCrude.cs:15-48`, `published-rules/Strategy287AdaptiveCrude.cs:50-105`, `published-rules/README.md:9-22`, `published-rules/prepare_archive_inputs.py:17-33`, `published-rules/prepare_archive_inputs.py:120-126`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:45-103`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:116-182`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:218-272`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:343-409`, `published-rules/README.md:20-24`, `published-rules/README.md:26-52`, `published-rules/README.md:83-88`, `published-rules/build_hourly_pnl.py:23-62`, `../PER-FUTURE-OPTIMIZATION.md:176-178`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:205-211`, `published-rules/PublishedPortfolioCsvStrategyBase.cs:411-428`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Published-rule class | `Strategy287AdaptiveCrude` ([`Strategy287AdaptiveCrude.cs`](published-rules/Strategy287AdaptiveCrude.cs)) | No licensed comparison. |
| Per-future files | [MNQ](../independent-strategies/per-future/MNQ/Strategy287AdaptiveCrude_MNQ.cs), [ZN](../independent-strategies/per-future/ZN/Strategy287AdaptiveCrude_ZN.cs), [ZF](../independent-strategies/per-future/ZF/Strategy287AdaptiveCrude_ZF.cs), [ZT](../independent-strategies/per-future/ZT/Strategy287AdaptiveCrude_ZT.cs), [ES](../independent-strategies/per-future/ES/Strategy287AdaptiveCrude_ES.cs), [MES](../independent-strategies/per-future/MES/Strategy287AdaptiveCrude_MES.cs), [TN](../independent-strategies/per-future/TN/Strategy287AdaptiveCrude_TN.cs), [FGBL](../independent-strategies/per-future/FGBL/Strategy287AdaptiveCrude_FGBL.cs), [CL](../independent-strategies/per-future/CL/Strategy287AdaptiveCrude_CL.cs), [FGBM](../independent-strategies/per-future/FGBM/Strategy287AdaptiveCrude_FGBM.cs), [NQ](../independent-strategies/per-future/NQ/Strategy287AdaptiveCrude_NQ.cs), [UB](../independent-strategies/per-future/UB/Strategy287AdaptiveCrude_UB.cs), [FGBS](../independent-strategies/per-future/FGBS/Strategy287AdaptiveCrude_FGBS.cs), [ZB](../independent-strategies/per-future/ZB/Strategy287AdaptiveCrude_ZB.cs), [FESX](../independent-strategies/per-future/FESX/Strategy287AdaptiveCrude_FESX.cs), [ZQ](../independent-strategies/per-future/ZQ/Strategy287AdaptiveCrude_ZQ.cs), [NG](../independent-strategies/per-future/NG/Strategy287AdaptiveCrude_NG.cs) | Best usable screening settings. The screening recommended none. |
| Study manifest | [`PER-FUTURE-MANIFEST.addendum.json`](../PER-FUTURE-MANIFEST.addendum.json) | Settings, statistics and source hashes. |

**Figures** (best screening setting, full-history in-sample)

| Future | Screening evidence | Score | Sharpe | Trades a year | Net USD a day | Max drawdown (USD) |
|---|---|---:|---:|---:|---:|---:|
| MNQ | Stage 1 | 0.3375 | 0.3572 | 235.5 | 6.87 | 8,749.72 |
| ZN | Stage 1 | −2.1708 | −1.6557 | 247.4 | −22.09 | 44,017.63 |
| ZF | Stage 1 | −1.4157 | −1.1094 | 249.6 | −9.98 | 21,094.47 |
| ZT | Stage 1 | −1.8558 | −1.2836 | 249.2 | −10.68 | 22,199.77 |
| ES | Stage 1 | −0.1522 | −0.1693 | 227.9 | −15.99 | 81,707.68 |
| MES | Stage 1 | −0.3429 | −0.3087 | 230.5 | −2.96 | 9,764.83 |
| TN | Stage 1 | −1.6422 | −1.2394 | 249.9 | −21.94 | 44,153.54 |
| FGBL | Stage 1 | −0.7213 | −0.4980 | 182.3 | −8.30 | 17,547.68 |
| CL | Stage 1 | −0.2679 | −0.3544 | 272.1 | −23.24 | 92,861.52 |
| FGBM | Stage 1 | −2.0787 | −1.6213 | 193.7 | −15.35 | 30,019.78 |
| NQ | Stage 1 | 0.4747 | 0.5378 | 233.6 | 103.12 | 80,548.52 |
| UB | Stage 1 | −1.7108 | −1.3175 | 243.1 | −43.27 | 87,086.21 |
| FGBS | Stage 1 | −3.4964 | −2.9145 | 192.6 | −10.32 | 20,007.54 |
| ZB | Stage 1 | −2.5789 | −2.1418 | 244.2 | −54.73 | 107,795.74 |
| FESX | Stage 1 | −1.5956 | −1.0830 | 182.2 | −21.36 | 44,328.62 |
| ZQ | Stage 1 | −12.6632 | −8.9183 | 175.1 | −17.31 | 33,780.95 |
| NG | Stage 1 | −0.5518 | −0.4491 | 262.4 | −16.03 | 49,008.46 |
| ZC | All Stage 1 settings excluded for exits outside the dated trading-hours template | — | — | — | — | — |

### Strategy292ConfirmedFlow

Adds a higher-timeframe direction check to the independent 210A flow entry.

- **Published rule:** The December 4 description calls for one-minute 210A entries confirmed by longer-timeframe flow. It leaves the confirmation settings unpublished.
- **Entry rule:** While flat at a one-minute close, use the sign of Close[0] minus Close[Window] with `Window=8`. Require positive ATR(14) and mean absolute close-to-close change divided by ATR within `MinFlowAtr=0.55` to `MaxFlowAtr=1.5`, inclusive. Enter with `OrderQuantity=1` only if the sign agrees with the nonzero close-to-close displacement across `ConfirmationWindow=8` completed intervals of `ConfirmationMinutes=15`.
- **Exits:** The inherited flow exit triggers when primary displacement turns strictly against the position. The stop is the greater of `MinimumStopPoints=1.0` and `StopAtrMult=1` times signal ATR. The target is `TargetAtrMult=4` times signal ATR. Round both distances to the nearest tick, with ties away from zero and a one-tick minimum. `IsExitOnSessionCloseStrategy=true` and `ExitOnSessionCloseSeconds=30`. Higher-timeframe confirmation gates entries only.
- **Filters and limits:** Wait for `BarsRequiredToTrade=40` and enough primary history. Use `StartTime=93500` to `EndTime=155500`, inclusive on the platform clock. Historical runs skip new entries on the last bar of the session. Per platform date, allow `MaxTradesPerDay=6` qualifying attempts and block new ones at realized P&L of minus `DailyLossLimit=1000` or lower. The inherited historical target-conflict rule can block an attempt and still count it. Default confirmation needs nine full higher bars and first takes effect on a subsequent primary minute. A new session or a gap in primary minutes clears it. `LaminarRe=99` and `TurbulentRe=199` have no effect on orders.
- **Documented set-up:** NQ, one-minute Last bars with bar-close calculation and a trading-hours template. The default inherited entry window is 09:35–15:55 on the platform clock. The study used US Central time.
- **Needs:** The supplied [`Strategy210AIndep.cs`](Strategy210AIndep.cs) with the `AllowEntry`, `MinimumStopDistance` and `EntryQuantity` hooks. NinjaTrader supplies ATR and the session iterator.
- **Limits:** The session-aligned aggregation, displacement lookback, delayed confirmation and reset policy are choices made here. The inherited bracket and exit rules come from the repository's 210A implementation.
- **Source lines at commit `c714808d26c1`.** `published-rules/Strategy292ConfirmedFlow.cs:1-9`, `published-rules/Strategy292ConfirmedFlow.cs:31-87`, `published-rules/Strategy292ConfirmedFlow.cs:89-152`, `Strategy210AIndep.cs:22-27`, `Strategy210AIndep.cs:40-88`, `Strategy210AIndep.cs:91-156`, `Strategy210AIndep.cs:158-197`, `published-rules/README.md:9-18`, `published-rules/README.md:83-88`, `../PER-FUTURE-OPTIMIZATION.md:176-178`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Published-rule class | `Strategy292ConfirmedFlow` ([`Strategy292ConfirmedFlow.cs`](published-rules/Strategy292ConfirmedFlow.cs)) | No licensed comparison. |
| Per-future files | [MNQ](../independent-strategies/per-future/MNQ/Strategy292ConfirmedFlow_MNQ.cs), [ZN](../independent-strategies/per-future/ZN/Strategy292ConfirmedFlow_ZN.cs), [ZT](../independent-strategies/per-future/ZT/Strategy292ConfirmedFlow_ZT.cs), [ES](../independent-strategies/per-future/ES/Strategy292ConfirmedFlow_ES.cs), [MES](../independent-strategies/per-future/MES/Strategy292ConfirmedFlow_MES.cs), [TN](../independent-strategies/per-future/TN/Strategy292ConfirmedFlow_TN.cs), [FGBL](../independent-strategies/per-future/FGBL/Strategy292ConfirmedFlow_FGBL.cs), [CL](../independent-strategies/per-future/CL/Strategy292ConfirmedFlow_CL.cs), [FGBM](../independent-strategies/per-future/FGBM/Strategy292ConfirmedFlow_FGBM.cs), [NQ](../independent-strategies/per-future/NQ/Strategy292ConfirmedFlow_NQ.cs), [UB](../independent-strategies/per-future/UB/Strategy292ConfirmedFlow_UB.cs), [FGBS](../independent-strategies/per-future/FGBS/Strategy292ConfirmedFlow_FGBS.cs), [ZB](../independent-strategies/per-future/ZB/Strategy292ConfirmedFlow_ZB.cs), [FESX](../independent-strategies/per-future/FESX/Strategy292ConfirmedFlow_FESX.cs), [ZQ](../independent-strategies/per-future/ZQ/Strategy292ConfirmedFlow_ZQ.cs), [NG](../independent-strategies/per-future/NG/Strategy292ConfirmedFlow_NG.cs), [ZC](../independent-strategies/per-future/ZC/Strategy292ConfirmedFlow_ZC.cs) | Best usable screening settings. The screening recommended none. |
| Study manifest | [`PER-FUTURE-MANIFEST.addendum.json`](../PER-FUTURE-MANIFEST.addendum.json) | Settings, statistics and source hashes. |

**Figures** (best screening setting, full-history in-sample)

| Future | Screening evidence | Score | Sharpe | Trades a year | Net USD a day | Max drawdown (USD) |
|---|---|---:|---:|---:|---:|---:|
| MNQ | Stage 1 | −2.8123 | −3.0081 | 1,415.0 | −17.10 | 34,036.90 |
| ZN | Stage 1 | −35.4213 | −32.8305 | 1,073.2 | −166.94 | 327,377.61 |
| ZF | All Stage 1 settings excluded for exits outside the dated trading-hours template | — | — | — | — | — |
| ZT | Stage 1 | −17.0582 | −15.7250 | 632.4 | −52.17 | 102,312.41 |
| ES | Stage 1 | −4.7788 | −5.2778 | 1,421.2 | −166.32 | 328,049.68 |
| MES | Stage 1 | −6.8175 | −7.5535 | 1,417.4 | −23.56 | 46,125.69 |
| TN | Stage 1 | −16.5067 | −14.9418 | 710.8 | −103.02 | 201,715.92 |
| FGBL | Stage 1 | −22.9825 | −17.1645 | 1,144.9 | −128.34 | 248,341.92 |
| CL | Stage 1 | −4.9723 | −4.5666 | 1,321.6 | −110.53 | 193,091.56 |
| FGBM | Stage 1 | −16.0809 | −13.3711 | 531.0 | −61.46 | 118,932.70 |
| NQ | Stage 1 | −1.3936 | −1.4439 | 1,434.5 | −77.93 | 166,832.00 |
| UB | Stage 1 | −16.0345 | −14.1568 | 773.4 | −216.45 | 424,244.20 |
| FGBS | Stage 1 | −7.8239 | −7.7825 | 205.9 | −12.82 | 24,811.66 |
| ZB | Stage 1 | −18.1209 | −16.6565 | 702.5 | −196.31 | 384,961.54 |
| FESX | Stage 1 | −26.1627 | −25.1780 | 1,402.3 | −156.57 | 303,088.82 |
| ZQ | Stage 1 (below trade floor) | −0.4676 | −0.3594 | 0.1 | −0.02 | 35.55 |
| NG | Stage 1 | −8.7376 | −7.8741 | 1,318.8 | −138.08 | 270,506.16 |
| ZC | Stage 1 | −24.4653 | −20.9576 | 621.8 | −86.34 | 164,566.04 |

## Replicas without an optimized version

### Strategy45Indep (superseded)

Offers four ways to trade MACD with ADX, double stochastics or both. By default a fully qualified opposite signal reverses the position, and positions otherwise carry to session close.

- **Entry rule:** At primary close use MACDFast=12, MACDSlow=26, MACDSmooth=9. Mode=Mode4 buys if MACD is above signal now and was at or below it two bars ago, sells on the mirror, and requires ADX(ADXPeriod=14)[0] > ADXThreshold=25.0 and > ADX[2] within its time gate. Mode5 uses CrossAbove/CrossBelow over two bars and current DoubleStochasticsinput(RSS(Close, RSSPeriod1=10, RSSPeriod2=40, RSSLength=5), DSPeriod=10) ≥ DStop=90 long or ≤ Dsbottom=10 short. ModeAnd requires a one-bar cross, the ADX test and the K threshold. ModeAny accepts either Mode4 or Mode5 by side. Long is checked first. A market order for DefaultQuantity=1 enters or reverses at the next historical open.
- **Exits:** A fully qualifying opposite entry reverses. There is no independent bare MACD exit for Mode5. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30. Optional StopLossPoints=0 and TakeProfitPoints=0 issue tick-distance calls tagged Stop and Target. TrailingStopPoints=0, if positive, uses High minus distance for long or Low plus distance for short once the candidate is more than half a tick beyond entry. These calls use Stop, Target or Trail as entry tags, while actual entries are LongEntry and ShortEntry. Effective attachment was not verified.
- **Filters and limits:** The entry guard requires index max(3, BarsRequiredToTrade), which is 20 by default. EntriesPerDirection=1, StartBehavior=WaitUntilFlat and RealtimeErrorHandling=StopCancelClose. The source compares minutes since midnight against S4WindowStart=200 inclusive and S4WindowEnd=1500 exclusive. The effective default is 03:20 through the end of the platform day for Mode4 and its branch of ModeAny. Mode5 and ModeAnd have no such gate. MaxDailyTrades=0, DailyStopLoss=0, DailyProfitTarget=0 and DrawdownLimit=0 are declared but unused at any value.
- **Documented set-up:** 2026-11-23 comparison on NQ 12-26, 15-minute bars, instrument hours, US Central, one contract, Standard fills, commissions off. Independent settings were 20 required bars and zero slippage. Licensed 4, 5 and 4455 used 30, 50 and 50 required bars respectively and two ticks of slippage.
- **Needs:** NinjaTrader MACD, ADX and RSS, plus local DoubleStochasticsinput.cs, instantiated in all modes.
- **Limits:** The document describes a 02:00–15:00 Mode4 window, functional optional daily controls and a trail that only tightens. The code uses minutes since midnight, never reads the daily controls, and does not compare a new trail with the prior stop. The compared licensed builds also had their brackets on while this class had them off. ModeAny is an assumed combination.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `Strategy45Indep.cs:73-148`, `Strategy45Indep.cs:152-245`, `Strategy45Indep.cs:247-298`, `Strategy45Indep.cs:378-408`, `Strategy45Indep.md:15-43`, `Strategy45Indep.md:45-76`, `Strategy45Indep.md:103-112`, `WORKFLOW.md:107`, `replay/RESULTS.md:24-39`, `replay/RESULTS.md:92-102`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Replica | `Strategy45Indep` ([`Strategy45Indep.cs`](Strategy45Indep.cs), [`DoubleStochasticsinput.cs`](DoubleStochasticsinput.cs), [`Strategy45Indep.md`](Strategy45Indep.md)) | Superseded, partial. For 2023-01-01 through 2026-11-13, Mode4 shared 796 of its 1,006 entry times with licensed 4's 1,238 trades. Mode5 shared 2,042 of its 2,043 with licensed 5's 3,818. Licensed 4455 had 740 trades and shared 321 entry times with Mode4 and 436 with Mode5. ModeAnd and ModeAny were not run against it. Strategy4EnhancedIndep, Strategy5EnhancedIndep and Strategy4455Indep superseded these modes on 2026-11-24. |

No optimized version: superseded for parity by the three exact replicas 4 Enhanced, 5 Enhanced and 4455, which have their own entries above. This catalogue therefore has no table of figures for it; what was established against the licensed build is in the State column above.

### SessionPfeMomentum (superseded)

Trades PFE direction within a Central-time session schedule and pauses after three consecutive winning trades. An opposite signal can reverse or just flatten, depending on the window and streak.

- **Entry rule:** At primary bar close, IsRising(PFE(Close,14,10)) selects long, otherwise short, including equality. A permitted different-side signal submits a market entry or reversal for the next open. The code uses platform strategy quantity. The comparison used one contract.
- **Exits:** On a contrary signal, exit without reversing if the new direction is blocked, the pause is active, or Position.Quantity ≥ 3 minus the current streak. Otherwise a permitted contrary signal reverses. A window change alone does not flatten. No stop or target. IsExitOnSessionCloseStrategy=true, ExitOnSessionCloseSeconds=30.
- **Filters and limits:** BarsRequiredToTrade=20, EntriesPerDirection=1 and StartBehavior=WaitUntilFlat. Half-open CT signal-close windows allow 02:00–04:00 long, 04:00–08:30 short, 08:30–12:00 either, 12:00–14:00 long and 14:00–16:00 short. All other times block entries. PauseAfterWins=3 is a constant. Positive completed trades increment the streak, a nonpositive trade resets an unlatched streak, and three wins latch until the next 02:00 boundary. Exit timestamps assign trades to the window.
- **Documented set-up:** NQ 12-26, 30- and 60-minute bars, instrument hours, US Central, one contract, Standard historical fills, 20 required bars, zero slippage, commissions off.
- **Needs:** NinjaTrader PFE and completed strategy trade history.
- **Limits:** The 02:00 reset, blocked hours and exit-before-possible-third-win behavior are this class's readings. It omits the February build's brackets and daily limits and does not reproduce its trade list.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `SessionPfeMomentum.cs:12-55`, `SessionPfeMomentum.cs:58-105`, `SessionPfeMomentum.md:3-39`, `WORKFLOW.md:108`, `replay/RESULTS.md:22-32`, `replay/RESULTS.md:92-98`, `replay/RESULTS.md:286`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Replica | `SessionPfeMomentum` ([`SessionPfeMomentum.cs`](SessionPfeMomentum.cs), [`SessionPfeMomentum.md`](SessionPfeMomentum.md)) | Superseded, partial. On 2026-11-23, over 2023-01-01 through 2026-11-13, the February build shared 3,948 of the class's 4,596 entry times on 30-minute bars and 2,721 of 2,824 on 60-minute bars. The licensed counts were 13,134 and 7,699. July had zero shared entry times on either series. Strategy3EnhancedIndep superseded the February approximation on 2026-11-24. The separate 62 simulated-API checks were not licensed comparisons. |

No optimized version: superseded for parity by the two exact replicas of 3 Enhanced, which have their own entries above. This catalogue therefore has no table of figures for it; what was established against the licensed build is in the State column above.

## Indicators

### Auction Translator, versions 1 and 2

**`AuctionTranslatorIndep`**

Reads completed Volumetric footprints and labels buying or selling drives, balance, and potential tops and bottoms. It displays or logs those readings without opening a position.

- **What it computes:** No orders. Calculate=OnEachTick processes a completed bar once on the following bar's first primary callback. With StepTicks=6 and StepDelta=300, a small body and small absolute delta give no vote. Opposing body and delta with absolute delta ≥ 0.6 × StepDelta give balance. Otherwise use delta sign at ≥ StepDelta/2, else body sign, with uppercase at twice either threshold. Score is 100 × tanh(prior argument/ArgScale), ArgScale=1.5, then argument becomes ArgDecay=0.6 × prior argument plus +1 for buy, −1 for sell or zero. Test for a strict high or low against up to five preceding bars, excluding loaded bar zero. The stated delta or absorption condition must also pass. Warm-up setups start the same cooldown as displayed setups. V1 absorption uses signed delta share ≥ 0.30 with close location ≤ 0.40, or share ≤ −0.30 with location ≥ 0.60.
- **Settings:** Warm-up updates begin at completed bar index 2. Window=10 makes the first output callback index 13. Same-side setups require more than SetupLookback bars between emissions, with TOP first. Compare each ask with the bid one tick below it, requiring both volumes to be positive. At ImbalanceRatio=3 and StackMin=3, a qualifying run of length L contributes max(0, L−2) to its side's count. ProfileBars=20 uses the 20 bars preceding the completed bar. At the defaults, vwapDist and valuePos are zero on output callbacks 13–21 and first become eligible for calculation at callback 22. Stack counts and value-area position require one tick per level. Setup alerts fire only in real time when both EnableAlerts and ShowSetups are true and a setup is present. ShowSetups controls chart setup tags and alerts. CSV rows retain the computed setup independently. SignalThresholdPct=80, SwingBars=5, LeadBars=3, ShowChangepoints=true and ShowWinners=true have no computational effect.
- **Documented set-up:** Reproduce the loaded session boundary as well as the chart settings. The first loaded close preceded the nominal start date in each capture. Captures set EnableAlerts=false, LogToCsv=true, explicit LogFilePath and LogIntervalSeconds=5. Fill settings are inapplicable.
- **Needs:** NinjaTrader Order Flow+ Volumetric footprints and bid/ask volume by price. The shared implementation and generated factory methods for both versions are in AuctionTranslatorIndep.cs. The document specifies installing both source files.
- **Limits:** Only two captured v1 bars showed nonzero absorption, so the selected pressure floor is not unique. Identical logs do not verify drawing, alerts, the licensed writer's flushing, live updates or settings outside the captures. The last loaded bar supplies a callback but has no row of its own.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `AuctionTranslatorIndep.cs:16-83`, `AuctionTranslatorIndep.cs:86-197`, `AuctionTranslatorIndep.cs:199-250`, `AuctionTranslatorIndep.cs:296-324`, `AuctionTranslatorIndep.md:7-32`, `AuctionTranslatorIndep.md:36-51`, `AuctionTranslatorIndep.md:60-69`, `AuctionTranslatorIndep.md:86-108`, `WORKFLOW.md:124`, `replay/RESULTS.md:213`.

**`AuctionTranslatorV2Indep`**

Labels completed Volumetric bars and potential turning points using the shared Auction Translator calculations. Its lower absorption threshold changes which bars and setups qualify, and an optional chart legend explains its drive and balance symbols.

- **What it computes:** No orders. Calculate=OnEachTick reads the previous completed footprint once on the next primary bar. StepTicks=6 and StepDelta=300 suppress a vote if both body and delta are small. Opposing body and delta with absolute delta ≥ 0.6 × StepDelta give balance. Otherwise direction follows delta at ≥ StepDelta/2, else body, with uppercase at twice either threshold. Score = 100 × tanh(prior argument/ArgScale), ArgScale=1.5. Update with ArgDecay=0.6 and a buy/sell/neutral vote of +1/−1/0. Test strict highs and lows against up to five preceding bars, excluding loaded bar zero. Warm-up setups that pass the delta or absorption test can start the same-side cooldown. V2 absorption uses delta share ≥ 0.10 with close location ≤ 0.40, or share ≤ −0.10 with location ≥ 0.60.
- **Settings:** Window=10 starts regular footprint output at callback index 13, after state updates from completed index 2. On a chart, the default clues legend appears at primary index zero. Same-side setups must be more than SetupLookback bars apart, TOP first. Both diagonal volumes must be positive. With StackMin=3, four consecutive qualifying diagonals count as two. The 20-bar profile fields are zero on default output callbacks 13–21 and first become eligible at callback 22. Stack counts and value-area position require one tick per level. ShowCluesKey=true adds the v2 legend. Setup alerts require real-time processing, a nonempty setup and both switches enabled. ShowSetups controls setup drawing and alerts independently of the CSV setup field. SignalThresholdPct=80, SwingBars=5, LeadBars=3, ShowChangepoints=true and ShowWinners=true are unused.
- **Documented set-up:** Match the loaded session boundary. The October and November Minute 5 histories first closed on September 30 and November 1, respectively, at 17:05 CT. Captures used EnableAlerts=false, LogToCsv=true, an explicit LogFilePath and LogIntervalSeconds=5. Fill settings are inapplicable.
- **Needs:** AuctionTranslatorIndepBase and both generated factories in local AuctionTranslatorIndep.cs. NinjaTrader Order Flow+ Volumetric footprints and bid/ask volume by price.
- **Limits:** The native comparison covers the 27-column CSV. Chart legend, tags, alerts, live behavior and other settings were not compared. In the shared baseline windows the version differences were confined to absorption and setup cells.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `AuctionTranslatorV2Indep.cs:7-26`, `AuctionTranslatorIndep.cs:40-83`, `AuctionTranslatorIndep.cs:86-197`, `AuctionTranslatorIndep.cs:199-250`, `AuctionTranslatorIndep.cs:296-324`, `AuctionTranslatorIndep.md:7-32`, `AuctionTranslatorIndep.md:60-69`, `AuctionTranslatorIndep.md:86-108`, `WORKFLOW.md:124`, `replay/RESULTS.md:213`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Indicator | `AuctionTranslatorIndep` ([`AuctionTranslatorIndep.cs`](AuctionTranslatorIndep.cs), [`AuctionTranslatorV2Indep.cs`](AuctionTranslatorV2Indep.cs), [`AuctionTranslatorIndep.md`](AuctionTranslatorIndep.md)) | 2026-11-26, NT8.1.9.1. All 15 v1 NQ captures were byte-identical to the licensed indicator's CSVs, including the November baseline, 12 single-parameter probes, October and Tick 1000. Windows were 2026-10-01 through 2026-10-14 and 2026-11-02 through 2026-11-13. Across both versions, 17 captures covered 51,373 rows of 27 columns. |
| Indicator | `AuctionTranslatorV2Indep` ([`AuctionTranslatorV2Indep.cs`](AuctionTranslatorV2Indep.cs), [`AuctionTranslatorIndep.cs`](AuctionTranslatorIndep.cs), [`AuctionTranslatorIndep.md`](AuctionTranslatorIndep.md)) | 2026-11-26, NT8.1.9.1. Both v2 NQ logs were byte-identical to the corresponding licensed logs, 2,746 rows each for 2026-10-01 through 2026-10-14 and 2026-11-02 through 2026-11-13. They are two of the 17 combined captures. Only v1 had the Tick 1000 and single-parameter probes. |

### Bar Frequency Curve

Measures whether consecutive tick-bar price changes tend to continue or reverse at eight bar sizes. It plots the scores, labels each scale and summarizes the regimes in a banner and footer.

- **What it computes:** No orders. Calculate=OnBarClose records the latest delivered close for each secondary series. TickSize1=50, TickSize2=100, TickSize3=200, TickSize4=300, TickSize5=500, TickSize6=750, TickSize7=1000 and TickSize8=1500 are trades per bar. At each scale compute Pearson correlation between successive close-to-close price changes across LookbackBars=100 adjacent pairs, requiring 102 closes. Raw magnitude < 0.03 is Weak / Flat. Other positive scores are Momentum and negative scores Mean Rev. Relabel the first qualifying trailing Momentum scale CROSSOVER and continue counting it as Momentum in the footer.
- **Settings:** A scale is undefined with insufficient history or zero variance in either lag vector. The banner waits for all eight. Crossover takes priority, otherwise five or more like directional labels yield a majority banner, else mixed. Display rounds to three decimals, midpoint away from zero. OverlayHeight=760 limits the display height. CsvLogPath=string.Empty disables diagnostic logging.
- **Documented set-up:** 24 NQ 12-26 five-minute charts, four days back per chart, US Central, last primary bar at 16:00. The capture scripts left the other Data Series fields untouched. Exact session-template selection not stated. Independent defaults and a separate CsvLogPath per date. Fill settings are inapplicable.
- **Needs:** Eight additional NinjaTrader tick-bar series on the chart instrument, tick history and the platform's SharpDX drawing facilities. The class calculates correlation directly.
- **Limits:** Screenshots establish only displayed precision. Raw licensed scores, exact-midpoint rounding, some threshold and crossover alternatives, chart drawing, colors, layout, live updates and alternate settings were not verified. The earlier screenshot's 1500-tick footer remains unexplained.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `ATSBarFrequencyCurveIndep.cs:15-95`, `ATSBarFrequencyCurveIndep.cs:104-188`, `ATSBarFrequencyCurveIndep.cs:191-234`, `ATSBarFrequencyCurveIndep.cs:255-310`, `ATSBarFrequencyCurveIndep.md:3-22`, `ATSBarFrequencyCurveIndep.md:31-46`, `ATSBarFrequencyCurveIndep.md:57-61`, `ATSBarFrequencyCurveIndep.md:80-111`, `WORKFLOW.md:125`, `replay/RESULTS.md:214`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Indicator | `ATSBarFrequencyCurveIndep` ([`ATSBarFrequencyCurveIndep.cs`](ATSBarFrequencyCurveIndep.cs), [`ATSBarFrequencyCurveIndep.md`](ATSBarFrequencyCurveIndep.md)) | 2026-11-26, NT8.1.9.1. On 24 chart end dates from 2025-12-31 through 2026-11-24, the independent historical_end rows matched licensed screenshots on all 192 three-decimal scores, 192 regime labels, 24 banners and 24 footers after the documented OCR corrections and text normalization. |

### DoubleStochasticsinput (the author's own open indicator)

Applies two stochastic normalizations with EMA smoothing and plots the resulting K line. It accepts either a price series or another indicator's output and places no orders.

- **What it computes:** No entry rule. On each OnBarUpdate, for a price input normalize Close over the Period=10 highest High and lowest Low. For any other input normalize that input over its own Period extrema. Clamp to 0–100, apply EMA(3), normalize that smoothed series over Period again, clamp to 0–100, then output its EMA(3) as K. The file does not explicitly set Calculate.
- **Settings:** Period has a minimum of 1. For an approximately zero range in either normalization, reuse that stage's previous value, or 50 on bar zero. IsSuspendedWhileInactive=true.
- **Documented set-up:** Standalone instrument, bar series, session template, clock and fill comparison not stated. Documented callers use it on RSS for Strategy 5 and 4455 and on provider daily prices for 120b and 120c.
- **Needs:** NinjaTrader EMA, MIN and MAX. The input may be a native price series or another numeric series.
- **Limits:** The source-file comparison establishes identity of the copied file. Strategy trade-list comparisons apply to their respective callers and setups.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `DoubleStochasticsinput.cs:1-3`, `DoubleStochasticsinput.cs:33-69`, `DoubleStochasticsinput.cs:72-108`, `Strategy45Indep.md:24-30`, `Strategy5EnhancedIndep.md:45-51`, `Strategy120bcIndep.md:9-17`, `WORKFLOW.md:135-142`.

**Versions**

| Version | Class and file | State |
|---|---|---|
| Indicator | `DoubleStochasticsinput` ([`DoubleStochasticsinput.cs`](DoubleStochasticsinput.cs), [`Strategy45Indep.md`](Strategy45Indep.md), [`Strategy5EnhancedIndep.md`](Strategy5EnhancedIndep.md)) | Original source provenance. The documents identify this file as a byte-identical copy of the author's open Strategy 5 archive member. No separate comparison against a licensed indicator is stated. |

## The author's open-source strategies

The author published 205 strategy classes as open source. They are on 101 pages, one for each strategy number, under [`catalogue/`](catalogue/README.md) with, for every class: its names and version, a description written from its source, the author's published figures (the simulated forward test and the rows of the author's result sheets), the back-test made here at the code defaults, and the state of its optimized version. Descriptions written: 205 of 205; optimized versions decided: 204. "Weak evidence" is the mark of the README of [`optimized-originals/`](optimized-originals/README.md): in at least half of the half/half splits of the search the set chosen on one half ranked in the lower half on the other, or the history is short. The optimized versions are copies in which the fixed numbers of the author's code become settings; a copy is used only after its trade list equals the author's class at the author's settings. The delivered class files are in [`optimized-originals/`](optimized-originals/README.md).

| Strategy | Class | Version | The author's forward test (best matching deployment) | Optimized version | Page |
|---|---|---|---|---|---|
| 0 | `Strategy0_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 0 A: -$7,560 in 111 days, Core | optimized settings, score 0.35 against -1.24 | [page](catalogue/strategy-0.md#strategy0_a_enhanced) |
| 0 | `Strategy0_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 0 B: -$1,870 in 113 days, Core | optimized settings, score -0.02 against -0.53; weak evidence | [page](catalogue/strategy-0.md#strategy0_b_enhanced) |
| 0 | `Strategy0` | the author's release | same number, deployment Strategy 0 B: -$1,870 in 113 days, Core | the author's settings stand (-0.12) | [page](catalogue/strategy-0.md#strategy0) |
| 00 | `Strategy3v2` | version 2 | no deployment | optimized settings, score -10.02 against -12.01 | [page](catalogue/strategy-00.md#strategy3v2) |
| 1 | `Strategy1` | the author's release | same number, deployment Strategy 1: -$3,020 in 113 days, Qualified | optimized settings, score 0.32 against -0.58 | [page](catalogue/strategy-1.md#strategy1) |
| 1 | `Strategy1_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 1: -$3,020 in 113 days, Qualified | optimized settings, score 0.84 against -0.03; weak evidence | [page](catalogue/strategy-1.md#strategy1_enhanced) |
| 2 | `Strategy2` | the author's release | same number, deployment Strategy 2 Enhanced: $26,605 in 88 days, Core | optimized settings, score 0.92 against 0.06; weak evidence | [page](catalogue/strategy-2.md#strategy2) |
| 3 | `Strategy3` | the author's release | same number, deployment Strategy 3 C: $92,135 in 68 days, Core | optimized settings, score 0.44 against -0.70 | [page](catalogue/strategy-3.md#strategy3) |
| 3 | `Strategy3_D_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment D | Strategy 3 D: $90,770 in 113 days, Core | optimized settings, score 0.89 against 0.15 | [page](catalogue/strategy-3.md#strategy3_d_enhanced) |
| 3 | `Strategy3_C_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment C | Strategy 3 C: $92,135 in 68 days, Core | optimized settings, score 1.12 against -1.33 | [page](catalogue/strategy-3.md#strategy3_c_enhanced) |
| 3 | `Strategy3_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 3 A: $22,710 in 114 days, Core | optimized settings, score 0.79 against -0.73 | [page](catalogue/strategy-3.md#strategy3_a_enhanced) |
| 3 | `Strategy3_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 3 B: -$10,844 in 114 days, Core | optimized settings, score 1.31 against 0.08 | [page](catalogue/strategy-3.md#strategy3_b_enhanced) |
| 5 | `Strategy5` | the author's release | same number, deployment Strategy 5 Enhanced: $8,590 in 113 days, Core | optimized settings, score 0.80 against -0.01 | [page](catalogue/strategy-5.md#strategy5) |
| 5 | `Strategy5_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 5 A: -$32,220 in 113 days, Core | optimized settings, score 0.84 against -0.79 | [page](catalogue/strategy-5.md#strategy5_a_enhanced) |
| 6 | `Strategy6_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 6 B: -$11,035 in 114 days, Core | optimized settings, score 0.76 against -0.27 | [page](catalogue/strategy-6.md#strategy6_b_enhanced) |
| 6 | `Strategy6_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 6 A: -$42,905 in 114 days, Core | optimized settings, score 0.43 against -0.35 | [page](catalogue/strategy-6.md#strategy6_a_enhanced) |
| 6 | `Strategy6` | the author's release | same number, deployment Strategy 6 B: -$11,035 in 114 days, Core | optimized settings, score 1.05 against 0.05 | [page](catalogue/strategy-6.md#strategy6) |
| 7 | `Strategy7202122` | the author's release | same number, deployment Strategy 7: $34,630 in 50 days, Core | optimized settings, score 0.49 against -0.25 | [page](catalogue/strategy-7.md#strategy7202122) |
| 8 | `Strategy8` | the author's release | same number, deployment Strategy 8: -$10,840 in 49 days, Core | optimized settings, score 0.51 against 0.25; weak evidence | [page](catalogue/strategy-8.md#strategy8) |
| 9 | `Strategy9` | the author's release | same number, deployment Strategy 9: $56,720 in 114 days, Core | optimized settings, score 0.99 against 0.10 | [page](catalogue/strategy-9.md#strategy9) |
| 9 | `Strategy9_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 9: $56,720 in 114 days, Core | optimized settings, score 1.05 against -0.30 | [page](catalogue/strategy-9.md#strategy9_enhanced) |
| 10 | `Strategy10` | the author's release | same number, deployment Strategy 10: -$67,160 in 50 days, Core | optimized settings, score 0.26 against -0.03 | [page](catalogue/strategy-10.md#strategy10) |
| 11 | `Strategy11` | the author's release | same number, deployment Strategy 11: -$72,110 in 49 days, Core | optimized settings, score 0.53 against 0.14; weak evidence | [page](catalogue/strategy-11.md#strategy11) |
| 12 | `Strategy12` | the author's release | same number, deployment Strategy 12: -$78,200 in 50 days, Core | optimized settings, score 0.09 against -0.26; weak evidence | [page](catalogue/strategy-12.md#strategy12) |
| 13 | `Strategy13` | the author's release | same number, deployment Strategy 13: -$52,065 in 49 days, Core | optimized settings, score 0.75 against 0.54 | [page](catalogue/strategy-13.md#strategy13) |
| 14 | `Strategy14_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 14 B: $36,588 in 113 days, Qualified | optimized settings, score 0.71 against -0.07 | [page](catalogue/strategy-14.md#strategy14_b_enhanced) |
| 14 | `Strategy14` | the author's release | same number, deployment Strategy 14 B: $36,588 in 113 days, Qualified | optimized settings, score 0.79 against 0.61; weak evidence | [page](catalogue/strategy-14.md#strategy14) |
| 14 | `Strategy14_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 14 A: $16,270 in 113 days, Qualified | optimized settings, score 0.73 against -0.67; weak evidence | [page](catalogue/strategy-14.md#strategy14_a_enhanced) |
| 15c | `Strategy15c_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 15 C: -$24,695 in 114 days, Observe | optimized settings, score 1.02 against 0.43 | [page](catalogue/strategy-15c.md#strategy15c_enhanced) |
| 23 | `Strategy23` | the author's release | same number, deployment Strategy 23: $1,890 in 48 days, Qualified | optimized settings, score 0.26 against -0.19; weak evidence | [page](catalogue/strategy-23.md#strategy23) |
| 24 | `Strategy24` | the author's release | same number, deployment Strategy 24: -$22,855 in 5 days, Observe | optimized settings, score 0.76 against 0.12; weak evidence | [page](catalogue/strategy-24.md#strategy24) |
| 25 | `Strategy25` | the author's release | same number, deployment Strategy 25: $3,140 in 4 days, Observe | optimized settings, score 0.69 against -0.17; weak evidence | [page](catalogue/strategy-25.md#strategy25) |
| 26 | `Strategy26` | the author's release | same number, deployment Strategy 26: -$8,780 in 4 days, Observe | optimized settings, score 0.89 against 0.08; weak evidence | [page](catalogue/strategy-26.md#strategy26) |
| 28 | `Strategy28` | the author's release | same number, deployment Strategy 28: $655 in 4 days, Observe | optimized settings, score 0.54 against 0.39 | [page](catalogue/strategy-28.md#strategy28) |
| 29 | `Strategy29` | the author's release | same number, deployment Strategy 29: $4,700 in 5 days, Observe | optimized settings, score 0.60 against 0.00 | [page](catalogue/strategy-29.md#strategy29) |
| 30 | `Strategy30` | the author's release | same number, deployment Strategy 30: -$1,740 in 4 days, Observe | optimized settings, score 0.92 against 0.04 | [page](catalogue/strategy-30.md#strategy30) |
| 31 | `Strategy31` | the author's release | same number, deployment Strategy 31: -$31,140 in 50 days, Core | optimized settings, score 0.34 against 0.08; weak evidence | [page](catalogue/strategy-31.md#strategy31) |
| 32 | `Strategy32` | the author's release | same number, deployment Strategy 32: -$11,770 in 49 days, Core | the author's settings stand (0.60) | [page](catalogue/strategy-32.md#strategy32) |
| 33 | `Strategy33` | the author's release | same number, deployment Strategy 33: -$485 in 4 days, Observe | optimized settings, score 0.49 against 0.02; weak evidence | [page](catalogue/strategy-33.md#strategy33) |
| 34 | `Strategy34` | the author's release | same number, deployment Strategy 34: -$485 in 4 days, Observe | optimized settings, score 0.83 against -0.11; weak evidence | [page](catalogue/strategy-34.md#strategy34) |
| 35 | `Strategy35` | the author's release | same number, deployment Strategy 35: -$485 in 4 days, Observe | optimized settings, score 0.46 against -0.11; weak evidence | [page](catalogue/strategy-35.md#strategy35) |
| 36 | `Strategy36` | the author's release | no deployment | optimized settings, score 0.38 against -0.23 | [page](catalogue/strategy-36.md#strategy36) |
| 37 | `Strategy37` | the author's release | same number, deployment Strategy 37: -$1,535 in 4 days, Observe | optimized settings, score -0.06 against -1.13; weak evidence | [page](catalogue/strategy-37.md#strategy37) |
| 38 | `Strategy38` | the author's release | same number, deployment Strategy 38: -$1,530 in 4 days, Observe | optimized settings, score 0.54 against 0.08; weak evidence | [page](catalogue/strategy-38.md#strategy38) |
| 39 | `Strategy39_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 39: -$7,362 in 113 days, Incubator | optimized settings, score 0.90 against 0.40 | [page](catalogue/strategy-39.md#strategy39_enhanced) |
| 39 | `Strategy39` | the author's release | same number, deployment Strategy 39: -$7,362 in 113 days, Incubator | optimized settings, score 0.83 against -0.00; weak evidence | [page](catalogue/strategy-39.md#strategy39) |
| 40 | `Strategy40` | the author's release | same number, deployment Strategy 40: $22,115 in 50 days, Core | optimized settings, score 1.27 against 0.13 | [page](catalogue/strategy-40.md#strategy40) |
| 40 | `Strategy40rev` | reversed version | same number, deployment Strategy 40: $22,115 in 50 days, Core | optimized settings, score 1.13 against 0.32 | [page](catalogue/strategy-40.md#strategy40rev) |
| 41 | `Strategy41a` | the author's release | same number, deployment Strategy 41: -$1,562 in 113 days, Observe | optimized settings, score 0.72 against -0.06 | [page](catalogue/strategy-41.md#strategy41a) |
| 41 | `Strategy41` | the author's release | same number, deployment Strategy 41: -$1,562 in 113 days, Observe | optimized settings, score 0.59 against -0.11; weak evidence | [page](catalogue/strategy-41.md#strategy41) |
| 41 | `Strategy41_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 41: -$1,562 in 113 days, Observe | optimized settings, score 0.34 against -0.66 | [page](catalogue/strategy-41.md#strategy41_enhanced) |
| 42 | `Strategy42_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 42 A: $8,570 in 112 days, Qualified | optimized settings, score 0.92 against 0.01; weak evidence | [page](catalogue/strategy-42.md#strategy42_a_enhanced) |
| 42 | `Strategy42` | the author's release | same number, deployment Strategy 42 A: $8,570 in 112 days, Qualified | optimized settings, score 0.83 against 0.09; weak evidence | [page](catalogue/strategy-42.md#strategy42) |
| 42 | `Strategy42_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 42 B: $5,238 in 113 days, Qualified | optimized settings, score 0.22 against -0.14; weak evidence | [page](catalogue/strategy-42.md#strategy42_b_enhanced) |
| 43 | `Strategy43` | the author's release | same number, deployment Strategy 43: $8,205 in 49 days, Core | optimized settings, score 0.91 against 0.24 | [page](catalogue/strategy-43.md#strategy43) |
| 44 | `Strategy44_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 44: -$25,880 in 112 days, Qualified | optimized settings, score 0.65 against -0.61 | [page](catalogue/strategy-44.md#strategy44_enhanced) |
| 45 | `Strategy45` | the author's release | no deployment | optimized settings, score 0.78 against 0.64; weak evidence | [page](catalogue/strategy-45.md#strategy45) |
| 46 | `Strategy46` | the author's release | no deployment | optimized settings, score 0.22 against 0.13 | [page](catalogue/strategy-46.md#strategy46) |
| 46 | `Strategy46c` | the author's release | no deployment | optimized settings, score 0.47 against 0.25 | [page](catalogue/strategy-46.md#strategy46c) |
| 46 | `Strategy46e` | the author's release | no deployment | optimized settings, score 0.16 against 0.10; weak evidence | [page](catalogue/strategy-46.md#strategy46e) |
| 47 | `Strategy47_C_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment C | Strategy 47 C: -$5,100 in 114 days, Observe | optimized settings, score 0.40 against 0.30 | [page](catalogue/strategy-47.md#strategy47_c_enhanced) |
| 47 | `Strategy47_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 47 A: $3,470 in 113 days, Qualified | optimized settings, score -0.29 against -0.58; weak evidence | [page](catalogue/strategy-47.md#strategy47_a_enhanced) |
| 47 | `Strategy47` | the author's release | same number, deployment Strategy 47 A: $3,470 in 113 days, Qualified | optimized settings, score 0.73 against -0.04 | [page](catalogue/strategy-47.md#strategy47) |
| 47 | `Strategy47_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 47 B: -$450 in 104 days, Incubator | the author's settings stand (-0.12) | [page](catalogue/strategy-47.md#strategy47_b_enhanced) |
| 48 | `Strategy48` | the author's release | same number, deployment Strategy 48: $16,265 in 41 days, Incubator | optimized settings, score -0.13 against -1.68; weak evidence | [page](catalogue/strategy-48.md#strategy48) |
| 48 | `Strategy48c` | the author's release | same number, deployment Strategy 48: $16,265 in 41 days, Incubator | optimized settings, score 0.07 against -1.68; weak evidence | [page](catalogue/strategy-48.md#strategy48c) |
| 48 | `Strategy48d` | the author's release | same number, deployment Strategy 48: $16,265 in 41 days, Incubator | optimized settings, score -0.02 against -0.44 | [page](catalogue/strategy-48.md#strategy48d) |
| 48 | `Strategy48a` | the author's release | same number, deployment Strategy 48: $16,265 in 41 days, Incubator | optimized settings, score -0.02 against -0.44 | [page](catalogue/strategy-48.md#strategy48a) |
| 49 | `Strategy49` | the author's release | same number, deployment Strategy 49 A: -$2,438 in 111 days, Observe | optimized settings, score 0.43 against 0.11 | [page](catalogue/strategy-49.md#strategy49) |
| 49 | `Strategy49_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 49 A: -$2,438 in 111 days, Observe | optimized settings, score 0.74 against 0.25 | [page](catalogue/strategy-49.md#strategy49_a_enhanced) |
| 49 | `Strategy49_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 49 B: -$2,969 in 113 days, Qualified | optimized settings, score -0.18 against -1.01 | [page](catalogue/strategy-49.md#strategy49_b_enhanced) |
| 50 | `Strategy50c1` | the author's release | no deployment | optimized settings, score 1.02 against 0.35; weak evidence | [page](catalogue/strategy-50.md#strategy50c1) |
| 50 | `Strategy50g1` | the author's release | no deployment | optimized settings, score 0.35 against -0.64; weak evidence | [page](catalogue/strategy-50.md#strategy50g1) |
| 50 | `Strategy50i` | the author's release | no deployment | optimized settings, score 0.43 against -0.05; weak evidence | [page](catalogue/strategy-50.md#strategy50i) |
| 50 | `Strategy50d` | the author's release | no deployment | optimized settings, score 0.83 against 0.22; weak evidence | [page](catalogue/strategy-50.md#strategy50d) |
| 50 | `Strategy50a1` | the author's release | no deployment | optimized settings, score 0.74 against -0.15 | [page](catalogue/strategy-50.md#strategy50a1) |
| 50 | `Strategy50` | the author's release | no deployment | optimized settings, score 0.71 against -0.02 | [page](catalogue/strategy-50.md#strategy50) |
| 50 | `Strategy50c1rev` | reversed version | no deployment | optimized settings, score -0.10 against -0.57 | [page](catalogue/strategy-50.md#strategy50c1rev) |
| 50 | `Strategy50f1` | the author's release | no deployment | optimized settings, score 0.85 against -0.47 | [page](catalogue/strategy-50.md#strategy50f1) |
| 51 | `Strategy51` | the author's release | no deployment | optimized settings, score 0.96 against 0.37 | [page](catalogue/strategy-51.md#strategy51) |
| 52 | `Strategy52aRevised` | the author's release | same number, deployment Strategy 52: -$42,175 in 50 days, Core | optimized settings, score 0.82 against 0.26 | [page](catalogue/strategy-52.md#strategy52arevised) |
| 53 | `Strategy53` | the author's release | same number, deployment Strategy 53: -$29,555 in 50 days, Core | optimized settings, score 0.86 against 0.29 | [page](catalogue/strategy-53.md#strategy53) |
| 54 | `Strategy54_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | same number, deployment Strategy 54 A: -$9,255 in 113 days, Core | optimized settings, score 0.75 against -1.01 | [page](catalogue/strategy-54.md#strategy54_enhanced) |
| 56 | `Strategy56` | the author's release | same number, deployment Strategy 56: -$15,310 in 49 days, Core | optimized settings, score 0.75 against 0.09; weak evidence | [page](catalogue/strategy-56.md#strategy56) |
| 56 | `Strategy56c` | the author's release | same number, deployment Strategy 56: -$15,310 in 49 days, Core | optimized settings, score 0.31 against -0.42; weak evidence | [page](catalogue/strategy-56.md#strategy56c) |
| 57 | `Strategy57` | the author's release | same number, deployment Strategy 57: -$10,375 in 49 days, Incubator | optimized settings, score 1.02 against 0.57; weak evidence | [page](catalogue/strategy-57.md#strategy57) |
| 58 | `Blockbaby2` | the author's release | no deployment | optimized settings, score -0.26 against -0.61 | [page](catalogue/strategy-58.md#blockbaby2) |
| 59 | `Strategy59` | the author's release | same number, deployment Strategy 59: $15,170 in 2 days, Observe | optimized settings, score 0.53 against -0.11 | [page](catalogue/strategy-59.md#strategy59) |
| 60 | `Strategy60` | the author's release | no deployment | optimized settings, score 0.96 against -0.04 | [page](catalogue/strategy-60.md#strategy60) |
| 61 | `Strategy61b` | the author's release | same number, deployment Strategy 61: -$4,910 in 40 days, Observe | optimized settings, score 1.22 against 0.47 | [page](catalogue/strategy-61.md#strategy61b) |
| 61 | `Strategy61a` | the author's release | same number, deployment Strategy 61: -$4,910 in 40 days, Observe | the author's settings stand (0.60) | [page](catalogue/strategy-61.md#strategy61a) |
| 61 | `Strategy61d` | the author's release | same number, deployment Strategy 61: -$4,910 in 40 days, Observe | optimized settings, score 0.55 against -0.24 | [page](catalogue/strategy-61.md#strategy61d) |
| 62 | `Strategy62` | the author's release | same number, deployment Strategy 62: $19,610 in 50 days, Core | optimized settings, score 0.84 against -0.87 | [page](catalogue/strategy-62.md#strategy62) |
| 62 | `Strategy62a` | the author's release | same number, deployment Strategy 62: $19,610 in 50 days, Core | optimized settings, score 0.45 against -0.07 | [page](catalogue/strategy-62.md#strategy62a) |
| 63 | `Strategy63e` | the author's release | no deployment | optimized settings, score 0.67 against -0.20; weak evidence | [page](catalogue/strategy-63.md#strategy63e) |
| 63 | `Strategy63a` | the author's release | no deployment | optimized settings, score 0.57 against 0.26; weak evidence | [page](catalogue/strategy-63.md#strategy63a) |
| 63 | `Strategy63f` | the author's release | no deployment | optimized settings, score 0.68 against -0.23 | [page](catalogue/strategy-63.md#strategy63f) |
| 63 | `Strategy63b` | the author's release | no deployment | optimized settings, score 0.79 against 0.16; weak evidence | [page](catalogue/strategy-63.md#strategy63b) |
| 63 | `Strategy63d` | the author's release | no deployment | optimized settings, score 0.84 against 0.09; weak evidence | [page](catalogue/strategy-63.md#strategy63d) |
| 63 | `Strategy63g` | the author's release | no deployment | optimized settings, score 1.38 against 0.36; weak evidence | [page](catalogue/strategy-63.md#strategy63g) |
| 63 | `Strategy63h` | the author's release | no deployment | the author's settings stand (0.57) | [page](catalogue/strategy-63.md#strategy63h) |
| 63 | `Strategy63c` | the author's release | no deployment | optimized settings, score 1.19 against -0.15 | [page](catalogue/strategy-63.md#strategy63c) |
| 64 | `Strategy64c` | the author's release | same number, deployment Strategy 64 A: -$14,895 in 27 days, Qualified | optimized settings, score 0.52 against -0.28; weak evidence | [page](catalogue/strategy-64.md#strategy64c) |
| 64 | `Strategy64b` | the author's release | same number, deployment Strategy 64 A: -$14,895 in 27 days, Qualified | the author's settings stand (0.00) | [page](catalogue/strategy-64.md#strategy64b) |
| 64 | `Strategy60a` | the author's release | same number, deployment Strategy 64 A: -$14,895 in 27 days, Qualified | optimized settings, score 0.50 against -0.17 | [page](catalogue/strategy-64.md#strategy60a) |
| 65 | `Strategy65rev` | reversed version | same number, deployment Strategy 65: $1,405 in 4 days, Observe | optimized settings, score 0.16 against -0.80; weak evidence | [page](catalogue/strategy-65.md#strategy65rev) |
| 65 | `Strategy65` | the author's release | same number, deployment Strategy 65: $1,405 in 4 days, Observe | optimized settings, score 0.02 against -0.31; weak evidence | [page](catalogue/strategy-65.md#strategy65) |
| 66 | `Strategy66a` | the author's release | no deployment | optimized settings, score 1.07 against 0.53; weak evidence | [page](catalogue/strategy-66.md#strategy66a) |
| 66 | `Strategy66b` | the author's release | no deployment | optimized settings, score 0.76 against 0.23; weak evidence | [page](catalogue/strategy-66.md#strategy66b) |
| 66 | `Strategy66` | the author's release | no deployment | optimized settings, score 1.21 against 0.09; weak evidence | [page](catalogue/strategy-66.md#strategy66) |
| 67 | `Strategy67min16` | the author's release | same number, deployment Strategy 67: -$55,140 in 46 days, Core | optimized settings, score 1.02 against -0.42 | [page](catalogue/strategy-67.md#strategy67min16) |
| 67 | `Strategy67min15` | the author's release | same number, deployment Strategy 67: -$55,140 in 46 days, Core | optimized settings, score 0.74 against -0.83 | [page](catalogue/strategy-67.md#strategy67min15) |
| 67 | `Strategy67min14` | the author's release | same number, deployment Strategy 67: -$55,140 in 46 days, Core | optimized settings, score 0.97 against 0.79 | [page](catalogue/strategy-67.md#strategy67min14) |
| 67 | `Strategy67min13` | the author's release | same number, deployment Strategy 67: -$55,140 in 46 days, Core | optimized settings, score -1.13 against -6.15 | [page](catalogue/strategy-67.md#strategy67min13) |
| 67 | `Strategy67min12` | the author's release | same number, deployment Strategy 67: -$55,140 in 46 days, Core | optimized settings, score 0.66 against -0.39; weak evidence | [page](catalogue/strategy-67.md#strategy67min12) |
| 67 | `Strategy67min17` | the author's release | same number, deployment Strategy 67: -$55,140 in 46 days, Core | optimized settings, score 0.76 against -0.27 | [page](catalogue/strategy-67.md#strategy67min17) |
| 68 | `Strategy2v2` | version 2 | no deployment | optimized settings, score 0.77 against -0.28; weak evidence | [page](catalogue/strategy-68.md#strategy2v2) |
| 69 | `Strategy69` | the author's release | same number, deployment Strategy 69: -$4,845 in 50 days, Core | optimized settings, score 0.43 against -0.12; weak evidence | [page](catalogue/strategy-69.md#strategy69) |
| 69 | `Strategy69a` | the author's release | same number, deployment Strategy 69: -$4,845 in 50 days, Core | optimized settings, score 0.54 against -0.10; weak evidence | [page](catalogue/strategy-69.md#strategy69a) |
| 69 | `Strategy69v2` | version 2 | same number, deployment Strategy 69: -$4,845 in 50 days, Core | optimized settings, score 0.24 against -0.03 | [page](catalogue/strategy-69.md#strategy69v2) |
| 70 | `AutoStrategy` | the author's release | no deployment | optimized settings, score 0.94 against 0.58; weak evidence | [page](catalogue/strategy-70.md#autostrategy) |
| 70 | `AutoStrategy63` | the author's release | no deployment | optimized chart period, score 0.02 against -0.05 | [page](catalogue/strategy-70.md#autostrategy63) |
| 70 | `AutoStrategy67` | the author's release | no deployment | optimized settings, score 0.39 against 0.34; weak evidence | [page](catalogue/strategy-70.md#autostrategy67) |
| 70 | `AutoStrategy72` | the author's release | no deployment | optimized settings, score 0.64 against 0.05 | [page](catalogue/strategy-70.md#autostrategy72) |
| 70 | `AutoStrategy33` | the author's release | no deployment | optimized settings, score 0.70 against -0.19; weak evidence | [page](catalogue/strategy-70.md#autostrategy33) |
| 70 | `AutoStrategy47` | the author's release | Auto Strategy 47: $22,910 in 112 days, Core | the author's settings stand (0.00) | [page](catalogue/strategy-70.md#autostrategy47) |
| 70 | `AutoStrategy55` | the author's release | no deployment | optimized settings, score 0.87 against 0.26 | [page](catalogue/strategy-70.md#autostrategy55) |
| 71 | `Strategy71Energy` | the author's release | no deployment | optimized settings, score 1.75 against 0.47; weak evidence | [page](catalogue/strategy-71.md#strategy71energy) |
| 71 | `Strategy71Metals` | the author's release | no deployment | optimized settings, score 1.46 against -0.33; weak evidence | [page](catalogue/strategy-71.md#strategy71metals) |
| 71 | `Strategy71Equities` | the author's release | no deployment | optimized settings, score 1.06 against -0.02; weak evidence | [page](catalogue/strategy-71.md#strategy71equities) |
| 72 | `Strategy72Equities` | the author's release | same number, deployment Strategy 72 Equities: -$1,838 in 111 days, Incubator | optimized settings, score 1.02 against 0.38; weak evidence | [page](catalogue/strategy-72.md#strategy72equities) |
| 73 | `Strategy732019to2020` | the author's release | no deployment | optimized settings, score 0.38 against 0.35; weak evidence | [page](catalogue/strategy-73.md#strategy732019to2020) |
| 73 | `Strategy732023to2024v3` | version 3 | no deployment | optimized settings, score 0.17 against -0.05; weak evidence | [page](catalogue/strategy-73.md#strategy732023to2024v3) |
| 73 | `Strategy732023to2024` | the author's release | no deployment | optimized settings, score -0.04 against -0.17; weak evidence | [page](catalogue/strategy-73.md#strategy732023to2024) |
| 74 | `Strategy74` | the author's release | same number, deployment Strategy 74: $640 in 4 days, Observe | optimized settings, score 0.21 against -0.14; weak evidence | [page](catalogue/strategy-74.md#strategy74) |
| 75 | `AutoStrategy77` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 1.37 against 0.69 | [page](catalogue/strategy-75.md#autostrategy77) |
| 75 | `AIStrategy9LongandShort` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 0.92 against 0.50 | [page](catalogue/strategy-75.md#aistrategy9longandshort) |
| 75 | `AutoStrategy83` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 1.10 against -0.36 | [page](catalogue/strategy-75.md#autostrategy83) |
| 75 | `AutoStrategy78` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 0.57 against 0.31 | [page](catalogue/strategy-75.md#autostrategy78) |
| 75 | `AutoStrategy81` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 0.49 against -0.14 | [page](catalogue/strategy-75.md#autostrategy81) |
| 75 | `AutoStrategy76` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 0.40 against 0.17; weak evidence | [page](catalogue/strategy-75.md#autostrategy76) |
| 75 | `AutoStrategy88` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 0.46 against 0.10 | [page](catalogue/strategy-75.md#autostrategy88) |
| 75 | `AutoStrategy90` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 0.26 against -0.04 | [page](catalogue/strategy-75.md#autostrategy90) |
| 75 | `AutoStrategy92` | the author's release | same number, deployment Strategy 75: -$149,335 in 49 days, Core | optimized settings, score 0.36 against 0.11 | [page](catalogue/strategy-75.md#autostrategy92) |
| 76 | `Strategy76` | the author's release | no deployment | optimized settings, score 1.00 against 0.30; weak evidence | [page](catalogue/strategy-76.md#strategy76) |
| 77c | `Strategy77c_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | no deployment | optimized settings, score 0.89 against 0.09; weak evidence | [page](catalogue/strategy-77c.md#strategy77c_b_enhanced) |
| 77c | `Strategy77c_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | no deployment | optimized settings, score 0.62 against 0.00; weak evidence | [page](catalogue/strategy-77c.md#strategy77c_a_enhanced) |
| 78 | `Strategy78scalper2` | the author's release | same number, deployment Strategy 78 A: $475 in 111 days, Core | optimized settings, score 0.12 against -0.68 | [page](catalogue/strategy-78.md#strategy78scalper2) |
| 78 | `Strategy78c1unlocked` | the author's release | same number, deployment Strategy 78 A: $475 in 111 days, Core | optimized settings, score 0.74 against -0.23 | [page](catalogue/strategy-78.md#strategy78c1unlocked) |
| 79 | `Strategy79` | the author's release | same number, deployment Strategy 79 — Reversed: -$15,795 in 5 days, Incubator | optimized settings, score 0.30 against -0.63 | [page](catalogue/strategy-79.md#strategy79) |
| 81 | `AutoStrategy93` | the author's release | same number, deployment Strategy 81: $1,495 in 39 days, Incubator | optimized settings, score 1.05 against 0.15 | [page](catalogue/strategy-81.md#autostrategy93) |
| 81 | `AutoStrategy98` | the author's release | same number, deployment Strategy 81: $1,495 in 39 days, Incubator | optimized settings, score 1.08 against -0.22 | [page](catalogue/strategy-81.md#autostrategy98) |
| 81 | `AutoStrategy79` | the author's release | same number, deployment Strategy 81: $1,495 in 39 days, Incubator | optimized settings, score 0.25 against -0.16 | [page](catalogue/strategy-81.md#autostrategy79) |
| 81 | `AutoStrategy97` | the author's release | same number, deployment Strategy 81: $1,495 in 39 days, Incubator | optimized settings, score 0.33 against -0.06; weak evidence | [page](catalogue/strategy-81.md#autostrategy97) |
| 81 | `AutoStrategy101` | the author's release | same number, deployment Strategy 81: $1,495 in 39 days, Incubator | optimized settings, score 0.78 against 0.05; weak evidence | [page](catalogue/strategy-81.md#autostrategy101) |
| 81 | `AutoStrategy94` | the author's release | same number, deployment Strategy 81: $1,495 in 39 days, Incubator | optimized settings, score 0.10 against -0.46 | [page](catalogue/strategy-81.md#autostrategy94) |
| 81 | `Strategy81Long` | the author's release | same number, deployment Strategy 81: $1,495 in 39 days, Incubator | optimized settings, score 0.85 against -0.23; weak evidence | [page](catalogue/strategy-81.md#strategy81long) |
| 82 | `Strategy82` | the author's release | same number, deployment Strategy 82 Short: -$350 in 111 days, Incubator | optimized settings, score 0.92 against -0.11 | [page](catalogue/strategy-82.md#strategy82) |
| 83 | `Strategy83b` | the author's release | no deployment | optimized settings, score 0.99 against 0.79; weak evidence | [page](catalogue/strategy-83.md#strategy83b) |
| 84 | `Strategy84filter` | the author's release | no deployment | optimized settings, score 0.89 against 0.53 | [page](catalogue/strategy-84.md#strategy84filter) |
| 85 | `Strategy85v3` | version 3 | same number, deployment Strategy 85: $34,845 in 44 days, Incubator | optimized settings, score 0.10 against -1.81; weak evidence; its signal is an artifact of back-adjusted prices (page) | [page](catalogue/strategy-85.md#strategy85v3) |
| 86 | `ContinuationStrategy` | the author's release | no deployment | optimized settings, score -0.42 against -1.33; weak evidence | [page](catalogue/strategy-86.md#continuationstrategy) |
| 86 | `WyckoffStrategy` | the author's release | no deployment | optimized settings, score -0.07 against -1.45 | [page](catalogue/strategy-86.md#wyckoffstrategy) |
| 86 | `LivermoreStrategy` | the author's release | no deployment | the author's settings stand (-3.42) | [page](catalogue/strategy-86.md#livermorestrategy) |
| 87 | `Strategy87` | the author's release | same number, deployment Strategy 87: $540 in 49 days, Observe | the author's settings stand (0.70) | [page](catalogue/strategy-87.md#strategy87) |
| 88 | `VWAPROC_ADXStrategy` | the author's release | no deployment | the author's settings stand (-1.05) | [page](catalogue/strategy-88.md#vwaproc_adxstrategy) |
| 89 | `Strategy89` | the author's release | same number, deployment Strategy 89: -$30,770 in 114 days, Core | the author's settings stand (0.10); weak evidence | [page](catalogue/strategy-89.md#strategy89) |
| 89 | `Strategy89_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 89: -$30,770 in 114 days, Core | optimized settings, score 0.54 against -0.27; weak evidence | [page](catalogue/strategy-89.md#strategy89_enhanced) |
| 90 | `Strategy90` | the author's release | same number, deployment Strategy 90 V3: -$27,925 in 111 days, Core | optimized settings, score 0.29 against -0.21 | [page](catalogue/strategy-90.md#strategy90) |
| 91 | `Strategy91` | the author's release | no deployment | optimized settings, score 0.51 against 0.49 | [page](catalogue/strategy-91.md#strategy91) |
| 92 | `Strategy92` | the author's release | no deployment | optimized settings, score 0.08 against -0.50; weak evidence | [page](catalogue/strategy-92.md#strategy92) |
| 93 | `Strategy93` | the author's release | same number, deployment Strategy 93: $58,240 in 44 days, Incubator | optimized settings, score 0.50 against -0.44; weak evidence | [page](catalogue/strategy-93.md#strategy93) |
| 94 | `Strategy94v2` | version 2 | same number, deployment Strategy 94: -$22,995 in 114 days, Core | optimized settings, score -0.39 against -0.96 | [page](catalogue/strategy-94.md#strategy94v2) |
| 94 | `Strategy94v3` | version 3 | same number, deployment Strategy 94: -$22,995 in 114 days, Core | optimized settings, score 0.80 against -1.04 | [page](catalogue/strategy-94.md#strategy94v3) |
| 94 | `Strategy94` | the author's release | same number, deployment Strategy 94: -$22,995 in 114 days, Core | optimized settings, score 1.08 against -1.00 | [page](catalogue/strategy-94.md#strategy94) |
| 94 | `Strategy94_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 94: -$22,995 in 114 days, Core | optimized settings, score 0.53 against 0.13 | [page](catalogue/strategy-94.md#strategy94_enhanced) |
| 95 | `Strategy95` | the author's release | same number, deployment Strategy 95: $19,330 in 49 days, Incubator | optimized settings, score 1.18 against 0.29 | [page](catalogue/strategy-95.md#strategy95) |
| 96 | `Strategy96NQ` | the author's release | same number, deployment Strategy 96: $18,690 in 12 days, Incubator | the study's one-contract reference settings stand (0.38) | [page](catalogue/strategy-96.md#strategy96nq) |
| 99 | `AutoStrategy99_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | same number, deployment Strategy 99: $4,560 in 95 days, Incubator | optimized settings, score 0.42 against -0.39 | [page](catalogue/strategy-99.md#autostrategy99_enhanced) |
| 100 | `Strategy100` | the author's release | no deployment | optimized settings, score 0.81 against -4.91 | [page](catalogue/strategy-100.md#strategy100) |
| 101 | `Claude37` | the author's release | same number, deployment Strategy 101 V3: -$1,260 in 113 days, Observe | optimized settings, score 0.81 against -1.00 | [page](catalogue/strategy-101.md#claude37) |
| 101 | `OpenAI04Reversed` | reversed version | same number, deployment Strategy 101 V3: -$1,260 in 113 days, Observe | optimized settings, score 0.19 against -0.28 | [page](catalogue/strategy-101.md#openai04reversed) |
| 101 | `Strategy101` | the author's release | same number, deployment Strategy 101 V3: -$1,260 in 113 days, Observe | optimized settings, score -1.90 against -3.28 | [page](catalogue/strategy-101.md#strategy101) |
| 101 | `GROK3` | the author's release | same number, deployment Strategy 101 V3: -$1,260 in 113 days, Observe | optimized settings, score 0.25 against -1.76 | [page](catalogue/strategy-101.md#grok3) |
| 101 | `Manus` | the author's release | same number, deployment Strategy 101 V3: -$1,260 in 113 days, Observe | optimized settings, score 0.71 against -0.46 | [page](catalogue/strategy-101.md#manus) |
| 101 | `OpenAI03` | the author's release | same number, deployment Strategy 101 V3: -$1,260 in 113 days, Observe | optimized settings, score -0.02 against -0.19; the ES runs set `RiskPerTrade=15`, which the rules never read (page) | [page](catalogue/strategy-101.md#openai03) |
| 102 | `CHAuthorityVWAP_Simple_Fixed` | the author's release | same number, deployment Strategy 102: $2,805 in 48 days, Observe | optimized settings, score 0.87 against 0.10; weak evidence | [page](catalogue/strategy-102.md#chauthorityvwap_simple_fixed) |
| 102 | `CHAuthorityVWAP_Retest_v2` | version 2 | same number, deployment Strategy 102: $2,805 in 48 days, Observe | optimized settings, score -0.56 against -6.16 | [page](catalogue/strategy-102.md#chauthorityvwap_retest_v2) |
| 102 | `CHAuthorityVWAP_Touch` | the author's release | same number, deployment Strategy 102: $2,805 in 48 days, Observe | optimized settings, score 0.23 against -2.24; weak evidence | [page](catalogue/strategy-102.md#chauthorityvwap_touch) |
| 103 | `Strategy103TheDog` | the author's release | same number, deployment Strategy 103: $5,060 in 50 days, Qualified | optimized settings, score -1.91 against -2.71 | [page](catalogue/strategy-103.md#strategy103thedog) |
| 104 | `Strategy104_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4) | Strategy 104: -$30,005 in 113 days, Core | optimized settings, score -0.11 against -1.18; weak evidence | [page](catalogue/strategy-104.md#strategy104_enhanced) |
| 104 | `Strategy104DualHMM` | the author's release | same number, deployment Strategy 104: -$30,005 in 113 days, Core | the study's one-contract reference settings stand (-0.26) | [page](catalogue/strategy-104.md#strategy104dualhmm) |
| 105 | `Strategy105TheCat` | the author's release | same number, deployment Strategy 105: $36,720 in 50 days, Core | the study's one-contract reference settings stand (-2.23) | [page](catalogue/strategy-105.md#strategy105thecat) |
| 106 | `Strategy106_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 106 A: -$12,629 in 114 days, Core | optimized settings, score 0.42 against -0.59 | [page](catalogue/strategy-106.md#strategy106_a_enhanced) |
| 106 | `Strategy106_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 106 B: -$1,564 in 114 days, Core | optimized settings, score -0.47 against -2.55 | [page](catalogue/strategy-106.md#strategy106_b_enhanced) |
| 106 | `Strategy106` | the author's release | same number, deployment Strategy 106 B: -$1,564 in 114 days, Core | optimized settings, score -3.80 against -7.51 | [page](catalogue/strategy-106.md#strategy106) |
| 108 | `Strategy108v2_A_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment A | Strategy 108 v2 A: $41,080 in 113 days, Core | optimized settings, score 0.09 against -0.42 | [page](catalogue/strategy-108.md#strategy108v2_a_enhanced) |
| 108 | `Strategy108v2_B_Enhanced` | "Enhanced" build of the author's 2026 forward-test package (v4), deployment B | Strategy 108 v2 B: $28,455 in 113 days, Core | the author's settings stand (0.06) | [page](catalogue/strategy-108.md#strategy108v2_b_enhanced) |
| 108 | `Strategy108` | the author's release | same number, deployment Strategy 108 v2 A: $41,080 in 113 days, Core | optimized settings, score -0.75 against -1.68 | [page](catalogue/strategy-108.md#strategy108) |
| 251 | `Strategy251` | the author's release | same number, deployment Strategy 251: -$6,455 in 46 days, Core | optimized settings, score -0.56 against -2.27; weak evidence | [page](catalogue/strategy-251.md#strategy251) |
| 252 | `Strategy252` | the author's release | no deployment | optimized settings, score -0.33 against -2.82; weak evidence | [page](catalogue/strategy-252.md#strategy252) |
| 253 | `Strategy253` | the author's release | no deployment | optimized settings, score 1.08 against 0.14; weak evidence | [page](catalogue/strategy-253.md#strategy253) |
| AI-6 | `AIStrategy6ShortandLong` | the author's release | no deployment | optimized settings, score 0.14 against -0.77 | [page](catalogue/strategy-AI-6.md#aistrategy6shortandlong) |
| unnumbered | `Stddev` | the author's release | no deployment | optimized settings, score 0.53 against -2.64 | [page](catalogue/strategy-unnumbered.md#stddev) |
| unnumbered | `ShowcaseFeed` | the author's release | no deployment | none (sends no orders) | [page](catalogue/strategy-unnumbered.md#showcasefeed) |

The forward-test column is the author's simulation on live data before costs, saved 2026-11-17; where the class is not a forward-test build of that name, it is the best deployment of the same strategy number (marked "same number"); a class named `AutoStrategy<n>` is first matched to the "Auto Strategy <n>" rows of the same AI Generate number, then to its strategy number. The score of an optimized version here is the mean over NQ, MNQ, ES and MES, as in [`optimized-originals/`](optimized-originals/README.md) (the replicas above are scored over NQ and ES). The classes are worked in descending order of the net Sharpe ratio of an earlier back-test study of this archive (Strategy 57 first), which is not the order of the author's forward test; `ShowcaseFeed` sends no orders and is left out. `Strategy93`, a standalone download that the first inventory (built from the packages) missed, was found on 2026-12-02. Its study chose `s2` and the delivered class matched its NQ and ES trade lists that day. Not in the study: the three portfolio managers of the archive (`PortfolioManager_Hadiya_v24_LIC`, `_v25_LIC`, `_v26_LIC`, licensed source): they copy and filter the trades of other strategies running on an account, so a back-test gives them nothing to act on, and the owner chose on 2026-11-26 to leave portfolio managers out.

### Author's NQ feed for Strategies 24 and 45

- [`Strategy24OptimizedNQFeed.cs`](optimized-originals/Strategy24OptimizedNQFeed.cs). F on NQ, MNQ, ES, MES (chart / author’s NQ). Defaults: the author's settings (with the NQ feed F 0.52 against 0.51 at the delivered settings; the owner's choice of 2026-12-02).
  - Delivered settings 0.76 / 0.51. [Strategy 24 market rows in the README](optimized-originals/README.md#strategy-24-with-the-authors-nq-feed)
  - Reference set-up 0.12 / 0.52. [Strategy 24 market rows in the README](optimized-originals/README.md#strategy-24-with-the-authors-nq-feed)

- [`Strategy45OptimizedNQFeed.cs`](optimized-originals/Strategy45OptimizedNQFeed.cs). F on NQ, MNQ, ES, MES (chart / author’s NQ). Defaults: the author's settings (with the NQ feed F 1.10 against 0.14 at the delivered settings; the owner's choice of 2026-12-02).
  - Delivered settings 0.78 / 0.14. [Strategy 45 market rows in the README](optimized-originals/README.md#strategy-45-with-the-authors-nq-feed)
  - Reference set-up 0.64 / 1.10. [Strategy 45 market rows in the README](optimized-originals/README.md#strategy-45-with-the-authors-nq-feed)

## Where the figures come from

- **Runs.** NinjaTrader 8.1.9.1 Strategy Analyzer on the test machine, 2019-01-02 (or the instrument's first day of history) to 2026-11-13, one contract. The figures after costs use runs with fills on one-minute bars and the study's per-fill cost model; the line "The replica itself" uses the replica's own run with standard fills, before costs.
- **Replica against licensed build.** [`replay/RESULTS.md`](replay/RESULTS.md) is the record of every comparison; [`WORKFLOW.md`](WORKFLOW.md) says what "key-free" means here and what was and was not done with the licensed builds.
- **Optimized against replica.** [`optimized/README.md`](optimized/README.md) has the method, every candidate, the tests of each choice, the capacity estimates and the list of decisions made without asking.
- **What is in git.** By this repository's ignore rule for `independent-strategies/`, git holds the `.cs`, `.md` and `.py` files. The run folders, trade lists and study data the figures were computed from are generated data and stay on the machine that made them.
- **Licence.** The folder's [`LICENSE`](LICENSE) is the BSD Zero Clause licence; `SessionPfeMomentum.md` applies it to that class, and the other classes' documents do not state a licence. `DoubleStochasticsinput.cs` is the author's own open file, kept beside the classes that call it.
