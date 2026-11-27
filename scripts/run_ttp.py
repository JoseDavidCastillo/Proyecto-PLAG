"""Uso: PYTHONPATH=src python scripts/run_ttp.py llama3.2 qwen2.5:3b gemma2:2b  -> report/ttp.json"""
import json, sys, time
from pathlib import Path
from cti_lab import ttp
out = {}
for m in sys.argv[1:] or ["llama3.2"]:
    t = time.time(); out[m] = ttp.run(model=m); out[m]["seconds"] = round(time.time() - t, 1)
    print(m, json.dumps(out[m]), flush=True)
Path(__file__).resolve().parents[1].joinpath("report/ttp.json").write_text(json.dumps(out, indent=1))
