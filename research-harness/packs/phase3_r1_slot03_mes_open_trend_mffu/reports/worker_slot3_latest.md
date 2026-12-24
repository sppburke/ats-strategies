The MES opening-range study is ready for the host to run, but **I expect `KEEP`**. In my simulations it only passes if the real edge is about three or more times the published one. All 23 synthetic tests pass. No real bars were used, and nothing is committed because the sandbox has no git repo.

**Strategy:** after the first 30 minutes, it enters on the first close beyond the opening range by a volatility-scaled buffer. It holds to 15:00 CT with no target and a stop of at least 16 ticks. The four arms combine buffers of 0.05 or 0.15 with stops of 0.25 or 0.40, as fractions of the 20-session median cash range.

**Literature:**
- **For:** SPY breakouts held to the close earned about 4 bp per trade after costs (Zarattini et al. 2025).
- **Against:** E-mini momentum turned negative when dealers held the most gamma, 2018–2024 (Adams et al. 2026).

**Synthetic power at `s=1`:**

| True edge | Points per trade | After-tax cash per year | Histories passing |
|---|---:|---:|---:|
| None | 0.2 | −$2,100 | 0 of 13 |
| Published | 2.2 | −$100 | 0 of 14 |
| Twice published | 4.6 | +$8,800 | 0 of 19 |
| 3.5 times | 7.8 | +$36,800 | 5 of 6 |

Cash is for the best arm picked in hindsight, so it flatters the strategy. A `KEEP` would mean this contract can't turn the trend into reliable cash, not that MES has stopped trending.

**Before you launch:**
- **Thresholds:** the launcher's defaults don't match this design, so keep the three threshold flags below. I checked that the reservation digest matches, but I didn't run the launcher itself.
- **MGC packs:** your brief lists the gold eras as 2022–2023 and 2024–2026. The code uses 2023–2024 and 2025–2026.

```bash
P=phase3_r1_slot03_mes_open_trend_mffu   # from research-harness/, after committing
RES=$(PYTHONPATH=src:. python3 -B packs/$P/run_study.py --print-reservation)
scripts/run_phase1_worker.sh --phase phase3 --slot 3 --pack $P --study-script run_study.py \
  --mechanism mes_open_range_vol_scaled_breakout_cash_close_hold_v1 --hypothesis-family mes_open_trend_mffu \
  --delta-min 900 --max-ruin 0.05 --max-outlay 4500 \
  --params-json "$(python3 -c 'import json,sys; print(json.dumps(json.loads(sys.argv[1])["params"]))' "$RES")"
```

**Questions for you:**
1. Is a likely `KEEP` worth using `s=1` and a sweep? I'd run it only if you want a clean negative on record, because it can't realistically approve the strategy.
2. Should this count as a new family? The playbook treats another instrument as another study of the same idea, and MNQ already has a similar opening breakout. Counted that way it would be `s=13` with alpha 0.00055, not 0.05. I followed your brief, and `B=2000` lets you read the result against either threshold.

Everything is in `packs/phase3_r1_slot03_mes_open_trend_mffu/`; start with `HYPOTHESIS.md`. I added one file you didn't ask for, `synthetic_power.py`, which produces the power table.
