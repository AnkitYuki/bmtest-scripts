#!/usr/bin/env python3
"""
GenAI EvalQ Platform — OPEA Concurrency Sweep Evaluator
Author: Senior AI Engineer
Architecture: Concurrency Sweep → Inference → GT Metrics → Quality Metrics → LLM Judge → Reports
"""

import os
import yaml
import pandas as pd
import concurrent.futures
from datetime import datetime
import uuid
import requests
import json
import time
import statistics
import logging
import transformers

# Suppress harmless Hugging Face warnings
transformers.logging.set_verbosity_error()


# Import evaluation modules
from squad_loader import load_squad_dataset
from inference import query_model
from ground_truth_evaluator import GroundTruthEvaluator
from quality_metrics import QualityMetrics
from reporter import generate_pdf_report
from heatmap import generate_heatmap
from grafana_exporter import push_metrics

# =====================================================================
# GLOBAL INITIALIZATION — Heavy models loaded ONCE to avoid OOM
# =====================================================================
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

gt_evaluator = GroundTruthEvaluator()
q_metrics = QualityMetrics()

judge_url        = config['judge_model']['judge_model_url']
judge_model_name = config['judge_model']['name']
inference_cfg    = config['inference_model']

print(f"[INIT] Inference endpoint : {inference_cfg['base_url']}")
print(f"[INIT] Judge endpoint     : {judge_url}")


# =====================================================================
# API JUDGE — Routes to remote vLLM endpoint, no local model load
# =====================================================================
def get_judge_scores_via_api(question: str, ground_truth: str, prediction: str) -> dict:
    """
    Calls the remote LLM judge endpoint (Mistral-7B via vLLM).
    Returns a dict with keys: correctness, relevance, hallucination.
    Falls back to 0.0 values on any failure to avoid crashing the sweep.
    """
    prompt = f"""You are a strict evaluation system. Score the candidate answer only based on the reference.

Query: {question}
Reference Answer: {ground_truth}
Candidate Answer: {prediction}

Return ONLY a valid JSON object with these exact keys and float values between 0.0 and 1.0:
{{
  "correctness": <float>,
  "relevance": <float>,
  "hallucination": <float>
}}

Rules:
- correctness: How factually accurate is the candidate vs the reference?
- relevance: How relevant is the candidate to the query?
- hallucination: How much does the candidate state things NOT in the reference? (higher = more hallucination)
- Return JSON only. No explanation, no markdown, no extra text.
"""
    payload = {
        "model": judge_model_name,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.0,
        "max_tokens": 120
    }

    try:
        response = requests.post(judge_url, json=payload, timeout=45)
        response.raise_for_status()
        content = response.json()['choices'][0]['message']['content'].strip()

        # Use rindex to find the LAST closing brace — handles nested objects safely
        start = content.index("{")
        end   = content.rindex("}") + 1
        raw_scores = json.loads(content[start:end])

        # Normalize keys to lowercase, clamp values to [0.0, 1.0]
        normalized = {}
        for k, v in raw_scores.items():
            normalized[k.lower().strip()] = float(max(0.0, min(1.0, v)))

        # Ensure all three required keys exist
        for key in ("correctness", "relevance", "hallucination"):
            normalized.setdefault(key, 0.0)

        normalized["judge_parse_error"] = 0
        return normalized

    except (json.JSONDecodeError, ValueError, KeyError) as e:
        print(f"  [JUDGE] Parse error: {e}")
        return {"correctness": 0.0, "relevance": 0.0, "hallucination": 0.0, "judge_parse_error": 1}
    except requests.exceptions.Timeout:
        print(f"  [JUDGE] Timeout after 45s")
        return {"correctness": 0.0, "relevance": 0.0, "hallucination": 0.0, "judge_parse_error": 1}
    except Exception as e:
        print(f"  [JUDGE] Unexpected error: {e}")
        return {"correctness": 0.0, "relevance": 0.0, "hallucination": 0.0, "judge_parse_error": 1}


# =====================================================================
# WORKER — Executed per-thread inside the concurrency sweep
# =====================================================================
def process_item_concurrently(item: dict, concurrency_level: int) -> dict:
    """
    Full evaluation pipeline for a single SQuAD item:
      1. Inference  → Llama-3 via OpenAI-compatible API
      2. GT Metrics → GroundTruthEvaluator (rouge, bleu, bertscore)
      3. Quality    → QualityMetrics (semantic_similarity, exact_match, etc.)
      4. Judge      → Remote Mistral-7B via API
      5. Combine    → Single canonical dict for CSV row
    """
    run_id    = str(uuid.uuid4())[:8]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    prompt       = item['prompt']
    ground_truth = item['ground_truth']
    question     = item['question']

    # ── Step 1: Inference ──────────────────────────────────────────────
    inference_error = 0
    latency_ms      = 0.0
    t_start = time.time()
    try:
        prediction = query_model(
            prompt,
            inference_cfg['base_url'],
            inference_cfg['model_name'],
            api_key=inference_cfg.get('api_key')
        )
    except Exception as e:
        prediction      = ""
        inference_error = 1
        print(f"  [INFERENCE] Error for run {run_id}: {e}")
    finally:
        latency_ms = round((time.time() - t_start) * 1000, 2)

    # ── Step 2: Ground Truth Metrics ───────────────────────────────────
    try:
        gt_scores = gt_evaluator.evaluate(prediction, ground_truth)
    except Exception as e:
        print(f"  [GT] Error: {e}")
        gt_scores = {"rouge1": 0.0, "rougeL": 0.0, "bleu": 0.0, "bertscore": 0.0}

    # ── Step 3: Quality Metrics ────────────────────────────────────────
    try:
        quality_scores = q_metrics.evaluate(prediction, ground_truth)
        # Rename to avoid collision with gt_scores rougeL/bertscore
        quality_scores = {
            f"quality_{k}": v for k, v in quality_scores.items()
        }
    except Exception as e:
        print(f"  [QUALITY] Error: {e}")
        quality_scores = {}

    # ── Step 4: LLM Judge ──────────────────────────────────────────────
    judge_scores = get_judge_scores_via_api(question, ground_truth, prediction)

    # ── Step 5: Combine into canonical row ────────────────────────────
    combined = {
        # Identity
        "run_id"            : run_id,
        "timestamp"         : timestamp,
        "model"             : inference_cfg['model_name'],
        "concurrency_level" : concurrency_level,
        "question"          : question,
        "ground_truth"      : ground_truth,
        "prompt"            : prompt,
        "prediction"        : prediction,
        # Runtime metadata
        "latency_ms"        : latency_ms,
        "inference_error"   : inference_error,
        # Metrics (gt → quality → judge, prefixed to prevent collision)
        **gt_scores,
        **quality_scores,
        **judge_scores,
    }

    print(f"  [DONE] run_id={run_id} | concurrency={concurrency_level} "
          f"| latency={latency_ms}ms | correctness={judge_scores.get('correctness', 'N/A')}")
    return combined


# =====================================================================
# SWEEP AGGREGATES — Per-concurrency-level summary for benchmarking
# =====================================================================
def compute_sweep_summary(results: list[dict]) -> list[dict]:
    """
    Groups results by concurrency_level and computes P50/P95 latency
    plus mean scores. Returns a list of summary dicts → run_summary.json
    """
    df = pd.DataFrame(results)
    summary_rows = []

    for level, group in df.groupby("concurrency_level"):
        latencies = group["latency_ms"].dropna().tolist()
        row = {
            "concurrency_level"  : level,
            "sample_count"       : len(group),
            "latency_p50_ms"     : round(statistics.median(latencies), 2) if latencies else 0,
            "latency_p95_ms"     : round(sorted(latencies)[int(len(latencies) * 0.95)] if len(latencies) >= 20 else max(latencies or [0]), 2),
            "latency_mean_ms"    : round(statistics.mean(latencies), 2) if latencies else 0,
            "inference_error_rate": round(group["inference_error"].mean(), 3),
            "judge_parse_error_rate": round(group["judge_parse_error"].mean(), 3),
            "mean_correctness"   : round(group["correctness"].mean(), 3),
            "mean_relevance"     : round(group["relevance"].mean(), 3),
            "mean_hallucination" : round(group["hallucination"].mean(), 3),
            "mean_rouge1"        : round(group["rouge1"].mean(), 3) if "rouge1" in group else None,
            "mean_rougeL"        : round(group["rougeL"].mean(), 3) if "rougeL" in group else None,
            "mean_bertscore"     : round(group["bertscore"].mean(), 3) if "bertscore" in group else None,
        }
        summary_rows.append(row)
        print(f"\n[SWEEP SUMMARY] Concurrency={level} | "
              f"P50={row['latency_p50_ms']}ms | P95={row['latency_p95_ms']}ms | "
              f"Correctness={row['mean_correctness']}")

    return summary_rows


# =====================================================================
# MAIN
# =====================================================================
def main():
    print("\n" + "="*60)
    print("  GenAI EvalQ — OPEA Concurrency Sweep")
    print("="*60)

    # Load dataset
    dataset = load_squad_dataset(
        config['datasetFileName'],
        config['datasetConfig']['split'],
        config['datasetConfig']['sampleSize']
    )
    print(f"[DATASET] Loaded {len(dataset)} samples\n")

    results            = []
    concurrency_levels = [1,2,4,8,16,32,64,128,256,512,1024]

    # ── Concurrency Sweep ──────────────────────────────────────────────
    for level in concurrency_levels:
        print(f"\n{'─'*50}")
        print(f"  OPEA Sweep — Concurrency Level: {level}")
        print(f"{'─'*50}")

        # Take a batch of `level` items (cycle through dataset if needed)
        batch = [dataset[i % len(dataset)] for i in range(level)]

        with concurrent.futures.ThreadPoolExecutor(max_workers=level) as executor:
            futures = {
                executor.submit(process_item_concurrently, item, level): item
                for item in batch
            }
            for future in concurrent.futures.as_completed(futures):
                try:
                    results.append(future.result())
                except Exception as e:
                    print(f"  [THREAD] Unhandled exception: {e}")

    # ── Safety Check ───────────────────────────────────────────────────
    if not results:
        raise RuntimeError("No evaluation results generated — check inference and judge endpoints.")

    # ── Build DataFrame ────────────────────────────────────────────────
    df = pd.DataFrame(results)
    df['prompt']     = df['prompt'].astype(str).str.replace("\n", " ", regex=False)
    df['prediction'] = df['prediction'].astype(str).str.replace("\n", " ", regex=False)

    # ── Output Directories ─────────────────────────────────────────────
    os.makedirs("outputs/results",  exist_ok=True)
    os.makedirs("outputs/reports",  exist_ok=True)
    os.makedirs("outputs/summary",  exist_ok=True)

    csv_path = "outputs/results/quality_results.csv"
    df.to_csv(csv_path, index=False)
    print(f"\n[OUTPUT] CSV saved → {csv_path}  ({len(df)} rows, {len(df.columns)} columns)")

    # ── Sweep Summary JSON ─────────────────────────────────────────────
    summary = compute_sweep_summary(results)
    summary_path = "outputs/summary/run_summary.json"
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[OUTPUT] Run summary saved → {summary_path}")

    # ── Reports ────────────────────────────────────────────────────────
    try:
        generate_heatmap(csv_path)
        print("[OUTPUT] Heatmap generated")
    except Exception as e:
        print(f"[WARN] Heatmap failed: {e}")

    try:
        pdf_path = "outputs/reports/evaluation_report.pdf"
        generate_pdf_report(csv_path, pdf_path)
        print(f"[OUTPUT] PDF report saved → {pdf_path}")
    except Exception as e:
        print(f"[WARN] PDF report failed: {e}")

    try:
        gateway_url = config.get('prometheus', {}).get('pushgateway_url', '')
        if gateway_url:
            push_metrics(csv_path, gateway_url)
            print(f"[OUTPUT] Metrics pushed to Prometheus → {gateway_url}")
        else:
            print("[INFO] No Prometheus pushgateway configured — skipping Grafana export")
    except Exception as e:
        print(f"[WARN] Grafana export failed: {e}")

    print("\n" + "="*60)
    print("  Evaluation Complete")
    print("="*60)


if __name__ == "__main__":
    main()
