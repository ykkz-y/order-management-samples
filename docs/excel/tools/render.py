"""見た目の確認用（Excel が必要）。python render.py <xlsx> <シート名> [ページ番号(0始まり)]
→ %TEMP%\\excel-design-render\\<シート名>-<ページ>.png
"""
import os
import subprocess
import sys
import tempfile

import pymupdf

here = os.path.dirname(os.path.abspath(__file__))
xlsx, sheet = sys.argv[1], sys.argv[2]
outdir = os.path.join(tempfile.gettempdir(), "excel-design-render")
os.makedirs(outdir, exist_ok=True)
pdf = os.path.join(outdir, f"{sheet}.pdf")
subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", os.path.join(here, "render.ps1"),
                os.path.abspath(xlsx), sheet, pdf], check=True)
doc = pymupdf.open(pdf)
pages = [int(sys.argv[3])] if len(sys.argv) > 3 else range(len(doc))
for i in pages:
    out = os.path.join(outdir, f"{sheet}-{i + 1}.png")
    doc[i].get_pixmap(dpi=110).save(out)
    print(out)
