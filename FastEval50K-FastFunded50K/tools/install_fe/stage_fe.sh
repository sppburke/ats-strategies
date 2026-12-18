#!/usr/bin/env bash
# Stage the reviewed FastEval50K build for the 16:00 CT install.
set -euo pipefail
I=$(cd -- "$(dirname -- "$0")" && pwd -P)
B=${I%/*}
exec 9>"$I/.install.lock"
flock -n 9 || exit 2
[[ $# == 1 ]] || exit 2
BUILD=$1
case "$BUILD" in
  v45) review=review_v45 ;;
  v44) review=review_live41 ;;
  v43) review=review_live40 ;;
  v41) review=review_live38 ;;
  v40) review=review_live37 ;;
  v39) review=review_live36 ;;
  *) echo "usage: stage_fe.sh v45|v44|v43|v41|v40|v39"; exit 2 ;;
esac
V=$(python3 -IB "$I/identity.py" stage "$BUILD")
today=$(TZ=America/Chicago date +%Y%m%d)
TAG=${today:4}
[[ $BUILD != v45 || $today == 20261218 || $today == 20261221 ]] || exit 2
keep=$I/FastEval50K_${BUILD}_${TAG}.cs
[ "$(sha256sum $B/$review/FastEval50K_${BUILD}.cs | cut -c1-64)" = "$V" ] || { echo "$review/FastEval50K_${BUILD}.cs is not the reviewed file"; exit 2; }
[ "$(sha256sum $B/impl_$BUILD/FastEval50K.cs | cut -c1-64)" = "$V" ] || { echo "impl_$BUILD/FastEval50K.cs is not the reviewed file"; exit 2; }
[ -e "$keep" ] || cp -p $B/impl_$BUILD/FastEval50K.cs "$keep"
[ "$(sha256sum "$keep" | cut -c1-64)" = "$V" ] || { echo "$BUILD backup is not the reviewed file"; exit 2; }
[ ! -e $B/src/FastEval50K.cs ] || cp -p $B/src/FastEval50K.cs $B/src/FastEval50K.cs.before_${BUILD}_$(TZ=America/Chicago date +%m%d_%H%M)
cp -p "$keep" "$B/src/FastEval50K.cs.tmp"
mv -f "$B/src/FastEval50K.cs.tmp" "$B/src/FastEval50K.cs"
cat > $I/target.env.tmp <<T
# $(TZ=America/Chicago date '+%H:%M CT %-d %b'): $BUILD
NEW=$V
CHECK='FastEval50K $BUILD, module '
BUILD=$BUILD
TAG=$TAG
T
mv -f "$I/target.env.tmp" "$I/target.env"
[ "$(sha256sum $B/src/FastEval50K.cs | cut -c1-64)" = "$V" ] && echo "src = $BUILD"
ANYTIME=1 bash $I/install_fe.sh 13 | tail -1
