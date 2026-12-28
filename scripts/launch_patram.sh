#!/usr/bin/env bash
# Serve Patram 1.5 with vLLM 0.30.0 on one GPU. Started by serve.sh.
#   usage: launch_patram.sh <gpu> <port> <model folder>
# This is vllm_patch/launch_vllm.sh from the Patram 1.5 model (BharatGen, Apache 2.0). We changed three things: page length, memory
# and batch size can be set from outside; the patch is taken from the model folder; an earlier container of the same name is replaced.
# The stock image does not know the `patram15` architecture. Before serving, register_arch.py is run once in the image on
# copies of two vLLM files (the model registry and the arch-config convertor: it registers `patram15` and marks it as a
# model whose image tokens attend to each other bidirectionally). The copies and the patched model file are then mounted
# over the originals, so the serving container only reads them. This works with root and non-root (rootless) containers.
#   env: IMAGE (default vllm/vllm-openai:v0.30.0), HOST_NET=1
set -euo pipefail
GPU=${1:?gpu}; PORT=${2:?port}
CKPT=$(cd "${3:?model folder}" && pwd)
HERE="$CKPT/vllm_patch"   # absolute path; mounted read-only at /model in the container
IMAGE=${IMAGE:-vllm/vllm-openai:v0.30.0}
SITE=/usr/local/lib/python3.12/dist-packages/vllm
NAME="patram15-vllm-gpu${GPU}-${USER:-user}"

# HOST_NET=1 uses host networking (for machines where the docker bridge is broken); the server then listens on <port> itself.
if [ "${HOST_NET:-0}" = 1 ]; then NET="--network host"; CPORT=$PORT; else NET="-p ${PORT}:8000"; CPORT=8000; fi

# 1. Patched copies of the two vLLM files, made inside the image (no host Python needed).
WORK=$(mktemp -d "${TMPDIR:-/tmp}/patram15-vllm.XXXXXX"); chmod 777 "$WORK"
docker run --rm -v "$WORK:/out" -v "$HERE:/patram_patch:ro" --entrypoint bash "$IMAGE" -c "
set -e
mkdir -p /out/model_executor/models /out/transformers_utils
cp $SITE/model_executor/models/registry.py /out/model_executor/models/
cp $SITE/transformers_utils/model_arch_config_convertor.py /out/transformers_utils/
VLLM_SITE=/out python3 /patram_patch/register_arch.py
chmod -R a+rX /out"

docker rm -f "$NAME" >/dev/null 2>&1 || true   # only the one this script started before
# 2. Serve. HOME and the cache variables point at /tmp so a non-root container can write them.
docker run -d --name "$NAME" --gpus "\"device=${GPU}\"" --ipc=host \
  -v "$CKPT:/model:ro" -v "$HERE:/patram_patch:ro" \
  -v "$HERE/patram15_vllm0.30.0_patched.py:$SITE/model_executor/models/patram15.py:ro" \
  -v "$WORK/model_executor/models/registry.py:$SITE/model_executor/models/registry.py:ro" \
  -v "$WORK/transformers_utils/model_arch_config_convertor.py:$SITE/transformers_utils/model_arch_config_convertor.py:ro" \
  -e HOME=/tmp -e HF_HOME=/tmp/hf -e XDG_CACHE_HOME=/tmp/cache -e VLLM_CACHE_ROOT=/tmp/vllm_cache \
  -e TRITON_CACHE_DIR=/tmp/triton -e TORCHINDUCTOR_CACHE_DIR=/tmp/inductor \
  $NET --entrypoint bash "$IMAGE" -c "
exec vllm serve /model \
  --served-model-name patram \
  --port $CPORT \
  --dtype bfloat16 \
  --max-model-len ${MAXLEN:-6144} \
  --gpu-memory-utilization ${GPUUTIL:-0.95} \
  --limit-mm-per-prompt '{\"image\": 5, \"video\": 0}' \
  --chat-template /patram_patch/chat_template_trained.jinja \
  --max-num-batched-tokens ${BATCH:-8192} \
  --max-num-seqs ${SEQS:-16} \
  --trust-remote-code"
