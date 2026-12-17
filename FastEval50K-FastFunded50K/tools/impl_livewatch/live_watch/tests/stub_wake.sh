#!/usr/bin/env bash
# Offline stub wake.sh for live_watch tests. Never touches real findings directory.
set -euo pipefail
kind=${1:?kind}
shift
log_file=${STUB_WAKE_LOG:?STUB_WAKE_LOG must be set in tests}
printf '%s\t%s\n' "$kind" "$*" >> "$log_file"
# Echo a line just like real wake.sh does, verifying live_check.sh suppresses it from stdout
echo "wrote stub_finding_${kind}"
