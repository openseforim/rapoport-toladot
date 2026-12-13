"""Check the archive.org zip of page images and write the pages of the Nathan biography as greyscale PNG:
data/pages/pNNN.png (NNN = printed page; preface V-VIII as p005..p008).
  py -3.13 -I scripts/unpack_pages.py <zip>"""
import hashlib, io, sys, zipfile
from pathlib import Path
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import pages
z = Path(sys.argv[1])
h = hashlib.md5()
with z.open("rb") as f:
    for b in iter(lambda: f.read(1 << 22), b""):
        h.update(b)
print("md5", h.hexdigest(), "(archive.org: 26f8ed8133a1e7323bb2d6356ea2d006)", flush=True)
zf = zipfile.ZipFile(z)
names = sorted(n for n in zf.namelist() if n.endswith(".jp2"))
print(len(names), "images;", names[0], "...", names[-1], flush=True)
out = ROOT / "data" / "pages"; out.mkdir(parents=True, exist_ok=True)
todo = {5: 11, 6: 14, 7: 13, 8: 16}
todo.update({p: pages.image_of(p) for p in range(9, 128)})
for i, (p, n) in enumerate(sorted(todo.items()), 1):
    dst = out / f"p{p:03d}.png"
    if dst.exists():
        continue
    im = Image.open(io.BytesIO(zf.read(names[n + 1])))  # the viewer leaves out image 0000: viewer n = file n+1.convert("L")
    im.save(dst)
    if i % 10 == 0 or i == 1:
        print(f"{i}/{len(todo)} p{p:03d} <- {names[n + 1]} {im.size}", flush=True)
print("done", len(list(out.glob('p*.png'))), "pages")
