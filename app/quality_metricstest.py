import numpy as np
import pandas as pd
from evaluate import load
from bert_score import score as bert_score_fn
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from datetime import datetime, timezone

class QualityMetrics:
    def __init__(self):
        print("--- Initializing Quality Metric Engine (39-Column Compatible) ---")
        self.rouge = load("rouge")
        self.bleu = load("bleu")
        self.chrf = load("chrf")
        self.embed_model = SentenceTransformer('all-MiniLM-L6-v2')

    def evaluate(self, prediction, ground_truth, context, prompt, metadata, judge_scores):
        # 1. Calculate NLP Metrics
        results_rouge = self.rouge.compute(predictions=[prediction], references=[ground_truth])
        results_bleu = self.bleu.compute(predictions=[prediction], references=[ground_truth])
        P, R, F1 = bert_score_fn([prediction], [ground_truth], lang="en", verbose=False)
        
        emb1 = self.embed_model.encode([prediction])
        emb2 = self.embed_model.encode([ground_truth])
        sem_sim = float(cosine_similarity(emb1, emb2)[0][0])

        # 2. Construct the exact dictionary main.py produces
        return {
            "run_id": metadata.get("run_id"),
            "timestamp": datetime.now(timezone.utc),
            "model": metadata.get("model_name"),
            "prompt": prompt,
            "prediction": prediction,
            "ground_truth": ground_truth,
            "rouge1": results_rouge["rouge1"],
            "rougeL": results_rouge["rougeL"],
            "bleu": results_bleu["bleu"],
            "bertscore": float(F1[0]),
            "semantic_similarity": sem_sim,
            "bertscore_f1": float(F1[0]),
            "exact_match": 1 if prediction.strip().lower() == ground_truth.strip().lower() else 0,
            # LLM Judge Fields (with defaults to prevent KeyErrors)
            "correctness": judge_scores.get("judge_correctness", judge_scores.get("correctness", 0)),
            "relevance": judge_scores.get("judge_relevance", judge_scores.get("relevance", 0)),
            "completeness": judge_scores.get("judge_completeness", judge_scores.get("completeness", 0)),
            "hallucination": judge_scores.get("judge_hallucination", judge_scores.get("hallucination", 0)),
            "clarity": judge_scores.get("judge_clarity", judge_scores.get("clarity", 5)),
            "explanation": judge_scores.get("explanation", "N/A")
        }
