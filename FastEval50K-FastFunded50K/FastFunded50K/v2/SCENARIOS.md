# FastFunded50K v2 offline scenarios

[Source changes and scope](CHANGES.md) · [Historical replay](ANALYZER.md) · [Harness](harness_ff2.zip) · [Recovery](RECOVERY.md)

The driver calls the delivered C# strategy against simulated services. Expected refusals count as successful assertions only if the final status, failure flag and payment evidence agree. **R135's 14 additional disputed payments are recorded as known gaps.** Each scenario has a fresh instance. See `receipts/cases11.log`, `receipts/cases10.log`, `receipts/startup.log`, `receipts/cases/` and `receipts/review/` in the archive.

## Historical fixture

`R124.cs` submits one-micro open trades through `TryEnter`. With a 200-point yardstick the 232-tick stop and 464-tick target produce $230 net per target at $2 per point and $2 cost. Nineteen completed synthetic days reach $4,370, floor +$100, best day $230, no payments. Another $230 on December 8, 2026 reaches $4,600. Subtracting the $2,100 buffer and $2,000 reserve makes $500 payable. A successful CSV row reads `2026-12-08,1,500.00,4100.00`. A failure leaves only the payout header.

### R124 §3.3, all v1 cases

The control remains the unchanged v33 preset 10 so the old defect stays observable. Each row ran long and short on both builds. The 40 CSVs matched the v1 harness byte for byte.

| Final event | FastPass50K v33 control | FastFunded50K v2 |
| --- | --- | --- |
| Cancel FPX 100 at zero, new retry object also returns ID 100, then protective target fills | Erroneous COMPLETE, $500 | `Reused funded FPX`, FAILED, $0 |
| Cancel 100, return 101 without acknowledgment, then target fills | FAILED, $0 | FAILED, $0 |
| Distinct retry fills after return | COMPLETE, $500 | COMPLETE, $500 |
| Distinct retry reports Working during submission, fills afterward | COMPLETE, $500 | COMPLETE, $500 |
| Execution arrives before the managed FPX returns | `Unbound funded FPX`, FAILED, $0 | Same conservative MEDIUM refusal |

Even after rejection of reused identity the driver delivers the target, stop cancellation, flat position and both final bars. A distinct silent retry leaves a ledger row unsettled. The synchronous execution never credits the $230. A synchronous Working acknowledgment alone is permitted.

### RFF1b §§5.2–5.6

`RFF1b.cs` exercises 21 histories in each direction. The driver catches expected exceptions, verifies the latch immediately, and where possible supplies subsequent consistent terminal evidence and final bars. It checks exact internal balances before CSV rounding. The entry identity cases submit an additional entry after reaching the payable balance.

| Case in `receipts/review/`, with `long-` or `short-` prefix | Observation and result in both directions |
| --- | --- |
| `split-payout` | Three micros at 20,000 in one fill. Exit two at 39.25 points of gain and one at 39.50. Exactly $236 gross and $230 net. $4,600 before settlement, COMPLETE, $500. |
| `split-cap` | Thirteen at 20,000. Exit twelve at 12.50 points of gain and one at 13.00. Exactly $326 gross and $300 net. A second entry attempt leaves the count unchanged. $4,670 before settlement, COMPLETE, $570. |
| `different-cancel`, `different-fill` | A different ID on the same signal reports Cancelled 0 or executes. `Conflicting funded entry` precedes any change to pending or filled quantity. Subsequent cancellation of the actual return cannot release payment. |
| `sync-conflict`, `sync-match` | A synchronous cancellation on an independent ID conflicts when the return binds. A same-ID copy and matching returned terminal object settle cleanly for $500. |
| `null-entry`, `bad-name`, `bad-instrument`, `bad-action`, `bad-quantity` | `Unconfirmed funded entry` in each case. Later clean cancellation leaves FAILED, $0. |
| `throw-entry` | Failure latches before the original submission exception propagates. No final payout after cancellation. |
| `cancel-average`, `part-zero` | Zero-fill cancellation with a nonzero average or PartFilled 0 fails immediately. A subsequent clean cancellation and protective target cannot reverse it. |
| `cancel-all`, `part-all`, `reject-all` | After a one-micro execution, Cancelled, PartFilled or Rejected 1 of 1 raises `Conflicting funded fill count`. A later Filled report cannot release payment. |
| `return-filled`, `clean-alias` | A Cancelled 0 callback with an independent returned object showing Filled 1 fails the final alias check after the target. A matching same-ID cancellation passes for $500. |
| `throw-fpx` | The driver catches the original throwing exit, then fills the target, cancels the stop and reports flat. Even though the balance reaches $4,600 and range evidence is complete, final settlement fails. |
| `partial-entry` | One of three fills, then Cancelled 1 and a one-micro target. `pen` stays true. `Ambiguous historical partial fill` leaves $4,370, FAILED and $0. §5.6 remains unchanged by design. |

### Historical target evidence

`Limits.cs` uses the same $4,370 starting point. Both directions with a clean target and a matching limit first supplied after execution paid $500. All 20 inherited R133 disputes withheld payment. The ten variants per side cover execution with a cancelled alias, excess or PartFilled-zero alias counts, inconsistent terminal average, alias or callback limit conflicts, a nonfinite limit, a changed order type, execution through a retained limit and a transient average seen during the position callback.

**R135 §3.3 remains open in the delivered source.** The v39 reviewed hash contains the R133 guard. The following seven further conditions in each direction each produced COMPLETE and an erroneous $500 in a separate synthetic history. See the `KNOWN GAP` rows in `cases11.log`. None occurred during the recorded replay.

- A stricter limit first appears after the execution.
- A second alias briefly changes quantity, ID, entry signal or action before terminal evidence. Each is a separate case.
- The target limit or order type changes after the last position update. Each is a separate case.

The optional `experiment.sh` builds a separate offline copy with only the five R135 §3.3 code blocks added. It withheld all 14 additional disputes, preserved the 20 R133 refusals and four clean payments, and matched all six v2 replay CSVs. See `receipts/experiment.log` and `receipts/r135.diff`. This experiment is excluded from the v2 build, queue and reported v2 results.

## Sizing and selection

`Checks.cs` tests both sides at configured locks of $100 and $250, including equality. Each strategy uses the reference defaults for the full replay. Reflection confirms exactly 27 grid properties, two private read-only selectors and the fixed values. The startup tests also reject evaluation-mode and preset-10 records without replacing them.

| Condition | Result |
| --- | --- |
| $2,000 room, 50-tick stop, $1 below lock | 6 micros for v2 and 8 for the v33 control |
| At lock with a $1 loss or $1 above lock with $299 profit | 8 micros for both |
| $300 daily profit | No new entry |
| $127 then $126 room | One micro then none after margin and cost |
| $50,000 room | 40-micro ceiling |
| Night | Disabled |
| Open with 200-tick native target | 50-tick stop, 100-tick target |
| Midday | 80-tick stop, 160-tick long target, native-capped 130-tick short target |

## Export protection and simulated startup

`Checks.cs` exercises a flat simulated `DEMO-1` instance at a fixed playback time. Both default exports land in `FastFunded50K`. Six sentinel files per evaluation folder, including each switch, remain untouched. The funded instance writes its own `DEMO_1` record, log, heartbeat, lock, gate and switch. Its 17-line format-9 record identifies `mode=funded`, `FundedVersion=11` and the exact account. The module message matches the executing class in DataLoaded and immediately before startup in the account log.

With an empty DrillOnly schedule the Connecting / Connecting event defers while bound services read Connected. The first timer callback clears it. Creating the funded switch while holding the gate latches manual HOLD, records `manualHold=True` in the heartbeat and leaves zero order actions. A scheduled drill fails the inherited `Funded=false` condition.

`Startup.cs` exercises 66 explicit export paths or file states for §4.2. It checks nine suffixes including no extension on both absent and existing files under all three roots, then five CSV path forms under each evaluation root. All 64 invalid attempts fail before either writer opens. Nested paths, parent traversal, case variants, existing sibling exports and absolute paths are covered. Mixed-case `.CsV` exports succeed in the funded folder and a similarly prefixed sibling named `FastEval50K-copy`. These tests cover ordinary filesystem names.

The same suite runs 15 independent startup simulations. Timers are disposed and the first tick is invoked explicitly for valid starts. Positive entry controls use the stub only.

| Fixture | Result |
| --- | --- |
| No record, cash $50,300 or $48,350 with floor override $48,000 | Both hold before initial save, including the $350-room case |
| No record, unexplained $300 alone, override alone, or zero configured baseline | Each holds without initializing a record or issuing an order action |
| Clean $50,000 baseline, no override | Reconciles, ordinary type 2 submission reaches the stub |
| Saved same-day $300 | Keeps daily $300 and blocks entry |
| Prior-day $300 | Resets daily to zero, ratchets floor to −$1,700 and admits the type 3 control |
| Prior-day $350 or $400 room | STUCK at $350, entry allowed at $400 |
| Saved evaluation mode or preset 10 | Rejects the record and preserves its bytes |
| Order or price status getter throws after the first tick | Each latches loss even after a subsequent good read |
| Cash-only calibration requested | HOLD with zero order actions |

These targeted callbacks and the source audit cover the funded delta. The full evaluation calibration suites were not rerun on the funded class. Installed event ordering, real Windows sharing semantics and general multiple-fill behavior remain unverified.
