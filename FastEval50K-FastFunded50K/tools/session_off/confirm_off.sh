#!/usr/bin/env bash
# Final verdict from the two already masked, independently guarded job receipts.
# No box access or receipt writes here.
set -euo pipefail
grep -Fxq 'DEMO final observed state: False' "$2"
grep -Fxq 'enabled accounts: []' "$2"
grep '^INSPECTION OK:' "$3"
printf 'ROW OFF: %s\n' "$1"
