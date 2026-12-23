#!/bin/bash
#SBATCH --job-name=zkduck-toy --partition=main --constraint=h100 --gres=gpu:2 --cpus-per-task=24 --mem=120G --time=1:00:00
#SBATCH --output=%x-%j.out
# ask.sh and prove.sh, end to end on a made-up model (it proves nothing about Llama), then the client's check. Behind build.sbatch.
set -euo pipefail
. ./env.sh
T=/tmp/zkduck-toy.$SLURM_JOB_ID J=$SLURM_SUBMIT_DIR
trap 'rm -rf "$T"' EXIT  # PRF keys and marks need a local disk, not a network one
mkdir -m 700 "$T"; export BOX_STATE=$T/state; mkdir -m 700 "$BOX_STATE"
nvidia-smi --query-gpu=name,driver_version --format=csv
in_box python3 run/toy.py make "$T/toy" --fastest --cards
in_box python3 run/setup.py "$T/toy/maverick" "$T/toy/plan" "$T/site" --safeguards "$T/toy/guard" --cards
mkdir "$T/pins"; cp -R "$T/site/text" "$T/pins/text"
in_box python3 "$J/pins.py" "$T/site" > "$T/pins/commitments.json"
echo Hello > "$T/prompt"
in_box env FLASHPROVE="$ZK/FlashProve" bash "$J/ask.sh" "$T/pins" "$T/prompt" "$T/asked"
in_box bash "$J/prove.sh" "$T/site" "$T/asked/asked.jsonl" "$T/proved"
P=$T/proved
in_box python3 -I check.py "$P/public/kit.txz" "$P/commitments.json" "$P/folder" --requests "$P/requests.jsonl" --text "$P/text" --exact --toy
