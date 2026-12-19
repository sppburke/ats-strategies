#!/usr/bin/env bash
# Stage the reviewed FastFunded50K build for the 16:00 CT install.
set -euo pipefail
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; I=$B/install_ff
[ "$#" = 1 ] || { echo "usage: stage_ff.sh v6|v5|v4|v3|v2"; exit 2; }
BUILD=$1
case "$BUILD" in
  v6) review=review_ff6; impl=impl_ff6; req_review=1
      # One complete declaration per line. Never evaluate pins as shell code for v6.
      pin=$(LC_ALL=C awk '
        /^[[:blank:]]*(#.*)?$/ { next }
        !/^V[0-9]+=[A-Za-z0-9_]+$/ { exit 1 }
        /^V6=/ { if (++seen > 1) exit 1; print }
      ' "$I/pins_ff.env") &&
      [[ "$pin" =~ ^V6=([0-9a-f]{64})$ ]] || { echo "v6 has no reviewed sha256 in pins_ff.env"; exit 2; }
      V=${BASH_REMATCH[1]} ;;
  v5) V5=""; . "$I/pins_ff.env"; V=$V5; review=review_ff5; impl=impl_ff5; req_review=1
      [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v5 has no reviewed sha256 in pins_ff.env"; exit 2; } ;;
  v4) V4=""; . "$I/pins_ff.env"; V=$V4; review=review_ff4; impl=impl_ff4; req_review=1
      [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v4 has no reviewed sha256 in pins_ff.env"; exit 2; } ;;
  v3) V3=""; . "$I/pins_ff.env"; V=$V3; review=review_ff3; impl=impl_ff3; req_review=1
      [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v3 has no reviewed sha256 in pins_ff.env"; exit 2; } ;;
  v2) V=30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4; review=review_ff2; impl=impl_ff2; req_review=0 ;;
  *) echo "usage: stage_ff.sh v6|v5|v4|v3|v2"; exit 2 ;;
esac
TAG=$(TZ=America/Chicago date +%m%d)
keep=$I/FastFunded50K_${BUILD}_${TAG}.cs
revfile=$B/$review/FastFunded50K_${BUILD}.cs
implfile=$B/$impl/FastFunded50K.cs
if [ "$req_review" = 1 ]; then
  [ "$(sha256sum "$revfile" | cut -c1-64)" = "$V" ] || { echo "$review/FastFunded50K_${BUILD}.cs is not the reviewed file"; exit 2; }
  [ "$(sha256sum "$implfile" | cut -c1-64)" = "$V" ] || { echo "$impl/FastFunded50K.cs is not the reviewed file"; exit 2; }
  srcfile=$implfile
else
  if [ -e "$revfile" ]; then
    [ "$(sha256sum "$revfile" | cut -c1-64)" = "$V" ] || { echo "$review/FastFunded50K_${BUILD}.cs is not the reviewed file"; exit 2; }
    [ ! -e "$implfile" ] || [ "$(sha256sum "$implfile" | cut -c1-64)" = "$V" ] || { echo "$impl/FastFunded50K.cs is not the reviewed file"; exit 2; }
    srcfile=$revfile
  else
    [ "$(sha256sum "$implfile" | cut -c1-64)" = "$V" ] || { echo "$impl/FastFunded50K.cs is not the reviewed file"; exit 2; }
    srcfile=$implfile
  fi
fi
[ -e "$keep" ] || cp -p "$srcfile" "$keep"
[ "$(sha256sum "$keep" | cut -c1-64)" = "$V" ] || { echo "$BUILD backup is not the reviewed file"; exit 2; }
[ ! -e $B/src/FastFunded50K.cs ] || cp -p $B/src/FastFunded50K.cs $B/src/FastFunded50K.cs.before_${BUILD}_$(TZ=America/Chicago date +%m%d_%H%M)
cp -p "$keep" $B/src/FastFunded50K.cs
cat > $I/target.env <<T
# $(TZ=America/Chicago date '+%H:%M CT %-d %b'): $BUILD
NEW=$V
CHECK='FastFunded50K $BUILD, module '
BUILD=$BUILD
TAG=$TAG
T
[ "$(sha256sum $B/src/FastFunded50K.cs | cut -c1-64)" = "$V" ] && echo "src = $BUILD"
ANYTIME=1 bash $I/install_ff.sh 13 | tail -1
