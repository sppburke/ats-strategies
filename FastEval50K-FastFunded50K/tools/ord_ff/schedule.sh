#!/usr/bin/env bash
# schedule.sh RUN_FOLDER WEEK_FILE
set -eu
exec /usr/bin/python3 -IB "$(dirname "$0")/controller.py" schedule "$@"
