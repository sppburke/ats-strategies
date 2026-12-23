# Slot 08: balanced-session VWAP fade, ready for host admission

The four files are written and all 23 tests in `test_pack.py` pass. No real MNQ bar was read, so there is no evidence yet that this makes money.

## (a) Papers behind the design
| Paper | What it contributes |
|---|---|
| *Do S&P 500 Options Increase Market Volatility? Evidence from 0DTEs* (Adams et al., 2026) | E-mini order-flow reversal lasts about 30 minutes and is gone within the hour, so the hold is 60 minutes |
| *Where Does Gamma Hedge Drive the Intraday Market Move?* (Park, 2024) | Reversal rather than momentum while price stays inside hedgers' break-even range, so trade balanced days only |
| *Hedging Demand and Market Intraday Momentum* (Baltussen et al., 2021) | Momentum returns in the last half hour, so be flat by 14:30 CT |
| *Momentum Exhaustion and Fair Value Reversion* and *A Regime-Conditioned Statistical Mean Reversion Framework* (Bhatti, 2026) | VWAP as the target, and a z-score trigger with a trend filter |
| *Optimal Mean Reversion Trading with Transaction Costs and Stop-Loss Exit* (Leung & Li, 2015) | Enter only in a bounded zone away from the stop |
| *Evaporating Liquidity* (Nagel, 2011) | Reversal profits are pay for supplying liquidity |

- **Evidence against:** *Beat the Market* (2025) profits from the opposite trade, following breakouts in SPY.
- **Limits:** none of these papers tests this rule. Park's result links the first and last half hours, not midday. Exact paths and pages are in `design.md`.

## (b) Mechanism and arms
1. **Balanced open:** at 09:30 CT, the first hour's efficiency ratio is at most `er_max`. Its range is 0.6–1.5 times the 20-session median.
2. **Rejected overshoot:** between 10:30 and 13:30 CT, a close at least `z_entry` sigma from cash-session VWAP is followed by a close back inside the band. VWAP must have traded in the last 90 minutes.
3. **Trade:** fade toward VWAP with a 1-sigma stop (at least 40 ticks) and VWAP as the target. Exit after 60 minutes, so never later than `m = 1290`.

| | `er_max` 0.16 | `er_max` 0.10 |
|---|---|---|
| **`z_entry` 2.0** | `z200_er16` | `z200_er10` |
| **`z_entry` 2.5** | `z250_er16` | `z250_er10` |

## (c) Test output
```
python3 -B -m unittest -v test_pack.py
Ran 23 tests in 40.076s
OK
```
- **Causality:** the bridge suite passes for every arm, and a deliberately peeking version fails.
- **Signals:** they match a separately written reference implementation and a hand-worked event.
- **Fills:** target, stop, gap, both-touched, timed-exit and half-day cases match hand calculations.
- **Study:** the smoke study and `run_study.py` both run end to end on synthetic bars.

**One addition to `run_study.py`:** the engine crashes if the exact exit-minute bar is missing, which would fail the whole study. The script now drops full sessions missing any bar from `m = 1110` to `1290`, for the incumbent and all arms alike, and lists them in its JSON output.

## (d) Stage-2 command
Commit the pack first, then run from `research-harness/`, outside 08:25–17:05 CT on weekdays:
```bash
scripts/run_phase1_worker.sh --slot 8 --pack phase1_slot08_balanced_vwap_revert \
  --study-script run_study.py \
  --mechanism balanced_open_vwap_overshoot_fade_v1 \
  --params-json '{"z200_er16":{"z_entry":2.0,"er_max":0.16},"z200_er10":{"z_entry":2.0,"er_max":0.10},"z250_er16":{"z_entry":2.5,"er_max":0.16},"z250_er10":{"z_entry":2.5,"er_max":0.10}}' \
  --delta-min 1500 --max-ruin 0.10 --max-outlay 4500
```
A throwaway registry accepted these arguments. Host load was about 88 when I started, and the launcher refuses above 16 without `--allow-high-load`.

## Host checks
- **Before admission:** confirm that none of the eleven rejected R173 rules was a VWAP-band fade. I could only read the registry's one-line summary of them.
- **After the run:** review the dropped dates. A session lost to a trading halt rather than a data gap would hide tail risk.
- **Main risks:** an open fade can block a VBreak2 entry for up to 60 minutes. Each stopped fade can also cost an evaluation account, and the composite fails if it raises the incumbent's worst-5% outlay.
