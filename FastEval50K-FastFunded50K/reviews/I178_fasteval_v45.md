**FastEval50K v45 is complete and verified offline.**

- [FastEval50K.cs](FastEval50K.cs)
- [CHANGES.md](CHANGES.md)
- [SCENARIOS.md](SCENARIOS.md)
- [v45_harness.zip](v45_harness.zip)

The burst window is **5 ms inclusive**, measured from the first debit on each side.

| Verification | Result |
|---|---|
| Exact 17 Dec replay | Committed at 50542.70 |
| Target, timed and slot-end exits | Passed |
| New scenarios | 49/49 passed |
| Adverse cash scenarios | v44 outcomes preserved |
| Evaluation regressions | 3,853 trades per configuration, zero differences |
| Funded v10 | All six files byte-identical |
| Log-text audit | Only two required build labels changed |

### Calibration evidence for v45

Calibration and DrillOnly logic remain unchanged. Record format 9 is byte-identical. The 17 Dec calibration evidence retains its meaning.

The clean offline rebuild and ZIP integrity audit passed. No installation or network access occurred.

IMPLEMENTED