Implemented all four requested pack files. **24/24 synthetic tests passed.**

The strategy uses two overnight entry windows, 20:00 and 02:00 CT, volatility-scaled 65–85 tick stops, and exits by 03:30 CT. Both arms passed causality and additive-shift invariance checks.

### Synthetic power at s=1, B=2,000

| Planted drift | CHANGE | Power |
|---|---:|---:|
| None | 0/8 | 0% |
| Weak | 0/8 | 0% |
| Slow | 0/8 | 0% |
| Main | 16/32 | **50.0%** |
| Strong | 25/32 | **78.1%** |

Every `CHANGE` passed mandatory stresses, including `half_edge` and `track2_2x`. All 42 reference scoring rows matched the unmodified harness.

**Important limitation:** The main plant’s aggregate half-edge shift was 15.40% of stop width, but 14.3% of individual entries exceeded the 20% target. The planted demand is a strong assumption whose real-world prevalence remains unverified.

The reservation payload is verified. The registry remains untouched, and no real-bar study or holdout access occurred. Both `PROVISIONAL_SINGLE_FEED` and `PROVISIONAL_INCOMPLETE_NEWS` remain binding.

Full methodology and reproducible results are in [HYPOTHESIS.md](./HYPOTHESIS.md).
