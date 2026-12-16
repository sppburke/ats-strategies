#!/usr/bin/env bash
# reconcile.sh ORD RUN_FOLDER YYYY-MM-DD -- only the day's scheduled final check, same once-only claim.
set -eu
[[ $# == 3 && $1 == ORD ]] || exit 2
exec /usr/bin/python3 -IB "$(dirname "$0")/controller.py" reconcile "$2" "$3"
