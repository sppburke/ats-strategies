#!/usr/bin/env bash
# Download from a7-max: get.sh <remote-windows-path> <local>
set -euo pipefail
printf 'get "/%s" "%s"\n' "$1" "$2" | timeout 300 sftp -6 -o BatchMode=yes -o ConnectTimeout=15 -i ~/.ssh/id_ed25519_codex_nt8_windows \
  -o UserKnownHostsFile=~/.ssh/known_hosts_a7_max -q -b - codexops@a7-max
