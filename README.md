# Solomon Judah Rapoport, *Toladot*: the biography of Nathan of Rome

An [Open Seforim](https://openseforim.org/rapoport-toladot/) reader: the Hebrew text of Rapoport's biography of
Rabbi Nathan ben Jehiel of Rome, the author of the *Arukh*, from the Warsaw 1913 edition of the *Toladot*, with an
English translation beside it, paragraph by paragraph.

## State (13-Dec-2026)

| Step | State |
|---|---|
| Scan | archive.org [toladotkerakh1el12rapo](https://archive.org/details/toladotkerakh1el12rapo) (North Carolina copy, 484 images). |
| Page map | pp. V–VIII and 9–127: `scripts/pages.py`. The scan has the two pages of each opening in the wrong order. |
| Raw text | archive.org's Tesseract text, one file per image: `data/he_raw_ia/nNNN.txt` (images 3–139). Many letter errors; not a checked text. |
| Checked Hebrew | pp. 9–18 (`data/he/pNNN.txt`), read line by line against the scan. Misprints are kept as printed. |
| Translation | Part 1: the main text of the biography (pp. 9–18), 18 paragraphs, with Rapoport's note calls 1–96. |
| Sentence view | Part 1: 117 sentence pairs (`data/seg/`, `scripts/seg_align.py`, `scripts/seg_agent.py`). |
| Page images | `docs/scans/pNNN.jpg`: 900 px wide, greyscale, made by `scripts/make_scans.py` from the page images on disk. |
| Next | Rapoport's notes, pp. 18–127: most of the work. |

## Open points of Part 1

- The marked places (⚠) on the page: the family abbreviation עכ"ו, ידיעות / יריעות on p. 14, and others.
- Some damaged letters were read by the sense (p. 10 יוכל, p. 13 בכל מדע, p. 17 ראוי, p. 18 ששם).
- Bible references in gray brackets are the translator's; Rapoport gives none.

## Method

The Hebrew is typed from the page images, with archive.org's text layer as a first reading only. The English is by
Claude (Anthropic), directed and reviewed by Ezra Brand. It is close and literal.

## Layout

- `data/he/` checked Hebrew, one file per printed page, one file line per printed line.
- `data/en/` the English of each part and its notes on doubtful places.
- `scripts/build_site.py` writes `docs/` (it needs the `openseforim-site` clone beside this one).
- `scripts/serve.py` local preview.

## Licence

Text and translation: CC BY-SA 4.0. The source text is in the public domain.
