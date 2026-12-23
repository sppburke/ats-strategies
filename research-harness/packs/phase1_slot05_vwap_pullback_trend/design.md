# RTH session-VWAP pullback continuation

**Phase 1, slot 05 (ADJACENT), pack `phase1_slot05_vwap_pullback_trend`, MNQ only, composite with FastEval50K v48 + FastFunded50K v9**

Status: Stage 1 design. No real bar was read, so nothing here says whether the sleeve makes money. Stage 2 decides that.

## 1. Hypothesis

When MNQ has moved unusually far from its cash-session VWAP, large parent orders are probably still being worked in that direction. The first pullback toward VWAP that turns back within the trend is then more likely to continue than to fail, by enough to beat costs.

- **Who pays:** traders who fade the move toward VWAP, and early trend followers taking profit. Both supply liquidity to a buyer or seller who isn't finished.
- **Why they keep paying:** on most days no such order exists and fading to VWAP works, so the habit survives. They can't see which days are different until after the fact.
- **Falsifier:** the lead arm returns `KEEP` in Stage 2, which means every arm did. The gain over the incumbent or over not trading was then too small, too risky or gone after costs in at least one era. On `INSUFFICIENT_EVIDENCE` the incumbent also stays, and no parameter gets added.

## 2. Literature

All from the local 14,214-document library, through `scripts/query_papers_ro.py`. Paths are relative to `academic-papers/rag/books/`.

| Paper | Finding used here | Path |
|---|---|---|
| Sato & Kanazawa (2023), *Can we infer microscopic financial information from the long memory in market-order flow?* | Order signs stay correlated with a power-law decay, `C(τ) ∝ τ^-γ`. Splitting parent orders explains it: `γ = α - 1`, confirmed on Tokyo Stock Exchange data (p.1, 4) | `market-microstructure/2023_Can-we-infer-microscopic-financial-information-from-the-long-memory-in__b4c4d4.txt` |
| Tsaknaki, Lillo & Mazzarisi (2024), *Online Learning of Order Flow and Market Impact with Bayesian Change-Point Detection Methods* | On NASDAQ data, order flow falls into regimes that can be detected in real time, and price moves concavely in time and volume inside one (p.1) | `market-microstructure/2023_Online-Learning-of-Order-Flow-and-Market-Impact-with-Bayesian-Change-P__f594e4.txt` |
| Kato (2017), *VWAP Execution as an Optimal Strategy* | With volume added to the Almgren-Chriss model, trading at VWAP is optimal for a risk-neutral trader. That is why the benchmark attracts parent orders (p.1) | `execution-optimal-trading/2014_VWAP-Execution-as-an-Optimal-Strategy__7853a1.txt` |
| Zarattini, Aziz & Barbon (2025), *Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)* | Trade only outside a "noise area" built from the last 14 days' moves at the same minute. Replacing an opposite-band stop with current band plus cash-hours VWAP raised Sharpe from 0.61 to 1.24 and cut the hit ratio to 43% (p.6, 12-14) | `momentum-trend-following/2025_Beat-the-Market-An-Effective-Intraday-Momentum-Strategy-for-S-P-500-ET__865010.txt` |
| Baltussen, Da, Lammers & Martens (2021), *Hedging Demand and Market Intraday Momentum* | In 60+ futures over 45 years, the day's return so far predicts the last 30 minutes, with Sharpe ratios of 0.87 to 1.73 (p.19) | `momentum-trend-following/2021_Hedging-Demand-and-Market-Intraday-Momentum__623ba8.txt` |
| Gao, Han, Li & Zhou (2018), *Market Intraday Momentum* | SPY's first half-hour predicts its last with an R² of 1.6%, rising to 3.3% with a second predictor when early volatility is high (p.3-4) | `momentum-trend-following/2018_Market-Intraday-Momentum__37d4d1.txt` |

**Evidence against, from the same library**

- **VWAP can attract price instead of launching it.** Bhatti (2026), *Momentum Exhaustion and Fair Value Reversion* (`fx-currencies/2026_Momentum-Exhaustion-and-Fair-Value-Reversion-An-ADX-Conditioned-VWAP-S__85b530.txt`), builds the opposite trade: fade a stretched move back to VWAP. It reports no empirical results (p.1-2), so it's a competing mechanism, not a refutation.
- **A VWAP stop alone is worse than VWAP plus the band.** In *Beat the Market* it lowers Sharpe from 1.35 to 1.17 (p.39-40).
- **The best-documented intraday momentum is in the last half-hour,** which this sleeve may not trade (section 4). The papers support trends within the day in general. None of them tests this entry.

## 3. Rule

`x = (H+L+C)/3`. VWAP and `σ` are the volume-weighted mean and standard deviation of `x` from the 08:31 CT bar on. `σ_ref` is the median `σ` at the same minute over the last 20 earlier full sessions. For a long, with shorts mirrored:

1. **Trend.** From 09:00 CT, a close at least `trend_z × max(σ, σ_ref)` above VWAP. `σ` makes the move large for today, and `σ_ref` makes it large for a normal day.
2. **Pullback.** A later close at or below `VWAP + pull_z × σ`.
3. **Resume.** The first close above the previous five bars' highs. It must be between 10:30 and 13:30 CT, above VWAP, with VWAP above the cash open.
4. **Cancel.** A close more than `0.25σ` below VWAP ends the trend. It then takes a new step 1.

The order goes in at the next bar's open. The stop is the distance from the deciding close to `VWAP - 0.25σ`, held between 80 and 400 ticks. The target is twice the stop. Whatever is left closes at 14:30 CT (`m = 1290`). There is one decision per session and none on a shortened session.

## 4. No overlap with the closed families

Checked against `closed_families` in `registry/phase1_lucid_mnq.jsonl`. At design time the registry held only its genesis row, so no other cell had been reserved.

| Closed family | Why this isn't it |
|---|---|
| `vorb_vbreak2_inner_micro_tweaks` | No opening range, no prior-session range barrier, no 30-minute signal clock. The incumbents' events and code are unchanged. VBreak2 also reads VWAP, but the full-session one, as a side filter on a breakout |
| `account_setting_grids` | No account setting varies. Reserves are `UNMODIFIED_V9_RESERVES` |
| `r173_rejected_mnq_rules` | See below |
| `v1_q2_stuck_relaxation` | The stuck-room rule is untouched |
| `spd011_passive_breakout_limits` | Entry is a market order after a pullback. There is no resting entry order |
| `phase1_cross_instrument_es_rty` | Only MNQ bars are read |

**R173 is the closest neighbour and needs the most care.** It rejected momentum, range and impulse rules, a last-half-hour rule, overnight sweep fades and gap fades. The registry gives one-line descriptions, not the rules themselves.

- **Momentum and impulse rules buy strength.** Here a strong move never triggers an entry. It only arms the side, and price must then give back at least `trend_z - pull_z` (0.5 to 1.5) sigmas.
- **The last half-hour is never held.** Every position is flat by 14:30 CT, when that window opens. A 15:00 CT exit would have collected the best-documented effect in section 2, but R173 already rejected that effect on MNQ.
- **It isn't a fade, and it reads no overnight bar.** Entries are with the trend, and the first bar used closes at 08:31 CT.

The host should compare this rule with the R173 source text before admitting it, because that file isn't mounted in Stage 1.

## 5. Preregistered study card

| Item | Value |
|---|---|
| `mechanism_key` | `rth_session_vwap_sigma_pullback_continuation_v1` |
| `mode` | `composite`, `reserves_5 = UNMODIFIED_V9_RESERVES` |
| Arms | `trend_z` ∈ {1.5, 2.0} × `pull_z` ∈ {0.5, 1.0} |
| `grid_layout` | `[["tz150_pz050","tz150_pz100"],["tz200_pz050","tz200_pz100"]]` |
| `delta_min` / `max_ruin_prob` / `max_outlay` | $1,500 a year / 0.10 / $4,500 |
| Eras | 2020-05-26 to 2023-12-31, and 2024-01-01 to 2026-07-31. Warm-up ends 2020-05-26 |
| Feeds | Primary `load_unadj_dev()`, secondary `load_nt_backadj("research")`. A full session with no 14:30 CT bar is dropped by date, because the engine aborts on it. The ledger's `dataset_id` lists any such date |
| Resamples | `min_bootstrap_for_study(s)`, blocks of 21 and 63 sessions |

```json
{"tz150_pz050":{"trend_z":1.5,"pull_z":0.5},"tz150_pz100":{"trend_z":1.5,"pull_z":1.0},"tz200_pz050":{"trend_z":2.0,"pull_z":0.5},"tz200_pz100":{"trend_z":2.0,"pull_z":1.0}}
```

**Expected directions**

- **Raising `trend_z`** removes signal days and should raise the average trade.
- **Raising `pull_z`** adds signal days, widens the stop and should lower the average trade.
- The effect on the number of days follows from the rule, and `test_pack.py` checks it. The effect on the average trade is the prediction Stage 2 tests.
- 1.5 and 2.0 sit either side of √3 ≈ 1.73, where a perfectly straight line ends up under constant volume. The lower value accepts a steady trend. The higher one wants acceleration.

**Fixed values.** These are choices too, so they're listed. None was compared with an alternative on real data.

| Value | Reason |
|---|---|
| Entries 10:30 to 13:30 CT | VORB can't fill after 10:30. The last entry leaves an hour before the exit |
| Exit 14:30 CT | Stays out of the last half-hour. VBreak2 stops at the same minute |
| First trend bar 09:00 CT | Thirty bars before `σ` is used |
| 20 sessions, at least 10 | The same window and minimum as the incumbents' yardstick |
| Five-bar resumption | A five-minute high or low |
| `0.25σ` cancel and stop | One level for both, so a trade ends where its reason does |
| Stop 80 to 400 ticks | At 80, the 4-tick stress costs 10% of the stop. VORB caps its own risk at 100 points |
| Target 2 stops | The incumbents' funded ratio. It never blocks a fresh evaluation from passing in one trade, which takes at most 1.98 stops, even at the $3.30 fee |

**Host command for Stage 2**, from `research-harness/` after this pack is committed:

```bash
scripts/run_phase1_worker.sh --slot 5 --pack phase1_slot05_vwap_pullback_trend --study-script run_study.py \
  --mechanism rth_session_vwap_sigma_pullback_continuation_v1 \
  --params-json '{"tz150_pz050":{"trend_z":1.5,"pull_z":0.5},"tz150_pz100":{"trend_z":1.5,"pull_z":1.0},"tz200_pz050":{"trend_z":2.0,"pull_z":0.5},"tz200_pz100":{"trend_z":2.0,"pull_z":1.0}}' \
  --delta-min 1500 --max-ruin 0.10 --max-outlay 4500
```

## 6. NinjaTrader 8 sketch

`Calculate.OnBarClose` on a one-minute MNQ series. `StreamingTwin` in `test_pack.py` is this handler in Python. It gets one closed bar per call and makes the same decisions as `strategy.py` in every arm.

```csharp
protected override void OnBarUpdate()
{
    int m = MinutesAfter1700Ct(Time[0]);                       // close stamp, 1..1380
    if (IsNewTradingDate()) { ArchiveSigmaIfFullSession(); ResetSession(); }
    if (shortenedSession || m < 931 || m > 1230) return;
    if (m == 931) cashOpen = Open[0];
    if (double.IsNaN(cashOpen)) return;                        // no 08:31 bar, no anchor

    double x = (High[0] + Low[0] + Close[0]) / 3 - cashOpen;   // offset keeps the squares small
    v += Volume[0]; pv += x * Volume[0]; ppv += x * x * Volume[0];
    double mean = pv / v, sigma = Math.Sqrt(Math.Max(ppv / v - mean * mean, 0));
    sigmaToday[m] = sigma;                                     // carried forward over a missing minute
    double away = Close[0] - cashOpen - mean;

    if (side != 0 && side * away < -0.25 * sigma) { side = 0; pulledBack = false; }

    bool resumed = cashBars >= 5 && (side > 0 ? Close[0] > MAX(High, 5)[1]
                                   : side < 0 && Close[0] < MIN(Low, 5)[1]);
    if (resumed)
    {
        if (pulledBack && !decidedToday && m >= 1050 && side * away > 0 && side * mean > 0)
        {
            int stop = (int)Math.Min(Math.Max(Math.Ceiling((side * away + 0.25 * sigma) / TickSize - 1e-9), 80), 400);
            decidedToday = true;
            TryEnter(side, stop, 2 * stop, exitMinute: 1290);  // existing sizing, brackets and flat check
        }
        pulledBack = false;                                    // one resumption per pullback
    }
    if (side != 0 && side * away <= PullZ * sigma) pulledBack = true;
    if (m >= 960 && history.Count >= 10 && sigma > 0
        && Math.Abs(away) >= TrendZ * Math.Max(sigma, MedianOfLast20(m)))
        side = away > 0 ? 1 : -1;
    cashBars++;
}
```

An incumbent position blocks this entry, and an incumbent wins a tie on the same bar, exactly as the bridge orders them.

## 7. What Stage 1 checked

| Check on synthetic bars | Result |
|---|---|
| Bridge causality suite, every arm | Pass, plus truncated-future probes at real decisions. A version that peeks five bars ahead fails it |
| One-bar-at-a-time twin of section 6 | Same decisions as `strategy.py` in every arm |
| Six exits worked out by hand in the bridge engine | Stop, gap through the stop, target, target touched but not passed, both in one bar, timed |
| Mirrored prices, and prices shifted by a constant | Only the side flips, and nothing changes |
| Holes in the bars, half-days, a missing 08:31 bar | No crash, and no decision on a missing bar |
| `run_study.py` on synthetic sessions from June 2023 to July 2026, with 12 resamples and a planted 14:30 gap | Runs to a report. The gap's date is dropped and appears in the ledger. The full window and resample count haven't been run |

**No edge where none exists.** On 2,400 sessions of driftless random prices, before costs, the average trade is within 1.3 standard errors of zero in every arm. A look-ahead or a generous fill would show up here as profit.

| Arm | Trades | Signals a year | Mean, in stops | Standard error | Median stop | At the 400-tick limit |
|---|---:|---:|---:|---:|---:|---:|
| `tz150_pz050` | 967 | 102 | -0.026 | 0.041 | 44.8 pts | 2% |
| `tz150_pz100` | 1,371 | 144 | +0.026 | 0.033 | 61.5 pts | 15% |
| `tz200_pz050` | 694 | 73 | +0.028 | 0.049 | 48.8 pts | 2% |
| `tz200_pz100` | 1,001 | 105 | +0.048 | 0.038 | 69.0 pts | 19% |

These frequencies and stops come from the synthetic generator. Real ones will differ.

**One bug was found and fixed.** The bridge's causality suite passed while the twin and the mirrored prices disagreed with `strategy.py` on up to three sessions per arm. Rounding on the first cash bar could make `σ` NaN, which dropped that session from `σ_ref`. It touched 21 of 219 sessions on the test grid. A test now covers it.

## 8. Known risks

- **It can displace VBreak2.** One position at a time means a sleeve trade open at 11:30 CT blocks a VBreak2 entry then. The gain over the incumbent already includes this, and `overlap` in the Stage 2 summary shows how often both trade the same day.
- **VORB can block it.** VORB may hold until about 11:15 CT. A blocked decision isn't retried that day.
- **Wide stops on volatile days.** At 400 ticks a fresh evaluation gets 10 micros and needs about 152 points to pass in one trade, so many will end at the timed exit instead.
- **Costs are uncalibrated.** `execution_physics.json` reports `UNCALIBRATED` with 0 of 30 required v48 fills. The 2- and 4-tick stress runs stand in for real slippage.
