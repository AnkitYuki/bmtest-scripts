#!/usr/bin/env python3

from rouge_score import rouge_scorer
from bert_score import score as bert_score
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

class QualityMetrics:

    def __init__(self):
        self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
        self.rouge = rouge_scorer.RougeScorer(['rougeL'], use_stemmer=True)

    def semantic_similarity(self, prediction, ground_truth):

        emb_pred = self.embedding_model.encode([prediction])
        emb_gt = self.embedding_model.encode([ground_truth])

        similarity = cosine_similarity(emb_pred, emb_gt)[0][0]

        return similarity


    def rouge_score(self, prediction, ground_truth):

        scores = self.rouge.score(ground_truth, prediction)

        return scores["rougeL"].fmeasure


    def bertscore(self, prediction, ground_truth):

        P, R, F1 = bert_score([prediction], [ground_truth], lang="en")

        return F1.item()


    def exact_match(self, prediction, ground_truth):

        return int(prediction.strip().lower() == ground_truth.strip().lower())


    def evaluate(self, prediction, ground_truth):

        results = {}

        results["semantic_similarity"] = self.semantic_similarity(prediction, ground_truth)
        results["rougeL"] = self.rouge_score(prediction, ground_truth)
        results["bertscore_f1"] = self.bertscore(prediction, ground_truth)
        results["exact_match"] = self.exact_match(prediction, ground_truth)

        return results
