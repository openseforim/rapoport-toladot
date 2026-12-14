"""Build the reader: docs/part-NN.html per part, docs/index.html, docs/background.html (if any), docs/work.json.
The settings are in scripts/config.py; the page map of the scan is scripts/pages.py.

  py -3.13 -I scripts/build_site.py            the whole reader
  py -3.13 -I scripts/build_site.py --show 1   the Hebrew units of part 1, as the build sees them
  py -3.13 -I scripts/build_site.py --plan     the paragraphs of the text with their calls, and the size of each note

Layout: a part is a run of paragraphs of the biography (config.PARTS: first and last paragraph), and below them
Rapoport's notes that those paragraphs call, as rows of their own (owner, 14-Dec-2026: the notes under the text,
not at the end). The notes of a part are shown when all of them are checked and translated.

Hebrew: checked pages data/he/pNNN.txt (NNN = the printed page), line for line as printed, with marks:
  '# text'   a heading, one unit each ('#+ text': the second printed line of the heading)
  blank line a paragraph break (paragraphs run on across pages)
  'N)'       in the text (pp. 9-18): Rapoport's call to his note N; in the notes (pp. 18-127), at the start of a
             paragraph: the beginning of note N
English: data/en/main.en.txt, one block per paragraph of the text (a call is {N}; ⚠n uncertain, explained in
main.notes.json); data/work/uNN.json, the agents' units of the notes. scripts/n_assemble.py makes from them
data/en/part-NN.en.txt and part-NN.notes.json (text rows, then note rows), which this script reads.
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
import arukh  # noqa: E402  ("the entry X" -> the entry of the Arukh on Sefaria)
DOCS = ROOT / "docs"
e = html.escape
TOK = re.compile(r"\{page:(p\d{3})\}")
PARTS = C.PARTS          # number -> (title, subtitle, first paragraph, last paragraph[, "list"])
NOTE_START = re.compile(r"^(?:\{page:p\d{3}\} )?(\d{1,3})\) ")
NOTES_FIRST, NOTES_LAST = 18, 127
LISTS_FIRST = 79          # the page on which the notes end and the word lists begin

sys.path.insert(0, str(ROOT.parent / "openseforim-site" / "tools"))
import oslib  # noqa: E402  (the shared build library: openseforim-site/tools/oslib.py)
HEAD = oslib.HEAD
read_blocks, split_spec, italics = oslib.read_blocks, oslib.split_spec, oslib.italics
seg_hash, seg_split = oslib.seg_hash, oslib.seg_split

# a call: a number and ')' right after a word or a mark; not a page reference "(ד' 21)", "צד 21)", "דף 21)"
CALL = re.compile(r"(?<=[א-ת׳״'\"“”„),?!.:;])(?<!ד')(?<!צד)(?<!דף)\s?(\d{1,3})\)")


def page_label(stem):
    return str(int(stem[1:]))


def scan_box(stem):
    return (f'<a class="scanlink" href="{C.scan_url(stem)}" data-scan-img="scans/{stem}.jpg" '
            f'data-scan-label="p. {page_label(stem)}" title="Page {page_label(stem)} ({C.SCAN_NAME})">p. {page_label(stem)}</a>')


def fmt_he(text, here=()):
    out = e(text, quote=False)
    out = TOK.sub(lambda m: scan_box(m.group(1)), out)
    return re.sub(r"⟦(\d+)⟧", lambda m: call_html(m.group(1), here, False), out)


def call_html(n, here, anchor):
    """A call to note n. `here`: the notes shown on this page. The English call carries the id that the note's
    back link goes to."""
    ident = f' id="fnref-{n}"' if anchor else ""
    if int(n) in here:
        return f'<sup class="fn"{ident}><a href="#fn-{n}" title="Rapoport\'s note {n}">{n}</a></sup>'
    return f'<sup class="fn"{ident} title="Rapoport\'s note {n} (not yet in this reader)">{n}</sup>'


def parse_pages(stems, find_calls=True):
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
        foot = ""
        if any(l.strip() == "---" for l in body):      # a footnote of the print at the foot of the page
            k = next(i for i, l in enumerate(body) if l.strip() == "---")
            foot = " ".join(x.strip() for x in body[k + 1:] if x.strip())
            body = body[:k]
        n_before = len(units)
        for l in body:
            s = l.strip()

            def num(m):
                calls.append(int(m.group(1)))
                return f"⟦{m.group(1)}⟧"
            s = CALL.sub(num, s) if find_calls else s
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
        if foot:
            # the footnote goes to the end of the unit of this page that has its mark (in this book: a heading)
            mark = foot.split(")")[0] + ")"
            hit = [i for i in range(n_before, len(units)) if mark in units[i][1]]
            if not hit:
                sys.exit(f"{stem}: footnote {mark} with no mark in a finished unit of the page")
            units[hit[0]] = (units[hit[0]][0], units[hit[0]][1] + " ‖ " + foot)
    if para:
        units.append(("p", " ".join(para)))
    return units, calls


def with_pages(units):
    """[(kind, text, page on which the unit begins)]"""
    out, cur = [], None
    for kind, h in units:
        starts = [m.group(1) for m in TOK.finditer(h)]
        out.append((kind, h, starts[0] if h.startswith("{page:") else cur))
        cur = starts[-1] if starts else cur
    return out


_cache = {}


def split_at(items, side):
    """Cut the paragraphs named in config.SPLITS (a long paragraph that is shown over more than one part) before
    each anchor. `items`: the texts of all paragraphs; `side`: 0 for the Hebrew anchors, 1 for the English."""
    out = []
    for i, t in enumerate(items, 1):
        for anchors in C.SPLITS.get(i, []):
            k = t.find(anchors[side])
            if k < 0 or t.count(anchors[side]) != 1:
                sys.exit(f"paragraph {i}: the anchor {anchors[side]!r} must be there once")
            out.append(t[:k].rstrip())
            t = t[k:]
        out.append(t)
    return out


def main_units():
    """The paragraphs of the biography (pp. 9-18), a long one cut as config.SPLITS says:
    [(kind, text, start page)]."""
    if "main" not in _cache:
        units = parse_pages(C.MAIN_STEMS)[0]
        kinds = []
        for i, (kind, _) in enumerate(units, 1):
            kinds += [kind] * (len(C.SPLITS.get(i, [])) + 1)
        _cache["main"] = with_pages(list(zip(kinds, split_at([h for _, h in units], 0))))
    return _cache["main"]


def notes_units():
    """The paragraphs of the notes (pp. 18-79) that are checked AND translated: [(note number or None, start page,
    text)].
    A note begins a paragraph with 'N) '. The run of pages stops at the first page with no file; the count of
    translated paragraphs is data/en/notes.count (written by scripts/n_assemble.py)."""
    if "notes" not in _cache:
        stems = [f"p{NOTES_FIRST:03d}+1"]
        for p in range(NOTES_FIRST + 1, NOTES_LAST + 1):
            if not (ROOT / "data" / "he" / f"p{p:03d}.txt").exists():
                break
            stems.append(f"p{p:03d}")
        out, heads = [], 0
        for kind, h, page in with_pages(parse_pages(stems, find_calls=False)[0]):
            if kind == "h":      # the first heading opens the notes; the next one (p. 79) opens the word lists
                heads += 1
                if heads == 2:
                    _cache["notes_ended"] = True
                    break
            if kind == "p":
                m = NOTE_START.match(h)
                out.append((int(m.group(1)) if m else None, page or f"p{NOTES_FIRST:03d}", h))
        _cache["notes_all"] = out
        f = ROOT / "data" / "en" / "notes.count"
        _cache["notes"] = out[:int(f.read_text()) if f.exists() else 0]
    return _cache["notes"]


def lists_units():
    """The word lists after the notes (from the heading on p. 79): [(kind, text, start page)], a heading or an
    entry paragraph each. The run of pages stops at the first page with no file."""
    if "lists" not in _cache:
        stems = []
        for p in range(LISTS_FIRST, NOTES_LAST + 1):
            if not (ROOT / "data" / "he" / f"p{p:03d}.txt").exists():
                break
            stems.append(f"p{p:03d}+1" if p == LISTS_FIRST else f"p{p:03d}")
        units = with_pages(parse_pages(stems, find_calls=False)[0]) if stems else []
        _cache["lists"] = [(k, h, page or f"p{LISTS_FIRST:03d}") for k, h, page in units]
    return _cache["lists"]


def is_list(num):
    return len(PARTS[num]) > 4 and PARTS[num][4] == "list"


def notes_all():
    notes_units()
    return _cache["notes_all"]


def complete_notes(units=None):
    """{note number: [(start page, text)]} of the notes whose end is known (a later note begins, or the last page
    of the notes is reached)."""
    units = notes_units() if units is None else units
    out, cur = {}, None
    for n, page, h in units:
        cur = n if n is not None else cur
        if cur is not None:
            out.setdefault(cur, []).append((page, h))
    done_to_end = _cache.get("notes_ended", False) and len(units) == len(notes_all())
    if out and not done_to_end:
        out.pop(max(out))
    return out


def part_units(num, notes=None):
    """The rows of a part: [(kind, text, start page)], kind 'h'/'p' for the text and 'n' for a paragraph of a
    note; and the list of the notes shown. The notes are shown only if all the notes called in the part are
    complete."""
    a, b = PARTS[num][2], PARTS[num][3]
    if is_list(num):
        return lists_units()[a - 1:b], []
    text = main_units()[a - 1:b]
    calls = [int(x) for _, h, _ in text for x in re.findall(r"⟦(\d+)⟧", h)]
    done = complete_notes() if notes is None else notes
    rows, shown = list(text), []
    if calls and all(n in done for n in calls):
        shown = sorted(set(calls))
        for n in shown:
            rows += [("n", h, page) for page, h in done[n]]
    return rows, shown


def fmt_en(text, before="", here=()):
    # the mark of a printed footnote, "*)", is not the star of italics
    text = re.sub(r"(?<![^\s(])\*\)", "\u2217)", e(text, quote=False))      # only a star that stands alone
    text = cite.link_outside_osv(italics(text), before).replace("\u2217)", "*)")
    text = arukh.link(text)
    text = re.sub(r"\[([^\]]+)\]", r'<span class="ref">[\1]</span>', text)
    text = re.sub(r"\{(\d{1,3})\}", lambda m: call_html(m.group(1), here, True), text)
    return re.sub(r"\s*⚠(\d+)", r' <a class="warn" href="#n\1" id="r\1" title="uncertain rendering">⚠\1</a>', text)


def part_page(num):
    title, subtitle = PARTS[num][0], PARTS[num][1]
    units, shown = part_units(num)
    here = set(shown)
    en = read_blocks(ROOT / "data" / "en" / f"part-{num:02d}.en.txt")
    warn = json.loads((ROOT / "data" / "en" / f"part-{num:02d}.notes.json").read_text(encoding="utf-8"))
    if len(units) != len(en):
        sys.exit(f"part {num}: Hebrew {len(units)} rows, English {len(en)} (run scripts/n_assemble.py)")
    for i, ((kind, h, _), x) in enumerate(zip(units, en), 1):
        if kind != "n":
            hc, xc = re.findall(r"⟦(\d+)⟧", h), re.findall(r"\{(\d{1,3})\}", x)
            if sorted(hc) != sorted(xc):
                sys.exit(f"part {num}, row {i}: calls in the Hebrew {hc}, in the English {xc}")
    stems = list(dict.fromkeys(s for _, h, page in units for s in [page] + [m.group(1) for m in TOK.finditer(h)]))
    for stem in stems:
        if not (DOCS / "scans" / f"{stem}.jpg").exists():
            sys.exit(f"part {num}: no page image docs/scans/{stem}.jpg; run scripts/make_scans.py {stem}")
    rows, in_notes = [], False
    segs = oslib.seg_rows(ROOT, num)
    for i, ((kind, h, page), x) in enumerate(zip(units, en), 1):
        cls = "row head" if kind == "h" else "row fnrow" if kind == "n" else "row"
        starts = [m.group(1) for m in TOK.finditer(h)]
        nums = [page_label(s) for s in ([] if h.startswith("{page:") else [page]) + starts]
        pp = f"p. {nums[0]}" if len(nums) == 1 else f"pp. {nums[0]}–{nums[-1]}"
        lab, anchor, ln = f"row {i}, {pp}", "", str(i)
        nm = NOTE_START.match(h) if kind == "n" else None
        if kind == "n" and not in_notes:
            in_notes = True
            rows.append(f'<h2 class="fnhead" id="rapoport-notes">{C.NOTES_HEAD}</h2>')
        if nm:
            n = nm.group(1)
            lab = f"note {n}, {pp}"
            anchor = (f' <a class="fnback" href="#fnref-{n}" title="Back to the place of note {n} in the text">'
                      f'↩ back to the text</a>')
            ln = f'{n}<span aria-hidden="true"> ↩</span>'
        elif kind == "n":
            lab = f"note, row {i}, {pp}"
            ln = "·"
        sg = segs.get(f"u{i}")
        if sg and (sg["he"] != seg_hash(h) or sg["en"] != seg_hash(x)):
            print(f"part {num}: row u{i} changed since it was aligned; shown as one paragraph (run scripts/seg_align.py)")
            sg = None
        # What stands before the Hebrew and after the English of a row goes INSIDE its first and last sentence:
        # the Sentences view keeps only the sentence spans, and the phone layout hides the row number, so the
        # target of a note call and the link back must not depend on either (owner, 14-Dec-2026).
        pre = up = ""
        if nm:
            up = (f'<a class="fnback" href="#fnref-{nm.group(1)}" title="Back to the place of note {nm.group(1)} '
                  f'in the text" aria-label="Back to the text">↩</a> ')
            pre += f'<span class="fntarget" id="fn-{nm.group(1)}" style="scroll-margin-top:6rem"></span>' + up
        if i == 1 and not h.startswith("{page:"):      # the page on which the part begins
            pre += scan_box(page) + " "
        if sg:
            hp, ep = seg_split(h, sg["he_cuts"]), seg_split(x, sg["en_cuts"])
            he_html = " ".join(f'<span class="s" data-s="{k}">{pre if k == 1 else ""}{fmt_he(s, here)}</span>'
                               for k, s in enumerate(hp, 1))
            en_html = " ".join(f'<span class="s" data-s="{k}">{up if k == 1 else ""}{fmt_en(s, " ".join(ep[:k - 1]), here)}'
                               f'{anchor if k == len(ep) else ""}</span>' for k, s in enumerate(ep, 1))
            cls += " segd"
        else:
            he_html, en_html = pre + fmt_he(h, here), up + fmt_en(x, "", here) + anchor
        href = f"#fnref-{nm.group(1)}" if nm else f"#u{i}"
        rows.append(f'<div class="{cls}" id="u{i}" data-label="{lab}"><a class="ln" href="{href}">{ln}</a>'
                    f'<p class="en">{en_html}</p><p class="he" lang="he" dir="rtl">{he_html}</p></div>')
    marks = set(re.findall(r"⚠(\d+)", " ".join(en)))
    if marks - set(warn):
        sys.exit(f"part {num}: notes missing for ⚠{sorted(marks - set(warn))}")
    warn_rows = "\n".join(f'<li id="n{k}"><a href="#r{k}">⚠{k}</a> <span lang="he" dir="rtl" class="he-inline">{e(v["he"])}</span>'
                          f' — {cite.link(italics(e(v["note"], quote=False)))}</li>' for k, v in warn.items())
    text_pages = [page_label(s) for s in dict.fromkeys(
        s for k, h, page in units if k != "n" for s in [page] + [m.group(1) for m in TOK.finditer(h)])]
    pages = text_pages[0] if len(text_pages) == 1 else f"{text_pages[0]}–{text_pages[-1]}"
    note_pages = [page_label(s) for s in dict.fromkeys(
        s for k, h, page in units if k == "n" for s in [page] + [m.group(1) for m in TOK.finditer(h)])]
    calls = sorted({int(c) for k, h, _ in units if k != "n" for c in re.findall(r"⟦(\d+)⟧", h)})
    if shown:
        about_notes = (f"The small numbers are Rapoport's calls to his notes; notes {shown[0]}–{shown[-1]} "
                       f"(pp. {note_pages[0]}–{note_pages[-1]} of the print) follow the text on this page, one row "
                       f"for each paragraph, and ↩ goes back to the call.")
    elif calls:
        about_notes = ("The small numbers are Rapoport's calls to his notes. The notes of this part are not in "
                       "the reader yet.")
    else:
        about_notes = ""
    entry_note = " (in a list: one entry, which begins with its headword)" if is_list(num) else ""
    page = HEAD.format(title=f"{e(title)} — {C.SHORT}") + f"""<header class="chapter">
<nav class="crumb" aria-label="Parts"><span><a href="index.html">All parts</a> · Part {num}</span></nav>
<p class="title-he" lang="he" dir="rtl">{C.TITLE_HE}</p>
<h1>{e(title)}</h1>
<p class="sub">{e(subtitle)}</p>
<details class="about"><summary>About this text</summary>
<p class="meta">Text: pp. {pages} ({C.EDITION}). One row is one heading or one paragraph of the print{entry_note}.
{about_notes} Boxes marked "p. N" in the Hebrew show where a printed page begins; they link to {C.SCAN_NAME}, and
the <b>Scan</b> button at the top shows the page beside the text. References in
<span class="ref">[gray brackets]</span> are the translator's. <a class="warn" href="#notes">⚠</a> marks an
uncertain rendering. The Hebrew was checked against the scan line by line; spelling and abbreviations are as
printed.</p>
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
    print(f"wrote docs/part-{num:02d}.html: {len(units)} rows, calls {calls[0] if calls else '-'}–{calls[-1] if calls else '-'}, "
          + (f"notes {shown[0]}–{shown[-1]} shown" if shown else "no notes"))
    return len(units)


def show(num):
    units, shown = part_units(num)
    for i, (kind, h, page) in enumerate(units, 1):
        print(f"--- {i} [{kind}] starts {page}, {len(h)} chars\n{h}\n")
    print("notes shown:", shown)


def plan_lists():
    for i, (kind, h, page) in enumerate(lists_units(), 1):
        print(f"{i:>3} [{kind}] {page} {len(h):>5}  {TOK.sub('', h)[:46]}")


def plan():
    """The paragraphs of the text with their calls, and the size of each note (to choose the parts)."""
    sizes = {n: sum(len(h) for _, h in rows) for n, rows in complete_notes(notes_all()).items()}
    tr = set(complete_notes())
    print("paragraph: characters of the text | calls | characters of their notes (checked Hebrew), ? = not checked yet")
    for i, (kind, h, page) in enumerate(main_units(), 1):
        calls = [int(x) for x in re.findall(r"⟦(\d+)⟧", h)]
        known = sum(sizes.get(n, 0) for n in calls)
        miss = [n for n in calls if n not in sizes]
        print(f"{i:>2} [{kind}] {page} {len(h):>5} | {calls[0] if calls else '-'}–{calls[-1] if calls else '-'} "
              f"| {known:>6}{' ?' + str(len(miss)) if miss else ''}")
    print("notes checked:", ", ".join(f"{n}:{s}" for n, s in sizes.items()))
    print("notes translated:", f"{min(tr)}–{max(tr)}" if tr else "none")


def main():
    if "--show" in sys.argv:
        return show(int(sys.argv[sys.argv.index("--show") + 1]))
    if "--plan" in sys.argv:
        return plan()
    if "--plan-lists" in sys.argv:
        return plan_lists()
    DOCS.mkdir(exist_ok=True)
    for k in sorted(PARTS):
        part_page(k)
    oslib.index_page(ROOT, DOCS, C, oslib.toc_parts(PARTS, C.REST))
    oslib.background_page(ROOT, DOCS, C)
    oslib.work_json(DOCS, C.WORK)
    oslib.postbuild(C.WORK["slug"], DOCS)
    print(f"Arukh entries: {arukh.stats['linked']} linked, {arukh.stats['not found']} not in the index "
          f"({len(arukh.missing)} different words)")


if __name__ == "__main__":
    main()
