# Use only immediately before a dispatch. Only the documented clear status is accepted.
guard_clear() {
  local code=0
  timeout -k 1s 3s bash "${CAL_GUARD:-/mnt/data/orderflox-research/box/guard.sh}" || code=$?
  if [[ $code != 1 ]]; then
    echo "STOP guard blocked or unavailable ($code)" >&2
    exit 7
  fi
}
