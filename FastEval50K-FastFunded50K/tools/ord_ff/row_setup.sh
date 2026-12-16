#!/usr/bin/env bash
# row_setup.sh RUN_FOLDER ACCOUNT START_BALANCE MAX_MICROS VERIFIED_ROUND_TURN CASH_ONLY_ENTRY_PER_MICRO COST_PER_MICRO
set -eu
exec /usr/bin/python3 -IB "$(dirname "$0")/controller.py" setup "$@"
