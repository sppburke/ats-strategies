# MES failed opening-range breakout fade on LucidPro $50K

**Preregistration for Phase 3, Wave 2, Slot 4.** Standalone MES versus no trade, five LucidPro slots. The family is `mes_orb_fade_lucid` and the mechanism is `mes_failed_opening_range_probe_fade_capped_stop_v1`. The planned first study has `s = 1`, `alpha_1 = 0.05` and `B = 2000`. Only synthetic bars have been scored for this pack.

**Expectation — low power for a modest, slow reversal.** With a planted two-basis-point reversal and a 30-minute half-life, the selected arms captured 1.49 gross ticks per trade. The round-trip fee alone costs 1.504 ticks. In five synthetic histories the mean annual change in the owner's wallet was **−$1,030 in 2020–2023 and −$988 in 2024–July 2026**. All five returned `KEEP`. The test asks whether real failures reverse far enough, soon enough, to clear the costs and payout rules.

## What would cause the reversal

An opening high or low can attract stop orders and breakout traders. A brief burst of aggressive orders can carry price through that level. If supply replenishes above the high, trapped buyers may sell as price comes back inside. The argument reverses at a low. Trend traders can keep taking this risk because genuine information shocks can sustain a breakout. Long-gamma dealers who hedge by selling rallies and buying dips could reinforce absorption. We take liquidity after the failure, so we pay for entry and miss the first part of the reversal.

The observable signal is a failed auction at a fixed opening boundary. **Dealer positioning is unobserved.** Neither the quiet-open filter nor the return inside establishes positive gamma, pinning at a strike or the identity of the trader on the other side. The competing explanations include ordinary liquidity replenishment, bid–ask bounce and trend continuation after a pullback.

### Evidence and limits

The first search used `python3 -B research-harness/scripts/query_papers_ro.py query` against the local academic-papers index. Search terms included “intraday market makers gamma order flow E-mini”, “opening range breakout false breakouts”, “liquidity sweep” and “intraday Heston liquidity imbalances”. The identifiers and page ranges below refer to that index.

- Adams, Dim, Eraker, Fontaine, Ornthanalai and Vilkov (2026), *Do S&P 500 Options Increase Market Volatility? Evidence from 0DTEs*, `6b256a`, pp. 31–34 and Tables 6–7, pp. 51–53. In 2018–2024 ES, higher SPX dealer gamma amplifies opposite-signed order flow after a market move. The flow effect is significant through 30 minutes. The high-minus-low gamma difference in their momentum measure is −1.055 bp over 30 minutes and −1.777 bp over 60. The high-gamma quartile alone has a 30-minute estimate of −0.606 bp with t = −1.34. These are differences in returns, with no executable MES entry rule. The authors warn that investors cannot observe their net gamma.
- [Heston, Korajczyk and Sadka (2010)](https://arxiv.org/abs/1005.3535), `755b6e`, pp. 10–11, Fig. 3. In US stocks only the first half-hour reversal survives the use of quote-based returns. Later transaction-price reversals can reflect bid–ask bounce. This supports a short horizon and makes slippage material.
- *Trading with Smart Money*, `70d82a`, pp. 1503–1516, describes the warning sign of a breakout immediately returning below the opening high. This is a practitioner illustration involving volume. Our rule uses price only. Zarattini, Barbon and Aziz (2024), `942301`, pp. 14–15, Fig. 4, find materially stronger five-minute stock breakout performance with high relative opening volume. Some breaks have follow-through.
- Sejersted and Rørtveit (2026), `d432de`, pp. 67–71, find their daily volatility association concentrated in short-gamma episodes and weak on long-gamma days. Their model-based daily proxy cannot resolve the intraday question. None of these sources establishes a profitable MES fade.

## Registered decision rule

All times are Chicago time. The feed labels one-minute bars by close, with minute 1 closing at 17:01 CT. Round each price **difference** from that session's 08:30 open to ticks. A price offset, including a different offset per session, leaves signals and bracket distances unchanged.

1. Form the 08:30–08:45 opening range from highs and lows at minutes 931–945. Let `W` be the median width in ticks of the previous 20 complete positive-width openings, excluding today. Skip zero-width openings, openings wider than `2W`, and days that end before 12:30. A shortened session with a complete range can inform later widths.
2. On closes from 08:46 through 11:30 inclusive, track the highest high and lowest low since the last strictly inside close. Arm each side on the first excursion of at least `max(4, ceil(probe_frac × W))` ticks beyond its edge. The first close strictly inside must arrive within 30 minutes of that probe. A wick and return on one completed bar qualify. An edge touch alone never confirms.
3. Reset both sides at every inside close. Require exactly one timely failure and room toward the midpoint. Short a failed high only above the midpoint, buy a failed low only below it. The engine enters at the **next bar open**. Issue up to four signals per session. Accounts skip signals while busy and may stop sooner under the fleet rules.
4. The stop distance is the absolute distance from the confirming close to the failed extreme plus two ticks, constrained to `[10, stop_cap_ticks]`. This scales with the realized excursion and its volatility-dependent trigger. Target the larger of one stop distance and the whole ticks left to the midpoint, rounded down. The engine anchors both distances to the actual fill. A gap or binding cap can put the stop inside the prior extreme.
5. Timed exit at the close 60 minutes after confirmation. Thus `1006 <= exit_m <= 1170 <= min(1365, session_end)` for all signals. Stop first on ambiguous bars, gap stops at the worse open, targets require trade-through. The runner repeats the decision with target first.

| Ordered control | Low | High | Predicted effect of increasing it |
|---|---:|---:|---|
| `probe_frac` | 0.10 | 0.20 | Require deeper penetration, expect fewer signals and more reversal per fill |
| `stop_cap_ticks` | 16 | 24 | Allow more adverse movement, expect smaller size and fewer stops |

The full 2 × 2 grid is `[[p10_c16, p10_c24], [p20_c16, p20_c24]]`. All other rules are fixed. The harness screens endpoints and every minute from 931 through 1170 before computing indicators on each MES feed, clipping requirements at the scheduled session end. This covers every possible entry and timed exit. The signal never tests a future bar for availability. The first 25 sessions of each screened feed warm the history independently.

## Exposure and net payouts

MES is $5 per point and 0.25 points per tick, or $1.25 per tick. At $2,000 of drawdown room the funded risk budgets are $150 before the floor locks and $200 afterward. The sizer floors budget divided by stop risk and applies room, fee, margin and 40-micro limits. Room changes through a funded life.

| Stop ticks | Risk per micro | Micros at 7.5% | Micros at 10% | Base cost of one stopped micro | With 1 tick of stop slippage |
|---:|---:|---:|---:|---:|---:|
| 10 | $12.50 | 12 | 16 | $14.38 | $15.63 |
| 12 | $15.00 | 10 | 13 | $16.88 | $18.13 |
| 16 | $20.00 | 7 | 10 | $21.88 | $23.13 |
| 20 | $25.00 | 6 | 8 | $26.88 | $28.13 |
| 24 | $30.00 | 5 | 6 | $31.88 | $33.13 |

Five to twelve micros describes a fresh funded account. A new evaluation can open 40, so one 24-tick nongap stop can cost $1,275.20 at base. The base case charges $1.88 round trip with zero slippage. Track 1 replaces that fee with $3.30 all-in. Track 2 keeps $1.88 and moves market fills by one or two ticks. A slipped entry moves both brackets. A nongap stop loses the stop distance plus exit slippage and fees. Timed trades pay both legs, limits have no exit slippage. Gap losses can exceed the table.

The five-slot simulation starts with $5,000 and buys evaluations for $156.10. The first slot must settle a receipt before the others can launch. Payout constraints include a $2,100 buffer, a 40% consistency test and a $500 minimum request. **Settled payouts** are the trader's 90% share credited after two sessions. **Annual cash** is the wallet change after evaluation purchases, $600 of annual operating costs and the harness's 39% tax escrow. Unsettled receipts and remaining account equity have no terminal cash value. Each year starts afresh.

## Synthetic power at the first family test

`power.py` builds minute OHLC from six substeps with standardized Student-t shocks (five degrees of freedom), an intraday volatility curve, persistent daily volatility, occasional 09:00 shocks and the pinned CME calendar. Annualized volatility assumptions range from 13% to 30%. The generator uses assumed yearly levels to convert basis points to ticks, independently of the strategy. MNQ shares shocks with MES at a nominal 0.90 correlation. The synthetic secondary MES feed repeats the same path with quarterly offsets, so it tests alignment and invariance only.

The experiment plants zero, 2, 6 or 12 bp of subsequent countertrend drift on every reentry after a 10%-of-median probe, regardless of whether an arm trades it. Drift decays exponentially from the following minute. Further failures can add to or offset outstanding drift. At an assumed index level of 5,450, 2 bp is 4.36 ticks in total. At a 30-minute half-life just 0.65 tick of that impulse arrives in seven minutes. Two bp is an illustrative modest case. Six and twelve bp are deliberately generous sensitivity checks. The five-minute variant tests faster absorption. Signal-triggered drift favors the hypothesis. The model lacks order-book depth, variable spreads, persistent news trends and independent feed errors.

Five independent histories use seeds 1–5, paired across assumptions. Each history goes through `run_prop_study` with four arms, two eras, `s = 1`, `B = 2000`, bootstrap seed 20261222, 252-session horizon and stride, and 21- and 63-session circular blocks for base. The synthetic primary contributes 1,034 and 668 scored sessions. The largest index matrix is 20,160,000 bytes. The bootstrap draws measure within-history uncertainty. **The power denominator is five histories per case.** Even zero detections in five leaves an exact two-sided 95% binomial upper bound of about 52%.

### Frequency, sizing and MNQ alignment at 2 bp with a 30-minute half-life

Means over five histories. A trade is a non-overlapping, single-micro base fill before account limits. Trades per year extrapolate the per-session rate to 252 sessions. Skip rates count overlapping signals. Stop, size and hold are averages of history medians. Size assumes a fresh funded account.

| Arm | Trades/session | Trades/year | Skipped | Stop ticks | Micros | Hold min | Gross ticks/trade | MNQ correlation | MES on MNQ losing days |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| p10_c16 | 1.84 | 463 | 11.1% | 16 | 7 | 5.2 | 1.39 | −0.057 | +$1.41 |
| p10_c24 | 1.69 | 426 | 18.3% | 24 | 5 | 7.2 | 1.45 | −0.066 | +$2.16 |
| p20_c16 | 1.37 | 345 | 3.5% | 16 | 7 | 5.4 | 1.33 | −0.056 | +$1.19 |
| p20_c24 | 1.29 | 324 | 9.4% | 24 | 5 | 8.6 | 1.40 | −0.072 | +$2.23 |

Each history aligned 1,702 dates, averaging 878.8 MNQ losing days. MNQ traded on 97.6–97.7% of MES trading days. Conditional dollars include flat MES dates. Under zero planted drift the four corresponding conditional means ranged from −$0.99 to −$0.24 even though correlations were slightly negative. Synthetic correlation alone gives little assurance of protection.

### Detection and annual fleet cash

The harness ranks by verdict and then by the weaker era's base cash at 21-session blocks. Rows average the selected lead in each history, which favors the winning arm. Era A is 2020–2023 and era B is January 2024 through July 2026. Dollar columns are annual means at 21-session blocks. “No approval” averages the larger of the two era probabilities of zero payout approvals. A separate replay of the identical bootstrap paths verifies settled dollars against the runner's after-tax cash. The [per-history results](reports/synthetic_power.csv) include both eras for each lead. Columns prefixed with `pooled_` cover the combined sample.

| B | Half-life | Planted bp | Gross ticks/trade | Settled/yr A | Settled/yr B | Cash/yr A | Cash/yr B | No approval | CHANGE |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2000 | 5 min | 2 | +3.24 | $1,309 | $2,050 | -$393 | $16 | 71% | 0/5 |
| 2000 | 5 min | 6 | +7.00 | $12,792 | $16,017 | $6,561 | $8,536 | 8% | 3/5 |
| 2000 | 30 min | 0 | +0.20 | $26 | $114 | -$1,090 | -$1,053 | 99% | 0/5 |
| 2000 | 30 min | 2 | +1.49 | $113 | $158 | -$1,030 | -$988 | 96% | 0/5 |
| 2000 | 30 min | 6 | +4.04 | $1,621 | $3,246 | -$174 | $760 | 63% | 0/5 |
| 2000 | 30 min | 12 | +6.22 | $8,151 | $12,113 | $3,712 | $6,115 | 18% | 1/5 |

In the slow 2 bp case, equally weighting the eras gives 0.107 approvals and $135.36 in annual settled payouts, less $505.67 in evaluations, $600 operating costs and $38.51 in tax escrow. That leaves about **−$1,009 per fleet year**. Across all 30 selected leads and both eras, the highest base 21-session estimate of ruin was 0.03% and the largest worst-5% mean outlay was $1,948.

### Sensitivity to costs and timing

Each cell averages the lower of the two era cash means **within** a history, calculated separately for each scenario. The half-edge stress moves entries adversely by half of the positive prior gross edge, rounded to ticks, and replays exits. All stresses use 21-session blocks.

| B | Half-life | Planted bp | Base 21 | Base 63 | Half edge | $3.30 fee | 1 tick | 2 ticks | $223 eval |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2000 | 5 min | 2 | -$498 | -$535 | -$1,082 | -$1,002 | -$1,079 | -$1,147 | -$755 |
| 2000 | 5 min | 6 | $6,561 | $6,258 | $801 | $4,429 | $3,935 | $731 | $6,286 |
| 2000 | 30 min | 0 | -$1,119 | -$1,115 | -$1,119 | -$1,139 | -$1,144 | -$1,147 | -$1,344 |
| 2000 | 30 min | 2 | -$1,054 | -$1,057 | -$1,102 | -$1,117 | -$1,131 | -$1,152 | -$1,269 |
| 2000 | 30 min | 6 | -$216 | -$239 | -$1,010 | -$803 | -$920 | -$1,090 | -$461 |
| 2000 | 30 min | 12 | $3,712 | $3,525 | -$366 | $1,547 | $1,056 | -$497 | $3,428 |

At 6 bp, detection went from zero to three histories out of five when the half-life fell from 30 minutes to five. Even the slow 12 bp case produced only one statistical `CHANGE`. The 30 synthetic studies produced four `CHANGE` and 26 `KEEP` verdicts. All synthetic results are non-actionable. The small sample and favorable planting procedure make these sensitivity checks, with no reliable estimate of real win rates.

## Decision and falsification

- The economic hurdle is `delta_min = $1,250` after tax per 252-session fleet year over no trade, or $250 per slot for new code. The absolute limits are `max_ruin_prob = 0.05` and `max_outlay = $2,500` on mean outlay in the worst 5% of years, half the opening wallet.
- Use the runner's statistical verdict unchanged. The same arm must clear the hurdle and have a positive simultaneous lower bound and Romano–Wolf adjusted p ≤ 0.05 against zero in **both** eras at **both** block lengths. The runner checks risk, neighboring grid cells, available overlap confirmation and positive cash under each mandatory stress. A target-first verdict flip yields `INSUFFICIENT_EVIDENCE`. The $127 evaluation is diagnostic. No account policy varies by arm.
- Report the per-era gross ticks from the supplemental non-overlapping trade table. If all arms earn at most 1.504 gross ticks per trade in both eras, the one-micro signal fails to cover even base fees. Compare the 16- and 24-tick caps at each matched probe fraction. Favor the tighter stop on economic grounds only if it improves both eras' owner cash. These explanations never override the runner.
- Compare each arm with the VORB/VBreak2 MNQ incumbent by **common trading date** after screening and independent warm-up. Use one micro per non-overlapping fill and deduct the base fees. Report aligned counts, participation, overlap rate, Jaccard, daily net correlation, number of losing MNQ days and mean MES net on all those dates, including flat MES days as zero. A nonnegative correlation or nonpositive conditional mean weakens the diversification hypothesis. These are diagnostics only. No MNQ input enters the MES signals, no paired portfolio is scored and Lucid has no MFFU news veto.

## Provenance and limitations

The read-only Phase 3 registry through sequence 12 showed three other MES studies with four arms each. The opening-range trend and intraday time-series momentum studies preceded this wave. The concurrent `mes_intraday_gamma_reversion` reservation uses later five-minute blocks and a cash-range extension toward VWAP on MyFundedFutures. It shares the broad reversion story. This family tests a one-minute reentry into the fixed first 15 minutes with an extreme-based bracket. No earlier reservation used this family or mechanism key. The host assigns the actual counter.

The brief reports losses in six of seven calendar years for the earlier 30-minute MES trend study, +0.34 correlation with MNQ and −$26 per micro on MNQ losing days. The registry confirms completion only. That result influenced the choice of direction, so data reuse and selection matter even with a separate family. Both sides of a breakout can lose after friction. Treat the historical archive as retrospective development evidence. No real bars or holdout data were accessed here. Phase 3 allows zero holdout looks.

**PROVISIONAL_PARTIAL_CONFIRMATION** applies to MES. The unadjusted feed can confirm common dates only within **2025-05-21 through 2026-07-31**. With no missing synthetic sessions the 25-session warm-up leaves 286 common dates from 2025-06-25. The real report determines the actual count after screening. There is no secondary confirmation in the first era. Even a statistical `CHANGE` cannot authorize action.

| Gate | Status | Evidence still needed |
|---|---|---|
| A | BLOCKED | Production strategy and offline parity replay |
| B | BLOCKED | Platform fills linked to the same bars |
| C | PARTIAL | Synthetic causality and offset checks pass. Real common-feed agreement and dropped dates remain unverified |
| D | UNCALIBRATED | Verified MES fills and execution costs. The harness labels its MES fee unverified |

## Reproduction

From `research-harness/` with `HARNESS_STATE` set, the following commands use synthetic grids and temporary ledgers. The reservation command prints the canonical design without reserving a study. Only the host-bound sweep may score development feeds.

```bash
export PYTHONPATH=src:.
pack=packs.phase3_r2_slot04_mes_orb_fade_lucid
python3 -B -m unittest -v "$pack.test_synthetic"
python3 -B -m "$pack.run_study" --print-reservation
runs=$(mktemp)
for bp in 0 2 6 12; do
    python3 -B -m "$pack.power" --bps "$bp" --half-life 30 --seeds 1 2 3 4 5 --B 2000 --out "$runs"
done
for bp in 2 6; do
    python3 -B -m "$pack.power" --bps "$bp" --half-life 5 --seeds 1 2 3 4 5 --B 2000 --out "$runs"
done
python3 -B -m "$pack.power" --table "$runs" --csv "packs/phase3_r2_slot04_mes_orb_fade_lucid/reports/synthetic_power.csv"
```
