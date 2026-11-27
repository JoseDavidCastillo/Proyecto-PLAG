"""Experimento A: atribución de familia de botnet a partir de metadatos de un C2 (Feodo).
Compara: mayoría, tabla puerto->familia (entrenada), LLM zero-shot y LLM few-shot."""
import json, re
from collections import Counter
from .feed import load_feed, sample_stratified
from .llm import chat, DEFAULT_MODEL


def row_txt(r):
    return (f"ip={r.dst_ip} port={r.dst_port} first_seen={str(r.first_seen_utc)[:10]} "
            f"last_online={r.last_online}")


def prompt(r, families, shots=None):
    sys = ("Eres analista CTI. Dado un C2 de botnet, indica la familia de malware más probable. "
           f"Opciones: {', '.join(families)}. Responde SOLO JSON: {{\"family\": \"<opción>\"}}")
    msgs = [{"role": "system", "content": sys}]
    for s in shots or []:
        msgs += [{"role": "user", "content": row_txt(s)},
                 {"role": "assistant", "content": json.dumps({"family": s.malware})}]
    msgs.append({"role": "user", "content": row_txt(r)})
    return msgs


def parse_family(raw, families):
    try:
        v = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))["family"]
    except Exception:
        v = raw
    for f in families:
        if f.lower() in str(v).lower():
            return f
    return "INVALID"


def run(model=DEFAULT_MODEL, per_family=8, shots_per_family=1, seed=0, chat_fn=chat):
    df = load_feed()
    test, train = sample_stratified(df, per_family, seed)
    fams = sorted(df.malware.unique())
    maj = train.malware.value_counts().idxmax()
    port_map = train.groupby("dst_port").malware.agg(lambda s: s.value_counts().idxmax()).to_dict()
    shots = [g.sample(shots_per_family, random_state=seed).iloc[i] for _, g in train.groupby("malware")
             for i in range(shots_per_family)]
    out = {"majority": [], "port_table": [], "llm_zero": [], "llm_few": []}
    for r in test.itertuples():
        out["majority"].append(maj)
        out["port_table"].append(port_map.get(r.dst_port, maj))
        out["llm_zero"].append(parse_family(chat_fn(prompt(r, fams), model=model, json_mode=True), fams))
        out["llm_few"].append(parse_family(chat_fn(prompt(r, fams, shots), model=model, json_mode=True), fams))
    res = {k: sum(p == t for p, t in zip(v, test.malware)) / len(test) for k, v in out.items()}
    res["n_test"] = len(test)
    res["invalid_rate_zero"] = out["llm_zero"].count("INVALID") / len(test)
    res["pred_dist_zero"] = dict(Counter(out["llm_zero"]))
    return res
