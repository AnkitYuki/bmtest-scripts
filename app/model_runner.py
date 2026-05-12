#!/usr/bin/env python3
import subprocess
import tempfile
import pandas as pd
from evaluator.inference import query_model

def run_code(code):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py") as f:
        f.write(code.encode())
        fname = f.name
    try:
        result = subprocess.run(["python3", fname], capture_output=True, timeout=5)
        return result.returncode == 0
    except:
        return False

def evaluate_code(config):
    problems = [{"prompt": "Write a function that returns square of x"}]

    results = []
    for p in problems:
        pred = query_model(p["prompt"], config)
        success = run_code(pred)
        results.append({"unit_test_pass": success})

    df = pd.DataFrame(results)
    df.to_csv(f"{config['output_dir']}/code_results.csv", index=False)
