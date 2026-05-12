#!/usr/bin/env python3
import evaluate

rouge = evaluate.load("rouge")
bertscore = evaluate.load("bertscore")
f1_metric = evaluate.load("f1")

def compute_qa_metrics(preds, refs):
    exact = sum([p.strip() == r.strip() for p, r in zip(preds, refs)]) / len(preds)
    f1 = f1_metric.compute(predictions=preds, references=refs)
    return {"exact_match": exact, "f1": f1["f1"]}

def compute_summary_metrics(preds, refs):
    r = rouge.compute(predictions=preds, references=refs)
    b = bertscore.compute(predictions=preds, references=refs, lang="en")
    return {
        "rougeL": r["rougeL"],
        "bert_f1": sum(b["f1"]) / len(b["f1"])
    }
