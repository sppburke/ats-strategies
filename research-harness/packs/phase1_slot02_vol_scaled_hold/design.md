# Slot 02: opening noise-band trend with a volatility-scaled hold

**Question.** On five-slot LucidPro $50K, does an MNQ opening trend trade earn more per day when its holding time scales with volatility than when it always exits at 15:00 CT?

**Design in one line.** Three arms take the same entries, stops and targets. Only the exit minute differs: always 15:00 CT, earlier on hot days, or earlier on quiet days.

**Honest prior.** The likeliest verdict is `KEEP` (do not trade it). [Section 7](#7-what-to-expect) shows why, from synthetic bars. No real bar was read in this phase.

## 1. Literature

All eight were retrieved with `scripts/query_papers_ro.py` from the local library, and the figures were read in the paper's own text. Paths are under `/home/sean/git/academic-papers/rag/books/`.

| Paper | Finding | Used for |
|---|---|---|
| Zarattini, Aziz, Barbon, *Beat the Market: An Effective Intraday Momentum Strategy for S&P 500 ETF*. `momentum-trend-following/2025_Beat-the-Market-An-Effective-Intraday-Momentum-Strategy-for-S-P-500-ET__865010.txt` | The "noise area" is the mean absolute move from the open at the same time of day over 14 days (p.6), widened for the overnight gap (p.7). First entry at 10:00 ET. SPY 2007 to 2024: Sharpe 0.61 for the base version (p.10), 1.33 net with trailing stops and volatility sizing (p.2). Sharpe rises with VIX, from about 1.5 above 6 to 3.5 above 40 (p.17) | Entry rule. Case for holding longer on hot days |
| Gao, Han, Li, Zhou, *Market Intraday Momentum*. `momentum-trend-following/2018_Market-Intraday-Momentum__37d4d1.txt` | The first half-hour predicts the last. R² is 0.6%, 1.0% and 3.3% in low, medium and high first-half-hour volatility (p.11). Trading its sign alone has a Sharpe of 1.08 (p.4) | Same case: on quiet days there is little trend to hold for |
| Baltussen, Da, Lammers, Martens, *Hedging Demand and Market Intraday Momentum*. `momentum-trend-following/2021_Hedging-Demand-and-Market-Intraday-Momentum__623ba8.txt` | Across futures, the day's return so far predicts the last 30 minutes. In the S&P 500 this holds when dealers are short gamma, and it reverses over the next three days (p.1-3) | Who pays. Why the fixed clock is 15:00 CT and nothing is held overnight |
| Bianco, Renò, *Unexpected volatility and intraday serial correlation*. `market-microstructure/2006_Unexpected-volatility-and-intraday-serial-correlation__b44f01.txt` | S&P 500 futures, 1,975 days: unexpected volatility raises intraday serial correlation, **predictable volatility lowers it** (p.1, p.8) | The counter-case. Multi-day volatility is the predictable kind |
| Kyle, Obizhaeva, *Market Microstructure Invariance: Empirical Hypotheses*. `market-microstructure/2016_Market-Microstructure-Invariance-Empirical-Hypotheses__65cee5.txt` | Risk is transferred in business time, which passes faster in active markets (p.1-2). Their evidence is across stocks. Applying it across days is our extension | Case for a shorter hold on hot days |
| Kaminski, Lo, *When Do Stop-Loss Rules Stop Losses?* `portfolio-construction-risk/2014_When-Do-Stop-Loss-Rules-Stop-Losses__6e7778.txt` | A stop always costs money on a random walk and can pay only when returns persist (p.2-3) | A stop suits this trade only if the trend is real |
| Zarattini, Barbon, Aziz, *A Profitable Day Trading Strategy for the U.S. Equity Market*. `momentum-trend-following/2024_A-Profitable-Day-Trading-Strategy-For-The-U-S-Equity-Market__942301.txt` | Reports a 2007 to 2018 study on Taiwan index futures: a stop helped and a profit target hurt (p.5) | A far target |
| Harvey et al., *The Impact of Volatility Targeting*. `portfolio-construction-risk/2018_The-Impact-of-Volatility-Targeting__16052c.txt` | Scaling by volatility makes extreme returns rarer across 60+ assets (p.2) | Scaling stop and target with expected range |

## 2. Mechanism

**Who pays.** Dealers who are short gamma, and leveraged funds, must trade in the direction the market has already moved, and much of that trading waits for the close. They pay for the hedge, not for a view, so they keep doing it.

**Why the hold might depend on volatility.** The papers point both ways:

- **Trend persistence.** Continuation is stronger on volatile days (Gao, Zarattini). Quiet-day trends fade, so close those early. This is `quiet_days_shorter`.
- **Business time.** An active market finishes the same transfer of risk sooner, and predictable volatility lowers continuation (Kyle, Bianco). Close hot days early. This is `hot_days_shorter`.

**Prediction, fixed before any real bar.** `quiet_days_shorter` beats `hot_days_shorter`. It beats `fixed_clock` too only if quiet-day trends actually reverse. If they merely weaken, holding to 15:00 CT still wins.

## 3. Rules

Minutes `m` are bar closes counted from 17:00 CT. Look-backs use completed full sessions strictly before today.

| Step | Rule |
|---|---|
| Volatility state, fixed at 08:30 CT | `rho = sqrt(mean cash range of 5 days / its 120-day median × tonight's overnight range / its 120-day median)`, held within 0.5 to 2. Cash is 08:31 to 15:00 CT, overnight 19:01 to 08:30 CT |
| Decisions | Closes of `m` = 960, 990, 1020, 1050, 1080 (09:00 to 11:00 CT, half-hourly) |
| Long | Close above `max(cash open, overnight open) + 0.5 × mean absolute move from the cash open at this minute over 14 days` |
| Short | Mirror image, from the `min` of the two opens |
| Expected reach | `rho × 120-day median cash range × sqrt((1320 − m) / 390)` |
| Stop, target | Stop a quarter of the reach, at least 40 ticks. Target four stops |
| Exit | `m + floor((1320 − m) × min(1, rho ** horizon_eta))`, never after 15:00 CT |
| No trade | Shortened session, no bar at the decision minute, fewer than 400 overnight bars, or fewer than 120 past sessions |

Every price is a difference inside one session, so the unadjusted and back-adjusted series give the same rule. The overnight open stands in for Zarattini's prior close, which can belong to another contract on a roll day.

**Two choices are ours, not the literature's.** The band is half the published width, between Zarattini's 1.0 and Gao's zero, because a five-slot fleet that waits for its first payout is short of time. The stop fraction was picked for how it fits the account's risk limits. Both were set on synthetic bars, which say nothing about whether the edge exists.

## 4. Arms

One parameter, `horizon_eta`. Rising values shorten quiet days and lengthen hot ones.

| Arm | `horizon_eta` | Exit for a 09:00 CT entry when `rho` = 0.7 | 1.0 | 1.4 |
|---|---:|---|---|---|
| `hot_days_shorter` | -1 | 15:00 | 15:00 | 13:17 |
| `fixed_clock` (control) | 0 | 15:00 | 15:00 | 15:00 |
| `quiet_days_shorter` | +1 | 13:11 | 15:00 | 15:00 |

The two scaled arms make mirror-image cuts, so comparing them separates "scale with volatility" from "hold less on average".

## 5. Closed families

| Closed family | Why this is not it |
|---|---|
| `vorb_vbreak2_inner_micro_tweaks` | No opening range, prior-session barrier, VWAP or delayed entry, and none of their constants. `signals.py` is not used for our events |
| `account_setting_grids` | `UNMODIFIED_V9_RESERVES`, and no account setting varies |
| `r173_rejected_mnq_rules` | Not a fade, not a gap trade, and the last entry is at 11:00 CT, so not a last-half-hour rule. **Open item below** |
| `v1_q2_stuck_relaxation` | Stuck-room rule untouched |
| `spd011_passive_breakout_limits` | Market entry at the next open. No resting entry orders |
| `phase1_cross_instrument_es_rty` | Reads MNQ bars only and refuses any other symbol |

**Open item for the host.** The registry says R173 rejected eleven MNQ rules, including "momentum" and "impulse", but gives no definitions, and `R173_fasteval_sleeve3_non_mnq.md` is not mounted here. This is a momentum rule in the broad sense. Someone must compare it with lines 167-171 before admission. If R173 already tested a move from the cash open scaled by time of day, reject this pack.

Our trades will also often match VORB's side on the same morning. Standalone mode does not measure that, so measure it before proposing a combination.

## 6. NinjaTrader 8 sketch

One-minute MNQ, full ETH session, `Calculate.OnBarClose`. `test_pack.py` holds a bar-by-bar twin with exactly this state, and it reproduces every event of every arm.

```csharp
protected override void OnBarUpdate()
{
    int m = MinutesAfter1700Ct(Time[0]);                        // 1..1380, from the bar's close stamp
    if (Bars.IsFirstBarOfSession) CommitYesterdayAndReset();    // store ranges and |moves| if the session was complete

    foreach (int mark in Marks)                                 // a mark without a bar keeps the last close before it
        if (mark < m && cashOpen > 0 && !today.ContainsKey(mark)) today[mark] = Math.Abs(last - cashOpen);

    if (m >= 121 && m <= 930) UpdateOvernight(Open[0], High[0], Low[0]);
    if (m == 931) { cashOpen = Open[0]; rho = StateOrNaN(); }   // needs 120 past sessions and 400 overnight bars
    if (m >= 931 && m <= 1320) { UpdateCash(High[0], Low[0]); last = Close[0]; }

    if (Position.MarketPosition != MarketPosition.Flat)
    {
        if (m >= exitM) { ExitLong(); ExitShort(); }
        return;
    }
    int k = Array.IndexOf(Marks, m);
    if (k < 0 || double.IsNaN(rho) || IsShortened(Time[0])) return;

    today[m] = Math.Abs(last - cashOpen);
    double band = 0.5 * MeanOfLast14(moves[k]);
    int side = last > Math.Max(cashOpen, onOpen) + band ? 1 : last < Math.Min(cashOpen, onOpen) - band ? -1 : 0;
    if (side == 0) return;

    int left = 1320 - m;
    int stop = Math.Max(40, (int)Math.Round(0.25 * rho * medianRange * Math.Sqrt(left / 390.0) / TickSize));
    exitM = m + (int)Math.Floor(left * Math.Min(1.0, Math.Pow(rho, HorizonEta)));
    SetStopLoss(CalculationMode.Ticks, stop);
    SetProfitTarget(CalculationMode.Ticks, 4 * stop);
    if (side > 0) EnterLong(AccountSize(stop)); else EnterShort(AccountSize(stop));     // v48 or v9 sizing
}
```

The live exit order goes out when bar `exitM` closes and fills at the next open. The harness books that bar's close. The 2-tick and 4-tick stress runs cover the gap.

## 7. What to expect

Synthetic bars with a planted trend, means over 2 tapes of 1,790 sessions. Trade Sharpe is annualised, on one micro, before costs. These numbers describe the fleet, not the market.

| Planted trend | Trade Sharpe, `fixed_clock` | Net per year, base | Net per year, `half_edge` |
|---|---:|---:|---:|
| None | -0.2 | -$1,101 | -$1,104 |
| Weak | 0.9 | -$685 | -$1,007 |
| Medium | 2.0 | +$1,129 | -$795 |
| Hot days only | 2.8 | +$2,767 | -$512 |

- **The bar is above the literature.** Clearing `delta_min` against no trade needs a trade Sharpe a little over 2, and the arm must beat the incumbent by as much. The best published figure for this signal is 1.33 after costs, on SPY, with a trailing stop we cannot use here.
- **`half_edge` is the binding gate.** It is mandatory, and it still lost money at 2.8.
- **Fleet cash may not settle the horizon question.** The 90% interval on arm-against-arm cash was $750 to $1,200 a year either side with the weak trend, and $1,900 to $4,900 with the stronger ones, per era. So `run_study.py` also compares the arms in one-micro points per session, which the shared entries make sharper. On a full-length tape with the weak trend, points in the 2020-2023 era showed that the early exit on hot days cost money (-4.4 a session, interval -7.3 to -1.6) while cash could not tell (-$1.10 a day, interval -$6.06 to +$1.69). Neither comparison can change a verdict.
- **Running it has a price.** Each admitted study lowers the significance threshold for the next one, from 0.0050 at `s` = 4 to 0.0033 at `s` = 5.

**Falsifiers.**

- `quiet_days_shorter` does not beat `hot_days_shorter` in either era: the persistence story is wrong.
- Neither scaled arm beats `fixed_clock` in either era: close the scaled-hold idea. Do not retune look-backs, the `rho` limits or the exponent.

## 8. Study card

| Field | Value |
|---|---|
| `mechanism_key` | `mnq_open_noise_band_trend_vol_scaled_hold_v1` |
| `mode` | `standalone`, `reserves_5 = lucid_bridge.UNMODIFIED_V9_RESERVES` |
| `param_grid` | `{"hot_days_shorter": {"horizon_eta": -1.0}, "fixed_clock": {"horizon_eta": 0.0}, "quiet_days_shorter": {"horizon_eta": 1.0}}` |
| `grid_layout` | `["hot_days_shorter", "fixed_clock", "quiet_days_shorter"]` |
| `delta_min` | 1500.0 USD per year, after tax |
| `max_ruin_prob` | 0.10 |
| `max_outlay` | 4500.0 USD |
| Eras | `era_2020_2023` 2020-05-26 to 2023-12-31, `era_2024_2026` 2024-01-01 to 2026-07-31. Warm-up ends 2020-05-26 |
| Resampling | Blocks 21 and 63, `B = registry.min_bootstrap_for_study(study_s)`, seed 20261222 |
| Series | Primary `load_unadj_dev()`, secondary `load_nt_backadj("research")` |

**Sessions with a halt at an exit.** The fleet engine raises when there is no bar at a scheduled exit minute, and scaled exits can fall on any minute from 12:00 to 15:00 CT. `run_study.py` removes such sessions from the grid before anything is registered, for all arms and the incumbent alike, by checking only whether a bar exists. The dates are printed as `sessions_dropped`. Expect a few at most. If many appear inside the scored eras, treat the result as compromised.
