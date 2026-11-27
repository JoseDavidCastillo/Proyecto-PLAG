"""Evalúa extractores contra data/ground_truth.json (precision/recall/F1 por campo)."""
import json, sys
from pathlib import Path
import pandas as pd
from .baseline import extract_baseline

ROOT = Path(__file__).resolve().parents[2]
FIELDS = ["ips", "domains", "urls", "hashes", "cves", "mitre_techniques"]


def prf(pred, gold):
    p, g = set(pred), set(gold)
    tp = len(p & g)
    pr = tp / len(p) if p else (1.0 if not g else 0.0)
    rc = tp / len(g) if g else 1.0
    f = 2 * pr * rc / (pr + rc) if pr + rc else 0.0
    return pr, rc, f


def evaluate(extractor, name="extractor"):
    gt = json.loads((ROOT / "data/ground_truth.json").read_text(encoding="utf-8"))
    rows = []
    for fname, gold in gt.items():
        text = (ROOT / "data/samples" / fname).read_text(encoding="utf-8")
        try:
            pred = extractor(text).model_dump()
        except Exception as e:  # fallo de JSON/LLM: cuenta como predicción vacía
            print("FALLO", fname, e)
            pred = {f: [] for f in FIELDS}
        for f in FIELDS:
            pr, rc, f1 = prf(pred[f], gold.get(f, []))
            rows.append(dict(extractor=name, file=fname, field=f, precision=pr, recall=rc, f1=f1))
    df = pd.DataFrame(rows)
    return df, df.groupby("field")[["precision", "recall", "f1"]].mean().round(3)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    if which == "llm":
        from .extract import extract_llm
        ex = extract_llm
    else:
        ex = extract_baseline
    import time
    t0 = time.time()
    df, summ = evaluate(ex, which)
    print(f"tiempo total: {time.time()-t0:.1f}s")
    print(summ)
    out = ROOT / "report" / f"results_{which}.csv"
    df.to_csv(out, index=False)
    print("guardado", out)
