Implemented Decision A corrections for R134 §§3.1 and 3.8–3.10, including fresh v38/v39 staging, evidence continuity through A13, installation UI safeguards and stricter installer evidence checks.

**Offline verification**
- 54 flat checkpoint cases passed, including 210 dispatch-time veto checks.
- 45 installer test groups and 20 direct stopped-state checks passed.
- All 47 earlier service exit and OFF verdicts matched I118 after one isolated retry.
- All changed legacy verdicts and fixture incompatibilities are documented in [CHANGES.md](CHANGES.md).

**Operational limitation:** A8 and A12 default to supervised owner OFF. Automated OFF requires a cooperating platform interlock, which the supplied builds do not provide. The four machine-only prerequisites remain mandatory in [runbook section A](tools/RUNBOOK_cal.md).

Preserved 19 original files as `.before_i120` backups. No strategy changes, network access or trading-machine contact. Calibration remains outside this round.

IMPLEMENTED