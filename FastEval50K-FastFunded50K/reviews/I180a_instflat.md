Implemented the requested I179 changes in the local kits, including the v44 archive gate, retained-state v45 installer, and Sunday recovered-flat qualification.

**All 274 offline checks passed**, plus the separate shell receipt check. The new regressions fail against the previous implementations. All 254 original checks passed in a temporary baseline with missing dependencies and fixtures restored.

- [CHANGES.md](CHANGES.md) — per-file summaries and complete diffs
- [TEST_RESULTS.txt](TEST_RESULTS.txt) — commands, before/after totals and verification details

**Deployment remains gated.** Both Thursday Analyzer CSVs are absent from this workspace, so archive creation and seed retirement were tested in temporary copies only. The original seeds remain intact. The V45 pin is intentionally invalid pending review. I selected a 20-minute installation reserve.

The Thursday helper and checklist remain unchanged. No network access, machine contact, deployment, swap or live PowerShell execution occurred.

IMPLEMENTED