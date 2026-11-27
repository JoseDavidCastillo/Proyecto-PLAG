# Informe: Laboratorio gratuito de ciberseguridad con LLM (Colab + Ollama) – Caso CTI

## 1. Resumen Ejecutivo
Se implementó un laboratorio reproducible basado en Google Colab (GPU T4) y Ollama para extraer automáticamente indicadores de compromiso (IPs, dominios, URLs, hashes, CVEs) y técnicas MITRE ATT&CK desde reportes de inteligencia de amenazas, y se comparó con un baseline determinista de expresiones regulares. Resultados principales: (1) los LLM de 2-3B fallan sobre todo en URLs y dominios (F1 medio 0.83-0.88); (2) un extractor **híbrido** (regex para IOCs + LLM para contexto) alcanza F1 0.99-1.00; (3) con 16k procedimientos reales de MITRE ATT&CK, un SVM TF-IDF clasifica la táctica con 0.83 de accuracy frente a 0.16-0.56 de los LLM; (4) con datos reales del feed Feodo (7 980 C2), los LLM pequeños apenas superan el azar en atribución de familia (14-34 % vs 52 % de una tabla puerto→familia) pero resumen sin inventar IPs cuando los datos están en el prompt. Los experimentos se ejecutaron con Ollama sobre una RTX 3050 (6 GB), equivalente en espíritu a la T4 de Colab; el notebook de Colab está preparado (`notebooks/colab_cti_lab.ipynb`).

## 2. Objetivos
- Replicar el tutorial de Théo Foucher (Colab + Ollama + API OpenAI-compatible).
- Aplicarlo a CTI: salida JSON validada con Pydantic.
- Medir calidad (precisión/recall/F1) LLM vs regex.

## 3. Alcance y limitaciones
- Parte A: 7 reportes sintéticos (no representativos); parte B: feed real Feodo (muestras pequeñas: 56 casos, 3 boletines por modelo); modelos pequeños (llama3.2, gemma2); sin fine-tuning; Colab gratuito es efímero y con cuotas de GPU.
- Ground truth manual (parte A); técnicas ATT&CK solo por ID explícito.
- Pendiente: ampliar con datasets de Awesome-Cybersecurity-Datasets.

## 4. Arquitectura implementada
![Arquitectura](fig/architecture.png)

Versión editable (mermaid):
```mermaid
flowchart LR
  R[Reportes CTI .txt] --> B[Baseline regex]
  R --> P[Prompt + esquema]
  P --> O[Ollama en Colab T4 - llama3.2/gemma2]
  O --> V[Validación Pydantic + reintentos]
  B --> E[Evaluación P/R/F1 vs ground truth]
  V --> E
  E --> G[Tablas y gráficos]
```

## 5. Guía de implementación (alto nivel)
1. Colab: runtime T4 GPU. 2. Instalar Ollama (`install.sh`, `pciutils`). 3. `ollama serve` en segundo plano. 4. `ollama pull llama3.2 gemma2`. 5. Instalar `openai pydantic pandas`. 6. Cliente OpenAI con `base_url=http://localhost:11434/v1`. 7. Extracción + validación. 8. Evaluación (`python -m cti_lab.evaluate`).

## 6. Observaciones experimentales
Entorno real: Ollama local (WSL2) con RTX 3050 6 GB (equivalente en espíritu a la T4 de Colab), 7 reportes sintéticos (1 sin IOCs, 1 con IP interna distractora), temperatura 0, JSON mode, F1 por campo (media sobre reportes):

| Campo | Regex | llama3.2 (3B) | gemma2:2b | qwen2.5:3b |
|---|---|---|---|---|
| cves | 1.00 | 1.00 | 1.00 | 1.00 |
| hashes | 1.00 | 1.00 | 1.00 | 1.00 |
| ips | 0.95 | 0.86 | 1.00 | 0.86 |
| domains | 1.00 | 0.91 | 0.74 | 0.67 |
| mitre_techniques | 1.00 | 1.00 | 0.71 | 0.81 |
| urls | 1.00 | 0.50 | 0.50 | 0.57 |


**Extractor híbrido** (IOCs por regex + contexto/técnicas del LLM, con degradación a regex si el LLM falla). F1 medio sobre los 6 campos (7 reportes sintéticos):

| Método | F1 medio | Latencia (7 reportes) |
|---|---|---|
| regex | 1.000 | <1 s |
| llama3.2 solo / + regex | 0.877 / **1.000** | 16 s |
| qwen2.5:3b solo / + regex | 0.881 / 0.987 | 28 s |
| gemma2:2b solo / + regex | 0.825 / 0.992 | 30-37 s |

![F1](fig/extraction_f1.png)

> Advertencia de validez: los reportes sintéticos los escribimos con IOCs explícitos, por lo que regex parece "perfecto" por construcción (el único caso difícil, la IP interna, se resolvió filtrando RFC1918). El resultado fiable es la comparación **relativa**: añadir regex a un LLM pequeño elimina sus errores de URLs/dominios/IPs; sobre reportes reales (texto ofuscado, IOCs en imágenes/PDF) regex bajaría y el LLM aportaría más.

Observaciones:
- Regex es perfecto en IOCs explícitos y desfangueo (`hxxp`, `[.]`), pero su único error fue incluir la IP interna 10.0.0.5 (no distingue contexto).
- Los LLM pequeños fallan sobre todo en **URLs/dominios** (des-ofuscación incompleta, URLs inventadas o truncadas) y, según el modelo, en técnicas ATT&CK. Hashes y CVEs son fiables.
- Primeras salidas con llama3.2 devolvieron `null`/listas donde se esperaba string: se añadió normalización en el esquema Pydantic y reintentos.
- Latencia: ~17 s para 7 reportes con llama3.2 en GPU (la primera llamada incluye ~1 min de carga del modelo).
- Limitación: muestra muy pequeña; las diferencias entre modelos no son estadísticamente significativas.
Resultados crudos: `report/results_*.csv`.

### 6.1 Caso con datos reales: feed abuse.ch Feodo Tracker (de Awesome-Cybersecurity-Datasets, sección "URLs & Domain Names")
Se usó el snapshot `ipblocklist_aggressive.csv` (7 980 C2 reales de botnets; 7 familias: QakBot, BumbleBee, TrickBot, Emotet, Dridex, Pikabot, BazarLoader; casi todos ya offline). Nota: el feed URLhaus del mismo listado ahora exige API key (410 en la URL antigua) y no se usó.

![Atribución](fig/attribution.png)

**Experimento A – atribución de familia** a partir de IP, puerto y fechas (56 casos, balanceado: azar/mayoría = 14.3 %). Accuracy:

| Método | Accuracy |
|---|---|
| Mayoría | 0.143 |
| Tabla puerto→familia (entrenada con el resto del feed) | **0.518** |
| llama3.2 zero-shot / few-shot | 0.161 / 0.143 |
| gemma2:2b zero-shot / few-shot | 0.143 / 0.214 |
| qwen2.5:3b zero-shot / few-shot | 0.196 / 0.339 |

Los LLM pequeños no superan apenas el azar zero-shot: sin conocimiento real de la infraestructura, "adivinan" (p. ej. qwen zero-shot predice casi siempre TrickBot). Un clasificador trivial basado en datos gana con holgura; el few-shot ayuda pero no alcanza al baseline.

**Experimento B – boletín diario fiel** (20 C2 de entrada, 3 semillas por modelo; se verifica con código cada IP citada):

| Modelo | IPs inventadas | Cobertura de IPs de entrada | Líneas con familia mal asociada |
|---|---|---|---|
| llama3.2 | 0 % | 75–95 % | 0 |
| gemma2:2b | 0 % | 80–95 % | 0 |
| qwen2.5:3b | 0 % | 100 % | 0, 1, 2 |

Con los datos en contexto, los modelos no inventaron IPs (resumir es mucho más fácil que recordar), pero omiten entradas y qwen asocia mal alguna familia. Tiempos: ~1 min (llama3.2) vs ~6 min (gemma2:2b, qwen2.5:3b), incluyendo carga/intercambio de modelos con 6 GB de VRAM.

Reproducir: `PYTHONPATH=src python scripts/run_experiments.py llama3.2 gemma2:2b qwen2.5:3b` -> `report/experiments.json`.

### 6.2 Caso con datos reales: mapeo de procedimientos CTI a MITRE ATT&CK
Dataset: **15 977 descripciones reales de procedimientos** de MITRE ATT&CK (relaciones "uses" grupo/malware → técnica, p. ej. *"Indrik Spider used Cobalt Strike to carry out credential dumping using ProcDump"*), con etiqueta de técnica y táctica (`data/attack/procedures.jsonl`, generado con `scripts/prepare_attack.py`). Test: 100 ejemplos aleatorios; entrenamiento del baseline con el resto.

| Tarea | Mayoría | TF-IDF+SVM | llama3.2 | qwen2.5:3b | gemma2:2b |
|---|---|---|---|---|---|
| Táctica (15 clases), zero-shot | 0.26 | **0.83** | 0.16 | 0.40 | 0.47 |
| Táctica, few-shot (8 ejemplos) | – | – | 0.40 | 0.49 | 0.56 |
| ID de técnica (padre, T####) | 0.04 | **0.76** | 0.02 | 0.01 | 0.00 |
| ID de técnica exacto | – | – | 0.00 | 0.01 | 0.00 |

![Táctica ATT&CK](fig/ttp_tactic.png)

Observaciones:
- Un clasificador clásico (TF-IDF + SVM lineal, segundos de entrenamiento en CPU) supera ampliamente a los LLM de 2-3B: 0.83 vs 0.16-0.56 en táctica y 0.76 vs ≈0 en ID de técnica. Los LLM pequeños no recuerdan los IDs ATT&CK (inventan IDs).
- Few-shot mejora la táctica de forma consistente (+0.09 a +0.24).
- **Hallazgo de validez:** una primera ejecución usaba la lista de 14 tácticas de versiones anteriores; la versión actual de ATT&CK (v19) dividió *defense-evasion* en *stealth* y *defense-impairment*. Al corregir la lista y añadir una pista en el prompt, el accuracy zero-shot subió (p. ej. gemma2 0.35 → 0.47). Moraleja: los LLM y los datos de referencia se desactualizan; hay que validar contra la versión vigente.
- Sesgos/limitaciones: el split aleatorio permite que frases casi idénticas (misma técnica, distinto actor) aparezcan en train y test, lo que **favorece al baseline supervisado**; ATT&CK es público y pudo estar en el entrenamiento de los LLM (contaminación posible, aunque no se refleja en buenos resultados); n=100.

## 7. Conclusiones
- Un laboratorio LLM gratuito (Ollama + GPU modesta) es viable y se monta en minutos.
- Para IOCs explícitos, regex supera a LLMs pequeños en exactitud y coste; el LLM aporta valor en contexto (resumen, severidad, distinguir IOC malicioso vs interno, inferir técnicas por descripción).
- Sobre 16k procedimientos ATT&CK reales, un SVM con TF-IDF supera por mucho a los LLM de 2-3B (0.83 vs ≤0.56 táctica; 0.76 vs ≈0 técnica): para clasificación con datos etiquetados abundantes, ML clásico primero.
- Con datos reales, el LLM sirve para resumir/redactar (cero IPs inventadas con los datos en contexto) pero no para inferir atribución sin entrenamiento; un baseline estadístico simple lo supera.
- Recomendación: arquitectura **híbrida** (regex para IOCs + LLM para contexto/clasificación y filtrado), validación de esquema y reintentos.
- Trabajo futuro: datasets reales, más modelos (gemma2 9B, llama3.1 8B en Colab T4), técnicas inferidas sin ID, evaluación de alucinaciones.
