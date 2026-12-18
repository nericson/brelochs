"""Build the five local Practica type files. See TYPE.md for sources and usage."""

import argparse
import hashlib
import io
import unicodedata
from pathlib import Path
from zipfile import ZipFile

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


# Match the actual TTF bytes so ZIP timestamps and comments can change.
SOURCES = {
    "Regular": (
        "OfenbacherSchwabCAT.ttf", "offenbacherschwabachercat.zip",
        "b0218dd9da89d8735c010518b5912e674b16d4a40a7c3509ec5ebf55759a9332",
    ),
    "Bold": (
        "EhmckeSchwabacher.ttf", "ehmcke-schwabacher.zip",
        "1e1bcbf9d8bf33b12ef15f3664a9a57133ac4a3db2af23c26d88822e8e33ad2e",
    ),
    "Antiqua": (
        "EBGaramond[wght].ttf", None,
        "ef9512f92f6d579e5dc75af59a5a4b1b8b47d2eda89e00b954d44520e5369027",
    ),
}

# Both Schwabacher sources use these slots. Keep private-use glyphs out of
# the Unicode transcription. The 1529 outline renderer used a smaller set.
LIGATURES = {
    0xEBA1: "ſh", 0xEBA2: "ſi", 0xEBA3: "ſl", 0xEBA6: "ſſ",
    0xEBA7: "ſſi", 0xEBA8: "ſſl", 0xEEC4: "ck", 0xEEC9: "fj",
    0xEECB: "ft", 0xEECE: "fft", 0xEED9: "tt", 0xEEDC: "tz",
    0xF1BB: "ch", 0xF4F9: "ll", 0xF4FA: "ſch", 0xF4FB: "ſj",
    0xF4FC: "ſk", 0xF4FD: "ſs", 0xF4FE: "ſſk", 0xF4FF: "ſſt",
    0xFB00: "ff", 0xFB01: "fi", 0xFB02: "fl", 0xFB03: "ffi",
    0xFB04: "ffl", 0xFB05: "ſt",
}
DISPLAY_1529 = ("ſſ", "ck", "ft", "fft", "tz", "ch", "ſch", "ff", "fi", "fl", "ffi", "ffl", "ſt")
PLANETS = "♄♃♂☉♀☿☽"


def read_source(folder, style):
    filename, archive, digest = SOURCES[style]
    path = folder / filename
    if style == "Antiqua" and not path.exists():
        path = folder / "EBGaramond-V.ttf"
    if not path.exists() and archive:
        with ZipFile(folder / archive) as bundle:
            data = bundle.read(filename)
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected source for {filename}. Check the version against TYPE.md.")
    return data


def raised_e(font, bold):
    cmap = font.getBestCmap()
    outlines = font.getGlyphSet()
    glyf, advances = font["glyf"], font["hmtx"]
    em = font["head"].unitsPerEm
    sx, sy = (0.42, 0.32) if bold else (0.455, 0.343)
    e = glyf["e"]
    # The freestanding combining mark is positioned for a preceding u.
    for base, char in zip("aouAOUu", "äöüÄÖÜ\u0364"):
        mark = char == "\u0364"
        name = cmap[ord(base)]
        target = cmap.get(ord(char), "ecomb")
        box, advance = glyf[name], advances[name][0]
        pen = TTGlyphPen(None)
        if not mark:
            outlines[name].draw(pen)
        x = (box.xMin + box.xMax) / 2 - sx * (e.xMin + e.xMax) / 2
        y = box.yMax + 0.039 * em
        if mark:
            x -= advance
        outlines["e"].draw(TransformPen(pen, (sx, 0, 0.06, sy, x - 0.007 * em, y)))
        glyph = pen.glyph()
        glyph.recalcBounds(glyf)
        glyf[target] = glyph
        advances[target] = (0 if mark else advance, glyph.xMin)
        if mark:
            for table in font["cmap"].tables:
                if table.isUnicode():
                    table.cmap[ord(char)] = target


def schwabacher(data, style):
    font = TTFont(io.BytesIO(data), recalcTimestamp=False)
    for key in ("LTSH", "VDMX", "hdmx", "fpgm", "prep", "cvt ", "GSUB", "GPOS"):
        if key in font:
            del font[key]
    for name in font.getGlyphOrder():
        font["glyf"][name].removeHinting()

    family = "Haller Schwabacher"
    ps = "HallerSchwabacher-" + style
    original = font["name"].getDebugName(6)
    names = {
        1: family, 2: style, 3: ps + "-2026", 4: family + " " + style,
        5: "Version 1.000", 6: ps, 7: f"Based on {original} by Peter Wiegel.",
    }
    for record in font["name"].names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding())
    if style == "Bold":
        font["head"].macStyle = 1
        font["OS/2"].fsSelection = 32
        font["OS/2"].usWeightClass = 700
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap.setdefault(160, table.cmap[32])

    raised_e(font, style == "Bold")
    cmap = font.getBestCmap()
    rules = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "feature liga {"]
    for code, seq in sorted(LIGATURES.items(), key=lambda pair: -len(pair[1])):
        inputs = " ".join(cmap[ord(c)] for c in seq)
        rules.append(f"sub {inputs} by {cmap[code]};")
    rules.append("} liga;")
    addOpenTypeFeaturesFromString(font, "\n".join(rules))
    return font


def check(font, text, name):
    cmap = font.getBestCmap()
    missing = sorted({ord(c) for c in text if not c.isspace() and ord(c) not in cmap})
    if missing:
        detail = ", ".join(f"U+{code:04X} {chr(code)}" for code in missing)
        raise ValueError(f"{name} lacks {detail}. Decide how to display these before setting the book.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Folder with the three source fonts or ZIPs")
    parser.add_argument("output", type=Path, help="New or empty destination folder")
    parser.add_argument("--text", type=Path, help="Check coverage of a UTF-8 reading text")
    parser.add_argument("--symbols", type=Path, help="Check an existing DejaVuSans.ttf")
    args = parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("Choose an empty output folder to protect existing files.")
    text = "Practica Teutsch / 1527 · 1529. äöüÄÖÜß"
    if args.text:
        text += unicodedata.normalize("NFC", args.text.read_text(encoding="utf-8-sig"))
    if args.symbols:
        check(TTFont(args.symbols), PLANETS, args.symbols.name)

    results = {}
    for style in ("Regular", "Bold"):
        face = schwabacher(read_source(args.source, style), style)
        # The title bar over e is drawn by the compositor in the display layer.
        check(face, text.replace("ē", "e") + "ſ¶\u0364", style)
        results[f"HallerSchwabacher-{style}.ttf"] = face

    data = read_source(args.source, "Antiqua")
    for weight in (435, 560, 620):
        variable = TTFont(io.BytesIO(data), recalcTimestamp=False)
        face = instantiateVariableFont(variable, {"wght": weight})
        face["name"].setName(f"EBGaramond-{weight}", 6, 3, 1, 1033)
        check(face, text, f"EB Garamond {weight}")
        results[f"EB{weight}.ttf"] = face

    args.output.mkdir(parents=True, exist_ok=True)
    for name, face in results.items():
        face.save(args.output / name)
        print(args.output / name)


if __name__ == "__main__":
    main()
