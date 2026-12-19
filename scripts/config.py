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
REST = ""

# Checked pages are data/he/pNNN.txt, NNN = the printed page. The scan has the two pages of each opening in the
# wrong order; scripts/pages.py gives the image of a printed page.


def scan_url(stem):
    return pages.viewer_url(int(stem[1:]))


def scan_img(stem):
    return pages.image_url(int(stem[1:]))


def _pages(a, b):
    return [f"p{i:03d}" for i in range(a, b + 1)]


# A page given as 'p018-1' is the page up to its first heading; 'p018+1' is the page from its first heading.
MAIN_STEMS = _pages(9, 17) + ["p018-1"]   # the text of the biography; the notes are pp. 18-127

# A long paragraph of the print that is shown over more than one part: paragraph number (of the print, from 1) ->
# the places where it is cut, each as (first Hebrew words, first English words) of the piece that follows. A cut is
# at the end of a sentence. The numbers in PARTS count the pieces.
SPLITS = {
    4: [("וגם כבר עברו היום", "Besides, more than seven hundred years"),
        ("ועוד מובאים הרבה פעמים", "The sages and the pious men of Mainz also")],
}

# The parts: number -> (title, subtitle, first paragraph, last paragraph) of the text, after the cuts of SPLITS.
# Rapoport's notes that these paragraphs call are shown under them on the same page (scripts/build_site.py;
# --plan lists the sizes).
PARTS = {
    1: ("Rabbi Nathan, his family and his book",
        "Rabbi Nathan ben Jehiel of Rome and the plan of the Arukh; Rapoport's notes 1–12", 1, 1),
    2: ("The need for the Arukh; its languages",
        "Why the book was written; Rabbi Nathan's knowledge of Arabic, Persian, Greek, Latin and Italian; "
        "notes 13–18", 2, 3),
    3: ("Lost midrashim and variant readings",
        "The mastery of the two Talmuds and the midrashim; the Pesikta; the readings of the Arukh; notes 19–22", 4, 4),
    4: ("The Geonim and the other authorities in the Arukh",
        "Responsa and commentaries of the Geonim and of the sages of Africa, Italy and Germany; notes 23–39", 5, 5),
    5: ("Rabbenu Ḥananel and the sources that the Arukh does not name",
        "The masters of Scripture, Ibn Janaḥ, Rabbenu Ḥananel; what the silence of the Arukh proves; "
        "notes 40–45", 6, 6),
    6: ("His teachers, his character and his learning",
        "Rabbenu Gershom, R. Moses ha-Darshan and R. Maẓliaḥ; his responsa, his piety, his view of aggadah and of "
        "secret lore; notes 46–55", 7, 7),
    7: ("His grammar and his journey to Babylonia",
        "The roots of one and two letters; ha-Kallir and the sages of Italy; the report of the Yuḥasin; "
        "notes 56–58", 8, 8),
    8: ("The printed editions of the Arukh",
        "The completion of the work; the seven printings from Pesaro to Prague; Mussafia, Buxtorf and "
        "M. Landau's Ma'arkhe Lashon; notes 59–75", 9, 9),
    9: ("The defects of Landau's edition",
        "Ten defects that a second edition must correct, and the title page that it should have; notes 76–96",
        10, 20),
    # After the notes (from p. 79): the two lists, the additions, the Geonim. The numbers count the rows (headings
    # and paragraphs) from the heading on p. 79 (build_site.py --plan-lists).
    10: ("Words of the Arukh that Landau did not copy or explain exactly",
         "Rapoport's first list, in the order of the alphabet: 68 words, each with Landau's rendering and the "
         "correction (pp. 79–95)", 1, 69, "list"),
    11: ("Names of persons and places that Landau did not copy or explain exactly",
         "Rapoport's second list: sages, lands and cities of the Arukh, from Abaye to Carmania (pp. 95–106)",
         70, 90, "list"),
    12: ("Additions and corrections to the biography",
         "Additions to single notes and to the list of words, first printed in Bikkure ha-Ittim 5591 [1830/1] "
         "(pp. 106–115)", 91, 111, "list"),
    13: ("On the Geonim: from the opening of Teshuvot Geonim Kadmonim",
         "Rav Sar Shalom, Rav Naḥshon, Rav Sherira, R. Kalonymus and R. Meshullam; first printed in Cassel's "
         "edition, Berlin 5608 [1848] (pp. 115–127)", 112, 129, "list"),
}

ABOUT = """Solomon Judah Leib Rapoport (Shir, 1790–1867), of Lemberg, later rabbi of Tarnopol and of Prague, printed six
biographies of Geonim and early medieval rabbis in the Hebrew annual <i>Bikkure ha-Ittim</i> (Vienna, 1828–31). The
biography of Rabbi Nathan ben Jehiel of Rome, the author of the Talmudic lexicon <i>Arukh</i>, is the longest: a short
main text and many long notes. This reader gives the main text with its 96 notes: each note stands under the text that
calls it. After the notes come Rapoport's two lists of words and names that Landau's edition gave wrongly, his
additions and corrections, and his remarks on some Geonim (pp. 79–127): Parts 10–13."""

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
<li><b>Rows.</b> One row is one heading or one paragraph of the print. The Display menu can show each row as sentence pairs.</li>
<li><b>Note numbers</b> in the text are Rapoport's own calls to his notes. His notes (pp. 18–79 of the print) stand under the text that calls them, on the same page; the print has them all after the text. One long paragraph of the print is shown over three pages (Parts 3–5); it is cut at the ends of sentences.</li>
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
        "status_label": "Complete · the biography of Rabbi Nathan with its notes, lists and additions (pp. 9–127), 13 parts",
        "start": "part-01.html", "start_label": "The life of Rabbi Nathan",
        "summary": "The biography of Nathan ben Jehiel of Rome, author of the Arukh: a founding study of Jewish historical scholarship, with an English translation paragraph by paragraph.",
        "base_edition": {"label": "Warsaw 1913; archive.org scan", "scan_url": "https://archive.org/details/toladotkerakh1el12rapo"},
        "method": "Paragraph-aligned Hebrew and English, with sentence pairs; the author's notes under the text; Hebrew from OCR checked against the scan.",
        "cite": "Solomon Judah Rapoport, *Toladot*: Rabbi Nathan of Rome, Hebrew text with English translation, ed. Ezra Brand. Open Seforim",
        "url": "https://openseforim.org/rapoport-toladot/", "repo": "https://github.com/openseforim/rapoport-toladot", "doi": "10.5281/zenodo.25419310",
        "licence": {"name": "CC BY-SA 4.0", "url": "https://creativecommons.org/licenses/by-sa/4.0/"}}
