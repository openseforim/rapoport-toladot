"""Build the reader: docs/part-NN.html per translated part, docs/index.html, docs/background.html (if any),
docs/work.json. The settings are in scripts/config.py; the page map of the scan is scripts/pages.py.

  py -3.13 -I scripts/build_site.py            the whole reader
  py -3.13 -I scripts/build_site.py --show 1   the Hebrew units of part 1, as the build sees them

Hebrew: checked pages data/he/pNNN.txt (NNN = the printed page), line for line as printed, with marks:
  '# text'   a heading, one unit each ('#+ text': the second printed line of the heading)
  blank line a paragraph break (paragraphs run on across pages)
  'N)'       Rapoport's call to his note N (his notes are numbered through the whole biography)
English: data/en/part-NN.en.txt, one block per Hebrew unit, blank lines between; a call is {N};
⚠n uncertain, explained in part-NN.notes.json.
Sentence pairs: data/seg/part-NN.seg.json (scripts/seg_align.py). Page images: docs/scans (scripts/make_scans.py).
(Model: frankel-darkhe/scripts/build_site.py.)"""
import html
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config as C  # noqa: E402
import cite  # noqa: E402  (citations -> Sefaria links, as in the Frankel reader)
DOCS = ROOT / "docs"
e = html.escape
TOK = re.compile(r"\{page:(p\d{3})\}")
PARTS = C.PARTS

sys.path.insert(0, str(ROOT.parent / "openseforim-site" / "tools"))
import oslib  # noqa: E402  (the shared build library: openseforim-site/tools/oslib.py)
HEAD = oslib.HEAD
read_blocks, split_spec, italics = oslib.read_blocks, oslib.split_spec, oslib.italics
seg_hash, seg_split = oslib.seg_hash, oslib.seg_split

# a call: a number and ')' right after a word or a mark; not a page reference "(ד' 21)", "צד 21)", "דף 21)"
CALL = re.compile(r"(?<=[א-ת׳״'\"“”„),?!.:;])(?<!ד')(?<!צד)(?<!דף)\s?(\d{1,3})\)")


def page_label(stem):
    return str(int(stem[1:]))


def call_html(n):
    return f'<sup class="fn" title="Rapoport\'s note {n} (not yet in this reader)">{n}</sup>'


def fmt_he(text):
    out = e(text, quote=False)

    def box(m):
        stem = m.group(1)
        return (f'<a class="scanlink" href="{C.scan_url(stem)}" data-scan-img="scans/{stem}.jpg" '
                f'data-scan-label="p. {page_label(stem)}" title="Page {page_label(stem)} ({C.SCAN_NAME})">p. {page_label(stem)}</a>')
    out = TOK.sub(box, out)
    return re.sub(r"⟦(\d+)⟧", lambda m: call_html(m.group(1)), out)


def parse_pages(stems):
    """Units (('h'|'p', text)) of a run of checked pages, and the list of the calls in them."""
    units, para, calls = [], [], []
    for spec in stems:
        stem, mode, kth = split_spec(spec)
        body = (ROOT / "data" / "he" / f"{stem}.txt").read_text(encoding="utf-8").splitlines()
        if mode:
            heads = [i for i, l in enumerate(body) if l.strip().startswith("# ")]
            cut = heads[kth - 1]
            body = body[:cut] if mode == "-" else [""] + body[cut:]
        first = True
        for l in body:
            s = l.strip()

            def num(m):
                calls.append(int(m.group(1)))
                return f"⟦{m.group(1)}⟧"
            s = CALL.sub(num, s)
            if first and s:
                s = f"{{page:{stem}}} " + s
                first = False
            if not s:
                if para:
                    units.append(("p", " ".join(para))); para = []
            elif s.startswith("#+") and units and units[-1][0] == "h" and not para:
                units[-1] = ("h", units[-1][1] + " " + s[2:].strip())
            elif s.lstrip("{}page:_0123456789 ").startswith("#"):
                if para:
                    units.append(("p", " ".join(para))); para = []
                tok = re.match(r"(\{page:[^}]+\}\s*)?#\s*(.*)", s)
                units.append(("h", (tok.group(1) or "") + tok.group(2)))
            else:
                para.append(s)
    if para:
        units.append(("p", " ".join(para)))
    return units, calls


def fmt_en(text, before=""):
    text = cite.link_outside_osv(italics(e(text, quote=False)), before)
    text = re.sub(r"\[([^\]]+)\]", r'<span class="ref">[\1]</span>', text)
    text = re.sub(r"\{(\d{1,3})\}", lambda m: call_html(m.group(1)), text)
    return re.sub(r"\s*⚠(\d+)", r' <a class="warn" href="#n\1" id="r\1" title="uncertain rendering">⚠\1</a>', text)


def part_page(num):
    title, subtitle, stems = PARTS[num]
    units, calls = parse_pages(stems)
    en = read_blocks(ROOT / "data" / "en" / f"part-{num:02d}.en.txt")
    warn = json.loads((ROOT / "data" / "en" / f"part-{num:02d}.notes.json").read_text(encoding="utf-8"))
    if len(units) != len(en):
        sys.exit(f"part {num}: Hebrew {len(units)} units, English {len(en)}")
    en_calls = [int(x) for x in re.findall(r"\{(\d{1,3})\}", "\n".join(en))]
    if sorted(calls) != sorted(en_calls):
        he_only = sorted(set(calls) - set(en_calls)); en_only = sorted(set(en_calls) - set(calls))
        sys.exit(f"part {num}: note calls differ: only in the Hebrew {he_only}, only in the English {en_only}; "
                 f"Hebrew {len(calls)}, English {len(en_calls)}")
    for (kind, h), x, i in zip(units, en, range(1, len(en) + 1)):
        hc, xc = re.findall(r"⟦(\d+)⟧", h), re.findall(r"\{(\d{1,3})\}", x)
        if sorted(hc) != sorted(xc):
            sys.exit(f"part {num}, row {i}: calls in the Hebrew {hc}, in the English {xc}")
    for stem in dict.fromkeys(split_spec(s)[0] for s in stems):
        if not (DOCS / "scans" / f"{stem}.jpg").exists():
            sys.exit(f"part {num}: no page image docs/scans/{stem}.jpg; run scripts/make_scans.py")
    rows, cur = [], None
    segs = oslib.seg_rows(ROOT, num)
    for i, ((kind, h), x) in enumerate(zip(units, en), 1):
        cls = "row head" if kind == "h" else "row"
        starts = [m.group(1) for m in TOK.finditer(h)]
        pg = ([cur] if cur and not h.startswith("{page:") else []) + starts
        cur = starts[-1] if starts else cur
        nums = [page_label(x) for x in pg]
        lab = f"row {i}, " + (f"p. {nums[0]}" if len(nums) == 1 else f"pp. {nums[0]}–{nums[-1]}")
        sg = segs.get(f"u{i}")
        if sg and (sg["he"] != seg_hash(h) or sg["en"] != seg_hash(x)):
            print(f"part {num}: row u{i} changed since it was aligned; shown as one paragraph (run scripts/seg_align.py)")
            sg = None
        if sg:
            hp, ep = seg_split(h, sg["he_cuts"]), seg_split(x, sg["en_cuts"])
            he_html = " ".join(f'<span class="s" data-s="{k}">{fmt_he(s)}</span>' for k, s in enumerate(hp, 1))
            en_html = " ".join(f'<span class="s" data-s="{k}">{fmt_en(s, " ".join(ep[:k - 1]))}</span>'
                               for k, s in enumerate(ep, 1))
            cls += " segd"
        else:
            he_html, en_html = fmt_he(h), fmt_en(x)
        rows.append(f'<div class="{cls}" id="u{i}" data-label="{lab}"><a class="ln" href="#u{i}">{i}</a>'
                    f'<p class="en">{en_html}</p><p class="he" lang="he" dir="rtl">{he_html}</p></div>')
    marks = set(re.findall(r"⚠(\d+)", " ".join(en)))
    if marks - set(warn):
        sys.exit(f"part {num}: notes missing for ⚠{sorted(marks - set(warn))}")
    warn_rows = "\n".join(f'<li id="n{k}"><a href="#r{k}">⚠{k}</a> <span lang="he" dir="rtl" class="he-inline">{e(v["he"])}</span>'
                          f' — {cite.link(italics(e(v["note"], quote=False)))}</li>' for k, v in warn.items())
    pages = ", ".join(page_label(s) for s in dict.fromkeys(split_spec(x)[0] for x in stems))
    page = HEAD.format(title=f"{e(title)} — {C.SHORT}") + f"""<header class="chapter">
<nav class="crumb" aria-label="Parts"><span><a href="index.html">All parts</a> · Part {num}</span></nav>
<p class="title-he" lang="he" dir="rtl">{C.TITLE_HE}</p>
<h1>{e(title)}</h1>
<p class="sub">{e(subtitle)}</p>
<details class="about"><summary>About this text</summary>
<p class="meta">Pp. {pages} ({C.EDITION}). One row is one heading or one paragraph of the print. The small numbers
are Rapoport's calls to his notes, which are not in this reader yet. Boxes marked "p. N" in the Hebrew show where a
printed page begins; they link to {C.SCAN_NAME}, and the <b>Scan</b> button at the top shows the page beside the
text. References in <span class="ref">[gray brackets]</span> are the translator's.
<a class="warn" href="#notes">⚠</a> marks an uncertain rendering. The Hebrew was checked against the scan line by
line; spelling and abbreviations are as printed.</p>
</details>
</header>
<main class="prose">
{chr(10).join(rows)}
</main>
<footer id="notes">
{('<h2>Uncertain renderings</h2>' + chr(10) + '<ul class="notes">' + chr(10) + warn_rows + chr(10) + '</ul>') if warn_rows else ''}
<nav class="crumb foot" aria-label="Parts"><span><a href="index.html">All parts</a></span></nav>
</footer>
</body>
</html>
"""
    (DOCS / f"part-{num:02d}.html").write_text(page, encoding="utf-8")
    print(f"wrote docs/part-{num:02d}.html: {len(units)} units, {len(calls)} note calls")
    return len(units)


def show(num):
    units, calls = parse_pages(PARTS[num][2])
    for i, (kind, h) in enumerate(units, 1):
        print(f"--- {i} [{kind}] {len(h)} chars\n{h}\n")
    print("calls:", calls)
    miss = [n for n in range(min(calls), max(calls) + 1) if n not in calls] if calls else []
    print("numbers with no call between the first and the last:", miss)


def main():
    if "--show" in sys.argv:
        return show(int(sys.argv[sys.argv.index("--show") + 1]))
    DOCS.mkdir(exist_ok=True)
    counts = {k: part_page(k) for k in sorted(PARTS)}
    oslib.index_page(ROOT, DOCS, C, oslib.toc_parts(PARTS, C.REST))
    oslib.background_page(ROOT, DOCS, C)
    oslib.work_json(DOCS, C.WORK)
    oslib.postbuild(C.WORK["slug"], DOCS)


if __name__ == "__main__":
    main()
