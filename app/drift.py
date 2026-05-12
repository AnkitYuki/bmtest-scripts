#!/usr/bin/env python3
from sentence_transformers import SentenceTransformer
from scipy.stats import wasserstein_distance
import numpy as np
import pandas as pd

model = SentenceTransformer("all-MiniLM-L6-v2")

def compute_drift(prev_file, current_file):
    prev = pd.read_csv(prev_file)["prediction"].tolist()
    curr = pd.read_csv(current_file)["prediction"].tolist()

    prev_emb = model.encode(prev)
    curr_emb = model.encode(curr)

    drift_scores = [
        wasserstein_distance(prev_emb[:,i], curr_emb[:,i])
        for i in range(prev_emb.shape[1])
    ]

    drift_value = np.mean(drift_scores)
    return drift_value
