#!/usr/bin/env python3
from rouge_score import rouge_scorer
import sacrebleu
from bert_score import score

class GroundTruthEvaluator:

    def __init__(self):
        self.rouge = rouge_scorer.RougeScorer(['rouge1','rougeL'], use_stemmer=True)

    def evaluate(self, prediction, ground_truth):

        results = {}

        rouge_scores = self.rouge.score(ground_truth, prediction)

        results["rouge1"] = rouge_scores["rouge1"].fmeasure
        results["rougeL"] = rouge_scores["rougeL"].fmeasure

        bleu = sacrebleu.sentence_bleu(prediction, [ground_truth])
        results["bleu"] = bleu.score

        P, R, F1 = score([prediction], [ground_truth], lang="en")
        results["bertscore"] = float(F1.mean())

        return results
