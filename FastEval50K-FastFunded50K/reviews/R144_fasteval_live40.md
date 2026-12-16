# FastEval50K v43 — Fortieth live-mode review

**Approve v43 for ordinary supervised DEMO observations after one small correction. Approve the stager delta as delivered.**

The seven R143 corrections are present exactly as prescribed. I found one consequential interaction between §3.7 and the new ordinary cash-only fee model. I reproduced it, tested the correction in memory and repeated the combined qualification successfully.

No second strategy review is required under the owner's instructions.

## 1. Implementation verification

### Source and compilation

The SHA-256 of `FastEval50K_v43.cs` matches `compile_SHA256SUMS` and `../impl_v43/FastEval50K.cs` exactly.

```text
77744951f71c1ec1b475ea1eecf03e2496b48354c84a5a8497fac9ee8bd2d0f4
```

The supplied installed-assembly compilation receipt reports **zero errors, zero warnings and exit 0**. The statement in `CHANGES.md` that no v43 receipt exists has been superseded by the supplied receipt.

The strategy diff matches the actual source differences byte-for-byte. All 168 harness manifest checksums passed.

I independently compiled the delivered and experimentally corrected strategies using Roslyn C# 7.3, with warnings treated as errors and the supplied offline API substitutes.

All work was read-only, offline and without other agents. Compilation, callback storage and replay outputs used anonymous memory. The callback tests used an in-memory filesystem substitute with exclusive ownership and missing-directory behavior. They establish neither Windows filesystem semantics nor installed-provider behavior.

### 1.1 Work-list disposition

All line references below use the delivered v43 source.

| Item | V43 lines | Disposition | Finding |
|---|---:|---|---|
| R143 §3.1 | 604–638 | Exactly | Settlement agreement required between protective siblings before allocation. |
| §3.2 A–B | 514–535, 3292–3297, 6619–6623 | Exactly | Callback and mutable cancellation evidence retained. Early-return stop sampling implemented. |
| §3.3 | 813–829, 5161–5172 | Exactly | Previously observed terminal IDs retained. Superseded aliases preserve their prior treatment. |
| §3.4 | 642–669 | Exactly | Increasing execution prefixes recognized. Genuine peak reductions, flatness and invalid exposure retain their vetoes. |
| §3.5 | 396–421, 470–472, 638, 1657 | Exactly | Accepted sizes retained. Early reductions wait for aggregate execution support. |
| §3.6 | 403–410, 438–439, 1688, 3895–3903 | Exactly | Strict same-object first binding accommodates initial blank identifiers. |
| §3.7 | 216, 287, 710–767, 792, 5962–5965 | Exactly | All prescribed checks and exceptions implemented. C2 introduces the interaction in §2 below. |
| C2 | 1887, 3707, 4536–4540, 4970–4983, 5015–5020 | Partly | Ordinary cash-only settings, entry debits, zero reported commissions and final overlap checks work. Partial-close authorization still calculates the wrong cash amount. |
| C3 | 4440–4449 | Exactly | ASCII-digit-only account names refused before binding or storage. No additional property. |
| C5 | 5265–5278, 5335–5336, 6552–6553 | Exactly for ordinary reconciliation | The unavailable-cash wait precedes the saved-balance check. The explicit drill restriction preserves the established drill refusal. |

All **23 C# blocks** in R143 §3 are present after whitespace normalization.

I accept the C2 validation adaptation retaining the existing drill schedule restrictions. Removing those restrictions would change the established drill behavior. The additional ordinary entry-debit assignment at 3707 is justified by the existing cash-path verification.

All 29 strategy properties, namespace, class, `Name`, state folder, format 9 and two-request FPX ceiling are preserved.

The accepted corrected fixtures and both original negative receipts are byte-identical to the v42 archive. The original 14 direct and 20 instrumented differences remain accounted for. No expectation needs reopening.

### 1.2 Drill preservation and log grammar

**PASS.** No new defect was found on the authorized type 4 path.

The ordinary corrections remain separated from drill authorization and accounting. The numeric account refusal applies at startup. The established Simulation restriction, one-micro requirement, explicit drill settings, scheduling, deadline and connection policy remain intact.

The reconstructed Wednesday calibration produced byte-identical logs on v42, delivered v43 and experimentally corrected v43.

The independent Roslyn literal audit counted 791 v42 tokens and 795 v43 tokens.

| Literal change | Count |
|---|---:|
| `FastEval50K v42, module ` → `FastEval50K v43, module ` | 2 |
| `plain numeric account refused` | 1 |
| `@"\A[0-9]+\z"` | 1 |
| `Stop loss` comparison | 2 additional |

The existing unexplained-cash diagnostic moved unchanged.

**No existing diagnostic was rewritten**, apart from the required build identifiers at 1896 and 4488.

The new reason, rendered HOLD, build message, fault wrappers and waiting forms passed the supplied `evidence_1215/log_grammar.py`. The harness grammar is identical to the supplied grammar. The archived startup audit also passed all 86 connection diagnostics and seven clearances.

### 1.3 R143 §3.8 combined verification

I reran the complete combined qualification on both delivered v43 and the in-memory correction in §2.

| Exercise | Groups | Assertions | Delivered | Corrected |
|---|---:|---:|---|---|
| Standalone C# 7.3 compilation | — | — | PASS | PASS |
| Corrected callbacks | 10,741 | 93,277 | PASS | PASS |
| Corrected instrumented callbacks | 10,779 | 93,444 | PASS | PASS |
| Multi42 | 520 | 2,356 | PASS | PASS |
| Boundary42 | 136 | 584 | PASS | PASS |
| Startup | 72 | 566 | PASS | PASS |
| Reconstructed Wednesday calibration | 195 | 2,921 | PASS | PASS |
| Round43 | 520 | 2,872 | PASS | PASS |
| Evaluation comparisons | 5 | — | Identical | Identical |
| Funded v10 output files | 6 | — | Identical | Identical |

Both complete callback logs matched the accepted v42 receipts byte-for-byte, including all 360 permutations in each build.

I additionally reran R135 and R137 on delivered v43. All 908 groups with 8,542 assertions and 700 groups with 6,078 assertions passed respectively.

The new Round43 matrix reproduced the documented 282 differences against untouched v42. I also repeated its 204 ordinary fee cases with `MaxMicros=1` and one filled micro. All 1,176 assertions passed on each v43 build.

## 2. Defects introduced by v43

### 2.1 HIGH — Verified cash-only partial closes lose cancellation and liquidation authority

**Required correction. Lines 710–748, specifically 722.**

C2 allows a positive verified round-turn fee with zero execution commissions. R143 §3.7 calculates partial-close cash using `reportedFees`, which remains zero under that model.

The resulting authorization calculation omits the actual cash-only charges.

I reproduced two ordinary callback sequences using synthetic verified settings of `VerifiedRoundTurn=1.88` and `CashOnlyEntryPerMicro=0.94`.

| Sequence | Correct cached and event cash | Delivered behavior |
|---|---:|---|
| Three filled micros, one target closes for $40 gross, two independently protected micros remain | 50,036.24 | No two-micro FPX |
| One of three requested micros fills and closes for $40 gross before sibling cancellation | 50,038.12 | No cancellation of the remaining two-unit entry |

The second sequence can add exposure after the strategy is already flat. The first prevents the scheduled liquidation of known residual exposure.

The reciprocal stop-fill sequences reproduced as well.

There is also an incorrect positive authorization. With the same verified cash-only model, the delivered calculation accepts a matching **gross-only** posting of 50,040.00 as the explanation for the partial target.

This is a single credited close with an independently agreeing subsequent cash event and cache. It does not require split debits, contradictory provider objects or concurrent intervention.

**Exact C# 7.3 correction**

In `MatchedPartial`, replace line 722:

```csharp
double net = preCash - reportedFees;
```

with:

```csharp
if (authorizedDebit >= 0 && reportedFees != 0) return false;
double net = preCash - (authorizedDebit >= 0
    ? (filledQty - exitQty) * authorizedDebit + exitQty * authorizedFee
    : reportedFees);
```

Keep the rest of the method unchanged.

Each closed micro now accounts for its verified round-turn charge. Each remaining filled micro accounts for its verified entry debit. The ordinary reported-commission model retains the existing calculation.

The correction introduces no property, log text, additional platform query, persistence change or drill change.

### Independent adverse and control verification

I added an in-memory matrix covering ordinary types 1–3, both directions, evaluation and funded configurations, entry debits of zero, 0.94 and 1.88, target and stop closes, residual cancellation and residual liquidation.

| Outcome | Delivered | Corrected |
|---|---:|---:|
| Correctly explained residual cancellations authorized | 0/72 | 72/72 |
| Correctly explained residual exits authorized | 0/72 | 72/72 |
| Gross-only postings incorrectly authorized | 144/144 | 0/144 |
| Other adverse cases correctly vetoed | 1,296/1,296 | 1,296/1,296 |

The corrected matrix passed **1,584 groups and 10,848 assertions**.

Wrong amounts, early events, cache-only and event-only evidence, additional executions, outstanding siblings, split amounts, nonzero commissions and amended commissions remained vetoed.

A separate 144-case run also exercised actual scheduled deadlines and subsequent settlement behavior. Correct residual entry cancellations retired cleanly. A second distinct partial cash posting can still require stopped reconciliation after final liquidation, as anticipated by R143.

The experimentally corrected source, preserving the delivered whitespace and inserting the exact replacement above, had SHA-256:

```text
f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b
```

Use the independently computed hash of the session's actual corrected and compiled file for the installation pin.

**Required corrections total — one.** I found no other v43 delta defect meeting the owner's ordinary-callback exposure or protection threshold.

### 2.2 Merged later list before real money

1. Contradictory replacement objects, disappearing attachments and simultaneous provider amendments.
2. Historical aliases disappearing independently across provider snapshots.
3. Split entry debits, intermediate gross cash and multiple distinct partial cash postings.
4. Cash-only debits smaller than the configured aggregate can still pass the existing upper-bound check at 703 and 766. I reproduced acceptance of a one-cent shortfall followed by correct final cash.
5. Fee or service changes after the last successful sampling operation.
6. Concurrent delivery during managed calls and recovery after refused callbacks.
7. Competitive protective, FPX and platform fills despite correct authorization.
8. Incomplete reconnect replay and independent reconstruction of missing execution history.
9. Historical evaluation duplicate execution delivery.
10. Funded historical synchronous FPX binding and contradictory reserved target-distance evidence.
11. Installed-provider order states, Windows sharing semantics and sustained callback-load qualification.
12. Update the drill-only property description at 7151 and superseded compilation wording when maintaining the documentation.

## 3. `BacktestChain=true`

**No new evaluation or funded v10 trading regression.**

Historical authorization returns through 2017. Historical order and execution processing retain their separate branches at 3097 and 3468, with historical accounting at 4115.

The updated build identifier is intentional. No changed historical trading calculation was found.

I regenerated the minute observations from the local `rawV_MNQ.npz` archive and ran fresh v42, delivered v43 and experimentally corrected v43 builds.

### 3.1 Evaluation

Each configuration processed 2,670,437 primary bars across 1,965 trading dates.

| Configuration | Trades | Changed fields |
|---|---:|---:|
| Baseline | 3,853 | 0 / 53,942 |
| Documented extreme | 3,853 | 0 / 53,942 |
| Archived queue | 3,853 | 0 / 53,942 |
| Maximum cash-only | 3,853 | 0 / 53,942 |
| Installation queue | 3,853 | 0 / 53,942 |

Each produced 2,368 simulated evaluation accounts, 958 passes and ten session-end cancellations.

All outputs matched fresh v42, both harness archives and the LF-normalized installed reference.

Common SHA-256:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

### 3.2 Funded v10 historical simulation

All six output files matched fresh and archived v42 byte-for-byte.

| Run | Trades | Payout rows | Result |
|---|---:|---:|---|
| Strict through September 9, 2020 | 431 | 0 | COMPLETE |
| Strict full range | 432 | 0 | FAILED on September 10, 2020 |
| Diagnostic full range | 3,163 | 45 | COMPLETE with four exceptions |

All 37,956 shared trade values and 180 shared payout values matched the supplied v10 references.

The four historical data exceptions remain unchanged.

| Missing session end | Flat rollover |
|---|---|
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

Strict full-range completion remains unavailable. The diagnostic output contains four exception records in addition to its 45 simulated payout rows.

## 4. Strategy-code approval

| Activity | Delivered v43 | After §2.1 |
|---|---|---|
| Evaluation regressions | **YES** | **YES** |
| Supervised flat-account tests | **YES** | **YES** |
| One-micro DEMO calibration | **YES** | **YES** |
| Ordinary supervised one-micro DEMO observations | **YES** | **YES** |
| Ordinary supervised multi-micro DEMO observations | **NO** | **YES** |
| Replace v41 at the next installation | **NO** | **YES** |
| Real-money use | **NO** | **NO** |

The required correction concerns partial quantities. A genuine one-micro ordinary reservation cannot have a credited close alongside residual filled exposure or an unfilled entry remainder.

The calibration approval is for strategy code alone. Tonight's separately approved v41 calibration arrangements remain outside this review.

### Installation decision

**Prefer corrected v43 under the owner's 14:30 rule.**

The session should preserve `FastEval50K_v43_as_reviewed.cs`, apply §2.1 to both designated strategy copies, confirm the relevant harness cases, obtain a clean installed-assembly compile and pin the resulting identical source hash.

If those conditions are not completed by 14:30 CT, retain v41 for the 16:00 installation.

The delivered compile receipt covers the original source. A corrected-source receipt is still necessary.

### Remaining separation from real-money use

Beyond calibration evidence, independent fee verification and the demonstrations already specified in R143 §5:

1. Establish the corrected source, installed assembly and loaded module identity, including installed Analyzer regressions.
2. Resolve the applicable later-list items against actual provider evidence, particularly cash posting and competitive execution behavior.
3. Complete the conditional startup decision from the existing diagnostics. C4 remains outside this code round.
4. Complete the existing non-DEMO monitoring, exclusive intervention and independent emergency recovery qualification.
5. Obtain explicit full real-money approval under the owner's existing decision process.

The numeric-only refusal implements the owner's decision exactly. It does not establish that an accepted alphanumeric account is the intended account.

The funded successor must inherit the corrected shared implementation and receive its own qualification after transformation.

There is no further mandatory code redesign arising from this delta review.

## 5. Stager delta

**DELTA READY. No required fixes.**

Both supplied diffs match their underlying files byte-for-byte.

| Check | Result |
|---|---|
| `stage_fe.sh.proposed` lines 5 and 15 | Usage updated to include v43 |
| Lines 8–9 | New v43 selector, `review_live40`, strict lowercase SHA-256 validation |
| Lines 10–14 | Existing v41, v40 and v39 selectors byte-identical |
| Lines 17–33 | Shared staging and installation logic byte-identical |
| `pins.env.proposed` | Existing pins unchanged, sole addition `V43=` |
| Bash syntax | PASS |
| Empty, short, long, uppercase and nonhexadecimal v43 pins | Refused with exit 2 |
| Valid v43 pin | Correct review selector |
| Existing three build selections | Identical selectors, pins and matching review/implementation source hashes |

I exercised the selector logic read-only. No staging or installation was performed.

The v43 arm uses the existing shared checks for `review_live40/FastEval50K_v43.cs`, `impl_v43/FastEval50K.cs` and the retained copy. Preserving the original under the `_as_reviewed` filename does not interfere with staging the corrected file.

The inherited R141 limitation remains at proposed lines 32–33. A final destination hash mismatch suppresses the success message while allowing installer step 13 to run. It is unchanged and remains outside this delta's required fixes.

**V41, v40 and v39 stage exactly as before.**

RESULT: V43 READY FOR ORDINARY DEMO OBSERVATIONS AFTER FIXES
RESULT STAGER: DELTA READY