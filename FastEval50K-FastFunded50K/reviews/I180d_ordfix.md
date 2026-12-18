Implemented the FastEval v45 ordinary transition, bounded fee-burst validation in both evaluators, delayed Sunday admission, Monday fallback bindings, runbooks and regression tests.

**All 395 offline checks passed**, including 67 additional checks. The focused regressions reproduced failures against the previous kits. The accepted Dec 17 cash sequence also passed with its original execution timestamps.

- [CHANGES.md](bot/ord_fe/CHANGES.md) — per-file summaries and all 15 verified diffs
- [TEST_RESULTS.txt](bot/ord_fe/TEST_RESULTS.txt) — commands, baseline results and regression comparisons

The supplied `prev/bot` lacked reference dependencies, so the complete baseline used an isolated copy with those dependencies restored.

The actual v45 installation and trading-hours alignment remain unverified offline. FastFunded retains its separate strategy issue. No strategy source changed, and no machine or network was contacted.

IMPLEMENTED