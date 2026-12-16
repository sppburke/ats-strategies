#!/usr/bin/env bash
# test_pred.sh: offline test of install_ff.sh's header predecessor list (lines up to the FE_ALLOW stop), approved vs proposed, on
# synthetic pins files. Runs only the extracted header lines in a subshell with a fake B; touches nothing else.
set -u
D=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
h1=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa; h0=bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb; h3=cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
run() {  # $1 script, $2 pins content -> prints FE_ALLOW or STOP <msg>
  mkdir -p "$T/B/install_fe"; printf '%s' "$2" > "$T/B/install_fe/pins.env"
  awk '/^\[ -r "\$B\/install_fe\/pins.env" \]/{p=1} p{print} /^\[ -n "\$FE_ALLOW" \]/{exit}' "$1" > "$T/hdr.sh"
  ( B="$T/B"; stop() { echo "STOP $*"; exit 9; }; . "$T/hdr.sh"; echo "ALLOW $FE_ALLOW" )
}
pass=0; fail=0
check() { local got; got=$(run "$1" "$2"); if [ "$got" = "$3" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL [$4] ${1##*/}: got '$got' want '$3'"; fi; }
A=$D/install_ff.sh.approved_r145; P=$D/install_ff.sh.proposed
# unchanged behaviour without V43
for s in "$A" "$P"; do
  check "$s" "V40=$h0"$'\n'"V41=$h1"$'\n' "ALLOW '$h1', '$h0'" "v40+v41"
  check "$s" "V41=$h1"$'\n' "ALLOW '$h1'" "v41 only"
  check "$s" "V40=$h0"$'\n' "ALLOW '$h0'" "v40 only"
  check "$s" "" "STOP no pinned FastEval50K build ($( [ "$s" = "$A" ] && echo 'V41 or V40' || echo 'V43, V41 or V40')) in install_fe/pins.env" "empty"
  check "$s" "V41=XYZ"$'\n' "STOP V41 in install_fe/pins.env is not a sha256" "bad v41"
done
# new: V43 accepted by the proposal only
check "$A" "V40=$h0"$'\n'"V41=$h1"$'\n'"V43=$h3"$'\n' "ALLOW '$h1', '$h0'" "approved ignores V43"
check "$P" "V40=$h0"$'\n'"V41=$h1"$'\n'"V43=$h3"$'\n' "ALLOW '$h3', '$h1', '$h0'" "proposed adds V43"
check "$P" "V43=$h3"$'\n' "ALLOW '$h3'" "v43 only"
check "$P" "V40=$h0"$'\n'"V41=$h1"$'\n'"V43="$'\n' "ALLOW '$h1', '$h0'" "empty V43"
check "$P" "V40=$h0"$'\n'"V41=$h1"$'\n'"V43=${h3^^}"$'\n' "STOP V43 in install_fe/pins.env is not a sha256" "uppercase V43"
check "$P" "V43=${h3:0:63}"$'\n' "STOP V43 in install_fe/pins.env is not a sha256" "short V43"
# the real pins file of today (read-only)
check "$P" "$(cat /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/pins.env)"$'\n' \
  "ALLOW 'f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b', '0cee994c9f458e2039ab58d3623876f91ad937e9eecec034aab1ec68478499e5', 'bb0f4b29a28ec0f26af8c46032061cf31faab14a3b5e682f915898d79a358bf9'" "real pins"
echo "TOTAL pass=$pass fail=$fail"; [ $fail = 0 ]
