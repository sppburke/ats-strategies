#!/usr/bin/env bash
# RUN_FOLDER TAG [FULL_RUN_ID]  Ordinary requires the ID. CAL and drills also bind to state.json.
# Deliberate session step only. Never disable a row as part of removal.
exec python3 -IB "$(dirname -- "$0")/session_fe.py" remove "$@"
