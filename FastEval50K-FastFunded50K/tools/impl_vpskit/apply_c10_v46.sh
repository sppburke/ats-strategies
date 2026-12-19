#!/usr/bin/env bash
# apply_c10_v46.sh <case1|case2>: apply reviewed C10 scripts to vps_bundle_v46 (and sync
# live_watch + impl_livehandoff for case2) once the owner reports private yes/no on whether
# the Lucid account name starts with DEMO or Sim (case1 = NO, case2 = YES).
set -euo pipefail

choice=${1:?usage: apply_c10_v46.sh case1|case2}
KIT=$(cd -- "$(dirname -- "$0")" && pwd -P)
C10="$KIT/contingency_c10"
BUNDLE="$KIT/vps_bundle_v46"
WATCH="$KIT/../impl_livewatch/live_watch"
HANDOFF="$KIT/../impl_livehandoff"

case "$choice" in
  case1) payload=94cbfce8ebf1d5d5fa28fccaec890cea8910efecf2688479f4541090ceaf6dca ;;
  case2) payload=53ad77866e7971d501f49d6593d0da68c922a1245265a42995ab98aaf9e1b623 ;;
  *) echo "invalid choice: $choice (expected case1 or case2)" >&2; exit 2 ;;
esac

# Verify reviewed C10 payload and current vps_bundle_v46 integrity before modifying
echo "$payload  $C10/$choice/SHA256SUMS" | sha256sum --strict -c -
(cd "$C10/$choice" && sha256sum --strict -c SHA256SUMS)
(cd "$BUNDLE" && sha256sum --strict -c SHA256SUMS)

# Apply scripts
cp "$C10/$choice/verify_live_install.ps1" "$BUNDLE/"
if [[ "$choice" == "case2" ]]; then
  cp "$C10/case2/live_state_read.ps1" "$C10/case2/manual_on_live.ps1" "$C10/case2/manual_release_live.ps1" "$BUNDLE/"
  cp "$C10/case2/live_state_read.ps1" "$WATCH/"
  cp "$C10/case2/manual_on_live.ps1" "$C10/case2/manual_release_live.ps1" "$HANDOFF/"
  patch --forward --fuzz=0 -p1 -d "$WATCH/tests" < "$C10/case2/tests/test_live_watch.py.diff"
  patch --forward --fuzz=0 -p1 -d "$HANDOFF" < "$C10/case2/tests/test_handoff.ps1.diff"
fi

# Recompute exact nine-entry manifest in fixed order
(
  cd "$BUNDLE"
  sha256sum \
    FastEval50K.cs \
    HANDOFF_LIVE.md \
    README.txt \
    later_funded/FastFunded50K.cs \
    live_state_read.ps1 \
    manual_on_live.ps1 \
    manual_release_live.ps1 \
    ssh_dispatch.ps1 \
    verify_live_install.ps1 > SHA256SUMS.tmp
  mv -f SHA256SUMS.tmp SHA256SUMS
  sha256sum --strict -c SHA256SUMS
)

cmp "$WATCH/live_state_read.ps1" "$BUNDLE/live_state_read.ps1"
cmp "$WATCH/ssh_dispatch.ps1" "$BUNDLE/ssh_dispatch.ps1"
for f in manual_on_live.ps1 manual_release_live.ps1; do
  cmp "$HANDOFF/$f" "$BUNDLE/$f"
done

FINAL_HASH=$(sha256sum "$BUNDLE/SHA256SUMS" | awk '{print $1}')
echo "C10_V46 $choice VERIFIED"
echo "VPS_BUNDLE_V46_SHA256SUMS=$FINAL_HASH"
