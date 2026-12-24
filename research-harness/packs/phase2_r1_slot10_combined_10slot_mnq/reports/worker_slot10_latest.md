Implemented all four requested files in `packs/phase2_r1_slot10_combined_10slot_mnq/`.

**Verification: 19/19 synthetic tests passed.** This includes causality, additive shift invariance, execution, reservation integrity, and end-to-end combined-fleet scoring against both baselines.

| Synthetic scenario | Minimum trades/year | Power screen |
|---|---:|---:|
| Zero drift | 359.5 | 0/24 |
| Persistent trend | 367.8 | 0/24 |

The strategy exceeds the synthetic frequency requirement, but the power analysis indicates weak evidence for an economic advantage.

The four-arm design uses a $2,500 annual improvement threshold, 5% maximum ruin probability, $4,500 maximum outlay and 2,000 bootstrap replicates.

**Reservation ready:** [run_study.py](./run_study.py) supports `--print-reservation` with the verified canonical payload.

Real-market scoring remains pending host reservation. No market data, holdout, registry entries or production ledger were modified.