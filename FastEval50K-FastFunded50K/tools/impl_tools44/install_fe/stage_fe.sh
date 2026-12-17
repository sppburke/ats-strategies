#!/usr/bin/env bash
# Stage the reviewed FastEval50K build for the 16:00 CT install.
set -euo pipefail
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; I=$B/install_fe
[ "$#" = 1 ] || { echo "usage: stage_fe.sh v44|v43|v41|v40|v39"; exit 2; }
BUILD=$1
case "$BUILD" in
  v44) unset V44; . "$I/pins.env"; V=${V44:-}; review=review_live41
       [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v44 has no reviewed sha256 in pins.env"; exit 2; } ;;
  v43) . "$I/pins.env"; V=${V43:-}; review=review_live40
       [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v43 has no reviewed sha256 in pins.env"; exit 2; } ;;
  v41) . "$I/pins.env"; V=${V41:-}; review=review_live38
       [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v41 has no reviewed sha256 in pins.env"; exit 2; } ;;
  v40) . "$I/pins.env"; V=$V40; review=review_live37
       [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v40 has no reviewed sha256 in pins.env"; exit 2; } ;;
  v39) V=15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a; review=review_live36 ;;
  *) echo "usage: stage_fe.sh v44|v43|v41|v40|v39"; exit 2 ;;
esac
TAG=$(TZ=America/Chicago date +%m%d)
keep=$I/FastEval50K_${BUILD}_${TAG}.cs
[ "$(sha256sum $B/$review/FastEval50K_${BUILD}.cs | cut -c1-64)" = "$V" ] || { echo "$review/FastEval50K_${BUILD}.cs is not the reviewed file"; exit 2; }
[ "$(sha256sum $B/impl_$BUILD/FastEval50K.cs | cut -c1-64)" = "$V" ] || { echo "impl_$BUILD/FastEval50K.cs is not the reviewed file"; exit 2; }
[ -e "$keep" ] || cp -p $B/impl_$BUILD/FastEval50K.cs "$keep"
[ "$(sha256sum "$keep" | cut -c1-64)" = "$V" ] || { echo "$BUILD backup is not the reviewed file"; exit 2; }
[ ! -e $B/src/FastEval50K.cs ] || cp -p $B/src/FastEval50K.cs $B/src/FastEval50K.cs.before_${BUILD}_$(TZ=America/Chicago date +%m%d_%H%M)
cp -p "$keep" $B/src/FastEval50K.cs
cat > $I/target.env <<T
# $(TZ=America/Chicago date '+%H:%M CT %-d %b'): $BUILD
NEW=$V
CHECK='FastEval50K $BUILD, module '
BUILD=$BUILD
TAG=$TAG
T
[ "$(sha256sum $B/src/FastEval50K.cs | cut -c1-64)" = "$V" ] && echo "src = $BUILD"
ANYTIME=1 bash $I/install_fe.sh 13 | tail -1
