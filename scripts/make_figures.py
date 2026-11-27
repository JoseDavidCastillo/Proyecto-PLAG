"""Genera figuras en report/fig/ a partir de report/extraction_f1.csv y report/experiments.json"""
import json
from pathlib import Path
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[1] / "report"
(R / "fig").mkdir(exist_ok=True)
df = pd.read_csv(R / "extraction_f1.csv", index_col=0)
ax = df.plot.bar(figsize=(11, 4.5), width=0.85)
ax.set_ylabel("F1"); ax.set_title("Extracción de IOCs/TTPs: F1 por campo y método"); ax.legend(fontsize=7, ncol=3)
plt.xticks(rotation=20); plt.tight_layout(); plt.savefig(R / "fig/extraction_f1.png", dpi=150); plt.close()

d = json.load(open(R / "experiments.json"))
labels = ["majority", "port_table", "llm_zero", "llm_few"]
names = ["Mayoría", "Tabla puerto", "LLM zero-shot", "LLM few-shot"]
fig, ax = plt.subplots(figsize=(8, 4))
w = 0.2
for i, m in enumerate(d):
    ax.bar([x + i * w for x in range(4)], [d[m]["attribution"][k] for k in labels], w, label=m)
ax.set_xticks([x + w for x in range(4)]); ax.set_xticklabels(names)
ax.axhline(1 / 7, ls="--", c="gray"); ax.set_ylabel("Accuracy")
ax.set_title("Atribución de familia de botnet (Feodo, 56 casos)"); ax.legend()
plt.tight_layout(); plt.savefig(R / "fig/attribution.png", dpi=150)
print("ok")

# Diagrama de arquitectura
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(11, 4)); ax.axis("off"); ax.set_xlim(0, 11); ax.set_ylim(0, 4)
def box(x, y, t, c="#dbe9ff", w=2.0, h=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=c, ec="#333"))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8)
def arr(x1, y1, x2, y2): ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->"))
box(0.2, 1.55, "Fuentes CTI\n(reportes .txt,\nfeed Feodo CSV)", "#ffe9b3")
box(3.0, 2.7, "Regex determinista\n(IOCs, desfangueo,\nfiltro IP privadas)")
box(3.0, 0.4, "Prompt + esquema JSON\n(Pydantic + reintentos)")
box(5.8, 0.4, "Ollama (GPU)\nllama3.2 / gemma2 /\nqwen2.5", "#d4f4d4")
box(5.8, 2.7, "Extractor HÍBRIDO\n(IOCs regex + contexto LLM)", "#f4d4f4")
box(8.6, 1.55, "Evaluación\nP/R/F1, accuracy,\nalucinaciones, latencia", "#ffd6d6", w=2.2)
arr(2.2, 2.0, 3.0, 3.1); arr(2.2, 1.9, 3.0, 0.9); arr(5.0, 0.85, 5.8, 0.85)
arr(5.0, 3.15, 5.8, 3.15); arr(6.8, 1.3, 6.8, 2.7); arr(7.8, 3.1, 8.6, 2.2); arr(7.8, 0.85, 8.6, 1.7)
ax.set_title("Arquitectura implementada (Colab/GPU local + Ollama)")
plt.tight_layout(); plt.savefig(R / "fig/architecture.png", dpi=150)

# Experimento C: ATT&CK
t = json.load(open(R / "ttp.json"))
fig, ax = plt.subplots(figsize=(9, 4))
cols = ["majority", "tfidf_svm", "llm_zero", "llm_few"]; nm = ["Mayoría", "TF-IDF+SVM", "LLM zero-shot", "LLM few-shot"]
for i, m in enumerate(t):
    ax.bar([x + i * 0.2 for x in range(4)], [t[m]["tactic"][c] for c in cols], 0.2, label=m)
ax.set_xticks([x + 0.2 for x in range(4)]); ax.set_xticklabels(nm); ax.set_ylabel("Accuracy")
ax.set_title("Táctica ATT&CK desde procedimientos reales (n=100, 15 clases)"); ax.legend()
plt.tight_layout(); plt.savefig(R / "fig/ttp_tactic.png", dpi=150)
