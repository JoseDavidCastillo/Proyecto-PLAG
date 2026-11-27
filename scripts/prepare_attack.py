"""Construye data/attack/procedures.jsonl desde MITRE ATT&CK (STIX enterprise).
Fuente: https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json
Uso: python scripts/prepare_attack.py [ruta_json_local]   (descarga si no se da)"""
import json, re, sys, urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json"
out = Path(__file__).resolve().parents[1] / "data/attack/procedures.jsonl"
src = sys.argv[1] if len(sys.argv) > 1 else None
data = json.load(open(src)) if src else json.load(urllib.request.urlopen(URL))
objs = data["objects"]
byid = {o["id"]: o for o in objs}
tech = {}
for o in objs:
    if o["type"] == "attack-pattern" and not o.get("revoked") and not o.get("x_mitre_deprecated"):
        ext = next((r["external_id"] for r in o["external_references"] if r.get("source_name") == "mitre-attack"), None)
        tech[o["id"]] = dict(id=ext, name=o["name"], tactics=[p["phase_name"] for p in o.get("kill_chain_phases", [])])
clean = lambda t: re.sub(r"\s+", " ", re.sub(r"\(Citation:[^)]*\)", "", re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t))).strip()
n = 0
with open(out, "w", encoding="utf-8") as f:
    for o in objs:
        if (o["type"] == "relationship" and o["relationship_type"] == "uses" and o["target_ref"] in tech
                and o.get("description") and not o.get("revoked") and not o.get("x_mitre_deprecated")
                and o["source_ref"].split("--")[0] in ("intrusion-set", "malware", "tool")):
            t = tech[o["target_ref"]]; txt = clean(o["description"])
            if len(txt) < 40: continue
            f.write(json.dumps(dict(text=txt, technique=t["id"], parent=t["id"].split(".")[0], name=t["name"],
                                    tactics=t["tactics"], actor=byid[o["source_ref"]]["name"]), ensure_ascii=False) + "\n"); n += 1
print(n, "ejemplos ->", out)
