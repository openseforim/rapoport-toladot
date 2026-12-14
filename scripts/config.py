"""Settings of the reader of Rapoport's biography of Nathan of Rome, used by build_site.py."""
import pages

SHORT = "Rapoport, Toladot: Nathan of Rome"
TITLE_HE = "תולדות רבנו נתן איש רומי"
TITLE_HTML = "Solomon Judah Rapoport, <i>Toladot</i>: Rabbi Nathan of Rome"
SUBTITLE = "The biography of the author of the Arukh, with an English translation paragraph by paragraph"
EDITION = "Warsaw 1913"
SCAN_NAME = "the archive.org scan"
PAGES_DIR = "data/pages"   # page images on disk (not in the repository); docs/scans has the small copies
NOTES_HEAD = "Rapoport's notes"
REST = "Rapoport's notes to the biography (pp. 18–127)"

# Checked pages are data/he/pNNN.txt, NNN = the printed page. The scan has the two pages of each opening in the
# wrong order; scripts/pages.py gives the image of a printed page.


def scan_url(stem):
    return pages.viewer_url(int(stem[1:]))


def scan_img(stem):
    return pages.image_url(int(stem[1:]))


def _pages(a, b):
    return [f"p{i:03d}" for i in range(a, b + 1)]


# A page given as 'p018-1' is the page up to its first heading; 'p018+1' is the page from its first heading.
PARTS = {
    1: ("The life of Rabbi Nathan and the history of the Arukh",
        "Rabbi Nathan ben Jehiel of Rome, his family and his time; the plan, the sources and the languages of the "
        "Arukh; its printed editions, and a criticism of M. Landau's edition",
        _pages(9, 17) + ["p018-1"]),
}

ABOUT = """Solomon Judah Leib Rapoport (Shir, 1790–1867), of Lemberg, later rabbi of Tarnopol and of Prague, printed six
biographies of Geonim and early medieval rabbis in the Hebrew annual <i>Bikkure ha-Ittim</i> (Vienna, 1828–31). The
biography of Rabbi Nathan ben Jehiel of Rome, the author of the Talmudic lexicon <i>Arukh</i>, is the longest: a short
main text and many long notes. This reader gives the main text; the notes will follow."""

INDEX_BODY = """<h2>The Hebrew text</h2>
<ul>
<li><b>Base text:</b> <i>Toladot</i>, Warsaw: Ha-Tsefirah, 1913, part 1. Scan: the copy of the University of North
Carolina at archive.org, <a href="https://archive.org/details/toladotkerakh1el12rapo">toladotkerakh1el12rapo</a>
(public domain). In this scan the two pages of each opening are in the wrong order; the page links of the reader
open the correct image.</li>
<li><b>Text:</b> archive.org's OCR text, corrected against the scan line by line. Spelling and abbreviations are as
printed.</li>
</ul>

<h2>Method</h2>
<ul>
<li><b>Rows.</b> One row is one heading or one paragraph of the print.</li>
<li><b>Note numbers</b> in the text are Rapoport's own calls to his notes. The notes are not in the reader yet.</li>
<li><b>English.</b> Close to the Hebrew; biblical and rabbinic phrases are identified in gray brackets.</li>
<li><b>Uncertain renderings</b> have the mark ⚠ and a note at the end of the page.</li>
<li><b>Translator.</b> The translation is by Claude (Anthropic), directed and reviewed by Ezra Brand.</li>
</ul>

<h2>Translations that exist</h2>
<ul><li>None in English was found.</li></ul>"""

WORK = {"schema": 1, "slug": "rapoport-toladot", "order": 60, "kind": "translation",
        "title": "Solomon Judah Rapoport, *Toladot*: Rabbi Nathan of Rome", "short_title": "*Toladot*: Nathan of Rome",
        "title_he": TITLE_HE,
        "author": "Solomon Judah Leib Rapoport (1790–1867)",
        "status_label": "In progress · main text of the biography (pp. 9–18)",
        "start": "part-01.html", "start_label": "The life of Rabbi Nathan",
        "summary": "The biography of Nathan ben Jehiel of Rome, author of the Arukh: a founding study of Jewish historical scholarship, with an English translation paragraph by paragraph.",
        "base_edition": {"label": "Warsaw 1913; archive.org scan", "scan_url": "https://archive.org/details/toladotkerakh1el12rapo"},
        "method": "Paragraph-aligned Hebrew and English; Hebrew from OCR checked against the scan.",
        "cite": "Solomon Judah Rapoport, *Toladot*: Rabbi Nathan of Rome, Hebrew text with English translation, ed. Ezra Brand. Open Seforim",
        "url": "https://openseforim.org/rapoport-toladot/", "repo": "https://github.com/openseforim/rapoport-toladot",
        "licence": {"name": "CC BY-SA 4.0", "url": "https://creativecommons.org/licenses/by-sa/4.0/"}}
