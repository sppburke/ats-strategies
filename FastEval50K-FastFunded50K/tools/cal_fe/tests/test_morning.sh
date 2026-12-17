#!/usr/bin/env bash
# The 16 original scenarios with full state, four-tab account views and CAL evidence.
exec python3 -B "$(dirname -- "$0")/morning_cases.py" -v
