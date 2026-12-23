#!/bin/bash
#SBATCH --job-name=zkduck-build --partition=main --cpus-per-task=32 --mem=120G --time=1:00:00
#SBATCH --output=%x-%j.out
# Everything that needs neither weights nor a GPU: container, Python, Rust, CUTLASS, client, prover, writer. No Lean (ADR 0002).
# Each step is skipped once done, so the same call goes on behind a failure.
set -euo pipefail
. "${SLURM_SUBMIT_DIR:?}/env.sh"
export APPTAINER_TMPDIR=/tmp APPTAINER_CACHEDIR=$ZK/apptainer
mkdir -p "$ZK/home" "$ZK/cache" "$ZK/state"
[ -f "$SIF" ] || apptainer build --fakeroot "$SIF" "$SLURM_SUBMIT_DIR/toolchain.def"
[ -f "$ZK/home/.tools" ] || in_box bash -euc '
  python3 -m venv ~/venv
  # The pinned certifi has left PyPI, so another one stands in; all else is as FlashProve pins it.
  pip install -q certifi==2026.11.20; grep -v ^certifi requirements.txt > ~/requirements; pip install -q --no-deps -r ~/requirements
  ./build.sh fetch
  mkdir -p out/wheel; grep ^flashinfer_python run/writer.txt | pip download --no-deps --require-hashes -d out/wheel -r /dev/stdin
  python3 -m zipfile -e out/wheel/flashinfer*.whl out/wheel; mv -nT out/wheel/flashinfer/data/cutlass ~/cutlass
  touch ~/.tools'
in_box python3 start.py build client verifier gpu
in_box python3 start.py build writer
in_box python3 start.py
