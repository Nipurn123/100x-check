#!/bin/bash
# Starts Patram 1.5 7B on port 8000 with the settings used for our results. Needs Docker, an NVIDIA GPU with 24 GB or more, and access to the model on Hugging Face.
set -e
DIR="${PATRAM_DIR:-$HOME/Patram1.5-7B}"
[ -d "$DIR" ] || { echo "Download the model first:  hf download bharatgenai/Patram1.5-7B --local-dir $DIR"; exit 1; }
cd "$DIR/vllm_patch"
sudo USER=root MAXLEN=12288 GPUUTIL="${GPUUTIL:-0.90}" SEQS=24 BATCH=8192 bash launch_l4.sh 0 8000 "$DIR"
until curl -s -m 2 localhost:8000/health >/dev/null; do sleep 3; done; echo "Patram is ready on port 8000"
