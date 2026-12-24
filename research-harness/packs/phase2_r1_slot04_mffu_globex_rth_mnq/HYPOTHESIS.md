# MNQ trend across regional trading hours

**Phase 2 · Slot 4 · MyFundedFutures Rapid EOD $50K · PROVISIONAL_INCOMPLETE_NEWS**

## Mechanism and competing explanation

An allocator splitting a large index hedge across desks may keep paying for immediacy as each region starts trading. Follow a gradual move only when the incoming desk confirms it. Exit into the remaining hedge demand. If the new desk absorbs or reverses the flow, stops, fees and evaluation resets should erase the edge.

The local library suggests both motivation and caution. Da, Gurun and Warachka, *Frog in the Pan* (2014, pp. 1–2, 42) motivate counting the signs of changes at a different horizon. Boyarchenko, Larsen and Whelan, *The Overnight Drift* (rev. 2022, pp. 3–4, 48–49) examine regional timing and inventory effects. Lou, Polk and Skouras, *A Tug of War* (2019, pp. 7–9, 20) find distinct overnight and intraday effects. None establishes this MNQ edge.

Phase 1 through entry 18 includes a European-open impulse, prior-down-day drift and jump reversion. Phase 2 initially contained only genesis. A later read showed slot 10's combined-fleet `mnq_session_relay_trend_v1` with a multi-horizon trend threshold. This test requires persistence after removing the largest favorable step, a sign-count threshold, then separate confirmation at a regional boundary. It uses no prior-day sign, breakout, fade, R173 entry, incumbent components or account tweaks. Independent family `mnq_regional_handoff_information_continuity` starts with zero prior trials. The host assigns its cross-phase counter.

## Frozen decisions

Use one-minute MNQ bars ($0.50 per 0.25-point tick). Minute 1 closes at 17:01 Chicago the prior evening. Observe a fixed 30 minutes after each local clock, including on foreign holidays. All trades stay within one CME session.

| Sleeve | Regional clock | Decision minute, usual (exception) | Timed exit CT |
|---|---|---|---|
| Globex | 09:30 Hong Kong | 180 CST or 240 CDT | 07:25 (865) |
| Globex | 08:00 London | 570 (630 in DST mismatch weeks) | 07:25 (865) |
| RTH | 08:30 Chicago | 960 | 15:00 (1320) |
| RTH | 16:30 London | 1080 (1140 in DST mismatch weeks) | 15:00 (1320) |

1. Sample the last traded close in each five-minute bucket from the 17:00 open to the regional clock. Skip any path with an empty bucket or missing clock or decision close. Require the direction of the net move to survive deleting its largest favorable step. The next 30 minutes must move in the same direction.
2. For nonzero steps before the handoff compute `(number with trend − number against) / sqrt(count)`. Raising `min_continuity` from 0 to 0.5 should reduce frequency and raise edge per trade. A tie qualifies at zero, a flat path never does.
3. Fill at the next available open. Multiply the median holding-window range in ticks by `stop_frac`, round to nearest (ties to even) and floor at 40 ticks. Use the last 20 qualifying earlier windows, minimum 10, requiring full calendar coverage and at least half of bars. Increasing the fraction from 0.35 to 0.50 should reduce stop hits and increase potential loss per micro.
4. Cross these controls for four arms. No native target. Skip windows ending after the pinned session close. All scheduled exits precede SafetyFlat (15:05 CT, m=1325). The bridge screens endpoints and news flatten bars before indicators.

## Economic test and falsifier

Score annual bank-settled after-tax cash on three synchronized accounts. Evaluation retains the $875 target cap, $650 entry stop, dynamic targets and one submission per sleeve daily. Preset 21 funded accounts have `fDayCap=0`. A $300 Globex gain leaves the RTH opportunity open. Funded accounts can reenter when flat and sized. Payout count is uncapped. Drawdown ($2,000), 30 micros per account, buffer and cycle rules still apply. The $165 evaluation fee and zero basis are provisional.

- Require the **same arm** to beat `incumbent_mffu_v3` and `no_trade` by $1,500 per fleet-year, with positive adjusted lower bounds and adjusted p ≤ 0.10 / [s(s+1)] in both eras at both block lengths. Use 120 warm-up sessions, 2,000 paired draws, 252-session horizon and stride. Require neighbor and secondary confirmation.
- Cap ruin at 10% and worst-5% mean wallet outlay at $4,500 against zero. Allow no increase versus v3. Reject on breached risk limits, failed mandatory stresses or a 90% interval ending below $1,500. Defer on a target-first verdict flip. Preserve the bridge verdict without retuning.
- Test $1.90 round trip, $3.30 all-in stress, separately 2/4 ticks per side over base, and causal half-edge. Measured slippage uses a VBreak2 intraday proxy even for Globex.
- The bridge blocks funded submissions from six minutes before through five minutes after covered Tier-1 releases, vetoes late fills and flattens five minutes before. FOMC coverage starts in 2026. CPI/payrolls start after the cutoff. **PROVISIONAL_INCOMPLETE_NEWS vetoes action.** Gates A/B are blocked pending a production implementation and export. C awaits real dual-feed checks. D is uncalibrated.

## Synthetic power under the v3 lifecycle

**Both moderate-drift simulations show little power.** This planning experiment uses synthetic minute bars and `mffu_sim.simulate_mffu_batch`. It measures how often the same arm clears both cash tests in both eras, separately by block length. The rates omit the risk, neighbor, second-feed, other-block and additional stress requirements. They cannot establish a study verdict.

Generate 1,833 pinned trading dates from July 2019 through July 2026 with gaps at maintenance, volatility clustering (log-scale AR coefficient 0.9), time-varying minute noise, random intrabar ranges, a 10% chance of a jump per session and quarter-point rounding. One centered normal shock per date drives both sleeves. Its multiplier is the drift strength in the table. At unit volatility, 0.35 adds a drift with standard deviation about 20 overnight points and 37 cash points, against diffusion standard deviations of 57 and 107. No signal is told the direction. The shared shock favors continuation. The 0.80 case is a deliberately strong positive control. These assumptions have no fit to market data.

Each draw resamples 1,034 and 668 sessions in the two eras with circular blocks. All arms and the unchanged incumbent share the same paths within an era. Each fleet starts with $5,000, pays for evaluations and replacements, retains $2,100 buffer plus $1,500 reserve, and receives a 90% split subject to two-session settlement, 39% modeled tax and $50 monthly VPS. Unsettled amounts and account equity are excluded. Average the annual results within each resampled era. Recenter the paired bootstrap errors on each draw's mean to approximate repeated estimates with fixed sampling noise. Apply Romano–Wolf stepdown to four differences versus v3 and five versus zero including v3. Require the $1,500 advantage, positive simultaneous lower bound and adjusted p ≤ 0.05 (planning assumption s = 1). Count draws where at least one common arm passes. The 399 draws per cell give conditional estimates with coarse tails. The registered study uses 2,000 draws and host-assigned s.

| Drift | Price seed | Pricing | Clears at L=21 | Clears at L=63 |
|---|---|---|---:|---:|
| 0 | 20261222 | Base | 0/399 | 0/399 |
| 0.35 | 20261222 | Base | 1/399 | 0/399 |
| 0.35 | 20261222 | Base fee + 2 ticks per side | 0/399 | 0/399 |
| 0.35 | 20261322 | Base, second history | 0/399 | 0/399 |
| 0.80 | 20261222 | Base | 384/399 | 382/399 |

In the first moderate base simulation the less restrictive arms produced Globex and RTH signals on the same date 497 times out of 1,702. The stricter arms did so 318 times. These are opportunities before overlap and sizing.

With 21-session blocks, `c00_s35` averaged +$1,340 and +$3,940 annually by era, versus −$1,980 and −$3,136 for v3. The earlier era misses the $1,500 hurdle against zero. It also shows 1.5% ruin, no payouts in 55.6% of simulated fleet-years, and $4,699 worst-5% outlay, above the $4,500 ceiling. Adding two ticks per side cuts this arm's means to −$101 and +$838. All four arms lost money on average in the earlier era under this stress. Even at base cost the second history gives −$2,662 and +$457 for the same arm. No arm was added or retuned.

## Data boundary and reproduction

This pack has seen synthetic bars only. The incumbent and earlier MNQ studies already used development data. Treat prior research archives as seen. The host alone may score `mnq_unadj_dev_2019_20260731.parquet` and `mnq_nt_backadj_dev_2019_20260731.parquet` for `era_2020_2023` and `era_2024_2026`. Phase 2 authorizes zero holdout looks. Exclude everything from 2026-08-01T00:00:00Z, including the full `MNQ_m1.parquet`, later Databento bars and quotes, and unsliced session-volume files. The outcome-blind `execution_physics.json` snapshot contains zero booked trades.

From `research-harness/` inside the worker with `HARNESS_STATE` set, run the synthetic tests, optional power analysis and reservation preview as follows.

```bash
export PYTHONPATH=src:.
pack=phase2_r1_slot04_mffu_globex_rth_mnq
python3 -B -m unittest -v "packs.${pack}.test_synthetic"
python3 -B -m "packs.${pack}.test_synthetic" --power
python3 -B "packs/${pack}/run_study.py" --print-reservation
```

The preview's `params` field is the host's complete reservation design. Match the five outer fields for admission. After a host commit and reservation, the runner uses only the host feeds and writes `ledger/trials.jsonl` and `reports/study_report.md`. Synthetic integration tests use a temporary ledger and report.
