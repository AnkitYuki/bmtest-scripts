#!/usr/bin/env python3
from datasets import load_dataset
from tqdm import tqdm
import pandas as pd
from inference import query_model
from metrics import compute_qa_metrics
from judge import Judge

def evaluate_qa(config):
    dataset = load_dataset(config["dataset"]["name"], split=config["dataset"]["split"])
    dataset = dataset.select(range(config["dataset"]["sample_size"]))

    preds, refs = [], []
    judge = Judge(config["judge_model"]["name"])

    for item in tqdm(dataset):
        question = item["question"]
        gold = item["answers"]["text"][0]

        pred = query_model(question, config)

        preds.append(pred)
        refs.append(gold)

    metrics = compute_qa_metrics(preds, refs)

    results = []
    for i in range(len(preds)):
        judge_score = judge.score(dataset[i]["question"], refs[i], preds[i])
        results.append({**judge_score})

    df = pd.DataFrame(results)
    df["exact_match"] = metrics["exact_match"]
    df["f1"] = metrics["f1"]
    df.to_csv(f"{config['output_dir']}/qa_results.csv", index=False)
