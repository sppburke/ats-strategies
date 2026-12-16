## Part 1 — FastFunded50K v3

**Approve v3 after one small historical correction. Prefer corrected v3 to v2 for Thursday’s check.** The delivered build reproduces the reference exactly, but I found one additional way contradictory historical fill evidence can escape settlement.

### Verification

| Check | Result |
|---|---|
| Source SHA-256 against `compile_SHA256SUMS` and original compiler input | Exact match |
| Installed-assembly compiler receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| Independent C# 7.3 compilation, alone and alongside v41 | Passed |
| `v41_to_ff3.diff` and `ff2_to_ff3.diff` | Exact, 34 and 53 hunks |
| Seven preset edits and remaining `fork.diff` | Exact |
| String-literal audit | 749 unchanged, 8 replaced, 13 added, 6 removed |
| Harness manifest | 367/367 verified |
| Regenerated CSVs | 336/336 byte-identical |

The reviewed source SHA-256 is `489aca7ff0cb6edda389ee06708b5d6d34591dbbbd02f769608d1d49d1e9f45c`. The receipt’s separate `991E5B78…` hash identifies the installed compilation reference.

**No unexplained executable difference from v41.** The funded transformation, private preset selectors, sizing transition, separate state and export paths, RFF1b corrections and inherited v40/v41 changes are faithful.

### RFF2 disposition

| Section | Assessment |
|---|---|
| 3.1 | Applied through v41. All 34 disputed target histories withheld payment, including the 14 previously open cases. |
| 3.2 | Applied as specified. Disappearing managed returns and transient zero-fill contradictions refused. |
| 3.3 | Applied as specified for callback arguments. One remaining partial-average gap appears below. |
| 3.4 | Applied as specified. Identity, order types, positive target limits and single-entry instructed targets checked. |
| 3.5 | Applied as specified. Tick grid, execution chronology, secondary close and post-payment floor checks passed. |
| 3.6 | Deliberately retained conservative failures confirmed. |

RFF2 §§4–5 remain outside this approval.

### Historical reproduction

I regenerated the bars from the recorded MNQ archive, reran the complete harness and independently regenerated the Python `chain_two()` reference.

| Measure | Preset 11 | Preset 10 control |
|---|---:|---:|
| Primary bars | 2,670,437 | 2,670,437 |
| Trades | **3,173** | 3,163 |
| Simulated accounts | 1 | 1 |
| Payouts | **45** | 45 |
| Total | **$110,612.00** | $110,617.00 |
| Differences | **0** | 0 |

All 38,076 shared trade values and 180 payout values matched, including order, uniqueness and complete tails.

The strict prefix completed with 441 trades. The strict full-range run correctly failed on September 10, 2020, after 442 trades. The diagnostic run contained exactly these four markers.

| Missing session close | Flat rollover |
|---|---|
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

All 42 RFF1b histories, 66 export checks, 15 startup simulations, 38 target-evidence histories and 62 additional RFF2/R137 histories passed.

### Required code fix — Incorrect intermediate averages on order objects

**[FastFunded50K_v3.cs:1543](FastFunded50K_v3.cs#L1543), also relevant at 1568, 1646–1650 and 2487–2495.**

`FundedFillView()` discards finite partial-quantity averages. The new `Claimed` dictionary records callback arguments, but a contradictory average visible on the retained order object during `OnPositionUpdate()` can disappear before the terminal report.

I reproduced this in both directions. The three-micro split fixture reported an incorrect average on the order object after two executions. The final average was correct. Delivered v3 returned COMPLETE and paid $500.

I also injected that callback discrepancy into the recorded April 27, 2022 target, preserving all execution prices and quantities. Delivered v3 accepted the discrepancy, paid $2,500 that day and reproduced both reference CSVs exactly. Consequently, the final CSV comparison cannot detect this defect.

Insert immediately before line 1543, inside `FundedFillView()`.

```diff
+            if (n > 0 && n < o.Quantity)
+            {
+                if (o.Claimed.TryGetValue(n, out double prior) &&
+                    Math.Abs(prior - avg) > 1e-6)
+                    o.EvidenceConflict = true;
+                else
+                    o.Claimed[n] = avg;
+            }
+
             if (n != o.Quantity) return;
```

The existing zero-average guard, full-quantity checks and settlement comparison remain intact.

**Experimental verification passed.** Both disputed directions withheld payment, both clean controls paid correctly, and the modified recorded-data case stopped before the disputed payment. The clean split preserved the reference. The complete harness regenerated all 336 CSVs identically after updating its expected source diff and literal line numbers in memory.

The exact tested patched source SHA-256, preserving the supplied LF formatting, is `d26e1c52fb624b498a9b3279fdf1fb7c89be3f6d6b54401ea02151c6cd08716c`.

The installed-assembly receipt covers the original source. The patched source needs its own compiler receipt and matching review, implementation and staging pins. If that cannot be completed before Thursday, use the previously approved v2 fallback.

## Part 2 — install_ff

**DELTA READY for the supervised diagnostic procedure. No required installer changes.**

I reproduced the normalization comparison, verified all 88 annotated raw hunks and reran the offline suite.

| Check | Result |
|---|---|
| Deployment inventory | 13 files |
| Code/config comparisons | 12 |
| Identical after normalization | 2 |
| Residual normalized hunks | 34 |
| Offline tests | **97/97 passed** |
| Shell, Python and embedded Python syntax | Passed |

### Scope and operational checks

| Area | Finding |
|---|---|
| Rules a–g | No unexplained behavioral change concealed in rename hunks. Launcher and picker normalize identically. |
| Step 1 | Complete grid scan rejects enabled or unreadable rows and any funded DEMO row. Allows the expected disabled FastEval row alongside disabled VORB. |
| Step 4 | Checks both predecessor hashes, refuses an unknown destination and creates the funded source without overwriting either predecessor. |
| Steps 5 and 9 | Checks build text, funded namespace, DLL evidence, all three source hashes and the funded picker. |
| Step 10 | Single funded queue with the correct settings, unique attempt paths, both CSVs, metadata, captured Output and independently verified Output 1. |
| Comparison | Exact Decimal comparison, full tails, uniqueness, ordering, four markers and required totals. |
| Step 12 | Rejects numbered and unnumbered DEMO state files, case-insensitively. The former evaluation rehearsal ACCOUNT reconciliation is omitted consistently with rule f. |
| Pins | v2 matches its approved hash. The deployed FastEval pins match v40 and v41. Empty `V3=` correctly refuses staging. |

I verified the deployed copies of `mvid.ps1`, `fwd_repair_checked.sh`, `ntlog_count.ps1`, `box_ps.sh`, the comparator and both reference CSVs against the supplied copies. The other directly referenced controller helpers were present. I found no missing approved dependency.

Additional offline tests exercised staging with actual source hashes, missing and conflicting copies, conflicting backups and the v2 fallback. I also exercised the step-10 shell sequence with substitute runner and download services, representative property-grid metadata and the actual replay exports.

### Notes — no required delta fixes

- The authoritative build line comes from independently verified Output 1. A missing, duplicate or conflicting build line in the runner’s downloaded `output.txt` can still pass when verified Output 1 is correct. I reproduced this behavior in both the approved installer and the funded installer. Preserve both captures and treat any disagreement as an evidence issue.
- The inherited 2,400-second runner polling limit is shorter than the queue’s 5,400-second timeout. The launcher enforces the start window without guaranteeing completion by 16:50.
- Keep the loaded-module seed evidence specific to this installation. The inherited seed filenames are independent of `TAG`.
- `pins_ff.env` remains intentionally empty. Populate it with the actual approved source hash after the code correction. The reviewed package has not been deployed.
- Native Windows execution, installed callback ordering and the freshly loaded NinjaTrader module remain Thursday’s checks.

I worked read-only, offline and without other agents. All experimental builds, replay outputs and test fixtures were confined to temporary memory. No workspace files were changed and no installation or Analyzer job was launched.

RESULT CODE: V3 AFTER FIXES
RESULT TOOLS: DELTA READY