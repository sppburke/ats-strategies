#!/usr/bin/env bash
# Stage v32 for Wednesday's 16:00 install (only after R122 accepts v32 for the installation): keep the reviewed file as
# install_1214/FastPass50K_v32_I109.cs, then src + install_1216/target.env (NEW, CHECK, BUILD), then the installer's header test.
set -euo pipefail
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; I=$B/install_1216
V=f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81
[ "$(sha256sum $B/review_live29/FastPass50K_v32.cs | cut -c1-64)" = "$V" ] || { echo "review_live29/FastPass50K_v32.cs is not the reviewed file"; exit 2; }
[ "$(sha256sum $B/impl_v32/FastPass50K.cs | cut -c1-64)" = "$V" ] || { echo "impl_v32/FastPass50K.cs is not the reviewed file"; exit 2; }
[ -e $B/install_1214/FastPass50K_v32_I109.cs ] || cp -p $B/impl_v32/FastPass50K.cs $B/install_1214/FastPass50K_v32_I109.cs
[ "$(sha256sum $B/install_1214/FastPass50K_v32_I109.cs | cut -c1-64)" = "$V" ] || { echo "v32 backup is not the reviewed file"; exit 2; }
cp -p $B/src/FastPass50K.cs $B/src/FastPass50K.cs.before_v32_$(TZ=America/Chicago date +%m%d_%H%M)
cp -p $B/install_1214/FastPass50K_v32_I109.cs $B/src/FastPass50K.cs
cat > $I/target.env <<T
# $(TZ=America/Chicago date '+%H:%M CT %-d %b'): v32 (I109 = R111 2.1-2.5 + startup connection deferral, item 5; R122 accepted it for the installation).
NEW=$V
CHECK='FastPass50K v32, module '
BUILD=v32
T
[ "$(sha256sum $B/src/FastPass50K.cs | cut -c1-64)" = "$V" ] && echo "src = v32"
ANYTIME=1 bash $I/install_1216.sh 13 | tail -1
