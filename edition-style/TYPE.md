# Type for the Practica editions

The 1529 edition pairs two Schwabacher designs with an aligned Roman transcription. **Haller Schwabacher** is the local family name for the adaptations used here. The historical look comes from modern revivals, with a small raised *e* in place of umlaut dots.

| Use | Design and source | Local file |
| --- | --- | --- |
| Main text, secondary headings | Offenbacher Schwabacher CAT, Kurt Wanschura, digitized by Peter Wiegel | `HallerSchwabacher-Regular.ttf` |
| Title, first lines of headings, large initial | Ehmcke Schwabacher, F. H. Ehmcke, digitized by Peter Wiegel | `HallerSchwabacher-Bold.ttf` |
| Searchable Roman text, accents and heads | EB Garamond, Georg Duffner and Octavio Pardo, upright weights 435, 560 and 620 | `EB435.ttf`, `EB560.ttf`, `EB620.ttf` |
| Seven planetary signs | DejaVu Sans 2.37, regular | Existing `DejaVuSans.ttf` |

## Rebuild the faces

Run [prepare_fonts.py](prepare_fonts.py) locally from this directory. The following example uses Python 3.12 and FontTools 4.61.1, as in the 1529 build. Work in a fresh folder for the generated fonts.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install 'fonttools==4.61.1'
mkdir -p sources
curl -fL 'https://www.1001fonts.com/download/offenbacherschwabachercat.zip' -o sources/offenbacherschwabachercat.zip
curl -fL 'https://www.1001fonts.com/download/ehmcke-schwabacher.zip' -o sources/ehmcke-schwabacher.zip
curl -fL 'https://raw.githubusercontent.com/google/fonts/f8c1d3d6cc75e30d77130bdcbfbff27e3b6233fe/ofl/ebgaramond/EBGaramond%5Bwght%5D.ttf' -o 'sources/EBGaramond[wght].ttf'
.venv/bin/python prepare_fonts.py sources type
```

Manual downloads work as well. Keep the ZIP names above or put the extracted TTFs directly in `sources/`. The first archive spells its filename **OfenbacherSchwabCAT.ttf** with a single *f*. The script also accepts the working name `EBGaramond-V.ttf`. It reads known archive members in memory, checks the three source TTFs against their SHA-256 values and writes five files. No font download or system installation occurs inside the script.

For a new edition, add `--text path/to/reading-text.txt` to the build command to check the actual UTF-8 transcription before composition. Add `--symbols path/to/DejaVuSans.ttf` to check the planetary signs in a local [DejaVu Sans](https://dejavu-fonts.github.io/) file. The 1529 reference used ♄ ♃ ♂ ☉ ♀ ☿ ☽ in the chapter on the seven planets. Place signs beside the corresponding paragraphs in the new witness. Draw the calendar's moon phases separately.

## Set and check the type

1. Keep the reading text in Unicode. The 1529 search layer renders long *ſ* as *s* and raised-*e* vowels as ä, ö and ü. Preserve original spellings in both views. Retain a separate diplomatic source for abbreviations and special signs.
2. Assign *ſ* and round *s* in the display text before measuring. Check word endings, compound boundaries and names against the print. The fonts supply both forms. Their selection is an editorial step.
3. For matching line widths, substitute the sequences in `DISPLAY_1529` longest first, using the code points in `LIGATURES` only for the Schwabacher outlines. The fonts also offer a broader OpenType `liga` feature. Enabling that feature alone can change line breaks. Keep private-use glyphs out of search and copy.
4. Use the prepared precomposed vowels for predictable placement. The additional combining *e* (U+0364) is positioned for a preceding *u*. In the 1529 title the bar over the final *e* of *jarē* was drawn separately, with *ē* retained in the Roman layer. Inspect any different abbreviation in a new witness individually.
5. Set a proof containing *Veſten*, *Chriſti*, *Fürſichtigen*, *Erlöſers*, *ſch*, *ck*, *ß* and the numerals. Check the raised letters at the chosen leading and copy a line from the finished PDF. A successful character check alone cannot verify mark placement or text extraction.

The script removes the old hinting and shaping tables from the two display faces, adds the raised vowels and missing nonbreaking space where needed, and builds ligature substitutions. It freezes the EB Garamond weight axis for each Roman face. The five rebuilt files were checked against the 1529 build for identical outlines, advance widths, character maps and substitution tables. The font headers and descriptive metadata may differ.

## Sources and rights

Source TTF checksums are recorded in `SOURCES` in [prepare_fonts.py](prepare_fonts.py). The reference DejaVu Sans file had SHA-256 `57f73e11f51999432bf7ab22ce55b6f945d5eca1bf824404cfa9ec2e3718c84e`. The optional symbol check tests coverage across local builds.

Keep binaries and local environments outside the published style documentation. Peter Wiegel's font metadata lists the GPL with font exception and the [SIL Open Font License](https://openfontlicense.org/). The Schwabacher adaptations use the OFL option and a new family name. [EB Garamond's license](https://github.com/google/fonts/blob/f8c1d3d6cc75e30d77130bdcbfbff27e3b6233fe/ofl/ebgaramond/OFL.txt) is OFL 1.1. Preserve applicable copyright and license notices with any redistributed fonts, and observe any reserved font names. DejaVu Sans carries its own Bitstream Vera and Arev terms in its [license](https://github.com/dejavu-fonts/dejavu-fonts/blob/master/LICENSE).
