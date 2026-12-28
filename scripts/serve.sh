#!/bin/bash
# Starts Patram 1.5 7B on port 8000 with the settings used for our results.
# Needs Linux, Docker with the NVIDIA container toolkit, and the model on disk (see README.md, "Run it on your own paper").
set -e
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; DIR="${PATRAM_DIR:-$HOME/Patram1.5-7B}"
[ -f "$DIR/vllm_patch/register_arch.py" ] || { echo "Download the model first:  hf download bharatgenai/Patram1.5-7B --local-dir $DIR"; exit 1; }
command -v docker >/dev/null || { echo "Docker is missing: https://docs.docker.com/engine/install/"; exit 1; }
sudo USER=root MAXLEN="${MAXLEN:-12288}" GPUUTIL="${GPUUTIL:-0.90}" SEQS="${SEQS:-48}" BATCH="${BATCH:-8192}" bash "$HERE/launch_patram.sh" 0 8000 "$DIR"
echo "Loading Patram. This takes 2 to 5 minutes."
for i in $(seq 200); do curl -s -m 2 localhost:8000/health >/dev/null && { echo "Patram is ready on port 8000"; exit 0; }; sleep 3; done
echo "Patram did not start. Look at:  sudo docker logs patram15-vllm-gpu0-root"; exit 1
