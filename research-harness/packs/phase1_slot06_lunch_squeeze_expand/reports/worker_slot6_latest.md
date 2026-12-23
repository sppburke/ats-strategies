# Slot 06: lunch squeeze, afternoon expansion

The pack is finished and all 11 tests pass, but only on synthetic bars, so **I have no evidence yet that it makes money**. The most likely Stage-2 result is `INSUFFICIENT_EVIDENCE`. At study number 4, an edge has to be about 0.3R per trade to pass, and a realistic one is 0.10–0.15R.

## (a) Papers cited
I read these as database excerpts, not full papers. Exact paths and pages are in `design.md`.

| Paper | What it contributes |
|---|---|
| Andersen & Bollerslev 1997; Martins et al. 2025 (ES and NQ) | Lunch is always quiet, so the squeeze is ranked against its own history |
| Baltussen et al. 2021; Gao et al. 2018 | The day's move tends to continue into the close, more so on volatile days |
| Zarattini et al. 2025 | Intraday breakout entries on SPY did best in volatile markets |
| Osler 2002; Kaminski & Lo 2014 | Stop orders cluster beyond obvious levels; a stop only helps when moves persist |
| Fleming et al. 2026; *Pre-FOMC Uncertainty Accumulation* 2026 | Treasury auctions close at 12:00 CT and FOMC releases come at 13:00 CT, so breaks that jump are skipped |
| Brooks (evidence against) | Most breaks of a tight range fail within a bar or two |

## (b) Mechanism and arms
1. **Squeeze:** divide the 10:31–12:00 CT range by the 08:31–10:30 CT range. The day qualifies if that ratio ranks low among the last 60 full sessions.
2. **Side:** fixed at 12:00 CT by whether the session is up or down since its open.
3. **Entry:** the first close from 12:01 to 13:45 CT that is 5–50% of the lunch range beyond its edge. It fills at the next bar's open.
4. **Exit:** a hard stop of at least 40 ticks, no profit target, and flat at 15:00 CT (`m=1320`). There is at most one trade per session.

| Arm | Squeeze rank at most | Stop inside the broken edge |
|---|---:|---:|
| `q35_s075` | 35% | 0.75 × lunch range |
| `q35_s100` | 35% | 1.00 × lunch range |
| `q50_s075` | 50% | 0.75 × lunch range |
| `q50_s100` | 50% | 1.00 × lunch range |

## (c) Verification
`python3 -B -m unittest -v test_pack.py` passed 11 of 11. I then added an on/off switch for trending afternoons to the synthetic data and reran all 11, split into three parallel parts:

```text
Ran 1 test in 31.995s   OK   (end-to-end Lucid smoke run, plus run_study.py wiring)
Ran 4 tests in 9.720s   OK   (causality on every arm, a peeking version is caught, closed-family overlap, monotonic arms)
Ran 6 tests in 21.226s  OK   (bar-by-bar replay matches, valid events, hand-worked trades, missing data, study card, grid)
```

- **No sign of look-ahead:** on 12,000 random-walk sessions, every arm lost only about its costs (−0.01R to −0.03R before slippage).
- **Reservation check:** the command below reserved correctly on a throwaway registry, with matching parameters and thresholds.

## (d) Host Stage-2 command
Commit the pack first, then run this from `research-harness/` outside 08:25–17:05 CT on weekdays:

```bash
scripts/run_phase1_worker.sh --slot 6 --pack phase1_slot06_lunch_squeeze_expand \
  --study-script run_study.py \
  --mechanism mnq_lunch_range_squeeze_afternoon_expansion_v1 \
  --params-json '{"param_grid":{"q35_s075":{"squeeze_q":0.35,"stop_frac":0.75},"q35_s100":{"squeeze_q":0.35,"stop_frac":1.0},"q50_s075":{"squeeze_q":0.5,"stop_frac":0.75},"q50_s100":{"squeeze_q":0.5,"stop_frac":1.0}},"grid_layout":[["q35_s075","q35_s100"],["q50_s075","q50_s100"]],"mode":"composite","fixed":{"morning_m":[931,1050],"box_m":[1051,1140],"trigger_last_m":1245,"exit_m":1320,"lookback":60,"min_bar_frac":0.9,"break_frac":0.05,"chase_frac":0.5,"min_stop_ticks":40,"target_ticks":0}}' \
  --delta-min 1500.0 --max-ruin 0.1 --max-outlay 4500.0
```

## Before you admit it
- **Check R173 lines 167–171.** One rejected rule there is labelled only "range", and that file isn't available in this sandbox. If it is a midday range breakout, this pack overlaps a closed family.
- **It can be rejected even if profitable.** The bridge returns `KEEP` if worst-5% outlay rises at all against the incumbent. That happened in 36 of 44 synthetic comparisons, typically by $50–$300.
- **$1,500 a year is a high bar.** On synthetic afternoons built to trend, the five-slot fleet gained only about $180–$1,480 a year.
- **The NinjaTrader code is an uncompiled sketch.** Only its logic was replayed, in Python.
