# Phase 1 Study 13: Synchronized Five-Slot LucidPro Payout-1 Cap and Minimum-Request Plateau

**Verdict: `INSUFFICIENT_EVIDENCE` for all four arms** (no actionable change; zero holdout looks; exact zero observed ruin on every arm).

- Registry: `phase1`, `s=13`, `alpha_13 = 0.000549451`, `B=6000`, `bootstrap_stride=21`, horizon 252, blocks `{21, 63}`, `FRICTION_VERSION=4`, `outlay_budget=2500`, `max_outlay=5000`, `max_ruin_prob=1e-6` plus exact `p_ruin == 0.0` veto.
- Code version: `bd6cb14ebe63305c68283072d910d3e4dd6fde7c`. Signals bit-identical to `FastEval50K v48 + FastFunded50K v9` (empty generic overlay, `eval_mode="same"`); only the five-slot fleet and funded payout policy change.
- Shared policy: `canary_gate=False`, `stagger=0`, `rebuy_cooldown=126`, `stop_after_fails=3`, `f_day_cap_repeat=950`, `f_risk1=0.075`, `f_risk2=0.125`, `reserves_5=[2000,2000,2000,2000,0]`. Grid: `f_day_cap_p1 in {0, 1500}` x `min_request in {1500, 2000}`.
- Full results: [study_results.json](study_results.json). Trial ledger: [../ledger/trials.jsonl](../ledger/trials.jsonl).

## Real dual-feed owner cash (after tax, bank-settled, five slots, block length 21)

| Era / feed | Scenario | Stock `v9` $/yr | Lead `p1_1500_m1500` $/yr | Gain vs stock | `p1_1500_m2000` $/yr | Exact ruin (all arms) |
|---|---|---:|---:|---:|---:|---|
| 2020–2023 primary | base | 1,986 | 7,842 | +5,856 | 7,786 | 0.0 |
| 2024–2026 primary | base | 1,983 | 7,712 | +5,729 | 7,648 | 0.0 |
| 2020–2023 secondary | base | 2,508 | 9,649 | +7,141 | 9,610 | 0.0 |
| 2024–2026 secondary | base | 2,243 | 8,289 | +6,046 | 8,236 | 0.0 |
| 2020–2023 primary | half-edge | 105 | 2,402 | +2,297 | 2,314 | 0.0 (stock 0.0001) |
| 2024–2026 primary | half-edge | 89 | 1,164 | +1,075 | 1,099 | 0.0 (stock 0.0001) |
| 2020–2023 primary | four-tick slippage | 297 | 2,456 | +2,159 | 2,385 | 0.0 |
| 2024–2026 primary | four-tick slippage | 612 | 2,581 | +1,969 | 2,507 | 0.0 |

Worst-5% outlay was $2,161 for every candidate (inside the $2,500 owner-authorized budget) versus $1,747–$2,018 for stock.

## Why no change was admitted

Every arm improved owner cash by roughly 3.9x over stock in both eras, both feeds, and every stress, with zero observed ruin. Family-adjusted p-values were about 0.030–0.034 (2020–2023) and 0.076–0.095 (2024–2026), far above `alpha_13 = 0.00055`, because one 252-session fleet horizon carries large path variance and the required threshold tightens with every study spent. The point estimates are consistent and favorable; the evidence is not yet strong enough for an actionable change under the preregistered gates.

## Lessons recorded for future studies

1. Earlier synthetic calibration overstated real stock cash about 2.5x (synthetic ~$5,000/yr versus real ~$2,000/yr). Pending Stage-1 prompts now calibrate to the real figures.
2. The `$1,500` first-payout cap and `$1,500`–`$2,000` minimum request sit on a flat plateau (arm spread under $160/yr). Further refinements of these settings are not worth study budget.
3. Future Phase 1 candidates need either a much larger robust increment or lower fleet-cash path variance to clear the shrinking `alpha_s`.
