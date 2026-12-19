#!/bin/sh
# Spike S1: build FlashProve's client verifier on Linux arm64 and pack the files its stored-example
# check reads (found by tracing check.py) into out/s1-bundle.tar.xz, for the duck.
# Run on Linux arm64 (the zkduck Lima VM) from the repo root, after `make fetch`.
set -eu
FP=$(cd third_party/FlashProve && pwd)
WORK=${WORK:-$HOME/zkduck-s1}
rm -rf "$WORK" && mkdir -p "$WORK" && cp -a "$FP" "$WORK/src"   # build out of the shared mount
(cd "$WORK/src" && ./build.sh fetch && python3 start.py example)  # builds fv and road; ends AS EXPECTED
mkdir -p "$WORK/bundle/fp"
(cd "$WORK/src" && tar cf - SUMS check.py own.py record.py client/src/road/unkept.txt \
  client/target/release/road client/target/release/road.from examples/stored functions/far plan \
  proved/out proved/programs.sums run/lean.sums) | tar xf - -C "$WORK/bundle/fp"
cp scripts/s1/run.py "$WORK/bundle/"
mkdir -p out && tar cJf out/s1-bundle.tar.xz -C "$WORK/bundle" .
ls -l out/s1-bundle.tar.xz
