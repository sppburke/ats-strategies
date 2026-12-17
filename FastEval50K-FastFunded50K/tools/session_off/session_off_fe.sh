#!/usr/bin/env bash
# RUN_FOLDER TAG [FULL_RUN_ID]  Ordinary requires the ID. CAL and drills also bind to state.json.
# Deliberate session step only. Arguments are the evidence directory and a private receipt tag.
exec python3 -IB "$(dirname -- "$0")/session_fe.py" off "$@"
