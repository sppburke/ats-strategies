#!/usr/bin/env bash
# Upload files to a7-max: put.sh <local> <remote-windows-path like C:/ats/x.py> [<local> <remote> ...]
set -euo pipefail
batch=""
while (($# >= 2)); do batch+="put \"$1\" \"/${2}\""$'\n'; shift 2; done
printf '%s' "$batch" | timeout 120 sftp -6 -o BatchMode=yes -o ConnectTimeout=15 -i ~/.ssh/id_ed25519_codex_nt8_windows \
  -o UserKnownHostsFile=~/.ssh/known_hosts_a7_max -q -b - codexops@a7-max
