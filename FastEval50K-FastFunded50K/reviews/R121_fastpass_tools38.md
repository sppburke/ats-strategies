**Diagnosis supported.** The evidence establishes distinct loaded and disk MVIDs. In-memory compilation is plausible but not independently proven. The unique v31 build name, verified source hash and unchanged DLL support using the original loaded MVID for tonight’s DEMO qualification.

**One outcome-changing defect**

- **MEDIUM — `RUNBOOK_1215_evening.md:25`, `state_eval.py:40,299`.** A1 still explicitly requires the disk MVID, and the evaluator’s help directs operators to it. Following those instructions rejects valid runs. Replace those references with `10_loaded_mvid.txt`. Keep the original `86c158b4-3d68-4999-ad23-4f13cb25cee2` fixed throughout A1/A4/A11. Never reseed on mismatch.

**Tonight’s decision**

- **Installation acceptable.** The resumed run completed at 16:18:28 CT. Both attempts matched the original loaded ID, passed metadata and produced byte-identical CSVs. All 114 reconciliation checks passed, and both v3 files were moved aside.
- **Flat tests remain acceptable** after the instruction correction. Offline A4/A11 tests passed with the loaded ID and rejected the disk ID and a one-digit mismatch.

No installation rerun required.

RESULT: ACCEPTED AFTER FIXES