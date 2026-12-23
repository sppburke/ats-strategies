# Slot 09: European cash-open drift, ready for host review

The pack is complete and `test_pack.py` passes 13 of 13. Everything so far ran on synthetic bars, so **there is no evidence yet that this makes money on real MNQ data**.

**Before you reserve a study:** the registry lists MNQ "momentum" and "impulse" rules among the R173 rejects. The R173 document isn't mounted here, so I couldn't rule out that one of them already traded the European morning. Please check that first.

## (a) Papers
Full paths and page numbers are in `design.md`.

- **Boyarchenko, Larsen & Whelan 2022, and Bondarenko & Muravyev 2020:** the well-known overnight drift falls almost entirely *before* 02:00 CT, and the rest of the day earns about zero. I therefore rejected a simple long-only rule.
- **Gao et al. 2018:** the first half-hour predicts the last half-hour, and more strongly when the open is volatile (R² rises from 0.6% to 3.3%).
- **Li et al. 2022, Baltussen et al. 2021, and *Trends and Reversion* 2025:** intraday momentum appears across many markets, and moves lasting hours tend to persist in European hours too.
- **Lou, Polk & Skouras 2019:** price pressure tends to reverse when the next group of traders arrives, so the trade ends before the US open.

None of these papers tests MNQ or this exact rule, so it is an extrapolation.

## (b) Mechanism and arms
- **Signal:** follow the first 30 minutes after the London/Frankfurt open if they agree with the overnight move and are large compared with the last 60 sessions.
- **Timing:** enter around 02:31 CT and exit at 07:25 CT, before the 07:30 US data releases. In weeks when US and European clocks differ, entry is an hour later.
- **Overlap:** the trade is always closed before VORB or VBreak2 can fill. The bridge's own overlap figure will still look high (92% on synthetic bars) because it counts shared days, not shared time.

| Arm | Minimum opening move (× median) | Stop (× median range) |
|---|---:|---:|
| `k050_s050` | 0.5 | 0.5 |
| `k050_s100` | 0.5 | 1.0 |
| `k100_s050` | 1.0 | 0.5 |
| `k100_s100` | 1.0 | 1.0 |

## (c) Verification
```
Ran 13 tests in 28.463s
OK
```
- **Causality:** the suite passes for every arm, and a deliberately cheating version fails it.
- **Stage-2 rehearsal:** `run_study.py` ran end to end on synthetic bars against a throwaway registry, with these thresholds and B=1000. It returned `KEEP`, which is correct because those bars contain no edge.
- **The $1,500 bar is demanding:** with a planted edge of 40 points per trade, two arms cleared it in one synthetic era and none did in the other. The incumbent has no edge in those bars, so this isn't a forecast.

## (d) Host commands
Run these from `research-harness/` after committing the pack. The first is an optional data check that registers no trial and shows no P&L; I haven't been able to run it on real bars.

```bash
scripts/sandbox.sh --mode=build --worker-pack phase1_slot09_europe_open_drift -- \
  python3 -B "$PWD/packs/phase1_slot09_europe_open_drift/run_study.py" --preflight-only

scripts/run_phase1_worker.sh --slot 9 --pack phase1_slot09_europe_open_drift --study-script run_study.py \
  --mechanism mnq_european_cash_open_confirmed_repricing_continuation \
  --params-json '{"k050_s050":{"open_impulse_k":0.5,"stop_range_mult":0.5},"k050_s100":{"open_impulse_k":0.5,"stop_range_mult":1.0},"k100_s050":{"open_impulse_k":1.0,"stop_range_mult":0.5},"k100_s100":{"open_impulse_k":1.0,"stop_range_mult":1.0}}' \
  --delta-min 1500 --max-ruin 0.10 --max-outlay 4500
```

## Known risks
- **Missing exit bars:** the bridge crashes if a trade is still open and the 07:25 CT minute has no bar. The data check lists any such days, so run it before spending a study number.
- **It trades first each day:** evaluation accounts risk most of their room on each trade. If this rule has no edge, it could use up evaluations that VORB might have passed.
- **NinjaTrader code:** `design.md` has only an uncompiled sketch, so Gate A stays blocked until it is built.
