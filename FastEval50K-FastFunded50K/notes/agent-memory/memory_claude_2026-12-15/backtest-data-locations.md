---
name: backtest-data-locations
description: "Where the one-minute bars and the optimization run folders (trade lists) live outside the repo, for any replay or re-analysis of the optimized strategies"
metadata:
  node_type: memory
  type: reference
  originSessionId: f4b160ba-6738-4718-a2c0-255acd4f7058
  modified: 2026-12-08T01:07:03.328Z
---

Data needed to re-analyse the optimized strategies is outside the git tree, in `/mnt/data/ats-strategies-backtests/2026-11-28-optimization/` (seen 2026-11-30):

- `opt/bars/{NQ,MNQ,ES,MES}_m1.parquet`: one-minute bars, US Central, each bar stamped with its closing minute, column `day` = CME session date. On 2026-11-30 they ran to 2026-11-25, twelve days past the back-tests' end (2026-11-13).
- `results/afin1_o<Class>_<candidate>_<MKT>/` and `results/aref1h_o<Class>_<MKT>/`: final and reference runs of the optimized author originals (`trades.csv`, `meta.json`). The replicas' runs are inside the repo at `independent-strategies/optimized/evidence/runs/afin1_<n>_<candidate>_<MKT>/`; NinjaBot's at `/mnt/data/ninja-bot/Optimized Strategies/evidence/runs/fin1_<Class>_<candidate>_<MKT>/`.
- Export format (headerless): col 2 side, 4/5 entry/exit price, 6/7 entry/exit time, 10 profit of one contract before costs, 12 max adverse excursion. An entry stamped t fills at the open of the minute bar stamped t (checked exact on Strategy 115).

- Also in `results/` (seen 2026-12-02): `et1_<Class>_<MKT>/` = the tick simulator's trade lists of the 21 each-tick variants (about one year), `fin_121<X>_s1_<MKT>/` = NinjaTrader runs of the 121 replicas on Order Flow bars. Some exports hold more than one contract in a row (column 4 = quantity; the profit column is for the whole row). The NinjaBot pass bots have no export (real time only): simulate them from the one-minute bars.

- Also in `results/` (seen 2026-12-03): runs of an installed delivered class with nothing set, byte-identical to that class's delivered run: `id1_o<Class>_<MKT>/`, `chk_nqf_*`, `chk2_*` (`params_applied` is `{}` in `meta.json`); NinjaBot's `fin1_*` runs appear both here and in its `evidence/runs/`; `hlc_*` are search runs. A folder's `meta.json` field `strategy_display` names the class that made the run, which is not always the delivered class whose defaults those settings are (the hold-limited NinjaBot classes).

- OrderFlox (seen 2026-12-07): run folders `/mnt/data/orderflox-research/opt/results/ofxr_<cand>_<TAG>_<MKT>/` (study runs, one contract; `ref` = the vendor's values) and `/mnt/data/orderflox-research/parity/ofxo_base_*`, `ofxo2_base_VORB_*`, `ofxo_probe_*` (the open versions = the vendor's builds, vendor sizing), same 16-column export, to 2026-12-04. Bars `/mnt/data/orderflox-research/bars/<MKT>_Minute1_*.csv` equal the ATS bars on every common minute (MES: all but 3); MES there starts 2019 while the ATS MES bars start 2021-11-30. Runs on two-minute bars fill at the open of the one-minute bar one minute before the export's time. VORB exports carry one tick of slippage on market and stop fills.

`independent-strategies/optimized/tools/lib/bars.py` points at an old session scratch path for the same bars; use the path above. Related: [[prop-firm-end-use]].
