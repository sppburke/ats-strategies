# Slot 02: opening trend with a volatility-scaled hold

The pack is complete and all 12 tests pass, but I expect the study to return `KEEP` (don't trade it). It also has one open check before admission. No real bars were read.

## Before you admit it
1. **Check the R173 overlap.** The registry says R173 rejected MNQ "momentum" and "impulse" rules but doesn't define them, and that document isn't mounted here. This is a momentum rule in the broad sense, so I can't prove it isn't a retest. Someone needs to compare it with `R173_fasteval_sleeve3_non_mnq.md:167-171`. The other five closed families are clearly not touched.
2. **Decide if it's worth a study slot.** On synthetic bars, clearing the $1,500/yr minimum takes a trade Sharpe a little over 2. The best published figure for this signal is 1.33. The mandatory `half_edge` stress still lost money at 2.8. Each admitted study also tightens the significance threshold for the next one, so I'd put this behind stronger packs.

## (a) Papers
All were retrieved from the local library, and the figures were read in the papers' own text. `design.md` has paths, pages and three more papers.

| Paper | Finding used |
|---|---|
| Zarattini et al., *Beat the Market* | Defines the "noise area" entry; Sharpe 1.33 on SPY, higher when VIX is high |
| Gao et al., *Market Intraday Momentum* | R² rises from 0.6% on quiet days to 3.3% on volatile ones |
| Baltussen et al., *Hedging Demand and Market Intraday Momentum* | Dealer hedging pushes the day's move into the close |
| Bianco & Renò, *Unexpected volatility and intraday serial correlation* | Predictable volatility **lowers** trend persistence |
| Kyle & Obizhaeva, *Market Microstructure Invariance* | Active markets transfer risk faster |

The papers disagree on whether hot days deserve a longer or shorter hold, so the study tests both directions.

## (b) Mechanism and arms
- **Entry:** every half hour from 09:00 to 11:00 CT, follow the move from the cash open if it is more than half the normal size for that time of day.
- **Bracket:** the stop is a quarter of the range still expected today, and the target is four stops. Both scale with recent cash range and tonight's overnight range.
- **Arms:** all three take identical entries, stops and targets. Only the exit differs.

| Arm | `horizon_eta` | Exit |
|---|---:|---|
| `hot_days_shorter` | -1 | Earlier on volatile days |
| `fixed_clock` (control) | 0 | Always 15:00 CT |
| `quiet_days_shorter` | +1 | Earlier on quiet days |

The half-width entry band and the stop size are my choices, set on synthetic bars.

## (c) Verification
`python3 -B -m unittest -v test_pack.py` gives `Ran 12 tests in 45.354s, OK`. The main checks:
- **Causality:** the suite passes for every arm, and it catches a deliberately peeking version.
- **NinjaTrader logic:** a bar-by-bar twin of the `OnBarClose` logic reproduces every event.
- **Bridge smoke test:** the required synthetic call to `run_phase1_lucid_study` succeeds.
- **Stage-2 script:** it runs end to end under a mock host reservation. A full-length synthetic rehearsal took about a minute.

**Engine crash avoided:** the fleet engine crashes if there is no bar at a scheduled exit minute, for example during a trading halt. `run_study.py` drops those sessions for every arm and the incumbent, and lists the dates. If many fall inside the scored eras, don't trust the result.

`run_study.py` also compares the arms with each other, which the bridge doesn't do. That comparison can't change a verdict.

## (d) Host Stage-2 command
```bash
scripts/run_phase1_worker.sh --slot 2 --pack phase1_slot02_vol_scaled_hold --study-script run_study.py \
  --mechanism mnq_open_noise_band_trend_vol_scaled_hold_v1 \
  --params-json '{"hot_days_shorter": {"horizon_eta": -1.0}, "fixed_clock": {"horizon_eta": 0.0}, "quiet_days_shorter": {"horizon_eta": 1.0}}' \
  --delta-min 1500 --max-ruin 0.10 --max-outlay 4500
```

Commit the whole pack first, because the launcher refuses uncommitted files. That includes `scratch/`, which holds synthetic exploration from this session and an earlier one that timed out. I replaced that session's unfinished `strategy.py`.
