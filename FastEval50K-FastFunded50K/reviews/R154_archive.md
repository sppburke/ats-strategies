**Four fixes are required before using `v43_1216`.** Each has a concrete failure case.

### Required fixes

1. **Reject additional unverified logs.** [Mover, lines 18–31](archive/archive_state_fe.ps1#L18). One numbered record with a stopped log and a second log containing an unstopped run passes the checks. Both logs move. I reproduced acceptance of additional numbered, unnumbered and hidden logs. Require exactly one matching `^DEMO\d*\.log$` in `$f`, belonging to `$stem`.

2. **Close the path and link gaps.** [Mover, lines 8–20](archive/archive_state_fe.ps1#L8). A hard-linked file passes the attribute check. Also, redirected Documents can make PowerShell archive a different folder from the one step 12 checks. Step 12 reports zero for a missing folder. Require the two Documents paths to agree, check Documents itself for reparse points, and reject hard links. Apply the path and link checks before the state read as well, since it follows links.

3. **Reject contradictory state reads.** [Wrapper, lines 93–101](archive/archive_state_fe.sh#L93). I reproduced acceptance of a valid read followed by a STOP line, conflicting log counts, or conflicting heartbeat run IDs. `runs_check.py` retains the first occurrence of each field. Reject unexpected output and duplicate verification fields, require exactly one empty `log.since=`, and validate the run summary against its preceding run reports.

4. **Tighten both output parsers.** [Wrapper, lines 46–58 and 116–121](archive/archive_state_fe.sh#L46). The wrapper accepts arbitrary predecessor inventory text after `FastPass50K: ` and accepts a mover claiming one archived file without any extension counts. Require the actual masked inventory format ending in a numeric size and `bytes`. Require ordered, unique extension counts including `.txt`, `.log`, `.lock`, with their subtotal no greater than the archived total. Unknown suffixes make equality unnecessary.

### Confirmed

- The actual cut-down grid reader and step 12 produced accepted normal output under offline fixtures. Enabled, unidentified enabled, and unreadable checkbox cases were refused.
- All 92 guard boundary checks passed, including look-ahead. Lock, freshness and digest checks look sound.
- Moves are non-atomic. Failure stops confirmation. The runbook’s manual undo is sound for an idle machine with collision checks completed before restoration.
- Privacy filtering, job timeout headers and encoded sizes passed inspection. Maximum mover size was 6,928 characters and the state reader was 7,920.
- Bash syntax, ShellCheck and PowerShell parsing passed. I reviewed the 22-test suite but could not execute it because automatic approval for its temporary writes failed without a stated reason. I ran the targeted checks in memory.

No files were changed, and no network or remote machine was used. Add regression cases for the four findings and confirm them with the existing suite. No second review is needed.

RESULT: ARCHIVE READY AFTER FIXES