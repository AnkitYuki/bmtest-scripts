#!/bin/bash
#docker compose up --build

echo "Starting GenAI evaluation..."
export MOCK_RUN="no"

PREFIX="cw-ngpu-p"

RUN_ID="${PREFIX}-$(date +%Y-%m-%dT%H%M)"

python3 cw-qualitymain.py "${RUN_ID}"

sudo python3 ref_uploads3.py "${RUN_ID}"

echo "${RUN_ID}_metadata.json, ${RUN_ID}_quality.csv, ${RUN_ID}_report.pdf to S3"

echo "Evaluation completed."
