# Solomon Judah Rapoport, *Toladot*: the biography of Nathan of Rome

An [Open Seforim](https://openseforim.org/rapoport-toladot/) reader: the Hebrew text of Rapoport's biography of
Rabbi Nathan ben Jehiel of Rome, the author of the *Arukh*, from the Warsaw 1913 edition of the *Toladot*, with an
English translation beside it, paragraph by paragraph.

<!-- top block: made by openseforim-kit/scripts/readme_top_block.py; edit work.json, not these lines -->
**[Read it at openseforim.org/rapoport-toladot](https://openseforim.org/rapoport-toladot/)**

- **Status:** Complete · the biography of Rabbi Nathan with its notes, lists and additions (pp. 9–127), 13 parts
- **Cite:** Solomon Judah Rapoport, *Toladot*: Rabbi Nathan of Rome, Hebrew text with English translation, ed. Ezra Brand. Open Seforim, <https://openseforim.org/rapoport-toladot/>.
- **Found a mistake?** [Open an issue](https://github.com/openseforim/rapoport-toladot/issues) on this repository.
<!-- end of top block -->

## State (14-Dec-2026)

| Step | State |
|---|---|
| Scan | archive.org [toladotkerakh1el12rapo](https://archive.org/details/toladotkerakh1el12rapo) (North Carolina copy, 484 images). |
| Page map | pp. V–VIII and 9–127: `scripts/pages.py`. The scan has the two pages of each opening in the wrong order. |
| Raw text | archive.org's Tesseract text, one file per image: `data/he_raw_ia/nNNN.txt`. Many letter errors; not a checked text. |
| Checked Hebrew | pp. 9–127, the whole biography (`data/he/pNNN.txt`), read line by line against the scan. Misprints are kept as printed. |
| Translation | Complete for this biography: the text (pp. 9–18), Rapoport's 96 notes (pp. 18–79), his two lists of words and names that Landau gave wrongly (pp. 79–106), his additions and corrections (pp. 106–115) and his remarks on some Geonim (pp. 115–127). |
| Layout | Thirteen parts. Parts 10–13 are the sections after the notes, one row per heading or paragraph. In Parts 1–9 each part has its paragraphs of the biography and, under them, the notes that they call (the print has all the notes after the text). Paragraph 4 of the print is shown over Parts 3–5, cut at the ends of sentences (`SPLITS` in `scripts/config.py`). |
| Sentence view | All thirteen parts (`data/seg/`, `scripts/seg_align.py`, `scripts/seg_agent.py`). |
| Page images | `docs/scans/pNNN.jpg`: 900 px wide, greyscale, made by `scripts/make_scans.py` from the page images on disk. |
| Background | `BACKGROUND.md` (built as `docs/background.html`); the source survey with its open questions is `RESEARCH.md`. |
| Names | One spelling for each name: `scripts/names_apply.py` (the list of decisions), `scripts/names_report.py`. |
| References | `scripts/refcheck.py` compares the linked Talmud and Bible references with the Sefaria texts on disk (run of 14-Dec-2026: 42 of 125 Talmud references confirmed by a run of three words, 3 marked as wrong by a leaf or a side, the rest quote no words). A named entry of the *Arukh* links to that entry on Sefaria (`scripts/arukh.py`, `data/arukh_index.json`): 349 linked, 92 not found in the Lublin 1883 text. |
| Not in the reader | Rapoport's preface to the six biographies ("To the reader", pp. V–VIII) and the other five biographies of the *Toladot*. |

## Open points

- The marked places (⚠) on each page: doubtful readings, references that look wrong (kept as printed), unresolved
  abbreviations.
- Damaged letters were read by the sense; the agents' reports are in `data/work/uNN.json` (`report`).
- Bible references in gray brackets are the translator's; Rapoport gives few.
- The notes were translated by 12 agents in parallel (5 pages each): the spelling of some names can differ
  between notes and needs one pass.

## Method

The Hebrew is typed from the page images, with archive.org's text layer as a first reading only. The English is by
Claude (Anthropic), directed and reviewed by Ezra Brand. It is close and literal.

## Layout

- `data/he/` checked Hebrew, one file per printed page, one file line per printed line.
- `data/en/` the English of each part and its notes on doubtful places.
- `data/work/uNN.json` the agents' units of the notes (English rows); `scripts/n_assemble.py` makes the part files from them and from `data/en/main.en.txt`.
- `scripts/build_site.py` writes `docs/` (it needs the `openseforim-site` clone beside this one).
- `scripts/serve.py` local preview.

## Licence

Text and translation: CC BY-SA 4.0. The source text is in the public domain.

## For developers

The pages are built by GitHub Actions on every push and once a day (`.github/workflows/build.yml`, with the shared build kit [openseforim/kit](https://github.com/openseforim/kit)); `docs/*.html` and `docs/work.json` are not committed. To preview locally: `py -3.13 scripts/build_site.py` (needs the kit: `py -3.13 -m pip install -e ../openseforim-kit`).
