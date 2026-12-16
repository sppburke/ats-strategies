# FastEval50K v42 changes

The scope is ordinary live reservations, including both directions of types 2 and 3. The shared non-drill path also serves type 1. A one-micro ordinary reservation stays on this path. Type 4 retains the existing schedule, identity checks, cash-only option, one-micro assumptions and deadline. No change to the startup connection exemption, live fee defaults, public settings, class, namespace, Name, state directory, format 9 or historical trading algorithms.

[Strategy](FastEval50K.cs) · [Original](FastEval50K_v41_original.cs) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v42_harness.zip)

The v42 source SHA-256 is `4d1c88b934f1b7d34d7215477be5d92ca807aba67ca57572bf15b6d87ccb8fb3`. Roslyn compiled the strategy by itself against the supplied offline services as C# 7.3 with warnings as errors. The installed-assembly receipt in this directory belongs to v41. No installation or DEMO action was performed.

## A. [RFF2 §4](reviews_funded/RFF2_review_ff2.md#4-ordinary-funded-live-protection-review)

Line numbers refer to v42. The §4.1 rows use the R124 numbering in the funded review.

| Item | Code | Change and ordinary invariant |
| --- | --- | --- |
| 4.1 / 2.1 Connection | `OnConnectionStatusUpdateCore` 6696, `AuditReconnect` 6770 | Preserve the first-timer and empty-schedule-only policy. Publish in-flight worker activity before sampling. An actual loss remains latched even after apparently complete replay. No new startup deferral. |
| 4.1 / 2.2 FPX | `DispatchSafe` 689, `TrySubmitExit` 6292 | Recheck current fills, exposure, services, cash, session window and executable-side quote under the gate. A possible close prevents another request. The ceiling of two, the 30-second interval and the notice are unchanged. |
| 4.1 / 2.3 Cancellation | `RequestEntryCancellation` 3928 | Honor the closing inspection result. Require matching reported, managed and credited quantities, a proven working remainder and fresh dispatch authority. A partial report ahead of the ledger must wait. |
| 4.1 / 2.4 Entry | `CheckReference`, `OrdinaryViews` 555, `BindEntry` 3716 | Keep the managed return and every earlier bound handle. Identity and terms are checked repeatedly. A disputed handle cannot prove its own repair. |
| 4.1 / 2.5 FPX references | `Remember` 3818, `OrdinaryCapture` 498, `TrySubmitExit` | Freeze the return before further samples and keep a separate return-only alias after synchronous callbacks. A non-Market return, wrong quantity or wrong identity cannot release a retry. |
| 4.1 / 2.6 Protection | `AcceptTerms` 394, `PairsAgree` 580, `SiblingsResolved` 5429 | Require proven IDs, correctly typed legs, exact levels and one unique sibling in each targeted OCO group. Reconcile both terminal legs and their quantities. Track reductions against actual market closes. |
| 4.1 / 2.7 A Exposure | `PositionEvidence` 616, `OnPositionUpdateCore` 3287, `ReadExposure` 5328 | Check callback arguments, the supplied position, strategy, account view and direct row. Remember reductions until sufficient close executions arrive. Wrong side, foreign or excess exposure removes authority. |
| 4.1 / 2.7 B–C History | `PriorAllowed` 2565, `SnapshotHistory`, `CheckDrillExecutions` 1349 | Snapshot both inventories before the marker. Retain initial and retired rows, originals and visibility. Account snapshots can veto a match but cannot grant an ID. |
| 4.1 / 2.8 A–B Fees | `TrackFill` 334, `OrdinaryExecutions` 358, `CheckCommissions` 4961 | Compare first, retained and replacement charges. Missing or changing charges leave accounting unresolved without deleting valid fills. |
| 4.1 / 2.8 C Entry | `SubmitLiveCore` 2684, `WorkerClear` 259 | Revisit history, fees, cash, bar age, clock, flatness and connectivity before Enter. A changed sequence or unavailable final lock blocks submission. |
| 4.1 / 2.8 D Commitment | `FinalEvidence` 713, `InstallState` 4622, `CommitReady` 5000 | After flush, recheck the evidence under the existing operator gate. The worker locks surround the sequence comparison and replacement. No NT queries inside the replacement locks. |
| 4.2 Collection and callback conflicts | `TrackFill`, `ProvenView` 436, `OnExecutionUpdateCore` 3377, `InspectClosing` 5831 | Check ID, object values, tick, proven order aliases, fees and order terms. Match each reported cumulative average to the weighted prefix for its order. A visible uncredited fill vetoes cancellation, liquidation and retirement. |
| 4.3 False empty retirement | `CountsValid`, `OnOrderUpdateCore` 3004, `ConfirmTrade` 5028 | Refuse impossible counts, a nonzero average at zero fills, cumulative regression and contradictory terminal evidence. Retain the retired signal even for a clean zero. Late fills veto re-entry. |
| 4.4 Protective evidence and quote | `PairsAgree`, `ProtectionSafe` 6173, `DispatchSafe` | Allocate each pair together against entry prices. Check each target execution against its own limit, allowing improvement. Refresh the quote after clock reads. A touched active stop stays latched. |
| 4.5 Cash | `CashUpdateCore` 4807, `OrdinaryCashSafe` 670, `CashPathAgrees`, `FinalEvidence` | Check idle cache against events and saved profit. Retain invalid observations, split-debit hints and intermediate balances. Recheck cash after fee readers and prior to replacement. Zero fill explains no movement. |
| 4.6 Throwing getter | `OnExecutionUpdateCore`, `CommissionChanged` 4953 | Catch a fee read failure locally and keep NaN. A valid multi-micro execution updates the ledger once. No automatic fee reconciliation. |
| 4.7 Used account | `StartLive` 4347, `BeginDay` 5139, `ReconcileCore` 5160 | Visible prior use disqualifies an ordinary first save even at the baseline. A conflicting first balance cannot be explained by a floor override. Evaluate the funded STUCK threshold on the first day. Empty provider history cannot prove a fresh account. |

## B. RFF2 §5 and C. Later qualification

| Item | Code and invariant |
| --- | --- |
| 5.1 Callback evidence | `KeepView`, `executionOrder`, `OrdinaryExecutions`, `RetireViews` 730. Duplicate time, immutable object and callback IDs, quantities, ticks, historical aliases and retained originals survive callback reordering and retirement. A duplicate cannot book twice. |
| 5.2 Protective verification | `CheckReference`, `ObservationResolved`, `PairsAgree`. A repaired disputed active leg needs a separate agreeing account object. An unresolved contradiction keeps the veto. Stops and targets are paired by identity and OCO before quantity allocation. |
| 5.3 Dispatch | `DispatchSafe`, `WorkerClear`, `RequestEntryCancellation`, `TrySubmitExit`. Repeated nonblocking samples address getter interleavings. Check event publication and the sampled sequence at the end. Respect manual, loss, platform and session handoff latches. |
| 5.4 Accounting | `IdleHistory` 1006, `CashPathAgrees`, `InstallState`, `ConfirmTrade`. A saved baseline, named reservation, consistent terminal inventory, dated economics, fees and final event/cache evidence must agree. A disputed fee alone can leave an independently established position under supervision. |
| 5.5 / R135 and R137 2.1 | `ReconcileCore`, `InstallState`. Revisit inventory, exposure and services after cash reads and after temporary-file flush at startup and date changes. A failed check preserves the earlier disk record. |
| 5.5 / 2.2 | `SeedTotals` 811, `IdleHistory`, `LinkAgrees`. Verify cumulative counts, weighted basis, learned Market groups in either enumeration order and aggregate deficits. Ordinary initial fills need attachments. |
| 5.5 / 2.3 | `HistoryMatch`, `PriorLink`, `RetiredLink`. An independently unavailable average can coexist with a proven weighted value. Reject contradictory enrichment or a missing established link. |
| 5.5 / 2.4 | `SameExecutionOrder`, `OnPositionUpdateCore`. Preserve the null/empty convention for optional fields. Explicit identities remain necessary. Inspect idle inventories during a flat callback, including newly visible retired rows. |
| 5.5 / 2.5 | `OrdinaryCapture`, `RetiredIntact` 957, `CheckDrillExecutions`. Remember pre-callback visibility and historical rows. Recheck superseded originals. A discrepancy confined to old superseded evidence can preserve current supervision while withholding entry and retirement. |
| 5.5 / 2.6 | `RetireViews`, `RetiredAlias`, `OnExecutionUpdateCore`. Retain each order’s own weighted basis, proven aliases and each execution’s original callback time. A changed duplicate or late amendment cannot authorize a new trade. |
| R135/R137 2.7, R140 later batch | `PositionEvidence`, `OrdinaryCashSafe`, `OrdinaryCapture`, `ProtectionSafe`. Keep the stop latch and possible-close indications. Split debits can withhold an exit. An unallocated partial market close across distinct surviving prices cannot authorize a retry. |
| R135/R137 2.8 | `reviews42.sh`, `evening.sh`, `callbacks42.sh`. Compare both drill builds to v41 and replay the calibration with the December 16 history. The original ordinary contradictions and corrected inputs are separate runs. |
| R135/R137 2.9, R140 later batch | `EnterLedger`, `WorkersAvailable`, `ApplyExecutions` 3885, `AuditReconnect`. Synchronous same-thread callbacks may update the reservation. An overlapping dispatcher or busy required collection can leave a permanent evidence gap. No competing action or automatic retirement after that gap. An excess close cannot be netted away. |
| D / 5.6 | `Multi42.cs`, `Boundary42.cs`. 656 new ordinary groups with 2,940 checks. [Scenario matrix](SCENARIOS.md) includes controls, adverse outcomes, test scope and limitations. |
| Exclusions | RFF2 5.7 remains open for calibration. `VerifiedRoundTurn` stays −1. No funded transformation. R140’s historical duplicate-delivery, synchronous funded binding and historical target observations remain separate from ordinary live logic. |

## Literal audit

Roslyn parsed both files as C# 7.3. There were 763 string tokens in v41 and 791 in v42. The complete token diff is in `receipts/literals.log`. Quotation marks in this table delimit the exact source literals, including trailing spaces.

| Operation | Exact text | Occurrences and v42 lines |
| --- | --- | --- |
| Replace | `"FastEval50K v41, module "` → `"FastEval50K v42, module "` | 2 at 1810 and 4396. The GUID and existing `", Calculate="` suffix follow. |
| Add | `"incomplete account evidence"` | 8 at 228, 4679, 4684, 4688, 4710, 4714, 4718, 6469 |
| Add | `"inconsistent trade evidence"` | 3 at 275, 5968, 6119 |
| Add | `"prior activity requires reconciliation"` | 1 at 5191 |
| Reuse | `"unexplained account history"` | 1 at 390 |
| Comparison only | `"Stop loss"` | 3 at 429, 508, 594 |
| Empty key or normalization | `""` | 12 at 360, 398 twice, 422, 424 twice, 448 twice, 3124, 3545 three times |
| Move unchanged | `"unconfirmed entry ID, verify and cancel the remainder manually now "` | v41 line 3255 to v42 line 3924. No additional occurrence. |

No existing diagnostic was rewritten. New reasons use the existing fault, state-write and closing-wait paths. The existing HOLD wrapper still supplies the HOLD prefix. `literals.py` checks the additions against the supplied evening grammar. Bare reasons and wrapped faults produce no event or trade match. The existing active `waiting:` and `exit (` forms still match the trade detector.

## Boundaries

The checks sample independent mutable objects. A provider change after the last sample, a fill omitted from all sources or simultaneous execution of already live requests can escape prevention. The strategy retains the recovery marker when authority is disputed. Because an overlapping callback can be refused without updating the local ledger, operators must reconstruct any such gap independently. The local test results establish no installed assembly, provider, filesystem or real-money qualification.
