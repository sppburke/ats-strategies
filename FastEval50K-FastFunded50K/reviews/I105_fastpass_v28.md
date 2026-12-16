Implemented v28 in [FastPass50K.cs](FastPass50K.cs). All seven R104 corrections fit as written. Added the requested build identification at DataLoaded and live startup. The FPX limit, exhaustion notice, 29 public settings and format 9 remain unchanged.

### Verification

| Test | Result |
|---|---:|
| R104 disputed decisions withheld | 368/368 |
| Delayed-entry markers retained | 32/32 |
| Clean and recovery controls | 104/104 |
| Extended ordinary suite | 8,445 groups passed |
| Extended instrumented suite | 8,483 groups passed |
| Supplemental groups | 33/33 |
| Overnight 3 + 4 + 2 | 32/32 per build |
| Evaluation baseline and four extremes | 3,853 rows each, zero differences |

All inherited v27 callback logs matched byte for byte. Offline C# 7.3 compilation passed with warnings treated as errors.

**Installed NinjaTrader compilation and operational qualification remain outstanding.** The existing compiler receipt covers v27 only.

### Deliverables

- [FastPass50K.cs](FastPass50K.cs)
- [CHANGES.md](CHANGES.md)
- [SCENARIOS.md](SCENARIOS.md)
- [ANALYZER.md](ANALYZER.md)
- [RECOVERY.md](RECOVERY.md)
- [v28_harness.zip](v28_harness.zip) — extended harness and verified receipts

**IMPLEMENTED**