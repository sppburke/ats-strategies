# Slot 10: MGC tight-stop reversion on LucidPro $50K

The pack is built and all 16 synthetic tests pass with your exact command, but **I recommend not reserving `s=1` for this design**. I expect it to return `KEEP` (don't trade it). No real bars were read and no trial is registered.

## Why it will probably fail
At the reversion strength published for futures, trades gross about 1–2 ticks per micro, against a $2.58 fee.

Synthetic power at `s=1`, `B=2000`; cash is the best arm's yearly net:

| Setting | Gross ticks per trade, 2023–24 / 2025–26 | Net cash a year, 2023–24 / 2025–26 | Passed |
|---|---:|---:|---:|
| No reversion | 0.5 / -0.1 | -$1,104 / -$1,112 | 0 of 10 |
| **Published strength** | **1.3 / 1.1** | **-$1,054 / -$1,059** | **0 of 24** |
| About 7× published | 11.1 / 8.2 | $2,036 / -$1,145 | 0 of 10 |

- **Payouts:** at published strength, 93–96% of simulated years have no payout.
- **The test can pass:** one control history with a strong injected edge returned `CHANGE`, at about 18–21 gross ticks per trade.
- **Assumptions:** the synthetic volatility levels are my round numbers, not measured from the MGC file.
- **Single feed:** with `PROVISIONAL_SINGLE_FEED`, even a `CHANGE` couldn't be acted on.

## Where the mandate's premise breaks
- **Tighter stops didn't help.** With the same injected drift, a 20-tick stop earned $2,892 a year, against about $6,800 at 28 or 37 ticks. Costs outweigh the extra micros.
- **A $38 stop gives 3 micros, not 4,** so I capped stops at 37 ticks. Average size was about 5 micros in 2023–24 and 4 in 2025–26.
- **The cap isn't the only problem.** Raising it to 150 ticks on an earlier grid still lost about $950–$1,010 a year in 2025–26.

## The design
It fades a stretched move away from session VWAP once the push stalls. Decisions run 07:45–11:55 CT, and every trade is flat by 12:55 CT.

- **Grid:** four arms, `stretch_min` 0.20 or 0.30 × `target_r` 2 or 3. I lowered the stretch levels from 0.30/0.45 on synthetic bars because the 0.45 arms traded too rarely.
- **Exits:** they use fixed clock times, because the simulator aborts the whole study if an exit bar is missing.

## Literature
- **For:** Safari & Schmidhuber 2025 (futures including gold revert within about 30 minutes), Krohn et al. 2024 and Evans 2017 (reversals around the currency fixes).
- **Against:** Kaminski & Lo 2014 (stops hurt mean-reverting strategies) and Osler 2002 (stop orders extend moves). Safari and Krohn both warn that costs absorb the effect.

## Questions for you
1. **Should this run at all?** Running it uses this family's `s=1` for a likely `KEEP`; skipping it keeps that open for a stronger gold idea.
2. **Is `s=1` legitimate?** A copy of the live registries does assign `s=1`. But Phase 1 already ran a VWAP fade on MNQ (`KEEP`), and the playbook counts the same idea on another instrument as the same family.

Two MGC breakout studies also ran on this file today. The registry shows no verdicts for them, and I used nothing from them.

## If you run it
Commit first, then from `research-harness/`:

```bash
P=packs/phase3_r2_slot10_mgc_reversion_lucid
scripts/run_phase1_worker.sh --phase phase3 --slot 10 --pack phase3_r2_slot10_mgc_reversion_lucid \
  --study-script run_study.py --mechanism mgc_session_vwap_stall_fade_band_stop_v1 \
  --hypothesis-family mgc_intraday_reversion_lucid --delta-min 1250 --max-ruin 0.05 --max-outlay 2500 \
  --params-json "$(python3 -B $P/run_study.py --print-reservation | python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["params"]))')"
```

**Not checked:** the real feed, real MGC slippage, overlap with MNQ trades (the runner reports it) and C# parity.

Everything is in `packs/phase3_r2_slot10_mgc_reversion_lucid/`; start with `HYPOTHESIS.md`. The full power results are in `reports/synthetic_power.json`.
