#!/usr/bin/env bash
# i2_test.sh: the two R123 I2 blocks of install_1216.sh, extracted verbatim by line range, with stubs (stop, I, BUILD).
stop() { echo "STOP: $*"; exit 9; }
pin() { local role=$1; set -- q "$2"
  # 16 Dec (R123 I2): with no loaded module id yet, only the FIRST baseline attempt may establish it: it is pinned here, before its runner
  # starts; a later attempt (a rerun after a stop, or the extreme queue) finds the seed or stops. Its evidence stays in place.
  if [ ! -e $I/10_loaded_mvid.txt ]; then
    [ "$role" = seed ] || stop "no loaded module id before this queue ($2); only the pinned first baseline attempt may establish it"
    [ -e $I/10_seed_attempt.txt ] && stop "the pinned first attempt $(cat $I/10_seed_attempt.txt) did not establish the loaded module id; no other attempt may (keep its evidence; the review decides)"
    printf '%s\n' "$2" > $I/10_seed_attempt.txt || stop "first attempt not pinned ($2)"
    echo "first baseline attempt pinned for the loaded module id: $2"
  fi
}
seed() { set -- q "$1" x "$2"
  # 16 Dec: a new build loads under a new id. The FIRST attempt of this install seeds 10_loaded_mvid.txt from its own verified Output:
  # exactly one line, exactly "FastPass50K <BUILD>, module <guid>, Calculate=OnBarClose"; never reseeded once present.
  local mv
  if [ ! -e $I/10_loaded_mvid.txt ]; then
    [ "$(cat $I/10_seed_attempt.txt 2>/dev/null)" = "$2" ] || stop "this attempt ($2) is not the pinned first attempt; it cannot establish the loaded module id"
    [ "$(grep -c . "${4%.csv}_output_verified.txt")" = 1 ] || stop "first attempt: not exactly one build line in Output 1 ($2)"
    mv=$(sed -n "s/^FastPass50K $BUILD, module \([0-9a-f]\{8\}-[0-9a-f]\{4\}-[0-9a-f]\{4\}-[0-9a-f]\{4\}-[0-9a-f]\{12\}\), Calculate=OnBarClose$/\1/p" "${4%.csv}_output_verified.txt")
    [[ "$mv" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]] || stop "first attempt: its build line is not 'FastPass50K $BUILD, module <id>, Calculate=OnBarClose' ($2)"
    printf '%s\n' "$mv" > $I/10_loaded_mvid.txt; echo "loaded module id seeded from this install's first attempt ($2): $mv"
  fi
  mv=$(cat $I/10_loaded_mvid.txt 2>/dev/null)
  [[ "$mv" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]] || stop "no loaded module id (10_loaded_mvid.txt)"
  echo "seeded/kept: $mv"; }
