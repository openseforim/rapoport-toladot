"""Split the archive.org OCR text (Tesseract) of toladotkerakh1el12rapo into one file per scan image:
data/he_raw_ia/nNNN.txt, where NNN is the image number of the archive.org viewer (page/nNNN).
Input: a JSON file {image number: text}, saved from the item's _hocr_searchtext.txt.gz and _hocr_pageindex.json.gz."""
import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
src = Path(sys.argv[1]).read_text(encoding="utf-8")
d = json.loads(src[src.find("{"):src.rfind("}") + 1])
out = Path(__file__).resolve().parents[1] / "data" / "he_raw_ia"
out.mkdir(parents=True, exist_ok=True)
for k, t in d.items():
    n = int(k)
    (out / f"n{n:03d}.txt").write_text(t, encoding="utf-8")
    head = t[:70].replace("\n", " ")
    m = re.findall(r"\b(\d{1,3})\b", head)
    guess = n - 6 if n % 2 else n - 8
    print(n, guess, m[:3], len(t), flush=True)
