#!/usr/bin/env python3
import os
import pandas as pd
from heatmap import generate_heatmap
from grafana_exporter import push_metrics

# Paths based on your successful run
CSV_INPUT = "outputs/results/quality_results.csv"
PROMETHEUS_URL = "http://localhost:9091" 

def main():
    if not os.path.exists(CSV_INPUT):
        print(f"Error: {CSV_INPUT} not found.")
        return

    # Load the data
    df = pd.read_csv(CSV_INPUT)
    
    # --- MAPPING TO MATCH DESIGN EXPECTATIONS ---
    # 1. Map 'prompt' to 'question' (Fixes Heatmap failure)
    if "prompt" in df.columns:
        df["question"] = df["prompt"]
    
    # 2. Map 'hallucination' to 'hallucination_score' (Fixes Heatmap & Grafana)
    if "hallucination" in df.columns:
        df["hallucination_score"] = df["hallucination"]

    # Save a temporary file that the original scripts can understand
    temp_file = "temp_compat_results.csv"
    df.to_csv(temp_file, index=False)

    print("--- Generating Heatmap ---")
    try:
        # Pass the temp file to the original heatmap function
        generate_heatmap(temp_file)
        print("Success! Check outputs/hallucination_heatmap.png")
    except Exception as e:
        print(f"Heatmap Failed: {e}")

    print("\n--- Pushing to Grafana ---")
    try:
        # Note: Ensure your Prometheus Pushgateway container is started!
        push_metrics(temp_file, PROMETHEUS_URL)
        print("Success! Metrics pushed to Prometheus.")
    except Exception as e:
        print(f"Grafana Export Failed: {e}")
        print("TIP: Is the Prometheus Pushgateway container running? Check 'docker ps'")

    # Clean up the temporary file
    if os.path.exists(temp_file):
        os.remove(temp_file)

if __name__ == "__main__":
    main()
