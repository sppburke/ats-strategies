#!/usr/bin/env bash
# B7 only observes and reconciles. 0 accepted, 2 deferred, 1 failed.
exec python3 -IB "$(dirname -- "$0")/morning.py" "$@"
