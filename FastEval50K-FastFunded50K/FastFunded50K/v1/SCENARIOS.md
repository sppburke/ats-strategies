# FastFunded50K v1 offline scenarios

**All expected outcomes passed.** The failure cases below require the strategy to refuse settlement. No live account or installed NinjaTrader instance was used. [R124 §2](reviews/R124_code_review_v33.md#2-remaining-live-defects) still blocks live use.

[Changes](CHANGES.md) · [Analyzer results](ANALYZER.md) · [Harness and receipts](harness_ff1.zip)

## R124 §3.3 historical FPX

The driver ran each scenario long and short against unmodified FastPass50K v33 with `Funded=true`, `FundedVersion=10` and against FastFunded50K v1 with its fixed preset 11. Both used `BacktestChain=true` and the $2,000 reserve. The 20 outcomes appear in `receipts/cases10.log` and `receipts/cases11.log`. Each case also has separate trade and payout files in `receipts/cases/`.

| Evidence on the final trade | v33 preset 10, both sides | v1 preset 11, both sides |
| --- | --- | --- |
| A new retry object reuses the cancelled FPX ID. No acknowledgment. The protective target fills. | COMPLETE, erroneous $500 payout | `Reused funded FPX`, FAILED, $0 |
| Distinct retry ID, no acknowledgment. The protective target fills. | FAILED, $0 | FAILED, $0 |
| Distinct retry ID, retry fills after the call returns. | COMPLETE, $500 | COMPLETE, $500 |
| Distinct retry reports Working inside the call, then fills after return. | COMPLETE, $500 | COMPLETE, $500 |
| Execution arrives inside the first managed FPX call before binding. | `Unbound funded FPX`, FAILED, $0 | `Unbound funded FPX`, FAILED, $0 |

### Fixture and assertions

1. `R124.cs` uses the driver's order, execution and position callbacks. After checking the preset defaults it sets `MaxMicros=1` for this fixture. It supplies a 200-point yardstick and calls `TryEnter` with a 232-tick VORB stop and a 464-tick target. Each one-micro target earns 116 points at $2 per point less $2 cost.
2. Nineteen synthetic days with $230 each produce $4,370 profit. The test checks one account, a $100 locked floor, $230 best day and zero payouts. The final trade is on December 8, 2026. A $230 gain leaves $4,600 before settlement. After the $2,100 buffer and $2,000 reserve, $500 is available.
3. For the retry cases, cancel FPX 100 with zero fills and verify that the pending flag clears. The separate retry object returns 100 or 101. Even after catching `Reused funded FPX`, the test sends the late target fill, cancels the stop, reports flat and delivers both final bars. That proves the failure persists through otherwise payable closing evidence. A silent distinct retry leaves an unsettled order. A reported and executed distinct retry settles normally.
4. For the synchronous execution case the stub invokes the fill from inside its managed exit method. Both builds reject that execution before crediting any profit. The balance stays at $4,370. The working-report control shows that a newly created order row during the call is allowed.
5. Terminate each instance and assert the range status, failure flag, payout count, exact CSV content and balance. Successful payout files contain `2026-12-08,1,500.00,4100.00`. Failed payout files contain only the header. The synchronous execution case remains the inherited MEDIUM issue.

## Sizing boundaries

`Checks.cs` tests both sides on both builds. With $2,000 room and a 50-tick stop, each micro risks $25 before costs. It repeats the floor tests at `FloorLock=100` and `250` to detect a hard-coded threshold.

| Condition | Expected and observed |
| --- | --- |
| One dollar below lock | 6 micros for v11, 8 for v10 |
| At lock with a $1 day loss | 8 micros on both builds |
| One dollar above lock with $299 day profit | 8 micros on both builds |
| $300 day profit | No new entry |
| $127 and $126 room | One micro, then no entry after margin and cost |
| $50,000 room | Capped at 40 micros |
| Night signal | No entry |
| Open signal, native 200-tick target | 50-tick stop, 100-tick target |
| Midday signal | 80-tick stop, 160-tick long target, 130-tick short target after the native cap |

The full historical run retains `MaxMicros=40` and all other sizing defaults. Of 3,173 v11 trades, 413 occurred below the lock and 2,760 at the lock. The first trade using the locked floor entered on 2020-08-25 at 10:01 Chicago. The [Analyzer report](ANALYZER.md) gives the strict and diagnostic results.

## Isolation and inherited behavior

The simulated v1 startup uses an empty drill-only schedule, a flat account and a fixed playback clock. See `Checks.cs` and `receipts/startup.log`. All files are test fixtures below the extracted harness.

| Check | Observed result |
| --- | --- |
| Property reflection | 27 NinjaScript properties. Both mode getters are private and have no setter. |
| Default exports | One chain and one sibling payout file in the new directory. |
| Same account stem | Files for `DEMO-1` used `FastFunded50K/DEMO_1`. All six pre-existing FastPass50K files, including its manual switch, retained their original contents. |
| Record | 17 lines with `format=9`, `account=DEMO-1`, `mode=funded` and `FundedVersion=11`. |
| Identity | DataLoaded and the timestamped account log immediately before `startup` matched the executing module and `Calculate=OnBarClose`. |
| Startup deferral | A Connecting / Connecting event with both bound services still Connected deferred until the first successful simulated timer check. The clearance line appeared and no HOLD was raised. |
| Manual switch | Created under the exclusive gate. The next timer check latched HOLD and recorded `manualHold=True` in the heartbeat. Zero order actions. |
| Scheduled demo drill | The existing `Funded=false` requirement refused the schedule with HOLD and zero order actions. |

The source audit and targeted simulations cover the fork. The original evaluation callback suites were not rerun. The live FPX limit, notice, connection and recovery code remain as in v33. The manual procedure in [RECOVERY.md](RECOVERY.md) retains the inherited DEMO examples. Scheduled drills and cash-only calibration cannot run on this funded-only build.
