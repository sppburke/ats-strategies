# A17 · MNQ first-hour compression and breakout

**Phase 1 preregistration** for `a17_ib60_narrow_range_nr4`, an incumbent descendant in `mnq_incumbent`. Carry forward at least 113,231 prior trials and the shared family study count. The development history is retrospective. Holdout, deployment and real-bar execution remain outside this design stage.

## Claim and counterparty

After a tight first hour, a close through the range on sustained volume may signal aggressive orders exhausting resting liquidity. Traders fading the break and passive liquidity providers take the other side. Stops from trapped positions may carry the move far enough to earn a second payout opportunity after costs. Alternatively, a quiet auction may simply lack follow-through. The prediction is that NR4 improves after-tax bank cash over the identical policy without this sleeve. Tighter screening should reduce frequency and may improve trade quality, with NR7 risking too few trades. A gain driven entirely by the account policy falsifies the sleeve claim.

## Evidence and limits

The local search used `research-brief` on “opening range breakout equity index futures intraday momentum narrow range volatility contraction expansion Nasdaq” (10 hits), followed by `query` on “intraday momentum predictable last half hour return first half hour SPY volume volatility transaction costs” and “risk constrained Kelly drawdown probability gambling” (8 hits each). Extracts use the local library’s file suffixes and PDF pages.

- Carlo Zarattini, Andrea Barbon and Andrew Aziz (2024), *A Profitable Day Trading Strategy For The U.S. Equity Market*, `942301`, pp. 14–15, report a “strong positive correlation between Relative Volume and subsequent realized PnL”. Five-minute US stock breakouts averaged −0.02R below 100% relative volume and 0.08R above it. This motivates a fixed participation check. The intraday median here differs from their cross-day benchmark.
- Lei Gao, Yufeng Han, Sophia Zhengzi Li and Guofu Zhou (2018), *Market Intraday Momentum*, `37d4d1`, pp. 11–12, find “When the first half-hour volatility is low, the predictability is minimal”. Their low-volatility R² of 0.6% cautions against presuming continuation after compression. Their forecast horizon differs from this one.
- Enzo Busseti, Ernest K. Ryu and Stephen Boyd (2016), *Risk-Constrained Kelly Gambling*, `6bae06`, p. 1, impose a constraint that “limits the probability of a drawdown of wealth to a given undesirable level”. Separate risk gates serve that purpose here. Their mathematical guarantee does not extend to this fleet.

None of these papers establishes an MNQ NR4 edge. The thresholds below are design choices.

## Signal and fixed ablation

Use one-minute MNQ closes indexed from 17:00 CT. Compute the initial balance (IB) high minus low in 0.25-point ticks over m = 931–990, 08:31–09:30 CT. Require 60 finite OHLCV bars, a positive width and a regular session. Skip invalid and shortened sessions when building history. Require 20 earlier valid IBs. Q40 means today's width is at most the eighth smallest of these 20.

| Ordered arm | nr | Additional entry rule |
|---|---:|---|
| policy_only | 0 | No sleeve events |
| q40 | 1 | Q40 only |
| nr4 | 4 | Q40 and strictly narrower than each of the previous three valid IBs |
| nr7 | 7 | Q40 and strictly narrower than each of the previous six valid IBs |

All active arms use the first eligible close at least one tick beyond either boundary, long above and short below, with bar volume at least the median of the 60 IB volumes. A missing OHLCV field from m = 991 onward ends the scan, including between windows. Reject if VORB has signalled by this close. Never veto on a future decision. The inclusive decision windows and scheduled exits leave room for VORB delays and VBreak2.

| Decision m | Exit m |
|---|---:|
| 993–1001 | 1004 |
| 1008–1016 | 1019 |
| 1023–1031 | 1034 |
| 1038–1095 | 1105 |

Allow one event per session, sleeve 1. The harness fills at the next available open. Set stop ticks to `max(2, min(160, ceil(width_ticks / 4)))` and target ticks to twice the stop. Require scheduled and actual exits within the calendar session and firm flat limit. Check timed exits through the bridge. If the scheduled exit is missing, its generic pricing routine can reject the path. The signal never inspects an exit bar in advance.

Compare stock FastEval50K v48 + FastFunded50K v9, no trade (zero cash), and all four composite arms under LucidPro 50K DLL off, five slots, `eval_mode=same`, dual-book payout checks. The four candidate arms share this fixed policy.

```json
{
  "canary_gate": false, "stagger": 0, "rebuy_cooldown": 126,
  "freeze_after_fails": 2, "freeze_sessions": 5, "stop_after_fails": 3,
  "sync_law3_max_pause": 10, "f_day_cap_p1": 1500, "f_day_cap_repeat": 950,
  "min_request": 2000, "f_risk1": 0.075, "f_risk2": 0.125,
  "reserves_5": [2000, 2000, 2000, 2000, 0]
}
```

Stock to policy_only measures policy uplift. Policy_only to active measures incremental sleeve cash. Q40 to NR4 or NR7 isolates the tighter rank condition. Report all arms even if the control wins.

## Paired synthetic falsification

Use 12 independent histories (seeds 56101–56112), each with common shocks across four worlds, 180 warm-up sessions and two scored eras of 900 and 668 sessions. Model volatility clustering and a change of volatility scale between eras. The inputs below set the probability of a favorable incumbent impulse and the directional increment after the quiet-session break before volatility scaling. They describe simulated paths, not trade win rates.

| World | Incumbent impulse | Sleeve drift | Purpose |
|---|---:|---:|---|
| Main | 0.524 | 0.24 | Test modest continuation |
| Strong | 0.524 | 0.60 | Test sensitivity to stronger continuation |
| SleeveNull | 0.524 | 0 | Keep Main's incumbent process and remove the new edge |
| Null | Driftless continuation | 0 | Test false positives with both edges removed |

Benchmark Main against stock annual cash targets of $1,900–2,500 base and $90–110 half_edge. Report mismatches, all failures and null admissions. **Any SleeveNull admission fails the guard.** A Null win also undermines attribution. Strong alone cannot justify action. Compare each active arm against stock, policy_only and zero within the same seed, world, era, scenario and block length. Do not pool histories as bootstrap replicates.

For the time-limited synthetic screen, redraw each entire era 6,000 times, then sample one uniform start from the 21-session stride grid per redraw, shared across arms. This adds within-era noise and can reduce power. Single-year dispersion cannot establish the uncertainty of an era mean. The screen is a proxy and cannot qualify the mechanism for action. The full bridge uses every stride start.

## Host study and decision rule

Use friction version 4, seed 20261222 and the authorized Lucid bridge only after host review and reservation. Score unadjusted MNQ as primary and NT back-adjusted MNQ as confirmation over 2020-05-26 through 2023-12-31 and 2024-01-01 through 2026-07-31. Earlier days supply warm-up. Half-edge shifts are absolute on back-adjusted prices. Apply measured MNQ costs only to MNQ.

Use circular paired era redraws with block lengths 21 and 63 for primary base, 21 for other scenarios and secondary base. Each redraw averages 252-session years starting every 21 sessions with wraparound. Set `B=6000`, at least `max(1000, 10*s*(s+1))`. Budget for `s=13` with unrounded threshold `0.10/(13*14)` (about 0.00054945). The host-assigned family index governs the actual threshold and draw floor. Never reset the family.

Rank by bridge verdict then the weaker era's base annual incremental after-tax, bank-settled fleet cash versus stock at L=21. Report annual dollars and dollars per trading day (divide by 252), including fees, rebuy costs, VPS, tax and settlement lag. Unsettled payouts and account balances do not count as receipts.

1. Against stock and no trade require `delta_min=$500` per fleet year, positive simultaneous lower bounds and unrounded Romano–Wolf adjusted p at or below the family threshold in each primary base era and block. Adjust across all four arms. Require nonnegative secondary confirmation and nonnegative adjacent grid gains. A paired 90% interval ending below the hurdle in either era or block is a failure.
2. Additionally require strictly positive cash gains against **each** of stock, policy_only and no trade in both eras under base and half_edge for every available block. Policy-only differences in the host supplement are mean contrasts. A policy_only win alone cannot qualify a sleeve.
3. Require positive absolute net and nonnegative gains against both bridge baselines in each era under half_edge, all_in_3.30, track2_2tick, track2_4tick and list_223. Report measured_1 and the target_first decision check. A decision flip blocks action. The host also reports promo_127 and all_in_2.00.
4. Set `max_ruin_prob=1e-6` for the bridge and impose the stricter **exact zero observed ruin in every candidate row** across scenarios, eras, blocks and feeds. Zero observations cannot establish zero population risk. Cap worst-5% mean outlay at `max_outlay=$5,000` and enforce the stock-relative limit of the greater of stock outlay and $2,500. Keep the stock-relative ruin check.
5. Preserve adverse bridge verdicts. Failed stress, safety or incremental checks veto advancement. Missing confirmation, insufficient precision, incomplete coverage or an unverified guard preclude an actionable change. Even a passing retrospective descendant requires independent forward evidence.
