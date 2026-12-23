#!/bin/sh
# Unpacks out/zkduck-bundle.tar.xz as deploy.sh does and tests it with its own Python, nothing else on PATH,
# in at most 400 MB without swap: less than the duck's 1 GB leaves beside its daemons.
set -eu
DIR=$HOME/zkduck-test REPO=$PWD
rm -rf "$DIR"; mkdir "$DIR"; tar xJf out/zkduck-bundle.tar.xz -C "$DIR"; (cd "$DIR" && sha256sum -c --quiet MANIFEST)
exec systemd-run --user --scope -q -p MemoryMax=400M -p MemorySwapMax=0 -p OOMPolicy=continue \
  env -i ZKDUCK="$DIR" QR="$REPO/out/duck/print" "$DIR/python/bin/python3" -B -W ignore::ResourceWarning "$REPO/tests/test_zkduck.py" -v
