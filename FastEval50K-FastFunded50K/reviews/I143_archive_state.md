Implemented all four deliverables in `archive/`.

- PowerShell archive mover with exclusive lock checks, guard checks, and filename-safe output.
- Masked Bash wrapper with fresh shutdown verification, strategy-row inspection, and step 12 confirmation.
- Runbook covering Thursday’s upgrade and manual rollback.
- **22 offline tests passed**, plus ShellCheck and Bash syntax checks.

The maximum encoded PowerShell payload is 6,928 characters, below the 8,100-character limit.

No network access, remote execution, or actual state changes occurred. The runbook documents recovery from a partial move.

IMPLEMENTED