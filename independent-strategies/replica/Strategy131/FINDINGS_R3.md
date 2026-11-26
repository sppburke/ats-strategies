# Strategy 131 Round 3 findings

> **Superseded (2026-11-26).** Round 4 recovered the entry rule, and its class reproduces the keyed build at the recorded settings: [Strategy131Indep.md](../../Strategy131Indep.md). This record is kept as written; links to the class page now lead to the clone's page, and the earlier classes are in the repository history.

> **Native results (2026-11-25).** NinjaTrader ran this round's class on the runs below; none of the exports is byte-identical to the keyed build's.
>
> | Run | Keyed export | Trades (class / keyed) | Keyed trades taken | Precision |
> |---|---|--:|--:|--:|
> | `rep_Strategy131Indep_Min5_r3v_0` | `doc_Strategy131_Enhanced_LIC` | 144 / 76 | 92.11% | 48.61% |
> | `rep_Strategy131Indep_Min5_r3v_1` | `key_Strategy131_Enhanced_LIC_key` | 28 / 14 | 100.00% | 50.00% |
> | `rep_Strategy131Indep_OFV5_r3v_2` | `vol_K131_2526` | 24 / 12 | 100.00% | 50.00% |
> | `rep_Strategy131Indep_OFV5_r3v_3` | `vol_K131_2608` | 6 / 3 | 100.00% | 50.00% |

**Verdict: partial.** The Volumetric bar history is sufficient to explain the missing January 18 short in replay. The setup ADX drops below the panel floor of 30. A strict sign test on the submission bar's true delta would allow that short and reject two shorts the Volumetric keyed build took. No tested entry reading reproduces any of the four complete exports.

## January 18 and true bid/ask delta

The short filled at 21:35 CT on Minute bars. Under the Round 2 timing, the order submits at 21:30 using Force, MACD, ADX and price movement from the 21:25 setup bar. The setup and submission bars have identical OHLCV on the two inputs. The Volumetric series includes twelve earlier bars from 17:05 through 18:00 and different OHLCV at 18:05, the first bar in the Minute series that evening. ADX carries the effect of that earlier history. Substituting the Minute bars for that session up through the fill gives a setup ADX of **36.787948** while preserving the prior Volumetric history. The unmodified Volumetric value is **28.470235**. Force and MACD levels and slopes and the close change qualify for a short on both feeds. Per-bar history differences (`replica/Strategy131/analysis_r3/missing_vol_trade_bar_history.csv`, regenerable, not committed) · Counterfactual and replay log (`replica/Strategy131/analysis_r3/run_log.txt`, regenerable, not committed)

| January 18 CT | Minute ADX | Volumetric ADX | True Volumetric bar delta | Strict opposite delta for a short |
|---|---:|---:|---:|---|
| 21:20, preceding observation `[2]` | 35.63 | 27.00 | +13 | Pass |
| 21:25, setup `[1]` | 36.79 | 28.47 | −175 | Fail |
| 21:30, submission `[0]` | 37.86 | 29.83 | +6 | Pass |

The setup-bar delta test also rejects **all 12** actual Volumetric entries. Their setup deltas all agree with the proposed trade side. The submission-bar test keeps **10 of 12** and rejects the March 2 21:35 short (delta −28) and September 29 21:40 short (−153). The strict reading at `[2]` keeps **4 of 12**. Allowing zero changes none of these counts. The no-delta replay already excludes January 18 and retains all 12 Volumetric entries. The other Minute-only entry, November 4, 2025 at 21:40, falls before tick coverage began on November 21 at 15:05 CT [orchestrator's note: 15:05 is the close of the first 5-minute Volumetric bar; the first 1000-tick bar closes at 15:00:02, so tick history starts at about 15:00]. All 12 Volumetric trade rows match their Minute counterparts after removing the row index. Delta and ADX on each tested bar (`replica/Strategy131/analysis_r3/observed_delta.csv`, regenerable, not committed) · Trade comparison ledger (`replica/Strategy131/analysis_r3/comparison_ledger.csv`, regenerable, not committed)

## Minute fallback and the common entry gate

The Minute control exports with Order Flow+ active are byte-identical to their original audit counterparts. The Round 2 Python baseline also reproduces each of the **144** and **28** native replica rows. Both checks use the trade exports. Minute OHLCV supplies no historical bid/ask classification, so the fallback tests use the observable quantities in their definitions. Assigning zero to unavailable delta either rejects every Minute entry under strict opposition or yields the existing bypass under inclusive opposition. Candle direction, close-to-close change, close location, one-minute signed volume and the other fixed proxies fail to recover the keyed subset. For example, strict opposite candle-signed volume on the submission bar yields 45 exact rows from 83 total trades in the long Minute run, and 11 from 19 in the short run. The short Minute baseline retains all 14 keyed rows. No entry reading reduces its extras while retaining all 14. Control hashes and native comparison (`replica/Strategy131/analysis_r3/run_log.txt`, regenerable, not committed) · [Fixed reading definitions](analysis_r3/READINGS.md)

The common timing rule evaluates the window-opening bar and its contiguous carry bar on both primary series. On minute-based Volumetric bars it uses the five-minute base interval. The two slots are necessary to cover the observed entries, and the timing rule alone still leaves extras on both series. The previous class scanned the entire window on Volumetric bars and tested opposite setup-bar delta. That implementation predicts **65** and **20** Volumetric trades with zero keyed matches. The carried lagged Force-slope exit reproduces every keyed exit and excursion when started from the keyed fills, including all 12 and 3 Volumetric rows. The forced lagged Force-or-MACD reversal and loss-of-setup readings tie it.

## Expected native outcome of the revised class

The delivered class retains the panel default `RequireOppositeDelta = true` and uses one fixed interpretation on minute-based Volumetric bars. The **submission bar** must have reached negative running delta for a long (`MinSeenDelta < 0`) or positive running delta for a short (`MaxSeenDelta > 0`). The March 2 and September 29 submission bars reached +25 and +14 respectively, so both shorts pass. This reading ties the bypass across these four runs. The Minute branch bypasses the test because the tested substitutions lose matches or fail to reduce the extras. These are replication choices. The evidence leaves the original switch semantics and its Minute fallback unresolved. Revised class (round 3; replaced on 2026-11-26 by round 4's) · Predicted trade rows (`replica/Strategy131/analysis_r3/candidate_trades.csv`, regenerable, not committed)

| Keyed export | Keyed | Expected native trades | Exact keyed rows | Extra | Missing | Full match |
|---|---:|---:|---:|---:|---:|---|
| `ofctl_K131_M5_1926` · Minute 5, 2019–2026 | 76 | 144 | 70 | 74 | 6 | No |
| `ofctl_K131_M5_2526` · Minute 5, 2025–2026 | 14 | 28 | 14 | 14 | 0 | No |
| `vol_K131_2526` · Volumetric 5, 2025–2026 | 12 | 24 | 12 | 12 | 0 | No |
| `vol_K131_2608` · Volumetric 5, Aug–Nov 2026 | 3 | 6 | 3 | 3 | 0 | No |

The long Minute run misses six 21:40 keyed fills because the candidate opens at 21:35 and is still in position when it would submit the later order. Those earlier fills account for six of the 74 extras. The short Minute and both Volumetric runs have only extra entries. The revised C# was checked against the replay logic and NinjaTrader's supplied Volumetric dump source. [Orchestrator's note: its native runs have since been made; see the note at the top.] [Machine-readable run configurations and predictions](../../../../ats-strategies-backtests/2026-11-24-replication/round3/R3_131/RESULT.json) · All candidate-to-keyed discrepancies (`replica/Strategy131/analysis_r3/comparison_ledger.csv`, regenerable, not committed)

## Sources and reproduction

The July post documents NQ Order Flow Volumetric 5-minute bars and a 21:30–01:30 CT window and withholds the entry mechanics. The four analyzer readbacks supply Force 14, MACD 12/26/9, ADX 14 with floor 30, 200-tick initial stop, trigger and trail, and the enabled delta switch. The Volumetric readbacks specify BidAsk and one tick per level. Only allowlisted scalar settings were decoded from the panel files. The Python scripts use the standard library. [Author's July post](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L56) · [Deployment table](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/images/f533fecd-ca94-4cab-988a-642d18f16cdc_1320x1538.png) · Panel readback (`replica/Strategy131/analysis_r3/panel_readback.json`, regenerable, not committed)

```sh
python3 -B analysis_r3/score_readings.py > analysis_r3/run_log.txt
python3 -B analysis_r3/write_result.py
```

<!-- GENERATED SCORES -->

## Complete scoring ledger

**159 fixed readings** were scored, for **636 per-run scores**.
Cells show exact keyed rows / all predicted trades. The keyed denominators are 76, 14, 12 and 3.
Exact rows include entry and exit prices, timestamps, names, quantity, P&L, commission,
MAE, MFE, points, instrument and mode. The CSV additionally records reference entries
passing the gate in isolation, entry recall and precision, extras and misses.
The three forced-entry rows measure exit fidelity from the keyed fills.
Full machine-readable scores (`replica/Strategy131/analysis_r3/reading_scores.csv`, regenerable, not committed)

| Fixed reading | Minute 19–26 | Minute 25–26 | Volumetric 25–26 | Volumetric Aug–Nov 26 |
|---|---:|---:|---:|---:|
| Round 2 class (Minute bypass, Vol whole window and delta [1]) | 70 / 144 | 14 / 28 | 0 / 65 | 0 / 20 |
| Opening/carry with delta bypass | 70 / 144 | 14 / 28 | 12 / 24 | 3 / 6 |
| Whole window with delta bypass | 70 / 3582 | 14 / 555 | 12 / 516 | 3 / 163 |
| Strict opposite zero | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Inclusive opposite zero | 70 / 144 | 14 / 28 | 12 / 24 | 3 / 6 |
| Native bar delta [0] opposite; Minute bypass | 70 / 144 | 14 / 28 | 10 / 18 | 2 / 5 |
| Native bar delta [0] opposite-or-zero; Minute bypass | 70 / 144 | 14 / 28 | 10 / 18 | 2 / 5 |
| Native bar delta [0] same; Minute bypass | 70 / 144 | 14 / 28 | 2 / 6 | 1 / 1 |
| candle [0] opposite; both bar types | 45 / 83 | 11 / 19 | 10 / 18 | 2 / 5 |
| Native bar delta / Minute candle [0] opposite | 45 / 83 | 11 / 19 | 10 / 18 | 2 / 5 |
| candle [0] opposite-or-zero; both bar types | 49 / 89 | 11 / 20 | 10 / 18 | 2 / 5 |
| Native bar delta / Minute candle [0] opposite-or-zero | 49 / 89 | 11 / 20 | 10 / 18 | 2 / 5 |
| close-change [0] opposite; both bar types | 42 / 81 | 10 / 18 | 10 / 18 | 2 / 5 |
| Native bar delta / Minute close-change [0] opposite | 42 / 81 | 10 / 18 | 10 / 18 | 2 / 5 |
| close-change [0] opposite-or-zero; both bar types | 47 / 88 | 11 / 19 | 10 / 18 | 2 / 5 |
| Native bar delta / Minute close-change [0] opposite-or-zero | 47 / 88 | 11 / 19 | 10 / 18 | 2 / 5 |
| close-location [0] opposite; both bar types | 50 / 90 | 10 / 18 | 9 / 17 | 1 / 3 |
| Native bar delta / Minute close-location [0] opposite | 50 / 90 | 10 / 18 | 10 / 18 | 2 / 5 |
| close-location [0] opposite-or-zero; both bar types | 53 / 94 | 10 / 18 | 9 / 17 | 1 / 3 |
| Native bar delta / Minute close-location [0] opposite-or-zero | 53 / 94 | 10 / 18 | 10 / 18 | 2 / 5 |
| Native bar delta [1] opposite; Minute bypass | 70 / 144 | 14 / 28 | 0 / 1 | 0 / 0 |
| Native bar delta [1] opposite-or-zero; Minute bypass | 70 / 144 | 14 / 28 | 0 / 1 | 0 / 0 |
| Native bar delta [1] same; Minute bypass | 70 / 144 | 14 / 28 | 12 / 23 | 3 / 6 |
| candle [1] opposite; both bar types | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Native bar delta / Minute candle [1] opposite | 0 / 0 | 0 / 0 | 0 / 1 | 0 / 0 |
| candle [1] opposite-or-zero; both bar types | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Native bar delta / Minute candle [1] opposite-or-zero | 0 / 0 | 0 / 0 | 0 / 1 | 0 / 0 |
| close-change [1] opposite; both bar types | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Native bar delta / Minute close-change [1] opposite | 0 / 0 | 0 / 0 | 0 / 1 | 0 / 0 |
| close-change [1] opposite-or-zero; both bar types | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Native bar delta / Minute close-change [1] opposite-or-zero | 0 / 0 | 0 / 0 | 0 / 1 | 0 / 0 |
| close-location [1] opposite; both bar types | 4 / 9 | 0 / 1 | 0 / 1 | 0 / 0 |
| Native bar delta / Minute close-location [1] opposite | 4 / 9 | 0 / 1 | 0 / 1 | 0 / 0 |
| close-location [1] opposite-or-zero; both bar types | 5 / 12 | 0 / 1 | 0 / 1 | 0 / 0 |
| Native bar delta / Minute close-location [1] opposite-or-zero | 5 / 12 | 0 / 1 | 0 / 1 | 0 / 0 |
| Native bar delta [2] opposite; Minute bypass | 70 / 144 | 14 / 28 | 4 / 9 | 2 / 3 |
| Native bar delta [2] opposite-or-zero; Minute bypass | 70 / 144 | 14 / 28 | 4 / 9 | 2 / 3 |
| Native bar delta [2] same; Minute bypass | 70 / 144 | 14 / 28 | 8 / 15 | 1 / 3 |
| candle [2] opposite; both bar types | 28 / 52 | 3 / 10 | 3 / 9 | 1 / 3 |
| Native bar delta / Minute candle [2] opposite | 28 / 52 | 3 / 10 | 4 / 9 | 2 / 3 |
| candle [2] opposite-or-zero; both bar types | 29 / 55 | 3 / 10 | 3 / 9 | 1 / 3 |
| Native bar delta / Minute candle [2] opposite-or-zero | 29 / 55 | 3 / 10 | 4 / 9 | 2 / 3 |
| close-change [2] opposite; both bar types | 26 / 51 | 3 / 10 | 3 / 9 | 1 / 3 |
| Native bar delta / Minute close-change [2] opposite | 26 / 51 | 3 / 10 | 4 / 9 | 2 / 3 |
| close-change [2] opposite-or-zero; both bar types | 28 / 53 | 3 / 10 | 3 / 9 | 1 / 3 |
| Native bar delta / Minute close-change [2] opposite-or-zero | 28 / 53 | 3 / 10 | 4 / 9 | 2 / 3 |
| close-location [2] opposite; both bar types | 28 / 56 | 2 / 9 | 2 / 8 | 1 / 3 |
| Native bar delta / Minute close-location [2] opposite | 28 / 56 | 2 / 9 | 4 / 9 | 2 / 3 |
| close-location [2] opposite-or-zero; both bar types | 28 / 58 | 2 / 10 | 2 / 9 | 1 / 3 |
| Native bar delta / Minute close-location [2] opposite-or-zero | 28 / 58 | 2 / 10 | 4 / 9 | 2 / 3 |
| bar_delta [0] change | 70 / 144 | 14 / 28 | 10 / 21 | 2 / 5 |
| bar_delta [0] sum | 70 / 144 | 14 / 28 | 5 / 9 | 2 / 4 |
| bar_delta [0] any | 70 / 144 | 14 / 28 | 10 / 19 | 2 / 5 |
| bar_delta [0] all | 70 / 144 | 14 / 28 | 0 / 0 | 0 / 0 |
| bar_delta [0] flip | 70 / 144 | 14 / 28 | 10 / 18 | 2 / 5 |
| candle [0] change | 60 / 120 | 11 / 22 | 10 / 19 | 2 / 5 |
| candle [0] sum | 11 / 23 | 3 / 7 | 3 / 7 | 0 / 1 |
| candle [0] any | 45 / 83 | 11 / 19 | 10 / 18 | 2 / 5 |
| candle [0] all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| candle [0] flip | 45 / 83 | 11 / 19 | 10 / 18 | 2 / 5 |
| close-change [0] change | 60 / 119 | 11 / 21 | 10 / 19 | 2 / 5 |
| close-change [0] sum | 10 / 22 | 3 / 7 | 3 / 7 | 0 / 1 |
| close-change [0] any | 42 / 81 | 10 / 18 | 10 / 18 | 2 / 5 |
| close-change [0] all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| close-change [0] flip | 42 / 81 | 10 / 18 | 10 / 18 | 2 / 5 |
| close-location [0] change | 60 / 127 | 12 / 25 | 11 / 23 | 2 / 5 |
| close-location [0] sum | 21 / 42 | 4 / 8 | 4 / 8 | 0 / 1 |
| close-location [0] any | 51 / 92 | 10 / 18 | 9 / 17 | 1 / 3 |
| close-location [0] all | 3 / 7 | 0 / 1 | 0 / 1 | 0 / 0 |
| close-location [0] flip | 48 / 85 | 10 / 17 | 9 / 16 | 1 / 3 |
| cumulative [0] opposite; Minute bypass | 70 / 144 | 14 / 28 | 2 / 4 | 0 / 2 |
| since_high [0] opposite; Minute bypass | 70 / 144 | 14 / 28 | 7 / 13 | 1 / 2 |
| since_low [0] opposite; Minute bypass | 70 / 144 | 14 / 28 | 9 / 17 | 3 / 5 |
| stronger-extremum [0] opposite; Minute bypass | 70 / 144 | 14 / 28 | 9 / 16 | 2 / 5 |
| close-price [0] opposite; Minute bypass | 70 / 144 | 14 / 28 | 7 / 12 | 1 / 3 |
| poc-price [0] opposite; Minute bypass | 70 / 144 | 14 / 28 | 7 / 13 | 2 / 5 |
| extends directional extreme [0]; both bar types | 35 / 82 | 7 / 16 | 6 / 13 | 1 / 1 |
| fails to extend directional extreme [0]; both bar types | 40 / 72 | 7 / 12 | 6 / 11 | 2 / 5 |
| closes through directional extreme [0]; both bar types | 14 / 46 | 3 / 6 | 2 / 4 | 1 / 1 |
| extends and closes back inside [0]; both bar types | 22 / 44 | 4 / 11 | 4 / 10 | 0 / 0 |
| sweeps opposite extreme with directional body [0]; both bar types | 0 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |
| inside bar [0]; both bar types | 29 / 50 | 3 / 7 | 2 / 6 | 1 / 3 |
| outside bar [0]; both bar types | 2 / 8 | 0 / 2 | 0 / 1 | 0 / 0 |
| directional rejection wick dominates [0]; both bar types | 34 / 67 | 7 / 10 | 6 / 8 | 2 / 3 |
| volume rises [0]; both bar types | 26 / 61 | 6 / 14 | 5 / 12 | 1 / 2 |
| volume falls [0]; both bar types | 48 / 95 | 8 / 14 | 7 / 12 | 2 / 4 |
| directional body increases [0]; both bar types | 5 / 14 | 1 / 2 | 1 / 2 | 1 / 1 |
| directional body decreases [0]; both bar types | 66 / 135 | 13 / 26 | 11 / 22 | 2 / 5 |
| bar_delta [1] change | 70 / 144 | 14 / 28 | 1 / 3 | 0 / 0 |
| bar_delta [1] sum | 70 / 144 | 14 / 28 | 1 / 2 | 0 / 0 |
| bar_delta [1] any | 70 / 144 | 14 / 28 | 4 / 9 | 2 / 3 |
| bar_delta [1] all | 70 / 144 | 14 / 28 | 0 / 1 | 0 / 0 |
| bar_delta [1] flip | 70 / 144 | 14 / 28 | 0 / 0 | 0 / 0 |
| candle [1] change | 8 / 16 | 1 / 3 | 1 / 3 | 1 / 1 |
| candle [1] sum | 7 / 15 | 2 / 4 | 2 / 3 | 0 / 1 |
| candle [1] any | 28 / 52 | 3 / 10 | 3 / 9 | 1 / 3 |
| candle [1] all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| candle [1] flip | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| close-change [1] change | 8 / 16 | 1 / 3 | 1 / 3 | 1 / 1 |
| close-change [1] sum | 7 / 15 | 2 / 4 | 2 / 3 | 0 / 1 |
| close-change [1] any | 26 / 51 | 3 / 10 | 3 / 9 | 1 / 3 |
| close-change [1] all | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| close-change [1] flip | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| close-location [1] change | 21 / 38 | 2 / 4 | 2 / 4 | 1 / 1 |
| close-location [1] sum | 12 / 24 | 1 / 4 | 1 / 3 | 0 / 2 |
| close-location [1] any | 31 / 62 | 2 / 10 | 2 / 9 | 1 / 3 |
| close-location [1] all | 1 / 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| close-location [1] flip | 3 / 6 | 0 / 1 | 0 / 1 | 0 / 0 |
| cumulative [1] opposite; Minute bypass | 70 / 144 | 14 / 28 | 2 / 4 | 0 / 2 |
| since_high [1] opposite; Minute bypass | 70 / 144 | 14 / 28 | 2 / 6 | 1 / 2 |
| since_low [1] opposite; Minute bypass | 70 / 144 | 14 / 28 | 7 / 13 | 2 / 4 |
| stronger-extremum [1] opposite; Minute bypass | 70 / 144 | 14 / 28 | 2 / 3 | 0 / 0 |
| close-price [1] opposite; Minute bypass | 70 / 144 | 14 / 28 | 3 / 6 | 1 / 4 |
| poc-price [1] opposite; Minute bypass | 70 / 144 | 14 / 28 | 3 / 10 | 1 / 3 |
| extends directional extreme [1]; both bar types | 66 / 136 | 13 / 26 | 11 / 23 | 3 / 6 |
| fails to extend directional extreme [1]; both bar types | 5 / 10 | 1 / 2 | 1 / 1 | 0 / 0 |
| closes through directional extreme [1]; both bar types | 58 / 124 | 12 / 23 | 10 / 20 | 3 / 5 |
| extends and closes back inside [1]; both bar types | 8 / 12 | 1 / 3 | 1 / 3 | 0 / 1 |
| sweeps opposite extreme with directional body [1]; both bar types | 7 / 15 | 1 / 4 | 1 / 3 | 1 / 2 |
| inside bar [1]; both bar types | 3 / 6 | 1 / 1 | 1 / 1 | 0 / 0 |
| outside bar [1]; both bar types | 5 / 11 | 1 / 3 | 1 / 3 | 1 / 2 |
| directional rejection wick dominates [1]; both bar types | 21 / 46 | 5 / 8 | 5 / 8 | 0 / 0 |
| volume rises [1]; both bar types | 59 / 119 | 11 / 21 | 9 / 18 | 2 / 4 |
| volume falls [1]; both bar types | 15 / 31 | 3 / 7 | 3 / 6 | 1 / 2 |
| directional body increases [1]; both bar types | 61 / 125 | 11 / 24 | 9 / 20 | 3 / 6 |
| directional body decreases [1]; both bar types | 13 / 33 | 3 / 5 | 3 / 5 | 0 / 0 |
| one-minute [0] opposite; both bar types | 54 / 108 | 14 / 28 | 12 / 24 | 3 / 6 |
| raw-force [0] opposite; both bar types | 42 / 81 | 10 / 18 | 10 / 18 | 2 / 5 |
| Same-side setup lost on submission | 66 / 127 | 11 / 24 | 10 / 21 | 2 / 5 |
| Opposite Force slope on submission | 66 / 127 | 11 / 24 | 10 / 21 | 2 / 5 |
| Opposite Force slope or opposite native delta / Minute candle [0] | 66 / 127 | 11 / 24 | 10 / 21 | 2 / 5 |
| Opposite Force slope or opposite native delta / Minute close-change [0] | 66 / 127 | 11 / 24 | 10 / 21 | 2 / 5 |
| Opposite Force slope or opposite native delta / Minute close-location [0] | 66 / 130 | 11 / 25 | 10 / 21 | 2 / 5 |
| Opposite intrabar running delta [0]; Minute bar open | 67 / 142 | 14 / 28 | 12 / 24 | 3 / 6 |
| Opposite price excursion from bar open [0]; both bar types | 67 / 142 | 14 / 28 | 12 / 24 | 3 / 6 |
| Opposite intrabar running delta [0]; Minute previous close | 65 / 140 | 14 / 28 | 12 / 24 | 3 / 6 |
| Opposite price excursion from previous close [0]; both bar types | 65 / 140 | 14 / 28 | 12 / 24 | 3 / 6 |
| Opposite intrabar running delta [0]; Minute bypass | 70 / 144 | 14 / 28 | 12 / 24 | 3 / 6 |
| Delta opposite on counter-extreme [0]; Minute bypass | 70 / 144 | 14 / 28 | 4 / 6 | 1 / 1 |
| Delta opposite on directional-extreme [0]; Minute bypass | 70 / 144 | 14 / 28 | 12 / 24 | 3 / 6 |
| Delta opposite on body [0]; Minute bypass | 70 / 144 | 14 / 28 | 0 / 4 | 0 / 0 |
| Delta opposite on move [0]; Minute bypass | 70 / 144 | 14 / 28 | 0 / 4 | 0 / 0 |
| Opposite intrabar running delta [1]; Minute bar open | 64 / 126 | 13 / 26 | 8 / 18 | 2 / 4 |
| Opposite price excursion from bar open [1]; both bar types | 64 / 126 | 13 / 26 | 11 / 22 | 3 / 6 |
| Opposite intrabar running delta [1]; Minute previous close | 57 / 119 | 10 / 23 | 8 / 18 | 2 / 4 |
| Opposite price excursion from previous close [1]; both bar types | 57 / 119 | 10 / 23 | 8 / 19 | 2 / 4 |
| Opposite intrabar running delta [1]; Minute bypass | 70 / 144 | 14 / 28 | 8 / 18 | 2 / 4 |
| Delta opposite on counter-extreme [1]; Minute bypass | 70 / 144 | 14 / 28 | 0 / 0 | 0 / 0 |
| Delta opposite on directional-extreme [1]; Minute bypass | 70 / 144 | 14 / 28 | 9 / 19 | 3 / 6 |
| Delta opposite on body [1]; Minute bypass | 70 / 144 | 14 / 28 | 0 / 1 | 0 / 0 |
| Delta opposite on move [1]; Minute bypass | 70 / 144 | 14 / 28 | 0 / 1 | 0 / 0 |
| session Force substituted into setup; both bar types | 70 / 144 | 14 / 28 | 12 / 24 | 3 / 6 |
| session MACD substituted into setup; both bar types | 67 / 145 | 14 / 28 | 12 / 24 | 3 / 6 |
| session ADX substituted into setup; both bar types | 66 / 205 | 12 / 32 | 11 / 29 | 3 / 7 |
| session Force/MACD/ADX substituted into setup; both bar types | 63 / 207 | 12 / 33 | 11 / 30 | 3 / 7 |
| candle Force substituted into setup; both bar types | 68 / 144 | 12 / 26 | 10 / 22 | 2 / 5 |
| Forced reference entry; force exit | 76 / 76 | 14 / 14 | 12 / 12 | 3 / 3 |
| Forced reference entry; either-slope exit | 76 / 76 | 14 / 14 | 12 / 12 | 3 / 3 |
| Forced reference entry; setup-loss exit | 76 / 76 | 14 / 14 | 12 / 12 | 3 / 3 |
