#!/usr/bin/env bash
# Run a Python job inside codexops's desktop session on a7-max and print its output: job.sh <script.py> [wait_seconds]
set -euo pipefail
S="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WS="$(cd "$S/../.." && pwd)"
TMP_DIR="$WS/.build/tmp"
mkdir -p "$TMP_DIR"
name="j$(date +%H%M%S)_${RANDOM}_$(basename "$1" .py)"
wait="${2:-600}"
WAIT_PS="$TMP_DIR/.wait_${name}.ps1"
trap 'rm -f "$WAIT_PS"' EXIT
"$S/put.sh" "$1" "C:/ats/staging_${name}.py" >/dev/null
cat > "$WAIT_PS" <<PS
\$ErrorActionPreference = 'Stop'
Move-Item -Force "C:\\ats\\staging_${name}.py" "C:\\ats\\inbox\\${name}.py"
\$deadline = (Get-Date).AddSeconds(${wait})
while (-not (Test-Path "C:\\ats\\outbox\\${name}.done")) { if ((Get-Date) -gt \$deadline) { "[job.sh] still running after ${wait} s: ${name}"; exit 3 }; Start-Sleep -Milliseconds 500 }
Get-Content "C:\\ats\\outbox\\${name}.log" -Raw
"[exit " + (Get-Content "C:\\ats\\outbox\\${name}.done") + "]"
PS
A7_TIMEOUT=$((wait + 60)) "$S/run.sh" "$WAIT_PS" 2>&1 | grep -v "CLIXML\|<Objs" || true
