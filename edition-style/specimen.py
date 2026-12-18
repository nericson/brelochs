"""Set one Practica opening page. Run prepare_fonts.py first.

Optional --text expects a UTF-8 heading with manual line breaks, a blank line,
then one or more paragraphs separated by blank lines. Supply a page excerpt.
"""

import argparse
import io
import math
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import pymupdf
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RomanFont
from reportlab.pdfgen.canvas import Canvas

from prepare_fonts import DISPLAY_1529, LIGATURES, check

W, H, MEASURE = 456, 652, 350
LEFT, CENTRE = (W - MEASURE) / 2, W / 2
BODY, LEADING, DROP, SPACE = 12.7, 12.7 * 1.305, 12.7 * 3.99, 0.246
PAPER, INK, RED, COPPER = map(HexColor, ("#fffaf0", "#241c15", "#982f21", "#936343"))
SUBS = sorted(((v, chr(k)) for k, v in LIGATURES.items() if v in DISPLAY_1529),
              key=lambda pair: -len(pair[0]))

# Excerpt from the 1529 dedication. Replace this excerpt when proofing another witness.
SAMPLE = """Den Vesten / Erbaren / Fürsichtigen /
Ersamen vnd weysen / Stetmeyster vnd Rathe /
der Stat Schwebischen Hall / meinen günstigen
gebietenden lieben herrn.

VEst / Erbar / Fürsichtig vnd weyß E. F. W. seyen mein gantz willig / geflissen dienst / zuuor
/ günstigen gebietenden lieben herrn / Es haben biß anher die teutschen Practick der
Astronomey / bey meniglichs hohes vnd niders stands / vast ein böß geschrey gehabt / vnnd
seyen für lügen büchlein in manigfeltig weg gehalten worden.

Nun ist nit weniger / wann die kunst der Astronomey / auch derselben Practick / sich so ferr
strecken wölten / das sie dem Almechtigen herrn vnd Gott / in seinen gewalt / weyßheyt vnd
fürsichtigkeyt ein eintrag thetten / vnd gottes almechtigkeyt in jre Regel / satzung / vnd
statuten einspanten vnd nöttigten / so were freylich bey einem yeglichen Erbaren / frummen
Christen kein wunder / das ein solch böß geschrey / vber die Practick außgangen were.

Aber welcher mer lust hat der warheyt nach zugedencken / dann ein kunst von jm vnerfaren vnd
vnbekant / schwerlichen zuuerachten / der würdt one zweyffel wol erachten mögen / das kein
Erbar gemüt vnd hertz / so freuenliche sich / wider vnsern Almechtigen schöpffer auffwerffe /
vnd beger mit seiner Astronomey / oder sunst mit anderer kunst vnd weyßheyt / gottes ewige
fürsichtigkeyt zu vbergweltigen / Dann vnns / nach der lere des heyligen Apostels Pauli / wol
wissent ist / das gottes almechtiger gewalt nit vmb zucirckeln ist / das seine gericht
vnbegreyfflich / seine weg vnerförschlich / niemandts sein Ratgeb gewesen / sunder von jm /
durch jn / vnd zu jm / alle ding seyen."""


def display(word):
    """Approximate the distribution of long s. Proof compound boundaries by eye."""
    word = re.sub(r"s(?=[a-zöüä])", "ſ", word)
    word = re.sub(r"auſ(?=[gblzdwp])", "aus", word).replace("Kriegſl", "Kriegsl")
    for sequence, slot in SUBS:
        word = word.replace(sequence, slot)
    return word


class Outline(BasePen):
    """Convert TrueType curves to an unencoded PDF path, once per glyph."""
    def __init__(self, glyphs, path):
        super().__init__(glyphs)
        self.path = path

    def _moveTo(self, point):
        self.path.moveTo(*point)

    def _lineTo(self, point):
        self.path.lineTo(*point)

    def _curveToOne(self, a, b, c):
        self.path.curveTo(*a, *b, *c)

    def _closePath(self):
        self.path.close()


class Face:
    def __init__(self, folder, style, text):
        font = TTFont(folder / f"HallerSchwabacher-{style}.ttf")
        check(font, text + "ſ", style)
        self.glyphs = font.getGlyphSet()
        self.mapping = font.getBestCmap()
        self.em = font["head"].unitsPerEm
        self.prefix = style[0]
        self.forms = set()

    @lru_cache(None)
    def width(self, word):
        return sum(self.glyphs[self.mapping[ord(c)]].width for c in display(word)) / self.em

    def paint(self, canvas, word, x, y, size, scale=1):
        canvas.saveState()
        canvas.translate(x, y)
        canvas.scale(scale * size / self.em, size / self.em)
        for c in display(word):
            glyph = self.glyphs[self.mapping[ord(c)]]
            key = self.prefix + str(ord(c))
            if key not in self.forms:
                canvas.beginForm(key, -2 * self.em, -2 * self.em, 3 * self.em, 3 * self.em)
                path = canvas.beginPath()
                glyph.draw(Outline(self.glyphs, path))
                canvas.drawPath(path, fill=1, stroke=0)
                canvas.endForm()
                self.forms.add(key)
            canvas.doForm(key)
            canvas.translate(glyph.width, 0)
        canvas.restoreState()


def wrap(text, face, opening):
    """Minimize spacing variation across the paragraph, avoiding an initial slash."""
    words = text.split()
    lengths = [face.width(w) for w in words]
    n = len(words)

    @lru_cache(None)
    def best(i, row):
        if i == n:
            return 0, None
        offset = DROP if opening and row < 3 else (1.22 * BODY if not opening and row == 0 else 0)
        target = (MEASURE - offset) / BODY
        total, answer = 0, (math.inf, None)
        for j in range(i, n):
            total += lengths[j]
            gaps = j - i
            if total + gaps * 0.188 > target * 1.045:
                break
            if j + 1 < n and (not gaps or words[j + 1] == "/"):
                continue
            delta = target - total - gaps * SPACE
            gap, scale = SPACE, 1
            if j + 1 == n and delta >= 0:
                ratio = 1 - delta / target
                cost = 0 if not i else 225 * max(0, .33 - ratio)**2 + max(0, .68 - ratio)**2
            else:
                if not gaps:
                    continue
                adjustment = delta * 2.1 / (gaps + 2.1) / total
                scale += max(-.046, min(.03, adjustment, (target - gaps * .185) / total - 1))
                gap = (target - total * scale) / gaps
                cost = (abs(delta) / (gaps + 1.55) / (.082 if delta < 0 else .108))**2.35 + .01
                if words[j] in ("E.", "F.", "d.", "J."):
                    cost += 7
                cost -= .03 if words[j] == "/" else .02 if words[j].endswith(".") else 0
            cost += best(j + 1, min(row + 1, 3))[0]
            if cost < answer[0]:
                answer = cost, (j + 1, LEFT + offset, gap * BODY, scale)
        return answer

    i = row = 0
    while i < n:
        step = best(i, min(row, 3))[1]
        if step is None:
            raise ValueError("A word or phrase cannot fit the measure. Edit the excerpt.")
        j, x, gap, scale = step
        yield words[i:j], x, gap, scale
        i, row = j, row + 1


def star(canvas, x, y, radius, color, points=8):
    path = canvas.beginPath()
    for i in range(2 * points):
        angle = math.pi * i / points
        r = radius * (.237 if i % 2 else .84 if i % 4 and points == 8 else 1)
        draw = path.lineTo if i else path.moveTo
        draw(x + r * math.cos(angle), y + r * math.sin(angle))
    path.close()
    canvas.setFillColor(color)
    canvas.drawPath(path, stroke=0, fill=1)


def furniture(canvas, folio, running):
    y, outside = H - 39, W - LEFT - 4 if folio % 2 else LEFT + 4
    for label, x, baseline, size, track, color in (
        (running, CENTRE, y, 10.2, 1.48, INK), (str(folio), outside, y - .25, 13.1, .32, RED)
    ):
        width = pdfmetrics.stringWidth(label, "EB560", size) + track * (len(label) - 1)
        if width > MEASURE - 48:
            raise ValueError("Shorten the running head.")
        t = canvas.beginText(x - width / 2, baseline)
        t.setFont("EB560", size)
        t.setCharSpace(track)
        t.setFillColor(color)
        t.textOut(label)
        t.setCharSpace(0)
        canvas.drawText(t)
    star(canvas, W - outside, y + 3.3, 5.4, RED)
    for down, weight, color in ((8, .57, INK), (10, .22, COPPER)):
        canvas.setStrokeColor(color)
        canvas.setLineWidth(weight)
        canvas.line(LEFT - 2, y - down, W - LEFT + 2, y - down)


def initial(canvas, face, letter, y):
    side = DROP - 5.4
    for inset, color in ((0, RED), (1.15, PAPER), (1.68, RED)):
        canvas.setFillColor(color)
        canvas.rect(LEFT + inset, y + inset, side - 2 * inset, side - 2 * inset, stroke=0, fill=1)
    for a in (.15, .85):
        for b in (.15, .85):
            star(canvas, LEFT + a * side, y + b * side, 1.77, PAPER, 4)
    size = side * min(.84, .80 / face.width(letter))
    face.paint(canvas, letter, LEFT + (side - face.width(letter) * size) / 2, y + side * .209, size)


def render(folder, text, running, folio):
    text = unicodedata.normalize("NFC", text.strip())
    blocks = re.split(r"\n\s*\n", text)
    if len(blocks) < 2 or len(blocks[1].split()[0]) < 2 or not blocks[1][0].isalpha():
        raise ValueError("Start with a heading, a blank line, then a paragraph with an initial.")
    if len(text.split()) > 800:
        raise ValueError("Use a single page excerpt.")
    regular = Face(folder, "Regular", text)
    bold = Face(folder, "Bold", text)
    for weight in (435, 560, 620):
        file = folder / f"EB{weight}.ttf"
        check(TTFont(file), text + running, file.name)
        pdfmetrics.registerFont(RomanFont(f"EB{weight}", str(file)))

    # Each row carries the same words and coordinates for both renditions.
    rows = []
    for i, heading in enumerate(blocks[0].splitlines()):
        face, color = (regular, INK) if i else (bold, RED)
        words = heading.split()
        width = sum(map(face.width, words)) + .24 * (len(words) - 1)
        size = min(16.2 if i else 20.6, (MEASURE - 3) / width)
        if size < BODY:
            raise ValueError("Give the heading another manual line break.")
        rows.append((words, CENTRE - width * size / 2, .24 * size, 1, face, color, size, ""))
    count = len(rows)
    for index, paragraph in enumerate(blocks[1:]):
        first = index == 0
        lines = list(wrap(paragraph[1:] if first else paragraph, regular, first))
        if first and len(lines) < 3:
            raise ValueError("Use at least three lines of opening prose for the initial.")
        for i, line in enumerate(lines):
            rows.append((*line, regular, INK, BODY, paragraph[0] if first and i == 0 else ""))

    height = sum(r[6] * 1.1 for r in rows[:count]) + 12 + (len(rows) - count) * LEADING
    if .98 * height > 532:
        raise ValueError("Excerpt exceeds one page. Shorten it or divide it between proofs.")
    factor = max(.98, min(1.079, 520 / height))
    streams = [io.BytesIO(), io.BytesIO()]
    roman, black = [Canvas(buf, pagesize=(W, H), initialFontName="EB435") for buf in streams]
    for canvas, area in ((roman, H), (black, H - 52)):
        canvas.setFillColor(PAPER)
        canvas.rect(0, 0, W, area, stroke=0, fill=1)
    roman.setTitle("Practica Teutsch · Schriftprobe")
    y = H - 64
    for i, (words, x, gap, scale, face, color, size, cap) in enumerate(rows):
        y -= factor * (1.1 * size if i < count else LEADING + (12 if i == count else 0))
        if cap:
            initial(black, bold, cap, y - 2 * LEADING * factor - 2.35)
            star(roman, LEFT + 17, y - 14.7, 12, RED)
        black.setFillColor(color)
        name = "EB620" if face is bold else "EB435"
        obj = roman.beginText(x, y)
        obj.setFillColor(color)
        obj.setFont(name, size * 1.02)
        for j, word in enumerate(words):
            span = face.width(word) * size * scale
            black_word = word
            if cap and not j:
                word = cap + word
                shift = pdfmetrics.stringWidth(word, name, size) - span
                obj.setTextOrigin(x - shift, y)
            else:
                shift = 0
            stretch = (span + shift) / pdfmetrics.stringWidth(word, name, size * 1.02)
            obj.setHorizScale(100 * stretch)
            obj.setWordSpace(gap / stretch - pdfmetrics.stringWidth(" ", name, size * 1.02))
            obj.textOut(word + (" " if j + 1 < len(words) else ""))
            black_word_x = x
            face.paint(black, black_word, black_word_x, y, size, scale)
            x += span + gap
        obj.setWordSpace(0)
        obj.setHorizScale(100)
        roman.drawText(obj)
    furniture(roman, folio, running)
    roman.save()
    black.save()

    # The optional page form masks the body only. Search sees one live text.
    with pymupdf.open(stream=streams[0].getvalue(), filetype="pdf") as doc, \
            pymupdf.open(stream=streams[1].getvalue(), filetype="pdf") as ink:
        layer = doc.add_ocg("Schwabacher · ausblenden für Antiqua", on=True)
        page = doc[0]
        page.show_pdf_page(page.rect, ink, 0, oc=layer)
        doc.xref_set_key(doc.pdf_catalog(), "Lang", "(de-DE)")
        result = doc.tobytes(garbage=4, deflate=True)
    with pymupdf.open(stream=result, filetype="pdf") as proof:
        extracted = " ".join(proof[0].get_text().split())
        if " ".join(text.split()) not in extracted:
            raise ValueError("Copied text failed comparison with the supplied excerpt.")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonts", type=Path, default=Path("type"))
    parser.add_argument("--output", type=Path, default=Path("specimen.pdf"))
    parser.add_argument("--text", type=Path)
    parser.add_argument("--running", default="ANTHONIVS BRELOCHS")
    parser.add_argument("--folio", type=int, default=2)
    args = parser.parse_args()
    if args.output.exists() or args.output.suffix.lower() != ".pdf":
        parser.error("Choose a new PDF filename.")
    text = args.text.read_text(encoding="utf-8-sig") if args.text else SAMPLE
    try:
        pdf = render(args.fonts, text, args.running, args.folio)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    args.output.write_bytes(pdf)
    print(args.output)


if __name__ == "__main__":
    main()
