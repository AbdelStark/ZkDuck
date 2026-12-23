#!/bin/bash
#SBATCH --job-name=zkduck-full --partition=main --constraint=h100 --gres=gpu:8 --exclusive --mem=0 --time=12:00:00
#SBATCH --output=%x-%j.out
# From Llama 4 Maverick's weights to a proved robot order. NEVER RUN. Submit it only once whoever runs the cluster has agreed:
# it takes the whole 8 x H100 node.
#   sbatch full.sbatch CHECKPOINT DISK QUESTION OUT
# CHECKPOINT: the released weights (the licence and the download are the user's call). DISK: a new folder on a LOCAL disk with 3.5 TB
# free; PRF keys may not lie on a network disk (faults.py; RESEARCH U11).
# QUESTION: prompt.txt. OUT.tar.gz: what `make order-cards` takes. Needs build.sbatch done.
# --unkept: keys of our own, checked by FlashProve's native verifier without Lean (ADR 0002). --published would want Lean's programs.
# shellcheck disable=SC2174  # the folder itself is what must be private
set -euo pipefail
. ./env.sh
checkpoint=${1:?} disk=${2:?} question=$(realpath "${3:?}") out=${4:?} J=$SLURM_SUBMIT_DIR
[ -f "$checkpoint/config.json" ] || { echo "no weights in $checkpoint" >&2; exit 3; }
mkdir -p -m 700 "$disk"
[ "$(stat -f -c %T "$disk")" != ceph ] || { echo "$disk is on ceph" >&2; exit 3; }
[ -e "$disk/run" ] || [ "$(df -B1G --output=avail "$disk" | tail -1)" -ge 3500 ] || { echo "$disk has less than 3.5 TB free" >&2; exit 3; }
outdir=$(dirname "$out")
export BOX_STATE=$disk/state BOX_BINDS=$checkpoint,$disk,$outdir
mkdir -p -m 700 "$BOX_STATE"
nvidia-smi --query-gpu=name,driver_version,ecc.mode.current --format=csv
in_box python3 start.py all "$checkpoint" "$disk/run" --spec fastest --unkept --exact   # goes on behind the last step that ended
S=$disk/run/site P=$disk/pins.$SLURM_JOB_ID
mkdir "$P"; cp -R "$S/text" "$P/text"; in_box python3 "$J/pins.py" "$S" > "$P/commitments.json"
in_box env FLASHPROVE="$FP" bash "$J/ask.sh" "$P" "$question" "$P/asked"
in_box bash "$J/prove.sh" "$S" "$P/asked/asked.jsonl" "$out"
in_box python3 -I check.py "$out/public/kit.txz" "$out/commitments.json" "$out/folder" --requests "$out/requests.jsonl" --text "$out/text" --exact --unkept
