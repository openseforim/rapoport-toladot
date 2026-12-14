"""Check the Talmud and Bible references of the built pages against the Sefaria texts on disk
(judaica/corpora/sefaria). Run after scripts/build_site.py.

  py -3.13 -I scripts/refcheck.py            -> data/work/refcheck.tsv, and a summary

For each row of each part: the references are the links of the English (a.ref with a Sefaria address) and the
references in [gray brackets]; the Hebrew of the row is the evidence.
  Bavli   The leaf side that is cited is compared with the Hebrew of the row by runs of three words.
          ok       a run of three words of the cited side stands in the row
          side     no run on the cited side, but a run on the other side of the same leaf
          moved    no run on the cited leaf, and two runs or more on another leaf of the tractate that the row does
                   not cite: the address is probably wrong (the tsv names that leaf and the shared words)
          none     no run anywhere near: a bare "see there", or a quotation in other words; not a finding
  Bible   ok: two words in a row of the verse stand in the Hebrew of the row; else weak (one word) or none.
A word match is weak evidence: read each 'side', 'moved' and 'none' on the page before a note is written."""
import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
COR = ROOT.parent / "corpora" / "sefaria"
BOOKS = {"Gen": "Genesis", "Exod": "Exodus", "Lev": "Leviticus", "Num": "Numbers", "Deut": "Deuteronomy",
         "Josh": "Joshua", "Judg": "Judges", "Ruth": "Ruth", "1 Sam": "I Samuel", "2 Sam": "II Samuel",
         "1 Kgs": "I Kings", "2 Kgs": "II Kings", "Isa": "Isaiah", "Jer": "Jeremiah", "Ezek": "Ezekiel",
         "Hos": "Hosea", "Joel": "Joel", "Amos": "Amos", "Obad": "Obadiah", "Jonah": "Jonah", "Mic": "Micah",
         "Nah": "Nahum", "Hab": "Habakkuk", "Zeph": "Zephaniah", "Hag": "Haggai", "Zech": "Zechariah",
         "Mal": "Malachi", "Ps": "Psalms", "Prov": "Proverbs", "Job": "Job", "Song": "Song of Songs",
         "Lam": "Lamentations", "Eccl": "Ecclesiastes", "Esth": "Esther", "Dan": "Daniel", "Ezra": "Ezra",
         "Neh": "Nehemiah", "1 Chr": "I Chronicles", "2 Chr": "II Chronicles"}
FULL = set(BOOKS.values())


def plain(s):
    s = re.sub(r"<[^>]+>|&nbsp;|\{[ספ]\}", " ", s)
    s = re.sub(r"[־׀׃]", " ", s)
    s = re.sub(r"[֑-ׇ]", "", s)
    return re.sub(r"[^א-ת ]", " ", s)


def words(s):
    return [w for w in plain(s).split() if len(w) > 1]


def grams(ws, n):
    return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)}


_cache = {}


def load(folder, name):
    key = (folder, name)
    if key not in _cache:
        f = COR / folder / f"{name}.json"
        _cache[key] = json.loads(f.read_text(encoding="utf-8"))["text"] if f.exists() else None
    return _cache[key]


def bavli_sides(tractate):
    """{'12a': set of 3-word runs} of a tractate."""
    key = ("sides", tractate)
    if key not in _cache:
        t = load("Bavli", tractate)
        out = {}
        if t:
            for i, side in enumerate(t):
                if side:
                    out[f"{i // 2 + 1}{'ab'[i % 2]}"] = grams(words(" ".join(side)), 3)
        _cache[key] = out
    return _cache[key]


def rows_of(page):
    for m in re.finditer(r'<div class="row[^"]*" id="(u\d+)" data-label="([^"]*)">(.*?)</div>\s*(?=<div class="row|<h2 class="fnhead"|</main>)',
                         page, flags=re.S):
        en = re.search(r'<p class="en">(.*?)</p>', m.group(3), flags=re.S)
        he = re.search(r'<p class="he"[^>]*>(.*?)</p>', m.group(3), flags=re.S)
        if en and he:
            yield m.group(1), m.group(2), en.group(1), he.group(1)


def main():
    out, tally = [], Counter()
    for f in sorted((ROOT / "docs").glob("part-*.html")):
        part = f.name[5:7]
        for rid, label, en, he in rows_of(f.read_text(encoding="utf-8")):
            hw = words(he)
            g3, g2, w1 = grams(hw, 3), grams(hw, 2), set(hw)
            bav, bib = [], []
            for href in re.findall(r'<a class="ref" href="https://www\.sefaria\.org/([^"]+)"', en):
                href = html.unescape(href)
                m = re.fullmatch(r"([A-Za-z_]+)\.(\d+)([ab])(?:-\d+[ab])?", href)
                if m:
                    bav.append((m.group(1).replace("_", " "), int(m.group(2)), m.group(3)))
                    continue
                m = re.fullmatch(r"([A-Za-z_]+)\.(\d+)\.(\d+)(?:-\d+)?", href)
                if m and m.group(1).replace("_", " ") in FULL:
                    bib.append((m.group(1).replace("_", " "), int(m.group(2)), int(m.group(3))))
            for br in re.findall(r'<span class="ref">\[([^\]]+)\]</span>', en):
                for m in re.finditer(r"((?:[12] )?[A-Z][a-z]+) (\d+):(\d+)", br):
                    if m.group(1) in BOOKS:
                        bib.append((BOOKS[m.group(1)], int(m.group(2)), int(m.group(3))))
            cited = {(t, n) for t, n, _ in bav}
            for t, n, s in bav:
                sides = bavli_sides(t)
                if not sides:
                    res, extra = "no text", ""
                else:
                    here = sides.get(f"{n}{s}", set()) & g3
                    other = sides.get(f"{n}{'b' if s == 'a' else 'a'}", set()) & g3
                    res, extra = "none", ""
                    if here:
                        res = "ok"
                    elif other:
                        res, extra = "side", f"{n}{'b' if s == 'a' else 'a'}: " + " | ".join(sorted(other)[:3])
                    else:
                        best = max(((len(v & g3), k) for k, v in sides.items()
                                    if (t, int(k[:-1])) not in cited), default=(0, ""))
                        if best[0] >= 2:
                            res, extra = "moved", f"{best[1]}: " + " | ".join(sorted(sides[best[1]] & g3)[:3])
                tally["bavli " + res] += 1
                if res != "ok":
                    out.append((part, rid, label, f"{t} {n}{s}", res, extra))
            for b, c, v in bib:
                t = load("Tanakh", b)
                try:
                    vw = words(t[c - 1][v - 1])
                except (TypeError, IndexError):
                    vw = None
                if vw is None:
                    res = "no such verse"
                elif grams(vw, 2) & g2:
                    res = "ok"
                elif len(set(w for w in vw if len(w) > 2) & w1) >= 1:
                    res = "weak"
                else:
                    res = "none"
                tally["bible " + res] += 1
                if res not in ("ok",):
                    out.append((part, rid, label, f"{b} {c}:{v}", res, " ".join(vw[:8]) if vw else ""))
    tsv = ROOT / "data" / "work" / "refcheck.tsv"
    tsv.write_text("part\trow\tlabel\treference\tresult\tevidence\n" + "\n".join("\t".join(r) for r in out) + "\n",
                   encoding="utf-8-sig")
    for k, v in sorted(tally.items()):
        print(f"{v:>4}  {k}")
    print(tsv)


if __name__ == "__main__":
    main()
