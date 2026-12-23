#!/bin/bash
# The provider's side: answers asked.jsonl with the proved function itself, proves the answer, and packs what the duck needs.
#   oracle/prove.sh SITE ASKED OUT      from FlashProve's folder at the commit in upstream.lock, on the machine that holds SITE (8 x H100); pins.py lies beside this file
# SITE is a committed site of Llama 4 Maverick (./fp commit, or start.py all). OUT.tar.gz has the layout of our dev proof.
# The sequence is tests/steps.sh's. It has run on a toy (toy.sbatch), not at full size.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd) site=${1:?} asked=${2:?} out=${3:?}
[ -f fp ] && [ "$(cat VERSION)" = 0.20.0 ] || { echo "call it from FlashProve 0.20.0's folder" >&2; exit 1; }
[ ! -e "$out" ] || { echo "$out exists" >&2; exit 1; }
[ -x build/write ] || python3 start.py build writer
mkdir "$out" "$out/public"
./fp run "$site" "$asked" "$out/requests.jsonl"          # the exact writer: its replies score 0
./fp prove "$site" "$out/requests.jsonl" "$out/proved"
cp -R "$out/proved/verifier" "$out/folder"
cp "$site/public/kit.txz" "$out/public/"
cp -R "$site/text" "$out/text"
python3 "$here/pins.py" "$site" > "$out/commitments.json"
rm -r "$out/proved"
tar czf "$out.tar.gz" -C "$(dirname "$out")" "$(basename "$out")"
echo "$out.tar.gz"
