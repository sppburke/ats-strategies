#!/bin/bash
# Offline, read-only sandbox for agent-written tests. Usage: bw.sh [--bind X X]... -- cmd...
args=()
while [ "$1" != "--" ]; do args+=("$1"); shift; done; shift
exec bwrap --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/sbin /sbin \
  --ro-bind /etc /etc --ro-bind /home /home --ro-bind /mnt/data /mnt/data --ro-bind /opt /opt --ro-bind /var /var \
  --ro-bind /sys /sys --dev /dev --proc /proc --tmpfs /tmp --tmpfs /run --unshare-net \
  --tmpfs /mnt/data/orderflox-research/box/a7 "${args[@]}" "$@"
