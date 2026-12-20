#!/usr/bin/env bash
set -euo pipefail
umask 077
export LC_ALL=C
# The evaluator parses both configuration files as data and holds flock through wake.
case "${1-}" in
  morning|open|midday|close) [[ $# == 1 ]] || exit 2; bound=180 ;;
  evidence)
    [[ $# == 2 && $2 =~ ^(lucid|boxcar|mffu|fundednext)_[ef][1-9][0-9]?$ ]] || exit 2
    bound=30 ;;
  *) exit 2 ;;
esac
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
exec /usr/bin/timeout --kill-after=1s "${bound}s" /usr/bin/python3 -I -B "$here/fleet_eval.py" "$@"
