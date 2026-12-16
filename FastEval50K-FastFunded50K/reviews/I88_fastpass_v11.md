Implemented v11 in [FastPass50K.cs](FastPass50K.cs), preserving the untouched v10 source and all 27 existing property defaults and ordering.

- [CHANGES.md](CHANGES.md) — R87 fixes with v11 line references.
- [SCENARIOS.md](SCENARIOS.md) — failure sequences and regression results.
- [ANALYZER.md](ANALYZER.md) — evaluation audit and funded parity instructions.

**Offline verification passed.**

| Check | Result |
|---|---|
| C# 7.3 compilation against NT stand-ins | 0 errors, 0 warnings |
| Evaluation baseline and extreme settings | 3,853 trades, exact CSV matches |
| v11 callback harness | 5,347 checks passed |
| Stable-bracket permutations | 360 passed |
| Funded diagnostic parity | All four presets matched |

Strict funded replay correctly stopped on September 10, 2020. The four-date diagnostic replay passed.

The original temporary v10 harness was unavailable, so I reconstructed its documented regressions and ran them against both versions. Installed NinjaTrader compilation and actual Analyzer execution remain unverified. Funded qualification remains open.

**IMPLEMENTED**