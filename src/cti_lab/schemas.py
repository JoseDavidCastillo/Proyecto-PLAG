from typing import List
from pydantic import BaseModel, Field, field_validator


class CTIReport(BaseModel):
    """Salida estructurada esperada del LLM para un reporte CTI."""
    summary: str = Field(default="", description="Resumen de 1-2 frases")
    threat_actor: str = Field(default="", description="Actor/familia de malware o vacío")
    ips: List[str] = Field(default_factory=list)
    domains: List[str] = Field(default_factory=list)
    urls: List[str] = Field(default_factory=list)
    hashes: List[str] = Field(default_factory=list, description="MD5/SHA1/SHA256")
    cves: List[str] = Field(default_factory=list)
    mitre_techniques: List[str] = Field(default_factory=list, description="IDs tipo T1566.001")
    severity: str = Field(default="medium", description="low|medium|high|critical")

    @field_validator("summary", "threat_actor", "severity", mode="before")
    @classmethod
    def _str(cls, v):
        # LLMs pequeños devuelven null o listas: normalizar a str
        if v is None or v == []:
            return ""
        if isinstance(v, list):
            return ", ".join(map(str, v))
        return str(v)

    @field_validator("ips", "domains", "urls", "hashes", "cves", "mitre_techniques", mode="before")
    @classmethod
    def _lst(cls, v):
        if v is None or v == "":
            return []
        if isinstance(v, str):
            return [v]
        return [str(x) for x in v]
