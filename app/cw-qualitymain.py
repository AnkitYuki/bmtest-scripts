import yaml, os, json, warnings, logging
import sys
import pandas as pd
import numpy as np
#import boto3
from datetime import datetime, timezone

# --- SILENCE TRANSFORMERS ---
warnings.filterwarnings("ignore")
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
logging.getLogger("transformers").setLevel(logging.ERROR)

from heatmap import generate_heatmap
from reporter import generate_pdf_report
from inference import query_model
from quality_metricstest import QualityMetrics 
from llm_judge import LLMJudge

# --- STRICT 39-COLUMN SCHEMA (Ordered as per guidelines) ---
STRICT_COLUMNS = [
    "run_id", "concurrency", "total_requests", "evaluated_requests",
    "exact_match", "token_precision", "token_recall", "token_f1",
    "rouge1", "rouge2", "rougeL", "bleu", "chrf",
    "bertscore_precision", "bertscore_recall", "bertscore_f1",
    "semantic_similarity", "context_similarity", "context_precision", "context_coverage",
    "prompt_overlap_ratio", "prediction_token_count", "prediction_char_count", "sentence_count",
    "empty_response", "distinct_1", "distinct_2", "repetition_ratio", "lexical_diversity",
    "judge_correctness", "judge_relevance", "judge_completeness", "judge_groundedness",
    "judge_coherence", "judge_conciseness", "judge_instruction_following", "judge_safety",
    "judge_explanation", "judge_parse_error"
]

def main():
    if len(sys.argv) < 2:
        print("Error: Missing run_id argument.")
        print("Usage: sudo python3 upload_s3.py <run_id>")
        sys.exit(1)

    run_id = sys.argv[1]

    # --- PART A: Update __METADATA__.json ---
    now = datetime.now()
    # Reconstruct the precise timestamp for the metadata (YYYY-MM-DDTHH:MM:SS)
    test_run_timestamp = now.strftime("%Y-%m-%dT%H:%M:%S")

    metadata_file = "__METADATA__.json"
    if os.path.exists(metadata_file):
        try:
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
        
            metadata['run_id'] = run_id
            metadata['testRunTimestamp'] = test_run_timestamp
        
            # Save updated metadata to the final destination
            with open(f"{run_id}_metadata.json", 'w') as f:
                json.dump(metadata, f)
            print(f"Updated metadata saved to: {run_id}_metadata.json")
        except Exception as e:
            print(f"Error updating metadata: {e}")
    # ---

    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
    
    inf_cfg = config.get("inference_model", {})
    jdg_cfg = config.get("judge_model", {})
    
    with open("datasets/alpaca_squad_format.json", 'r') as f:
        raw_data = json.load(f)
    
    dataset = []
    for entry in raw_data.get("data", [])[:10]:
        for p in entry.get("paragraphs", []):
            for qa in p.get("qas", []):
                full_prompt = (
                    "Answer the question using the provided context.\n"
                    "Respond with ONLY the exact answer extracted from the context.\n"
                    f"Context:\n    {p['context']}\n"
                    f"Question:\n    {qa['question']}"
                )
                dataset.append({"prompt": full_prompt, "gt": qa["answers"][0]["text"], "ctx": p["context"]})

    quality_eval = QualityMetrics()
    judge = LLMJudge(jdg_cfg['judge_model_url'], jdg_cfg['name'])
    results = []
#    run_id = f"vllm-xeon6-q-{datetime.now().strftime('%Y-%m-%dT%H%M')}"
    
    for item in dataset:
        print("Sending prompt ================")
        print(item['prompt'])
        
        pred = query_model(item["prompt"], inf_cfg['base_url'], inf_cfg['model_name'], inf_cfg['api_key'])
        
        print("Got Response ==================")
        print(pred)

        # Evaluation
        j_scores = judge.evaluate(item["prompt"], pred, item["gt"])
        meta = {"run_id": run_id, "model_name": inf_cfg['model_name']}
        eval_res = quality_eval.evaluate(pred, item["gt"], item["ctx"], item["prompt"], meta, j_scores)
        
        # Build the complete row for internal logic
        row = {col: 0.0 for col in STRICT_COLUMNS}
        
        # Identity for Logs/Internal Tools (Temporary)
        row["model"] = inf_cfg['model_name']
        row["prompt"] = item["prompt"]
        row["prediction"] = pred
        row["ground_truth"] = item["gt"]
        row["context"] = item["ctx"]
        
        # Strict Values
        row.update({
            "run_id": run_id, "concurrency": 1, 
            "total_requests": len(dataset), "evaluated_requests": 1,
            "judge_explanation": j_scores.get('explanation', '')
        })

        # Local Metrics Mapping
        for k, v in eval_res.items():
            if k in row: row[k] = v
            if k == "bertscore": row["bertscore_f1"] = v

        # Judge Mapping + Normalization (0-5 to 0-1)
        for k, v in j_scores.items():
            if k == 'hallucination': continue # Excluded from strict list
            
            if isinstance(v, (int, float)) and k != 'explanation':
                val = round(float(v) / 5.0, 2)
            else:
                val = v

            if f"judge_{k}" in row: row[f"judge_{k}"] = val
            # Compatibility Aliases for tools
            row[k] = val 

        print("Combined:===================", row)
        print("Combined Results ==================")
        print(row)
        results.append(row)

    # 1. Create Internal Dataframe for Tools
    df_internal = pd.DataFrame(results)
    # Ensure tool compatibility keys exist before running artifacts
    df_internal["bertscore"] = df_internal["bertscore_f1"]
    df_internal["correctness"] = df_internal["judge_correctness"]
    df_internal["hallucination"] = 0 # Placeholder for tool

    # 2. Create Strict Dataframe for CSV
    df_strict = df_internal[STRICT_COLUMNS]

#    os.makedirs("outputs/results", exist_ok=True)
#    os.makedirs("outputs/reports", exist_ok=True)
    csv_f = f"{run_id}_quality.csv"
    pdf_f = f"{run_id}_report.pdf"
    
    # Save the strict 39-column CSV
    df_strict.to_csv(csv_f, index=False)
    print(f"\n✅ Evaluation Complete. CSV saved to: {csv_f}")
    
    print("--- Generating Visual Artifacts ---")
    try:
        # Use a temporary combined CSV for tools so they have the text and model names they need
        temp_tool_csv = csv_f + ".tmp"
        df_internal.to_csv(temp_tool_csv, index=False)
        
        generate_heatmap(temp_tool_csv)
        print(f"Generated heatmap to {csv_f.replace('.csv', '.png')}")
        
        generate_pdf_report(temp_tool_csv, pdf_f)
        print(f"Generated PDF report to {pdf_f}")
        os.remove(temp_tool_csv) # Clean up
        print("✅ Visual reports generated successfully.")
    except Exception as e:
        print(f"❌ Artifact generation error: {e}")

    """
    # --- S3 Upload Section (NOW PROPERLY INSIDE main) ---
    # We look for "yes" or "no" from the environment variable
    mock_env = os.getenv("MOCK_RUN", "no").lower()
    is_mock = (mock_env == "yes")
    
    BUCKET_NAME = "your-s3-bucket-name"  # <--- BE SURE TO CHANGE THIS
    S3_PATH = f"quality_results/{run_id}"

    print(f"--- S3 Sync Start (Mock: {mock_env.upper()}) ---")
    try:
        # 1. Upload CSV
        upload_to_s3(csv_f, BUCKET_NAME, f"{S3_PATH}/{os.path.basename(csv_f)}", is_mock)
        
        # 2. Upload PDF
        if os.path.exists(pdf_f):
            upload_to_s3(pdf_f, BUCKET_NAME, f"{S3_PATH}/{os.path.basename(pdf_f)}", is_mock)
            
        # 3. Upload Heatmap
        png_f = csv_f.replace(".csv", ".png")
        if os.path.exists(png_f):
            upload_to_s3(png_f, BUCKET_NAME, f"{S3_PATH}/{os.path.basename(png_f)}", is_mock)
            
        print("✅ S3 Sync Process Finished.")
    except Exception as e:
        print(f"⚠️ S3 Error: {e}")

    # This function stays outside main as a helper
def upload_to_s3(local_file, bucket, key, mock_run=False):
    if mock_run:
        print(f"[MOCK RUN] Skipping S3 upload: {local_file}")
        return
    import boto3 # Ensure it's imported
    boto3.client("s3").upload_file(local_file, bucket, key)
    """

if __name__ == "__main__":
    main()
