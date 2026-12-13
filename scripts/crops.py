"""Strips of page images for reading: data/work/crops/pNNN_k.png.
  py -3.13 -I scripts/crops.py heads            one sheet with the running heads of pp. 9-30 (check of the page map)
  py -3.13 -I scripts/crops.py 9 10 ...         5 strips for each page given"""
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "work" / "crops"; OUT.mkdir(parents=True, exist_ok=True)


def block(im):
    """Bounding box of the dark print, from row and column sums of a threshold image (margins and stains cut)."""
    g = im.point(lambda v: 255 if v < 110 else 0)
    w, h = g.size
    small = g.resize((w // 8, h // 8), Image.BOX)
    px = small.load(); sw, sh = small.size
    rows = [sum(1 for x in range(sw) if px[x, y] > 40) for y in range(sh)]
    cols = [sum(1 for y in range(sh) if px[x, y] > 40) for x in range(sw)]
    ys = [y for y, v in enumerate(rows) if v > sw * 0.06]
    xs = [x for x, v in enumerate(cols) if v > sh * 0.06]
    return (max(0, xs[0] * 8 - 60), max(0, ys[0] * 8 - 140), min(w, xs[-1] * 8 + 70), min(h, ys[-1] * 8 + 60))


if sys.argv[1] == "heads":
    sheet = Image.new("L", (1300, 22 * 100), 255)
    for i, p in enumerate(range(9, 31)):
        im = Image.open(ROOT / "data" / "pages" / f"p{p:03d}.png").convert("L")
        x0, y0, x1, y1 = block(im)
        strip = im.crop((x0, y0, x1, y0 + 260)).resize((1300, int(260 * 1300 / (x1 - x0))))
        sheet.paste(strip.crop((0, 0, 1300, 100)), (0, i * 100))
    sheet.save(OUT / "heads.png"); print("heads.png")
else:
    for p in map(int, sys.argv[1:]):
        im = Image.open(ROOT / "data" / "pages" / f"p{p:03d}.png").convert("L")
        x0, y0, x1, y1 = block(im)
        n = 5; step = (y1 - y0) / n
        for k in range(n):
            a = int(y0 + k * step - (40 if k else 0)); b = int(y0 + (k + 1) * step + 40)
            im.crop((x0, a, x1, min(b, im.size[1]))).save(OUT / f"p{p:03d}_{k + 1}.png")
        print(p, (x0, y0, x1, y1))
