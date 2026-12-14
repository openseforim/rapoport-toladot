"""One spelling for each name in the English (14-Dec-2026): the text (data/en/main.en.txt, main.notes.json) and the
agents' units (data/work/uNN.json: "en" of each row and the text of its notes). Run scripts/n_assemble.py, the
sentence alignment (seg_agent.py refjobs / refapply, seg_align.py apply) and the build after it.

  py -3.13 -I scripts/names_apply.py            lists the counts and writes the files
  py -3.13 -I scripts/names_apply.py --dry      lists the counts only

The list is the record of the decisions; add a line and run again (a second run changes nothing)."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
# (pattern, replacement): the spelling on the right is the one of the reader
RULES = [
    (r"\bha-Kalir\b", "ha-Kallir"), (r"\bKalir\b", "Kallir"),
    (r"\bGanaḥ\b", "Janaḥ"),
    (r"\bJohanan\b", "Joḥanan"), (r"\bYoḥanan\b", "Joḥanan"),
    (r"\bMenahem\b", "Menaḥem"), (r"\bZeira\b", "Zera"), (r"\bAvtalion\b", "Avtalyon"),
    (r"\bAnshei Shem\b", "Anshe Shem"), (r"\bSha'arei Ẓedek\b", "Sha'are Ẓedek"),
    (r"\bSiftei Yeshenim\b", "Sifte Yeshenim"), (r"\bSifte Yeshanim\b", "Sifte Yeshenim"),
    (r"\bSiftei Yeshanim\b", "Sifte Yeshenim"),
    (r"\bHagahot\b", "Haggahot"), (r"\bMattenot Kehunah\b", "Mattenot Kehunnah"),
    (r"\bSeder Tanna'im va-Amora'im\b", "Seder Tannaim ve-Amoraim"),
    (r"\bSeder Tannaim va-Amoraim\b", "Seder Tannaim ve-Amoraim"),
    (r"\bTanna'im\b", "Tannaim"), (r"\bAmora'im\b", "Amoraim"),
    (r"\bBabli\b", "Bavli"),
    (r"\bRaavan\b", "Ravan"), (r"\*Raban\*", "*Ravan*"),
    (r"\bCórdoba\b", "Cordova"), (r"\bOrleans\b", "Orléans"), (r"\bSalonica\b", "Salonika"),
    (r"\bR\. Hai\b", "Rav Hai"),
    (r"\bReal-Lexicon\b", "Real-Lexikon"), (r"\bReallexikon\b", "Real-Lexikon"),
    (r"\bZuṭa\b", "Zuta"), (r"\bMeẓora\b", "Metzora"), (r"\bKeritut\b", "Keritot"),
    (r"\bḤaninah\b", "Ḥanina"), (r"\bha-Qiruv\b", "ha-Kiruv"), (r"\bNafusi\b", "Nefusi"),
]
hits = Counter()


def fix(s):
    for pat, rep in RULES:
        s, n = re.subn(pat, rep, s)
        if n:
            hits[f"{pat} -> {rep}"] += n
    return s


def main():
    dry = "--dry" in sys.argv
    en = ROOT / "data" / "en"
    f = en / "main.en.txt"
    new = fix(f.read_text(encoding="utf-8"))
    if not dry:
        f.write_text(new, encoding="utf-8", newline="\n")
    f = en / "main.notes.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    for v in d.values():
        v["note"] = fix(v["note"])
    if not dry:
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in sorted((ROOT / "data" / "work").glob("u[0-9][0-9].json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for r in d["rows"]:
            r["en"] = fix(r["en"])
            for v in r.get("notes", {}).values():
                v["note"] = fix(v["note"])
        if not dry:
            f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, n in sorted(hits.items()):
        print(f"{n:>4}  {k}")
    print(f"{sum(hits.values())} changes" + (" (dry run, nothing written)" if dry else ""))


if __name__ == "__main__":
    main()
