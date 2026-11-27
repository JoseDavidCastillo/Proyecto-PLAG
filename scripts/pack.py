"""Empaqueta el proyecto para subirlo a Colab: python scripts/pack.py -> cibr.zip"""
import zipfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]
with zipfile.ZipFile(R / "cibr.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for top in ["src", "data", "scripts", "report", "requirements.txt", "pytest.ini"]:
        p = R / top
        for f in ([p] if p.is_file() else p.rglob("*")):
            if f.is_file() and "__pycache__" not in str(f):
                z.write(f, f.relative_to(R))
print("creado cibr.zip")
