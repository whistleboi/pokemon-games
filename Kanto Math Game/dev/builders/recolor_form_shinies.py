"""The last missing shinies: our own sheets in the shiny colours of the models in Jordan's game files (Jordan 12-12).

  python dev/builders/recolor_form_shinies.py [assets folder]

Walking: female Unfezant and Eternal Flower Floette (Ultra Moon a/0/9/4: pm0521_01, pm0714_16), female Indeedee
(Shield pm0942_01), Terapagos Terastal and Stellar (Scarlet pm1130_12 / _13). Battle: Eternamax (Shield pm0940_81).
Terapagos: only its skin turns (purple to cyan, the pink by its eyes to gold, the Stellar Form's eyes to red); its shell has
the same two blues and stays, so the skin is picked out by where it is, counted from the pink beside its eyes."""
import os, sys

from PIL import Image

A = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets")
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/graphics")
WALK, BATTLE = "dungeon/followers", "sprites/pokemon"
SWAP = {
    "521_female": {"424242": "594437", "242424": "33221b", "8d8d8d": "9c9a82", "cfcfcf": "ccccb6", "6a6a6a": "605850",
                   "8d622c": "c5992f", "332519": "6b4d16"},
    "876_female": {"766cba": "5f93b0", "51478c": "44708a", "302645": "203c4a", "7d7493": "7d69ac", "564c6c": "594884",
                   "45395e": "42346a", "fefefe": "f8f7e6", "ccb7c2": "cfcab4"},
    "670_eternal": {"4068b8": "f8ced1", "243a66": "b87880"},
}
ETERNAMAX = {"3622a7": "c00a62", "31245f": "8c0446", "25134c": "560a34", "6461ba": "de5c9c"}
SKIN = {"5562d4": "58f0ff", "4048aa": "18dcf8", "2d336f": "08a8c0", "171630": "065868"}
RED = {"2b95ce": "f02840", "247baa": "a80c24"}
PINK = "f17388"
# (the skin, counted from the pink by its left eye: row, first and last column)
FRONT = [(-3, 0, 9)] + [(d, 0, 9) for d in (-2, -1, 0, 1, 2, 3)] + [(d, -6, -1) for d in (1, 2, 3)] + [(d, 10, 15) for d in (1, 2, 3)]
SIDE = [(-1, -1, 2), (0, -4, 2), (1, -4, 2), (2, -4, -1), (3, -3, 0), (5, 2, 5), (6, 2, 5), (7, 2, 5)]
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def swap(im, table):
    out = im.copy(); p = out.load()
    for x in range(im.width):
        for y in range(im.height):
            if p[x, y][3]:
                p[x, y] = (*rgb(table.get("%02x%02x%02x" % p[x, y][:3], "%02x%02x%02x" % p[x, y][:3])), p[x, y][3])
    return out


def terapagos(im, stellar):
    small = im.resize((im.width // 2, im.height // 2), 0); C = small.width // 4; p = small.load()
    get = lambda x, y: "%02x%02x%02x" % p[x, y][:3] if p[x, y][3] else None
    for row, boxes in ((0, FRONT), (1, SIDE), (2, SIDE)):
        for f in range(4):
            at = lambda x, y: (f * C + (C - 1 - x if row == 2 else x), row * C + y)
            pink = min((x, y) for x in range(C) for y in range(C) if get(*at(x, y)) == PINK)
            for d, a, b in boxes:
                for x in range(pink[0] + a, pink[0] + b + 1):
                    q = at(x, pink[1] + d); c = get(*q)
                    if c in SKIN:
                        p[q] = (*rgb(SKIN[c]), 255)
            for x in range(C):
                for y in range(C):
                    c = get(*at(x, y))
                    if c == PINK:
                        p[at(x, y)] = (*rgb("fcc030"), 255)
                    elif stellar and c in RED:
                        p[at(x, y)] = (*rgb(RED[c]), 255)
    return small.resize(im.size, 0)


def main():
    made = {f"{WALK}/shiny/{n}.png": swap(Image.open(f"{HERE}/{WALK}/{n}.png").convert("RGBA"), t) for n, t in SWAP.items()}
    for n in ("1024_terastal", "1024_stellar"):
        made[f"{WALK}/shiny/{n}.png"] = terapagos(Image.open(f"{HERE}/{WALK}/{n}.png").convert("RGBA"), n == "1024_stellar")
    made[f"{BATTLE}/shiny/890_gmax.png"] = swap(Image.open(f"{HERE}/{BATTLE}/gmax/890_gmax.png").convert("RGBA"), ETERNAMAX)
    for path, im in made.items():
        dest = f"{A}/graphics/{path}"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        im.save(dest); print(path)


if __name__ == "__main__":
    main()
