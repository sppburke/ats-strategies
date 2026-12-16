#!/usr/bin/env bash
# Drill copy of rehearsal_fe/box_ps.sh. State output is private evaluator input.
set -uo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
. "$D/transport.sh" || exit 78
f="$1"; to="${2:-60}"; since="${3:-}"
[[ "$since" =~ ^[0-9:T.Z+-]*[a-f0-9]*$ ]] || exit 2
tmp="$(mktemp -d)" || exit 2
trap 'rm -rf "$tmp"' EXIT
file="$tmp/$(basename "$f")"
sed -e "s/__SINCE__/$since/" "$f" > "$file" || exit 2
ps_run "$file" "$to"
