**Slot 9 pack is ready for host review. All 31 synthetic tests passed (100%).**

The strategy implements four standalone MGC Donchian breakout arms, volatility-scaled whole-tick stops, uncapped funded targets, Tier-1 news handling and date-aligned MNQ diagnostics.

- **Family:** `mgc_donchian_mffu_trend`
- **Registry:** `s=1`, `alpha=0.05`, zero prior trials
- **Bootstrap:** `B=2000`
- **Reservation handshake:** Verified
- **Coverage:** `PROVISIONAL_SINGLE_FEED` and `PROVISIONAL_INCOMPLETE_NEWS`

### Synthetic power

| Drift | Economic pass | Statistical CHANGE |
|---:|---:|---:|
| 0.00 | 0/24 | 0/24 |
| 0.30 | 0/24 | 0/24 |
| 0.60 | 15/24 | 0/24 |
| 0.90 | 24/24 | 2/24 |

Power is low under modest drift. These estimates use 99 bootstrap draws per history, with an additional 2,000-draw check documented in `HYPOTHESIS.md`.

**Harness discrepancy:** The installed bridge enforces `era_2023_2024` and `era_2025_2026` for MGC. The pack inherits those canonical definitions to preserve reservation compatibility.

### Exact Stage-2 admission command

Run from `research-harness/` after host commit.

```bash
PACK=phase3_r1_slot09_mgc_donchian_trend_mffu
DESIGN=$(PYTHONPATH=src:. python3 -B "packs/$PACK/run_study.py" --print-reservation |
  python3 -B -c 'import json, sys; print(json.dumps(json.load(sys.stdin)["params"]))') &&
PYTHONPATH="$PWD/src:$PWD" scripts/run_phase1_worker.sh --phase phase3 --slot 9 --pack "$PACK" \
  --study-script run_study.py --mechanism mgc_asia_london_comex_session_channel_breakout_v1 \
  --hypothesis-family mgc_donchian_mffu_trend --delta-min 750 --max-ruin 0.05 --max-outlay 4000 \
  --params-json "$DESIGN"
```

The command arguments and reservation digest were verified. No real bars were accessed, no host reservation was consumed, and the pack ledger remains untouched.