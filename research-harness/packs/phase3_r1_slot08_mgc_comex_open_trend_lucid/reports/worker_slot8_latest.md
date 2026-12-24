**Phase 3 Slot 8 is ready for host admission. All 37 synthetic tests passed.**

Completed [HYPOTHESIS.md](./HYPOTHESIS.md), [strategy.py](./strategy.py), [run_study.py](./run_study.py), [test_synthetic.py](./test_synthetic.py) and [synthetic_power.py](./synthetic_power.py).

- **Strategy** — 07:20–07:50 CT opening range, volatility-normalized continuation, four arms, minimum 20-tick stop, uncapped target and 12:25 CT exit.
- **Registration** — `mgc_comex_open_trend`, planned `s=1`, α=0.05, B=1,000. Annual hurdle $1,500, ruin cap 5%, outlay cap $4,500.
- **Verification** — causality, peeking rejection, additive shift invariance, decimal-safe fills including the exact 2567.4 touch, reservation handshake and date-aligned MNQ diagnostics all passed.
- **Era resolution** — the installed harness confirms `era_2023_2024` and `era_2025_2026`.

### Synthetic power

The historical gold momentum evidence is weak, consistent with [Baltussen et al.](https://academicweb.nd.edu/~zda/intramom.pdf#page=23).

| Synthetic trend proxy R² | Statistical CHANGE |
|---:|---:|
| 0.00% | 0/40 |
| 0.25% | 0/40 |
| 1.28% | 5/40 |
| 2.63% | 29/40 |

Power is low for modest trends. MGC remains `PROVISIONAL_SINGLE_FEED`, so even statistical success cannot authorize deployment.

### Exact Stage-2 admission command

Run from `research-harness/` after review and commit.

```bash
pack=phase3_r1_slot08_mgc_comex_open_trend_lucid
design=$(PYTHONPATH=src:. python3 -B "packs/$pack/run_study.py" --print-reservation |
  python3 -B -c 'import json, sys; print(json.dumps(json.load(sys.stdin)["params"]))') &&
scripts/run_phase1_worker.sh --phase phase3 --slot 8 --pack "$pack" \
  --study-script run_study.py \
  --mechanism mgc_comex_floor_open_range_breakout_to_settlement_v1 \
  --hypothesis-family mgc_comex_open_trend \
  --delta-min 1500 --max-ruin 0.05 --max-outlay 4500 \
  --params-json "$design"
```

Verified reservation digest: `d33c22379cd597279210a2cb0816e704e930720ec057baaef7be088557c535fb`

No real-bar study was executed. Both registries were accessed read-only, and the pack ledger remains untouched.