# FastFunded50K v2

[Strategy](FastFunded50K.cs) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](harness_ff2.zip) · [Queue](queue_fastfunded50k_v2.json)

**Offline diagnostic replay matched all 3,173 trades and 45 payouts.** Installed compilation, loaded-module verification and the installed Analyzer run remain open. The ordinary funded order path has gaps detailed below. This build has no live qualification.

## Source boundary

The starting point is [FastEval50K v39](base_v39/FastEval50K.cs), SHA-256 `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a`. The v2 SHA-256 is `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4`. Harness `source.py` verifies the reviewed base, applies [the seven preset edits](ref/apply_two_level.py) exactly once each and checks the entire remaining difference against `fork.diff`. V1 supplied the transformation, tests and control outputs. V39 supplied the entire strategy implementation.

**Review boundary.** The supplied v39 matches the hash in [R135 §1](reviews/R135_code_review_v39.md). Its last implemented historical changes are R133 §3.3. R135 §3.3 describes a further correction tested in memory. I kept that proposal separate to preserve the requested source delta. See [the limit tests](SCENARIOS.md#historical-target-evidence) for 14 reproduced failures and a separate experiment. No R135 live proposals or extra RFF1b §5.8 changes were applied.

## Differences from v39

Locations refer to v2. [RFF1b](reviews/RFF1b_review_ff1.md) section numbers identify the specific fixes.

| Location | Change and reason |
| --- | --- |
| [1–27](FastFunded50K.cs#L1) | Replace the evaluation summary with the funded differences. Declare only `NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K` as a strategy. Its namespace is distinct from FastEval. |
| [941](FastFunded50K.cs#L941) | Set `Name` to `FastFunded50K` for independent selection. |
| [997](FastFunded50K.cs#L997) | DataLoaded prints `FastFunded50K v2, module <id>, Calculate=OnBarClose` using the executing funded class and actual Calculate setting. |
| [3376](FastFunded50K.cs#L3376) | The timestamped Note immediately before startup uses the same identity to associate the record with the loaded module. |
| [3259](FastFunded50K.cs#L3259) | Use the funded root for state, locks and recovery. |
| [1029](FastFunded50K.cs#L1029), [5767](FastFunded50K.cs#L5767) | Move default Analyzer exports and the property example to the funded root. |
| [1033–1045](FastFunded50K.cs#L1033) | §4.2 checks an explicit file extension and canonical directory before either replacement writer opens. This protects switch and state names and excludes the evaluation folders. |
| [978](FastFunded50K.cs#L978), [5811](FastFunded50K.cs#L5811) | Remove both defaults and both public grid selectors. The private getters always return `true` and `11`. No setter, backing field or optimization input can select the evaluation engine or a different preset. Keeping the calls avoids changing control flow elsewhere or introducing constant-condition warnings. |
| [856](FastFunded50K.cs#L856) | Edit 1 adds `fRiskFrac2` for the second level. |
| [1005](FastFunded50K.cs#L1005) | Edit 2 admits 11 to the inherited validator. |
| [1006](FastFunded50K.cs#L1006) | Edit 3 updates the unreachable unsupported-preset exception consistently. |
| [1454](FastFunded50K.cs#L1454) | Edit 4 sets risk below lock to 0.075 for preset 11. |
| [1457–1458](FastFunded50K.cs#L1457) | Edit 5 sets locked risk to 0.10. |
| [1481](FastFunded50K.cs#L1481) | Edit 6 compares `floorRel >= FloorLock`, including equality and respecting the configured threshold. |
| Removed preset display | Edit 7 first updates the description. Removing the selector then removes its attributes, as in v1. |
| [3026](FastFunded50K.cs#L3026) | §5.2 computes historical net P&L from signed accumulated exit less entry value times point value, less round-trip costs. The CSV still shows average prices. This preserves exact split-fill boundaries for the supplied tick and cost settings. |
| [1557–1575](FastFunded50K.cs#L1557) | §5.3 catches and rethrows historical entry submission errors after latching failure. Check the returned name, instrument, action and quantity and register its identity even if there is no callback. |
| [1273](FastFunded50K.cs#L1273) | §5.3 rejects an independent second identity for the same entry signal. Matching callbacks inside the managed call can already have created the row. |
| [2124–2131](FastFunded50K.cs#L2124) | §5.4 immediately fails a zero count with a nonzero average or PartFilled, or a full count with PartFilled, Cancelled or Rejected. All existing v39 conflict checks remain. |
| [1586–1605](FastFunded50K.cs#L1586) | §5.5 latches and rethrows a historical FPX submission exception so later protection cannot restore settlement. Keep the pre-call count, return validation, binding and R124 reused-row refusal in order. |
| [4124–4130](FastFunded50K.cs#L4124) | §5.7 holds an uninitialized instance if the absolute cash difference exceeds $0.005, a positive override is set or the configured starting balance is zero. No day reset or first save on that path. Existing records still use the prior reconciliation and rollover rules. |
| [Queue](queue_fastfunded50k_v2.json) | Change only the v1 run ID for a separately identifiable diagnostic job. |

**§5.4 also requires an alias comparison before the settled-date shortcut.** [TrySettleFundedDay](FastFunded50K.cs#L1392) already requires every row to be settled, so reported and executed quantities agree. Each alias must agree on count, terminal state, quantity, action, signal, instrument, name, ID and OCO. A supplied average must agree with the executions. A nonzero average on a zero count fails. This subsumes the proposed extra loop. Keeping it once preserves the stricter v39 rejection of stale nonterminal aliases. [RememberFundedConflicts](FastFunded50K.cs#L1297) also retains earlier disputes.

## Fixed settings and file separation

The 27 other grid properties and defaults remain. `BacktestChain` defaults to false. The fixed mode disables the missing-amount target and the night slot. Open VORB uses 30% of the yardstick and midday VBreak2 uses 20%. Preset 11 inherits the capped 2R target, at least one affordable micro, default maximum 40, $100 margin, $300 daily entry cutoff, no daily loss cutoff, $400 rollover threshold, $2,100 buffer and $2,000 reserve. Reference drawdown is $2,000 and the floor locks at +$100. Sizing uses room above the floor. The cutoff blocks subsequent entries, so a closing trade can take daily profit above it. Adjustable economic inputs still affect results. Payout rows exist only in the historical chain. The realtime path only logs a reminder.

The old root is `Documents\NinjaTrader 8\FastEval50K\` and the new root is `Documents\NinjaTrader 8\FastFunded50K\`, both relative to the configured NinjaTrader user data location (`Globals.UserDataDir` supplies the part through `NinjaTrader 8`). Each relative name below moves unchanged. Replace every non-letter and non-digit in the account name with an underscore for `<stem>`.

| Purpose | Relative path |
| --- | --- |
| Record | `<stem>.txt` |
| Log | `<stem>.log` |
| Heartbeat | `<stem>.txt.heartbeat` |
| Instance lock | `<stem>.lock` |
| Manual switch | `<stem>.manual` |
| Exclusive gate | `<stem>.manual.gate` |
| Temporary replacement | `<stem>.txt.<guid>.tmp` |
| Pending format-8 backup | `<stem>.txt.<guid>.v8` |
| Default trades | `chain_<yyyyMMdd_HHmmss>.csv` |
| Default payouts | `chain_<yyyyMMdd_HHmmss>_payouts.csv` |

V2 shares v1's directory and format-9 records. It never imports evaluation files. Independent locks allow different bots to use the same account identity, so check the instance and run ID. Explicit `TradeLogPath` must end in `.csv` case-insensitively. V2 resolves the full path and rejects descendants of both `FastEval50K` and legacy `FastPass50K` under the user data root, including nested, case-varied and parent-relative paths. Both exports share the same parent. This is a path check. Avoid filesystem aliases such as junctions, symbolic links or hard links and choose a fresh basename because accepted files are replaced. No reciprocal change was made to either evaluation bot.

The original evaluation Description, AccountStartBalance help and ordinary `FastEval50K` Output and chart prefixes remain as in the minimal v1 transformation. Identify the strategy by the namespace, Name, both module messages and funded folder. Follow the actual first-start rule above even if property help suggests automatic initialization.

## RFF1b §7 analysis of inherited live handling

Active funded signals are types **2 and 3**. [DrillSettingsValid](FastFunded50K.cs#L1624) requires `!Funded` for type 4. Setting `MaxMicros=1` cannot enable those branches. An empty `DrillOnly=true` schedule can still observe a flat fixture, run extra idle checks and qualify for narrow startup deferral, while suppressing ordinary entries. A scheduled drill and cash-only calibration are unavailable. The following traces the calls in v2 against [R124 §2](reviews/R124_code_review_v33.md). An unconditional call to a helper can still do nothing for ordinary trades.

| R124 | What ordinary funded trades inherit | Additional checks limited to the drill or observation mode |
| --- | --- | --- |
| 2.1 | [Connected](FastFunded50K.cs#L5516) checks the bound account and connection and both services. After the first timer check a failed observation, including a getter exception, permanently latches loss. First-sample failure and adverse notifications also latch. Reconnection is diagnostic. | Only an empty DrillOnly startup can defer Connecting / Connecting while both bound services still read Connected. An ordinary startup cannot defer it. |
| 2.2 | [TrySubmitExit](FastFunded50K.cs#L5157) checks ownership, outstanding requests, the gate, signed exposure, closing evidence, market quote, coverage, platform window, connectivity and remaining size. It reuses a sampled quote in the common final check. | [DrillCashVeto](FastFunded50K.cs#L3718) immediately returns false for 2/3. Extra fresh quotes, repeated cash, clock, connectivity, exposure and closing inspections, plus the close-hint and invalid-event veto, are type 4. A change between ordinary samples can escape. |
| 2.3 | [RequestEntryCancellation](FastFunded50K.cs#L2904) checks the gate, service, unbound reports, current handle, ID and terminal or cancel state. It can cancel a verified remainder. | [ExecutionsAgree](FastFunded50K.cs#L566) returns true for 2/3. The extra fill, cash, immediate exposure and closing checks and the final pending-evidence veto before CancelOrder are drill-only. |
| 2.4 | [BindEntry](FastFunded50K.cs#L2701) retains current handle and proven IDs. Ordinary callbacks check quantity, action and inconsistent terminal evidence. | Retaining every older handle in `drillEntries`, [BadOlderEntry](FastFunded50K.cs#L4400), freezing transient identity disputes and demanding a fresh independent entry view require type 4. An older handle can change between ordinary observations. |
| 2.5 | [Remember](FastFunded50K.cs#L2806) tracks closing IDs and references. Terminal results, executions, unresolved reports and retry limits constrain the next FPX. | [FreezeCloseFills](FastFunded50K.cs#L4480) returns immediately for 2/3. Return-only aliases, older FPX reinspection, the shared-reference dispute and the independent corroboration test via `BadLeg` are drill-specific. |
| 2.6 | [InspectClosing](FastFunded50K.cs#L4700) checks visible rows, transitions, identities, fills and OCO siblings. [ProtectionSafe](FastFunded50K.cs#L5038) allocates quantities across lots and checks direction, price, coverage and triggered legs. | Type 4 freezes one-micro terms, sets `NeedsIndependentRow` on disputes and rechecks earlier references, exact prices and terminal target execution. Ordinary price matching allows less than half a tick. An independent replacement after every ID, OCO, quantity or price dispute is not guaranteed. |
| 2.7 A | [ReadExposure](FastFunded50K.cs#L4221) compares strategy, PositionAccount and direct account quantities with the ledger. A foreign position observed in the ordinary audit loses ownership. | [CaptureBoundary](FastFunded50K.cs#L4169) and callback capture are inactive for 2/3. Foreign or disappearing exposure visible only during capture need not survive to the next audit. |
| 2.7 B–C | [SnapshotHistory](FastFunded50K.cs#L1768) records pre-entry execution IDs for ordinary attribution. Duplicate execution IDs and current callback evidence still receive common checks. | The full historical order inventory, execution attachments, ID and OCO collision checks, retained originals and detached amendment comparisons are drill-specific. `IdleHistory` and idle cash monitoring require DrillOnly. Ordinary reservations lack those history guarantees. |
| 2.8 A–B | [CheckCommissions](FastFunded50K.cs#L3880) compares seen fees on retained executions and replacement collection rows. Ordinary closing checks still inspect order snapshots. | The prior-execution fee pass and subsequent fee-free `InspectClosing(..., false)` pass are type 4. Ordinary order checks do not acquire the drill's historical execution comparison through the shared wrapper. |
| 2.8 C | [LiveReady](FastFunded50K.cs#L1716) and [SubmitLive](FastFunded50K.cs#L1818) check session, contract, reconciliation, marker, cash and event sequence, flatness, service, manual authority and size before entry. | Extra repeated balance, history, clock and authorization checks, nonblocking final inspections, frozen drill settings and early-fee veto are drill-only. The ordinary cash-sequence lock can wait. |
| 2.8 D | [BookTrade](FastFunded50K.cs#L3824), [ConfirmTrade](FastFunded50K.cs#L3943) and [InstallState](FastFunded50K.cs#L3603) check modeled results, fees, cash events and cache, flatness, terminal quantities, sequence and recovery ownership through gated replacement. Unknown fees require reconciliation on a fill. | History completeness, both protective terminal legs for a targeted drill, duplicate timing checks, the last extra fee, cash, exposure and order passes and detailed retirement inventories depend on type 4. A late change can escape earlier samples. |

The [two-request FPX ceiling](FastFunded50K.cs#L5168), 30-second refusal interval and [exhaustion notice](FastFunded50K.cs#L2342) remain. Ordinary HOLD can allow risk-reducing actions. Manual HOLD forbids new authored actions. Neither cancels prior requests.

**Open qualification.** R124 §2.9 and R135 §§2.7–2.9 still require multiple fills, multiple protective pairs, partial FPX at distinct entry prices, lock contention, concurrent callbacks, incomplete reconnect replay and competing protective, FPX and platform fills. A service change after the last sample, a stop touch, late fee changes or an incorrectly verified zero fee can change outcomes. R135 §§2.1–2.6 also report inventory and rollover gaps, historical totals and attachments, absent identifiers, late collection visibility and retired execution, average and timestamp evidence. The v39 drill regressions do not establish coverage for ordinary quantities up to 40. No live order algorithm was changed to close these gaps.

## Conservative failures left unchanged

- **RFF1b §5.6.** A partly filled entry cancelled with positive cumulative fills can leave `pen` set. Closing the actual position then raises `Ambiguous historical partial fill` and withholds settlement. No partial-cancellation release was added.
- **Inherited funded MEDIUM, R124 §3.3 and R135 §3.4.** An FPX execution inside the managed exit before binding raises `Unbound funded FPX`. No provisional binding was added. On the installed check, capture the dated exception in Output and the Control Center log, check for `FAILED, final settlement withheld`, missing COMPLETE or truncated exports, and reject the run even if its prefix matches. [Analyzer procedure](ANALYZER.md#installed-check) gives the acceptance checks.
