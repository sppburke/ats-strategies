# Phase 1 Study 14: Close-Location Value Drift Sleeve on Synchronized Five-Slot LucidPro Fleet

**Verdict: `INSUFFICIENT_EVIDENCE` (sleeve failed real-data ablation; `lead = policy_only`; zero holdout looks; exact zero ruin on every arm).**

- Registry: `phase1`, `s=14`, `alpha_14 = 0.00047619`, `B=6000`, `bootstrap_stride=21`, horizon 252, blocks `{21, 63}`, `FRICTION_VERSION=4`, `outlay_budget=2500`, `max_outlay=5000`, `max_ruin_prob=1e-6`.
- Code version: `f844e15fec79b48cad84e21c58e95fb09f4097d0`.
- Arms: `clv_08` (threshold 0.08), `clv_16` (threshold 0.16), and `policy_only` (threshold 1.01, zero generic events) sharing identical synchronized five-slot fleet policy (`canary_gate=False`, `stagger=0`, `rebuy_cooldown=126`, `stop_after_fails=3`, `f_day_cap_p1=1500`, `f_day_cap_repeat=950`, `min_request=2000`, `f_risk1=0.075`, `f_risk2=0.125`, `reserves_5=[2000]*4+[0]`).
- Full results: [study.json](study.json), [study.md](study.md). Trial ledger: [../ledger/trials.jsonl](../ledger/trials.jsonl).

## Real dual-feed owner cash (after tax, bank-settled, five slots, block length 21)

| Era / feed | Scenario | Stock `v9` $/yr | `policy_only` $/yr | `clv_16` $/yr (`Δ vs policy`) | `clv_08` $/yr (`Δ vs policy`) | Exact ruin (all arms) |
|---|---|---:|---:|---:|---:|---|
| 2020–2023 primary | base | 1,986 | **7,786** | 6,553 (`-$1,234`) | 5,440 (`-$2,346`) | 0.0 |
| 2024–2026 primary | base | 1,983 | **7,648** | 7,695 (`+$47`) | 5,743 (`-$1,905`) | 0.0 |
| 2020–2023 secondary | base | 2,508 | **9,610** | 8,174 (`-$1,436`) | 6,851 (`-$2,759`) | 0.0 |
| 2024–2026 secondary | base | 2,243 | **8,236** | 8,529 (`+$293`) | 6,952 (`-$1,284`) | 0.0 |
| 2020–2023 primary | half-edge | 105 | **2,314** | 1,391 (`-$923`) | 863 (`-$1,451`) | 0.0 |
| 2024–2026 primary | half-edge | 89 | **1,099** | 1,269 (`+$170`) | 309 (`-$791`) | 0.0 |
| 2020–2023 primary | four-tick slippage | 297 | **2,385** | 1,452 (`-$933`) | 566 (`-$1,820`) | 0.0 |
| 2024–2026 primary | four-tick slippage | 612 | **2,507** | 2,499 (`-$8`) | 794 (`-$1,713`) | 0.0 |

## Takeaway

The close-location drift signal hurt real-data owner cash monotonically with trade frequency (`clv_08` lost `-$1,905` to `-$2,759/yr` vs `policy_only`; `clv_16` lost `-$1,234` to `-$1,436/yr` in 2020–2023 and broke roughly even in 2024–2026). Both sleeve economic gates returned `false`. Meanwhile, `policy_only` independently reproduced Study 13's ~3.9x cash improvement over stock with exact zero ruin across all worlds and stresses.
