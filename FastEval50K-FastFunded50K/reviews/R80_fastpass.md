RESULT: CONFIRMED WITH CORRECTIONS

| Seven-day pass %, full / half / zero edge | Yours | My recomputation | Before 2024 | Since 2024 | Mean accounts |
|---|---|---|---|---|---|
| `indep`, one account | 49.8 / 42.1 / 35.1 | 49.8 / 42.1 / 35.1 | 47.9 / 40.2 / 31.7 | 52.5 / 44.9 / 39.9 | 1 |
| `indep2`, up to four | 93 / 87 / 79 | 92.5 / 87.0 / 78.8 | 91.2 / 85.4 / 74.6 | 94.4 / 89.2 / 84.9 | 1.86 / 2.09 / 2.28 |
| `indep3`, one account | 49 / 44 / 39 | 49.2 / 44.3 / 38.9 | 47.1 / 41.9 / 35.4 | 52.2 / 47.7 / 43.8 | 1 |
| `indep3`, up to four | 92 / 89 / 83 | 92.1 / 88.5 / 83.2 | 90.5 / 86.8 / 79.3 | 94.4 / 90.9 / 88.8 | 1.88 / 2.03 / 2.18 |
| **Corrected, one account** | — | **49.1 / 42.1 / 34.0** | 47.0 / 40.0 / 31.5 | 52.0 / 45.1 / 37.6 | 1 |
| **Corrected, up to four** | — | **92.1 / 87.2 / 78.5** | 90.5 / 85.4 / 75.3 | 94.4 / 89.7 / 83.1 | 1.88 / 2.10 / 2.34 |

| Net payouts less fees, USD, full / half / zero | Yours | My replication | My corrected result | Half-edge median | Losing periods at half |
|---|---|---|---|---:|---:|
| Pro 25K, one year | 4,512 / 1,732 / −15 | 4,512 / 1,732 / −15 | **4,457 / 1,660 / −152** | $708 | 39.8% |
| Flex 50K, one year | 2,940 / 775 / −187 | 2,940 / 775 / −187 | **2,941 / 775 / −187** | −$89 | 53.9% |
| Pro 25K, two years | 9,597 / 3,483 / −126 | 9,597 / 3,483 / −126 | **9,439 / 3,489 / −182** | $5,070 | 35.6% |
| Flex 50K, two years | 7,034 / 2,796 / −90 | 7,034 / 2,796 / −90 | **7,033 / 2,795 / −90** | $2,849 | 14.8% |

The two-year comparison uses your saved `logs/program.txt`. Extending the fixed `years.py` policy instead gives Pro $9,748 / $3,560 / −$88.

I independently reconstructed all 1,726 entries, exits, prices and excursions from the bars. Gross profit was $59,601. The corrected analysis covers 1,813 sessions, 1,807 seven-day starts, 1,562 one-year starts and 1,310 two-year starts.

[Full review](sandbox:/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/review/R80.md) · [Independent programs, tests and results](sandbox:/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/review/R80-review.zip) · [All numerical tables](sandbox:/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/review/summary.txt)

## B. Defects by severity

**1. Critical — The existing platform strategy does not implement the fast rule.**

`OpenVORB.cs:342–370` uses a fixed risk budget, two contract caps and its native bracket. The actual backtest's `meta.json:42–45,55–61` confirms $500 risk, both caps set to one, zero slippage and no tick replay.

Removing the additional evaluation goal drops half-edge four-account passes from **87.2% to 70.0%**, annual Pro profit from $1,660 to $1,049 and the median to −$480. The partial-stop recovery logic at `OpenVORB.cs:389–412` can halt further strategy management.

**2. High — The intraday floor in `indep3` ignores costs and the assumed edge reduction.**

`indep3.py:9–18` checks the gross stop against remaining room. Five MNQ losing 99 points already consume $990 plus $10 in costs.

On 2020-01-24, trade 44, the 18-contract half-edge account reached −$1,012.78 at 10:06 CT, before the apparent pass at 11:10.

Charging the same debit throughout the trade as `engine.py:32–39` reduces single-account half and zero results by 2.2 and 4.8 percentage points. Four-account zero falls 4.7 points.

Most of this discrepancy concerns the synthetic edge reduction. Applying it only upon liquidation gives 88.5% / 83.2% at half / zero, with annual Pro results of $1,776 / +$45. The timing assumption matters.

**3. High — The annual simulation trades a different evaluation policy.**

`program.py:13–24` replaces below $150 and allows five purchases within seven sessions. `tdp.py:86–98` rounds to nearest contracts and modifies stops. `indep2.py:11–17` uses the $500 replacement threshold.

| Successive corrections to `years.py` | Half-edge annual | Zero-edge annual |
|---|---:|---:|
| Original | $1,732 | −$15 |
| Charge MNQ prices throughout | $1,732 | −$15 |
| Replace below $500 | $1,677 | −$47 |
| Enforce four purchases per rolling seven sessions | $1,682 | −$41 |
| Native stops, floor-rounded contracts, net intraday floor | $1,659 | −$153 |
| Include final complete start | $1,660 | −$152 |

The original exceeds four purchases within seven sessions in 5.25% of half-edge annual paths. The corrected half-edge median falls by exactly one $95.90 evaluation fee.

**4. High — Look-ahead in the adaptive policy and stale saved results.**

`program.py:55–64` and `tdp.py:161–171` fit the adaptive policy using the entire history, including future dates. `years.py:4–8` instead uses the fixed sizing table from `simple.py:6–8`.

Your saved `logs/program.txt:5,13` matches `old/sim.py:22`, which used a 30-minute opening range. The current 15-minute `sim.py:22` produces $4,522 / $1,684 / −$19 over one year and $9,771 / $3,450 / −$90 over two years with the adaptive policy.

I found no look-ahead in the reconstructed VORB entry signals themselves.

**5. High — The edge scenarios and overlapping starts give misleading precision.**

`indep.py:11`, `sim.py:26`, `engine.py:54–55` use the entire sample's $32.53 net mean. Before 2024 it was $29.23, subsequently $37.25. Subtracting a constant preserves the historical sequence and volatility. Nominal zero edge still leaves $0.34 per eligible native trade, and zero expectation after resizing and early exits is unproven.

Using the pre-2024 mean changes the half-edge annual results to $1,855 / $940.

The 1,562 rolling annual starts contain only seven disjoint years. Starting from the first date, their half-edge means are $1,316 Pro and $643 Flex. Pro loses four of those seven years. The three disjoint two-year periods average **$1,056 Pro versus $2,807 Flex**.

**6. Medium — Delayed entries, gaps and holidays.**

- `indep3.py:11–18` changes the entry while retaining the old exit price and time. Rebuilding the entire strategy changes 745 exit minutes and 115 exit types. Half-edge annual Pro drops $401.
- `engine.py:18–21` carries forward missing prices. Eight held trades span 22 missing minutes and earned $779.50 gross. Forcing stops at those gaps costs $288 of annual half-edge Pro profit.
- All 63 abbreviated sessions had zero trades. Removing them from the deadline increases half-edge four-account passes from 87.2% to 88.0%. Treating three suspected missing cash sessions as empty days gives 87.2% and $1,658 annually.

**7. Medium — The $500 replacement threshold has weak support.**

`indep2.py:20–25` tests several thresholds on the same history.

| Remaining room triggering replacement | Half-edge pass, four accounts | Mean accounts | Annual Pro at half |
|---:|---:|---:|---:|
| $150 | 86.1% | 2.04 | $1,711 |
| $300 | 86.8% | 2.07 | $1,687 |
| $500 | 87.2% | 2.10 | $1,660 |
| $700 | 86.8% | 2.15 | $1,633 |
| $900 | 86.2% | 2.23 | $1,484 |

The separate cumulative fee limit matters more. Lowering it to $400 produces a −$384 median and 51.7% losing years. With the $500 limit, 15% of annual paths spend more than $500 after payout resets.

**8. Low or immaterial on this dataset.**

- `tdp.py:97` silently gives mini-contract pricing for each ten MNQ. The one-year mean effect is under $1.
- `indep3.py:9` differs from the signed tick rounding in `OpenVORB.cs:330–345` on 115 stops and three fresh-account sizes. Aggregate pass-rate effect was zero.
- `indep.py:20–25`, `indep3.py:14–18`, `engine.py:34–38` and `tdp.py:69–74` handle exit minutes incompletely. Correcting them in isolation changed no baseline pass result or funded downside. No native stop gapped through.
- The moving EOD floor and $100 lock are correct. All trades closed on their entry date, latest stamp 15:01 CT. No 15:45 violations occurred. Removing the six seven-day windows crossing the 2024 boundary changes pre-2024 rates by under 0.15 point.

The Pro payout calculations match `12890092:20–60,80–92`, including the $1,000 first cap. Closure after payout five is an assumed restriction absent from that supplied page. I retained it and allowed fresh evaluations afterward. The Flex comparison uses your fee and evaluation assumptions because the supplied Flex agreement establishes only part of the complete schedule.

## C. Stress results

All triplets are full / half / zero edge. Annual figures are net dollars.

| Scenario | One account % | Four accounts % | Pro annual | Flex annual | Pro half-edge median / loss |
|---|---|---|---|---|---|
| Corrected, stop first, first payout capped at $1,000, close after fifth | 49.1 / 42.1 / 34.0 | 92.1 / 87.2 / 78.5 | 4,457 / 1,660 / −152 | 2,941 / 775 / −187 | $708 / 39.8% |
| Repriced entries and stops, one tick | 49.1 / 42.2 / 34.2 | 92.3 / 87.3 / 78.9 | 4,510 / 1,684 / −127 | 2,999 / 797 / −165 | $804 / 37.9% |
| Two ticks | 49.0 / 42.0 / 33.9 | 92.3 / 86.9 / 78.9 | 4,372 / 1,617 / −160 | 2,795 / 699 / −197 | $708 / 38.7% |
| Four ticks | 48.5 / 41.4 / 33.3 | 92.0 / 86.3 / 77.8 | 4,001 / 1,372 / −225 | 2,571 / 551 / −215 | $516 / 43.3% |
| Entry one minute late | 48.4 / 41.3 / 33.6 | 91.8 / 86.6 / 78.9 | 3,716 / 1,259 / −126 | 2,059 / 513 / −203 | −$192 / 50.9% |
| Stop at every missing minute | 48.8 / 42.0 / 33.9 | 92.2 / 86.9 / 78.4 | 4,279 / 1,372 / −193 | 2,722 / 585 / −238 | $516 / 45.3% |
| Worst two complete years | 45.9 / 38.8 / 29.4 | 92.0 / 85.5 / 72.2 | 2,267 / −13 / −480 | 878 / −137 / −315 | −$480 / 69.2% |
| Five $50 days per Pro payout | unchanged | unchanged | 4,459 / 1,644 / −152 | unchanged | $708 / 39.8% |
| Four ticks, delayed entry, gap stops and five days | 47.8 / 40.6 / 33.3 | 91.8 / 86.0 / 78.5 | 3,209 / 1,001 / −289 | 1,840 / 172 / −269 | −$480 / 54.3% |

The repriced fills reset the bracket from the actual entry. Other exits retain one tick. Reversing ambiguous minutes to favor the goal changes the full-edge single-account result by 0.17 percentage point and the four-account results by zero.

The weakest complete calendar years by one-MNQ net profit were 2020 and 2023. They contain 503 seven-day and 13 complete annual starts without joining unrelated years.

A further 10,000 paired resamples of 63-session blocks produced half-edge annual means of $1,300 Pro and $556 Flex, with 45.6% and 65.7% losing years. This measures sensitivity to sequencing within the available history.

## D. Decision

**I would defer the purchase and conditionally prefer Pro for a one-year objective.**

1. Require evidence that approximately half the net edge survives actual execution.
2. At half edge, Pro beats Flex on 60.1% of matched annual starts, but loses the entire initial $479.50 fee budget on 38.5%.
3. Prefer Flex if lower fee exposure or lower two-year loss frequency is the priority, and buy neither on the zero-edge premise.
4. Obtain written confirmation of automation permission, repeated replacements, DLL off, prices, holiday hours and treatment after payout five.
5. The supplied Flex agreement at `lucid_agreement.txt:54–66` requires written automation approval despite the general automation help page, and `prohib.txt` concerns a different firm.
6. Before paying, run NinjaTrader tick replay and forward simulation with the actual 5–20 MNQ implementation, dynamic room sizing, net goal, native bracket, break-even and commissions.
7. Test exact floor touches, partial fills, rejected orders, cancellation races, gaps, disconnects, restart recovery and guaranteed flattening before the applicable close.
8. Reconcile the platform's daily balances and locked floor against the dashboard, then verify the funded one-MNQ configuration and payout resets.

**The fast-pass advantage survives the audit. The claimed reliability of earning money afterward remains materially less certain.**