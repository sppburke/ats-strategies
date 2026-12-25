# First-payout consistency and minimum withdrawal size

## Stage 1 scope

This synthetic Phase 1 study asks whether a five-slot LucidPro $50K DLL_OFF fleet can collect more after-tax, bank-settled owner cash over 252 sessions by changing two funded-account decisions. The MNQ strategy descends from FastEval50K v48 and FastFunded50K v9. All four candidates use `mode="composite"`, a zero-event overlay, `eval_mode="same"` and `FRICTION_VERSION=4`. Evaluation and entry signals stay fixed. Only the two policy contrasts within the grid isolate the effects of interest. Comparisons to `incumbent_v9` also include the shared policy changes.

## Fixed 2 × 2 design

Rows vary `f_day_cap_p1` and columns vary `min_request`. The request minimum applies to every payout from P1 through P5.

| P1 daily cap | $1,500 minimum | $2,000 minimum |
| --- | --- | --- |
| $0 (off) | `p1_0_m1500` | `p1_0_m2000` |
| $1,500 | `p1_1500_m1500` | `p1_1500_m2000` |

All candidates share `f_day_cap_repeat=950.0`, `f_risk1=0.075`, `f_risk2=0.125`, `reserves_5=[2000.0, 2000.0, 2000.0, 2000.0, 0.0]`, `canary_gate=False`, `stagger=0`, `rebuy_cooldown=126` and `stop_after_fails=3`. The last payout releases the extra reserve. The contractual buffer and floor still apply.

## Predictions and ways they could fail

1. **Request size.** At each P1 cap, compare the $2,000 column with the $1,500 column on the same paths. The engine requests the full available amount up to the contractual maximum once the minimum and all eligibility conditions are met. A $2,000 minimum requires the full $2,000 at P1 and permits $2,000–$2,500 at P2–P5, or 80–100% of each repeat maximum. This may preserve more value per limited payout opportunity while allowing a repeat request before $2,500 is available, even under `half_edge`. Both columns permit that earlier request. The grid tests whether forgoing $1,500–$1,999.99 requests pays for the added wait. If losses or the horizon erase the extra value, paired owner cash will be flat or lower. No full-cap repeat arm is present to test an advantage over waiting for $2,500 directly.
2. **P1 concentration.** At each minimum, compare the $1,500 row with the uncapped row. Before the first payout, the engine stops taking new trades once modeled daily profit reaches $1,500. A trade may overshoot. The firm tests actual best-day net against 40% of cycle profit. A $1,500 best day requires at least $3,750 in cycle profit on that test alone. Fewer outsized days may reduce delays from the consistency rule. Alternatively, skipping later profitable trades may slow the entire cycle. Flat or lower paired cash weakens the cap hypothesis. Cash alone cannot establish why eligibility changed.
3. **Plateau.** Expect the joint $1,500 cap and $2,000 minimum to deliver a gain that survives either single-axis change. Check both orthogonal neighbors of a candidate using the worst era's primary base mean gain at block 21 against each baseline. A negative or missing neighbor defeats that plateau claim. A reversal across rows or columns signals interaction and weakens a general claim for that lever. The diagonal is a two-change comparison.

## Evaluation and rejection criteria

Use seven Main, three Strong and two Null synthetic histories with `n1=900`, `n2=668` and `warm=180`. Keep these groups distinct. Strong paths test whether caps forfeit upside. Null paths test whether apparent gains depend on the synthetic environment. Use paired resampling with `B=6000`, `S=13`, `stride=21`, `horizon=252` and `blocks=(21, 63)`. Compare fleet cash to both `incumbent_v9` and `no_trade`. The within-grid predictions are descriptive contrasts, separate from the bridge's formal tests.

- Require at least `delta_min=500.0` dollars in mean gain per fleet horizon against each baseline in each era and block, positive adjusted lower bounds and adjusted p-values within the study allocation. A 90% paired interval ending below $500 rejects that magnitude. Missing confirmation or insufficient precision cannot support a change.
- Require nonnegative secondary confirmation, neighboring gains and stable decisions under `target_first`. Each mandatory stress must leave positive mean owner cash and nonnegative gains against both baselines in each era. Check `half_edge`, `all_in_3.30`, `track2_2tick`, `track2_4tick` and `list_223`.
- Against the incumbent, require no increase in ruin probability and limit worst-5% outlay to the greater of incumbent outlay and `outlay_budget=2500.0`. Against no trade, use `max_outlay=5000.0` and `max_ruin_prob=1e-6`. Independently veto any candidate with nonzero observed ruin in any tested cell. Observing zero events in finite simulations cannot establish a population probability below one in a million.

These rules follow the policy and comparison logic in [lucid_bridge.py](../../src/harness/lucid_bridge.py), [_funded_day in fleet_sim.py](../../src/harness/fleet_sim.py) and [stats.py](../../src/harness/stats.py), with the independent zero-ruin veto applied separately. Synthetic histories can exercise the mechanics and reveal failures. They provide no evidence of realized MNQ performance, live execution quality or an optimal policy.

## Literature and reproducibility

The read-only local index was queried from the repository root with `python3 -B research-harness/scripts/query_papers_ro.py query --query '<terms>' --top-k 6`. Page numbers refer to the indexed extracts. These sources motivate the comparisons. The dollar levels and account mechanics come from the study design and harness.

| Exact query terms | Retrieved source and relevance |
| --- | --- |
| `optimal dividend threshold` | Hit 3, Albrecher, Azcue and Muler (2023), *Optimal dividend strategies for a catastrophe insurer*, `2023_Optimal-dividend-strategies-for-a-catastrophe-insurer__3b6995`, p. 6. Surplus can separate payment and inaction regions in an insurer model. The account here has discrete payout limits and eligibility rules. |
| `optimal stopping continuation value exercise threshold finite horizon` | Hit 6, Bayer (2010), *Computational Finance*, `2010_Computational-Finance__6fec7b`, p. 27. Comparing immediate exercise with continuation motivates measuring the cost of waiting. A withdrawal here can start another cycle. |
| `stopping rules` | Hits 1 and 3, Kaminski and Lo (2014), *When Do Stop-Loss Rules Stop Losses?*, `2014_When-Do-Stop-Loss-Rules-Stop-Losses__6e7778`, pp. 2–3. Serial dependence can change the value of a stopping overlay. The present cap stops new trades after gains, so the sign must be tested independently. |
| `drawdown-constrained sizing` and `risk constrained Kelly drawdown probability bound growth tradeoff` | First query hit 1 and second query hits 2 and 4, Busseti, Ryu and Boyd (2016), *Risk-Constrained Kelly Gambling*, `2016_Risk-Constrained-Kelly-Gambling__6bae06`, pp. 1–2, 7–8. A wealth-floor probability bound illustrates why growth and downside need separate tests. The fleet keeps sizing fixed and uses its own ratcheting floor and cash objective. |

Additional metadata queries were `optimal dividend strategies catastrophe insurer surplus threshold dividends payment` (hit 1), `Computational Finance options 2010 exercise value AUTHORS` (hit 2) and `When Do Stop Loss Rules Stop Losses Kaminski Lo` (hit 2).

## Implementation notes

These are reproducibility details for the synthetic work. The reservation design remains the four-arm grid above.

- `python3 -B run_study.py --print-reservation-json` prints the canonical design. The Phase 1 helper omits the default `eval_mode` at top level and records it in `fixed`. The JSON is a proposed payload only. No reservation is opened.
- `python3 -B -m unittest test_synthetic` exercises the original two-feed bridge on generated bars. It also compares every requested cell and verdict to the accelerated adapter on the small fixture.
- `python3 -B run_study.py --synthetic` requests all 6,000 × 43 and 6,000 × 32 starts per era with the original bootstrap. It checkpoints after each completed history. A hard alarm stops the process within the time budget. Only a complete full-start panel can support a decision.
- `python3 -B run_study.py --synthetic-screen` uses the same seeds and 6,000 paired resamples, with three starts per era draw. It then attempts full-start checks on the first Main, Null and Strong seeds. The reduced screen is a time-budget diagnostic and cannot establish the requested detection rates. The calibration report separates completed checks and the screen.
- Both synthetic commands use scratch ledgers and write to the same three calibration output files. The synthetic adapter uses deterministic replay of a common five-slot life for the synchronized candidates. The incumbent keeps its canary, stagger and separate life states. At each non-reused cell it compares cash, low wallet, ruin and payout count against the original engine on sampled paths. The host-only entry point never uses the adapter.

The comparison concerns withdrawal timing under the modeled firm contract. The firm pays the contractual split and collects evaluation fees. This design makes no claim that a new market counterparty funds a trading edge.
