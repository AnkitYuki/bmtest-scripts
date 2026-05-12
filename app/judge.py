#!/usr/bin/env python3
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import json

class Judge:
    def __init__(self, model_name):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            device_map="auto"
        )

    def score(self, query, reference, candidate):
        prompt = f"""
            You are an evaluation system.

            Query: {query}
            Reference: {reference}
            Candidate: {candidate}

            Score the following from 0 to 1:
            Correctness:
            Relevance:
            Hallucination (lower better):
            Return JSON.
        """

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        output = self.model.generate(**inputs, max_new_tokens=200)
        text = self.tokenizer.decode(output[0], skip_special_tokens=True)

        try:
            json_part = text[text.index("{"):text.index("}")+1]
            return json.loads(json_part)
        except:
            return {"judge_parse_error": 1}
