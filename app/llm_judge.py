#!/usr/bin/env python3

import requests
import json

JUDGE_PROMPT = """
You are an expert AI evaluator.

Evaluate the model answer against the ground truth.

Question:
{question}

Ground Truth:
{ground_truth}

Model Answer:
{answer}

Score the answer from 1-5 on the following:
1. Correctness
2. Relevance
3. Completeness
4. Hallucination (5 = no hallucination)
5. Clarity

Return JSON only:

{{
    "correctness": number,
    "relevance": number,
    "completeness": number,
    "hallucination": number,
    "clarity": number,
    "explanation": "short explanation"
}}
"""


class LLMJudge:
    def __init__(self, endpoint, model):
        self.endpoint = endpoint
        self.model = model

    def evaluate(self, question, answer, ground_truth):

        prompt = JUDGE_PROMPT.format(
            question=question,
            ground_truth=ground_truth,
            answer=answer
        )

        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0
        }

        response = requests.post(self.endpoint, json=payload)

        content = response.json()["choices"][0]["message"]["content"]

        try:
            result = json.loads(content)
        except:
            result = {"judge_parse_error": content}

        return result
