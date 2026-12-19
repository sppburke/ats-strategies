# FastFunded50K v6 • 18 December 2026

[Strategy](FastFunded50K.cs) · [Replays](SCENARIOS.md) · [Results](TEST_RESULTS.txt) · [Offline harness](ff6_harness.zip) · [File digests](CHANGED_FILES.sha256)

**Candidate for one scoped review under owner decision 36.** The Wednesday DEMO diagnostic is conditional on that review. The shipped V6 pin blocks staging. No source has been installed, no row enabled and no provider state edited. All amounts here refer to the owner's simulation.

## Source equivalence

| Input or result | SHA-256 |
|---|---|
| [FastEval v44](v45ref/FastEval50K_v44_original.cs) | `5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4` |
| [FastEval v45 FINAL](v45ref/FastEval50K.cs) | `6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a` |
| [Approved FastFunded v5](impl_ff5/FastFunded50K.cs) | `ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376` |
| [FastFunded v6](FastFunded50K.cs) | `2100caea771f34bd64d1e712c2483ebb8315b1cbce1534363f80f140c0da5eb3` |

`offline-ff6/hunks.py` computes both unified diffs, checks the three input hashes and compares every byte of each hunk body, including removed lines and context. The table uses the **new** file's one-based inclusive range including the three lines of context where available. The line counts differ between forks before the port. The offset from hunk 18 onward is +111.

| Hunk | v45 lines | v6 lines | Comparison |
|---:|---:|---:|---|
| 1 | 1–10 | 1–10 | label-only |
| 2 | 215–222 | 206–213 | identical |
| 3 | 288–296 | 279–287 | identical |
| 4 | 318–338 | 309–329 | identical |
| 5 | 342–348 | 333–339 | identical |
| 6 | 415–468 | 406–459 | identical |
| 7 | 526–542 | 517–533 | identical |
| 8 | 592–612 | 583–603 | identical |
| 9 | 648–660 | 639–651 | identical |
| 10 | 758–899 | 749–890 | identical |
| 11 | 901–920 | 892–911 | identical |
| 12 | 981–987 | 972–978 | identical |
| 13 | 1013–1020 | 1004–1011 | identical |
| 14 | 1888–1896 | 1879–1887 | identical |
| 15 | 2118–2124 | 2112–2118 | label-only |
| 16 | 4134–4144 | 4242–4252 | identical |
| 17 | 4713–4719 | 4822–4828 | label-only |
| 18 | 5669–5676 | 5780–5787 | identical |
| 19 | 5805–5811 | 5916–5922 | identical |
| 20 | 6279–6288 | 6390–6399 | identical |
| 21 | 6440–6447 | 6551–6558 | identical |
| 22 | 6563–6573 | 6674–6684 | identical |
| 23 | 6761–6767 | 6872–6878 | identical |
| 24 | 6835–6843 | 6946–6954 | identical |
| 25 | 6867–6883 | 6978–6994 | identical |
| 26 | 6889–6910 | 7000–7021 | identical |
| 27 | 6926–6933 | 7037–7044 | identical |
| 28 | 6936–6942 | 7047–7053 | identical |
| 29 | 6997–7003 | 7108–7114 | identical |

A second check applies the evaluation diff to v5 with GNU `patch -F0` in scratch space. Exactly 26 hunks apply. Hunk 1 replaces the three-line v5 header with the seven-line v45 header under the funded name. Hunks 15 and 17 change the version prefix in the funded `Print` at [2115](FastFunded50K.cs#L2115) and `Note` at [4825](FastFunded50K.cs#L4825). The existing funded `typeof` supplies the module ID. Both lines read `FastFunded50K v6, module <id>, Calculate=OnBarClose`. Those three identity edits plus the clean patch reconstruct the complete delivered file byte for byte.

### Whole methods and log audit

`Audit.cs` parses all four UTF-8 sources with Roslyn in C# 7.3 mode. It compares entire method declarations, from the first token through the closing brace or semicolon, including embedded comments and whitespace. Both diffs identify the same 32 added or changed method names in the same order. **All 30 logic methods are byte-identical** between v45 and v6. The full `StartLive` matches after changing the label and its type reference. `OnStateChange` contains independent funded defaults, preset validation, export-path checks and messages that predate this port. Its changed call matches v45 with the same identity substitution. Both full label hosts equal v5 with only the version changed.

| Method | v45 lines | v6 lines | Comparison |
|---|---:|---:|---|
| `ResetOrdinary` | 283-294 | 274-285 | identical |
| `CheckBracketReversal` | 323-334 | 314-325 | identical |
| `KeepView` | 336-349 | 327-340 | identical |
| `InitializedTransition` | 420-434 | 411-425 | identical |
| `BindInitialized` | 438-464 | 429-455 | identical |
| `ProvenView` | 521-564 | 512-555 | identical |
| `SampleOrdinaryStops` | 593-610 | 584-601 | identical |
| `OrdinaryCapture` | 612-664 | 603-655 | identical |
| `CloseEvidence` | 763-777 | 754-768 | identical |
| `ObserveAccountPosition` | 779-798 | 770-789 | identical |
| `ConfirmReduction` | 800-804 | 791-795 | identical |
| `FeeDifference` | 825-826 | 816-817 | identical |
| `IncompleteEntry` | 828-829 | 819-820 | identical |
| `FeesPosted` | 831-837 | 822-828 | identical |
| `TrackFeePath` | 839-882 | 830-873 | identical |
| `ObserveOrdinaryCash` | 884-908 | 875-899 | identical |
| `CashPathAgrees` | 912-927 | 903-918 | identical |
| `OrdinaryCashSafe` | 973-993 | 964-984 | identical |
| `DispatchSafe` | 995-1018 | 986-1009 | identical |
| `IsBracket` | 1893-1893 | 1884-1884 | identical |
| `OnStateChange` | 2059-2227 | 2055-2234 | funded host unchanged, label-only |
| `Remember` | 4130-4176 | 4238-4284 | identical |
| `StartLive` | 4662-4751 | 4771-4860 | label-only |
| `ReadExposure` | 5648-5714 | 5759-5825 | identical |
| `ObserveUnbound` | 5798-5828 | 5909-5939 | identical |
| `InspectClosing` | 6152-6478 | 6263-6589 | identical |
| `ProtectionSafe` | 6499-6610 | 6610-6721 | identical |
| `LiveWatch` | 6764-6888 | 6875-6999 | identical |
| `SafeWatch` | 6892-6892 | 7003-7003 | identical |
| `RunWatch` | 6894-6899 | 7005-7010 | identical |
| `SafeWatchCore` | 6901-6945 | 7012-7056 | identical |
| `WatchTick` | 6953-7017 | 7064-7128 | identical |

The audit also checks the complete declarations of `Bracket`, `FeePath` and `FeeBurstMilliseconds`. The hunk comparison covers all added state, including the position counters. All 27 strategy properties match v5. Of 813 ordered string literals, 811 are unchanged and two are the module prefixes, including the trailing space. The audit compares complete calls in order after those substitutions.

| Calls | Count |
|---|---:|
| Hold / LatchFromWorker / LoseOwnership | 97 / 9 / 43 |
| Note / Print / Change | 50 / 6 / 14 |
| ExitDecision / WantExit | 16 / 6 |
| faultLog / cashLog / evidenceNotes enqueue | 5 / 1 / 1 |

There are no new log messages or HOLD calls. Which existing messages occur can change with the evidence. See `receipts/audit.log` in the archive.

## Ordinary reservations

- **Decisions 26 and 34.** Track verified cash-only entry and exit debits in order. Each side has a fixed inclusive five-millisecond interval from its first debit. A repeated balance cannot extend it. A split entry short of the debit for actual filled quantity withholds dispatch. Expiry or disqualification restores the deferred material-change hint. Recheck fee authority even on debit two. The final locked check still requires the booked net.
- **Decision 32.** A retained, unfilled Initialized bracket with a 32-hex temporary ID can bind once to a decimal provider ID of fewer than 32 characters through a compatible managed callback. The same object, current parent, terms, quantities, instrument, action, OCO and all frozen observations must agree. A provider snapshot alone cannot authorize the transition. A reversal is checked before deduplication. The temporary ID never becomes an execution alias.
- **Decision 33.** An isolated PositionAccount drop after the peak can be provisional when the strategy, direct row and ledger agree and no other close evidence exists. Two consecutive complete, agreeing watchdog samples are needed to release it. Nested disagreement and a failed audit interrupt the count. A missing terminal entry retains the existing closing timeout. Independent close evidence preserves the maximum confirmed reduction.
- **Decision 35.** During that recovery window a bid at or above the long target or ask at or below the short target corroborates the reduction, in both protection paths. A later retreat cannot erase it. The quote does not book an execution.

## Funded path review

I traced the funded callers and their separate settlement, sizing and state paths against [v5](impl_ff5/FastFunded50K.cs), [I179 §§2.7 and 7](I179_v45_plan.md) and [R149](R149_cal_evidence.md). **No additional funded change is needed.** All four fixes apply at the shared ordinary reservation boundary.

| Funded path in v6 | Finding and disposition |
|---|---|
| [Configuration and lifecycle](FastFunded50K.cs#L2055), [identity](FastFunded50K.cs#L7436) | Funded remains true and FundedVersion remains 11. The Analyzer chain refuses realtime operation. Its completion checks, requested end, both series, separate output folder and sibling path exclusions stay in force. Ordinary setup and connection deferral still use the funded namespace and startup checks. |
| [Historical evidence](FastFunded50K.cs#L2377), [settlement](FastFunded50K.cs#L2585), [callbacks](FastFunded50K.cs#L3400), [executions](FastFunded50K.cs#L3792) | The chain uses its own orders, fills, cumulative quantities and average prices. It keeps frozen conflicts, checks both bar series, validates IDs, order types, OCO and limits, and requires a bound historical FPX, terminal orders, flatness and matching executions. The backtest branches return before ordinary handling. Extending the realtime ID exception or provisional reduction to this ledger would weaken historical dispute checks. |
| [Historical fills](FastFunded50K.cs#L4451) and [day end](FastFunded50K.cs#L2660) | Historical net uses signed aggregate fill values, point value and the configured model cost. No cash callback stream enters this calculation. The Analyzer floor ratchets to the greater of the old floor and the lesser of profit minus drawdown or FloorLock. The best day must be at most 40% of cycle profit. The simulated amount leaves the 2,100 buffer and 2,000 reserve, meets the 500 minimum, is capped at 2,000 first and 2,500 later, and leaves profit strictly above the floor. Only a successful deduction resets the cycle. |
| [Preset and sizing](FastFunded50K.cs#L2677), [entry](FastFunded50K.cs#L2720), [schedule](FastFunded50K.cs#L2857) | Type 2 VORB and type 3 VBreak2 share the ordinary ledger. The night signal stays off. No scheduled type 4 is enabled. Risk remains 7.5% of room before floor lock and 10% at or above it. The 300 day cap, 100 room margin, native stop and target bounds, size limits and deadlines are unchanged. Evidence gates can delay a managed action without changing its size calculation or signal. |
| [Authority](FastFunded50K.cs#L263), [capture](FastFunded50K.cs#L2877), [validation](FastFunded50K.cs#L4862), [booking](FastFunded50K.cs#L5312) | The ordinary reservation resets the same evidence as evaluation. Use empty DrillTimes and DrillOnly false. Fee and cash-only settings still default to −1. The calibrated fixtures explicitly use VerifiedRoundTurn 1.88, CashOnlyEntryPerMicro 0.94 and CostPerMicro 2. Cash-only requires zero reported commission. Expected cash uses gross less 1.88 per filled micro. Modeled profit and daily P&L use gross less 2. Historical costs and commission-reported handling need no second fee path. |
| [State](FastFunded50K.cs#L4939), [final replacement](FastFunded50K.cs#L5120), [confirmation](FastFunded50K.cs#L5429) | Ownership, sequence checks, executions, cleanup, flatness and confirmed cash still govern retirement. The port checks the ordered cash path under the existing final lock. No transient fee balances, aliases or position counters enter the 17-key format 9 record. Funded mode, preset, dates, pending signal and recovery marker remain mandatory. |
| [Daily status and reconciliation](FastFunded50K.cs#L5555) | First use still needs a reconciled baseline and history. A new day uses the previous confirmed close for the floor. FAILED and the 400-room STUCK test are unchanged. The operative profit is the lesser of modeled and confirmed profit. At 4,600 the 500 available after buffer and reserve produces an informational message only. An unexplained debit outside a trade still requires reconciliation. The burst logic cannot authorize a simulated payout or alter the floor. |

## Tool kits

- [ord_ff](bot/ord_ff/RUNBOOK_ord_ff.md) now checks the exact v6 preamble. I180d and I181 code is unchanged. The new cross-checks accept the measured components at the inclusive boundary with staggered IDs and reject a reversal, a late fee and the old build. See [scenario limits](SCENARIOS.md#evidence-limits) for differences between log evidence and in-process checks.
- [install_ff](bot/install_ff/RUNBOOK_ff.md) keeps V2–V5 staging behavior. `V6=UNREVIEWED_DO_NOT_INSTALL` blocks staging. A single reviewed lowercase SHA-256 must match both `review_ff6/FastFunded50K_v6.cs` and `impl_ff6/FastFunded50K.cs`, the dated copy and staged source. The installer matches NEW and CHECK to the staged build and rechecks V6. The existing metadata and CSV checkers already accept the exact v6 label and module ID. The previous target and backup are unchanged.
- **R163 item 14.** Before a resume at steps 5–12, require exactly the saved step-4 FastEval digest and newline to match the newest eligible pin, and a valid saved FastPass digest. Read all three installed source hashes again. Any missing proof, mismatch, command failure or missing success line stops before the next job. Step 4 still compares at placement. Step 13 remains the local header check. The inherited V45 parser permits predecessor fallback only when V45 is absent.
- [DEMO plan](bot/impl_ffready/DEMO_PLAN_ff.md), [readiness](bot/impl_ffready/FUNDED_READINESS.md) and [payout procedure](bot/impl_ffready/PAYOUT_PROCEDURE.md) identify the v6 candidate and pending review. Prior review evidence applies to its original build. The calendar is conditional. Neither the review nor installed qualification is part of this offline delivery.

## Later VPS refresh

Saturday's `bot/impl_vpskit` is frozen and matches `prev/bot/impl_vpskit`. Its nine-entry base manifest hashes to `05f6ef75eb63ae510d8f158d766ccdefec6fd3304afc36889f45bedb57a889ff`. Before any later funded use, prepare a separate successor with the following changes.

1. Preserve the actual Saturday inventory and selected C10 case. After scoped approval, verify the V6 pin against both reviewed and implementation copies. Replace only the funded strategy payload at `vps_bundle/later_funded/FastFunded50K.cs` with those exact bytes. Keep its filename, FastEval v45 and the five selected PowerShell files.
2. Update the v5 example and funded version and digest in `vps_bundle/README.txt` lines 32 and 65–66 and `vps_bundle/HANDOFF_LIVE.md` line 9. Recompute those two entries and the funded entry in `vps_bundle/SHA256SUMS` in the same nine-file order. Record the new manifest digest and verify no extra inventory.
3. Update the successor's `BUILD.txt`, `CHECK.md`, `OPEN_FOR_SESSION.md`, `SATURDAY_RUN.md` and `docs/{INSTALL_LIVE,RECOVERY,SETUP_HOST}.md`. Carry forward the approved source path, digest, module text, line references, v6 evidence rules, review status and verifier arguments `-Bot FastFunded50K -Build v6 -ExpectedSha256 <reviewed-digest>`. Preserve original documents, backups and execution records.
4. If retaining both C10 alternatives, rebuild each nine-entry result from the fresh base independently. Replace the base and both result digests in `contingency_c10/APPLY.md` lines 43, 26 and 28 and the corresponding build and check records. Keep the C10 script payloads and their own digests intact. Reapply only the selected case to a clean copy.
5. Repeat the C10 preflight, matrix, handoff and watch checks. Verify the complete successor inventory on Linux and the staged host. Under the later authorization, check the installed source, rebuilt DLL and loaded v6 module and repeat funded qualification. A retained v5 copy or Saturday receipt cannot establish v6 readiness.
