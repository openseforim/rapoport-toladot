"""Links from an entry of the *Arukh* that Rapoport names ("the entry אבק", "the entry חרש 3") to that entry in
Sefaria's text of the *Arukh* (Lublin 1883), so that the page can show the entry in a popup (/assets/os-verses.js)
(owner, 14-Dec-2026).

The index of headwords is data/arukh_index.json, made from the Sefaria file on disk:

  py -3.13 -I scripts/arukh.py            makes the index again (needs judaica/corpora/sefaria/Reference/Sefer HeArukh.json;
                                          get it with judaica/tools/fetch_sefaria_texts.py arukh)

A headword that stands more than once in the Arukh (אבא [tree], אבא [forest]) is numbered in the order of the
entries, as Rapoport and Landau number them (חרש 3 = the third entry חרש). A name with no number goes to the first.
The numbering of the Lublin print can differ from Rapoport's copies by one: the link is an aid, not a proof."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "data" / "arukh_index.json"
SRC = ROOT.parent / "corpora" / "sefaria" / "Reference" / "Sefer HeArukh.json"
LETTERS = dict(zip("אבגדהוזחטיכלמנסעפצקרשת",
                   ["Alef", "Bet", "Gimel", "Daled", "Heh", "Vav", "Zayin", "Chet", "Tet", "Yod", "Kaf", "Lamed", "Mem",
                    "Nun", "Samekh", "Ayin", "Peh", "Tzadi", "Kof", "Resh", "Shin", "Tav"]))
FINAL = str.maketrans("ךםןףץ", "כמנפצ")


def norm(w):
    return re.sub(r"[^א-ת ]", "", w).translate(FINAL).strip()


def make_index():
    text = json.loads(SRC.read_text(encoding="utf-8"))["text"]
    idx = {}
    for he, name in LETTERS.items():
        for i, entry in enumerate(text.get(f"Letter {name}", []), 1):
            m = re.match(r"\s*<b>(?:<big>)?(.*?)(?:</big>)?</b>", entry)
            if m and i > 1:
                idx.setdefault(norm(re.sub(r"<[^>]+>", "", m.group(1))), []).append([name, i])
    INDEX.write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{INDEX}: {len(idx)} headwords, {sum(len(v) for v in idx.values())} entries")


_idx = None
stats = {"linked": 0, "not found": 0}
missing = set()
# "entry W", "entry W K", "entries W and W"; W is one or two Hebrew words
PAT = re.compile(r"\b(entr(?:y|ies)) ((?:[א-ת][א-ת'׳״\"]*)(?: [א-ת][א-ת'׳״\"]*)?)(?: (\d{1,2})\b)?")


def link(html_text):
    """The Hebrew headword after 'entry' becomes a link to the entry on Sefaria, if the headword is in the index."""
    global _idx
    if _idx is None:
        _idx = json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else {}
    if not _idx:
        return html_text

    def rep(m):
        word, k = m.group(2), int(m.group(3) or 1)
        for cand in (word, word.split()[0]):
            hits = _idx.get(norm(cand))
            # a name of two words that is not a headword as a whole: its first word only if that word has one entry
            if hits and (cand == word or len(hits) == 1):
                name, i = hits[k - 1] if k <= len(hits) else hits[0]
                stats["linked"] += 1
                rest = word[len(cand):]
                return (f'{m.group(1)} <a class="ref arukh" href="https://www.sefaria.org/Sefer_HeArukh,_Letter_{name}.{i}" '
                        f'title="The entry in the Arukh (Sefaria, Lublin 1883)">{cand}</a>{rest}'
                        + (f" {m.group(3)}" if m.group(3) else ""))
        stats["not found"] += 1
        missing.add(word)
        return m.group(0)
    return PAT.sub(rep, html_text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    make_index()
