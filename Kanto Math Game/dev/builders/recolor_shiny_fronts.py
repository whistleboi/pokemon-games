"""python dev/builders/recolor_shiny_fronts.py [out folder] : shiny fronts for the Gen 9 Pokemon Showdown has no pixel art of.

Jordan 12-12: Pawmo, Naclstack, Toedscruel and Rabsca keep our own front (import_showdown_gen8_9.py) and had no shiny one.
Each front colour is moved to its shiny colour: taken from our own back -> shiny back pair, and for what a back doesn't
show (ears, face, snout) from the official shiny's look. Colours not listed stay. Writes sprites/pokemon/shiny/<id>.png."""
import os
import sys

from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon")

MAPS = {
    922: {"ffc060": "f9a4a6", "d59a4f": "e7787a", "bd8240": "d0676b", "6f4b31": "8b4138", "2e7452": "7fdccb"},   # (fur pink, ears aqua)
    933: {"fcfcfc": "f3cb86", "c1b5bd": "c9a669", "7c797c": "7d6a3a"},   # (its salt gold)
    949: {"fefe43": "e557cb", "ba971f": "bd47a7", "b4ac73": "d7759c", "838341": "bf5a73", "525220": "5e263f",   # (legs, rim)
          "f88669": "f4f4f4", "cc6553": "cfcfcf", "913e2f": "8f8f8f"},   # (spots white)
    954: {"6bc0dd": "ffce4a", "5ea2c6": "cd9e20", "3f4f5c": "7a4a0a", "c94c5a": "8a4c02", "6a2027": "644722"},   # (body gold)
}
# (colours that turn into something else in one place only: {id: [((x0, y0, x1, y1), {colour: colour})]})
SPOTS = {949: [((35, 45, 42, 51), {"fefe43": "944dff", "ba971f": "6a35c0"})]}   # (the ring of its snout: purple)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def recolour(n):
    im = Image.open(os.path.join(P, f"{n}.png")).convert("RGBA")
    out = im.copy()
    src, dst = im.load(), out.load()
    whole = {rgb(a): rgb(b) for a, b in MAPS[n].items()}
    spots = [(box, {rgb(a): rgb(b) for a, b in m.items()}) for box, m in SPOTS.get(n, [])]
    for y in range(im.height):
        for x in range(im.width):
            c = src[x, y]
            new = whole.get(c[:3], c[:3])
            for (x0, y0, x1, y1), m in spots:
                if x0 <= x <= x1 and y0 <= y <= y1:
                    new = m.get(c[:3], new)
            dst[x, y] = new + (c[3],)
    return out


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(P, "shiny")
    for n in MAPS:
        recolour(n).save(os.path.join(folder, f"{n}.png"))
        print(n)
