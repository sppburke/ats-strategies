#!/usr/bin/env bash
set -euo pipefail
set -C
umask 077
export TZ=America/Chicago
D=$(cd -- "$(dirname -- "$0")" && pwd)
[[ ${1:-} == "$(date +%F)" && $(date +%u) -le 5 && -s "$D/$1/target.env" ]]
while [[ 10#$(date +%H%M%S) -lt 160015 ]]; do sleep 1; done
exec bash "$D/install_next.sh" "$@" > "$D/$1/install_$(date +%H%M%S%N).log" 2>&1
