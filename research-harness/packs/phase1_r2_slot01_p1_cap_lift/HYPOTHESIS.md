# Lift the daily cap only while an account is climbing to Payout 1

Slot 1 (DEEPER), pack `phase1_r2_slot01_p1_cap_lift`. Written before any real-bar run. It contains no real-bar result.

| | |
|---|---|
| Mechanism key | `lucid_p1_buffer_build_payout_count_switched_day_cap_lift_v1` |
| Mode | `composite`, policy only: `generate_events` returns zero rows, so the tape is the unmodified VORB + VBreak2 |
| Account | Five LucidPro $50K slots (`DLL_OFF`), MNQ only |
| Baselines | `incumbent_v9` and `no_trade`. The same arm must beat both |

## Mechanism

`FastFunded50K v9` stops trading for the day once the day's modeled P&L reaches $300. Its apparent purpose is to keep one good day under LucidPro's 40% consistency limit. That limit works very differently before and after the first payout.

| | Payout 1 | Payouts 2 to 5 |
|---|---:|---:|
| Cash needed to be paid | $4,600 ($2,100 buffer + $2,000 reserve + $500 minimum) | $4,600 again, starting from about $4,100 |
| Smallest qualifying cycle profit | $4,600 | $500 |
| Largest day that fits inside that cycle | **$1,840** | **$200** |
| Cycle profit needed after a $300 day | $750, so no delay | $750 |
| Cycle profit needed after a $900 day | $2,250, so no delay | $2,250 |

After Payout 1 a big day lengthens the cycle, so $300 is about right and stays. Before Payout 1 the limit does not bind until a single day passes $1,840, so the same $300 protects nothing. It only blocks VBreak2 after a VORB win, and later VBreak2 entries after an earlier one.

Three more facts make the climb the right place to lift it:

1. **Sizing already limits risk.** Each trade risks at most 7.5% of the room above the floor, or 10% once the floor locks, apart from a one-micro minimum. The cap overrides that rule at the moment a win has just increased the room.
2. **The floor moves only at the close.** Profit made earlier in the day does not raise the floor under the next trade. Once the end-of-day peak reaches $2,100, the floor locks at +$100 and further highs cost nothing.
3. **The first payout gates the fleet.** Slots 2 to 5 stay closed until the first payout has settled, two sessions after it is approved. Every session saved on that climb brings four more accounts forward. Test 10 checks this in the engine.

The assignment puts v9's climb at a median of 95 sessions, among the 77.2% of accounts that get there. I could not check those figures in Stage 1. The Stage-2 output reports v9's own numbers beside each arm's.

### Who pays

- **The market.** On a day when VORB has already reached its target, VBreak2 trades the afternoon extension of that range. The other side is dealers and mean-reversion traders who supply liquidity against the move. They keep doing it because most days do not extend. This study claims no new edge. It needs VBreak2's existing edge to survive on days VORB has already won.
- **LucidPro.** It sells a payout claim for a fixed fee, and that claim is worth less the longer the first payout takes. Its rules allow the faster climb. The delay is v9's own choice.

## Parameter

One monotone parameter, four arms. `0` means no cap, so it is the loose end of the axis.

| Arm | `f_day_cap_p1` | Can the 40% limit delay Payout 1? |
|---|---:|---|
| `p1cap_0600` | $600 | No, unless a trade gaps through its target |
| `p1cap_0900` | $900 | No, unless a trade gaps through its target |
| `p1cap_1200` | $1,200 | Rarely. It takes a day already above about $1,090, then a full-size win |
| `p1cap_off` | $0 (off) | Yes, after several full-size wins in one day |

Test 8 checks the first three rows by sweeping opening balances and first wins through the engine. Test 7 works the last one by hand.

Fixed at v9 values: repeat cap $300, reserves $2,000 for all five payouts, minimum request $500, risk 7.5% then 10%.

**Expected directions**

- For the same opening balance and the same day, a looser cap takes every trade a tighter one takes, and sometimes more. This is certain, not a forecast.
- Median sessions to Payout 1 fall as the cap rises. I expect the step from $300 to $600 to be the largest, because full-size wins stay under $900 while room is under $4,500.
- Yearly cash rises, by less at each step. It may flatten or turn down between $1,200 and no cap, where the 40% limit starts to bind.

## Decision thresholds

`delta_min = $500` a year after tax for the five-slot fleet, `max_ruin_prob = 0.05`, `max_outlay = $4,500`.

The host assigns the study number `s`. The next one is 10, which gives `alpha_s = 0.10 / 110 = 0.000909` and `B = 1,100`. The smallest possible p-value is then 1/1,101 = 0.000908, so passing requires no null draw at or above the observed statistic, in both eras, at both block lengths, against both baselines. A real but modest gain will most likely end as `INSUFFICIENT_EVIDENCE`.

## What would make me drop it

1. **Decision.** `KEEP` for every arm.
2. **Speed.** The $600 arm does not lower the median sessions to Payout 1 in both eras. The mechanism is then wrong, whatever the cash shows.
3. **Edge.** `mean_usd_per_changed_session` is zero or negative for the $600 arm in either era. The trades the cap blocks do not pay, and the cap is protecting the account.
4. **Shape.** Only the uncapped arm gains. That is a few lucky days, not a faster climb.

Items 2 and 3 come from a descriptive table that `run_study.py` prints beside the verdict. It adds no arm and cannot change the verdict.

After `KEEP` or `INSUFFICIENT_EVIDENCE` I propose closing the family: no finer cap grid, and no pairing with risk or reserve changes.

**A known way to fail.** The bridge returns `KEEP` if an arm's worst-5% outlay exceeds v9's by more than half a cent. An earlier first payout also buys the next four evaluations earlier, which can deepen the wallet's low point. This happened on synthetic bars. If it happens on real bars, the verdict stands and I will not argue it away.

## Why this is not a closed family

| Closed family | Difference |
|---|---|
| `account_setting_grids` | Those sweeps used one cap for the life of the account ($0, $300 or $600). That nets a faster first payout against slower repeat cycles. Here the cap changes only on the account's own payout count, and risk and reserves do not move |
| `vorb_vbreak2_inner_micro_tweaks` | No signal, stop, target or window changes. Test 1 checks that the tape is identical |
| `v1_q2_stuck_relaxation` | The $400 stuck-room rule is unchanged |
| `r173_rejected_mnq_rules`, `spd011_passive_breakout_limits`, `phase1_cross_instrument_es_rty` | No new entry rule, no resting entry orders, no other instrument |

It is still a descendant of the account-setting work. Until its first payout, an account in the $600 or uncapped arm trades exactly as it did under that static cap. The ledger therefore starts from 113,231 prior trials.

## Literature

From the local 14,214-paper library. None of these papers studies a prop-firm contract. They support the direction, not the size.

| Title | Topic | File | Used for |
|---|---|---|---|
| On Portfolio Optimization under Drawdown Constraints (Cvitanić, Karatzas, 1995) | portfolio-construction-risk | `library/portfolio-construction-risk/1995_On-Portfolio-Optimization-under-Drawdown-Constraints__afd965.pdf` | Restates Grossman and Zhou: the optimal policy invests a constant proportion of the distance between wealth and its floor. v9's sizing has that form, and a dollar profit cap breaks it |
| Portfolio Optimisation under Nonlinear Drawdown Constraints in a Semimartingale Financial Model (Cherny, Obłój, 2013) | portfolio-construction-risk | `library/portfolio-construction-risk/2013_Portfolio-Optimisation-under-Nonlinear-Drawdown-Constraints-in-a-Semim__06782f.pdf` | Covers floors that are a general function of the running maximum, such as a floor that trails and then locks |
| Minimizing the Probability of Lifetime Drawdown under Constant Consumption (Angoshtari, Bayraktar, Young, 2016) | portfolio-construction-risk | `library/portfolio-construction-risk/2016_Minimizing-the-Probability-of-Lifetime-Drawdown-under-Constant-Consump__29f453.pdf` | Below a threshold the optimal policy avoids new highs. Above it, the policy lets the maximum rise to the safe level. A limit on gains can be right in one stage and wrong in another |
| Maximizing the Goal-Reaching Probability before Drawdown with Borrowing Constraint (Yuan, Li, 2021) | portfolio-construction-risk | `library/portfolio-construction-risk/2021_Maximizing-the-Goal-Reaching-Probability-before-Drawdown-with-Borrowin__2b5e36.pdf` | Same shape as the climb: reach a safe level before a moving floor, with limited leverage |
| Reaching Goals by a Deadline: Digital Options and Continuous-Time Active Portfolio Management (Browne, 1999) | portfolio-construction-risk | `library/portfolio-construction-risk/1999_Reaching-Goals-by-a-Deadline-Digital-Options-and-Continuous-Time-Activ__d85581.pdf` | Reaching a wealth goal by a fixed date. Here the date is the end of the 252-session year |
| Optimal dividend strategies for a catastrophe insurer (Albrecher, Azcue, Muler, 2023) | portfolio-construction-risk | `library/portfolio-construction-risk/2023_Optimal-dividend-strategies-for-a-catastrophe-insurer__3b6995.pdf` | Barrier payout policies whose level depends on the state. This study keeps the payout barrier and changes only the climb to it |
| Optimal Dividend and Reinsurance Strategy of a Property Insurance Company under Catastrophe Risk (Liang, He, Wu, 2010) | portfolio-construction-risk | `library/portfolio-construction-risk/2010_Optimal-Dividend-and-reinsurance-strategy-of-a-Property-Insurance-Comp__e43598.pdf` | Risk exposure and payouts are chosen jointly, not separately |
| On Control of Drawdown: Robust Invariance and Optimality (Hsieh, 2026) | portfolio-construction-risk | `library/portfolio-construction-risk/2026_On-Control-of-Drawdown-Robust-Invariance-and-Optimality__e3c7f4.pdf` | Under one drawdown limit, the optimal state-dependent policy earns no less than fixed gains, and strictly more over two or more stages when the fixed policy has a positive edge |

## Already seen, and limits

- **Data.** Both dev series (2019-05-06 to 2026-07-31) have been used by every earlier MNQ study. A pass is `PROVISIONAL_RETROSPECTIVE`. The holdout stays sealed.
- **Costs.** Live execution is `UNCALIBRATED`, with 0 of the 30 required fills. The lift adds market entries, so the 2-tick and 4-tick stress runs matter.
- **Sources I could not open.** `DECISION.md` and the SPEC are not mounted in Stage 1. What I say about the static sweeps and SPEC 5.4 comes from the assignment and the registry.
- **Deployment.** The live model has one cap and no payout count. A `CHANGE` would need new code or an operator step after the first payout, then its own parity gates.

## Stage 2

Run this from `research-harness/`. The launcher's default `--max-outlay` is 5,000. This study is registered at 4,500, so pass it explicitly. A mismatch is refused, but only after the reservation has used up a study number.

```bash
P=phase1_r2_slot01_p1_cap_lift
PARAMS=$(PYTHONPATH=src:packs/$P python3 -B -c 'import json, strategy; print(json.dumps(strategy.RESERVATION_PARAMS))')
scripts/run_phase1_worker.sh --slot 1 --pack $P --study-script run_study.py \
  --mechanism lucid_p1_buffer_build_payout_count_switched_day_cap_lift_v1 \
  --params-json "$PARAMS" --delta-min 500 --max-ruin 0.05 --max-outlay 4500
```
