#!/usr/bin/env bash
# The service PID is the foreground clock. Never restart a phase in Bash.
set -euo pipefail
umask 077
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1
H=$(cd -- "$(dirname -- "$0")" && pwd)
exec python3 -B "$H/cal_service.py" "$@"
