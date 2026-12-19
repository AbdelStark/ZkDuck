#!/bin/sh
# Fetch the upstream sources at the commits pinned in upstream.lock into third_party/.
set -eu
cd "$(dirname "$0")/.."
. ./upstream.lock
fetch() { # dir repo commit
  [ -d "third_party/$1/.git" ] || git init -q "third_party/$1"
  git -C "third_party/$1" fetch -q --depth 1 "$2" "$3"
  git -C "third_party/$1" checkout -q --detach FETCH_HEAD
  [ "$(git -C "third_party/$1" rev-parse HEAD)" = "$3" ] || { echo "$1: not at $3" >&2; exit 1; }
  echo "$1 at $3"
}
fetch FlashProve "$FLASHPROVE_REPO" "$FLASHPROVE_COMMIT"
fetch microduck "$MICRODUCK_REPO" "$MICRODUCK_COMMIT"
