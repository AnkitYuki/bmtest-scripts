#!/bin/bash
echo "starting vllm judge......"
python -m vllm.entrypoints.openai.api_server \
  --model mistralai/Mistral-7B-Instruct-v0.2 \
  --tensor-parallel-size 1 \
  --port 9000 \
  --gpu-memory-utilization 0.3
