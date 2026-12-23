# Slot 04: leverage-effect volatility-regime asymmetric participation

**Status:** Stage-1 design. No real bar has been read, so nothing here is evidence that the strategy makes money.

## 1. What it trades

The regime comes from finished sessions only. Volatility is the mean of the last five sessions' realized variance. A session is **turbulent** when that mean ranks at or above `turb_quantile` among the previous 252 values, and **calm** otherwise.

| Sleeve | When | Side | Decision to exit (CT) | `m` |
|---|---|---|---|---|
| 1 `NIGHT_LONG` | The last US cash session closed below its open | Long | 23:00 to 03:00 | 360 to 600 |
| 2 `CALM_DAY_LONG` | Calm | Long | 09:00 to 15:00 | 960 to 1320 |
| 3 `TURBULENT_OPEN_SHORT` | Turbulent | Short | 08:00 to 09:00 | 900 to 960 |

- **Participation is asymmetric.** Calm sessions are never shorted. Turbulent sessions are short for one hour, then flat for the rest of the cash session, to stay out of the whipsaws.
- **Stop:** `stop_frac` × the median cash range of the last 14 full sessions, clipped to 25..100 points. There is no profit target. The evaluation still caps at its $3,025 goal.
- **Fallback row:** a stop wider than 37.5 points is followed by a 37.5-point row for the same decision. The ledger reaches it only when one micro no longer fits the wider stop, so the two rows never both trade.
- **Entries follow the clock.** There is no breakout, band, VWAP or momentum trigger.

## 2. Literature

All papers come from the local library through `scripts/query_papers_ro.py`. Paths are relative to `rag/books/`.

| Paper | Finding used | Where it enters |
|---|---|---|
| **The Overnight Drift**, Boyarchenko, Larsen, Whelan (2022), `market-microstructure/2022_The-Overnight-Drift__403276.txt` | S&P 500 futures return 0.46, 0.43 and 1.5 bp in the three hours from 00:00 to 03:00 ET, t = 2.8, 2.8 and 7.1 (p. 11). Overnight returns are positive on average from 00:00 to 04:00 ET (p. 9-10). "Market selloffs generate robust positive overnight reversals, while reversals following market rallies are much more modest" (p. 1-2) | Sleeve 1: hours, side and the down-day condition |
| Same paper | The 09:00-10:00 ET return is -1.2 bp, t = 2.6 as printed (p. 11), and is "large and negative but only during recessionary periods (2000-2003, 2007-2008 & 2009) and flat otherwise" (p. 3) | Sleeve 3: hour, side and the turbulent condition |
| **Leverage and Volatility Feedback Effects in High-Frequency Data**, Bollerslev, Litvinova, Tauchen (2006), `volatility-options-derivatives/2006_Leverage-and-Volatility-Feedback-Effects-in-High-Frequency-Data__4006d2.txt` | On five-minute S&P 500 futures, volatility correlates negatively with current and past returns "for several days". The reverse correlations are "generally negligible" (p. 1, 3) | Volatility marks the state that losses leave behind. It does not forecast the next return by itself, so each sleeve needs its own source of return |
| **A Simple Approximate Long-Memory Model of Realized Volatility (HAR-RV)**, Corsi (2009), `volatility-options-derivatives/2009_A-Simple-Approximate-Long-Memory-Model-of-Realized-Volatility-HAR-RV__0fdba4.txt` | Weekly volatility is the average of five daily values (p. 4). Forecasting performance is "remarkably good" (p. 1) | The five-session state |
| **Regime Changes and Financial Markets**, Ang, Timmermann (2011), `forecasting-methods/2011_Regime-Changes-and-Financial-Markets__d477b1.txt` | For excess equity returns "there is a high volatility regime that has, on average, low returns" (p. 14-15). The same page says equal means across regimes cannot be rejected | Sleeve 2 holds long only outside that regime |
| **When Do Stop-Loss Rules Stop Losses?**, Kaminski, Lo (2014), `portfolio-construction-risk/2014_When-Do-Stop-Loss-Rules-Stop-Losses__6e7778.txt` | If returns are a random walk, a stop always lowers expected return (p. 2) | The stop is account protection, not a source of edge |

**Evidence against the idea**

- **Costs:** in The Overnight Drift, buying 02:00-03:00 ET has a Sharpe ratio of 1.1 before costs and -0.5 after the bid-ask spread. 01:30-03:30 keeps 0.3 (p. 6).
- **The calm-day long is the weakest sleeve.** The same paper finds cash-session hours after 10:00 ET "flat and statistically indistinguishable from zero" over all days (p. 11). It rests on the mission's hypothesis that calm sessions are different, which this study tests.
- **Volatility timing often fails out of sample.** Across 103 equity strategies, volatility-managed portfolios "do not systematically outperform" (Cederburg, O'Doherty, Wang, Yan 2020, `portfolio-construction-risk/2020_On-the-Performance-of-Volatility-Managed-Portfolios__5f8268.txt`, p. 1).
- **Transfer:** these results are for the S&P 500, mostly before 2021. MNQ after 2020 is a different instrument and period.

## 3. Mechanism: who pays

- **Night:** after a selloff, dealers end the day long and want to be paid for carrying that inventory. They unload it to Asian and European buyers overnight. The premium is asymmetric because dealers absorb less risk after losses.
- **Turbulent open:** after several volatile sessions, margin calls, redemptions and volatility-target funds sell into the first liquid hour. Sellers who must trade pay for speed.
- **Calm day:** in calm markets there is little forced selling, and the equity premium accrues with small drawdowns. A long position is paid for bearing risk that is cheap to stop out.
- **Why this should help a funded account:** the $2,000 trailing floor ends an account through strings of losses. Turbulent sessions have the largest swings, and the pack is flat in them after 09:00 CT. The exception is the opening hour. It is the most volatile of the day, and sleeve 3 holds a short through it on purpose, so it is also the sleeve most exposed to a squeeze.

**Rough size.** At an index level of 20,000, the three night hours average about 5 points a night before conditioning, and the opening hour about 2.4 points. One micro pays 0.5 point in fees, plus 1 point at two ticks of slippage a side or 2 points at four. The margin is thin, which is why the slippage stresses matter most.

## 4. Fixed constants

None of these were searched.

| Constant | Value | Source |
|---|---|---|
| Realized variance | Sum of squared 5-minute log returns, 5-session mean | Five-minute sampling and weekly average, as in the papers above |
| Reference window | 252 values | One trading year. With the five-session mean it needs 257 full sessions, so trading can start on 2020-05-18 if every one is complete. Scoring starts on 2020-05-26 |
| Full session | Not shortened, at least 690 one-minute bars | Half of the 1,380 minutes |
| Night hours | 23:00 to 03:00 CT | 00:00 to 04:00 ET |
| Opening hour | 08:00 to 09:00 CT | 09:00 to 10:00 ET |
| Calm hours | 09:00 to 15:00 CT | The rest of the cash session |
| Entry grace | 15 minutes | Takes the first bar that prints. Almost always the scheduled one |
| Range window | 14 full sessions | About three weeks |
| Widest stop | 100 points | The incumbent VORB's own cap. $200 is 10% of a new account's room |
| Narrowest stop | 25 points | Costs at four ticks a side ($5) stay at a tenth of the $50 risk |
| Fallback stop | 37.5 points | $75 fits the 20% one-micro limit down to the $400 retirement line ($80) |

## 5. No overlap with the closed families

| Closed family | Why this pack is outside it |
|---|---|
| `vorb_vbreak2_inner_micro_tweaks` | VORB and VBreak2 enter when price breaks a range, confirmed by VWAP. This pack has no price trigger and uses none of their signals, barriers or targets |
| `account_setting_grids` | Every account setting stays at the incumbent's value, with `UNMODIFIED_V9_RESERVES` |
| `r173_rejected_mnq_rules` | No momentum, range, impulse or order-flow signal. No last-half-hour entry: the latest decision is at 09:15 CT. No sweep or gap condition: the night sleeve looks only at the last cash session's open and close |
| `v1_q2_stuck_relaxation` | Q2 changed the policy: the share of room one micro may risk, and the retirement line. Both stay at 0.20 and $400. The fallback row shortens this strategy's own stop to fit those limits |
| `spd011_passive_breakout_limits` | Entries are market orders at the next bar's open |
| `phase1_cross_instrument_es_rty` | Reads MNQ bars only. ES and SPY appear in the literature, never in the code |

**An earlier version failed this test.** Its day sleeve bought and sold half-hour closes outside a noise band. On synthetic bars, 43-45% of its day decisions fell within a minute of a same-side VORB or VBreak2 decision, so it was removed before any real bar was read.

**The current version trades independently of the incumbent.** On three edge-free synthetic histories (5,442 day decisions over two arms), a scheduled day trade shares an incumbent decision's side within one minute 15.7% of the time and opposes it 15.4% of the time. Within the same session the figures are 57.9% and 65.2%. Those are the rates of coincidence with a system that signals about four times a session.

**Other Phase-1 studies.** The registry held four finished cells when this was written (slots 5, 6, 8 and 9). None has this mechanism key. The nearest is slot 9, `mnq_european_cash_open_confirmed_repricing_continuation`, which follows an impulse after the European open. Sleeve 1 is a scheduled long that starts hours earlier and reads no impulse.

**Not verifiable from here:** the registry names the R173 rules but the R173 document is not mounted in the sandbox. Please compare sleeves 2 and 3 with its lines 167-171 before admission.

## 6. NinjaTrader 8 sketch

One-minute MNQ bars, `Calculate.OnBarClose`, CME index futures ETH hours, chart time zone US Central.

```csharp
protected override void OnBarUpdate()
{
    if (Bars.IsFirstBarOfSession) CloseSession();         // book the finished session: variance, cash range, cash body
    int m = ((int)Time[0].TimeOfDay.TotalMinutes + 420) % 1440;     // minutes after 17:00 CT
    AccumulateSession(m);                                 // 5-minute returns, cash high, low, first open, last close
    if (fullSessions < 257 || shortenedToday) return;     // shortenedToday comes from the pinned CME calendar

    if (m == 360 && lastCashBody < 0) TryEnter(+1, 600);  // the real code accepts the first bar up to 15 minutes late
    if (m == 900 && turbulent)        TryEnter(-1, 960);
    if (m == 960 && !turbulent)       TryEnter(+1, 1320);
    if (Position.MarketPosition == MarketPosition.Long && m >= exitM) ExitLong();
    if (Position.MarketPosition == MarketPosition.Short && m >= exitM) ExitShort();
}

void TryEnter(int side, int exit)
{
    foreach (int stop in stopTicks > 150 ? new[] { stopTicks, 150 } : new[] { stopTicks })
    {
        int micros = SizeFor(stop);                       // unchanged v48 / v9 sizing on verified room
        if (micros < 1) continue;
        SetStopLoss(CalculationMode.Ticks, stop);
        if (side > 0) EnterLong(micros); else EnterShort(micros);
        exitM = exit;
        return;
    }
}
```

- `turbulent` and `stopTicks` are computed once, when the session starts.
- Load about 400 calendar days of one-minute bars so a restart rebuilds the 257-session history.
- The engine books a timed exit at the exit bar's close. NinjaTrader fills it at the next bar's open.

## 7. Preregistered study card

| Field | Value |
|---|---|
| `mechanism_key` | `leverage_effect_rv_regime_scheduled_asymmetric_participation_v1` |
| `mode`, reserves | `standalone`, `lucid_bridge.UNMODIFIED_V9_RESERVES` |
| `param_grid` | `q67_k20`, `q67_k30`, `q80_k20`, `q80_k30`: `turb_quantile` 0.67 or 0.80, `stop_frac` 0.20 or 0.30 |
| `grid_layout` | `[["q67_k20", "q67_k30"], ["q80_k20", "q80_k30"]]`. Every arm has two neighbours |
| `delta_min` | $1,500 a year |
| `max_ruin_prob`, `max_outlay` | 0.10, $4,500 |
| Eras | 2020-05-26 to 2023-12-31, and 2024-01-01 to 2026-07-31. Warm-up ends 2020-05-26 |
| `B` | `registry.min_bootstrap_for_study(study_s)` |

**Expected directions, written before any result**

- **Higher `turb_quantile`:** fewer turbulent sessions. Each one lost turns an opening-hour short into a calm-day long. A test checks this session by session.
- **Higher `stop_frac`:** the same decisions with a stop at least as wide. It is hit less often, loses more when hit, and buys fewer micros.

**What would falsify the idea**

- `KEEP` on every arm: the pack fails a safety limit or a stress, or cannot reach `delta_min`.
- Shorts lose in turbulent sessions in both eras (`reports/lifecycle.json`): the opening-hour effect does not exist in MNQ.
- Calm-day longs lose in both eras: the core hypothesis is wrong.

After `KEEP` or `INSUFFICIENT_EVIDENCE` the study stops. The grid is not changed and rerun.

## 8. What was checked, on synthetic bars only

- `test_pack.py`: causality for every arm, event validity, an independent reimplementation that must match every event, hand-worked trades, and two end-to-end study runs.
- **The stop arms stay distinct.** The inherited grid (0.30 and 0.40, capped at 75 points) gave both arms the same day stop on 67-98% of decisions once the median cash range reached 300-400 points. A test now requires the arms to differ on more than 75% of decisions at ranges from 150 to 400 points.
- **Accounts without an edge.** On the same three histories, where prices have no drift or momentum, one-year account lives look alike for the pack and the incumbent:

| Edge-free synthetic bars, range over three histories | Pack (4 arms) | Incumbent |
|---|---:|---:|
| Evaluations passed | 35-40% | 35-37% |
| Median sessions to pass, when passed | 1 | 1 |
| Funded accounts lost before a first payout | 85-93% | 84-91% |
| Funded accounts that reached a payout | 2-14% | 7-12% |

**So the design does not lower the blowup rate by construction.** If it helps on real bars, the help has to come from the drifts in section 2. `reports/lifecycle.json` will show the same table on real bars.

**Not checked**

- Any edge on real bars.
- How often MNQ has no bar at 03:00, 09:00 or 15:00 CT. The engine cannot price a timed exit without one, so `run_study.py` drops those sessions for every arm and the incumbent, reports them, and stops if there are more than 30.
- Live slippage. `execution_physics.json` is `UNCALIBRATED`, with 0 of the 30 verified fills it needs.
