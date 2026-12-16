#!/usr/bin/env bash
# stage.sh YYYY-MM-DD vNN /path/to/accepted-v33-receipt
set -euCo pipefail
umask 077
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1
D=$(cd -- "$(dirname -- "$0")" && pwd)
[[ $# == 3 && $1 =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ && $(date -d "$1" +%F) == "$1" ]]
python3 "$D/pins.py" stage "$@"
I=$D/$1
for action in remove check; do
  sed 's/FastEval50K/FastPass50K/g' "$D/../fp_5_remove_old_$action.py" > "$I/old_$action.py"
done
sed -i '/^    if MODE == "CHECK":/i\    if MODE == "REMOVE" and not found and before[2] == 270:\n        print("Old row already absent, require CHECK")\n        return\n    if MODE == "REMOVE" and before[2] != 271: raise Stop("unexpected pre-removal count")' "$I/old_remove.py"
sed 's/FastEval50K/FastPass50K/g' "$D/../state_read.ps1" > "$I/old_read.ps1"
# Use the exact old label, never rewrite observations.
sed 's/FastEval50K/FastPass50K/g' "$D/../state_eval.py" > "$I/old_eval.py"
cat "$D/../log_grammar.py" > "$I/log_grammar.py"
python3 "$D/pins.py" verify_stage "$@" > /dev/null
echo "Staged FastEval50K $2 for $1"
