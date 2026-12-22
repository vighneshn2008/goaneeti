"""Render a scanned affidavit to scratch/<name>/p<N>.png (dpi 110) and contact sheets: python pipeline/aff_sheets.py <pdf> <name>"""
import sys, pathlib, pymupdf
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]; pdf, name = sys.argv[1], sys.argv[2]
o = R / "scratch" / name; o.mkdir(parents=True, exist_ok=True)
d = pymupdf.open(R / "archive/eci_affidavits" / pdf)
for i, p in enumerate(d): p.get_pixmap(dpi=110).save(o / f"p{i+1}.png")
n = d.page_count; per = 12
for s in range(0, n, per):
    ims = [Image.open(o / f"p{i}.png") for i in range(s + 1, min(n, s + per) + 1)]; w, h = ims[0].size; sh = Image.new("RGB", (6 * w // 3, 2 * h // 3 + 10), "white")
    for k, im in enumerate(ims): sh.paste(im.resize((w // 3, h // 3)), ((k % 6) * w // 3, (k // 6) * h // 3))
    sh.save(o / f"sheet{s // per}.png")
print(n)
