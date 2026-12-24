# COMEX open continuation on Micro Gold

Phase 3, slot 8 · LucidPro $50K · standalone MGC · five funded slots · 40 micros maximum

| Registration | Value |
|---|---|
| Family | `mgc_comex_open_trend` |
| Mechanism | `mgc_comex_floor_open_range_breakout_to_settlement_v1` |
| Planned first study | Zero prior trials in this family, `s = 1`, `alpha_1 = 0.05` |
| Comparison | Full evaluation and funded lifecycle against `no_trade` |
| Primary outcome | After-tax cash settled to the owner’s bank over 252 sessions, also reported per session |

## Hypothesis and prior evidence

A move beyond the first half hour of US gold trading may persist into midday. A short-gamma dealer may need to buy after a rise or sell after a decline. Funds adjusting hedges or executing a large response to news may also pay for immediacy over several hours. If liquidity providers absorb that flow quickly, a breakout buyer or seller instead pays for the reversal. I expect the cost and payout hurdles to be difficult to clear.

I queried the local academic library for intraday gold returns, COMEX volume and price discovery, and commodity time-series momentum. Four findings inform this design.

- [Hauptfleisch, Putniņš and Lucey, §5.2](https://www.pure.ed.ac.uk/ws/portalfiles/portal/82358957/GoldILS_JFutMkt_Forthcoming.pdf#page=17) find an early-sample increase in New York’s price discovery share at the COMEX floor open. That pattern disappears from 2007. The historical 07:20 CT anchor could have lost its usefulness.
- [Baltussen, Da, Lammers and Martens (2021), Tables A3 and B3](https://academicweb.nd.edu/~zda/intramom.pdf#page=23) use 08:20–13:30 Eastern for GC. The earlier return predicts the last half hour weakly, with adjusted R² of 0.25% and out-of-sample R² of 0.08%. Their predictor, execution window and underlying contract differ from this MGC test.
- Crabel (1990), *Day Trading with Short Term Price Patterns and Opening Range Breakout*, p. 22, reports continuation frequencies for 10–40 tick moves from the gold open in 1975–89. Those frequencies alone cannot establish net profitability in electronic markets.
- [Moskowitz, Ooi and Pedersen (2012)](https://fairmodel.econ.yale.edu/ec439/jpde.pdf) find trend persistence across futures including commodities at horizons of one to twelve months. The intraday extension remains conjectural.

## Fixed trading rule

Times are Chicago local time. The pinned `cme_comex_metals` calendar labels bars by their close in minutes since 17:00 on the preceding evening. A tick is 0.10 points and a point pays $10 per micro. All distances use differences in price. A constant back-adjustment cancels before rounding.

1. Skip shortened sessions. For each prior full session with at least 275 valid high/low pairs in minutes 861–1165, measure its high minus low in ticks. Use the median of the last 20 qualifying sessions as the volatility unit. Require all 20 and a positive median. The current session never enters its own scale.
2. Measure the opening high and low over 07:20–07:50 CT, including the 07:30 release window. Require at least 27 valid high/low pairs across the 30 closes at minutes 861–890.
3. Observe closes at 08:05, 08:20 and every 15 minutes through 10:20 inclusive. Skip missing closes. Take the first close whose distance above the opening high or below the opening low **strictly exceeds** `ceil(break_k × unit)` ticks. A touch does nothing.
4. Enter long above or short below, at market on the next available bar open, once at most. Submit `stop_ticks = max(20, ceil(stop_k × unit))` and `target_ticks = 0`. The minimum intended stop is $20 per micro before fees and gaps. Funded winners can run to the 12:25 CT close (minute 1165). The evaluation account still applies its own remaining loss room and pass threshold.

| Ordered control | Values | Prediction as the value increases |
|---|---|---|
| `break_k` | 0.05, 0.15 | Fewer entries and higher expected gross ticks per trade |
| `stop_k` | 0.25, 0.35 | Fewer stop hits and greater risk per micro |

Cross the two controls once for four arms. Grid values reflect prior synthetic exploration. The session times, lookback, data coverage rules and account policy are fixed.

## Evidence boundary

The read-only review of `phase3_multi_instrument.jsonl` through sequence 2 and `phase1_lucid_mnq.jsonl` through sequence 18 found no reservation in this family. Related work includes the MES cash-close breakout and the MNQ opening-noise study. This test uses a gold-specific opening window, prior metals-session ranges and a pre-settlement exit. It uses no incumbent signals, filters, account overrides or fitted MNQ costs. The shared breakout concept still makes family independence an assumption. The host assigns the actual study number across registries.

The sole MGC feed is `phase3/mgc_nt_backadj_dev_2023_20260731.parquet`. The playbook traces it to the earlier replication archive, whose full search history is unknown. The existing pack draft used general knowledge of higher recent gold volatility to choose synthetic ranges. No development bars were loaded for this design and no holdout look is authorized. The cutoff is 2026-08-01 00:00 UTC.

Use the bridge’s `GOLD_ERAS` without overrides.

| Era | Inclusive trading dates |
|---|---|
| `era_2023_2024` | 2023-05-14 through 2024-12-31 |
| `era_2025_2026` | 2025-01-01 through 2026-07-31 |

Screen feeds independently before warmup. The bridge checks OHLC at minute 1, session end and Lucid’s minute 1365. Also require MGC minutes 861, 890, 1165 and 1325. The last check removes the seven known defective sessions. The bridge clips checks to calendar end and lists every dropped date. Exclude the first 25 retained sessions per feed from scoring. Signal logic never checks whether a future bar exists.

## Economics and decision

The opening wallet is $5,000, settlement lag is two sessions, and the standard evaluation fee is $156.10. Set `delta_min = 1500` dollars per fleet year ($300 per slot), `max_ruin_prob = 0.05` and `max_outlay = 4500` dollars in the worst 5% of paths. The economic hurdle allows for supporting another instrument. The risk caps match the stricter Lucid precedent.

Base charges $2.58 per round trip and zero modeled slippage. The five mandatory stresses apply separately.

| Scenario | Change |
|---|---|
| `half_edge` | Adverse entry shift based on half the positive mean gross ticks on earlier trades, with `relative_half_edge=False` |
| `stress_fee` | $4.50 round trip |
| `track2_1x` | Two ticks per side, for $6.58 total friction on a timed exit |
| `track2_2x` | Four ticks per side, for $10.58 total friction on a timed exit |
| `list_223` | $223 evaluation fee |

Use 1,000 paired circular block replicates per era, seed 20261222, horizon and stride 252. The largest calendar bound is 427 weekdays, so a bootstrap index matrix requires at most 1,000 × 2 × 252 × 8 = 4,032,000 bytes. Apply the bridge verdict without changing the grid after scoring.

**Falsifier.** Advance the research only if the same arm earns statistical `CHANGE`. Both eras at both 21- and 63-session base block lengths must clear the cash hurdle, have positive adjusted lower bounds and unrounded Romano–Wolf adjusted p ≤ 0.05 against zero at s = 1. The bridge checks risk, positive stressed cash in each era at block 21, adjacent arms and stability under target-first ordering. The $127 promotional evaluation is a sensitivity only. Preserve `KEEP` or `INSUFFICIENT_EVIDENCE` and stop in either case.

**Diversification.** For every arm, align non-overlapping one-micro fills with the unchanged MNQ incumbent on common scored trading dates from `mnq_unadj_dev_2019_20260731.parquet`. Deduct each instrument’s base fee and count flat days as zero for correlation and conditional P&L. Record common dates, trading-day counts, overlap count, overlap rate, Jaccard index, daily net correlation, MNQ losing-day count and mean MGC net on those days. Expect correlation between −0.15 and +0.15 and conditional net near zero. Correlation above +0.30 would contradict the desired diversification. These diagnostics do not select arms or demonstrate a reduction in portfolio drawdown.

**Deployment stays blocked.** `PROVISIONAL_SINGLE_FEED` prevents an actionable change even after statistical success. Offline and platform parity lack production artifacts. Cross-feed validation lacks a second gold feed. Execution costs remain `UNCALIBRATED` in the mounted execution inputs. A positive result would motivate independent confirmation.

## Synthetic power at s = 1

The power experiment uses the same four arms, thresholds, 1,000 replicates, two eras, full lifecycle and decision rules. It measures the fraction of histories with a statistical `CHANGE`. Every synthetic run has `actionable_change = false`.

Each scenario uses matched seeds 1000–1039 and 831 synthetic MGC sessions. Seven regularly spaced full sessions lose minute 1325. Removing those dates and allowing 25 warmup sessions leaves 394 and 405 scored sessions in the two eras. A separate synthetic MNQ path exercises the diagnostics. Each run writes its own temporary ledger.

The generator uses Student-t innovations with four degrees of freedom, clustered volatility, higher variance around the US open, occasional release shocks, gaps and wicks. Assumed full-day ranges vary from 21 to 170 points across the calendar. Each session draws a hidden trend with random sign. Its standard deviation is θ times the noise standard deviation over 07:20–12:25. θ = 0 removes the drift. The model omits transient reversals and spread widening.

For context, regress the 12:00–12:30 CT change on the preceding change since the previous 12:30 close, each scaled by the full session’s realized volatility in points. The pooled R² is a descriptive proxy on consecutive full synthetic sessions. The strategy itself exits five minutes earlier and never uses this regression. θ = 0.64 approximates the scale of the published gold R². Matching one statistic cannot identify the actual breakout edge.

The paired values below follow chronological era order. Gross ticks average the four arms’ mean gross ticks per scored fill. Cash averages the selected lead’s base fleet dollars per year at block 21. The p and stress columns count histories with at least one arm clearing all four adjusted p tests or all ten mandatory stress cells, respectively. They can refer to different arms. Only the final verdict requires every gate on the same arm.

| θ | Proxy R² | Gross ticks per trade | Lead cash per year | p tests | Stresses | KEEP | CHANGE |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.00% | −2.6 / +0.4 | −$1,076 / −$1,104 | 0/40 | 0/40 | 40/40 | 0/40 |
| 0.64 | 0.25% | +14.4 / +50.2 | +$289 / +$997 | 0/40 | 0/40 | 40/40 | 0/40 |
| 1.00 | 1.28% | +36.1 / +114.4 | +$7,429 / +$8,884 | 5/40 | 22/40 | 18/40 | 5/40 |
| 1.25 | 2.63% | +54.4 / +168.8 | +$10,394 / +$11,447 | 34/40 | 35/40 | 5/40 | 29/40 |

The remaining 17 histories at θ = 1 and six at θ = 1.25 returned `INSUFFICIENT_EVIDENCE`. The simulation suggests **low power for modest trends**. At θ = 0.64, positive gross ticks did not translate into a single successful lifecycle test. With 0 successes in 40 histories, the exact one-sided 95% upper limit on the success probability is 7.2% under that model. At θ = 1.00 and 1.25, estimated power is 12.5% and 72.5% respectively, with 95% Wilson intervals of 5.5–26.1% and 57.2–83.9%. None of these estimates establishes power on real bars. A negative verdict could miss a small effect.

## Reproduction and host admission

Run the synthetic checks from `research-harness/` with the worker’s `HARNESS_STATE` set. The staged reservation test uses a temporary state directory.

```bash
pack=phase3_r1_slot08_mgc_comex_open_trend_lucid
HARNESS_STATE="$HARNESS_STATE" PYTHONPATH=src:. python3 -B -m unittest -v "packs.$pack.test_synthetic"
PYTHONPATH=src:. python3 -B -m "packs.$pack.synthetic_power" \
  --theta 0 0.64 1 1.25 --histories 40 --first-seed 1000 --B 1000
```

After review and commit, the Stage-2 host can admit the study from the same directory. Python preserves the numeric types of the inner payload. The verified design digest is `d33c22379cd597279210a2cb0816e704e930720ec057baaef7be088557c535fb`.

```bash
pack=phase3_r1_slot08_mgc_comex_open_trend_lucid
design=$(PYTHONPATH=src:. python3 -B "packs/$pack/run_study.py" --print-reservation |
  python3 -B -c 'import json, sys; print(json.dumps(json.load(sys.stdin)["params"]))') &&
scripts/run_phase1_worker.sh --phase phase3 --slot 8 --pack "$pack" \
  --study-script run_study.py \
  --mechanism mgc_comex_floor_open_range_breakout_to_settlement_v1 \
  --hypothesis-family mgc_comex_open_trend \
  --delta-min 1500 --max-ruin 0.05 --max-outlay 4500 \
  --params-json "$design"
```
