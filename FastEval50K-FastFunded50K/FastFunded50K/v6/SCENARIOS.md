# FastFunded50K v6 offline scenarios

[Source audit](CHANGES.md) · [Test results](TEST_RESULTS.txt) · [Harness and receipts](ff6_harness.zip) · [Calibration](R149_cal_evidence.md) · [v45 group descriptions](v45ref/SCENARIOS.md)

## What changed in the measured stop replay

The 17 December calibration was a scheduled DEMO drill. The ordinary histories below replay its evidence with verified settings. Stops, targets, timer requests and position alternatives use simulated callbacks. FPX denotes an exit requested by the strategy. The marker is the funded record's recoveryRequired flag.

| Event | Price or ordered cash balances |
|---|---|
| Opening balance and long entry | 50565.08 at start, one micro filled at 27465.25 |
| Entry cash #1–4 | 50564.73 → 50564.54 → 50564.53 → 50564.14 |
| Stop report and execution | Stop set at 27455.25, fill at 27455.00 |
| Exit cash #5–8 | 50563.79 → 50563.60 → 50563.59 → 50563.20 |
| Gross cash #9 | 50542.70 |

Each side debits 0.35, 0.19, 0.01 and 0.39, totaling 0.94. The two executions report zero commission. The measured gross of −20.50 less 1.88 gives −22.38 confirmed. The model uses cost 2 and records −22.50. Each test uses a scratch record, leaves the marker through cash #8 and requires cleanup before replacement. The original calibration record is untouched.

| Ordinary case | v5 | v6 | Final cash | Model change |
|---|---|---|---:|---:|
| Stop | Entry hints 0111, marker retained | Hints 0000, booked once, no FPX, marker cleared | 50542.70 | −22.50 |
| Target at 27485.25 | Cannot retire | One target close, no FPX | 50603.20 | +38.00 |
| Deadline, fill at 27467.25 | FPX blocked | One owned FPX | 50567.20 | +2.00 |
| Slot-end bar, same fill | FPX blocked | One owned FPX | 50567.20 | +2.00 |

## Controls and comparisons

The same C# assertions run against approved v5 and candidate v6. Direct runs use unedited strategy files. For exact timing, a disposable copy of v6 substitutes only the single monotonic timestamp read. V5 has no fee-burst timestamp and receives the same callback sequence. No build-specific pass criteria appear in the funded driver. The Python checker matches the named groups to the verified v45 archive, requires every funded group to fail on v5 for its specified assertion and requires all groups to pass on v6. An unexpected exception, missing case or changed target trace fails verification.

| Per slot | v45 names | Funded groups | v5 failed | v6 passed | v6 checks |
|---|---:|---:|---:|---:|---:|
| Round 1 direct | 49 | 49 | 49 | 49 | 607 |
| Round 2 direct | 50 | 52 | 52 | 52 | 1,315 |
| Round 3 direct | 13 | 13 | 13 | 13 | 166 |
| Additional review reconstructions, direct | — | 15 | 15 | 15 | 229 |
| Round 1 controlled clock | 51 | 51 | 51 | 51 | 625 |
| Round 2 controlled clock | 58 | 60 | 60 | 60 | 1,408 |
| Round 3 controlled clock | 13 | 13 | 13 | 13 | 166 |

The clock runs include the direct cases from the three rounds. Type 2 uses 09:00 and the 11:15 deadline, type 3 uses 12:00 and 14:30 on 18 December CT. The clock runs also exercise the original 17 December 18:30 to 18 December 08:30 callback timeline through a synthetic type 1 reservation. This fixture bypasses signal selection. Preset 11 never enables a night signal.

**How to interpret a negative control.** Some v45 assertions preserve older refusals. A rejection alone can pass on v5. For these groups the harness checks the adverse history and an allowed counterpart on a fresh reservation. Examples include an invalid entry followed by a valid burst, a wrong partial amount paired with exact net, a reversed ID paired with one-way migration and a changed setting paired with unchanged authority. The group must satisfy both outcomes. The per-build receipts identify the actual failing assertion. Several groups can expose the same v5 defect. The R162 mutation below tests each final correction without the earlier v5 failures obscuring it.

## Round 1 • cash path

`Burst45.cs` isolates cash using stable bracket IDs and aligned position views. It checks all nine observations, execution sequence, one booking, no early replacement and the saved format, dates, mode, preset, balances, cleared marker and empty pending fields.

| Groups | Coverage |
|---:|---|
| 6 | Four exits above and two schedule cases. FastFunded rejects both unknown-fee and verified schedules before activation. Each refusal is paired with the permitted ordinary stop. The untouched v45 driver separately runs its two real drill branches in the original 49 groups and matches the archived receipt. |
| 12 | Excess, half-cent overrun, credits, restoration, late component, reserved versus filled quantity, debit before fill, unknown or disabled settings, reported fee and invalid cash |
| 16 | Short, missing, early, delayed, reversed or restored fee paths, over/underpayment, gross out of order, intermediate cash, cache disagreement and movement after gross |
| 10 | One posting, combined net, asymmetric fee, zero entry fee, three micros, fixed funded preset, half-cent boundaries on both sides, duplicate and tiny tail |
| 2 | One of three closes. One combined exact partial net permits an FPX for two. Gross alone blocks it. |
| 2 | Final event without matching cache or cache without event. Both retain recovery through the 60-second timeout. |
| 1 | New reservation gets a new posting window. |
| 2 clock-only | Completion at exactly 5 ms and one counter tick beyond it, with an intervening read that cannot extend the interval |

## Round 2 • R161 and decisions 32–34

`Round2.cs` runs the staggered, adverse-ID, position and contrary-evidence histories first with one debit and then with the four components. Two additional groups use one debit alone. V5 independently fails clean provider binding and clean two-timer recovery even with this simplification.

- **32, nine staggered histories.** At +1.235 s both unfilled legs are Initialized. The stop obtains its provider ID at +1.284, cash posts at +1.289–1.291 and the stop progresses at +1.295. The target obtains its ID at +1.358–1.359. Exercise timer, bar, stop, target, blank initial OCO, recorded stop with a drop, both combined deadline alternatives, and an account snapshot ahead of callback. Only an eligible managed callback can complete the binding.
- **32, twenty adverse histories.** Change price, order type, parent, quantity, OCO, fill, action or instrument. Add competing, duplicate or repeated rows, malformed IDs, wrong state, another object, extra temporary ID, callback fill, execution, second provider ID or withdrawal. All veto dispatch. Eight also require that later cash and a target execution cannot retire the dispute.
- **33, four recoveries and ten contrary histories.** At +3.016 s only PositionAccount reads flat while strategy, direct row and ledger each read one. Agreement at +14.297 s is insufficient. Repeated audits and callbacks earn no sample. Two uninterrupted five-second watchdog samples release one FPX, including timer and slot exits. Test interruption and independent row, strategy, callback, cash, stop touch, cancellation, fill report, account fill, account execution and session-close evidence. The recorded stop report arrives at +14.296 s, before restored agreement.
- **34, seven direct and eight additional clock histories.** Use 0.35 + 0.50 or omit the last 0.39. Neither prefix authorizes exit or cancellation. At 4 ms and 5 ms suppression is provisional. A completion at 5 ms succeeds. After expiry even an unchanged cache restores the hint. Check duplicates, lateness, tiny reversal, invalid input, a close, setting changes and the old timeout. A single debit with an exact repeat keeps its prior treatment. If filled quantity grows from one to three, only 2.82 in the original window completes that posting.

## Round 3 • R162 and decision 35

`Round3.cs` isolates the following guards. `without_r162.py` disables just those corrections in a scratch v6. That mutation fails all 13 groups with the same reasons and delayed-target traces as the archived FastEval round-2 clock receipt. This comparison uses a funded mutation because the supplied archive contains the earlier receipts without the reviewed round-2 strategy source.

| Review item | Groups | Required outcome |
|---|---:|---|
| 1 | 2 | Temporary → provider → temporary before managed provider callback prevents dispatch and retirement. Preserve the clean one-way case. |
| 2 | 1 | A nested position disagreement resets the entire pass. Two fresh clean timers are needed. |
| 3 | 1 | A thrown quote read resets the count, retains the provisional reduction and keeps the existing watchdog HOLD. |
| 4 | 1 | Removing the terminal entry row preserves the veto and triggers the existing 15-second HOLD at a simulated age of 16 seconds. |
| 5 | 4 | Change verified fee to 1.90 or debit to −1 at the second debit. Both complete and incomplete paths set the hint immediately. Restoring the setting cannot undo it. |
| 35 | 4 | Long bid or short ask at the target in full inspection, or one tick through it in abbreviated inspection. Both permanently corroborate the pending reduction. |

For decision 35 the drop occurs at +3.016 s, the first agreement at +5.001 s and the target quote at +10.001 s. After retreat, two watchdog calls precede delivery of that fill at +20.001 s. The ten-second delay is injected. The quote is evidence against a competing FPX and cannot itself apply a fill.

| Trace across all four variants | Reduction promoted | FPX before callback | Target quantity applied | FPX pending |
|---|---|---:|---:|---|
| Mutation and archived round 2 | No | 1 | 1 | Yes |
| v6 | Yes | 0 | 1 | No |

V5 already records a permanent reduction and fails the earlier provisional-window assertion. V6 applies the target once, cancels the sibling and settles at 50603.20 with model change +38.00.

## Additional review reconstructions

The [v45 notes](v45ref/SCENARIOS.md#earlier-r162-scenarios) describe 15 scratch checks outside the archive. `Supplement.cs` reconstructs them from those descriptions and [R162](v45ref/R162_v45r2.md). These use the funded driver and have their own counts.

- Three close-evidence cases exercise a queued managed execution with pending count one, zero applied and minimum closed one, a debit inside protection inspection and a reported one-of-three target fill.
- Six identity cases cover an explicit temporary execution ID, shared temporary ID, pre-migration fill, current and retired provider ID reuse and a clean subsequent reservation.
- Two ordinary target touches outside provisional recovery still allow a later requested exit after retreat, long and short.
- One extended stop includes the entry ID change, both staggered brackets, the provisional drop, lagging direct rows at entry and exit, and all nine cash movements.
- Three Sunday startup simulations retain 12 prior orders and seven executions. A reconciled scratch record with baseline 50565.08 and cash 50542.70 permits a new one-micro daytime reservation and exit. A recovery marker or a 50000 baseline separately blocks startup. The new pair uses its own OCO.

## Earlier funded expectations

The archived Round43 C2 case sends 0.94 and then reaches 2.82 for three fills with no delay. Four assertions require a veto, once for each slot and direction. That conflicts with decision 26 when the two debits arrive inside five milliseconds. `original.sh` runs the exact archived assertions and verifies that only these four change. `split.py` preserves the original veto assertion with a 20 ms gap and imports the v45 immediate expectation of one correctly sized FPX. The harness runs both versions and compares all other results. The historical model and all 344 CSVs match v5.

## Evidence limits

- The I180d/I181 log checks and strategy agree on the tested ordered amounts, inclusive boundary, staggered transition, late component and reversal. The checker uses recorded 100 ns UTC ticks and retained log/database evidence. The strategy uses monotonic arrival time and object identity. The checker cannot prove reference equality. It can handle retained Submitted evidence and reject ambiguity or reused IDs from longer history. No general equivalence of these evidence sources is assumed.
- [R161 §6](v45ref/R161_v45.md) and [R162 §9](v45ref/R162_v45r2.md) still apply. Split partial exit fees followed by gross can block the residual FPX. Sub-cent movement, raw half-cent comparisons, exact cache duplicates and ordering, early OCO assignment, protection shortages and temporary ID reuse across reservations remain outside this port.
- These are offline C# callbacks, stored scratch records and local kit fixtures. The replay assumes the same mutable bracket object and selected callback ordering. It cannot prove provider latency, continuous protection, a loaded NinjaTrader module or installed DEMO readiness.
