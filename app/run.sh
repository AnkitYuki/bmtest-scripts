#!/bin/bash

DATASET="datasets/squad_genai_perf_300_mixed.json"
NPROMPTS=300
while true; do
    read -p "Did you update __METADATA__.json file? (y/n) " yn
    case $yn in
        [Yy]* ) echo "Starting GenAI quality evaluation..."; break;;
        [Nn]* ) echo "Exiting..."; exit;;      #
        * ) echo "Invalid response, please enter yes or no.";; # Default case, loop continues
    esac
done

export MOCK_RUN="no"

 PREFIX="cw-ngpu-q"

 RUN_ID="${PREFIX}-$(date +%Y-%m-%dT%H%M)"

 python3 cw-qualitymain.py "${RUN_ID}" "${DATASET}" "${NPROMPTS}"

if [[ "${MOCK_RUN}" == "no" ]]; then
    sudo python3 uploadS3.py "${RUN_ID}"
    echo "${RUN_ID}_metadata.json, ${RUN_ID}_rundata.csv, ${RUN_ID}_averaged.csv, ${RUN_ID}_report.pdf to S3, ${RUN_ID}_hallucination_heatmap.png to S3"
fi

echo "Evaluation completed."
