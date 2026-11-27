"""Genera notebooks/colab_cti_lab.ipynb. Ejecutar: python scripts/make_notebook.py"""
import json
from pathlib import Path
REPO = "REPO_URL_AQUI"  # TODO: URL git del proyecto, o subir carpeta a Colab/Drive
C = []
md = lambda s: C.append({"cell_type": "markdown", "metadata": {}, "source": s})
code = lambda s: C.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})
md("# Laboratorio CTI con LLM (Colab + Ollama)\nRuntime > Change runtime type > **T4 GPU**. Antes de ejecutar: subir `cibr.zip` (generado con `python scripts/pack.py`) al panel de archivos de Colab.")
code("!sudo apt-get update -qq && sudo apt-get install -y -qq pciutils zstd\n!curl -fsSL https://ollama.com/install.sh | sh")
code("import subprocess, time\nsubprocess.Popen(['ollama','serve'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\ntime.sleep(5)\n!ollama pull llama3.2\n!ollama pull qwen2.5:3b\n!ollama pull gemma2   # 9B, cabe en T4")
code("%pip install -q openai pydantic pandas matplotlib markdown python-docx\n!unzip -oq /content/cibr.zip -d /content/cibr\n%cd /content/cibr\nimport os; os.environ['PYTHONPATH']='src'")
code("import sys; sys.path.insert(0,'src')\nfrom cti_lab.llm import chat\nprint(chat([{'role':'user','content':'Di hola como analista SOC'}], model='llama3.2'))")
md("## 1. Extraccion de IOCs/TTPs: regex vs LLM vs hibrido")
code("!python scripts/run_extraction_eval.py llama3.2 qwen2.5:3b gemma2")
md("## 2. Datos reales (Feodo Tracker): atribucion de familia y boletin fiel")
code("!python scripts/run_experiments.py llama3.2 qwen2.5:3b gemma2")
md("## 3. Figuras e informe")
code("!python scripts/make_figures.py\nfrom IPython.display import Image, display\nfor f in ['extraction_f1','attribution','architecture']: display(Image(f'report/fig/{f}.png'))")
code("!python scripts/build_report.py   # luego descargar report/INFORME.docx")
Path(__file__).resolve().parents[1].joinpath("notebooks/colab_cti_lab.ipynb").write_text(json.dumps(
    {"cells": C, "metadata": {"accelerator": "GPU"}, "nbformat": 4, "nbformat_minor": 5}, indent=1))
