"""Baseline determinista (regex) para IOCs. Sirve de comparación contra el LLM."""
import re
import ipaddress
from .schemas import CTIReport

RE = {
    "ips": re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"),
    "urls": re.compile(r"\bhxxps?://[^\s\"'<>]+|\bhttps?://[^\s\"'<>]+", re.I),
    "hashes": re.compile(r"\b(?:[a-fA-F0-9]{64}|[a-fA-F0-9]{40}|[a-fA-F0-9]{32})\b"),
    "cves": re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.I),
    "mitre_techniques": re.compile(r"\bT\d{4}(?:\.\d{3})?\b"),
    "domains": re.compile(r"\b(?:[a-z0-9-]+(?:\[\.\]|\.))+(?:com|net|org|ru|cn|io|info|xyz|top|biz|co|cc|tk)\b", re.I),
}


def refang(t: str) -> str:
    return t.replace("[.]", ".").replace("hxxp", "http").replace("(.)", ".")


def _public(ip: str) -> bool:
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    # descartar solo RFC1918/loopback/link-local (los rangos de documentación se conservan: datos sintéticos)
    return not (any(a in ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
                or a.is_loopback or a.is_link_local)


def extract_baseline(text: str, filter_private: bool = True) -> CTIReport:
    t = refang(text)
    out = {k: sorted({m.upper() if k == "cves" else m.lower() if k in ("domains", "hashes") else m
                      for m in (x.rstrip(".,;)") for x in r.findall(t))}) for k, r in RE.items()}
    if filter_private:
        out["ips"] = [i for i in out["ips"] if _public(i)]
    # dominios que ya son parte de una URL se conservan igualmente (ground truth los lista aparte)
    return CTIReport(**out)
