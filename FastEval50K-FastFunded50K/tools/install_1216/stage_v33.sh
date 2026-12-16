#!/usr/bin/env bash
# Stage v33 for Wednesday's 16:00 install. Run it ONLY if R124 accepted v33 for the installation and the flat tests (owner, 15 Dec
# ~21:50: "Newest approved build": v33 if R124 approves it, otherwise stage_v32.sh). Same steps as stage_v32.sh: keep the reviewed
# file as install_1214/FastPass50K_v33_I110.cs, then src + install_1216/target.env (NEW, CHECK, BUILD), then the installer's header test.
set -euo pipefail
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; I=$B/install_1216
V=f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd
[ "$(sha256sum $B/review_live30/FastPass50K_v33.cs | cut -c1-64)" = "$V" ] || { echo "review_live30/FastPass50K_v33.cs is not the reviewed file"; exit 2; }
[ "$(sha256sum $B/impl_v33/FastPass50K.cs | cut -c1-64)" = "$V" ] || { echo "impl_v33/FastPass50K.cs is not the reviewed file"; exit 2; }
[ -e $B/install_1214/FastPass50K_v33_I110.cs ] || cp -p $B/impl_v33/FastPass50K.cs $B/install_1214/FastPass50K_v33_I110.cs
[ "$(sha256sum $B/install_1214/FastPass50K_v33_I110.cs | cut -c1-64)" = "$V" ] || { echo "v33 backup is not the reviewed file"; exit 2; }
cp -p $B/src/FastPass50K.cs $B/src/FastPass50K.cs.before_v33_$(TZ=America/Chicago date +%m%d_%H%M)
cp -p $B/install_1214/FastPass50K_v33_I110.cs $B/src/FastPass50K.cs
cat > $I/target.env <<T
# $(TZ=America/Chicago date '+%H:%M CT %-d %b'): v33 (I110 = R122 2.7 + 3.1-3.8; R124 accepted it for the installation and flat tests).
NEW=$V
CHECK='FastPass50K v33, module '
BUILD=v33
T
[ "$(sha256sum $B/src/FastPass50K.cs | cut -c1-64)" = "$V" ] && echo "src = v33"
ANYTIME=1 bash $I/install_1216.sh 13 | tail -1
