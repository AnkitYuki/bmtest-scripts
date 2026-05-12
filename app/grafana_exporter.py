#!/usr/bin/env python3
from prometheus_client import CollectorRegistry, Gauge, push_to_gateway
import pandas as pd

def push_metrics(results_file, gateway_url):
    df = pd.read_csv(results_file)

    registry = CollectorRegistry()
    g_quality = Gauge("genai_quality_score", "Quality Score", registry=registry)
    g_hallucination = Gauge("genai_hallucination", "Hallucination Rate", registry=registry)

    g_quality.set(df["correctness"].mean())
    g_hallucination.set(df["hallucination_score"].mean())

    push_to_gateway(gateway_url, job="genai_eval", registry=registry)
