#!/bin/sh
# Builds what the duck installs, out/zkduck-bundle.tar.xz: FlashProve's client, a Python (the shipping image has none),
# the QR reader, zkduck.py, the duck's trust anchors and the cards.
# Run on Linux arm64 (the zkduck Lima VM) from the repo root, after `make fetch` and `make cards`.
set -eu
PY=cpython-3.13.18+20261215-aarch64-unknown-linux-gnu-install_only_stripped.tar.gz
PY_SUM=6ba18019c976442543df14609e3c8d32943a85dff417900cea3fc9290a61748d
FP=$PWD/third_party/FlashProve WORK=${WORK:-$HOME/zkduck-build}
[ -d out/duck/cards ] || { echo "out/duck is missing: make cards" >&2; exit 1; }
rm -rf "$WORK/bundle"; mkdir -p "$WORK/bundle/fp" "$WORK/bundle/python"

[ -d "$WORK/src" ] || cp -a "$FP" "$WORK/src"   # build out of the shared mount
(cd "$WORK/src" && ./build.sh fetch && python3 start.py build client verifier)
(cd "$WORK/src" && tar cf - SUMS VERSION check.py own.py record.py client/src/road/unkept.txt client/target/release/road \
  client/target/release/road.from verifier/target/release/verifier verifier/target/release/verifier.from \
  functions/far plan proved/out proved/programs.sums run/lean.sums) | tar xf - -C "$WORK/bundle/fp"

pin=$(sed -n 's/^channel = "\(.*\)"$/\1/p' "$FP/rust-toolchain.toml") target=aarch64-unknown-linux-musl
(cd qrscan && CARGO_TARGET_DIR="$WORK/qrscan" RUSTFLAGS="-C linker=rust-lld" rustup run "$pin" cargo build --locked --release --target $target)
cp "$WORK/qrscan/$target/release/qrscan" "$WORK/bundle/"

[ -f "$WORK/$PY" ] || curl -sSfLo "$WORK/$PY" "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/$PY"
echo "$PY_SUM  $WORK/$PY" | sha256sum -c --quiet
tar xzf "$WORK/$PY" -C "$WORK/bundle/python" --strip-components=1
rm -rf "$WORK/bundle/python/lib/python3.13/test" "$WORK/bundle/python/lib/python3.13/idlelib" "$WORK/bundle/python/include"

cp zkduck/zkduck.py "$WORK/bundle/"
cp -R out/duck/trust out/duck/cards "$WORK/bundle/"
chmod -R u+rwX,go-w "$WORK/bundle"
(cd "$WORK/bundle" && find . -type f ! -name MANIFEST -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > MANIFEST)
tar cf - -C "$WORK/bundle" . | xz -T0 -3 > out/zkduck-bundle.tar.xz
ls -l out/zkduck-bundle.tar.xz; du -sh "$WORK/bundle"
