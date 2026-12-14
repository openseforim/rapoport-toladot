# Addition to BRIEF.md for the units of the word lists (printed pp. 79–127)

Read `scripts\BRIEF.md` first; all of it applies, with these differences.

The 96 numbered notes end on p. 79. After them come lists of words of the *Arukh*. The first list begins on p. 79
under the heading `רשימת מלים מספר הערוך שלא דקדק החכם רמ"ל בהעתקתם או בפירושם.` (words that R. M. Landau did not copy
or explain exactly). Other lists with their own headings can follow (Rapoport promises a list of the Arabic and the
Persian words of the *Arukh*). Models: `data\he\p079.txt` and `data\he\p080.txt`, and the rows of `data\work\u13.json`.

- **A heading** (large or centred type, on its own line or lines): in the page file write its first printed line as
  `# ...` and each further printed line of it as `#+ ...`, with a blank line before and after. It is ONE row of your
  JSON (`"line"`: the line number of the `# ` line, `"note": null`), translated as a heading. Say in your report on
  which page each heading stands.
- **Each entry** of a list is a paragraph of the print (indented) and begins with its headword in spaced letters
  (`א ב ק`), often followed by a Latin, German, Arabic or Persian word in brackets. Write the headword as a normal
  word (`אבק`). Each entry is one row, `"note": null`. In the English keep the headword in Hebrew letters at the
  start, then the rest: `אבק (abacus, *Zeichentafel*). No doubt R. Benjamin meant this ...`.
- German words in Hebrew letters (`צייכענטאפעל`): give them in German spelling in the English, in italics. Words in
  Latin letters stay as printed. Words in Arabic letters stay as printed; if you cannot read one for sure, write
  your best reading and report it.
- `ר"ב` in the lists is R. Benjamin (Mussafia, the author of the *Musaf*); `רמ"ל` is R. M. Landau; `מ"ל` is
  *Ma'arkhe Lashon*; `רבנו` is "our master" (Rabbi Nathan); `ב"ח` after a reference to Buxtorf is not expanded
  unless you are sure.
- If a section of another kind begins on your pages (not a list: for example an afterword), treat its paragraphs as
  rows in the same way and describe it in your report.

In your report, also give: the number of entries, the first and the last headword of your pages, and every heading
with its page.
