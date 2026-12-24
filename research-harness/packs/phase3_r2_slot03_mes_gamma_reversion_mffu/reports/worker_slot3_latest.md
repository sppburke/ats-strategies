Completed all four pack files and verified **23/23 synthetic tests passed**.

- [HYPOTHESIS.md](./HYPOTHESIS.md)
- [strategy.py](./strategy.py)
- [run_study.py](./run_study.py)
- [test_synthetic.py](./test_synthetic.py)

The strategy uses four arms, range-normalized failed extensions, 22–30 tick stops and 1R–2R targets. Funded sizing reached 4–12 micros across the tested reference account states.

**Synthetic power at `s=1`, `B=2000`**

| Planted reversal | Statistical CHANGE |
|---|---:|
| 0 ticks/hour | 0/3 |
| 8 ticks/hour | 0/3 |
| 40 ticks/hour | 3/3 |
| 80 ticks/hour | 3/3 |

Synthetic breakout-proxy correlations ranged from −0.229 to −0.099. The date-aligned MNQ diagnostics also passed verification. Three seeds provide limited power precision.

The reservation payload is verified. The registry remains unchanged, and no real-market study or holdout access occurred.

**Evidence restrictions remain** `PROVISIONAL_PARTIAL_CONFIRMATION` (2025-05-21 through 2026-07-31) and `PROVISIONAL_INCOMPLETE_NEWS`.