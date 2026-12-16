You are reviewing a small change to an already-approved tool set: the installation and flat-test tools for the next build of a
NinjaTrader 8 strategy. Your current folder is a copy prepared for you; read anything in it. Do not modify anything, do not start
other agents, do not use the network.

Context: the tools run on the owner's own Windows machine against NinjaTrader's simulated DEMO account (no real money, no broker,
no third-party system): PowerShell over ssh and desktop-UI automation jobs for NinjaTrader's own windows.

## What you are given

- `approved/`: the tool set approved by review R127 (`reviews/R127_fastpass_tools41.md`: "TOOLS READY", "Required fixes: None")
  for Wednesday 16 Dec (install of build v33 of class `FastPass50K`, flat tests A2-A13).
- `impl/`: the new set made from it by an implementer (brief `impl/BRIEF_I122.md`, report `impl/I122_report.md`, notes
  `impl/DELTA.md`, folders `impl/install_fe/` and `impl/rehearsal_fe/`, the normalization script and test results).
- The owner's decision (16 Dec, verbatim): "Approved tools + small change (Recommended)": the next installation reuses the
  R127-approved tools with only the rename (FastPass50K -> FastEval50K) and the old-to-new class switch, reviewed as a small delta.
- Sources for the names: `src/FastPass50K_v33.cs` (old class) and `src/FastEval50K_v39.cs` (new class; v40 keeps the names).
- Earlier reviews for reference: R123, R125, R127 (tools), R128 1.4, R129 1 (a check of an earlier rename), R135 4.1 (flat-account
  qualification of the new class), R136 (a rejected, larger redesign of these tools; its findings about mechanisms that this delta
  does not contain do not apply).

## What to decide

1. Is the change limited to the rename, the class switch, the build pin and the launcher (brief rules a-e)? Verify independently:
   diff every new file against its approved original (run the implementer's `normalize_check.py` and also check its mapping;
   look for any behaviour change hidden in a rename hunk, any reference to the old name that now selects the wrong class or folder,
   any new-name reference that should have stayed historical, and any approved file the runbook needs that is missing).
2. Is the class switch correct and safe for the new build's installation and flat tests on DEMO: the old class's row absent and its
   runs stopped before the install (external confirmation of cross-class exclusivity, R135 4.1), the new file placed beside the
   preserved old one, the compiled module, namespace, class, name and new state folder confirmed, the new state folder fresh, the
   old folder untouched, the stager's pins and refusals, and the predecessor check (A0a) against the read taken after Wednesday's
   sequence?
3. Do the tests show the approved behaviour preserved under the new names, and do the switch cases behave as intended? Re-run them.
4. The runbook and checklist for the new build (sections A and A-abort only; the calibration has its own runbook and is not part
   of this review): consistent with the tools and with the approved v17 procedure?

Scope: report defects that this change introduces or makes worse. Pre-existing behaviour of the approved set is out of scope
unless the rename or the switch changes its effect; list such observations separately as notes, not as required fixes.

## Report

Sections: 1 Scope check (the diff), 2 Class switch, 3 Tests, 4 Runbook and checklist, 5 Required fixes (each: file:line, the
smallest fix), 6 Notes. End with exactly one line: `RESULT: DELTA READY` (no required fixes) or `RESULT: DELTA READY AFTER FIXES`
(only small, local fixes that need no new review) or `RESULT: NOT READY`.
