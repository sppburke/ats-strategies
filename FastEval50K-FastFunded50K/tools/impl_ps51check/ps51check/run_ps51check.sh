#!/usr/bin/env bash
# The session entry point. No paths, proofs or command text from the caller.
set +x
set -uo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd -P) || exit 1
exec python3 -IB "$here/check.py" "$@"
