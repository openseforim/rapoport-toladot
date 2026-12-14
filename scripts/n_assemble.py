"""Assemble the English of each part: its paragraphs of the text (data/en/main.en.txt, main.notes.json) and, when
all its notes are checked and translated, the note rows from the agents' unit files (data/work/uNN.json).

  py -3.13 -I scripts/n_assemble.py

The rows of the units, in unit order, are the paragraphs of the notes in the order of the print
(build_site.notes_all). The two lists must agree in the note numbers. Writes data/en/notes.count (how many
paragraphs of the notes are translated), data/en/part-NN.en.txt and part-NN.notes.json; ⚠ marks are numbered
again through each part.
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_site as B  # noqa: E402
import n_units  # noqa: E402

WORK, EN = ROOT / "data" / "work", ROOT / "data" / "en"


def unit_rows():
    out = []
    for k in sorted(n_units.units()):
        f = WORK / f"u{k:02d}.json"
        if not f.exists():
            break
        out += [(k, r) for r in json.loads(f.read_text(encoding="utf-8"))["rows"]]
    return out


def main():
    he, en = B.notes_all(), unit_rows()
    n = min(len(he), len(en))
    for i in range(n):
        if he[i][0] != en[i][1].get("note"):
            sys.exit(f"paragraph {i + 1} of the notes: Hebrew note {he[i][0]} (starts {he[i][1]}), English note "
                     f"{en[i][1].get('note')} (unit {en[i][0]}, {en[i][1]['page']}:{en[i][1]['line']})")
    (EN / "notes.count").write_text(str(n), encoding="utf-8")
    B._cache.clear()
    print(f"notes: {len(he)} Hebrew paragraphs on the checked pages, {len(en)} English rows in the units, {n} used")
    # English of a note paragraph, by its Hebrew text
    by_he = {he[i][2]: en[i][1] for i in range(n)}
    main_en = B.split_at(B.read_blocks(EN / "main.en.txt"), 1)
    main_warn = json.loads((EN / "main.notes.json").read_text(encoding="utf-8"))
    mu = B.main_units()
    if len(mu) != len(main_en):
        sys.exit(f"text: {len(mu)} Hebrew units, {len(main_en)} English blocks")
    # the word lists: the unit rows after the notes, in the order of the print
    lu, le = B.lists_units(), en[len(he):]
    if len(en) >= len(he) and len(lu) < len(le):
        sys.exit(f"lists: {len(lu)} Hebrew rows, {len(le)} English rows")
    for i, ((kind, h, page), (k, r)) in enumerate(zip(lu, le), 1):
        if page != r["page"] and not h.startswith("{page:"):
            sys.exit(f"lists, row {i}: Hebrew starts on {page}, English row of unit {k} on {r['page']}:{r['line']}")
        by_he[h] = r
    print(f"lists: {len(lu)} Hebrew rows on the checked pages, {len(le)} English rows")
    for num in sorted(B.PARTS):
        a = B.PARTS[num][2]
        units, shown = B.part_units(num)
        if B.is_list(num):
            if any(h not in by_he for _, h, _ in units):
                sys.exit(f"part {num}: a row of the list has no English yet")
            units = [("n", h, page) for _, h, page in units]   # the English comes from the unit files
        blocks, notes, w = [], {}, 0
        for j, (kind, h, _) in enumerate(units):
            if kind == "n":
                r = by_he[h]
                text, src = r["en"].strip(), r.get("notes", {})
            else:
                text, src = main_en[a - 1 + j], main_warn
            ren = {}
            for old in dict.fromkeys(re.findall(r"⚠(\d+)", text)):
                w += 1
                ren[old] = str(w)
                notes[str(w)] = src[old]
            text = re.sub(r"⚠(\d+)", lambda m: "⚠" + ren[m.group(1)], text)
            blocks.append(re.sub(r"\s*\n\s*", " ", text))
        (EN / f"part-{num:02d}.en.txt").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
        (EN / f"part-{num:02d}.notes.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"part {num}: {len(blocks)} rows ({sum(1 for u in units if u[0] != 'n')} of the text), "
              + (f"notes {shown[0]}–{shown[-1]}" if shown else "notes not ready") + f", {len(notes)} ⚠ notes")


if __name__ == "__main__":
    main()
