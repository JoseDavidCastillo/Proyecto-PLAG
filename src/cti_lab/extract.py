"""Extracción CTI con LLM -> CTIReport validado (con reintentos)."""
import json, re
from pydantic import ValidationError
from .schemas import CTIReport
from .llm import chat

SYSTEM = """Eres un analista CTI. Extrae del reporte SOLO información presente en el texto.
Responde ÚNICAMENTE un JSON con las claves: summary, threat_actor, ips, domains, urls,
hashes, cves, mitre_techniques (IDs ATT&CK como T1566.001), severity (low|medium|high|critical).
Convierte indicadores 'defanged' (hxxp, [.]) a su forma normal. No inventes datos; listas vacías si no hay."""


def _parse(raw: str) -> CTIReport:
    m = re.search(r"\{.*\}", raw, re.S)
    return CTIReport(**json.loads(m.group(0) if m else raw))


def extract_llm(text: str, retries: int = 2, chat_fn=chat, **kw) -> CTIReport:
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]
    err = None
    for _ in range(retries + 1):
        raw = chat_fn(msgs, json_mode=True, **kw)
        try:
            return _parse(raw)
        except (ValueError, ValidationError) as e:
            err = e
            msgs += [{"role": "assistant", "content": raw},
                     {"role": "user", "content": f"JSON inválido ({e}). Responde solo JSON válido."}]
    raise RuntimeError(f"LLM no produjo JSON válido: {err}")
