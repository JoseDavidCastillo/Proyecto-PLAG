"""Evalúa regex, LLMs y híbrido sobre data/samples. Uso: python scripts/run_extraction_eval.py llama3.2 qwen2.5:3b
Guarda report/extraction_f1.csv"""
import sys, time
import pandas as pd
from pathlib import Path
from cti_lab.evaluate import evaluate
from cti_lab.baseline import extract_baseline
from cti_lab.extract import extract_llm
from cti_lab.hybrid import extract_hybrid

models = sys.argv[1:] or ["llama3.2"]
cols = {}
cols["regex"] = evaluate(extract_baseline, "regex")[1]["f1"]
lat = {}
for m in models:
    t = time.time(); cols[m] = evaluate(lambda x: extract_llm(x, model=m), m)[1]["f1"]; lat[m] = time.time() - t
    t = time.time(); cols[m + "+regex"] = evaluate(lambda x: extract_hybrid(x, model=m), m)[1]["f1"]; lat[m + "+regex"] = time.time() - t
df = pd.DataFrame(cols).round(3)
print(df, "\nmean F1:\n", df.mean().round(3), "\nlatencia(s):", {k: round(v, 1) for k, v in lat.items()})
df.to_csv(Path(__file__).resolve().parents[1] / "report/extraction_f1.csv")
