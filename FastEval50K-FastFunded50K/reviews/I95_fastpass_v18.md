Implemented all six R94 corrections in [FastPass50K.cs](FastPass50K.cs). All 28 existing properties remain unchanged, and `CashOnlyEntryPerMicro` defaults to `-1`.

### Verification

| Test | Result |
|---|---:|
| Offline C# 7.3 compilation | 0 errors, 0 warnings |
| Extended callback suite | 2,811 groups, 19,478 checks passed |
| Instrumented suite | 2,849 groups, 19,645 checks passed |
| Original v17 suites | Byte-identical results |
| Overnight 3 + 4 + 2 | 16/16 passed |
| Calibration and cash cases | 480/480 passed |
| Evaluation baseline and three extremes | 3,853 trades each, zero differing fields |

All four evaluation CSVs matched the installed-v3 archive. The existing incomplete-OCO limitation remains.

### Deliverables

- [FastPass50K.cs](FastPass50K.cs)
- [CHANGES.md](CHANGES.md)
- [SCENARIOS.md](SCENARIOS.md)
- [ANALYZER.md](ANALYZER.md)
- [RECOVERY.md](RECOVERY.md)
- [v18_harness.zip](v18_harness.zip)

**V18 SHA-256:** `85f8312117772de38c8941333920f3153d52ce48a2f2cb00044f19d0b155ef9d`

Compilation used the offline simulated services. Installed NT 8.1.9.1 compilation and actual DEMO reconciliation remain unverified. The illustrative fee amounts were not configured as defaults.

IMPLEMENTED