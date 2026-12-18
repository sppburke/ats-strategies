# R3 calibration evidence review

**The fee model is verified for simulated DEMO.** The trade executed as designed, the watch made the correct decisions, and the morning reconciliation passed legitimately. There is a separate v44 issue with split cash postings that affects readiness for ordinary sessions.

Run `3d1908efa9ea4bbb8bae5d40e043288a` · 2026-12-17 CT · Trading date 2026-12-18.

## 1. Trade and watch

The configuration readback matches the scheduled drill. The initial enable returned exit 1 because of the documented Order Confirmation interruption. The subsequent acknowledgment and independent inspection confirmed exactly one enabled DEMO row. `enable.ok` was justified.

The [FLAT receipt](run/1217_reconcile_FLAT_181130_3038485.txt) and [last complete pre-entry view](run/tf_182930.txt) agree on nine terminal orders, five executions, zero positions and cash 50565.08. The eight historical orders match the December 15 archive. The ninth, manual limit `747786120089`, was cancelled with zero fills.

The [full CAL database rows](run/1217_reconcile_CAL_201953_3734239.txt) establish the following.

| Order | Action | Price | Outcome |
|---|---|---:|---|
| 747786120100 | Buy 1 Market | 27465.25 | Filled 18:30:00.236 |
| 747786120111 | Sell 1 Stop Market | 27455.25 | Filled 27455.00 at 18:30:13.385 |
| 747786120114 | Sell 1 Limit | 27485.25 | Cancelled 18:30:13.493 |

The entry signal was `FPL1_af4da0735eba462484caca17de9e5964`. Both protective orders reference that signal and exclusively share OCO `747786120100_1`. Both reached Working. The stop incurred one tick of adverse slippage. No timed exit, duplicate submission, unrelated order or extra execution appeared.

### Watch decisions

I replayed all 63 evaluator decisions in memory against the preserved observations. All 61 CONTINUE decisions, the FLAT request, NORMAL END, notes and resulting `state.json` matched exactly.

| CT | Evidence and decision |
|---|---|
| 18:11:20–18:11:55 | Enable accepted, clean_restart PASS, FLAT 132/132, baseline accepted and armed before START_BY. |
| Through 18:29:51 | All 29 pre-entry state reads and 28 pre-entry account views supported continuation. |
| 18:30:03 | `tf_182951.txt` straddled entry. Orders and Positions were sampled earlier than Executions and Accounts. The watch correctly recognized the entry and retained its cash reading. |
| 18:30:12 | `sr_183003.txt` showed the matching reservation, advancing heartbeat and working bracket callbacks. No watch HOLD criterion had matured. |
| 18:30:26 | `tf_183012.txt` established both executions, all 12 orders terminal and flat exposure. |
| 18:30:35 | Fresh `cal_done` PASS matched [the END finding](run/FINDING_cal_183035_END) and persisted state. |

The duplicate END lines are produced by the evaluator and shell wrapper. There was one END finding, no watch HOLD and no manual intervention in R3.

## 2. Independent fee reconstruction

Both new database execution rows explicitly contain `Commission=0.0` and `Fee=0.0`. Both execution-tab commissions and strategy callback commissions are zero. The booking aggregate also reports zero execution fees.

The [timestamped strategy log](run/morning_sr_201827_final.txt#L109-L154) establishes the actual posting chronology.

| Event | CT | Cash balances in sequence | Debit |
|---|---|---|---:|
| Before entry | 18:30:00 | 50565.08 | |
| CashValue #1–4 | 18:30:01.236 | 50564.73 → 50564.54 → 50564.53 → 50564.14 | 0.94 |
| CashValue #5–8 | 18:30:14.371 | 50563.79 → 50563.60 → 50563.59 → 50563.20 | 0.94 |
| CashValue #9 | 18:30:14.386 | 50542.70 | 20.50 |

Each side charged `0.35 + 0.19 + 0.01 + 0.39 = 0.94`.

The first four postings occurred after the entry fill and well before the exit. The [intermediate account view](run/tf_182951.txt#L13-L21) independently confirms entry cash 50564.14 and realized P&L −0.94. The entry debit is directly established.

| Calculation | Result |
|---|---:|
| Gross P&L = (27455.00 − 27465.25) × 2 × 1 | −20.50 |
| Actual cash change = 50542.70 − 50565.08 | −22.38 |
| Round-turn charge = 50565.08 − 20.50 − 50542.70 | **1.88** |
| Final cash = 50565.08 − 0.94 − 0.94 − 20.50 | **50542.70** |
| Fixed-cost modeled P&L = −20.50 − 2 | −22.50 |

The entire fee posted through cash, equally at entry and exit. This independently corroborates December 15's `16.92 / 9 = 1.88`.

## 3. Stopped state and reconciliation

**The [morning summary](run/morning_summary.txt) verdict is correct.** B6 confirmed flatness before and after disable. The subsequent checks at 20:18 CT confirmed all 271 rows disabled, all three runs stopped, unchanged terminal inventory, seven executions and settled cash 50542.70. CAL passed 206/206 checks.

I independently reproduced the stopped verdict from both frozen state reads.

| Durable field | Observed value |
|---|---|
| `status` | RECOVERY |
| `recoveryRequired` | 1 |
| `pendingSignal` | Exact R3 entry signal |
| `pendingDate` and balance dates | 2026-12-18 |
| `start` | 50565.08 |
| `floor` | −2000 |
| `confirmedProfit`, `modelProfit`, `dayPnl` | 0 each |

These are the expected retained pre-trade values during unverified calibration. The actual account result is −22.38 and the logged model and daily result are both −22.50. The difference of 0.12 follows from the fixed modeled cost.

The durable record remains marked for stopped recovery. Ordinary restart requires the prescribed record recovery and verification of the replacement settings.

## 4. Exceptions and ordinary-session consequences

- **Connection startup.** Connecting/Connecting was deferred while both live services were Connected, then explicitly cleared at 18:10:16.342. This satisfies v44 C4. No subsequent connection loss appeared.
- **Timing and exposure.** The entry exchange timestamp preceded its local submission log by 0.749 seconds, within the two-second tolerance. Signed position readings briefly disagreed, including `PositionAccount=0` at 18:30:03.016. Long agreement and final flat agreement are both recorded. The bracket closed in 13.149 seconds. There is no explicit `stop coverage` diagnostic, so continuous protection was not independently demonstrated by polling, although both Working callbacks and the eventual stop execution are established.
- **Strategy HOLD.** The single R3 `commission unverified` HOLD at 18:30:14.362 was expected. The manual HOLD belongs to an earlier run. The additional cash-confirmation timeout at 18:31:18.109 occurred 63.747 seconds after `cash expected NaN`. It precisely satisfies R139 E2's calibration-only exception. The watchdog stopped at 18:33:19.164 with recovery retained.
- **Ordinary-session risk.** The observed split postings expose a material limitation in [v44's ordinary cash checks](ref/FastEval50K_v44.cs#L675-L795). A second distinct entry debit sets `closeHint`, which can prevent strategy-authored exit dispatch. Applying `CashPathAgrees()` to this exact posting sequence with the verified settings also rejects exit-side intermediate balances #5–8, potentially preventing final record commitment even when settled cash agrees. The calibration path bypasses that check. **Review this behavior before relying on unattended ordinary sessions.** The measured fees remain valid.

The CAL receipt's `POSTING UNVERIFIED` qualification is appropriate for its arithmetic-only scope. The preserved cash events, independent account views and explicit database components supply the additional evidence required for B8.

RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=1.88 CashOnlyEntryPerMicro=0.94 CostPerMicro=2