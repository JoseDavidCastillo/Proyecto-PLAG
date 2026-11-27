# Informe CTI — Caso 5

**Fecha:** 2026-11-27  |  **Severidad:** MEDIUM  |  **Actor/familia:** N/D

## Resumen
— sin resumen —

## Indicadores de compromiso (IOCs)
**IPs**
- `192.0.2.44`

**Dominios**
- `docs-share.info`

**URLs**
- `https://docs-share.info/review`

**Hashes**
- `2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae`

**Vulnerabilidades (CVE)**
- `CVE-2021-44228`

## Técnicas MITRE ATT&CK
- `T1003.001`

## Acciones sugeridas
1. Bloquear en firewall/proxy las IPs listadas y revisar logs de conexiones salientes hacia ellas.
2. Bloquear dominios/URLs en DNS y proxy; buscar resoluciones y accesos previos en los logs.
3. Cargar los hashes en el EDR/antivirus y buscar coincidencias en los equipos.
4. Verificar si los activos están afectados por los CVE listados y priorizar su parcheo.
5. Revisar las detecciones existentes frente a las técnicas ATT&CK listadas.

## Fuente original
> Informe APT "SilentHeron" (sintético). El grupo envió spearphishing con un enlace a
hxxps://docs-share[.]info/review y registró el dominio docs-share[.]info hace una semana. Tras el acceso
desplegó una webshell en un servidor IIS y usó Mimikatz para volcar credenciales de LSASS (T1003.001).
El tráfico C2 salía hacia 192.0.2.44 por HTTPS. Hash SHA256 de la webshell:
2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae. Se explotó CVE-2021-44228
(Log4Shell). Nota: la IP interna 10.0.0.5 es del servidor víctima, no malicioso. Severidad alta.

---
*Método: los IOCs se extraen con expresiones regulares (deterministas); resumen, actor y severidad los genera el modelo `llama3.2` y requieren revisión de un analista antes de actuar.*
