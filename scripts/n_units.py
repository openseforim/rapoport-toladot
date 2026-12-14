"""Units of the notes (printed pp. 19-127) for the agents: 5 pages each. Writes data/work/units.json and
data/work/uNN/input.txt (archive.org's raw text of the unit's pages and of the page after them).

  py -3.13 -I scripts/n_units.py            all units
  py -3.13 -I scripts/n_units.py check 3    checks data/work/u03.json against the Hebrew pages of unit 3
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import pages  # noqa: E402

RAW, WORK, HE = ROOT / "data" / "he_raw_ia", ROOT / "data" / "work", ROOT / "data" / "he"
FIRST, LAST, SIZE = 19, 127, 5
NOTE = re.compile(r"^(\d{1,3})\)\s")


def units():
    out, k, p = {}, 1, FIRST
    while p <= LAST:
        out[k] = list(range(p, min(p + SIZE, LAST + 1)))
        k += 1; p += SIZE
    return out


def block(p, label=""):
    f = RAW / f"n{pages.image_of(p):03d}.txt"
    text = f.read_text(encoding="utf-8") if f.exists() else "(no raw text for this page)"
    return [f"=== page p{p:03d} (image {ROOT / 'data' / 'pages' / f'p{p:03d}.png'}){label}", text.strip(), ""]


def paragraphs(p):
    """[(first line number in the file, note number or None, text)] of the paragraphs that begin on page p."""
    lines = (HE / f"p{p:03d}.txt").read_text(encoding="utf-8").splitlines()
    if p == 18:   # the notes begin under the heading
        h = next(i for i, l in enumerate(lines) if l.startswith("# "))
        lines = [""] * (h + 1) + lines[h + 1:]
    out, prev_blank = [], False
    for i, l in enumerate(lines, 1):
        s = l.strip()
        if s == "---":
            break
        if s and (prev_blank or (i == 1 and False)):
            m = NOTE.match(s)
            out.append((i, int(m.group(1)) if m else None, s))
        prev_blank = not s
    return out


def check(k):
    pp = units()[k]
    f = WORK / f"u{k:02d}.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    bad = []
    want = [(f"p{p:03d}", i, n) for p in ([18] if k == 1 else []) + pp for i, n, _ in paragraphs(p)]
    got = [(r["page"], r["line"], r.get("note")) for r in d["rows"]]
    if want != got:
        bad.append(f"rows differ from the paragraphs of the Hebrew files:\n  only in the Hebrew: {[w for w in want if w not in got]}"
                   f"\n  only in the JSON: {[g for g in got if g not in want]}")
    for r in d["rows"]:
        marks = set(re.findall(r"⚠(\d+)", r["en"]))
        if marks != set(r.get("notes", {})):
            bad.append(f"{r['page']}:{r['line']}: ⚠ marks {sorted(marks)} but notes {sorted(r.get('notes', {}))}")
        if not r["en"].strip():
            bad.append(f"{r['page']}:{r['line']}: no English")
        if r.get("note") and not re.match(rf"^{r['note']}\)\s", r["en"]):
            bad.append(f"{r['page']}:{r['line']}: the English of note {r['note']} must begin with '{r['note']}) '")
    nums = [n for _, _, n in want if n]
    gaps = [n for a, b in zip(nums, nums[1:]) for n in range(a + 1, b)]
    print(f"unit {k}: pages {pp[0]}-{pp[-1]}, {len(got)} rows, notes {nums[0] if nums else '-'}..{nums[-1] if nums else '-'}"
          + (f", note numbers missing: {gaps}" if gaps else ""))
    for b in bad:
        print("ERROR", b)
    print("OK" if not bad else f"{len(bad)} errors")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "check":
        return check(int(sys.argv[2]))
    u = units()
    for k, pp in u.items():
        d = WORK / f"u{k:02d}"
        d.mkdir(parents=True, exist_ok=True)
        out = []
        for p in pp:
            out += block(p)
        if pp[-1] < LAST:
            out += block(pp[-1] + 1, "   <- the next unit's page: only to finish your last paragraph")
        (d / "input.txt").write_text("\n".join(out), encoding="utf-8")
    (WORK / "units.json").write_text(json.dumps(u, indent=1), encoding="utf-8")
    print(f"{len(u)} units: " + ", ".join(f"u{k:02d} pp. {v[0]}-{v[-1]}" for k, v in u.items()))


if __name__ == "__main__":
    main()
