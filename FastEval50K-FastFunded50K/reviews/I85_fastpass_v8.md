Implemented v8 in [FastPass50K.cs](FastPass50K.cs) and created all three reports:

- [CHANGES.md](CHANGES.md) — all 24 requested rows with line references.
- [SCENARIOS.md](SCENARIOS.md) — step-by-step recovery behavior.
- [ANALYZER.md](ANALYZER.md) — historical path audit and regression evidence.

**Offline verification passed:** C# 7.3 compilation against NinjaTrader stand-ins, 241 harness assertions, and identical v7/v8 synthetic CSVs across 9,812 trades and 61 payouts.

Compilation against installed NT 8.1.9.1 assemblies, the original 3,853-trade regression, and real adapter drills remain unverified.

Two conservative decisions are documented. Drills take priority over simultaneous primary signals, and trades closing across multiple trading dates retain HOLD when intervening cash balances cannot be established.

IMPLEMENTED