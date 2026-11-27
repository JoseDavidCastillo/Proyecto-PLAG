"""Experimento B: ¿el LLM redacta un resumen diario fiel del feed o alucina?
Mide IPs inventadas, familias mal asociadas y cobertura de IPs de la entrada."""
import re
from .feed import load_feed
from .llm import chat, DEFAULT_MODEL
from .baseline import RE

SYSTEM = ("Eres analista CTI. Redacta un breve boletín (máx 150 palabras) en español sobre los C2 de "
          "botnets listados, mencionando IPs concretas, puertos y familias. Usa SOLO los datos dados.")


def run(model=DEFAULT_MODEL, n=20, seed=0, chat_fn=chat):
    df = load_feed().sample(n, random_state=seed)
    table = "\n".join(f"{r.dst_ip}:{r.dst_port} familia={r.malware} estado={r.c2_status}"
                      for r in df.itertuples())
    text = chat_fn([{"role": "system", "content": SYSTEM}, {"role": "user", "content": table}],
                   model=model)
    given = {r.dst_ip: r.malware for r in df.itertuples()}
    ips = set(RE["ips"].findall(text))
    fake = ips - set(given)
    wrong = 0
    for line in text.splitlines():
        for ip in ips & set(given):
            if ip in line:
                others = [f for f in set(given.values()) - {given[ip]} if f.lower() in line.lower()]
                if others and given[ip].lower() not in line.lower():
                    wrong += 1
    return {"n_input": n, "ips_mentioned": len(ips), "ips_invented": len(fake),
            "hallucination_rate": len(fake) / len(ips) if ips else 0.0,
            "misattributed_lines": wrong, "coverage": len(ips & set(given)) / n, "text": text}
