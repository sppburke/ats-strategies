Implemented **FastEval50K v41** in place, applying R137 §§2.1–2.6 and §3.3 HIGH exactly as specified. Startup handling, FPX limits, all 29 properties and the funded MEDIUM behavior remain unchanged.

| Verification | Result |
|---|---|
| R137, each build | 700 groups passed, 6,078 assertions |
| Inherited ordinary callbacks | 10,741 passed |
| Inherited instrumented callbacks | 10,779 passed |
| Overnight 3 + 4 + 2 | 32 groups passed per build |
| Evaluation baseline and extreme | 3,853 trades each, zero changed fields |
| Funded v10 | 3,163 trades and 45 payouts matched with four documented exceptions |
| Log grammar and literal audit | Passed |

All inherited suites passed their expected outcomes. The strict funded replay retained its documented September 10, 2020 failure.

C# 7.3 compilation passed against offline NinjaTrader substitutes with warnings treated as errors. Installed NinjaTrader compilation remains unverified.

**Deliverables**

- [FastEval50K.cs](./FastEval50K.cs)
- [CHANGES.md](./CHANGES.md)
- [SCENARIOS.md](./SCENARIOS.md)
- [ANALYZER.md](./ANALYZER.md)
- [RECOVERY.md](./RECOVERY.md)
- [v41_harness.zip](./v41_harness.zip) — verified from a fresh extraction

**IMPLEMENTED**