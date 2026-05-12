#!/usr/bin/env bash
set -x
curl http://${host_ip}:5080/health
curl http://${host_ip}:5080/v1/models
curl http://${host_ip}:6080/health
curl http://${host_ip}:6080/v1/models
set +x

