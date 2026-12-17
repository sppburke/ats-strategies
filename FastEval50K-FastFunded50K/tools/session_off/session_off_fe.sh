#!/usr/bin/env bash
# Deliberate session step only. Arguments are the evidence directory and a private receipt tag.
exec python3 -IB "$(dirname -- "$0")/session_fe.py" off "$@"
