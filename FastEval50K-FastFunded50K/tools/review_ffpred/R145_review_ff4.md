# FastFunded50K v4 review

**Approve v4 for the single Analyzer check after two small historical corrections. Prefer corrected v4 to v3. Approve the tools delta as delivered.**

The transformation is faithful, including R144 §2.1. I found two inherited historical settlement gaps during additional adverse testing. Both corrections passed the combined offline qualification without changing the reference results.

## Part 1 — Strategy

### 1. Source and compilation verification

| Check | Result |
|---|---|
| Source against `compile_SHA256SUMS` and implementation copy | Exact match |
| Installed-assembly compiler receipt | 0 errors, 0 warnings, exit 0 |
| Independent C# 7.3 compilation, alone and alongside corrected v43 | PASS |
| `v41_to_ff3.diff` | Exact, 35 hunks |
| `v43_to_ff4.diff` | Exact, 41 hunks |
| `ff3_to_ff4.diff` | Exact, 120 hunks |
| R144 §2.1 replacement | Exact in both strategies |
| Independent three-way reconstruction plus C8 | Byte-identical |
| Harness manifest | 388/388 verified |

Delivered v4 SHA-256:

```text
80ef8d5129e6ec200828a12bee700a17a1b1e223d12e708ba92cd84adc132c4f
```

The separate `991E5B78…` in the compilation receipt identifies the compilation reference, consistent with R142.

I reconstructed v43 from the v41→v42→v43 diffs, verified R144's exact replacement against both original files, and independently reconstructed v4 from patched v3 and corrected v43.

**No unexplained executable difference.** The four three-way conflicts are the header, two build identifiers and the first-startup guard. The funded guard correctly retains RFF1b §5.7 alongside v43's preceding reconciliation checks.

### 2. Transformation and C8

| Area | Finding |
|---|---|
| Fixed funded mode and preset 11 | Correct. Private getters, evaluation and other presets unreachable. |
| Two-level sizing | Correct. 7.5% below lock, 10% at or above lock. |
| RFF1b and RFF2 §§3.1–3.5 | Approved transformation retained. |
| R142 `FundedFillView` patch | Byte-identical to corrected v3. |
| Historical FPX binding | Approved implementation retained. Additional gap in §4.2 below. |
| Live order handling | Corrected v43 implementation inherited. |
| State and export isolation | Correct funded root, format 9, funded preset identity, sibling exclusions and independent manual controls. |
| C8 | Identity and descriptions only. |
| Queue | Single diagnostic job, identical to v3 except `run_id`. |

The Roslyn audit found 770 unchanged string literals, 19 replacements, 23 additions and six removals.

All 27 retained properties match v43 in name, type, default, group, order and range. The 13 evaluation-only descriptions are correct. Retaining `DrillOnly` is appropriate because it suppresses ordinary entries and participates in startup deferral. `DrillTimes` must still remain empty.

The functional `new[] { "FastEval50K", "FastPass50K" }` exclusion remains intact.

### 3. Independent historical reproduction

I regenerated the bar stream from the recorded MNQ archive and ran the corrected-source harness.

| Measure | Preset 11 | Preset 10 control |
|---|---:|---:|
| Primary bars | 2,670,437 | 2,670,437 |
| Trading dates | 1,965 | 1,965 |
| Trades | **3,173** | 3,163 |
| Simulated accounts | 1 | 1 |
| Payouts | **45** | 45 |
| Total | **$110,612.00** | $110,617.00 |
| Differences | **0** | 0 |

All 38,076 shared trade values and 180 payout values matched exactly, including ordering, uniqueness and complete tails.

The strict prefix completed with 441 trades. Strict full-range execution correctly stopped on September 10, 2020, after 442 trades.

The diagnostic replay contained precisely these four exceptions.

| Missing session close | Flat rollover |
|---|---|
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

All **344 regenerated CSVs** matched the archived receipts byte for byte.

### 4. Required historical corrections

Both findings also reproduce on patched v3. They are inherited historical defects. I include them under the requested historical-results scope because a conflicting history can produce COMPLETE and reference-identical exports.

#### 4.1 HIGH — Retained order contradictions can disappear during bar callbacks

**[FastFunded50K_v4.cs:2044](FastFunded50K_v4.cs#L2044)**

`RememberFundedConflicts()` samples retained orders during order, execution, position and settlement processing. Primary and secondary bar callbacks omit that inspection.

I reproduced both directions with the three-micro split-target fixture. After two executions, the retained target temporarily displayed an incorrect intermediate average during a bar callback. It recovered before the terminal report.

Delivered v4 completed and paid $500. The equivalent position-callback discrepancy correctly withheld payment.

I also injected a temporary entry-average contradiction during the recorded April 27, 2022 09:30 bar, changing the retained object from 16,654 to 16,664 and restoring it before the next callback. Delivered v4 paid $2,500 that day and reproduced both reference CSVs exactly.

**Exact correction** immediately after line 2044.

```diff
             if (BacktestChain && State != State.Historical) return;          // the Analyzer mode never runs in real time
+            if (BacktestChain && Funded) RememberFundedConflicts();
             if (BarsInProgress == 1)
```

The experimental correction withheld both disputed directions on both bar series. The injected recorded-data run stopped at settlement of April 27 before the disputed payment.

#### 4.2 HIGH — An additional unbound FPX identity can settle

**[FastFunded50K_v4.cs:1741](FastFunded50K_v4.cs#L1741), [2397](FastFunded50K_v4.cs#L2397), [2617–2620](FastFunded50K_v4.cs#L2617)**

Execution processing correctly refuses an FPX execution belonging to an unbound row. Settlement can nevertheless accept an additional distinct FPX identity reporting zero-fill cancellation, even though no managed submission returned that order.

I reproduced this before, during and after the managed submission in both directions. One authored exit, two distinct FPX identities, one cancellation and one successful fill produced COMPLETE and $500.

On the recorded September 30, 2020 exit, I injected cancellation of FPX `2565X` while the one managed call returned `2565`. Delivered v4 accepted the history, paid $612 and reproduced both reference CSVs exactly.

Retain successful managed binding on each historical FPX row and require it at settlement.

```diff
@@ -1740,3 +1740,3 @@
             public double TerminalAverage, Value;
-            public bool SawFill, EvidenceConflict;
+            public bool SawFill, EvidenceConflict, BoundFpx;
             public OrderState? FirstTerminal;
@@ -2397,2 +2397,3 @@
                     !o.Settled || o.EvidenceConflict ||
+                    (o.Name == "FPX" && !o.BoundFpx) ||
                     string.IsNullOrWhiteSpace(o.Id) ||
@@ -2619,2 +2620,3 @@
                     FailFundedRun("Reused funded FPX");
+                fundedFpx.BoundFpx = true;
                 CheckFundedSettlement(fundedFpx);
```

The corrected build withheld all six adverse histories. Matching synchronous callbacks, matching cancellation aliases and legitimate distinct retries continued to settle correctly.

The existing RFF2 §3.6 conservative refusals remain unchanged.

### 5. Combined correction verification

I applied both corrections together in temporary memory.

| Exercise | Result |
|---|---|
| Standalone and joint C# 7.3 compilation | PASS |
| Historical preset 11 and control replay | Identical |
| Regenerated CSVs | 344/344 identical |
| RFF1b histories | 42 passed |
| Explicit export checks | 66 passed |
| Funded startup simulations | 15 passed |
| Target-evidence histories | 38 passed |
| RFF2/R137/R142 histories | 66 passed |
| Multi42 | 520 groups, 2,356 assertions |
| Boundary42 | 136 groups, 584 assertions |
| Round43 | 364 groups, 2,026 assertions |
| Additional R144 cash-only matrix | 528 groups, 3,192 assertions |
| Tools suite | PASS |

All 1,020 supplied ordinary live groups passed with zero failures.

The additional R144 matrix covered funded types 2 and 3, both directions, target and stop closes, residual cancellation and liquidation, three entry-debit settings and contradictory cash evidence. The original `_as_built` source failed 96 cases. The delivered R144-corrected source and the combined experimental correction passed all 528.

**Exact tested SHA-256 with both required corrections**, preserving the delivered LF formatting:

```text
1ffa8c4fccdccfaa95380b8a6bdb6905e99aabd4b258ca1b78c6921a77e64849
```

The session should apply those four changed source locations to both designated copies, obtain the matching installed-assembly compilation receipt and populate `V4` with the independently confirmed resulting hash. No second review is needed.

The packaged harness predates R144. I adjusted its expected v43 hash and literal/diff line numbers in memory. The combined correction additionally introduces one `"FPX"` comparison literal. Regeneration should account for those source-audit expectations while preserving the behavioral assertions.

### 6. Approval boundaries

| Activity | Delivered v4 | After §4 |
|---|---|---|
| Next single installed Analyzer check | NO | **YES** |
| Supervised funded flat observations, code alone | YES | YES |
| Ordinary supervised funded one-micro DEMO observations, code alone | YES | YES |
| Ordinary supervised funded multi-micro DEMO observations, code alone | YES | YES |
| Real-money funded use | NO | NO |

**Prefer corrected v4 to v3.** It preserves the historical reference while inheriting the corrected ordinary protection engine. Retain the previously approved v3 fallback if the corrected build cannot be compiled and pinned before the break.

#### Funded-specific notes beyond the evaluation bot's open items

- **First initialization.** I reproduced a used-account startup distinction in both v43 funded mode and v4. An ordinary fresh start correctly held on visible prior activity. An empty-schedule `DrillOnly=true` start with identical history and matching configured cash could create a record, after which an ordinary restart accepted an entry. This is inherited and outside the required transformation fixes. Independently reconcile any previously used fixture before even its first flat observation.
- **Funded qualification.** Establish the installed module and Analyzer evidence, then demonstrate ordinary funded VORB and VBreak2 behavior, including multi-fill brackets, residual exits, same-day daily accounting, rollover and recovery. Scheduled type 4 drills remain unavailable.
- **Payout accounting.** `FundedDayEnd()` remains Analyzer-only. Format 9 does not persist payout-cycle eligibility or deductions. C6/P8 requires the stopped reconciliation procedure before the first payout deduction. Preserve the unexplained-cash HOLD.
- **Real-money approval.** Funded-specific rule and payout eligibility verification, independent state ownership, installed-provider evidence and the existing explicit approval process remain outstanding. No additional live-engine redesign is required by this transformation review.

## Part 2 — `install_ff` v4 delta

**DELTA READY. No required tools fixes.**

The supplied `tools_delta.diff` matches the underlying directories byte for byte using its original collation. All 11 hunks across seven files are accounted for.

| File | Finding |
|---|---|
| `stage_ff.sh` | Correct v4 selector, lowercase 64-character pin validation and mandatory matching review/implementation copies. Existing v2/v3 branches preserved. |
| `pins_ff.env` | Existing approved v3 pin unchanged. Empty `V4=` added. |
| `check_funded.py` | Correct optional build argument, completion text and captured-output filtering. |
| `install_ff.sh` | Sole change passes `--build "$BUILD"` at step 10. |
| `outclear/output_read.py` | Recognizes both completion prefixes while preserving build-line extraction. |
| `outclear/output_clear.py` | Recognizes stale lines under either prefix. |
| `RUNBOOK_ff.md` | Corresponding staging and verification instructions. |

The remaining six files are unchanged.

### Offline verification

- All supplied tool tests passed, including the 14-case checker matrix.
- Shell syntax, seven Python files and three embedded Python blocks passed.
- Additional staging tests with actual v2, v3 and v4 source hashes passed, including missing copies, mismatches and conflicting retained backups.
- The v2/v3 staging outcomes matched the original tools.
- Additional Output extraction, representative metadata and CSV checks passed for v2, v3, v4 and v10.

The actual regenerated v4 completion message matches the checker exactly.

```text
FastFunded50K: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True
```

Normal v2/v3 checking remains unchanged. Mixed-prefix verified Output now fails conservatively because both prefixes are extracted. The captured-output checker filters by the selected prefix as specified.

### Installation note — inherited constraint

**[install_ff.sh:27–34](tools/install_ff/install_ff.sh#L27) and [83](tools/install_ff/install_ff.sh#L83)** accept only pinned FastEval v40 or v41 as the installed predecessor.

I verified that the local evaluation pins file contains `V43`, but the funded installer does not consume it. If FastEval v43 is installed before the funded check, step 4 will stop. This affects both funded build choices and predates the reviewed delta.

Account for that constraint when sequencing the installations. It is outside the required seven-file delta fixes.

I worked read-only, offline and without other agents. All experimental builds, corrections, replay outputs and staging fixtures were confined to temporary memory. No workspace files were changed, and no installation, live trading or installed Analyzer job was launched.

RESULT CODE: V4 AFTER FIXES
RESULT TOOLS: DELTA READY