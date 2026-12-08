"""Extract the scoped academic sources locally; never redistribute them."""
from pathlib import Path
import hashlib
import sys
import zipfile
sys.stdout.reconfigure(encoding='utf-8')

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tmp/pdf-tools'))
import pymupdf

out = ROOT / 'tmp/pdfs'
out.mkdir(parents=True, exist_ok=True)
materials = ROOT.parent / 'descargados'
with zipfile.ZipFile(materials / 'tarea base datos sql/Tarea bases de datos SQL.zip') as archive:
    entry = next(n for n in archive.namelist() if '/Enunciado/' in n and n.endswith('.pdf'))
    sources = [('assignment', archive.read(entry))]
sources.append(('report', (materials / 'TRABAJO FINAL SQL CARLOS EDUARDO ALBORNOZ MANZANO.pdf').read_bytes()))
for name, content in sources:
    doc = pymupdf.open(stream=content, filetype='pdf')
    text = '\n'.join(f'\n--- PAGE {i + 1} ---\n{page.get_text()}' for i, page in enumerate(doc))
    (out / f'{name}.txt').write_text(text, encoding='utf-8')
    for i, page in enumerate(doc):
        page.get_pixmap(matrix=pymupdf.Matrix(1.2, 1.2)).save(out / f'{name}-{i + 1}.png')
    print(name, 'pages=', len(doc), 'sha256=', hashlib.sha256(content).hexdigest())
    print(text)
