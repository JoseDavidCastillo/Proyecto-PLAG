"""Genera report/PRESENTACION.pptx (con notas del orador). Requiere python-pptx y las figuras de make_figures.py"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt

R = Path(__file__).resolve().parents[1] / "report"
p = Presentation(); p.slide_width, p.slide_height = Inches(13.33), Inches(7.5)


def slide(title, bullets=None, img=None, notes=""):
    s = p.slides.add_slide(p.slide_layouts[5])
    s.shapes.title.text = title
    s.shapes.title.text_frame.paragraphs[0].font.size = Pt(32)
    if bullets:
        w = 6.0 if img else 12.0
        tb = s.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(w), Inches(5.5)).text_frame
        tb.word_wrap = True
        for i, b in enumerate(bullets):
            para = tb.paragraphs[0] if i == 0 else tb.add_paragraph()
            para.text = "• " + b; para.font.size = Pt(20); para.space_after = Pt(10)
    if img:
        s.shapes.add_picture(str(R / img), Inches(6.8 if bullets else 1.2), Inches(1.6), width=Inches(6.2 if bullets else 11))
    s.notes_slide.notes_text_frame.text = notes


slide("Laboratorio CTI con LLM locales", [
      "Colab/GPU local + Ollama aplicado a Cyber Threat Intelligence",
      "Extracción de IOCs/TTPs, feed de C2s (Feodo) y mapeo MITRE ATT&CK",
      "Equipo: [NOMBRES]"],
      notes="Presentar el tema: seguimos el tutorial de Théo Foucher (Colab + Ollama) y lo aplicamos a CTI.")

slide("Objetivos", [
      "Replicar el laboratorio gratuito LLM + Ollama del artículo",
      "Caso 1: extraer IPs, dominios, URLs, hashes, CVEs y técnicas de reportes",
      "Caso 2 (real): atribuir familias en botnet C2s (feed abuse.ch Feodo)",
      "Caso 3 (real): mapear ~16k procedimientos reales a tácticas/técnicas MITRE ATT&CK"],
      notes="Enfatizar que medimos cuantitativamente baselines clásicos vs LLMs pequeños.")

slide("Arquitectura", img="fig/architecture.png",
      notes="Izquierda a derecha: fuentes de datos CTI, dos flujos (regex determinista y LLM vía Ollama), combinación híbrida y evaluación de métricas.")

slide("Implementación (pasos)", [
      "1. GPU (Colab T4 o RTX local) + instalar Ollama + `ollama serve`",
      "2. `ollama pull` llama3.2, qwen2.5:3b, gemma2:2b",
      "3. Cliente OpenAI -> http://localhost:11434/v1",
      "4. Salida estructurada JSON validada con Pydantic",
      "5. Evaluación objetiva vs ground truth"],
      notes="Todo es reproducible vía scripts, tests unitarios y notebook.")

slide("Resultado 1: extracción de IOCs", [
      "LLM solo: F1 0.83–0.88 (fallan URLs y dominios)",
      "Regex: 1.00 (en datos sintéticos explícitos)",
      "HÍBRIDO (regex + LLM): 0.99–1.00",
      "Conclusión: regex para lo explícito, LLM para contexto"], img="fig/extraction_f1.png",
      notes="Aclarar con transparencia que el ground truth de los 7 reportes es sintético. El valor está en la combinación híbrida.")

slide("Resultado 2: feed de botnets Feodo", [
      "Atribuir familia de malware desde metadatos C2 (7 980 C2s)",
      "Azar/Mayoría: 14 %",
      "Tabla estadística puerto→familia: 52 %",
      "LLMs (2–3B): 14–34 % (no superan tabla simple)",
      "Boletín diario: 0 % de IPs inventadas en el texto"], img="fig/attribution.png",
      notes="Los LLMs pequeños resumen fielmente los datos que ven en el prompt, pero adivinan a ciegas en atribución.")

slide("Resultado 3: mapeo MITRE ATT&CK (16k casos)", [
      "15 977 procedimientos reales de ciberamenazas",
      "Clasificación de Táctica (15 clases):",
      "  - TF-IDF + SVM lineal: 83 % accuracy",
      "  - LLMs (2–3B): 16–47 % (zero-shot) / 40–56 % (few-shot)",
      "Técnicas exactas (T####): LLMs inventan IDs; SVM logra 76 %"], img="fig/ttp_tactic.png",
      notes="Conclusión contundente: cuando hay datos etiquetados abundantes, el ML supervisado clásico sigue siendo superior y mucho más rápido que un LLM pequeño.")

slide("Limitaciones y Conclusiones", [
      "Laboratorio LLM local/Colab viable y gratuito en minutos",
      "Regex y ML clásico superan a LLMs 2-3B en extracción pura y categorización",
      "LLMs destacan en sintetizar, estructurar y redactar",
      "Arquitectura recomendada: HÍBRIDA (ML/Regex + LLM)"],
      notes="Cierre de la presentación. Destacar la madurez de la solución híbrida.")

p.save(R / "PRESENTACION.pptx"); print("ok slides")
