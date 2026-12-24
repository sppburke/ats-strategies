**Slot 6 pack complete. All 27 synthetic tests passed (100%).**

- [HYPOTHESIS.md](./HYPOTHESIS.md) — preregistration, literature and power analysis
- [strategy.py](./strategy.py) — shift-invariant MES momentum strategy
- [run_study.py](./run_study.py) — verified reservation CLI and standalone lifecycle runner
- [test_synthetic.py](./test_synthetic.py) — execution, causality and integration tests
- [Synthetic verification report](./reports/synthetic_checks.md)

### Synthetic power at s = 1, α = 0.05

| Effect | Cash hurdle passed | Statistical CHANGE |
|---|---:|---:|
| Null | 0/32 | 0/32 |
| Published calibration | 0/32 | 0/32 |
| Triple effect | 22/32 | 0/32 |

The published-effect simulation indicates **low economic power** despite positive gross momentum. I retained the four-arm design without retuning.

The full B=1,000 synthetic integration check passed, including date-aligned MNQ diagnostics and MES confirmation.

**Evidence restriction:** `PROVISIONAL_PARTIAL_CONFIRMATION`. No real bars or holdout data were accessed. The registry remains unchanged, with the family available for host reservation at `s=1`.

Runner path: `research-harness/packs/phase3_r1_slot06_mes_tsmom_boxcar/run_study.py`