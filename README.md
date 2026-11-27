# CIBR · Laboratorio CTI con modelos de lenguaje locales

Extracción de indicadores de compromiso (IOCs), atribución de botnets y mapeo a MITRE ATT&CK a partir de reportes de amenazas, comparando **expresiones regulares, aprendizaje automático clásico y LLMs que corren en tu propia máquina** (Ollama).

La idea central: los LLM pequeños son útiles para dar contexto (resumen, actor, severidad), pero no para sostener la evidencia. Por eso el proyecto propone un **extractor híbrido**: los indicadores salen de regex (deterministas y verificables) y el modelo solo aporta contexto.

**Autores:** Andrés Felipe Chavarro · José David Castillo · Juan Sebastián Chunza · Juan Pablo Contreras
Escuela Colombiana de Ingeniería Julio Garavito · Ingeniería de Software · Noviembre de 2026

## Contenido
1. [Requisitos](#1-requisitos)
2. [Instalación](#2-instalación)
3. [Cómo correrlo](#3-cómo-correrlo)
4. [Cómo funciona](#4-cómo-funciona)
5. [Calidad y seguridad](#5-calidad-y-seguridad)
6. [Solución de problemas](#6-solución-de-problemas)
7. [Estructura del proyecto](#7-estructura-del-proyecto)
8. [Limitaciones y fuentes](#8-limitaciones-y-fuentes)

---

## 1. Requisitos

| Necesitas | Para qué | Obligatorio |
|---|---|---|
| **Python 3.10 o superior** | Todo el proyecto | Sí |
| **Ollama** (https://ollama.com/download) | Correr los LLM localmente | Solo para los experimentos con LLM |
| **GPU NVIDIA** (se probó en RTX 3050 y RTX 3060 de portátil) | Velocidad | Recomendado; en CPU funciona, pero mucho más lento |
| ~8 GB de RAM y ~7 GB de disco libre | Modelos de 2 a 3B (≈2 GB cada uno) | Sí, para los experimentos con LLM |

Las pruebas automáticas y el baseline con regex **no necesitan Ollama ni GPU**.

## 2. Instalación

### 2.1 Entorno de Python

Desde la **raíz del proyecto** (la carpeta que contiene `src/`, `scripts/` y `data/`):

```cmd
python -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

En PowerShell activa con `venv\Scripts\Activate.ps1` (si Windows bloquea el script, ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`). En Linux o macOS: `source venv/bin/activate`.

### 2.2 Ollama y modelos

1. Instala Ollama. En Windows queda corriendo en segundo plano (icono junto al reloj): **no hace falta `ollama serve`**.
2. Descarga los modelos que usa el proyecto:

```cmd
ollama pull llama3.2
ollama pull qwen2.5:3b
ollama pull gemma2:2b
```

Usa `gemma2:2b` y no `gemma2` a secas: este último es la versión de 9B y no cabe en 6 GB de VRAM.

3. Comprueba que usa la GPU:

```cmd
ollama run llama3.2 "hola"
ollama ps
```

La columna `PROCESSOR` debe decir `100% GPU`. Sal del chat con `/bye`.

### 2.3 Variables de entorno

Define estas variables en **cada ventana nueva** de terminal (solo duran esa sesión):

| Variable | Valor | Para qué |
|---|---|---|
| `PYTHONPATH` | `src` | Que Python encuentre el paquete `cti_lab` (no hace falta para `pytest`) |
| `PYTHONUTF8` | `1` | Evitar problemas de tildes en la consola de Windows |
| `OLLAMA_URL` | `http://127.0.0.1:11434/v1` | Opcional. Dirección de Ollama (usa `127.0.0.1` si `localhost` va lento) |
| `CTI_MODEL` | `llama3.2` | Opcional. Modelo por defecto |

```cmd
:: CMD (Símbolo del sistema)
set PYTHONPATH=src
set PYTHONUTF8=1
```
```powershell
# PowerShell
$env:PYTHONPATH="src"; $env:PYTHONUTF8="1"
```
```bash
# Linux / macOS
export PYTHONPATH=src PYTHONUTF8=1
```

## 3. Cómo correrlo

Todos los comandos se ejecutan desde la **raíz del proyecto**, con el entorno virtual activo.

### 3.1 Sin LLM (verificación rápida)

```cmd
python -m pytest
python -m cti_lab.evaluate baseline
```

`pytest` usa un LLM simulado, así que pasa sin Ollama. El segundo comando evalúa el extractor de regex contra la verdad de referencia y guarda `report/results_baseline.csv`.

### 3.2 Con LLM (Ollama corriendo)

| Comando | Qué hace | Guarda |
|---|---|---|
| `python scripts/run_extraction_eval.py llama3.2 qwen2.5:3b gemma2:2b` | Extracción de IOCs: regex vs LLM vs híbrido (precisión, recall y F1 por campo) | `report/extraction_f1.csv` |
| `python scripts/run_experiments.py llama3.2 qwen2.5:3b gemma2:2b` | Atribución de botnets (Feodo) y boletín diario | `report/experiments.json` |
| `python scripts/run_ttp.py llama3.2 qwen2.5:3b gemma2:2b` | Mapeo a tácticas y técnicas MITRE ATT&CK (100 casos) | `report/ttp.json` |

Con una GPU de gama media, cada script tarda de 1 a 6 minutos por modelo. En CPU puede ser varias veces más lento.

> **Importante:** cada script **sobrescribe** su archivo de resultados con los modelos que le pases. Ejecútalos con todos los modelos en una sola llamada, como arriba, para no perder resultados.

### 3.3 Informe de un caso

`scripts/ver_caso.py` genera un informe listo para entregar a una empresa y lo guarda en `report/casos/`:

```cmd
:: Informe de un reporte (1 a 7) con el extractor híbrido
python scripts/ver_caso.py reporte 5 llama3.2

:: Boletín diario con los C2 del feed Feodo
python scripts/ver_caso.py boletin llama3.2
```

El informe incluye resumen, actor, severidad, IOCs, técnicas ATT&CK y acciones sugeridas. Los IOCs son deterministas (regex); el resumen, actor y severidad los genera el modelo y requieren revisión de un analista.

### 3.4 Regenerar figuras, informe y presentación (opcional)

```cmd
python scripts/make_figures.py
python scripts/build_report.py
python scripts/build_slides.py
```

Generan `report/fig/*.png`, `report/INFORME.docx|html` y `report/PRESENTACION.pptx`. Los números de `build_slides.py` están escritos a mano: si cambian tus resultados, actualízalos.

### 3.5 Google Colab (sin GPU local)

```cmd
python scripts/pack.py
```

Sube el `cibr.zip` resultante a Colab, abre `notebooks/colab_cti_lab.ipynb`, activa **Entorno de ejecución → GPU T4** y ejecuta las celdas en orden. El notebook usa modelos más grandes (por ejemplo, `gemma2` de 9B) porque la T4 tiene 16 GB.

## 4. Cómo funciona

### 4.1 Visión general

```
                          ┌───────────────────────────────────────────┐
 Reporte de amenazas  ──► │  extractor híbrido (hybrid.py)            │
 (texto libre)            │                                           │
                          │  regex (baseline.py) ──► IPs, dominios,   │
                          │                          URLs, hashes,    │
                          │                          CVE, técnicas    │
                          │  LLM local (extract.py) ► resumen, actor, │
                          │        ▲                  severidad       │
                          │        │ Ollama (llm.py)                  │
                          └────────┼──────────────────────────────────┘
                                   ▼
                       CTIReport validado (schemas.py)
                                   ▼
                      informe por caso (scripts/ver_caso.py)
```

### 4.2 El extractor híbrido

El problema: un LLM pequeño a veces **pierde o inventa** indicadores. La solución, en `hybrid.py`:

1. **Regex** (`baseline.py`) extrae IPs, dominios, URLs, hashes (MD5, SHA1, SHA256), CVE e IDs de técnicas ATT&CK. Antes convierte los indicadores "defanged" (`hxxp`, `[.]`) a su forma normal y descarta IPs privadas, de loopback y link-local.
2. El **LLM** (`extract.py`) devuelve un JSON con resumen, actor y severidad. Si el JSON es inválido, se reintenta hasta 2 veces explicándole el error.
3. Se combinan: los **IOCs vienen solo de regex**; del LLM se toman resumen, actor y severidad, y las técnicas ATT&CK se unen solo si tienen formato válido (`T1566` o `T1566.001`).
4. Si el LLM falla por completo, el sistema **degrada a regex** y sigue funcionando.

`schemas.py` define `CTIReport` (con pydantic) y normaliza las respuestas torpes de los modelos pequeños (por ejemplo, `null` o listas donde se esperaba texto).

### 4.3 Cliente LLM

`llm.py` habla con Ollama mediante su API compatible con OpenAI (por defecto `http://localhost:11434/v1`, temperatura 0). Pide JSON con `response_format` para forzar salidas estructuradas.

### 4.4 Los experimentos

| Experimento | Módulo | Pregunta | Métodos comparados | Métrica |
|---|---|---|---|---|
| **Extracción** | `evaluate.py`, `run_extraction_eval.py` | ¿Quién extrae mejor los IOCs? | Regex, LLM, LLM + regex (híbrido) | Precisión, recall y F1 por campo contra `ground_truth.json` |
| **A · Atribución** | `attribution.py` | ¿De qué familia de botnet es este C2? | Mayoría, tabla puerto→familia, LLM zero-shot y few-shot | Acierto (8 casos por familia) |
| **B · Boletín** | `brief.py` | ¿El LLM redacta un resumen fiel del feed o alucina? | LLM con 20 C2 de entrada, 3 semillas | IPs inventadas, líneas mal atribuidas, cobertura |
| **C · TTP** | `ttp.py` | ¿A qué táctica y técnica ATT&CK corresponde un procedimiento? | Mayoría, TF-IDF + SVM, LLM zero-shot y few-shot (8 ejemplos) | Acierto en táctica (15 clases) y técnica (padre y exacta) |

### 4.5 Datos

| Ruta | Contenido |
|---|---|
| `data/samples/` | 7 reportes de amenazas **sintéticos** (`report1.txt` … `report7.txt`) |
| `data/ground_truth.json` | Indicadores correctos de cada reporte, para evaluar |
| `data/feodo/` | Copia del feed Feodo Tracker de abuse.ch (≈8 000 C2 de botnets) |
| `data/attack/procedures.jsonl` | ≈16 000 procedimientos reales de MITRE ATT&CK, con su táctica y técnica (se regenera con `scripts/prepare_attack.py`, que descarga de MITRE) |

### 4.6 Resultados de referencia

Medidos en nuestras ejecuciones locales (pueden variar un poco en otra máquina):

| Método | Acierto en tácticas ATT&CK (100 casos) |
|---|---|
| Mayoría | 0,26 |
| llama3.2 (few-shot) | 0,41 |
| qwen2.5:3b (few-shot) | 0,49 |
| gemma2:2b (few-shot) | 0,56 |
| **TF-IDF + SVM** | **0,83** |

- En atribución de botnets, los LLM de 2 a 3B rindieron cerca del azar, frente a una tabla puerto→familia que llegó a ≈52 %.
- Los boletines generados no inventaron IPs.
- Sin ejemplos (zero-shot), los modelos acertaron entre 16 y 46 % en tácticas; con 8 ejemplos subieron a 41-56 %.

**Conclusión:** ningún método gana en todo; por eso se combinan, y la extracción de evidencia se mantiene determinista.

## 5. Calidad y seguridad

```cmd
python -m pip install pytest-cov bandit pip-audit

python -m pytest --cov=src --cov-report=term-missing
python -m bandit -r src scripts
python -m pip_audit -r requirements.txt
```

- **Pruebas:** 5 pruebas que usan un LLM simulado, de modo que corren sin Ollama.
- **Cobertura:** lo menos cubierto es el código que llama al modelo real; eso se evalúa con los experimentos.
- **bandit** analiza el código en busca de patrones inseguros, y **pip-audit** revisa vulnerabilidades conocidas en las dependencias.
- **Privacidad:** los datos y los modelos son locales; ningún reporte sale de la máquina. No hay claves en el repositorio (la URL de Ollama se configura por variable de entorno).

## 6. Solución de problemas

| Síntoma | Causa y solución |
|---|---|
| `"pytest"` (o `bandit`, `pip-audit`) no se reconoce como comando | La carpeta `Scripts` de Python no está en el PATH. Usa `python -m pytest`, `python -m bandit`, `python -m pip_audit` |
| `$env:PYTHONPATH=...` da error "El nombre de archivo… no son correctos" | Estás en CMD, no en PowerShell. En CMD usa `set PYTHONPATH=src` |
| `ModuleNotFoundError: cti_lab` | Falta `PYTHONPATH=src` en esa ventana, o no estás en la raíz del proyecto |
| `ModuleNotFoundError: sklearn` (o `docx`, `pptx`, `markdown`) | Instala con `python -m pip install -r requirements.txt` |
| `ollama serve` → *Only one usage of each socket address* | No es un error: Ollama ya está corriendo en segundo plano |
| `ollama ps` sale vacío | Normal: solo muestra modelos cargados en memoria; se cargan al primer uso |
| `Connection refused` | Ollama no está abierto. Ábrelo desde el menú Inicio |
| Muy lento y `ollama ps` dice `CPU` | Actualiza el driver de NVIDIA, reinicia Ollama y conecta el portátil a la corriente |
| `APITimeoutError` / la ejecución se queda colgada | A veces un modelo pequeño no termina de generar JSON. En `src/cti_lab/llm.py` crea el cliente con `OpenAI(..., timeout=120, max_retries=1)` y agrega `max_tokens=512` a la llamada de `chat.completions.create` |
| Un script falla y no se guardó nada | Los resultados se guardan solo al terminar todos los modelos. Corre primero con un solo modelo para probar |
| Hay que reiniciar Ollama | Clic derecho en su icono de la bandeja → *Quit*, y ábrelo de nuevo desde Inicio |

## 7. Estructura del proyecto

```
.
├── src/cti_lab/             Paquete principal
│   ├── schemas.py             CTIReport (pydantic)
│   ├── baseline.py            Extractor de regex (determinista)
│   ├── llm.py                 Cliente de Ollama (API compatible con OpenAI)
│   ├── extract.py             Extractor con LLM + reintentos
│   ├── hybrid.py              Extractor híbrido (regex + LLM)
│   ├── evaluate.py            Precisión, recall y F1 contra ground_truth
│   ├── feed.py                Carga del feed Feodo Tracker
│   ├── attribution.py         Experimento A: atribución de botnets
│   ├── brief.py               Experimento B: boletín y alucinaciones
│   └── ttp.py                 Experimento C: mapeo a MITRE ATT&CK
├── scripts/                 Ejecutores y utilidades
│   ├── run_extraction_eval.py, run_experiments.py, run_ttp.py
│   ├── ver_caso.py            Informe de un caso para el cliente
│   ├── make_figures.py, build_report.py, build_slides.py
│   ├── prepare_attack.py      Descarga y prepara el dataset de ATT&CK
│   └── pack.py, make_notebook.py   Empaquetado para Colab
├── data/                    Reportes sintéticos, ground truth, feed y ATT&CK
├── report/                  Resultados, figuras, informe y casos generados
├── tests/test_lab.py        Pruebas con LLM simulado
├── notebooks/               Notebook para Google Colab
├── pytest.ini               Configura PYTHONPATH para pytest
└── requirements.txt
```

## 8. Limitaciones y fuentes

**Limitaciones declaradas**
- La parte de extracción usa solo **7 reportes sintéticos**. El baseline de regex llega a F1 = 1,0 sobre ellos, así que esos datos no distinguen bien entre métodos; conviene sumar reportes reales con verdad de referencia.
- Los experimentos tienen **tamaños pequeños** (100 casos en TTP, 8 por familia en atribución).
- ATT&CK es público y probablemente forma parte del entrenamiento de los LLM (posible contaminación).
- Los modelos evaluados son pequeños (2 a 3B); modelos mayores pueden comportarse distinto.
- El resumen, actor y severidad generados por el LLM **siempre requieren revisión de un analista**.

**Fuentes de datos**
- Feodo Tracker, abuse.ch (lista de C2 de botnets).
- MITRE ATT&CK (procedimientos, tácticas y técnicas).
- Proyecto basado en el tutorial de Théo Foucher (Colab + Ollama + API compatible con OpenAI), según el enunciado del curso.

Respeta los términos de uso de cada fuente si redistribuyes los datos.