"""python dev/builders/recolor_shiny_fronts.py [out folder] : shiny fronts for the Gen 9 Pokemon Showdown has no pixel art of.

Jordan 12-12: Pawmo, Naclstack, Toedscruel and Rabsca keep our own front (import_showdown_gen8_9.py) and had no shiny one.
Wattrel, Rellor and Farigiraf (BOTH) too, front and back: the shinies Jordan sent for them are Rejuvenation's own colours,
and he picked the official ones. Run after import_sent_battle_pictures.py.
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
    940: {"434854": "7d5262", "3f424d": "683e4d", "2f3135": "4d2d39", "181a1b": "2b181f", "91a5c3": "cdccd0", "6d768e": "a09fa6",
          "8d9aaf": "bab9be", "f1a156": "ff9a1f", "c27741": "dd7410", "643c28": "84420f"},   # (plum, its blue now grey)
    953: {"9e8461": "f2d20c", "776348": "d0ac06", "5b4d37": "8f7304", "f38725": "fff04a", "c5b4aa": "fff04a", "b96c26": "b08f05",
          "a28e86": "b08f05", "b0a766": "f1ede2", "d8d8d8": "f8f5ec", "b74695": "4a73c6"},   # (the ball gold, shell white, face blue)
    981: {"f5aa77": "ff8d85", "f18d4e": "f4605c", "ce5742": "c53a45", "fdec8a": "f4faf5", "b1a75c": "c3cfc9", "a89d4f": "c3cfc9",
          "ed7474": "3d9fe0"},   # (red, white legs and mane, blue nose)
}
# (colours that turn into something else in one place only: {id: [((x0, y0, x1, y1), {colour: colour})]})
SPOTS = {949: [((35, 45, 42, 51), {"fefe43": "944dff", "ba971f": "6a35c0"})]}   # (the ring of its snout: purple)


BOTH = (940, 953, 981)   # the back's shiny too, in the same colours


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def recolour(n, view=""):
    im = Image.open(os.path.join(P, view, f"{n}.png")).convert("RGBA")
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
    out = sys.argv[1] if len(sys.argv) > 1 else P
    for folder in ("shiny", os.path.join("back", "shiny")):
        os.makedirs(os.path.join(out, folder), exist_ok=True)
    for n in MAPS:
        recolour(n).save(os.path.join(out, "shiny", f"{n}.png"))
        if n in BOTH:
            recolour(n, "back").save(os.path.join(out, "back", "shiny", f"{n}.png"))
        print(n)
