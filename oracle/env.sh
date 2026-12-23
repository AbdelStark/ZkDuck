# Sourced by the cluster jobs. ZK is this project's own folder on the cluster's shared disk; sbatch passes it on.
# shellcheck shell=bash
export ZK=${ZK:?set ZK to a folder of this project on your cluster}
FP=$ZK/FlashProve SIF=$ZK/toolchain.sif
in_box() { # runs its words in the container, with a home, caches and marks of its own; --nv if a GPU is there
  nv=; [ -e /dev/nvidia0 ] && nv=--nv
  APPTAINERENV_CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES-} apptainer exec $nv --cleanenv --no-home --bind "$ZK${BOX_BINDS:+,$BOX_BINDS}" --pwd "$FP" \
    --env "ZK=$ZK,ONE_USER=1,XDG_CACHE_HOME=$ZK/cache,XDG_STATE_HOME=${BOX_STATE:-$ZK/state},TMPDIR=${BOX_TMP:-/tmp}" \
    "$SIF" bash -c 'export HOME=$ZK/home; export PATH=$HOME/venv/bin:$HOME/.cargo/bin:$HOME/.elan/bin:$PATH; exec "$@"' box "$@"
}
