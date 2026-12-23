# EU-COR: European cash-open confirmed repricing continuation (MNQ, slot 09, DIFFERENT)

When European cash markets open, follow their first half-hour if it confirms the overnight move and is large for its
own recent history. Enter about 02:31 CT, leave at 07:25 CT. One trade a day at most, long or short.

No real bar has been seen. Everything below was fixed before any real-data result.

## 1. Study card

| Field | Value |
|---|---|
| `mechanism_key` | `mnq_european_cash_open_confirmed_repricing_continuation` |
| `mode` / reserves | `composite` / `lucid_bridge.UNMODIFIED_V9_RESERVES` |
| `param_grid` | `k050_s050`, `k050_s100`, `k100_s050`, `k100_s100` (section 4) |
| `grid_layout` | `[["k050_s050", "k050_s100"], ["k100_s050", "k100_s100"]]` |
| `delta_min` / `max_ruin_prob` / `max_outlay` | `1500.0` / `0.10` / `4500.0` |
| Eras | 2020-05-26 to 2023-12-31, and 2024-01-01 to 2026-07-31. Warm-up ends 2020-05-26 |
| Bootstrap | `B = min_bootstrap_for_study(s)`, blocks 21 and 63, horizon 252 |
| Primary / secondary bars | Databento unadjusted / NinjaTrader back-adjusted |

**What would make me drop it:** the gain over the incumbent is negative in either era, or the result only survives
without the `track2_4tick` or `half_edge` stress. After `KEEP` or `INSUFFICIENT_EVIDENCE` the grid is not changed and
rerun.

## 2. What the literature says

Paths are relative to the paper library root. Page numbers are those of the indexed text.

| Paper | Finding used | What it decides here |
|---|---|---|
| Boyarchenko, Larsen, Whelan (2022), *The Overnight Drift*, `rag/books/market-microstructure/2022_The-Overnight-Drift__403276.txt` | S&P futures earn 3.7% a year in the 02:00-03:00 ET hour, against 3.6% for the whole 16:15-09:30 ET overnight session (p.10-11). It is the only hour that stays significant after multiple-testing correction (p.3) | **No static long.** That hour is 01:00-02:00 CT, before this slot's window opens |
| Bondarenko, Muravyev (2020), *Market Return Around the Clock*, slides `rag/books/market-microstructure/2020_Market-Return-Around-the-Clock-A-Puzzle-and-an-explanation-CDI-Confere__edcbec.txt` and draft `rag/books/market-microstructure/2020_Market-Return-Around-the-Clock-A-Puzzle-March-29-2020-Working-Draft__c6e4aa.txt` | 23:30-03:30 ET earns 7.6% a year (t = 6.3) and the rest of the day -0.8% (slides p.1-5). The London open "permanently elevates volatility and volume" (draft p.19). US macro releases bring the largest one-minute volatility spikes, thinner depth and wider spreads (draft p.18-19) | A conditional, two-sided signal anchored to the London open, and an exit before the 07:30 CT releases |
| Gao, Han, Li, Zhou (2018), *Market Intraday Momentum*, `rag/books/momentum-trend-following/2018_Market-Intraday-Momentum__37d4d1.txt` | The first half-hour return predicts the last half-hour return. R-squared rises from 0.6% on low-volatility opens to 3.3% on high-volatility ones (p.11-12) | A 30-minute signal window, and the size threshold `open_impulse_k` |
| Li, Sakkas, Urquhart (2022), *Intraday Time Series Momentum: International Evidence*, `rag/books/momentum-trend-following/2022_Intraday-Time-Series-Momentum-Global-Evidence-and-Links-to-Market-Char__39add9.txt` | The effect is significant across 16 developed markets, and the US first half-hour predicts other countries' returns (p.2-4) | The effect is not US-only and crosses borders |
| Baltussen, Da, Lammers, Martens (2021), *Hedging Demand and Market Intraday Momentum*, `rag/books/momentum-trend-following/2021_Hedging-Demand-and-Market-Intraday-Momentum__623ba8.txt` | In 60+ futures, 1974-2020, the return since the previous close predicts the last half-hour, then reverts over the next days (p.1) | The overnight move must agree with the open, and the trade never outlives the morning |
| *Trends and Reversion in Financial Markets on Time Scales from Minutes to Decades* (2025), `rag/books/momentum-trend-following/2025_Trends-and-Reversion-in-Financial-Markets-on-Time-Scales-from-Minutes__cd7fb0.txt` | From 30 minutes to a few hours, weak trends persist and strong ones revert (p.31-32). From one hour up, this looks the same in European, US and Asian hours (p.21-22) | A holding time of hours, and thresholds that stop at the median move instead of chasing extremes |
| Lou, Polk, Skouras (2019), *A Tug of War*, `rag/books/asset-pricing-factors/2019_A-Tug-of-War-Overnight-Versus-Intraday-Expected-Returns__caa710.txt` | Overnight and intraday clienteles push prices persistently, and the pressure reverses when the other clientele takes over (p.2) | Be flat before US cash traders arrive |

**The gap.** None of these papers tests MNQ or this exact rule. The momentum papers predict the *last* half-hour of a
session, not the European morning, so this is an extrapolation. The best-documented overnight effect falls before the
assigned window.

## 3. Mechanism: who pays

- **Flow.** At 08:00 London (09:00 in Frankfurt and Paris) European funds can trade their own cash markets again. They
  adjust US index exposure through Nasdaq futures, and large orders are split over hours.
- **Who takes the other side.** Overnight dealers, who absorb the first wave with limited capital, and fast traders who
  fade the opening move. They give up some continuation in exchange for immediacy or a quick exit.
- **Why confirmation matters.** If Europe pushes the way Asia already moved, two sets of investors agree. If it pushes
  back, the information is mixed, and the rule stays out.
- **Why it should fade by the US morning.** The parent orders finish, and US flow takes over.

## 4. Exact rule

Minute `m` is the 1-minute bar closing `m` minutes after 17:00 CT. Every price difference stays inside one session, so
contract rolls and back-adjustment cancel.

1. **Anchor.** `E` = the bar closing at 08:00 Europe/London on the trading date: `m = 540` (02:00 CT), or `m = 600`
   (03:00 CT) in the weeks when US and European clocks disagree. A fixed 02:00 CT would be an hour early then.
2. **Moves.** `overnight = Close[E] - first open in 17:01-17:05 CT`. `opening = Close[E+30] - Close[E]`.
3. **Trailing scale**, from the last 60 full sessions (at least 40) before today: `typical` = median `|opening|`, and
   `span` = median high-low range from `E+31` to 07:25 CT.
4. **Trade** at the close of `E+30` if `overnight x opening > 0` and `|opening| >= open_impulse_k x typical`, in the
   direction of `opening`. It fills at the next bar's open.
5. **Stop** `max(2, round(stop_range_mult x span / 0.25))` ticks. **Target** 0, so only the evaluation goal caps it.
6. **Exit** at the 07:25 CT close, `m = 865`. The hard cap was 915.
7. **Skip** shortened sessions, and days with fewer than 25 of the 30 opening bars.

| Parameter | Values | Expected direction |
|---|---|---|
| `open_impulse_k` | 0.5, 1.0 | Higher: fewer trades, more edge per trade |
| `stop_range_mult` | 0.5, 1.0 | Higher: fewer stop-outs, fewer contracts, larger loss per contract when hit |

The 30-minute window, 60-session look-back, confirmation rule and 07:25 exit are fixed, not searched.

## 5. No overlap with the closed families

| Closed family | Why this is different |
|---|---|
| `vorb_vbreak2_inner_micro_tweaks` | Uses no VORB or VBreak2 rule, level or parameter. It is flat at `m = 865`. Their first possible fills are `m = 945` and `m = 1110`, so positions never coexist |
| `account_setting_grids` | Changes no account setting. Reserves and policy are the unmodified v9 defaults |
| `r173_rejected_mnq_rules` | Follows the overnight move instead of fading a sweep or gap, and never uses the last half-hour. **See the caveat below** |
| `v1_q2_stuck_relaxation` | Leaves the stuck-room rule alone |
| `spd011_passive_breakout_limits` | Enters at market on the next bar. No passive limit, no breakout level |
| `phase1_cross_instrument_es_rty` | Reads MNQ bars only. "Cross-market" describes the flow, not the inputs |

**Caveat for the host.** The registry says the R173 rejects include MNQ "momentum" and "impulse" rules. The R173 document
isn't mounted here, so I can't confirm that none of them traded the European morning. Check that before reserving.

## 6. NinjaTrader 8 sketch

```csharp
// SetDefaults: Calculate = Calculate.OnBarClose; EntriesPerDirection = 1; IsExitOnSessionCloseStrategy = true;
// Primary series: MNQ, 1 minute, trading hours "CME US Index Futures ETH", at least 120 days loaded.
// london = TimeZoneInfo.FindSystemTimeZoneById("GMT Standard Time"); central = ...("Central Standard Time");
protected override void OnBarUpdate()
{
    DateTime ct = TimeZoneInfo.ConvertTime(Time[0], Core.Globals.GeneralOptions.TimeZoneInfo, central);
    int m = (ct.Hour * 60 + ct.Minute - 1020 + 1440) % 1440;       // close stamp: 17:01 CT = 1, 02:00 CT = 540
    if (Bars.IsFirstBarOfSession)
    {
        FinishDay();                                               // push yesterday's |opening| and range, keep 60
        DateTime day = ct.AddHours(7).Date;                        // trading date
        DateTime open = TimeZoneInfo.ConvertTime(day.AddHours(8), london, central);
        E = open.Hour * 60 + open.Minute + 420;
        reference = m <= 5 ? Open[0] : double.NaN;
        closeE = opening = double.NaN; high = double.MinValue; low = double.MaxValue; openingBars = 0;
    }
    if (m == E) closeE = Close[0];
    if (m > E && m <= E + 30) openingBars++;
    if (m > E + 30 && m <= 865) { high = Math.Max(high, High[0]); low = Math.Min(low, Low[0]); }

    if (m == E + 30 && !IsShortenedSession(ct) && openingBars >= 25 && !double.IsNaN(closeE + reference))
    {
        opening = Close[0] - closeE;
        if (history >= 40 && (closeE - reference) * opening > 0 && Math.Abs(opening) >= K * Median(openings))
        {
            int stop = Math.Max(2, (int)Math.Floor(S * Median(ranges) / TickSize + 0.5));
            int qty = SizeFromStop(stop);                          // the existing v48 / v9 sizing, unchanged
            SetStopLoss("EUCOR", CalculationMode.Ticks, stop, false);
            if (qty > 0 && opening > 0) EnterLong(qty, "EUCOR");
            if (qty > 0 && opening < 0) EnterShort(qty, "EUCOR");
        }
    }
    if (m >= 865 && Position.MarketPosition == MarketPosition.Long) ExitLong("EUCOR");
    if (m >= 865 && Position.MarketPosition == MarketPosition.Short) ExitShort("EUCOR");
}
```

`IsShortenedSession`, `SizeFromStop`, `FinishDay` and `Median` are helpers still to be written. This sketch has not been
compiled, so Gate A is blocked until it is.

## 7. Risks and limits

- **The bar is high.** At about 90 trades a year (the `k = 0.5` rate on synthetic bars), one micro and all five accounts funded, $1,500 after tax takes roughly
  3 net points per trade. Fewer live accounts raise that.
- **Planted-edge check on synthetic bars.** With no edge, every arm moved the fleet by less than $50 a year. With 40
  points of planted continuation per trade, one era passed $1,500 for the two `k = 0.5` arms and the other era did not.
  The incumbent has no edge in those bars, so this is not a forecast.
- **It bets first.** The evaluation risks most of its room on each trade, and this sleeve trades before VORB. A sleeve
  without an edge would cost evaluations that VORB might have passed.
- **Strict gate.** Against the incumbent, neither ruin nor worst-5% outlay may rise at all.
- **Day overlap will look high.** `composite_overlap` counts days on which both traded (92% on synthetic bars). Time
  overlap is zero.
- **Missing exit bars.** The bridge raises if a position is still open and the 07:25 CT minute printed no bar. Skipping
  such days would be look-ahead. `run_study.py --preflight-only` lists them without scoring anything.
- **Wide stops in fast markets.** A funded account with $2,000 of room skips stops above 200 points.
- **Not modelled.** European-only holidays are treated as normal days. ECB and Bank of England decisions fall inside the
  holding window. Execution physics is still `UNCALIBRATED`.

## 8. Verification

`python3 -B -m unittest -v test_pack.py` runs 13 tests on synthetic bars: 302 sessions with 12 half-days and 19 clock-mismatch
days. They cover causality for every arm, a deliberately peeking version that must fail, the event contract,
hand-worked signals and fills, back-adjustment invariance, and the full bridge study on a temporary ledger.
