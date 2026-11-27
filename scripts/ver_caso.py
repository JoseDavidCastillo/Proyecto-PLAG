"""Genera el informe CTI de un caso, listo para entregar a la empresa.

Uso (desde la raíz del proyecto, con Ollama corriendo):
  python scripts/ver_caso.py reporte 5 llama3.2     -> informe del archivo data/samples/report5.txt
  python scripts/ver_caso.py boletin llama3.2       -> boletín diario con C2 del feed Feodo

El resultado se imprime y se guarda en report/casos/.
"""
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "casos"


def lista(items, vacio="— ninguno —"):
    return "\n".join(f"- `{x}`" for x in items) if items else vacio


def acciones(r):
    a = []
    if r.ips:
        a.append("Bloquear en firewall/proxy las IPs listadas y revisar logs de conexiones salientes hacia ellas.")
    if r.domains or r.urls:
        a.append("Bloquear dominios/URLs en DNS y proxy; buscar resoluciones y accesos previos en los logs.")
    if r.hashes:
        a.append("Cargar los hashes en el EDR/antivirus y buscar coincidencias en los equipos.")
    if r.cves:
        a.append("Verificar si los activos están afectados por los CVE listados y priorizar su parcheo.")
    if r.mitre_techniques:
        a.append("Revisar las detecciones existentes frente a las técnicas ATT&CK listadas.")
    return "\n".join(f"{i}. {x}" for i, x in enumerate(a, 1)) or "— sin acciones derivadas —"


def render_reporte(num, texto, r, modelo):
    return f"""# Informe CTI — Caso {num}

**Fecha:** {date.today().isoformat()}  |  **Severidad:** {r.severity.upper() or "N/D"}  |  **Actor/familia:** {r.threat_actor or "N/D"}

## Resumen
{r.summary or "— sin resumen —"}

## Indicadores de compromiso (IOCs)
**IPs**
{lista(r.ips)}

**Dominios**
{lista(r.domains)}

**URLs**
{lista(r.urls)}

**Hashes**
{lista(r.hashes)}

**Vulnerabilidades (CVE)**
{lista(r.cves)}

## Técnicas MITRE ATT&CK
{lista(r.mitre_techniques)}

## Acciones sugeridas
{acciones(r)}

## Fuente original
> {texto.strip()}

---
*Método: los IOCs se extraen con expresiones regulares (deterministas); resumen, actor y severidad los genera el modelo `{modelo}` y requieren revisión de un analista antes de actuar.*
"""


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("reporte", "boletin"):
        sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    if args[0] == "reporte":
        from cti_lab.hybrid import extract_hybrid
        num = args[1]
        modelo = args[2] if len(args) > 2 else "llama3.2"
        f = ROOT / "data" / "samples" / f"report{num}.txt"
        if not f.exists():
            sys.exit(f"No existe {f}")
        texto = f.read_text(encoding="utf-8")
        md = render_reporte(num, texto, extract_hybrid(texto, model=modelo), modelo)
        dest = OUT / f"caso_reporte{num}_{modelo.replace(':', '_')}.md"
    else:
        from cti_lab import brief
        modelo = args[1] if len(args) > 1 else "llama3.2"
        b = brief.run(model=modelo)
        md = (f"# Boletín CTI diario — {date.today().isoformat()}\n\n{b['text'].strip()}\n\n---\n"
              f"*Generado por `{modelo}` a partir de {b['n_input']} C2 del feed Feodo Tracker. "
              f"Control de calidad automático: IPs mencionadas {b['ips_mentioned']}, "
              f"inventadas {b['ips_invented']}, líneas mal atribuidas {b['misattributed_lines']}, "
              f"cobertura {b['coverage']:.0%}. Revisar antes de enviar.*\n")
        dest = OUT / f"boletin_{modelo.replace(':', '_')}.md"
    dest.write_text(md, encoding="utf-8")
    print(md)
    print(f"\n[Guardado en {dest}]")


if __name__ == "__main__":
    main()