Implemented v9 in place in [FastPass50K.cs](FastPass50K.cs), preserving the untouched v8 copy.

Completed all three reports.

- [CHANGES.md](CHANGES.md) — all 18 R85 findings, new properties and v9 line numbers.
- [SCENARIOS.md](SCENARIOS.md) — failure sequences and harness outcomes.
- [ANALYZER.md](ANALYZER.md) — historical invariance and funded changes.

**Offline verification passed.**

| Check | Result |
|---|---|
| R85 adversarial cases | 13/13 |
| Harness assertions, including reconstructed v8 cases | 2,069/2,069 |
| OCO callback permutations | 360/360 |
| Synthetic trade and payout comparisons | 9,371 trades and 400 payouts identical |
| C# 7.3 compilation against NT stand-ins | Passed |

Two additional safety settings are documented. `VerifiedRoundTurn` defaults to unknown, requiring reconciliation after the first filled trade. `FundedEndDate` defaults to empty, withholding final-session payout without explicit completion evidence.

The installed NT 8.1.9.1 compilation and original 3,853-trade regression remain externally unverified. No network or other agents were used.

IMPLEMENTED