# Slot 04: leverage-effect volatility-regime pack

The pack is complete, and all 16 synthetic-bar tests pass. No real bars were read, so **nothing here shows an edge yet**. The mission's goal of fewer funded blowups is also unproven: on edge-free synthetic bars, 85–93% of the pack's funded accounts die before a first payout, against 84–91% for the incumbent. Any improvement has to come from real drift.

## (a) Papers
| Paper | Finding used |
|---|---|
| *The Overnight Drift* (Boyarchenko, Larsen, Whelan 2022) | Overnight returns are positive from 00:00 to 04:00 ET, and much stronger after selloffs. The 09:00–10:00 ET hour is "large and negative" only in crisis periods |
| *Leverage and Volatility Feedback Effects* (Bollerslev, Litvinova, Tauchen 2006) | Losses raise volatility for several days, but volatility does not predict returns |
| *HAR-RV* (Corsi 2009) | Five-day realized volatility as the state |
| *Regime Changes and Financial Markets* (Ang, Timmermann 2011) | The high-volatility regime has low average equity returns |
| *When Do Stop-Loss Rules Stop Losses?* (Kaminski, Lo 2014) | Under a random walk, a stop only lowers expected return |

`design.md` also covers the evidence against the idea. The overnight effect mostly disappears after costs, and the calm-day long has the weakest support.

## (b) Mechanism and arms
The regime is the 5-session realized variance, ranked against its previous 252 values, using sessions before day `d` only. Entries follow the clock, with no price trigger.

| Sleeve | Condition | Trade (CT) |
|---|---|---|
| Night long | Last cash session closed down | 23:00 to 03:00 |
| Calm-day long | Calm regime | 09:00 to 15:00 |
| Turbulent open short | Turbulent regime | 08:00 to 09:00, then flat for the day |

The four arms combine `turb_quantile` 0.67 or 0.80 with `stop_frac` 0.20 or 0.30 of the median cash range.

The folder already held an unfinished attempt, and I fixed two problems in it:
- **Closed-family overlap:** about 44% of its day entries matched a VORB or VBreak2 entry in minute and side, so I replaced that sleeve. The new entries match the incumbent's side 15.7% of the time and oppose it 15.4%, which is chance.
- **Duplicate arms:** its two stop settings became nearly identical at higher MNQ ranges. A test now guards against that.

## (c) Verification
```
SignalTests + CausalityTests                      Ran 9 tests   OK
ExecutionTests + stage-two call + lifecycle       Ran 5 tests   OK
test_lucid_study_smoke                            Ran 1 test    OK
test_run_study_end_to_end                         Ran 1 test    OK
```
I ran the final files as four parallel shards covering every test, not as the single `test_pack.py` command. That one-line command ran only on the inherited version (15/15).

## (d) Stage-2 command
Commit the pack first, because the host refuses uncommitted code.
```bash
scripts/run_phase1_worker.sh --slot 4 --pack phase1_slot04_asym_vol_regime \
  --study-script run_study.py \
  --mechanism leverage_effect_rv_regime_scheduled_asymmetric_participation_v1 \
  --family-tag leverage_effect_vol_regime \
  --params-json '{"q67_k20":{"turb_quantile":0.67,"stop_frac":0.2},"q67_k30":{"turb_quantile":0.67,"stop_frac":0.3},"q80_k20":{"turb_quantile":0.8,"stop_frac":0.2},"q80_k30":{"turb_quantile":0.8,"stop_frac":0.3}}' \
  --delta-min 1500 --max-ruin 0.10 --max-outlay 4500
```
A scratch copy of the registry accepted this reservation as study `s=8` (`alpha_s` = 0.00139, `B` = 1000). The number will be higher if other slots reserve first.

**Before admission:**
- **R173 rules:** compare the two day sleeves with R173 lines 167–171. That document isn't mounted here, so I could only check against the family names in the registry.
- **Missing bars:** the study drops any session with no bar at a scheduled exit minute, for every arm and the incumbent. It aborts if there are more than 30, which would use up a study number.
