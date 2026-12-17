#!/usr/bin/env bash
# Deliberate session step only. Never disable a row as part of removal.
exec python3 -IB "$(dirname -- "$0")/session_fe.py" remove "$@"
