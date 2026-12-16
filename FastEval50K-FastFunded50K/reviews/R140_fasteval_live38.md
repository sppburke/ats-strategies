# FastEval50K v41 — Thirty-eighth live-mode review

**Approve v41 for today's installation.** Every requested R137 correction was applied correctly. I found no new defect requiring a patch before the supervised DEMO calibration.

I worked read-only, offline and without other agents. Compilation, callback simulations and historical replays used anonymous memory. No workspace files were changed.

## 1. Implementation verification

The SHA-256 of `FastEval50K_v41.cs` matches `compile_SHA256SUMS` exactly.

```text
0cee994c9f458e2039ab58d3623876f91ad937e9eecec034aab1ec68478499e5
```

The installed-assembly compilation receipt reports zero errors and zero warnings. Its separate DLL hash is correctly distinguished from the source checksum.

I reconstructed the strategy from v40 and the R137 correction blocks. Every byte below the six-line header matched v41. The supplied diff also matches the actual source differences.

| R137 correction | V41 lines | Disposition |
|---|---:|---|
| §2.1 Repeat reconciliation service and exposure checks | 4402–4406 | Applied correctly |
| §2.2 Learned Market OCO uniqueness and aggregate fill deficit | 566–589 | Applied correctly |
| §2.3 A Independently proven historical averages | 341–348 | Applied correctly |
| §2.3 B Reattachment and independent enrichment | 753–777 | Applied correctly |
| §2.4 Nonblocking idle inventory inspection | 444–533, 2646–2660 | Applied correctly |
| §2.5 A Retain original initial executions and compare fees | 222–224, 474–480 | Applied correctly |
| §2.5 B Recheck initial and retired originals | 408–441 | Applied correctly |
| §2.5 C Authorization and commitment vetoes | 787–791, 2277–2279, 4214–4217 | Applied correctly |
| §2.6 Independent retired averages | 389–396 | Applied correctly |
| §3.3 HIGH Funded fill evidence, identities, target terms and execution ticks | 1075–1076, 1518–1564, 1679–1684, 2398, 2746–2747 | Applied correctly |
| §4.3 Both v41 identifiers | 1232–1234, 3670–3672 | Applied correctly |

All 29 public strategy properties, format 9, namespace, class, state directory, startup policy, two-request FPX ceiling and exhaustion notice remain unchanged.

### Log compatibility

**PASS.** Apart from the two requested build identifier substitutions, no existing log message changed.

The literal count increased from 757 to 763. All six additional occurrences reuse existing text.

| Exact literal | Additional occurrences |
|---|---:|
| `unexplained account history` | 3 |
| `cannot reconcile until connected and flat` | 1 |
| `Profit target` | 2, comparisons only |

I checked the literals, rendered fault messages and build identifier against `evidence_1215/log_grammar.py`. No unintended event candidate, trade form, embedded timestamp or leading `connection` appeared. The existing HOLD wrapper remains intact.

A generated flat-start and calibration log containing 70 lines also passed the grammar after the established DEMO masking. The flat phase produced zero trade-form matches.

## 2. Normal-path safety

**Required fixes — none.**

V41 is at least as safe as v40 on all three requested normal paths. The historical-average corrections make it materially preferable for the calibration.

### Independent qualification

I compiled v41 using Roslyn C# 7.3 with warnings treated as errors and the supplied NinjaTrader substitutes.

| Exercise | Groups | Assertions | Result |
|---|---:|---:|---|
| Ordinary callback suite | 10,741 | 93,277 | PASS |
| Instrumented callback suite | 10,779 | 93,444 | PASS |
| Startup | 72 | 566 | PASS |
| R137 ordinary | 700 | 6,078 | PASS |
| R137 instrumented | 700 | 6,078 | PASS |

The ordinary R122 through R135 regression suites also passed and reproduced their archived v41 logs byte-for-byte. Both complete callback suites retained all 360 permutations and the overnight 3 + 4 + 2 controls.

### Wednesday evening calibration

I additionally exercised 195 cases using the December 16 evening fixture, including three complete rollover, handoff, restart and calibration sequences.

The additional matrix covered the supplied nine-order, five-execution history, synchronous and later callbacks, both protective-report orders, different entry-debit timings, independently represented historical averages, stop fills, target fills and timed exits.

| Outcome | V40 | V41 |
|---|---:|---:|
| Additional cases passed | 131/195 | **195/195** |
| Mixed correct and independently unavailable historical averages | 0/48 | **48/48** |
| Timed FPX after historical execution replacement | 0/16 | **16/16** |

V41 also passed the delayed-fill variant, respecting the ten-minute deadline measured from the accepted execution time.

All normally completed unverified calibrations produced the expected `commission unverified` HOLD and retained the recovery marker through shutdown. No automatic cash confirmation occurred.

The two-request FPX ceiling remains effective at lines 5472–5475. The new historical-original checks preserve supervision of independently established current exposure while withholding disputed accounting.

## 3. `BacktestChain=true`

### Evaluation

**No regression found.** The only changed evaluation-reachable behavior is the DataLoaded build identifier.

I independently regenerated the replay from the local MNQ archive. Baseline, documented extreme, archived queue, maximum cash-only and installation queue all matched v40 byte-for-byte.

| Measure | Each evaluation run |
|---|---:|
| Primary bars | 2,670,437 |
| Trading dates | 1,965 |
| Trades | 3,853 |
| Trade fields changed | **0 / 53,942** |
| Evaluation accounts | 2,368 |
| Passes | 958 |
| Session-end cancellations | 10 |

Common LF-normalized SHA-256:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

### Funded v10

All six independently regenerated trade and payout files matched v40 byte-for-byte.

| Run | Trades | Payouts | Result |
|---|---:|---:|---|
| Strict through September 9, 2020 | 431 | 0 | COMPLETE |
| Strict full range | 432 | 0 | FAILED at September 10, 2020 |
| Diagnostic full range | 3,163 | 45 | COMPLETE with exceptions |

All 37,956 shared trade values and 180 shared payout values matched the supplied v10 references.

The four documented exceptions remain September 10 and 11, 2020, October 23, 2020, and August 29, 2025. Strict full-range completion remains unavailable.

The §3.3 correction intentionally changes settlement when historical evidence is disputed. All 16 adverse R137 funded cases withheld settlement, and all four clean controls succeeded.

### Later batch before real money

- Inconsistent historical inventories, disappearing attachments and provider amendments.
- Multiple fills, multiple protective pairs, partial FPX allocation and competing executions.
- Collection contention, concurrent delivery, reconnect replay and final sampling intervals.
- Stop-touch persistence and split-debit posting sequences.
- Historical evaluation still assumes exactly-once execution delivery, lines 3302–3318. I reproduced duplicate suppression of the trade row.
- Inherited funded synchronous FPX binding refusal, lines 1853–1862 and 2731, remains reproducible.
- Funded target limits can still be off-grid or inconsistent with reserved target ticks under injected contradictory evidence, lines 1506–1516 and 2736–2763. Both builds accepted these cases. All 1,013 reference target exits satisfied their intended price thresholds.

None changes today's normal-path decision.

## 4. Installation decision

| Activity | V41 |
|---|---|
| Evaluation regressions | **YES** |
| Supervised flat-account tests, empty schedule | **YES** |
| First supervised one-micro DEMO calibration | **YES** |
| Prefer v41 over v40 for today's installation | **YES** |

Retain the agreed installation conditions, including independent confirmation of the $50,565.08 baseline, nine historical orders and five executions, flatness, connected services, advancing audits, manual handoff and the December 17 reconciled trading date.

**No scheduled-start exemption.** Lines 5762–5793 and 5866–5871 preserve the first-timer requirement and empty-schedule-only deferral. A scheduled startup that produces a connection HOLD remains disqualified.

The proposed 18:30 Chicago long calibration, one micro, 40/80 ticks, ten-minute hold, `DrillOnly=true`, both verification inputs −1 and `CostPerMicro=2` is approved for the specified supervised DEMO exercise, conditional on successful preceding tests and clean startup. Preserve the automated watch's manual-HOLD-only authority.

This is strategy-code approval for today's simulation. Actual installed-module identity, provider behavior and Windows file-sharing behavior remain installation checks. Real-money approval remains withheld.

RESULT: INSTALL V41 TODAY