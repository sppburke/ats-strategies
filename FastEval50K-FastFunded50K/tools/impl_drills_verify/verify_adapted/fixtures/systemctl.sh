#!/bin/bash
set -eu
cd "$LAB"
echo "timer $*" >>events
args=()
for a in "$@"; do [[ "$a" = -* ]] || args+=("$a"); done
set -- "${args[@]}"
cmd=$1; shift
case "$cmd" in
  # session match 16 Dec — idle queries use show, including the controller.
  show)
    [ "$1" = ActiveState ] || { touch unexpected; exit 99; }
    if grep -qxF "$2" active; then echo active; else echo inactive; fi ;;
  list-units|list-unit-files|list-timers)
    # session match 16 Dec — this fixture has no running services.
    [[ "$*" != *'.service'* ]] || exit 0
    for u in ats-paper-morning.timer ats-fwd-morning.timer ats-fwd-check.timer; do
      if grep -qxF "$u" active; then echo "$u loaded active waiting stub"
      elif [[ "$*" = *all* ]] || [ "$cmd" = list-unit-files ]; then echo "$u loaded inactive dead stub"; fi
    done ;;
  is-active)
    if grep -qxF "$1" active; then echo active; exit 0; fi
    echo inactive; exit 3 ;;
  stop|start)
    for unit in "$@"; do
      if [ "$cmd" = stop ]; then grep -vxF "$unit" active >next || true; mv next active
      else grep -qxF "$unit" active || echo "$unit" >> active; fi
    done ;;
  *) touch unexpected; exit 99 ;;
esac
