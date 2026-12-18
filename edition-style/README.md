# Practica Teutsch · A guide to the reading edition

Use the 1529 volume as a model for setting another *Practica*. The page should feel like a freshly printed book. The narrow measure, raised vowels, rubricated opening lines and cut supply the historical character. Regular spacing and a second, searchable setting in Antiqua make the text easier to read.

| Title page | Dedication in Schwabacher | Same page in Antiqua |
| --- | --- | --- |
| [![1529 title and woodcut](examples/title.jpg)](examples/title.jpg) | [![Dedication with reversed V](examples/dedication.jpg)](examples/dedication.jpg) | [![Dedication with the display layer hidden](examples/antiqua.jpg)](examples/antiqua.jpg) |

The examples are renderings of the 1529 reading edition. The title cut comes from the [Wisconsin Lutheran Seminary Library copy](https://archive.org/details/brelochs-practica-1529), BF1683 .B74 1529, VD16 ZV 32815. For the project text, see the [edited transcription](../texts/02a_edited_transcription.txt). The specimens reflect editorial decisions in the typeset volume. Resolve readings against each impression before reusing any text.

## Make a proof

1. Follow [TYPE.md](TYPE.md) to acquire and prepare the five type files in a local virtual environment. [prepare_fonts.py](prepare_fonts.py) checks the original font files and builds the raised vowels and ligatures.
2. From this folder, run the commands below. [specimen.py](specimen.py) sets one opening page and checks its extracted text. It includes a short 1529 sample.
3. Open the result in a PDF viewer with a Layers panel. Hide **Schwabacher · ausblenden für Antiqua**. The Roman text should occupy the same lines. Select and copy across the initial in both views.

```sh
.venv/bin/python -m pip install 'reportlab==4.4.10' 'pymupdf==1.26.6'
.venv/bin/python specimen.py --fonts type --output specimen.pdf
```

To try a new opening, supply a short UTF-8 excerpt. Place the centered heading first, breaking lines by hand. Leave a blank line between the heading and the first paragraph, then between paragraphs. Use a multi-letter initial word and enough prose for three lines beside the initial. Choose a fresh output filename.

```sh
.venv/bin/python specimen.py --fonts type --text opening.txt --folio 2 \
  --running 'ANTHONIVS BRELOCHS' --output opening-proof.pdf
```

The script demonstrates the dedication, justification and PDF layers on one leaf. For a complete book, compose the title and calendar separately and plan the page breaks across sections. [style.json](style.json) records the production measurements. It is a reference for implementation. The sample has its own constants.

## Establish the text

* Identify the exact copy, shelfmark, forecast year, imprint and dedication date separately. Check the [witness census](../dedicatory-prefaces/census/witnesses.csv). A dedication can precede the forecast year.
* Keep full-resolution images, original OCR output and a diplomatic transcription with page and line references. Compare the first reading with the edited transcription and record uncertain letters, damaged type, abbreviations and proposed emendations. Preserve both readings when the expected word differs from the visible type.
* Build a separate Unicode reading text. Retain early spelling, capitalization, the historical distribution of *u/v* and *i/j*, and virgules. Resolve end-of-line divisions individually. Set one space on each side of a virgule, with the mark attached to the preceding line. Record supplied letters and abbreviation expansions in the editorial record. Use plain *s* and precomposed umlauts for search.
* Keep handwritten marks, stamps and ownership inscriptions in the source images. Omit them from the reading edition. Keep gathering signatures in the source map. Supply new page numbers and PDF bookmarks for the reset text.
* Use the actual heading, initial, cut, table of dates and sequence of subjects from each witness. The 1529 pagination, names of sections and lunar phases are specific to that volume.

## Page and type

All measures are PDF points, 72 per inch. Coordinates here start at the upper left. Subtract a vertical coordinate from 652 for a PDF canvas with its origin at the lower left.

| Element | Setting |
| --- | --- |
| Leaf | 456 × 652 pt, approximately 161 × 230 mm. Center a 350 pt column between 53 pt margins. |
| Ground and ink | Flat warm ivory `#fffaf0`, brown-black type `#241c15`, rubric `#982f21`, title `#a42c1d`, fine rule `#936343`. Keep the open margins clean. |
| Running head | EB Garamond 560, 10.2 pt, capitals tracked 1.48 pt. Center at x 228, baseline y 39. Use the author on versos and a short subject or book title on rectos. Check transitional pages individually. |
| Page number | EB Garamond 560, 13.1 pt, rubric, baseline 39.25, centered at x 57 on even pages and 399 on odd. Place an eight-point red star of radius 5.4 at the opposite end. |
| Rules | Across x 51–405 at y 47 and 49. Use 0.57 pt ink over 0.22 pt copper. |
| Body | Haller Schwabacher Regular, 12.7 pt on 16.5735 pt. Start the cursor at y 61, then advance one leading to the first baseline. Aim for a 520 pt block. |
| Headings | Center by phrase. Use the bold face in red up to 20.6 pt on the first line and regular in ink up to 16.2 pt on the rest. Fit to 347 pt with 0.24 em spaces. Lead at 1.10 times each size. |
| Vertical space | Add 3 pt before a heading at the top or 19 pt when it follows text, then 12 pt after the last line. Allow 6 pt between planetary or territorial entries and 4 pt between calendar entries. |

Set each paragraph as a unit. Choose line breaks that minimize the variation in space width around 0.246 em. Aim to keep at least 0.185 em. To absorb the last small difference, the reference setting allowed 95.4–103% of the natural horizontal type width. Keep the final line at normal spacing. Avoid automatic hyphenation, an initial stranded before its partners, and a time or degree separated from its unit. Inspect rivers, short final lines, headings at the foot of a page and collisions of raised letters. Adjust leading evenly across a page. The 1529 volume used 0.98–1.092 times nominal leading, with individual adjustments at section breaks.

## Title and opening

Frame the title page with three rules. From outside inward, inset 17 pt at 1.05 pt in ink, 19.8 pt at 0.4 pt in ink and 23.3 pt at 0.65 pt in rubric. Break the innermost frame with four star roundels. Use a paper disc of radius 8.4, ink and red rings at 8.1 and 6.9, and a red star at 6.25.

| Centered line or image | Size and baseline from top in the reference |
| --- | --- |
| Main title | Bold 55 pt in title red at 78 |
| Second line | Regular 29.6 pt in ink at 109, flanked by small paired stars |
| Explanatory lines | Regular 14.15 pt at 138, 155.1 and 172.2 |
| Original woodcut | Center on x 228, approximately y 190–525. Keep the source proportions. |
| Attribution | Regular 19.7 pt at 551. Color the author’s name red. |
| Qualifications and place | Regular 13.6 pt at 573 and 589.3 |
| Year | EB Garamond 620 at 16 pt, tracked 1.15 pt in red at 618.5, flanked by short rules and stars |

Rebalance the vertical spaces for a longer title or a differently shaped illustration. Crop and straighten the original impression. Preserve broken lines and fine hatching. In the 1529 scan a tonal mapping brought the paper toward ivory and darkened the ink. On normalized RGB channels, the mapping was `t = clamp((0.76R + 0.24G - 0.335) × 3.25, 0, 1)`, with output `(0.91t + 0.09, 0.905t + 0.075, 0.89t + 0.051)`. Recheck highlights and shadows on every new scan.

At the dedication, reserve 3.99 em on the first three lines for a 45.273 pt rubric square and a 5.4 pt gutter. Add a fine inset ivory frame and four small stars. Reverse the initial in ivory at 84% of square width. In Antiqua, set the initial as part of the first word, with a rosette in the spare space. Indent later paragraphs 1.22 em. Separate the date with 7 pt of air and align the signature flush right.

## Marginal signs and endings

| Seven planets | Lunar calendar | Conclusion |
| --- | --- | --- |
| [![Mars paragraph on page 11](examples/planets.jpg)](examples/planets.jpg) | [![Phase marks and red opening phrases on page 21](examples/calendar.jpg)](examples/calendar.jpg) | [![Closing rule, centered final line and fleuron](examples/close.jpg)](examples/close.jpg) |

* Hang signs 12 pt to the left of the column, centered at x 41, about 0.245 em above the opening baseline. Use a red 14 pt pilcrow for ordinary marked paragraphs. Scale planetary signs ♄ ♃ ♂ ☉ ♀ ☿ ☽ to 12.75 pt of actual ink height.
* Use a radius of 4.25 pt and a 0.86 pt red stroke for moons. Fill the new moon, shade the left half for waxing and the right half for waning. For full moon, leave the disc open and add eight 0.55 pt rays from radius 5.45 to 6.7. These are editorial reading aids. Match them to the printed wording.
* Rubricate the short phase phrase, often two or three words. Verify each number, weekday and feast against the impression. Mark disagreements for review before changing any date.
* Center a star between short rules over the conclusion. Center its last line and finish with a small mirrored floral ornament when there is room. Keep ornaments outside the transcription.

## One text, two views

1. Calculate the display positions in Schwabacher, including long *ſ*, ligatures and raised vowels. [TYPE.md](TYPE.md) specifies the substitutions.
2. Paint the **only live text** first in EB Garamond 435 at 1.02 times the display size. Use 620 for emphatic words and 560 for running matter. Match each word to its display advance using PDF horizontal scaling (`Tz`). Emit a real space after each nonfinal word and use word spacing (`Tw`) for the remaining gap. Preserve the first letter of the opening word exactly once.
3. Put a paper-colored rectangle and the Schwabacher glyph outlines into one optional-content group, on by default. The rectangle covers only the underlying reading view. Draw shared rules, page numbers, marginal signs and the cut above it. Hiding the group reveals the Antiqua setting without moving the text.
4. Export PDF 1.7 with embedded Roman fonts, Unicode mappings, document language and metadata appropriate to the witness, plus bookmarks for major divisions. A viewer without layer controls should still search and copy the text.

## Before release

- [ ] Check all leaves against the source map, including words split across pages. Account for any excluded leaves.
- [ ] Compare extracted text with the approved reading text, removing only running furniture and layout whitespace. Test the beginning, middle and end in more than one PDF engine.
- [ ] Search for names, numerals, *ß*, raised vowels, phase phrases and words spanning ligatures. Copy the initial and its word together. Check for duplicates.
- [ ] Render both views of every page. Inspect the title cut, red marks, blackletter spacing, Roman alignment, heading breaks, page numbers and links at actual size.
- [ ] Preserve the diplomatic text, reading text, source map, editorial decisions and released PDF as distinct files. Record the source revision with the collation.
