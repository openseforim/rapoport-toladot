"""Names in the English of all parts, to find one name with two spellings.

  py -3.13 -I scripts/names_report.py            > data/work/names.txt

Lists (1) names after R. / Rav / Rabbenu / Rabban / Mar, (2) titles in *italics*, (3) other capitalised words,
each with its count and the parts where it stands; then pairs of entries that are alike (same letters when the
diacritics, the apostrophes and doubled letters are taken away, or one edit apart)."""
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
texts = {int(f.name[5:7]): f.read_text(encoding="utf-8") for f in sorted((ROOT / "data" / "en").glob("part-*.en.txt"))}
W = r"[A-ZḤẒṬṢŠ][\w'’\-ḥẓṭṣšāēīōū]+"
count, where = Counter(), defaultdict(set)


def add(kind, name, part):
    key = (kind, name)
    count[key] += 1
    where[key].add(part)


for part, t in texts.items():
    t2 = re.sub(r"\[[^\]]*\]", " ", t)
    for m in re.finditer(rf"\b(R\.|Rav|Rabbenu|Rabban|Mar|Rabbi)\s+({W}(?:\s+(?:ben|bar|ibn|ha-\w+|of|b\.)\s+{W}|\s+{W}){{0,3}})", t2):
        add("person", m.group(1) + " " + m.group(2), part)
    for m in re.finditer(r"\*([^*\n]{2,60})\*", t2):
        add("title", m.group(1), part)
    for m in re.finditer(rf"(?<![.!?:;]\s)(?<!^)\b({W})\b", t2):
        add("word", m.group(1), part)


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z ]", "", s)
    return re.sub(r"(.)\1", r"\1", s)


def close(a, b):
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1 or min(len(a), len(b)) < 5:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


for kind in ("person", "title", "word"):
    items = sorted(((n, c) for (k, n), c in count.items() if k == kind), key=lambda x: x[0].lower())
    print(f"\n===== {kind}: {len(items)}")
    if kind != "word":
        for n, c in items:
            print(f"{c:>4}  {n}   [{','.join(map(str, sorted(where[(kind, n)])))}]")
    print(f"\n----- {kind}: alike")
    ns = [(n, norm(n)) for n, _ in items]
    seen = set()
    for i, (a, na) in enumerate(ns):
        for b, nb in ns[i + 1:]:
            if a != b and close(na, nb) and (a, b) not in seen:
                seen.add((a, b))
                print(f"  {a} ({count[(kind, a)]})  ~  {b} ({count[(kind, b)]})")
