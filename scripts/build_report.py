"""Convierte report/INFORME.md -> report/INFORME.html (autocontenido, imprimible a PDF) y INFORME.docx.
Uso: python scripts/build_report.py   (requiere: pip install markdown python-docx)"""
import base64, re
from pathlib import Path
import markdown

R = Path(__file__).resolve().parents[1] / "report"
md = (R / "INFORME.md").read_text(encoding="utf-8")

# HTML con imágenes embebidas (mermaid se muestra como código; la figura PNG ya cubre la arquitectura)
html = markdown.markdown(md, extensions=["tables", "fenced_code"])
def emb(m):
    f = R / m.group(1)
    return 'src="data:image/png;base64,' + base64.b64encode(f.read_bytes()).decode() + '"'
html = re.sub(r'src="(fig/[^"]+)"', emb, html)
css = "body{font-family:Arial;max-width:900px;margin:2em auto;line-height:1.5}img{max-width:100%}table{border-collapse:collapse}td,th{border:1px solid #999;padding:4px 8px}pre{background:#f4f4f4;padding:8px;overflow:auto}"
(R / "INFORME.html").write_text(f"<html><head><meta charset='utf-8'><style>{css}</style></head><body>{html}</body></html>", encoding="utf-8")

# DOCX
from docx import Document
from docx.shared import Inches
d = Document()
lines = md.splitlines(); i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith("```"):
        j = i + 1; blk = []
        while not lines[j].startswith("```"): blk.append(lines[j]); j += 1
        if blk and not blk[0].startswith(("flowchart", "graph")): d.add_paragraph("\n".join(blk)).style = "No Spacing"
        i = j + 1; continue
    m = re.match(r"!\[.*\]\((.+)\)", l)
    if m: d.add_picture(str(R / m.group(1)), width=Inches(6.3))
    elif l.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            if not re.match(r"^\|[-| ]+\|$", lines[i]): rows.append([c.strip() for c in lines[i].strip("|").split("|")])
            i += 1
        t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
        for r, row in enumerate(rows):
            for c, v in enumerate(row): t.cell(r, c).text = v.replace("**", "").replace("`", "")
        continue
    elif l.startswith("#"):
        n = len(l) - len(l.lstrip("#")); d.add_heading(l.lstrip("# ").strip(), min(n, 3))
    elif l.startswith(("- ", "> ")): d.add_paragraph(l[2:].replace("**", "").replace("`", ""), style="List Bullet")
    elif l.strip(): d.add_paragraph(l.replace("**", "").replace("`", ""))
    i += 1
d.save(R / "INFORME.docx"); print("ok: INFORME.html, INFORME.docx")
