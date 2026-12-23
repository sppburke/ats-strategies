# Slot 08: fade rejected VWAP overshoots on balanced MNQ sessions

**Status:** Stage 1 design. No real MNQ bar has been read. Nothing here is evidence that the rule makes money.

**The idea in one paragraph.** When the first cash hour is directionless and its range is ordinary, price that runs at least two standard deviations from the cash-session VWAP and then closes back inside that band is more likely to be spent liquidity demand than news. The sleeve takes the other side for at most 60 minutes, with a hard stop. It is meant to earn on the choppy days when the incumbent breakouts lose, so it is scored as a composite with them.

## 1. Literature

Found with `scripts/query_papers_ro.py` (14,214 papers). Passages were checked in full through the script's own read-only connection. Paths are relative to `academic-papers/rag/books/`.

| Paper | What it reports | What it fixes here |
|---|---|---|
| **Do S&P 500 Options Increase Market Volatility? Evidence from 0DTEs** (Adams et al., 2026), `market-microstructure/2026_Do-S-P-500-Options-Increase-Market-Volatility-Evidence-from-0DTEs__6b256a.txt`, p. 4-5, 25-26 | Market makers' net gamma predicts stronger order-flow reversals in E-mini futures. The effect is significant for about 30 minutes and decays toward zero within the hour. With elevated hedging needs, hour-to-hour momentum returns tend to be negative | `HOLD_M = 60`. Holding longer adds risk without the documented effect |
| **Where Does Gamma Hedge Drive the Intraday Market Move?** (Park, 2024), `market-microstructure/2024_Where-Does-Gamma-Hedge-Drive-the-Intraday-Market-Move__f4078d.txt`, p. 18-20, 50 | Regresses the last half hour on the first. While price stays inside the market makers' gamma/theta break-even range there is no momentum but significant reversal. The momentum coefficient rises with displacement, and the break-even point sits at the 67.7th percentile of the sample | The balance filter, and `er_max = 0.16` (section 3) |
| **Hedging Demand and Market Intraday Momentum** (Baltussen, Da, Lammers, Martens, 2021), `momentum-trend-following/2021_Hedging-Demand-and-Market-Intraday-Momentum__623ba8.txt`, p. 4, 12 | Net-long-gamma market makers trade against the move, which can mean no momentum or even reversal. The rest-of-day return predicts the last half hour in the same direction | Who trades with us, and being flat by 14:30 CT, before that last half hour |
| **Momentum Exhaustion and Fair Value Reversion: An ADX-Conditioned VWAP Strategy in FX Markets** (Bhatti, 2026), `fx-currencies/2026_Momentum-Exhaustion-and-Fair-Value-Reversion-An-ADX-Conditioned-VWAP-S__85b530.txt`, p. 1-6 | VWAP-benchmarked desks supply mean-reverting liquidity when price leaves VWAP. Fading a strong trend brings severe adverse excursion. Defines VWAP on typical price | VWAP as the target, typical price, and waiting for exhaustion |
| **A Regime-Conditioned Statistical Mean Reversion Framework for Intraday FX Markets** (Bhatti, 2026), `fx-currencies/2026_A-Regime-Conditioned-Statistical-Mean-Reversion-Framework-for-Intraday__f31e44.txt`, p. 1-2 | Trade only when a standardized deviation passes a threshold and a trend measure is weak | The z-score trigger combined with a regime gate |
| **Optimal Mean Reversion Trading with Transaction Costs and Stop-Loss Exit** (Leung, Li, 2015), `statistical-arbitrage/2015_Optimal-Mean-Reversion-Trading-with-Transaction-Costs-and-Stop-Loss-Ex__f7baee.txt`, p. 1 | With a stop, the optimal entry region is a bounded interval strictly above the stop level | Entry only just inside the band, one sigma away from the stop |
| **Evaporating Liquidity** (Nagel, 2011), `market-microstructure/2011_Evaporating-Liquidity__88f670.txt`, p. 1-3 | Short-term reversal returns proxy for the returns from liquidity provision and rise with the VIX | Who pays: traders who demand immediacy |
| **Wyckoff 2.0** (practitioner, 2021), `practitioner-guides/2021_Wyckoff-2-0-Structures-Volume-Profile-and-Order-Flow__5ed99a.txt`, p. 795-800 | The narrower the first hour's range, the likelier a trending day | The lower limit on the opening range |

**Evidence against us.** *Beat the Market* (2025), `momentum-trend-following/2025_Beat-the-Market-An-Effective-Intraday-Momentum-Strategy-for-S-P-500-ET__865010.txt`, p. 1-9, trades *with* SPY moves that leave a "Noise Area". An unfiltered fade is the opposite trade, so the balance filter has to do real work.

**Limits of the support.** Adams et al. study the S&P 500. Park relates the last half hour to the first, not our 10:30-14:30 CT window. Baltussen et al. include Nasdaq-100 futures, but their gamma measure is for the S&P 500. The two Bhatti papers are FX, and the VWAP one leaves backtesting to future work. None of them tests this rule.

## 2. Mechanism

- **Who pays.** Traders who need immediacy late in a move: stop-outs, momentum chasers and urgent execution orders.
- **Why they keep paying.** They buy speed, not a forecast. On a day without news, VWAP-benchmarked desks and long-gamma hedgers lean the other way, so the displaced price tends to come back.
- **When it fails.** News. A trend day also starts with a pullback into the band. Hence the balance gate, the 90-minute excursion limit and the hard stop.
- **What would prove it wrong.** Fixed in advance in section 6.

## 3. Exact rules

`m` is minutes after 17:00 CT at the bar's close. All sums start at `m = 931`, the bar closing 08:31 CT.

1. **Skip** shortened sessions, a missing 08:31 open, and an opening hour with fewer than 55 of 60 bars.
2. **Balance, at `m = 990` (09:30 CT).** Over the 60 opening bars:
   - `ER = |C[990] - O[931]| / sum |C[t] - C[t-1]|`, with `O[931]` as the first point. Require `ER <= er_max`.
   - `width = max(H) - min(L)`. Require `0.60 <= width / median(width of the last 20 full sessions) <= 1.50`, with at least 10 of them.
3. **Bands.** With typical price `p = (H + L + C)/3`: `VWAP = sum(p v)/sum(v)` and `sigma = sqrt(sum(p^2 v)/sum(v) - VWAP^2)`.
4. **Trigger, `1050 <= m <= 1230` (10:30-13:30 CT).** All of these:
   - the previous bar closed at least `z_entry * sigma` from VWAP, and this one closes inside the band on the same side;
   - VWAP last traded no more than 90 minutes ago, and no signal has fired since it did;
   - the previous signal's exit minute has passed.
5. **Order.** Fade toward VWAP at the next open. `stop_ticks = round(sigma/0.25)`, `target_ticks = round(|C - VWAP|/0.25)`, `exit_m = m + 60`. Skip if `stop_ticks < 40` or `target_ticks < stop_ticks`.

The latest exit is `1230 + 60 = 1290` (14:30 CT), 75 minutes inside the `1365` limit.

### Two parameters, both monotonic

| Parameter | Values | Prediction |
|---|---|---|
| `z_entry` | 2.0, 2.5 | Higher: fewer trades, more points per trade |
| `er_max` | 0.16, 0.10 | Lower: fewer sessions, more points per trade |

- **Why 2.0.** With constant volume, a straight-line trend can only reach `sqrt(3) = 1.73` sigma from its own VWAP. With volume front-loaded as in the null model below, it reaches about 2.0. Passing the band takes acceleration, and 2.5 is clearly beyond a steady trend.
- **Why 0.16 and 0.10.** A driftless random walk of 60 steps has an average ER near `1/sqrt(60) = 0.129`. It stays under 0.16 on about 67% of days, close to Park's 67.7% break-even point, and under 0.10 on about 46%. That is an analogy, not a calibration: Park's range comes from option prices.

### Fixed constants

| Constant | Reason |
|---|---|
| Range ratio 0.60 to 1.50 | Narrow opens precede trend days. Very wide ones mean news |
| Excursion limit, 90 minutes | A price away from VWAP for longer has been accepted, not overshot |
| Hold, 60 minutes | The reversal effect fades within the hour |
| Stop, 1 sigma | About the 3-sigma line for `z_entry = 2.0`, where the overshoot reading is wrong |
| Minimum stop, 40 ticks | 10 points against at most 2.5 points of round-trip cost in the stress runs |

**Geometry was checked on a random walk, not on data.** With no drift, all four arms earn 0R within error (from -0.019 to +0.003, standard errors 0.015 to 0.023). With a small assumed pull, stops of 0.75 to 1.25 sigma and holds of 30 to 90 minutes give nearly the same signal-to-noise. There was nothing to tune, so the constants rest on the reasons above. That walk fires roughly 80 to 170 times a year before the range test. Real frequency is unknown.

## 4. No overlap with the closed families

`_fade` reads columns 931 to 1230 and nothing else. `test_reads_only_cash_bars_up_to_1330` scrambles every other column on every session and gets identical events.

| Closed family | Why this is different |
|---|---|
| `vorb_vbreak2_inner_micro_tweaks` | No opening-range or prior-range breakout. It trades against extension, and the incumbent's rules and code are untouched |
| `account_setting_grids` | No account setting is varied. Reserves stay at `UNMODIFIED_V9_RESERVES` |
| `r173_rejected_mnq_rules` | Overnight sweeps, gaps and the last half hour are out of reach of the columns read. There is no momentum or impulse entry. **Host check:** I could read only the registry's one-line summary of the eleven rules, not R173 itself. Confirm that no rejected "range" rule was a VWAP-band fade |
| `v1_q2_stuck_relaxation` | Stuck-account rules are untouched |
| `spd011_passive_breakout_limits` | Entry is a market order at the next open. The only limit order is the profit target |
| `phase1_cross_instrument_es_rty` | One MNQ grid. Any other instrument raises an error |

**It does interact with VBreak2.** The engine holds one position at a time, so an open fade can block a VBreak2 entry for up to 60 minutes, and the two will often disagree on direction. The composite score includes that cost.

## 5. NinjaTrader 8 sketch

```csharp
// Calculate.OnBarClose, 1-minute MNQ, CME US Index Futures ETH template.
protected override void OnBarUpdate()
{
    DateTime ct = ToChicago(Time[0]);                               // Time[0] is the bar's close
    int m = (ct.Hour * 60 + ct.Minute + 420) % 1440;                // minutes after 17:00 CT
    if (fadeOpen && m >= fadeExitM) ExitFade();                     // timed exit, market
    if (IsShortened(TradingDate(ct)) || m < 931 || m > 1230) return;
    if (m == 931) ResetSession(TradingDate(ct), Open[0]);           // sums, hi/lo, path, last, touched, fresh, outside
    if (session != TradingDate(ct)) return;                         // no 08:31 bar: skip the whole session

    if (m <= 990) {                                                 // opening hour
        path += Math.Abs(Close[0] - last); last = Close[0]; openBars++;
        hi = Math.Max(hi, High[0]); lo = Math.Min(lo, Low[0]);
    }
    double h = High[0] - open931, l = Low[0] - open931, c = Close[0] - open931, p = (h + l + c) / 3, v = Volume[0];
    sumV += v; sumPV += p * v; sumPPV += p * p * v;
    if (sumV <= 0) return;
    double vwap = sumPV / sumV, sigma = Math.Sqrt(Math.Max(sumPPV / sumV - vwap * vwap, 0)), gap = c - vwap;
    if (l <= vwap && vwap <= h) { touched = m; fresh = true; }
    int side = sigma > 0 && Math.Abs(gap) >= ZEntry * sigma ? Math.Sign(gap) : 0;

    if (m > 990 && !profileDone) {                                  // first bar after 09:30 CT, before any entry
        double er = path > 0 ? Math.Abs(last - open931) / path : 1, width = hi - lo;
        bool usable = openBars >= 55 && width > 0;
        balanced = usable && widths.Count >= 10 && er <= ErMax
            && width >= 0.60 * Median(widths) && width <= 1.50 * Median(widths);
        if (usable) widths.PushKeepLast20(width);
        profileDone = true;
    }
    if (balanced && side == 0 && outside * gap > 0 && fresh && m >= Math.Max(1050, freeM) && m - touched <= 90) {
        int stop = (int)Math.Floor(sigma / TickSize + 0.5), target = (int)Math.Floor(Math.Abs(gap) / TickSize + 0.5);
        if (stop >= 40 && target >= stop) {
            freeM = m + 60; fresh = false;                          // the signal is used even if the slot is busy
            if (Flat() && NoIncumbentOrder()) EnterFade(-outside, stop, target, exitM: freeM);  // v48/v9 sizing
        }
    }
    outside = side;
}
```

`EnterFade` sets `SetStopLoss` and `SetProfitTarget` in ticks from the fill before the market order. The harness prices a timed exit at the close of `exit_m`. NinjaTrader would fill it at the next open. A C# driver for this sleeve does not exist yet, so parity Gates A and B are blocked, not passed.

## 6. Preregistered study card

| Field | Value |
|---|---|
| `mechanism_key` | `balanced_open_vwap_overshoot_fade_v1` |
| `mode` | `composite`, `reserves_5 = lucid_bridge.UNMODIFIED_V9_RESERVES` |
| `param_grid` | `z200_er16` {2.0, 0.16}, `z200_er10` {2.0, 0.10}, `z250_er16` {2.5, 0.16}, `z250_er10` {2.5, 0.10}, as {`z_entry`, `er_max`} |
| `grid_layout` | `[["z200_er16", "z200_er10"], ["z250_er16", "z250_er10"]]`. Every arm has two neighbours |
| `delta_min` | $1,500 per year after tax, whole five-slot fleet |
| `max_ruin_prob`, `max_outlay` | 0.10, $4,500 |
| Eras | 2020-05-26 to 2023-12-31, and 2024-01-01 to 2026-07-31. Warm-up ends 2020-05-26 |
| Bootstrap | Blocks 21 and 63, `B = min_bootstrap_for_study(s)`, horizon 252, the bridge's default seed |
| Series | Primary: unadjusted. Secondary: NinjaTrader back-adjusted. The rules use only price differences, so the constant shifts between the two cannot change a signal |

**Incomplete sessions.** The engine prices a timed exit on the exact bar `exit_m` and raises if that bar is missing, which would fail the whole study. `run_study.drop_incomplete` therefore leaves out full sessions that lack a bar anywhere from `m = 1110` to `1290`. It checks only whether bars exist, and the incumbent and all arms share the same grid. The dataset name in the ledger and the JSON summary show what was dropped. **Host check:** a scored session dropped because of a trading halt, not a data gap, would hide tail risk, so review the listed dates.

**Decision.** Only the bridge's verdict counts, at `alpha_s = 0.10/(s(s+1))`. No arm, constant or window changes after the run.

**We drop the idea if** the lead arm returns `KEEP`, or the stricter `er_max` does not raise gross points per trade in both eras. The second check is a diagnostic to compute after the run, because the bridge does not report it.

**Most likely ways to fail.** Trend days that begin with a balanced hour. VBreak2 entries blocked at the wrong time. The rule that the composite may not raise the incumbent's worst-5% outlay: the evaluation book risks its whole room on each trade, so every stopped fade can cost an account.

**Execution.** `execution_physics.json` is `UNCALIBRATED`: 0 of the 30 verified v48 fills it needs. Fill costs are therefore assumptions, covered by the bridge's stress runs.

## 7. Stage 2, for the host

Commit the pack first, because the launcher refuses uncommitted code. Then, from `research-harness/`, outside 08:25-17:05 CT on weekdays:

```bash
scripts/run_phase1_worker.sh --slot 8 --pack phase1_slot08_balanced_vwap_revert \
  --study-script run_study.py \
  --mechanism balanced_open_vwap_overshoot_fade_v1 \
  --params-json '{"z200_er16":{"z_entry":2.0,"er_max":0.16},"z200_er10":{"z_entry":2.0,"er_max":0.10},"z250_er16":{"z_entry":2.5,"er_max":0.16},"z250_er10":{"z_entry":2.5,"er_max":0.10}}' \
  --delta-min 1500 --max-ruin 0.10 --max-outlay 4500
```

It writes `ledger/trials.jsonl` and `reports/decision.md`, and prints a JSON summary.
