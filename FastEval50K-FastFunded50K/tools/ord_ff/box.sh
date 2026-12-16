#!/usr/bin/env bash
# Private transport for the controller. No unfiltered stream or pipeline diagnostics to the journal.
set -euo pipefail
file=$1
case "${file##*/}" in
  fp_1_configure_v18.py|fp_2_press_ok_v18.py|fp_3_enable.py|conf_ok.py|fp_3_inspect_on.py|demo_reconcile2.py) ;;
  *) exit 2 ;;
esac
read -r header < "$file"
[[ $header =~ ^'# timeout='([0-9]+)$ ]] || exit 2
seconds=${BASH_REMATCH[1]}
if bash /mnt/data/orderflox-research/box/guard.sh >/dev/null 2>&1; then exit 7
else [[ $? == 1 ]] || exit 8
fi
timeout "$((seconds+100))" bash /mnt/data/orderflox-research/box/a7/job.sh "$file" "$seconds" 2>&1 |
    tr -d '\r' | python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'
