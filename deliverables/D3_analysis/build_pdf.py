"""Convierte los documentos en Markdown de esta carpeta a PDF, con las figuras adentro.

Pasa el Markdown a HTML y lo imprime a PDF con Google Chrome sin ventana. Necesita el
paquete ``markdown`` y Chrome instalado. Correr desde la carpeta del capstone:

    uv run --with markdown python deliverables/D3_analysis/build_pdf.py
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
DOCS = ["resumen_heuristico_es.md", "avance_etapa1_advisors_es.md", "D3_results_draft.md"]

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1d1d1f; }
h1 { font-size: 20pt; margin: 0 0 4pt; }
h2 { font-size: 14pt; margin: 20pt 0 6pt; padding-bottom: 3pt; border-bottom: 1px solid #d0d0d0; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 14pt 0 4pt; break-after: avoid; }
p, li { orphans: 3; widows: 3; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0 10pt; font-size: 8.8pt; break-inside: avoid; }
th, td { border: 1px solid #c8c8c8; padding: 3.5pt 5pt; text-align: left; vertical-align: top; }
th { background: #f0f0f2; }
p:has(+ table) { break-after: avoid; }
blockquote { margin: 8pt 0; padding: 2pt 10pt; border-left: 3px solid #c8c8c8; color: #444; font-size: 9.5pt; }
code { font-family: Menlo, Consolas, monospace; font-size: 8.8pt; background: #f3f3f5; padding: 0 2pt; border-radius: 2pt; }
pre { background: #f3f3f5; padding: 7pt 9pt; border-radius: 3pt; break-inside: avoid; white-space: pre-wrap; }
pre code { background: none; padding: 0; font-size: 8.4pt; }
p:has(> img) { text-align: center; margin: 10pt 0 2pt; break-inside: avoid; break-after: avoid; }
img { max-width: 100%; max-height: 118mm; }
p:has(> img) + p { text-align: center; font-size: 9pt; color: #555; margin: 0 12mm 12pt; }
"""


def build(name: str) -> Path:
    src = HERE / name
    body = markdown.markdown(src.read_text(encoding="utf8"), extensions=["tables", "fenced_code", "sane_lists"])
    html = f'<!doctype html><html lang="{"en" if name.startswith("D3") else "es"}"><head><meta charset="utf-8"><base href="{HERE.as_uri()}/"><style>{CSS}</style></head><body>{body}</body></html>'
    out = src.with_suffix(".pdf")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(html, encoding="utf8")
        subprocess.run(
            [str(CHROME), "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
             f"--user-data-dir={tmp}/profile", f"--print-to-pdf={out}", page.as_uri()],
            check=True, capture_output=True, timeout=120,
        )
    return out


if __name__ == "__main__":
    if not CHROME.exists():
        sys.exit(f"Google Chrome no está en {CHROME}")
    for name in DOCS:
        print(build(name))
