# FastEval50K v45 offline scenarios

[Strategy](FastEval50K.cs) · [Changes and log audit](CHANGES.md) · [Harness and receipts](v45_harness.zip) · [R161](R161_v45_review.md) · [R162](R162_v45r2_review.md)

**All 13 round 3 cases failed on reviewed round 2 and passed on final v45**, both directly and with a controlled clock. The earlier R161 cases also pass, 50 direct and 58 with a controlled clock. All five evaluation configurations reproduce 3,853 trades each with zero changed fields. All accounts, balances and payouts in these tests are simulated DEMO model values.

## What the replays establish

- **Round-1 cash controls** in `Burst45.cs` start with stable bracket IDs and move strategy, PositionAccount and the direct account row together. Their stop, target, timer and slot-end results isolate the cash path. The successful one-of-three partial target uses a **single combined partial settlement**.
- **Round-2 cases** in `Round2.cs` vary order identity and position views separately, then combine them. The timing and IDs come from the [masked log](evidence_1217/cal_state_read_after_b6_masked.txt#L112). The same-object transition and the precise order of mutations in the account collection are explicit fixture assumptions. The log does not prove either. The entry signal is generated per reservation.
- The original event was a scheduled calibration with a stop fill. Ordinary trading with verified inputs, a target fill, a longer trade with no close, and the two FPX alternatives are simulations. The harness uses service stubs and physical scratch records. It cannot establish provider scheduling, continuous protection between observations or an installed module ID.

## Round 3 comparison

`round3.sh` compiles `Round3.cs` with the existing fixture helpers against [reviewed round 2](FastEval50K_v45r2_reviewed.cs) and [final v45](FastEval50K.cs). The direct builds use both source files unchanged. Only the controlled-clock copies substitute the timestamp used for fee bursts. Each pair runs the same 13 cases. `check162.py` verifies `receipts/r162.sha`, exact case names, failure reasons and the long and short traces.

| Receipt under `receipts/` | Passed | Failed | Checks reached |
| --- | ---: | ---: | ---: |
| `r162-r2.log` | 0 | 13 | 114 |
| `r162-final.log` | 13 | 0 | 128 |
| `r162-r2-clock.log` | 0 | 13 | 114 |
| `r162-final-clock.log` | 13 | 0 | 128 |

### R162 §8 items 1–5

| Round3.cs lines | Cases | Reviewed round 2 | Final v45 |
| --- | ---: | --- | --- |
| 17–55 · Reversed ID | 2 | FPX submitted in one run, target retirement accepted in another | FPX blocked and recovery retained after a target fill and settlement cash |
| 57–93 · Nested disagreement | 1 | Outer audit credits a timer despite the nested reset | Count stays zero through the end of that audit |
| 57–93 · Failed audit | 1 | Count stays at one through a quote exception | Watchdog HOLD preserved, count reset and provisional reduction retained |
| 95–109 · Missing terminal entry | 1 | Veto retained without escalation | No FPX, existing 15-second closing HOLD and unchanged marker |
| 111–125 · Second debit | 4 | Material-change hint suppressed and FPX submitted | Hint set on the second debit and FPX blocked after settings are restored |

The reversal tests capture the same target through position callbacks as temporary Initialized, provider Submitted and temporary Initialized again. Only then does the first managed callback report provider Submitted. Terms and the order object stay fixed. A single correct entry debit isolates identity from fee behavior.

Both interrupted timer tests start with a pending request and one agreeing sample. The quote hook either briefly changes PositionAccount to flat inside a same-thread position callback or throws a read exception. In both cases the next clean timer leaves FPX blocked. The second fresh timer submits once, with the watchdog HOLD still present in the fault case. The missing-row case removes only the terminal entry from `Account.Orders`, keeps its handle, execution and protective pair, then advances the existing `closingAge` stopwatch to 16 seconds.

The fee controls temporarily change either `VerifiedRoundTurn` to 1.90 or `CashOnlyEntryPerMicro` to −1 on debit two. They sample the hint before restoring the setting. The incomplete path uses 50565.08 → 50564.73 → 50564.23 → 50564.14. The complete path goes straight from 50564.73 to 50564.14 on debit two. Both remain vetoed.

### Decision 35 · Delayed target on both sides

`Round3.cs` lines 127–183 use established brackets, one micro and one entry debit of 0.94. At 18:30:03.016 CT only PositionAccount drops to zero. The request is still outstanding after agreement at 18:30:05.001. At 18:30:10.001 the bid for a long or the ask for a short reaches the target. The full check uses equality. The abbreviated variant repeats the discrepancy and quotes one tick through the target. The quote retreats, all views agree and two five-second timers run before delivery at 18:30:20.001 of the earlier target fill.

| Side and check | Round 2 FPX before callback | Round 2 pending after execution | Final FPX before callback | Final target applied | Final FPX pending |
| --- | ---: | --- | ---: | ---: | --- |
| Long, full | 1 | Yes | 0 | 1 | No |
| Short, full | 1 | Yes | 0 | 1 | No |
| Long, abbreviated | 1 | Yes | 0 | 1 | No |
| Short, abbreviated | 1 | Yes | 0 | 1 | No |

All four final cases verify `minimumClosed=1` and `provisionalClosed=0` on the quote, then settle once at 50603.20 with modeled P&L +38.00 after the stop cancellation. The callback delay is injected. The 17 December evidence records a stop and does not establish this delay.

### Earlier R162 scenarios

I also ran 15 scratch replays (132 checks) from the descriptions in R162 against the final source. All passed. These are separate from the 13 round 3 comparisons in the archive.

The first set exercised an actual queued managed execution with `pending.Count=1`, `exitQty=0` and `minimumClosed=1`, a debit during protection inspection, a reported one-of-three target fill, explicit temporary execution identity, a shared temporary ID, a pre-migration fill, provider reuse and a subsequent clean reservation. Outside provisional recovery a target touch followed by quote retreat still allowed one requested FPX on either side.

The extended recorded-stop replay included the [entry ID transition](evidence_1217/cal_state_read_after_b6_masked.txt#L100) from `8ee119bb0b384cbba62a32b460962834` to `747786120100`, the staggered bracket transitions and lagging direct position rows at entry and exit. It applied one stop, booked once and settled at 50542.70 without FPX.

In the 20 December Sunday simulation, the fixture retained 12 past orders and seven past executions. A reconciled scratch record with baseline 50565.08, cash 50542.70, one micro and the verified settings validated and dispatched one FPX on request. The stopped recovery marker and a mismatched 50000 baseline each independently prevented startup. These outcomes do not change the stopped calibration record.

## Round-2 comparison

`round2.sh` builds from `FastEval50K_v45r1_reviewed.cs` and `FastEval50K.cs`. Both carry the same v45 build label and run the same assertions. Only the clock variants substitute the monotonic timestamp in disposable copies. The clock run includes the direct scenarios. The counts below overlap.

| Receipt under `receipts/` | Passed | Failed | Checks reached |
| --- | ---: | ---: | ---: |
| `r161-44.log`, v44 fee controls | 7 | 0 | 70 |
| `r161-r1.log`, reviewed direct | 32 | 18 | 614 |
| `r161-final.log`, final direct | 50 | 0 | 673 |
| `r161-r1-clock.log`, reviewed clock | 32 | 26 | 656 |
| `r161-final-clock.log`, final clock | 58 | 0 | 760 |

`check161.py` checks the exact negative-control case names and failure messages, source hashes in `r161.sha` and the corresponding evidence lines. All 32 common controls have identical PASS lines. The following cases account for the differences.

| Group | Cases | Reviewed round 1 | Final v45 |
| --- | ---: | --- | --- |
| Staggered bracket IDs | 9 | FPX blocked or retirement refused | Correct dispatch or settlement, including combined cases |
| Isolated PositionAccount drop | 4 | `minimumClosed` continues to block FPX | Release after two consecutive clean timer samples |
| Incomplete entry posting, direct | 5 | Missed v44 hint on expiry, duplicate or disqualification | Hint restored and dispatch vetoed |
| Additional controlled-clock cases | 8 | Premature dispatch or missed hint | Dispatch withheld until completion, hint restored on expiry or disqualification |

### 32 · Staggered stop and target

`Stub.cs` now models Initialized and Submitted. `Round2.cs` lines 63–210 reproduce this order of observations on a long one-micro night reservation. The initial prices are stop 27455.25 and target 27485.25. Both legs reference the current entry and OCO `747786120100_1`.

| 17 Dec CT | Account and callback sequence |
| --- | --- |
| 18:30:01.235 | Both rows retained Initialized with zero fills. Stop `7f996fd2270d44a6b844270021b40351` and target `cb2d4ea820f6411287a5d9a1cc9cb9cc`. |
| 18:30:01.284 | Stop `747786120111` Submitted. The target still has its temporary ID. |
| 18:30:01.289–.291 | Four entry cash callbacks. |
| 18:30:01.295 | Stop Accepted and Working. |
| 18:30:01.358–.359 | Target `747786120114` Submitted, Accepted and Working. |

`stagger timed` and `stagger slot` use synchronized positions. Each submits exactly one sell-market FPX for one micro on the due event, then settles at 50567.20. The slot-end case delivers the 08:30 bar with playback one millisecond before the deadline to isolate that branch. The timer case advances the playback clock to 08:30 CT on 18 December. Both check for an early request and a duplicate. The driver also checks the signal, parent, reason and quantity.

`stagger stop` and `stagger target` settle at 50542.70 and 50603.20 respectively. `blank` allows a missing original OCO to become the proven group. `ahead` checks that an earlier numeric account snapshot alone cannot authorize exit. The two `both-` cases combine the transition with the isolated drop and later agreement. `recorded` includes the order of the actual stop report and restoration described below.

**All 20 adverse identity controls refuse dispatch on both builds.** They cover price, type, parent, quantity, OCO, fill, action, instrument, competing provider row, duplicate temporary row, repeated same row, unexpected local and provider IDs, wrong initial state, another object, second local ID, callback fill, earlier execution, second provider ID and withdrawal. Eight also check that a later target settlement cannot clear the disputed record.

### 33 · Independent PositionAccount samples

`Round2.cs` lines 27–61 and 212–284 give the direct account row a separate object. With stable bracket IDs and a complete entry fee, the test reproduces the following [position readings](evidence_1217/cal_state_read_after_b6_masked.txt#L120).

| CT | Strategy | PositionAccount | Direct row | Ledger |
| --- | ---: | ---: | ---: | ---: |
| 18:30:01.291 | 1 | 1 | 1 | 1 |
| 18:30:03.016 | 1 | 0 | 1 | 1 |
| 18:30:14.297 | 1 | 1 | 1 | 1 |

In the no-close alternative, repeated disagreeing timer calls do not release FPX. A restored read, order callbacks, repeated ordinary audits and the first agreeing timer call also leave the request pending. The second consecutive agreeing timer dispatch releases one FPX. A new drop between samples restarts the count. The driver advances playback in five-second steps and invokes the actual `WatchTick` entry point. These tests count samples without sleeping for the wall-clock interval.

The ten contrary controls introduce a direct-row reduction, strategy reduction, flat position callback, cash hint, stop touch, cancellation transition, stop fill report, account-only target fill, account execution or session-close order. The tests check zero dispatch, a retained marker and `minimumClosed >= 1` with `exitQty == 0` even after four subsequent timer calls.

In the recorded ordering the [stop fill report at 18:30:14.296](evidence_1217/cal_state_read_after_b6_masked.txt#L131) precedes restored agreement. The ordinary replay keeps the close veto, applies the stop execution, books once and commits after cash and flatness agree. No FPX is sent.

### 34 · Provisional multi-debit fee

`Round2.cs` lines 286–371 exercise the reported 0.35 + 0.50 debit (50565.08 → 50564.73 → 50564.23) and the recorded entry sequence without its final 0.39 (ending 50564.53). Both are short of 0.94.

- At 4 ms and exactly 5 ms, an incomplete posting withholds dispatch without prematurely setting the hint. One counter tick later an unchanged cached read restores the v44 hint with no advance in cash sequence. The prior 15-second closing HOLD and recovery marker remain reproducible. An incomplete entry also blocks managed cancellation of a remainder.
- A final debit completing 0.94 at exactly 5 ms permits one FPX. A late component, unchanged duplicate after expiry, 0.001 reversal, invalid cash, applied close or changed fee setting cannot preserve provisional suppression. The direct expiry tests use a 20 ms gap.
- A split debit complete for one micro becomes incomplete if two more fill. Only 2.82 within the original window releases the three-micro request. A single debit with an exact duplicate retains the prior dispatch behavior.

## Round-1 cash replay and controls

The [masked log](evidence_1217/cal_state_read_after_b6_masked.txt#L109) and [reconciliation](evidence_1217/cal_reconcile_CAL_masked.txt) supply the nine balances below. Times use the embedded UTC timestamps converted to Chicago time. These differ from the log's local callback times. The execution prices and times are the recorded stop path.

| 17 Dec CT | Observation | Cash |
| --- | --- | --- |
| Before entry | Verified round turn 1.88, entry fee 0.94, modeled cost 2 | 50565.08 |
| 18:30:00.236 | Buy one at 27465.25 | 50565.08 |
| 18:30:01.2364576 | CashValue #1–4 | 50564.73 → 50564.54 → 50564.53 → 50564.14 |
| 18:30:13.385 | Stop fill at 27455.00 | 50564.14 |
| 18:30:14.3717329 | CashValue #5–8 | 50563.79 → 50563.60 → 50563.59 → 50563.20 |
| 18:30:14.3862444 | CashValue #9 | **50542.70** |

The stable-identity, synchronized-position controls verify the hint history, both prices, execution sequence 4, one booking, nine cash events, the marker through #8 and both cleared pending fields after successful replacement.

| Ordinary exit | v44 | Final v45 | Final cash | Modeled P&L |
| --- | --- | --- | ---: | ---: |
| Recorded stop | Hint at #2, commitment refused | Committed | 50542.70 | −22.50 |
| Target at 27485.25 | Commitment refused | Committed | 50603.20 | +38.00 |
| Timer or slot end, fill 27467.25 | FPX blocked | One FPX each, committed | 50567.20 | +2.00 |

All 49 original groups pass with their version-specific expectations (393 checks on v44 and 414 on v45). The clock build passes 51 groups and 426 checks, including the 5 ms boundary and one tick beyond. See `receipts/burst-{44,45,clock}.log`.

| Cases | Coverage |
| ---: | --- |
| 6 | Four ordinary exits and two scheduled drill controls |
| 12 | Entry vetoes covering excess, credit, restoration, separated burst, quantity, timing, settings, commission and invalid cash |
| 16 | Off-path settlement, missing or incomplete entry, reversed or separated amounts, invalid final path and cache |
| 10 | Single or combined posting, asymmetric and zero entry fees, several micros, funded v10, half-cent boundaries, duplicate and tiny tail |
| 2 | One-of-three partial target with a single combined net posting releases two micros. Gross alone stays blocked. |
| 2 | Event alone or cache alone retains the recovery marker through timeout |
| 1 | A subsequent reservation has its own window |

**Residual limits from R161 §6 remain.** The partial-target success does not cover four separate partial exit-fee components followed by gross. That pattern can still block residual FPX. The original raw half-cent dispatch comparison and exact cache duplicate handling are unchanged. The fixture results do not establish an upper bound on provider delays.

## Calibration evidence for v45

The 17 December drill supports `VerifiedRoundTurn=1.88`, `CashOnlyEntryPerMicro=0.94` and `CostPerMicro=2` in this DEMO model. Execution commissions and fee fields were zero. Each side posted 0.35 + 0.19 + 0.01 + 0.39 through cash. Gross −20.50 and fees −1.88 give a confirmed change of −22.38, from 50565.08 to 50542.70. Modeled and daily changes were −22.50.

The [original format 9 record](evidence_1217/cal_reconcile_CAL_masked.txt) remains in stopped recovery with the pre-trade values, `recoveryRequired=1` and the pending signal. The retained [timestamped events](evidence_1217/cal_state_read_after_b6_masked.txt#L116) establish the entry allocation and posting sequence beyond the arithmetic in the CAL receipt. The unverified drill reproduces its commission HOLD and cleanup timeout. The verified drill retains its original hint and can settle the bracket. All 195 Wednesday calibration cases pass on v43, v44 and final v45. See [the calibration audit](CHANGES.md#calibration-evidence-for-v45).

## Inherited regressions

| Suite | Groups | Checks | Result |
| --- | ---: | ---: | --- |
| Inherited startup | 72 | 566 | v44 match after build label |
| C4 | 80 | 854 | v44 match, 42 expected v43 differences |
| Direct callbacks | 10,741 | 93,277 | Exact v44 log, 360 permutations |
| Instrumented callbacks | 10,779 | 93,444 | Exact v44 log, 360 permutations |
| Round43 | 520 | 2,872 | Includes 12 immediate C2 split cases |
| Multi42 | 520 | 2,356 | Exact v44 log |
| Boundary42 | 136 | 584 | Exact v44 log |
| Wednesday calibration | 195 | 2,921 | v43 and v44 match |
| R122, R124, R126, R128, R130, R131, R133, R135, R137 | 7,277 | 60,712 | Per direct and instrumented build |
| Supplements R102–R111 | 159 | 1,554 | Includes both build messages |
| Historical delivery | 4 | 16 | Per build, existing duplicate behavior |
| Funded and intermediate cash controls | 22 | 160 | Existing limitations reproduced |

Round43 retains the round-1 expectation for 12 immediate C2 cases that complete 2.82 after a three-micro fill. They allow one FPX on v45. Replaying the original assertions with a 20 ms gap restores the veto and passes all 520 groups. The audit includes 168 v43 and 165 v44 manifest entries, nine seeded exports, the v42 comparison, the original pre-correction receipts, the A4 messages and 29 strategy properties. The source audit checks all 23 R143 blocks with the R144 correction against the pinned round 2 file. It checks the exact decision 35 extension of the abbreviated sampler in final v45 and keeps the other 22 blocks unchanged.

## Historical replay

Each evaluation run processed 2,670,437 primary bars over 1,965 dates with 2,368 modeled accounts, 958 passes and ten session-end cancellations. Each output matches fresh v44, archived v44 and archived v43 byte for byte. The common SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`.

| Configuration | Trades | Changed fields |
| --- | ---: | ---: |
| Baseline | 3,853 | 0 / 53,942 |
| Documented extreme | 3,853 | 0 / 53,942 |
| Archived queue | 3,853 | 0 / 53,942 |
| Maximum cash-only | 3,853 | 0 / 53,942 |
| Installation queue | 3,853 | 0 / 53,942 |

All six v10 trade and payout files match v44. The diagnostic comparison matches all 37,956 common trade fields and 180 payout fields in the v10 references. The harness also replays presets 0, 1 and 5 and compares the two 15 December evaluation exports after line-ending normalization.

| Funded v10 | Trades | Simulated payouts | Result |
| --- | ---: | ---: | --- |
| Strict through 2020-09-09 | 431 | 0 | Complete |
| Strict full range | 432 | 0 | Same missing 2020-09-10 session end, final settlement withheld |
| Diagnostic full range | 3,163 | 45 | Complete with four existing exceptions |

The remaining missing session ends are 2020-09-11, 2020-10-23 and 2025-08-29.

## Reproduction

All 195 files listed in the ZIP manifest passed SHA-256 verification. The archive SHA-256 is `5d26effff3b773535a2a6836bea6b21b41d1448ad26cb5f187a25960f0763024`.

Extract [v45_harness.zip](v45_harness.zip) one directory below the strategy. The archive README lists the local inputs for a full rebuild. The local SDK, minute archive and reference exports were available for this run. Scratch records were written to disk. Compilation uses the local .NET SDK and C# 7.3 with warnings as errors. No restore or network access is required.

```bash
unzip -q v45_harness.zip -d audit45
cd audit45/offline-v45
sha256sum -c --quiet SHA256SUMS
python3 -B check45.py
export HOME=/tmp/h DOTNET_CLI_HOME=/tmp/h DOTNET_ROOT=/home/<user>/.dotnet-sdk
export PYTHONUSERBASE=/home/<user>/.local DOTNET_PROCESSOR_COUNT=3
mkdir -p "$HOME"
bash verify.sh
```

Use `bash round3.sh` for the focused R162 comparison, `bash round2.sh` for R161 or `bash burst45.sh` for the round-1 fee controls. A rebuild writes fresh receipts and scratch directories. Verify the archived manifest before rebuilding.
