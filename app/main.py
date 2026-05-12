#!/usr/bin/env python3i
import yaml
import os
#from qa import evaluate_qa
#from summarization import evaluate_summarization
#from code import evaluate_code
#from benchmark import multi_run_evaluation
from heatmap import generate_heatmap
from reporter import generate_pdf_report
from drift import compute_drift
from grafana_exporter import push_metrics
from squad_loader import load_squad_dataset
from inference import query_model
from ground_truth_evaluator import GroundTruthEvaluator
from quality_metrics import QualityMetrics
from llm_judge import LLMJudge
import pandas as pd
import uuid
from datetime import datetime, timezone
import logging
import transformers
import boto3

# Suppress harmless Hugging Face warnings
transformers.logging.set_verbosity_error()


def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)


# ==========================================================
# S3 Upload (Mock Aware)
# ==========================================================
def upload_to_s3(local_file, bucket, key, mock_run=False):
    if mock_run:
        print(f"[MOCK RUN] Skipping S3 upload: {local_file}")
        return

#    session = boto3.Session(profile_name="my-longrun")
#    s3 = session.client("s3")
#    boto3.client("s3").upload_file(local_file, bucket, key)
    
    s3 = boto3.client('s3')
    s3.upload_file(local_file, bucket, key)

def main():

    config = load_config()
    # Extract variables to local variables
    task = config.get("task")

    BUCKET_NAME=f"cw-genai-bm-results"
    
    datasetConfig = config.get("datasetConfig", {})
    datasetName = datasetConfig.get("name")
    datasetSampleSize = datasetConfig.get("sampleSize")
    datasetSplit = datasetConfig.get("split")

    # Inference model
    inference_model = config.get("inference_model", {})
    inference_endpoint_type = inference_model.get("endpoint_type")
    inference_base_url = inference_model.get("base_url")
    inference_api_key = inference_model.get("api_key")
    inference_model_name = inference_model.get("model_name")

    # Judge model
    judge_model = config.get("judge_model", {})
    judge_model_url = judge_model.get("judge_model_url")
    judge_model_name = judge_model.get("name")

    # Output directory
    output_dir = config.get("output_dir")


    if not os.path.exists(config["output_dir"]):
        os.makedirs(config["output_dir"])

    ##if task == "qa":
    ##    evaluate_qa(config)
    ##elif task == "summarization":
    ##    evaluate_summarization(config)
    ##elif task == "code":
    ##    evaluate_code(config)
    ##else:
    ##    raise ValueError("Invalid task")

    #dataset = load_dataset(...)
    #summary = multi_run_evaluation(dataset, predictor, runs=3)
    #generate_heatmap("outputs/multi_run_results.csv")
    #generate_pdf_report("outputs/multi_run_results.csv")
    #drift_score = compute_drift(
    #    "outputs/previous_run.csv",
    #    "outputs/multi_run_results.csv"
    #)
    #push_metrics("outputs/multi_run_results.csv",
    #             gateway_url="http://your-prometheus-gateway:9091")

    print ("datasetnName:",datasetName)
#    dataset = load_squad_dataset(datasetName,  datasetSplit, datasetSampleSize)
#    dataset = load_squad_dataset("datasets/squad_genai_perf.json", datasetSplit, datasetSampleSize)
    dataset = load_squad_dataset("datasets/alpaca_squad_format.json", datasetSplit, datasetSampleSize)
    gt_eval = GroundTruthEvaluator()
    quality_eval = QualityMetrics()
    judge = LLMJudge(judge_model_url,judge_model_name)


    results = []

#    run_id = str(uuid.uuid4())
    batch_time = datetime.now().strftime("%Y-%m-%dT%H%M")
    batch_prefix = f"vllm-xeon6-q-{batch_time}"

    run_id = f"{batch_prefix}"
    print ("run_id:",run_id)
    timestamp = datetime.now(timezone.utc)
#    timestamp = datetime.utcnow()

    for item in dataset:
        prompt = item["prompt"]
        ground_truth = item["ground_truth"]
    
        print("Sending prompt ================")
        print(prompt)
    
        try:
            prediction = query_model(
                prompt,
                inference_base_url,
                inference_model_name,
                inference_api_key
            )
    
        except Exception as e:
            print("Inference error:", e)
            prediction = ""
    
        print("Got Response ==================")
        print(prediction)
    
        # Ground truth metrics
        try:
            gt_scores = gt_eval.evaluate(prediction, ground_truth)
        except Exception as e:
            print("GT metric error:", e)
            gt_scores = {
                "exact_match": None,
                "f1": None
            }
    
        # semantic / embedding metrics
        try:
            quality_scores = quality_eval.evaluate(prediction, ground_truth)
        except Exception as e:
            print("Quality metric error:", e)
            quality_scores = {
                "semantic_similarity": None
            }
    
        # LLM judge
        try:
            judge_scores = judge.evaluate(prompt, prediction, ground_truth)
    
            if "judge_parse_error" in judge_scores:
                raise ValueError("Judge parse error")
    
        except Exception as e:
    
            print("Judge error:", e)
    
            judge_scores = {
                "judge_correctness": None,
                "judge_relevance": None,
                "judge_completeness": None,
                "judge_hallucination": None,
                "judge_clarity": None,
                "judge_explanation": "judge failed"
            }
    
        combined = {
            "run_id": run_id,
            "timestamp": timestamp,
            "model": inference_model_name,
            "prompt": prompt,
            "prediction": prediction,
            "ground_truth": ground_truth,
            **gt_scores,
            **quality_scores,
            **judge_scores
        }

        print("Combined:===================", combined)
        results.append(combined)
    
        print("Combined Results ==================")
        print(combined)
    
    
    # Safety check
    if len(results) == 0:
        raise RuntimeError("No evaluation results generated")
    
    
    df = pd.DataFrame(results)

    # Optional: explicitly ensure prompt is string
    df['prompt'] = df['prompt'].astype(str)
    df['prompt'] = df['prompt'].str.replace("\n", " ")
    
    df.to_csv(
        f"outputs/results/{run_id}_quality.csv",
        index=False
    )
    
    print(f"Saved results to outputs/results/{run_id}_quality.csv")

    generate_heatmap(f"outputs/results/{run_id}_quality.csv")
    print(f"Generated heatmap to outputs/results/{run_id}_quality.csv")

    generate_pdf_report(
        f"outputs/results/{run_id}_quality.csv",
        "outputs/reports/evaluation_report.pdf"
    )
    
    print("Generated PDF report")

    csv_filename = f"outputs/results/{run_id}_quality.csv"
    try:
        upload_to_s3(csv_filename, BUCKET_NAME, f"quality/averaged/{run_id}_quality.csv", mock_run=False)
        print(f"Runs uploaded to S3 Bucket: {BUCKET_NAME} quality/averaged/{run_id}_quality.csv")
    except Exception:
        print(f"Runs failed to upload to S3 Bucket: {BUCKET_NAME} quality/averaged/{run_id}_quality.csv")

if __name__ == "__main__":
    main()
