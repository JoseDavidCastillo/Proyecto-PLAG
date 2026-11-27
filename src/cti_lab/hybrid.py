"""Extractor híbrido: regex determinista para IOCs + LLM para contexto
(resumen, actor, severidad, técnicas ATT&CK inferidas). Recomendación del informe."""
from .baseline import extract_baseline
from .extract import extract_llm
from .schemas import CTIReport


def extract_hybrid(text: str, **kw) -> CTIReport:
    base = extract_baseline(text)
    try:
        llm = extract_llm(text, **kw)
    except Exception:  # si el LLM falla, nos quedamos con regex (degradación elegante)
        return base
    data = base.model_dump()
    data.update(summary=llm.summary, threat_actor=llm.threat_actor, severity=llm.severity)
    # IOCs: solo regex (fiables). Técnicas: unión, solo IDs bien formados.
    import re
    ok = [t for t in llm.mitre_techniques if re.fullmatch(r"T\d{4}(\.\d{3})?", t)]
    data["mitre_techniques"] = sorted(set(base.mitre_techniques) | set(ok))
    return CTIReport(**data)
