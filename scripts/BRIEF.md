# Brief: proofread and translate one unit of Rapoport's notes to the biography of Nathan of Rome

You work on the Open Seforim reader of Solomon Judah Rapoport, *Toladot*: the biography of Rabbi Nathan ben Jehiel of
Rome, the author of the *Arukh* (Hebrew, written 1829; edition Warsaw 1913). The repository is
`C:\Users\ezrab\Ezra Brandt\Claude\judaica\rapoport-toladot` (below: REPO). Part 1, the main text (pp. 9–18), is done.
Pages 18–127 are Rapoport's 96 numbered notes to it: long learned notes on the sources, the readings and the words of
the *Arukh*. Your unit is five printed pages of the notes. Other agents work on other units at the same time, so
write only the files named here.

Use `py -3.13 -I` for Python (never `python`), and put `sys.stdout.reconfigure(encoding="utf-8")` at the top of every
script. Write scripts to a file in your unit folder `REPO\data\work\uNN\` and run the file (do not pass Windows paths
in an inline heredoc). Do not run git, do not run `scripts\build_site.py`, and do not use the network.

## Inputs

- `REPO\data\work\uNN\input.txt`: archive.org's OCR text (Tesseract) of your five pages and of the page after them,
  one block per page, each starting `=== page pNNN (image ...)`. It is a weak aid: several wrong letters in each line
  (ב/כ, ד/ר, ס/פ/ם, ג/נ, ו/ז/ן, ח/ה/ת), lost words, and no line breaks. The image decides, always.
- The page images `REPO\data\pages\pNNN.png` (greyscale, about 2580×3830; NNN is the printed page number).
- Reading strips: run `py -3.13 -I scripts\crops.py 24 25 26 27 28` (your page numbers) from REPO. It writes five
  strips for each page, `REPO\data\work\crops\pNNN_1.png` … `_5.png`, with a small overlap, about 7 printed lines
  each. Read all five strips of a page with the Read tool (at most 5 images in one batch). When a word is in doubt,
  crop it larger yourself with PIL into your unit folder (use `for` loops over fixed ranges only, never `while`).
- Models: `REPO\data\he\p018.txt` (the page where the notes begin; see how a note starts) and the first three
  paragraphs of `REPO\data\en\part-01.en.txt` (the English style). Read both before you start. To see where a note
  is called from, search its number in `REPO\data\en\part-01.en.txt` (the call is `{N}`): the sentence there tells
  you what the note is about.

## 1. Proofread the Hebrew: one file per page, `REPO\data\he\pNNN.txt`

Read every line on the image and write it. Format:

- One line of the file for one printed line, in the order of the page. Do not join or split lines. A word that the
  print divides at the end of a line with a hyphen stays divided as printed.
- Leave out the running head (`שי"ר. תולדות רבנו נתן בעל הערוך.` / `ביבליותיקה „תבונה".`), the page number and a
  signature mark at the foot of a page.
- A blank line where the print begins a new paragraph (its first line is indented). A blank line at the top of the
  file if the page begins with a new paragraph; none if it begins in the middle of one.
- A note begins a new paragraph with its small raised number and a bracket: write `N) ` at the start of the line
  (`3) ר' בנימין כתב במסעיו`). Read each number on the image. The numbers rise by one from note to note: if one seems
  missing, look again, and report it if it is really not printed.
- A heading printed on its own centred line: `# ` and the heading, with a blank line before and after it.
- A footnote at the foot of a page under a rule: a line `---`, then the footnote lines as printed (`*) ...`).
- Other marks in the text (an asterisk `*)`, a letter in brackets `א)`, numbers in brackets) as printed.
- Spelling, abbreviations and punctuation as printed; do not expand abbreviations, do not correct the author. Write
  the comma, full stop, colon and semicolon with no space before them and one space after them (the print puts a
  space before). Quotation marks as printed: the low opening mark `„` and the closing `"`. A long dash is `—`.
  Words printed with spaced letters (emphasis; very common here for the word under discussion: `ג ר א מ א ט י ק ו`)
  are written as normal words (`גראמאטיקו`). Vowel points that are printed stay.
- Words in Latin, Greek or Arabic letters: as printed. If you cannot read one for sure, write your best reading and
  add it to your report.
- A misprint of the edition stays as printed; report it. Never complete or correct a word from memory of the source
  that Rapoport quotes. If the image does not decide between two letters, choose by the sense and report the word.

Write files only for your own five pages (not for the next unit's page).

## 2. Translate

You write English **rows**: one row for every paragraph that **begins** on your pages, in order (a note always begins
a paragraph; a long note can have more paragraphs). Skip the lines at the top of your first page that finish a
paragraph from the page before: the unit before yours translates them. Finish the paragraph that is still open at the
end of your last page: read on into the next page (its image `pNNN.png`; make strips for it too) as far as the
paragraph goes, and further pages if needed.

- English close to the Hebrew, literal and plain, in Rapoport's voice (first person where he uses it). No hedging
  words, no summaries, nothing left out, no smoothing of his long sentences beyond what English needs. You may cut a
  very long Hebrew sentence into two or three English sentences.
- The row of a note begins with its number: `3) R. Benjamin wrote in his *Travels* ...`.
- **Words under discussion** (an entry of the *Arukh*, a Talmudic, Greek, Arabic or Persian word that he explains):
  keep the word in its own letters as printed and, where it helps, add the sense after it: `in the entry גה`,
  `the word פרוקופי ("promotion")`. Do not transliterate such words. Greek, Latin and Arabic words in their own
  letters stay as printed.
- **Quotations** (from the *Arukh*, the Talmud, Geonim, other authors): translate in full, in quotation marks, as he
  gives them; `וז"ל` → "in these words:", `עכ"ל` → "thus far his words". An Aramaic quotation is translated too.
- **References:** keep his references as he gives them, in English form, with tractate names as Sefaria spells them:
  `פסחים קט"ו.` or `(ד' קט"ו ע"א)` → `Pesachim 115a`; `ע"ב` or `:` → b; a leaf with no side stays bare
  (`חגיגה ג'` → `Chagigah 3`); `ירושלמי פאה פ"א` → `Yerushalmi Pe'ah 1`; `ב"ר פ' י"א` → `Bereshit Rabbah 11`;
  `ב"ק` Bava Kamma, `ב"מ` Bava Metzia, `ב"ב` Bava Batra, `מ"ק` Mo'ed Katan, `ע"ז` Avodah Zarah, `ר"ה` Rosh Hashanah.
  Do not correct his references; if one looks wrong, keep it and add a ⚠ note. You need not look references up; if
  you do, the Sefaria texts are on disk in `C:\Users\ezrab\Ezra Brandt\Claude\judaica\corpora\sefaria\` (strip
  vowels and HTML before you search).
- **Bible verses quoted without a reference:** add the reference in square brackets after the quotation:
  `"a sealed book" [Isa 29:11]`. Square brackets are only for the translator's additions.
- **Book titles in italics** with asterisks: the *Arukh*, *Musaf he-Arukh*, *Ma'arkhe Lashon*, *Shalshelet
  ha-Kabbalah* (ש"ק), *Sefer Yuḥasin*, *Seder ha-Dorot*, *Kore ha-Dorot*, *Shem ha-Gedolim*, *Ẓemaḥ David*,
  *She'iltot*, *Halakhot Gedolot* (ה"ג), *Sefer ha-Ittur*, *Or Zarua*, *Mordekhai*, *Sefer ha-Agudah*, *Erekh Millim*
  (Rapoport's own planned book). Names of Talmud tractates and of biblical books are not in italics.
- **Names:** Rabbi Nathan (`רבנו נתן`; `רבנו` alone → "our master"); R. Jehiel, R. Daniel, R. Abraham (his father and
  brothers); Rabbenu Ḥananel (ר"ח); Rabbenu Gershom, the Light of the Exile; R. Makhir; R. Moses ha-Darshan; R.
  Maẓliaḥ; Rav Hai Gaon, Rav Sherira Gaon, Rav Saadia Gaon, Rav Aḥai, Rav Yehudai, Rav Amram, Rav Ẓemaḥ ben Paltoi,
  Rav Naḥshon, Rav Kohen Ẓedek, Rav Sar Shalom; Rabbenu Nissim; Rashi; Rabbenu Tam; the Tosafot; R. Isaac Alfasi
  (the Rif); Maimonides (רמב"ם); Naḥmanides (רמב"ן); the Rosh; R. Abraham ibn Ezra; R. Jonah ibn Janaḥ; R. Benjamin
  of Tudela; R. Benjamin Mussafia (the author of the *Musaf*); Buxtorf; R. M. Landau (רמ"ל); Azulai (חיד"א);
  R. Samuel Archivolti; the Geonim. Use "R." for ר' before a name, "Rav" for Babylonian Geonim and Amoraim, "Rabbenu"
  where he writes רבנו with a name other than Nathan. One name, one spelling everywhere. `ז"ל` after a name → "of
  blessed memory". Expand abbreviations in the English (וכו' → etc., עיי' → see, צ"ל → read, ר"ל → that is, ע"ש →
  see there, א"כ → if so, עכ"פ → in any case, ג"כ → also).
- **Peoples and eras:** a medieval name gets its plain modern name. "The language of Ishmael" → "Arabic";
  Ishmaelites → "Arabs" (people, speech) or "Muslims" (religion, rule); medieval Edom → "the Christians"; the era
  of contracts (לשטרות) → "the Seleucid era"; לשון הקודש → "Hebrew". Biblical Ishmael and Edom, a person named
  Ishmael, and a passage where Rapoport asks what such a name means, stay as they are. Cordoba (not Cordova).
- **End of a quotation** (עכ"ל, ע"כ, עד כאן): when the quotation is in quotation marks, the marks are enough;
  leave it out (`"…the shofar." And`, not `"…the shofar," thus far his words. And`). When an attribution is
  needed: `"…" (the words of the *Arukh*)`. Only where there are no quotation marks: עכ"ל → "thus far his words",
  ע"כ → "thus far [his words]" (issue 5).
- **Chronographers:** כותבי הדורות, סופרי הדורות, כותבי הזמנים, מוני הדורות, חושבי העתים are an idiom for the
  authors of the chronicles (*Yuḥasin*, *Shalshelet ha-Kabbalah*, *Seder ha-Dorot* …) → "the chronographers"; חוקר
  הדורות → "the historian" (issue 3).
- **Years:** his dates by the creation era stay as printed with the common-era year in square brackets:
  `שנת ד"א תתס"ו` → `the year 4866 [1105/6]` (CE = year − 3761 / − 3760, written as a double year). A date of the
  "small count" (`שנת תקפ"ט`) → `5589 [1828/9]`. Every date in a Jewish era gets the bracket, a repeated one too
  (it may be left out only when the same year with its bracket stands earlier in the same sentence):
  - Seleucid era (לשטרות, "the Greek kingdom"): AM = SE + 3449, so CE = SE − 312 / − 311:
    `1139 of the Seleucid era [827/8]`. Where Rapoport gives the AM equivalent at once, the bracket goes on that.
  - Before the common era: AM 3450 → `[312/311 BCE]` (AM y begins in the autumn of 3762 − y BCE).
  - Centuries of a millennium: `the ninth century of the fifth millennium [4800–4899 AM, c. 1040–1140 CE]`.
  - After the Destruction (לחרבן): AM = year + 3828.
- Mark an uncertain rendering, an unreadable word, or a reference that looks wrong, with ⚠1, ⚠2 … (numbered from 1 in
  **each row**) and give a note for each: `{"he": "<the Hebrew words>", "note": "<why; your best reading>"}`. Keep
  notes short and factual; no notes on things you are sure of.

## 3. Output

Write `REPO\data\work\uNN.json` (UTF-8, `ensure_ascii=False`, indent 1):

```json
{"unit": 2, "pages": ["p024", "p025", "p026", "p027", "p028"],
 "rows": [
  {"page": "p024", "line": 7, "note": 9,
   "en": "9) In the entry ... ⚠1 ...",
   "notes": {"1": {"he": "...", "note": "..."}}},
  {"page": "p025", "line": 12, "note": null, "en": "But in truth ...", "notes": {}}
 ],
 "report": "three or four sentences: pages done, kinds of OCR errors fixed, misprints kept, words not read for sure"}
```

`page` and `line` say where the row begins: the page file and the number of the line in it (counted from 1, blank
lines too). `note` is the number of the note if the row is the first paragraph of a note, else `null`.

Then run `py -3.13 -I scripts\n_units.py check NN` from REPO and fix what it reports until it prints `OK`. Also check
yourself that no printed line is lost or doubled in your page files (count the lines of each page on the image:
a full page has about 35).

Reply with the report, the number of rows, and the first and last note number of your unit. Nothing else.
