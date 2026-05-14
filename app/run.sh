#!/bin/bash
#docker compose up --build

echo "Starting GenAI evaluation..."
export MOCK_RUN="no"
python3 cw-qualitymain.py
echo "Evaluation completed."
