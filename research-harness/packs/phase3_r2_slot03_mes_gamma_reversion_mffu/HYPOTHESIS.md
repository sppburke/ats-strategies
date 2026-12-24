# MES failed extensions toward cash-session VWAP

**Prediction.** After a large move away from the session's volume-weighted price starts to fail, MES will retrace far enough to cover execution costs. The fade should also make money on days the MNQ incumbent loses. These are separate tests. An offset to MNQ alone cannot justify replacing the no-trade baseline.

| Phase 3, slot 3, wave 2 | Preregistration |
|---|---|
| Pack | `phase3_r2_slot03_mes_gamma_reversion_mffu` |
| Mechanism | `mes_failed_cash_range_extension_vwap_fade_v1` |
| Family | `mes_intraday_gamma_reversion`, first study `s = 1`, `alpha_1 = 0.05`, zero family prior trials |
| Wrapper | Standalone MES on three MyFundedFutures Rapid EOD $50K slots, preset 21 |
| Baseline and stakes | No trade. Require at least $900 more annual after-tax bank cash across the fleet, ruin probability at most 5%, mean outlay in the worst 5% at most $4,500 |
| Status | Design and synthetic checks only. The host assigns the study number and verifies the reservation before loading bars. |

## Why a reversal might pay

Urgent buyers can push prices up through stops. Once that buying subsides, dealers who are long gamma may sell futures to rebalance their hedges. The reverse applies to a selloff. Continuing demand for immediacy and repeated hedge adjustments could sustain the pattern. Informed trading or short-gamma hedging could instead keep pushing price away from the mean. The strategy waits for a price turn and avoids exceptionally wide sessions.

**Gamma is unobserved.** The test uses price and volume only. It cannot identify dealer positions, infer a specific strike, or establish what caused a reversal.

I searched the local academic index with `python3 -B research-harness/scripts/query_papers_ro.py query` for pinning, dealer gamma, intraday overreaction, VWAP reversion and liquidity provision. The most useful evidence and its limits are below.

- [Adams et al., *Do S&P500 Options Increase Market Volatility?*](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5641974) (local 2026 version, pp. 4–5 and 32–34, Table 7) link higher net market-maker gamma to stronger E-mini order-flow reversal and weaker, sometimes negative, momentum. The order-flow effect fades within about an hour. Their momentum statistic does not estimate profits on these brackets.
- [Golez and Jackwerth (2012)](https://www.sciencedirect.com/science/article/pii/S0304405X12001365) document both pinning and movement away from strikes around different expirations. A daily VWAP is only a reference price. Bhatti (2026, local FX paper `85b530`, pp. 3–4) motivates using it as an execution benchmark. Neither study validates this MES rule.
- [Grant, Wolf and Yu (2005)](https://doi.org/10.1016/j.jbankfin.2004.04.006) find US index futures reversals after large opening moves, with much weaker evidence after costs. Their opening shock differs from this later intraday signal.
- [Nagel (2011)](https://www.nber.org/papers/w17653) interprets equity reversals as compensation for supplying liquidity. [Dai et al. (2023)](https://www.nber.org/papers/w30917) find faster initial reversals in higher volatility. The normal-range filter could discard profitable opportunities. Baltussen et al. (2021, local `623ba8`, p. 12) find late momentum especially on negative-gamma days. We exit by 14:30 CT.

## Trading rule

Minutes run from 17:00 Chicago on the preceding day. Start at the 08:31 close (`m = 931`). Use one-minute HLC3 weighted by positive volume as the VWAP approximation. Calculate the weighted standard deviation of the same prices, σ, and running high minus low, R. All prices enter as tick differences from the first cash close. Skip invalid inputs and require valid closes at both signal times. A constant shift, even a different whole-tick shift each session, leaves decisions unchanged.

1. On the preceding five-minute close require a nonzero range and an absolute gap from VWAP of at least `entry_range × R`. Use the range and VWAP then available.
2. Five minutes later require the close to turn against that extension, stay on the original side of VWAP, and close strictly inside the current band with a smaller absolute gap. A rising average alone cannot qualify. Reject the trade if R now exceeds the median 08:30–15:00 range of the previous 20 non-shortened sessions.
3. Sell above VWAP or buy below it at the next available open. Permit the first qualifying signal per block. Decisions run every five minutes from 09:30 through 11:00, flat by noon, then noon through 13:30, flat by 14:30. Skip blocks that cannot finish. Allow 60–150 minutes from decision to scheduled exit.
4. Round `stop_sigma × σ` to whole ticks and bound it to 22–30. Round 80% of the remaining gap to ticks and cap it at twice the stop. Skip if this target is smaller than the stop. Both distances attach to the actual fill. Evaluation may shorten the target for a daily or pass objective. The first stop, target, scheduled exit or earlier applicable firm deadline ends the trade.

| Ordered control | Values | Expected effect of raising it |
|---|---|---|
| `entry_range` | 0.50, 0.55 | Fewer, more extreme extensions and higher gross profit per trade |
| `stop_sigma` | 0.75, 1.00 | Wider or equal stops for a given signal, fewer stop-outs and smaller or equal size |

The four combinations form a 2 × 2 grid. A uniform straight-line move with equal volume ends half a range from its average and never turns. The second row demands a larger dislocation. A synthetic design check at 0.65 produced only ten signals in 15 months on one path. I dropped that setting before reservation. The earlier draft also explored sigma bands, block counts, stop floors, target fractions and the range filter on simulations. There are no other actable variants.

## Account and execution

MES moves $5 per point, or $1.25 per 0.25-point tick. The stop budget is $27.50–$37.50 per micro before friction. Base uses $1.90 round trip and zero slippage. The $3.30 fee stress is separate from the one- and two-tick slippage runs. The default is one tick per marketable leg. A limit target must trade through. At one tick each on entry and a timed exit, total friction is $4.40 per micro.

The host sizes each funded account from remaining drawdown room, with a 30-micro ceiling, `fDayCap = 0` and the separate evaluation rules intact. At the reference states below the risk budget binds. Other balances, losses or the cash cushion can move size outside 4–12.

| Funded state | Room | Risk | Micros at 22 / 26 / 30 ticks |
|---|---:|---:|---:|
| New | $2,000 | 7.5% | 5 / 4 / 4 |
| At floor lock | $2,000 | 10% | 7 / 6 / 5 |
| After payout at the modeled reserve | $3,500 | 10% | 12 / 10 / 9 |

The wrapper starts with $5,000, uses a provisional $165 evaluation fee and provisional zero balance basis. The $900 hurdle is $300 per slot per year, as in round 1. The $4,500 limit leaves $500 of wallet capacity. SafetyFlat is 15:05 CT (`m = 1325`). For known Tier-1 releases at minute t the funded bridge vetoes decisions from t−6 through t+5, blocks late fills and flattens by t−5. Evaluation uses the ordinary schedule.

## Inference and prior exposure

- I read the Phase 3 registry without modifying it. This family has no earlier reservation. The supplied round-1 MES breakout lost in six of seven calendar years, showed +0.34 daily net correlation to MNQ and averaged −$26 per micro on MNQ loss days. That prompted this study. Reversing a losing strategy does not recover its costs.
- Phase 1 also studied an MNQ balanced-open VWAP overshoot fade. This study independently tests failure of a cash-range extension under a normal-day range constraint. It uses no incumbent events or policy changes. The common VWAP idea and prior use of the 2020–2026 development period make this retrospective evidence.
- The host screens each feed separately and warms up 25 sessions. Extra required minutes are 931, 1140, 1260 and 1290 for MES and 1095, 1096, 1290 and 1291 for MNQ, subject to session end. Minute 1260 bounds delayed MES entries. Eras are 2020–2023 and 2024 through 2026-07-31. The primary is back-adjusted MES. Compare the unadjusted secondary on common dates only. The MNQ incumbent uses its own unadjusted feed.
- Use paired 252-session years, circular blocks of 21 and 63 sessions, bootstrap seed 20261222 and `B = 2000`. Require the same arm to pass both base eras and block lengths with Romano–Wolf adjusted p ≤ `0.10 / (s × (s + 1))` (0.05 at s = 1), positive adjusted lower bounds and the cash hurdle. Risk, adjacent-arm, secondary agreement, half-edge, fee, slippage and target-first checks use 21-session blocks. Report the host verdict unchanged.
- **Falsifiers.** A `KEEP` ends this grid. An inconclusive result leaves the baseline in place. Reject the offset hypothesis if the host-selected arm has nonnegative daily net correlation or nonpositive mean net on MNQ losing days. Undefined diagnostics leave the offset unconfirmed. Never select a different arm from these diagnostics.
- **PROVISIONAL_PARTIAL_CONFIRMATION** applies only to the common-session window `2025-05-21..2026-07-31`, further reduced by screening and independent warmup. Earlier results have no secondary confirmation.
- **PROVISIONAL_INCOMPLETE_NEWS** applies throughout. The supplied schedule starts FOMC coverage in 2026 and has no in-sample CPI or payroll dates. Midday positions could span missing historical announcements. Either restriction bars an actionable change, even after a statistical `CHANGE`.
- The holdout starts at `2026-08-01T00:00:00Z`. Phase 3 allows zero looks. No raw or post-cutoff feeds, live deployment or portfolio combination are part of this pack.

## Synthetic checks

### Diversification

The bridge computes `daily_net_corr` and `cond_pnl_on_mnq_losing_days` for **every arm** against the unchanged MNQ incumbent. Intersect scored trading dates, sum net dollars from non-overlapping funded trades at one micro, and use zero for an inactive day. A scratch counts as activity. The conditional mean includes every common day with negative MNQ net, even if MES was flat. Also inspect aligned, active, overlapping and losing-day counts, overlap rate and Jaccard index. MNQ never enters the strategy or its ranking.

A separate control buys or sells an MES breakout of the first 30 minutes plus a 5% range buffer, with a 40% range stop (16-tick floor), and exits by 15:00. On synthetic random walks for 2022–2024, seeds 1–5, all four fades had negative correlation to this control. Across the 20 comparisons, daily correlations ran from −0.229 to −0.099 and mean net per micro on breakout losing days from +$0.81 to +$4.78. These are related trades on the same simulated path.

Against the **synthetic MNQ incumbent**, results varied across the three full-history random walks. The following are ranges across seeds 1–3. Each row reports net MES dollars per micro on MNQ losing days.

| Arm | Trades per 252 sessions | Median stop in ticks | Daily net correlation | Conditional net |
|---|---:|---:|---:|---:|
| `r50_s075` | 150–174 | 22–24 | −0.177 to −0.106 | −$0.03 to +$2.95 |
| `r50_s100` | 149–172 | 26–30 | −0.182 to −0.113 | +$0.38 to +$3.05 |
| `r55_s075` | 99–112 | 22–24 | −0.154 to −0.071 | −$0.53 to +$2.52 |
| `r55_s100` | 99–111 | 25–30 | −0.161 to −0.074 | −$0.68 to +$2.33 |

Three of the twelve conditional means were negative despite consistently negative correlation. Every arm lost money on the base fleet simulation in both eras on all three random walks. The shared price shocks make these checks useful for testing the diagnostics. Real diversification is unresolved.

### Detection sensitivity

The unit suite runs the full bridge on short samples in both eras. A random walk returned `KEEP` for every arm. A deliberately strong reversal produced a statistical `CHANGE` with `actionable_change = false`. The tests also exercise both feed causality checks, the +12,347-tick shift, independent session shifts, the three funded sizing states, news vetoes and the post-win second trade.

The longer simulation starts in May 2019 for history and scores only the two study eras. It shares shocks between synthetic MES and MNQ, adds independent noise to MNQ, and perturbs prices by contract, volumes and availability for the second MES grid. A simulated five-minute turn after a two-sigma deviation starts or replaces an hourly drift toward the old mean. The input specifies ticks of drift per hour. Actual simulated trades can stop out or expire before the drift plays out. This generator uses a different trigger from the range-based strategy. It assumes a seven-tick reference volatility per cash minute and time-varying volume and volatility.

Each run uses the bridge scorer at `s = 1`, all four arms, both block lengths, all six cost and fill scenarios, and `B = 2000`. The 2,000 bootstrap resamples measure uncertainty within each simulated history. Only the number of independently seeded histories counts toward estimating detection probability. With so few histories the counts can only show sensitivity to the size of the planted effect.

The table counts a detection when the bridge's selected arm reaches statistical `CHANGE`. Gross ticks show the median of 12 per-arm trade averages across four arms and three seeds. The four arms within a seed share a path.

| Planted drift, ticks/hour | Median gross ticks/trade | Histories with CHANGE | Histories with KEEP | Arms with CHANGE across all seeds |
|---:|---:|---:|---:|---:|
| 0 | −1.52 | 0/3 | 3/3 | 0/12 |
| 8 | 3.19 | 0/3 | 3/3 | 0/12 |
| 40 | 18.33 | 3/3 | 0/3 | 8/12 |
| 80 | 31.84 | 3/3 | 0/3 | 11/12 |

Only the two large effects cleared the fleet decision rule. Even at eight ticks of hourly drift, all arms lost money in the first era on the base 21-session bootstrap. The stronger cases are positive controls. No paper establishes that these drift sizes are attainable. Three successes out of three have an exact two-sided 95% binomial interval of roughly 29%–100%. None of these simulations supports a deployment decision.

## Reproduction

From `research-harness/` with the host's `HARNESS_STATE` set, outside an active reservation, run the tests and inspect the design. The longer loop reproduces the synthetic sensitivity table.

```bash
export PYTHONPATH=src:.
pack=phase3_r2_slot03_mes_gamma_reversion_mffu
python3 -B -m unittest -v "packs.$pack.test_synthetic"
python3 -B "packs/$pack/run_study.py" --print-reservation
for drift in 0 8 40 80
do
    python3 -B -m "packs.$pack.test_synthetic" --rebound "$drift" --seeds 1 2 3 -B 2000
done
```

For host admission, use the printed `params` object as `--params-json`, with the matching mechanism, hypothesis family and `--delta-min 900 --max-ruin 0.05 --max-outlay 4500`. The committed runner uses the host's study number, verified feeds, `ledger/trials.jsonl` and `reports/study_report.md`. Synthetic tests use temporary ledgers.
