#!/bin/sh
# From the laptop: install the bundle on the duck, check it, and check every card there. Moves nothing.
#   deploy/deploy.sh microduck@<ip>
# A shipping image needs ssh on Wi-Fi opened first: hold the button in the face's RESET pinhole 5 s (RADIO blinks blue).
# Its USB-C data port (192.168.42.1) is inside the head, and the one on the back only charges.
# Uninstall: ssh in and remove /var/lib/robot/zkduck.
set -eu
DUCK=${1:-${DUCK_BOARD:?usage: make deploy DUCK=microduck@<ip>}} DIR=/var/lib/robot/zkduck
[ -f out/zkduck-bundle.tar.xz ] || { echo "out/zkduck-bundle.tar.xz is missing: make bundle" >&2; exit 1; }
# One login for all three steps, and a terminal for sudo's prompt.
control=$(mktemp -d) && trap 'command ssh -o ControlPath="$control/s" -O exit "$DUCK" 2>/dev/null; rm -rf "$control"' EXIT
ssh() { command ssh -o ControlMaster=auto -o ControlPath="$control/s" -o ControlPersist=60 "$@"; }
ssh -t "$DUCK" "sudo mkdir -p $DIR && sudo chown \$(id -u):\$(id -g) $DIR && chmod 755 $DIR"
# The journal stays. The duck may lack xz, so the laptop recompresses it with gzip.
echo "copying about 130 MB; this can take a few minutes, and the duck then checks every file"
xz -dc out/zkduck-bundle.tar.xz | gzip -1 | dd bs=64k status=progress | ssh "$DUCK" "cd $DIR && rm -rf fp python trust cards cache state work && gzip -dc | tar xf - && sha256sum -c MANIFEST > /dev/null && echo installed in $DIR"
echo "checking both cards on the duck; up to 3 minutes each"
ssh "$DUCK" "free -m; df -h $DIR; ls -ld /var/lib/robot $DIR; grep -o -m1 ' aes' /proc/cpuinfo; ls -l /run/robotd.sock /run/mediad/media.sock; id; $DIR/python/bin/python3 $DIR/zkduck.py selftest" | tee "out/duck-$(date -u +%Y%m%dT%H%MZ).txt"
