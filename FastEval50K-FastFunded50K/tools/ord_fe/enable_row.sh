#!/usr/bin/env bash
# enable_row.sh RUN_FOLDER LOADED_MVID
set -eu
exec /usr/bin/python3 -IB "$(dirname "$0")/controller.py" enable "$@"
