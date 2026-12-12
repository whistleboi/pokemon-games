"""The Mega walking sheets Jordan sent on 12-12: Garchomp Z, Absol Z, Darkrai, Heatran, and the ones that took the place of
our own Excadrill and Chimecho.

Each step is cut from its sheet and stood in its cell again (some were cut over the cells' edges or a pixel off), the art as
it came. Their shinies are the official colours: their battle pictures' (the Generation 9 Pack).
Run from the game folder: python dev/builders/import_sent_mega_walks.py [output folder]
"""
import os
import sys

from PIL import Image

SRC = "C:/Users/Dad/Games/Python Games/pokemon-games/sources/shared/jordan_mega_walks_12-12"
OUT = "assets/graphics/dungeon/followers"
# sheet: the top of each row of steps and its foot, whether it is drawn at double size, shiny colours
SHEETS = {
    "445_mega_z": (((0, 61), (61, 127), (127, 194), (194, 256)), True, {
        "7898c8": "7b7488", "6070a0": "595262", "485078": "45414f", "303050": "231f2a", "e75a2b": "ef476c", "b84018": "b2323c",
        "803010": "64121b"}),
    "359_mega_z": (((0, 64), (64, 127), (127, 188), (188, 256)), True, {
        "7880a0": "f39584", "606880": "d27362", "404860": "812f20", "404858": "812f20", "e15555": "3fb8e4", "b93939": "3b88a4"}),
    "491_mega": (((0, 128), (128, 256), (256, 384), (384, 512)), False, {
        "303030": "29104a", "404050": "39187b", "1b1b23": "1a0a30", "62626d": "a77089", "000000": "000010"}),
    "485_mega": (((0, 150), (150, 271), (271, 399), (399, 512)), False, {
        "c0c0d0": "d5cdb4", "808088": "a48b52", "e8e8f8": "f6eee6", "ff3700": "d54118", "a82820": "ac1852", "a92504": "ac1852",
        "be2b13": "ac1852", "b12300": "ac1852", "604040": "841244", "884040": "ac1852", "762f29": "841244", "401828": "500a2c"}),
    "530_mega": (((0, 64), (64, 127), (127, 188), (188, 256)), True, {
        "9b9b9b": "9c9cc5", "d0d0d0": "cdd5e6", "575757": "4a527b", "4f3f37": "b44162", "372821": "7b3141", "211912": "392029",
        "b63737": "41a4bd", "a44747": "4d94a4", "793737": "5a838b"}),
    "358_mega": (((0, 90), (90, 180), (180, 271), (271, 360)), True, {
        "c03838": "ffbd29", "702020": "9c4100", "d0d0e8": "cdffcd", "a0a8c0": "94e694", "788098": "64b46a", "586078": "39834a",
        "3583cc": "94e694", "266eb2": "39834a"}),
}
# Absol Z's sheet came white; in Legends: Z-A it is black, as in its battle picture (both its looks are painted from the sheet's)
PAINT = {"359_mega_z": {"e8e8f8": "46648e", "d0d8e8": "344c6f", "b0b8c8": "1f3853", "283040": "072545", "7880a0": "9dacc4",
                        "606880": "7b88a6", "404860": "53637f", "404858": "414a61", "e15555": "fa395f", "b93939": "c33868"}}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def recoloured(im, table):
    table = {rgb(a): rgb(b) for a, b in table.items()}
    out = Image.new("RGBA", im.size)
    out.putdata([table.get(p[:3], p[:3]) + (p[3],) if p[3] else (0, 0, 0, 0) for p in im.get_flattened_data()])
    return out


def steps(im, y0, y1):
    """The row's four steps (cut where nothing is drawn between them) and how far above the row's foot each stands."""
    row = im.crop((0, y0, im.width, y1))
    ink = [row.crop((x, 0, x + 1, row.height)).getbbox() is not None for x in range(row.width)] + [False]
    runs, start = [], None
    for x, on in enumerate(ink):
        if on and start is None:
            start = x
        elif not on and start is not None:
            runs.append((start, x))
            start = None
    while len(runs) > 4:   # (a wisp of smoke beside its sprite)
        k = min(range(len(runs) - 1), key=lambda i: runs[i + 1][0] - runs[i][1])
        runs[k:k + 2] = [(runs[k][0], runs[k + 1][1])]
    assert len(runs) == 4, runs
    boxes = [(a, row.crop((a, 0, b, row.height)).getbbox(), b) for a, b in runs]
    foot = max(box[3] for _, box, _ in boxes)
    return [(row.crop((a, box[1], b, box[3])), foot - box[3]) for a, box, b in boxes]


def sheet(name):
    bands, doubled, shiny = SHEETS[name]
    im = Image.open(os.path.join(SRC, name + ".png")).convert("RGBA")
    rows = [steps(im, *b) for b in bands]
    if doubled:   # (back on its own grid)
        rows = [[(s.resize(((s.width + 1) // 2, (s.height + 1) // 2), Image.NEAREST), (up + 1) // 2) for s, up in r] for r in rows]
    cell = max(max(s.width, s.height + up) for r in rows for s, up in r)
    cell = max(32 if doubled else 64, cell + cell % 2)
    out = Image.new("RGBA", (cell * 4, cell * 4))
    for r, row in enumerate(rows):
        for c, (s, up) in enumerate(row):
            out.paste(s, (c * cell + (cell - s.width) // 2, (r + 1) * cell - s.height - up))
    paint = PAINT.get(name, {})
    looks = [recoloured(out, paint), recoloured(out, {**paint, **shiny})]
    return [i.resize((i.width * 2, i.height * 2), Image.NEAREST) if doubled else i for i in looks]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(os.path.join(out, "shiny"), exist_ok=True)
    for name in SHEETS:
        own, shiny = sheet(name)
        own.save(os.path.join(out, name + ".png"))
        shiny.save(os.path.join(out, "shiny", name + ".png"))
        print(name, own.size)


if __name__ == "__main__":
    main()
