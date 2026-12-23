# Overnight drift after losing US sessions, with a looser first-payout day cap

Round 2, slot 3 (DEEPER). Written before any run of this pack on real bars.

**Claim.** Buying MNQ at 23:00 CT after a losing US cash session and selling at 03:00 CT adds at least $1,250 a year after tax to the unmodified VORB + VBreak2 fleet (five LucidPro $50K slots), provided a good night doesn't trip the $300 day cap and cancel the 09:00 CT VORB trade.

**What I expect.** `KEEP` is the likeliest verdict. The effect is real in the literature but small next to the costs and the bar set here. See [Why it may fail](#why-it-may-fail).

## Mechanism

- **Who pays.** Investors and hedgers who sell into a falling US close and want out immediately. Market makers take the other side only at a discount, because they must carry the position through the thin Asian hours.
- **Who takes it off them.** European participants, who arrive around 01:00-02:00 CT. As that inventory is sold on, the discount closes and the price drifts up. This sleeve carries the position through the last hours of the wait and sells into their arrival.
- **Why it persists.** The sellers are constrained, not mistaken. The first paper below also suggests that market makers' risk limits bind harder in selloffs, which would explain why prices reverse more after down days than after up days.
- **Why the cap matters.** The funded bot stops opening trades once the day's modeled profit reaches $300, and the night counts towards that day. In the first payout cycle the cap protects little: that payout needs $4,600 of profit (2,100 buffer + 2,000 reserve + 500 minimum request), so the 40% consistency rule allows a best day of $1,840. Later cycles can pay out after $500 of new profit, where a single $300 day already breaks the 40% rule. Those keep the $300 cap.

## Literature

All retrieved from the local library with `query_papers_ro.py`.

| Title | Topic | File | What it says here |
|---|---|---|---|
| The Overnight Drift (Boyarchenko, Larsen, Whelan, 2022) | market-microstructure | `library/market-microstructure/2022_The-Overnight-Drift__403276.pdf` | S&P 500 futures, 1998-2020. Returns concentrate at 02:00-03:00 ET (01:00-02:00 CT), 1.48 bp a day. Selloffs reverse strongly, rallies barely. One standard deviation more closing sell pressure adds 1.15 bp |
| Market Return Around the Clock: A Puzzle - March 29 2020 Working Draft (Bondarenko, Muravyev, 2020) | market-microstructure | `library/market-microstructure/2020_Market-Return-Around-the-Clock-A-Puzzle-March-29-2020-Working-Draft__c6e4aa.pdf` | The four hours from 23:30 ET (22:30 CT) earned 7.6% a year in 2004-2018, the rest of the day about zero |
| Market Return Around the Clock: A Puzzle - Internet Appendix (Bondarenko, Muravyev, 2021) | market-microstructure | `library/market-microstructure/2021_Market-Return-Around-the-Clock-A-Puzzle-Internet-Appendix__27168f.pdf` | **Against:** the drift survives when closing imbalance is zero (the first paper finds the opposite), and the VIX change drives imbalance out of a joint regression (t = 3.1 against -0.3) |
| Does Overnight News Explain Overnight Returns? (Glasserman, Krstovski, Laliberte, Mamaysky, 2025) | news-nlp-alt-data | `library/news-nlp-alt-data/2025_Does-Overnight-News-Explain-Overnight-Returns__9ac579.pdf` | **Against:** inventory can't explain all overnight outperformance in single stocks |
| Evaporating Liquidity (Nagel, 2011) | market-microstructure | `library/market-microstructure/2011_Evaporating-Liquidity__88f670.pdf` | Pay for providing liquidity rises with the VIX |
| When Do Stop-Loss Rules Stop Losses? (Kaminski, Lo, 2014) | portfolio-construction-risk | `library/portfolio-construction-risk/2014_When-Do-Stop-Loss-Rules-Stop-Losses__6e7778.pdf` | Without return persistence a stop lowers expected return. The stop here exists because the contract sizes from it, so it isn't swept |

The first paper tests nearly this trade: long 01:30-03:30 ET, only after negative closing order flow. Its Sharpe ratio was 1.8 before the bid-ask spread and 1.1 after it. The unconditional 02:00-03:00 ET trade fell from 1.1 to -0.5. That is why this sleeve trades only after down days and holds for four hours.

This study can't tell the two explanations apart, because the VIX tends to rise on down days. Both predict the same trade.

## Rule

| | Value |
|---|---|
| Signal | Prior session's change from the 08:30 CT open (`m = 931`) to the 15:00 CT close (`m = 1320`), in points. It must be negative, by at least `down_z` standard deviations. The deviation covers the 20 complete cash sessions before it |
| Entry | Decide on the bar closing 23:00 CT (`dec_m = 360`), fill at the next bar's open. Long only |
| Exit | 03:00 CT (`exit_m = 600`), 330 minutes before the cash open. No target |
| Stop | 30% of the median cash range of the last 20 sessions, at least 40 ticks. That is VORB's own yardstick and share, not a new number |
| No trade | The prior session closed early or is missing from the data, or a signal bar or the 23:00 bar is missing |

The incumbent's first decision comes at 09:00 CT, so the two never hold a position in the same bar.

## Grid

Four arms, two parameters. Everything else is fixed.

| | P1 cap $900 | P1 cap off |
|---|---|---|
| **`down_z` 0.0**, every down day | `z000_cap900` | `z000_capoff` |
| **`down_z` 0.5**, sharper selloffs | `z050_cap900` | `z050_capoff` |

- **`down_z` up:** fewer trades, each worth more, because more inventory was left at the close.
- **`f_day_cap_p1` looser ($900, then off):** at least as many entries on each first-cycle day, so the first payout comes sooner, with larger single days.

`f_day_cap_repeat` stays at $300, reserves at the unmodified v9 values, and risk fractions at v9.

## Preregistered thresholds

| | |
|---|---|
| `delta_min` | $1,250 a year after tax, for the whole five-slot fleet |
| `max_ruin_prob` | 0.08 |
| `max_outlay` | $4,500 |
| Baselines | `incumbent_v9` and `no_trade`. The same arm must beat both |
| Bootstrap | `B = min_bootstrap_for_study(s)`, at least 1,100 from `s = 10`. Blocks of 21 and 63 sessions |
| Significance | `alpha_s = 0.10 / (s(s + 1))` in every era and block length |

**Falsifiers.** Either of the first two ends the idea, with no new grid. The third ends the explanation, even if the money looks good:

1. No arm beats the incumbent in both eras under base pricing.
2. Every arm fails the four-tick slippage run (`track2_4tick`) in either era. The drift is then smaller than the cost of trading it.
3. At the same cap, `z050` keeps a smaller share of `z000`'s gain than of its trade days. Shallow down days then pay as well as sharp ones. Gains are `delta_vs_inc`, trade days are `composite_overlap`.

## Why it may fail

The Round-1 figures below come from the assignment. That pack isn't readable from this sandbox, so I haven't checked them. The README confirms only the direction. They were 3.66 points a trade (403 trades, 2020-2023) and 2.88 points (301 trades, 2024-2026).

1. **The bar is high.** At one micro and $1 a round trip, those figures come to $708 and $555 a year per funded account, or $389 and $305 after the 90% split and 39% tax. Five accounts, all funded all year, would make about $1,940 and $1,520. Slots spend part of the year in evaluation, so clearing $1,250 needs larger size or help from the cap.
2. **Friction takes most of it.** Four ticks a side plus the fee cost 2.50 points. That leaves 1.16 and 0.38 points a trade, if the Round-1 figures are gross.
3. **The night also trades the evaluation, at full size.** The engine sizes evaluation trades so that the stop costs all the remaining room. One stopped night ends a fresh evaluation before VORB has traded (`test_13`). The harness has no funded-only switch for an added sleeve.
4. **The cap is loosened for the first payout only.** From the second cycle on, a night worth $300 still cancels VORB (`test_15`). That takes 151 points at one micro, 76 at two and 51 at three.
5. **Clock changes.** For a few weeks a year the US and Europe change clocks on different dates. The first paper finds the effect moves to 04:00-05:00 ET then, after this exit.
6. **Transfer.** The papers study the S&P 500 and mostly end before this sample starts. The cash return also stands in for closing order flow, which the bars don't contain.

## What a good result would not prove

- **The gain may not come from the night.** The looser cap also lets VBreak2 trade after a VORB win, with no night trade involved (`test_16`). That is a change to the incumbent, close to the closed `account_setting_grids` family, and no arm isolates it. Comparing rows at the same cap isolates the shallow down days, and comparing columns isolates $900 against no cap. Going from $300 to $900 without the sleeve would need its own registered study before any promotion.
- **It isn't independent evidence.** Round 1 found this drift on the same development bars, in the same two eras. A pass is provisional until the holdout and forward trades agree.
- **Costs aren't calibrated.** `execution_physics.v1` holds no verified v48 fills, and the harness's quote windows cover daytime signals only, so the spread at 23:00 CT is unmeasured.

## Why this isn't a closed or tested family

- **`vorb_vbreak2_inner_micro_tweaks`:** no incumbent rule changes (`test_18`).
- **`account_setting_grids`:** the cap depends on the payout cycle and exists to admit a new sleeve. The overlap is described above.
- **`r173_rejected_mnq_rules`:** no sweep, gap, range or momentum trigger. The rule never looks at overnight prices.
- **`s = 7`, European open:** that followed the open's own impulse. This enters before it and leans against the prior day.
- **`s = 8`, volatility regime:** its night trade was scored without the incumbent, bundled with losing daytime shorts, and under the default $300 cap.

## Data handling

The engine raises an error if a timed exit lands on a minute with no bar, which would fail the study and spend its number. The strategy can't screen for that without looking ahead. `run_study.py` therefore gives such a session a flat, zero-volume 03:00 bar at its last close, and prints how many it added. VORB, VBreak2 and the yardstick come out identical (`test_12`).

## Running it

From `research-harness/`, after the pack is reviewed and committed. The launcher's default thresholds differ from these, so all three flags are needed:

```bash
P=phase1_r2_slot03_boyarchenko_night_comp
scripts/run_phase1_worker.sh --slot 3 --pack $P --study-script run_study.py \
  --mechanism mnq_overnight_inventory_drift_down_day_p1_cap_composite_v1 \
  --params-json "$(PYTHONPATH=src python3 -B packs/$P/run_study.py --print-reservation)" \
  --delta-min 1250 --max-ruin 0.08 --max-outlay 4500
```
