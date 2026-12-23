# NY-lunch volatility squeeze, afternoon expansion breakout (Phase 1, slot 06, ADJACENT)

A quiet New York lunch, judged against its own history, marks a tight price box. When MNQ closes outside that box after 12:00 CT, in the direction the session is already going, the sleeve buys or sells the break and holds it to the 15:00 CT cash close. It runs in composite mode, added to the unmodified VORB + VBreak2 incumbent.

**Status:** written and tested on synthetic bars only. No real bar was read, so there is no performance claim here. The realistic outcome of the study is `INSUFFICIENT_EVIDENCE`; section 6 shows why.

## 1. Study card (preregistered)

| Field | Value |
|---|---|
| `mechanism_key` | `mnq_lunch_range_squeeze_afternoon_expansion_v1` |
| `mode` | `composite`, `reserves_5 = lucid_bridge.UNMODIFIED_V9_RESERVES` |
| Instrument | MNQ only |
| `param_grid` | `q35_s075`, `q35_s100`, `q50_s075`, `q50_s100` (below) |
| `grid_layout` | `[["q35_s075", "q35_s100"], ["q50_s075", "q50_s100"]]` |
| `delta_min` | 1500.0 USD per year for the five slots, or $300 per slot. The MNQ pack asked $250 per slot for a change that needed new code |
| `max_ruin_prob` | 0.10 |
| `max_outlay` | 4500.0 USD, below the $5,000 opening wallet |
| Eras | `era_2020_2023` 2020-05-26 to 2023-12-31, `era_2024_2026` 2024-01-01 to 2026-07-31 |
| Warm-up, blocks, B | `warmup_end_date="2020-05-26"`, blocks (21, 63), `B = min_bootstrap_for_study(s)` |

**The two parameters.** Each has two values, and each arm has two neighbours in the layout.

| Parameter | Values | Predicted effect of raising it |
|---|---|---|
| `squeeze_q`: highest rank of today's lunch-to-morning range ratio among the last 60 sessions | 0.35, 0.50 | More trades, less edge per trade, because the box is less unusually tight |
| `stop_frac`: stop distance inside the broken edge, in box widths | 0.75, 1.00 | Fewer stop-outs, fewer contracts, and slippage is a smaller share of the risk |

**Fixed constants, never swept:** morning window m 931–1050, box m 1051–1140, last trigger m 1245, exit m 1320, look-back 60 sessions, at least 90% of each window's bars present, penetration between 5% and 50% of the box, stop of at least 40 ticks, no profit target.

**Falsifiers.** Drop the idea, without a second grid, if any of these happens:

- the study returns `KEEP`;
- the stricter squeeze (`q35`) gains no more per trade day than `q50` (yearly gain against the incumbent divided by `generic_trade_days`), because then the squeeze adds nothing to a plain breakout;
- the gain is negative in either era, or changes sign on the back-adjusted feed.

## 2. Literature brief

All of these came from `scripts/query_papers_ro.py` (14,214 documents). Paths are relative to the library's `rag/books/`. The tool returns excerpts, so page numbers are the excerpt's, and I did not read whole papers.

**Lunch is quiet by the clock, so quietness alone is not a signal.**

- *Intraday Periodicity and Volatility Persistence in Financial Markets*, Andersen and Bollerslev, 1997 (`volatility-options-derivatives/1997_Intraday-Periodicity-and-Volatility-Persistence-in-Financial-Markets__d9e7f0.txt`, p.11). S&P 500 futures show a U-shape that repeats every 80 five-minute intervals, exactly one day. The authors warn that modelling intraday volatility without removing it is hazardous. **Used for:** ranking the lunch-to-morning ratio against its own last 60 sessions, not against a fixed number.
- *Volume-Driven Time-of-Day Effects in Intraday Volatility Models*, Martins, Virbickaitė, Nguyen and Lopes, 2025 (`volatility-options-derivatives/2025_Volume-Driven-Time-of-Day-Effects-in-Intraday-Volatility-Models__e1d1d9.txt`, p.4–5). On ES and NQ futures, the time-of-day effect is a fixed pattern plus a part that moves with activity. **Used for:** the split between the normal lunch lull and today's surprise.
- *Does Anything Beat 5-Minute RV?*, 2015 (`volatility-options-derivatives/2015_Does-Anything-Beat-5-Minute-RV-A-Comparison-of-Realized-Measures-Acros__daf371.txt`, p.3–4). Reports earlier work showing that the scaled high–low range is an unbiased and more efficient volatility estimator than a close-to-close return. **Used for:** measuring both windows by high minus low.

**Direction: moves that are under way tend to continue into the close.**

- *Hedging Demand and Market Intraday Momentum*, Baltussen, Da, Lammers and Martens, 2021 (`momentum-trend-following/2021_Hedging-Demand-and-Market-Intraday-Momentum__623ba8.txt`, p.8–9). Across futures markets, the return from the previous close up to the last half hour positively and significantly predicts the last half hour. *Intraday 0DTE Option Order Flow and S&P 500 Downside Risk*, 2026 (`volatility-options-derivatives/2026_Intraday-0DTE-Option-Order-Flow-and-S-P-500-Downside-Risk__b140ae.txt`, p.10–11) summarizes the cause: hedging by option dealers, volatility-target funds and leveraged ETFs, in more than 60 futures markets since 1974. It adds that dealers who are long gamma damp moves instead. **Used for:** taking the session's direction at noon, and holding through 15:00 CT.
- *Market Intraday Momentum*, Gao, Han, Li and Zhou, 2018 (`momentum-trend-following/2018_Market-Intraday-Momentum__37d4d1.txt`, p.27–28). The first half hour predicts the last one, in and out of sample, and more strongly on volatile days. **Used for:** dividing by the same morning's range. That favours active mornings instead of quiet months.
- *Beat the Market: An Effective Intraday Momentum Strategy for S&P 500 ETF (SPY)*, Zarattini, Aziz and Barbon, 2025 (`momentum-trend-following/2025_Beat-the-Market-An-Effective-Intraday-Momentum-Strategy-for-S-P-500-ET__865010.txt`, p.17–19). Intraday breakouts from a volatility-sized band did best when VIX was high (Sharpe about 1.5, and 3.5 above VIX 40). **Used for:** support for breakout entries with no profit target.

**Why the edge of a box matters.**

- *Stop-Loss Orders and Price Cascades in Currency Markets*, Osler, 2002 (`market-microstructure/2002_Stop-Loss-Orders-and-Price-Cascades-in-Currency-Markets__0132a1.txt`, p.9–10). Stop orders cluster just beyond obvious levels, and trends after crossing them are relatively fast. **Used for:** triggering just outside the lunch high or low.
- *When Do Stop-Loss Rules Stop Losses?*, Kaminski and Lo, 2014 (`portfolio-construction-risk/2014_When-Do-Stop-Loss-Rules-Stop-Losses__6e7778.txt`, p.2–3). A stop costs money on a random walk and helps only when returns are persistent. **Used for:** judging the stop as part of the momentum claim, not as free protection.

**Scheduled news falls inside the trigger window.**

- *Intraday Price Pressure and Order Flow Around U.S. Treasury Auctions*, Fleming, Liu and Nguyen, 2026 (`market-microstructure/2026_Intraday-Price-Pressure-and-Order-Flow-Around-U-S-Treasury-Auctions__93f9b1.txt`, p.10). Competitive bids close at 1:00 p.m. ET, which is 12:00 CT, the minute the box closes.
- *Pre-FOMC Uncertainty Accumulation: Evidence from 0DTE Options*, 2026 (`volatility-options-derivatives/2026_Pre-FOMC-Uncertainty-Accumulation-Evidence-from-0DTE-Options__b447b2.txt`, p.80–81). FOMC releases come at 14:00 ET and the press conference at 14:30 ET, which are 13:00 and 13:30 CT. **Used for:** the 50% chase limit, which skips a break that jumped.

**Evidence against the idea.**

- *Trading Price Action Trading Ranges*, Brooks (`practitioner-guides/nd_Trading-Price-Action-Trading-Ranges-Technical-Analysis-of-Price-Charts__779741.txt`, p.968): most breaks of a tight range fail within a bar or two. This is why the sleeve needs a minimum penetration, a direction filter and a stop well inside the box.
- *Day Trading with Short Term Price Patterns and Opening Range Breakout*, Crabel, 1990 (`practitioner-guides/1990_Day-Trading-with-Short-Term-Price-Patterns-and-Opening-Range-Breakout__f8dc61.txt`, p.726) tests narrow ranges against range expansion, but on daily bars and older markets. It is the origin of the squeeze idea, not proof that it works on MNQ at lunch.
- Volatility clusters. A quiet lunch predicts a quieter afternoon than average, not a wild one. The squeeze does not create an edge by itself. It only makes the box small relative to the rest of the day, so if afternoon momentum exists, each dollar of risk buys more of it.

## 3. Mechanism: who pays, and why they keep paying

1. **Range traders** sell the top and buy the bottom of a quiet lunch, with stops just outside. A break fills those stops, in the direction of the break.
2. **Large orders** split across the day trade less at lunch, when volume is low, and catch up in the afternoon. That flow keeps the side it had in the morning: the signs of market orders persist because large orders are cut into same-side pieces (*Market Impact as Anticipation of the Order Flow Imbalance*, 2014, `market-microstructure/2014_Market-impact-as-anticipation-of-the-order-flow-imbalance__42608e.txt`, p.2).
3. **Hedgers** who are short gamma, and leveraged ETFs, must buy after a rise and sell after a fall, mostly near the close. They trade because their mandate says so, not because of price.

Points 2 and 3 only help a break that agrees with the day, so the sleeve trades one side per session. The cited papers support each force in general, in currencies, equities or futures. The lunch pause and afternoon catch-up in point 2 is my inference. I found no paper that tests this setup on MNQ.

**Fit with the incumbent.** VORB's last fill minute is m 1049 and it is flat by about m 1096, before the box closes. VBreak2 needs a move of +45% or −12% of yesterday's range, so an up day gives it no signal until the session has gained 45% of yesterday's range. The sleeve can act on the smaller moves in between. The account holds one position at a time, so a sleeve trade blocks any VBreak2 entry until it exits, and the other way round.

## 4. The rule

All prices are whole ticks. `m` is minutes after 17:00 CT of the bar's close.

1. Skip shortened sessions and sessions missing more than 10% of either window's bars.
2. `M` = high − low over m 931–1050 (08:31–10:30 CT). `W` = high − low over m 1051–1140 (10:31–12:00 CT).
3. The lunch is a squeeze if at most `squeeze_q × 60` of the last 60 sessions that passed step 1 had a ratio `W / M` at or below today's. Today's ratio joins that list afterwards.
4. The side is the sign of the 12:00 CT close minus the session's first open. That open belongs to the same contract, so a roll never affects it.
5. The first close in m 1141–1245 (12:01–13:45 CT) at least `max(1 tick, 5% of W)` beyond the box on that side decides the session. If it is at most 50% of `W` beyond, enter at the next bar's open. If it is further, no trade.
6. The stop is `penetration + stop_frac × W`, at least 40 ticks: 1.00 puts it at the far edge of the box. There is no target; the evaluation still caps each trade at the $3,025 goal.
7. Exit at the close of m 1320 (15:00 CT). That is 45 minutes before the 15:45 CT limit and ahead of most after-close earnings. The cash-close minute is also one of the busiest, which matters because the engine raises if the exit bar is missing.

At most one trade per session. Overlaps with the incumbent are resolved by the bridge, incumbent first on ties.

## 5. No overlap with the six closed families

| Closed family | Why this is different | Checked by |
|---|---|---|
| `vorb_vbreak2_inner_micro_tweaks` | No 15-minute opening range, no 30-minute bars, no prior-day range, no VWAP. Decisions start at m 1141, after VORB's last fill at m 1049. The incumbent's code and settings are untouched | `test_shares_no_input_with_the_closed_families` doubles every earlier session's range: VBreak2's signals change, the sleeve's don't |
| `account_setting_grids` | Unmodified v9 reserves, fees, slots and payout policy | `test_end_to_end_lucid_smoke` |
| `r173_rejected_mnq_rules` | Needs a lunch squeeze ranked against its own history, which none of the listed labels describes. It is not a last-half-hour entry, an overnight sweep fade or a gap fade | Labels only, see below |
| `v1_q2_stuck_relaxation` | No change to stuck-room rules | Not touched |
| `spd011_passive_breakout_limits` | Market entry at the next open, never a resting limit | Event contract has no limit entries |
| `phase1_cross_instrument_es_rty` | Reads only the MNQ grid | `generate_events` has no other input |

**One check is left for the host.** The registry gives only labels for the R173 rules, and one of them is "range". The R173 file is not mounted here, so please compare lines 167–171 with section 4 before admitting the study.

## 6. What to expect, measured on synthetic bars

The synthetic sessions copy MNQ's clock, U-shape and tick size. They say what the sleeve costs, not whether it works.

**Per trade, after the $1.00 fee.** Eight synthetic histories, 12,000 sessions in all. R is the result divided by the trade's initial risk. Standard errors are 0.02 to 0.03R.

| Arm | Signals per year | No drift | No drift, 4 ticks slippage per side | With drift | With drift, 4 ticks per side |
|---|---:|---:|---:|---:|---:|
| `q35_s075` | 51 | −0.03R | −0.10R | +0.22R | +0.13R |
| `q35_s100` | 51 | −0.02R | −0.07R | +0.19R | +0.13R |
| `q50_s075` | 68 | −0.02R | −0.09R | +0.21R | +0.13R |
| `q50_s100` | 68 | −0.01R | −0.06R | +0.18R | +0.13R |

- **No drift** is a random walk after 12:00 CT. The sleeve loses only its costs there, which also argues against any hidden look-ahead.
- **With drift** adds a made-up 12 basis points in the noon direction by 15:00 CT. It shows the size of effect the sleeve needs, not one that exists.

**In fleet dollars, $1,500 a year is a demanding bar.** On synthetic afternoons built to trend, where the sleeve made +0.4 to +0.9R per trade, the five-slot fleet gained only about $180 to $1,480 a year over the incumbent. VORB and VBreak2 have little edge on synthetic bars, so real figures will differ.

**Statistical power is the main limit.** The composite fills roughly 35 to 45 sleeve trades a year on synthetic bars (`q50`), because VBreak2 already holds a position on the other signal days. One trade's standard deviation is about 1.25R, and the 2024–2026 era would hold about 90 to 120 trades. At study number 4, `alpha_s` is 0.005, so an edge needs to be about 0.3R per trade to pass in that era alone, and more at higher study numbers. A real edge of 0.10–0.15R would be worth having and would still come back as `INSUFFICIENT_EVIDENCE`.

**Two gates can reject it regardless of profit.** Against the incumbent, the bridge returns `KEEP` if P(ruin) or worst-5% outlay rises at all, by even a cent of outlay. On synthetic bars the worst-5% outlay rose in 36 of 44 comparisons, typically by $50 to $300. `KEEP` for that reason alone says something about evaluation fees, not about the breakout. It still ends the study.

## 7. NinjaTrader 8 sketch

One one-minute series, `Calculate.OnBarClose`, exchange time zone. `test_bar_by_bar_replay_matches` runs this same logic one closed bar at a time and gets the same trades as `strategy.py`.

```csharp
protected override void OnStateChange()
{
    if (State == State.SetDefaults)
    {
        Calculate = Calculate.OnBarClose;
        EntriesPerDirection = 1;
        IsExitOnSessionCloseStrategy = true;            // backstop only; the timed exit is at 15:00 CT
        SqueezeQ = 0.50; StopFrac = 1.00;
    }
}

protected override void OnBarUpdate()
{
    if (BarsInProgress != 0) return;
    int m = MinutesAfter1700Chicago(Time[0]);           // bar close time, 1..1380
    if (Bars.IsFirstBarOfSession)
    {
        anchor = m < 931 ? T(Open[0]) : (long?)null;
        side = 0; nM = nW = 0; mHi = wHi = long.MinValue; mLo = wLo = long.MaxValue;
        skip = IsShortenedSession(Time[0]);             // pinned CME calendar
    }
    if (skip) return;

    if (m >= 931 && m <= 1050)  { mHi = Math.Max(mHi, T(High[0])); mLo = Math.Min(mLo, T(Low[0])); nM++; }
    if (m >= 1051 && m <= 1140) { wHi = Math.Max(wHi, T(High[0])); wLo = Math.Min(wLo, T(Low[0])); nW++; }

    if (m == 1140 && nM >= 108 && nW >= 81 && mHi > mLo && wHi > wLo)
    {
        double ratio = (double)(wHi - wLo) / (mHi - mLo);
        bool squeezed = ratios.Count >= 60 && ratios.Skip(ratios.Count - 60).Count(r => r <= ratio) <= SqueezeQ * 60 + 1e-9;
        ratios.Add(ratio);                              // after the test: today never ranks against itself
        if (squeezed && anchor.HasValue) side = Math.Sign(T(Close[0]) - anchor.Value);
    }
    else if (m >= 1141 && m <= 1245 && side != 0)
    {
        long w = wHi - wLo, beyond = side > 0 ? T(Close[0]) - wHi : wLo - T(Close[0]);
        if (beyond >= Math.Max(1.0, 0.05 * w))
        {
            if (beyond <= 0.50 * w && Position.MarketPosition == MarketPosition.Flat)
            {
                int stop = (int)Math.Max(40, beyond + (long)Math.Floor(StopFrac * w + 0.5));
                SetStopLoss("LunchSqueeze", CalculationMode.Ticks, stop, false);     // measured from the fill
                if (side > 0) EnterLong(Contracts(stop), "LunchSqueeze");
                else          EnterShort(Contracts(stop), "LunchSqueeze");
            }
            side = 0;                                   // one decision per session
        }
    }
    if (m >= 1319 && Position.MarketPosition != MarketPosition.Flat) FlattenLunchSqueeze();
}
private long T(double price) => (long)Math.Floor(price / TickSize + 0.5);
```

- **Exit timing:** the bridge exits at the close of m 1320. The sketch submits the exit at the 14:59 CT close, so it fills in the 14:59–15:00 minute.
- **Sizing:** `Contracts(stop)` stands for the existing v48 and v9 sizing with this stop distance.
- **History:** `ratios` needs 60 full sessions before the first trade, so load at least 100 calendar days of bars.
- **One difference to decide when porting:** if the incumbent holds a position when the break comes, both the sketch and the bridge skip that session's trade.

## 8. Known limits

- R173 lines 167–171 still need a human check (section 5).
- The C# in section 7 is a sketch. It has not been compiled or run in NinjaTrader; only its logic was replayed in Python.
- FOMC days are not excluded, because no event calendar is part of the grid. The chase limit catches jumps but not whipsaws. There are about eight such days a year.
- `execution_physics.v1` is `UNCALIBRATED` (0 verified v48 fills), so slippage is tested only through the bridge's stress worlds.
- A missing 15:00 CT bar on a trade day would stop the study with an error. The strategy cannot check for it in advance without looking ahead.
- The history through 2026-07-31 has already been used by earlier MNQ studies. A pass would be provisional.

## 9. Host command for Stage 2

Commit the pack first; the launcher refuses uncommitted code. Run from `research-harness/`, outside 08:25–17:05 CT on weekdays:

```bash
scripts/run_phase1_worker.sh --slot 6 --pack phase1_slot06_lunch_squeeze_expand \
  --study-script run_study.py \
  --mechanism mnq_lunch_range_squeeze_afternoon_expansion_v1 \
  --params-json '{"param_grid":{"q35_s075":{"squeeze_q":0.35,"stop_frac":0.75},"q35_s100":{"squeeze_q":0.35,"stop_frac":1.0},"q50_s075":{"squeeze_q":0.5,"stop_frac":0.75},"q50_s100":{"squeeze_q":0.5,"stop_frac":1.0}},"grid_layout":[["q35_s075","q35_s100"],["q50_s075","q50_s100"]],"mode":"composite","fixed":{"morning_m":[931,1050],"box_m":[1051,1140],"trigger_last_m":1245,"exit_m":1320,"lookback":60,"min_bar_frac":0.9,"break_frac":0.05,"chase_frac":0.5,"min_stop_ticks":40,"target_ticks":0}}' \
  --delta-min 1500.0 --max-ruin 0.1 --max-outlay 4500.0
```

The run writes `ledger/trials.jsonl` and `reports/decision.md`. Its JSON summary includes `reservation_matches_pack`, which should be `true`.
