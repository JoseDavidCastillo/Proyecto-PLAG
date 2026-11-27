"""Ejecuta experimentos A (atribución) y B (boletín) para varios modelos -> report/experiments.json
Uso: PYTHONPATH=src python scripts/run_experiments.py llama3.2 gemma2:2b qwen2.5:3b"""
import json, sys, time
from pathlib import Path
from cti_lab import attribution, brief

models = sys.argv[1:] or ["llama3.2"]
out = {}
for m in models:
    t = time.time()
    a = attribution.run(model=m)
    b = [brief.run(model=m, seed=s) for s in range(3)]
    out[m] = {"attribution": a, "brief": b, "seconds": round(time.time() - t, 1)}
    print(m, {k: v for k, v in a.items() if k != "pred_dist_zero"},
          "halluc:", [round(x["hallucination_rate"], 2) for x in b], flush=True)
Path(__file__).resolve().parents[1].joinpath("report/experiments.json").write_text(
    json.dumps(out, indent=1, ensure_ascii=False))
