#!/bin/sh
# Spike S1, from the laptop: copy the bundle to the duck, run it there, keep the report.
#   scripts/s1/duck.sh [user@host]     default: the shipping image's USB-C link
# On Wi-Fi a shipping image needs ssh opened first: hold the face button 5 s (RADIO blinks blue).
set -eu
DUCK=${1:-${DUCK_BOARD:-microduck@192.168.42.1}}
DIR=/var/lib/robot/zkduck/s1
[ -f out/s1-bundle.tar.xz ] || { echo "out/s1-bundle.tar.xz missing: run scripts/s1/bundle.sh in the VM" >&2; exit 1; }
ssh "$DUCK" 'command -v python3 >/dev/null || { echo "no python3 on the duck: S1 needs a standalone one (ADR 0001)" >&2; exit 3; }'
ssh "$DUCK" "sudo mkdir -p $DIR && sudo chown \$(id -u):\$(id -g) $DIR && rm -rf $DIR/* && tar xJf - -C $DIR" < out/s1-bundle.tar.xz
mkdir -p docs/spikes
report=docs/spikes/s1-$(date -u +%Y%m%dT%H%MZ).json
ssh "$DUCK" "python3 $DIR/run.py --json" | tee "$report"
echo "report: $report"
