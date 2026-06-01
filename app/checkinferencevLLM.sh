#!/usr/bin/env bash
set -x
curl http://89.169.121.153:$1/health
echo
curl http://89.169.121.153:$1/v1/models
echo
curl http://89.169.121.153:$1/v1/chat/completions   -H "Content-Type: application/json"   -d '{"model":"meta-llama/Llama-3.3-70B-Instruct","messages":[{"role":"system","content":"You are a helpful assistant."},{"role":"user","content":"How many NBA titles did the Golden State Warriors win?"}],"temperature":0.6}' | jq "."

echo

curl http://89.169.121.153:$1/v1/chat/completions   -H "Content-Type: application/json"   -d '{"model":"meta-llama/Llama-3.3-70B-Instruct","messages":[{"role":"system","content":"You are a helpful assistant."},{"role":"user","content":"The human brain, with its approximately 86 billion neurons forming trillions of synaptic connections, remains one of the most complex and mysterious structures in the known universe. Despite decades of intensive neuroscientific research, we have only scratched the surface of understanding how this remarkable organ gives rise to consciousness, memory, emotion, creativity, and the full spectrum of human experience. Recent advances in neuroimaging technologies, combined with sophisticated computational modeling and artificial intelligence, are beginning to reveal new insights into brain function and organization. Brain-computer interfaces, once the realm of science fiction, are now becoming reality, with devices already enabling paralyzed patients to control robotic limbs and communicate through thought alone. The prospect of directly connecting human consciousness to digital systems raises profound philosophical, ethical, and practical questions about identity, privacy, and what it means to be human. As we develop increasingly sophisticated models of neural computation, we must also grapple with questions about machine consciousness and whether artificial systems could ever truly replicate or surpass human cognitive capabilities. Could you provide an exhaustive exploration of current neuroscience understanding, the most promising research directions, and the long-term implications of merging biological and artificial intelligence systems?"}],"temperature":0.6}' | jq -R -s 'gsub("data: b";"") | gsub("\\s+"; "") | split(",")'

echo
set +x
