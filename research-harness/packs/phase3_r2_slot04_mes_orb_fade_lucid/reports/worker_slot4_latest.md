**Slot 4 is ready for host reservation. All 37 synthetic tests passed.**

Implemented the four-arm MES failed-breakout fade with causal next-open entries, 10–24 tick stops, additive shift-invariance and date-aligned MNQ diagnostics. Verified the canonical reservation payload at `s=1`, `alpha=0.05`, `B=2000`.

### Synthetic power results

| Planted reversal | Half-life | Annual cash 2020–23 | Annual cash 2024–26 | CHANGE |
|---|---:|---:|---:|---:|
| 0 bp | 30 min | −$1,090 | −$1,053 | 0/5 |
| 2 bp | 30 min | −$1,030 | −$988 | 0/5 |
| 6 bp | 30 min | −$174 | +$760 | 0/5 |
| 6 bp | 5 min | +$6,561 | +$8,536 | 3/5 |

Fresh funded sizing reached **5–12 micros**. The modest reversal scenario showed insufficient economic power.

### Deliverables

[HYPOTHESIS.md](HYPOTHESIS.md) · [strategy.py](strategy.py) · [run_study.py](run_study.py) · [test_synthetic.py](test_synthetic.py) · [power.py](power.py) · [Synthetic results](reports/synthetic_power.csv)

I selected a $1,250 annual hurdle, 5% ruin ceiling and $2,500 outlay ceiling.

**Evidence remains `PROVISIONAL_PARTIAL_CONFIRMATION`**, covering 2025-05-21 through 2026-07-31. The registry was read-only. No real bars were scored, no reservation was consumed and the holdout remains sealed.