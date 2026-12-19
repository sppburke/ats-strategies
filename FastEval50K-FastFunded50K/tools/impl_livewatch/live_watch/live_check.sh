#!/usr/bin/env bash
# live_check.sh <slot|morning> <bot>
# live_check.sh evidence FastEval50K  (on demand only, no wake, lock or cache)
# Read-only live VPS check via restricted SSH (BatchMode + pinned known_hosts from live.env),
# piped into live_eval.py. Saves evidence privately outside any repository, prints only the
# sanitized status line (plus shortened-day reminder when due), and notifies the session via wake.sh.
# Never switches anything off, never submits/cancels orders, never writes on the VPS, no desktop popups.
set -uo pipefail
umask 077

KIT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
SLOT=${1:-}
BOT=${2:-}

case "$SLOT" in
  morning|night|open|midday|close) ;;
  evidence)
    [[ "$BOT" == FastEval50K && $# == 2 ]] || exit 2
    # Bound the whole read, including config, SSH and evaluation, in a single
    # process group. Only the timed child sources this file.
    if [[ "$0" == "${BASH_SOURCE[0]}" ]]; then
      result=$({ /usr/bin/timeout --signal=KILL 30s /bin/bash -c \
        'source "$1" evidence FastEval50K' _ "$KIT_DIR/live_check.sh" </dev/null; } 2>/dev/null)
      rc=$?
      if (( rc > 1 )) || [[ -z "$result" ]]; then
        echo "LIVE ATTENTION FastEval50K evidence: evidence unavailable"
        exit 1
      fi
      printf '%s\n' "$result"
      exit "$rc"
    fi
    ;;
  *) echo "usage: live_check.sh <morning|night|open|midday|close> <FastEval50K|FastFunded50K>" >&2; exit 2 ;;
esac
case "$BOT" in
  FastEval50K|FastFunded50K) ;;
  *) echo "usage: live_check.sh <morning|night|open|midday|close> <FastEval50K|FastFunded50K>" >&2; exit 2 ;;
esac

# Overridable paths for offline stub testing (env takes precedence over defaults)
ENV_FILE=${LIVE_ENV:-${XDG_CONFIG_HOME:-$HOME/.config}/live_watch/live.env}
SSH_BIN_OVERRIDE=${LIVE_SSH_BIN:-}
WAKE_BIN_OVERRIDE=${LIVE_WAKE_BIN:-}
PYTHON_BIN=${LIVE_PYTHON_BIN:-/usr/bin/python3}

# Safe defaults (overridden by live.env; never sourced as shell code)
LIVE_SSH_HOST=""
LIVE_SSH_USER=""
LIVE_SSH_PORT="22"
LIVE_SSH_KEY=""
LIVE_KNOWN_HOSTS=""
LIVE_RUN_DIR=""
LIVE_SSH_TIMEOUT="30"
LIVE_SHORTENED_FILE="$KIT_DIR/shortened.txt"
LIVE_EXPECTED_START_BALANCE=""
LIVE_EXPECTED_VERIFIED_FEE=""
LIVE_EXPECTED_COST_PER_MICRO="2.0"
LIVE_EXPECTED_MAX_MICROS=""
LIVE_EXPECTED_BUILD=""
LIVE_EXPECTED_MVID=""
LIVE_EXPECTED_SOURCE_SHA256=""
LIVE_EXPECTED_DLL_SHA256=""
LIVE_EXPECTED_STATUS=""
LIVE_EXPECTED_HOLD=""
LIVE_EXPECTED_ABANDON_ROOM=""
LIVE_EXPECTED_ABANDON_ROOM_SET=0
LIVE_STAGE2_REOPEN_CT=""
LIVE_STAGE2_REOPEN_CT_SET=0
LIVE_MAX_HB_AGE="30"
LIVE_SSH_BIN_CFG=""
LIVE_WAKE_BIN_CFG=""

wake_notify() {
  local msg="$1"
  local logf="${2:-/dev/null}"
  local wake_bin="${WAKE_BIN_OVERRIDE:-${LIVE_WAKE_BIN_CFG:-/mnt/data/orderflox-research/box/wake.sh}}"
  if [[ -x "$wake_bin" || -f "$wake_bin" ]]; then
    /bin/bash "$wake_bin" live "$msg" > "$logf" 2>&1
    return $?
  fi
  return 1
}

fail_early() {
  local reason="$1"
  local line="LIVE ATTENTION ${BOT} ${SLOT}: ${reason}"
  printf '%s\n' "$line"
  [[ "$SLOT" == evidence ]] || wake_notify "$line" "/dev/null" || true
  exit 1
}

# Parse live.env strictly as KEY=VALUE (never execute shell code)
if [[ ! -f "$ENV_FILE" || ! -r "$ENV_FILE" ]]; then
  fail_early "config missing"
fi

while IFS= read -r raw_line || [[ -n "$raw_line" ]]; do
  raw_line=${raw_line%$'\r'}
  # Skip blank lines and comments
  [[ "$raw_line" =~ ^[[:space:]]*($|#) ]] && continue
  if [[ ! "$raw_line" =~ ^([A-Z0-9_]+)=(.*)$ ]]; then
    fail_early "config invalid"
  fi
  key=${BASH_REMATCH[1]}
  val=${BASH_REMATCH[2]}
  # Strip matching optional double/single quotes around value
  if [[ "$val" =~ ^\"(.*)\"$ ]]; then
    val=${BASH_REMATCH[1]}
  elif [[ "$val" =~ ^\'(.*)\'$ ]]; then
    val=${BASH_REMATCH[1]}
  fi
  case "$key" in
    LIVE_SSH_HOST) LIVE_SSH_HOST=$val ;;
    LIVE_SSH_USER) LIVE_SSH_USER=$val ;;
    LIVE_SSH_PORT) LIVE_SSH_PORT=$val ;;
    LIVE_SSH_KEY) LIVE_SSH_KEY=$val ;;
    LIVE_KNOWN_HOSTS) LIVE_KNOWN_HOSTS=$val ;;
    LIVE_RUN_DIR) LIVE_RUN_DIR=$val ;;
    LIVE_SSH_TIMEOUT) LIVE_SSH_TIMEOUT=$val ;;
    LIVE_SHORTENED_FILE) LIVE_SHORTENED_FILE=$val ;;
    LIVE_EXPECTED_START_BALANCE) LIVE_EXPECTED_START_BALANCE=$val ;;
    LIVE_EXPECTED_VERIFIED_FEE) LIVE_EXPECTED_VERIFIED_FEE=$val ;;
    LIVE_EXPECTED_COST_PER_MICRO) LIVE_EXPECTED_COST_PER_MICRO=$val ;;
    LIVE_EXPECTED_MAX_MICROS) LIVE_EXPECTED_MAX_MICROS=$val ;;
    LIVE_EXPECTED_BUILD) LIVE_EXPECTED_BUILD=$val ;;
    LIVE_EXPECTED_MVID) LIVE_EXPECTED_MVID=$val ;;
    LIVE_EXPECTED_SOURCE_SHA256) LIVE_EXPECTED_SOURCE_SHA256=$val ;;
    LIVE_EXPECTED_DLL_SHA256) LIVE_EXPECTED_DLL_SHA256=$val ;;
    LIVE_EXPECTED_STATUS) LIVE_EXPECTED_STATUS=$val ;;
    LIVE_EXPECTED_HOLD) LIVE_EXPECTED_HOLD=$val ;;
    LIVE_EXPECTED_ABANDON_ROOM) LIVE_EXPECTED_ABANDON_ROOM=$val; LIVE_EXPECTED_ABANDON_ROOM_SET=1 ;;
    LIVE_STAGE2_REOPEN_CT) LIVE_STAGE2_REOPEN_CT=$val; LIVE_STAGE2_REOPEN_CT_SET=1 ;;
    LIVE_MAX_HB_AGE) LIVE_MAX_HB_AGE=$val ;;
    LIVE_SSH_BIN) LIVE_SSH_BIN_CFG=$val ;;
    LIVE_WAKE_BIN) LIVE_WAKE_BIN_CFG=$val ;;
    *) fail_early "config invalid" ;;
  esac
done < "$ENV_FILE"

SSH_BIN=${SSH_BIN_OVERRIDE:-${LIVE_SSH_BIN_CFG:-/usr/bin/ssh}}

# Validate mandatory config fail-closed
[[ "$LIVE_SSH_HOST" =~ ^[A-Za-z0-9][A-Za-z0-9._:-]*$ ]] || fail_early "config invalid"
[[ "$LIVE_SSH_USER" =~ ^[A-Za-z0-9._-]+$ ]] || fail_early "config invalid"
[[ "$LIVE_SSH_PORT" =~ ^[0-9]+$ ]] && (( LIVE_SSH_PORT >= 1 && LIVE_SSH_PORT <= 65535 )) || fail_early "config invalid"
[[ "$LIVE_SSH_TIMEOUT" =~ ^[0-9]+$ ]] && (( LIVE_SSH_TIMEOUT >= 5 && LIVE_SSH_TIMEOUT <= 120 )) || fail_early "config invalid"
[[ "$LIVE_SSH_KEY" = /* && -f "$LIVE_SSH_KEY" && -r "$LIVE_SSH_KEY" ]] || fail_early "config invalid"
[[ "$LIVE_KNOWN_HOSTS" = /* && -s "$LIVE_KNOWN_HOSTS" && -r "$LIVE_KNOWN_HOSTS" ]] || fail_early "config invalid"
[[ "$LIVE_RUN_DIR" = /* ]] || fail_early "config invalid"
if (( LIVE_EXPECTED_ABANDON_ROOM_SET )); then
  [[ "$LIVE_EXPECTED_ABANDON_ROOM" =~ ^[0-9]+(\.[0-9]+)?$ ]] || fail_early "config invalid"
fi
if (( LIVE_STAGE2_REOPEN_CT_SET )); then
  [[ "$LIVE_STAGE2_REOPEN_CT" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2})?$ ]] || fail_early "config invalid"
fi

# Ensure LIVE_RUN_DIR is strictly outside any git repository
check_dir="$LIVE_RUN_DIR"
while :; do
  if [[ -e "$check_dir/.git" ]]; then
    fail_early "run dir inside repository"
  fi
  parent=$(dirname "$check_dir")
  [[ "$parent" = "$check_dir" ]] && break
  check_dir="$parent"
done

BOT_RUN_DIR="$LIVE_RUN_DIR/$BOT"
if [[ "$SLOT" == evidence ]]; then
  CHECK_ROOT="$BOT_RUN_DIR/on-demand"
  mkdir -p -m 700 "$CHECK_ROOT" 2>/dev/null || fail_early "evidence unavailable"
  # The outer deadline already covers SSH. Don't create a nested timeout group.
  SSH_PREFIX=()
else
  CHECK_ROOT="$BOT_RUN_DIR/checks"
  mkdir -p -m 700 "$CHECK_ROOT" 2>/dev/null || fail_early "evidence unavailable"
  { exec 9> "$BOT_RUN_DIR/.lock"; } 2>/dev/null || fail_early "evidence unavailable"
  flock -w 30 9 || fail_early "check lock busy"
  SSH_PREFIX=(timeout "$((LIVE_SSH_TIMEOUT + 45))")
fi

STAMP=$(TZ=America/Chicago date '+%Y%m%d_%H%M%S')
CHECK_DIR="$CHECK_ROOT/${STAMP}_${SLOT}_$$"
mkdir -m 700 "$CHECK_DIR" 2>/dev/null || fail_early "evidence unavailable"
RAW_OUT="$CHECK_DIR/state_read.txt"
SSH_ERR="$CHECK_DIR/ssh_stderr.log"
WAKE_LOG="$CHECK_DIR/wake.log"
{ exec 7> "$RAW_OUT" 8> "$SSH_ERR"; } 2>/dev/null || fail_early "evidence unavailable"

# Determine incremental line offset from persisted state.json (0 on fresh run)
SINCE_LINE=0
if [[ "$SLOT" != evidence && -f "$BOT_RUN_DIR/state.json" && -f "$BOT_RUN_DIR/masked_log.txt" ]]; then
  PARSED_OFFSET=$("$PYTHON_BIN" -IB - "$BOT_RUN_DIR/state.json" <<'PY' 2>/dev/null || echo 0
import json, sys
try:
    d = json.loads(open(sys.argv[1], encoding="utf-8").read())
    n = int(d.get("log_lines", 0))
    print(n if 0 <= n <= 99999999 else 0)
except Exception:
    print(0)
PY
)
  if [[ "$PARSED_OFFSET" =~ ^(0|[1-9][0-9]{0,7})$ ]]; then
    SINCE_LINE="$PARSED_OFFSET"
  fi
fi

if [[ "$SINCE_LINE" == "0" ]]; then
  REMOTE_CMD="state ${BOT}"
else
  REMOTE_CMD="state ${BOT} ${SINCE_LINE}"
fi

# Strictly read-only, BatchMode, pinned known_hosts SSH invocation
set +e
"${SSH_PREFIX[@]}" "$SSH_BIN" \
  -o BatchMode=yes \
  -o StrictHostKeyChecking=yes \
  -o "UserKnownHostsFile=${LIVE_KNOWN_HOSTS}" \
  -o GlobalKnownHostsFile=/dev/null \
  -o IdentitiesOnly=yes \
  -o PasswordAuthentication=no \
  -o KbdInteractiveAuthentication=no \
  -o ForwardAgent=no \
  -o ForwardX11=no \
  -o ClearAllForwardings=yes \
  -o RequestTTY=no \
  -o "ConnectTimeout=${LIVE_SSH_TIMEOUT}" \
  -o ServerAliveInterval=15 \
  -o ServerAliveCountMax=3 \
  -i "$LIVE_SSH_KEY" \
  -p "$LIVE_SSH_PORT" \
  -- "${LIVE_SSH_USER}@${LIVE_SSH_HOST}" \
  "$REMOTE_CMD" >&7 2>&8
SSH_RC=$?
exec 7>&- 8>&-
set -e

EVAL_ARGS=(
  --bot "$BOT"
  --slot "$SLOT"
  --evidence-dir "$CHECK_DIR"
  --shortened-file "$LIVE_SHORTENED_FILE"
  --ssh-rc "$SSH_RC"
  --max-hb-age "$LIVE_MAX_HB_AGE"
  --expected-cost-per-micro "$LIVE_EXPECTED_COST_PER_MICRO"
)
[[ "$SLOT" == evidence ]] || EVAL_ARGS+=(--run-dir "$BOT_RUN_DIR")
[[ -n "$LIVE_EXPECTED_START_BALANCE" ]] && EVAL_ARGS+=(--expected-start-balance "$LIVE_EXPECTED_START_BALANCE")
[[ -n "$LIVE_EXPECTED_VERIFIED_FEE" ]] && EVAL_ARGS+=(--expected-verified-fee "$LIVE_EXPECTED_VERIFIED_FEE")
[[ -n "$LIVE_EXPECTED_MAX_MICROS" ]] && EVAL_ARGS+=(--expected-max-micros "$LIVE_EXPECTED_MAX_MICROS")
[[ -n "$LIVE_EXPECTED_BUILD" ]] && EVAL_ARGS+=(--expected-build "$LIVE_EXPECTED_BUILD")
[[ -n "$LIVE_EXPECTED_MVID" ]] && EVAL_ARGS+=(--expected-mvid "$LIVE_EXPECTED_MVID")
[[ -n "$LIVE_EXPECTED_SOURCE_SHA256" ]] && EVAL_ARGS+=(--expected-source-sha256 "$LIVE_EXPECTED_SOURCE_SHA256")
[[ -n "$LIVE_EXPECTED_DLL_SHA256" ]] && EVAL_ARGS+=(--expected-dll-sha256 "$LIVE_EXPECTED_DLL_SHA256")
[[ -n "$LIVE_EXPECTED_STATUS" ]] && EVAL_ARGS+=(--expected-status "$LIVE_EXPECTED_STATUS")
[[ -n "$LIVE_EXPECTED_HOLD" ]] && EVAL_ARGS+=(--expected-hold "$LIVE_EXPECTED_HOLD")
(( LIVE_EXPECTED_ABANDON_ROOM_SET )) && EVAL_ARGS+=(--expected-abandon-room "$LIVE_EXPECTED_ABANDON_ROOM")
(( LIVE_STAGE2_REOPEN_CT_SET )) && EVAL_ARGS+=(--stage2-reopen-ct "$LIVE_STAGE2_REOPEN_CT")
[[ -n "${LIVE_NOW_UTC:-}" ]] && EVAL_ARGS+=(--now-utc "$LIVE_NOW_UTC")

set +e
EVAL_OUT=$({ "$PYTHON_BIN" -IB "$KIT_DIR/live_eval.py" "${EVAL_ARGS[@]}" < "$RAW_OUT" 2> "$CHECK_DIR/eval_stderr.log"; } 2>/dev/null)
EVAL_RC=$?
set -e

if [[ -z "$EVAL_OUT" ]]; then
  EVAL_OUT="LIVE ATTENTION ${BOT} ${SLOT}: invalid state payload"
  EVAL_RC=1
fi

STATUS_LINE=$(printf '%s\n' "$EVAL_OUT" | sed -n '1p')
if [[ "$SLOT" == evidence ]]; then
  printf '%s\n' "$STATUS_LINE"
  (( EVAL_RC == 0 )) || exit 1
  exit 0
fi
REMINDER_LINE=$(printf '%s\n' "$EVAL_OUT" | sed -n '2p')

# Single wake.sh call so same-second FINDING filenames never overwrite each other
if [[ -n "$REMINDER_LINE" ]]; then
  WAKE_MSG="${STATUS_LINE} | ${REMINDER_LINE}"
else
  WAKE_MSG="${STATUS_LINE}"
fi

set +e
wake_notify "$WAKE_MSG" "$WAKE_LOG" 2>/dev/null
WAKE_RC=$?
set -e
if ! printf '%d\n' "$WAKE_RC" 2>/dev/null > "$CHECK_DIR/wake_status.txt"; then
  STATUS_LINE="LIVE ATTENTION ${BOT} ${SLOT}: evidence unavailable"
  EVAL_RC=1
elif (( WAKE_RC != 0 && EVAL_RC == 0 )); then
  STATUS_LINE="LIVE ATTENTION ${BOT} ${SLOT}: session notification failed"
fi

if [[ "$STATUS_LINE" != "${EVAL_OUT%%$'\n'*}" ]]; then
  # Preserve the evaluator JSON and wake log separately from the outward result.
  if ! printf '%s\n' "$STATUS_LINE" ${REMINDER_LINE:+"$REMINDER_LINE"} 2>/dev/null > "$CHECK_DIR/summary.txt"; then
    STATUS_LINE="LIVE ATTENTION ${BOT} ${SLOT}: evidence unavailable"
    EVAL_RC=1
  fi
fi

printf '%s\n' "$STATUS_LINE"
if [[ -n "$REMINDER_LINE" ]]; then
  printf '%s\n' "$REMINDER_LINE"
fi

if (( EVAL_RC != 0 )); then
  exit 1
fi
if (( WAKE_RC != 0 )); then
  exit 1
fi
exit 0
