"""python dev/builders/import_rejuvenation_backs.py [out folder] : real backs for the Gen 9 Pokemon Showdown has none for.

Showdown's Gen 9 "backs" are its fronts flipped. Pokemon Rejuvenation 14.0 (Jordan's download, 12-12) draws real ones:
sources/rejuvenation/Battlers/<id>_<name>.png, 384 x 384 at 2x: front | its shiny / back | shiny back. The back is taken as
it is. Rejuvenation's shinies are its own colours, not the official ones, so (Jordan: "Official") the shiny back is the
back recoloured: every colour takes the change the nearest colour of our front makes to our shiny front (same drawing,
official colours). FIX: colours the nearest-colour rule gets wrong, set by hand {id: {back colour: shiny colour}}.
Writes sprites/pokemon/back/<id>.png and back/shiny/<id>.png. Run after import_showdown_gen8_9.py."""
import collections
import os
import sys

from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon")

FIX = {
    919: {"4b5870": "b0a14d", "63738c": "dccb46", "41485b": "8a7c38", "2f323c": "69662d", "798aa2": "fcee7b"},   # (Nymble: yellow)
    935: {"ff1c19": "ff1c19", "fd1c19": "fd1c19"},   # (Charcadet: only its eyes change, so its back doesn't)
    948: {"f7b4b0": "efeadc", "e79e93": "e0dbc8", "c0725f": "b3a98f", "99382b": "787865", "fec721": "fefce4",
          "fe9752": "ede4ca", "bfb33c": "cfcba8"},   # (Toedscool: cream)
    956: {"fff768": "c49f8d", "e6c333": "a5786c", "937200": "6b4538", "9a581e": "593431", "ed8b17": "7d534c", "ffbf55": "c29f8d"},
    960: {"7a7474": "7a7474", "aea6a2": "aea6a2", "928984": "928984"},   # (Wiglett, Wugtrio: the ground and rock stay)
    961: {"405771": "405771"},
    972: {"b9bdc4": "a89b74", "edeff1": "c9bf92", "7a7c87": "6d6450"},   # (Houndstone: tan fur)
    975: {"f8f8f8": "62626f", "c8c0c0": "45444f", "a09090": "34333c", "686068": "222128"},   # (Cetitan: all dark)
    986: {"e32d2d": "5950d4", "9d3226": "4844ab", "752626": "2b2b6e"},
    990: {"51464b": "9b9da2", "3f3137": "6e646e", "272126": "4a4348", "706976": "b8babe", "8b818b": "cfd2d4"},
    993: {"4f4d51": "b4b4bb", "463741": "8c8c96", "282828": "57575e", "7a787a": "dcdce2", "4a424a": "a0a0a8",
          "20459b": "8e8e99", "3a75e6": "c1c1c7", "172e57": "5a5a61"},   # (Iron Treads, Iron Jugulis: bare metal)
    994: {"eb6732": "eb6732", "d34c43": "c5c8cb", "a22219": "91959d", "6a0305": "606164"},   # (Iron Moth: only its red turns grey)
    1021: {"ac628b": "ebd83b", "7b4162": "c4a12b", "4a2941": "8f713d", "a4deee": "bfbfba", "9bdaeb": "bfbfba"},   # (Raging Bolt's cloud)
    1023: {"050505": "050505", "242322": "242322", "454a54": "454a54", "206477": "92969e", "163d43": "606164", "389cad": "c6c9cc",
           "00a6ad": "00a6ad", "62f7f7": "62f7f7", "f9ffff": "f9ffff", "45cbc8": "45cbc8", "b4961f": "a4a7ad", "89570c": "606164",
           "f0c720": "dfe2e6"},   # (Iron Crown: our shiny front is drawn a little differently, so nothing lines up)
}

ALSO = (859,)   # (Impidimp: its back is Showdown's, whose shiny back is the normal one again)


def source():
    d = GAME
    while os.path.dirname(d) != d:
        p = os.path.join(d, "sources", "rejuvenation", "Battlers")
        if os.path.isdir(p):
            return p
        d = os.path.dirname(d)
    raise SystemExit("sources/rejuvenation/Battlers not found")


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lab(c):
    lin = lambda v: ((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92
    r, g, b = (lin(v) for v in c[:3])
    f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
    x, y, z = f((.4124 * r + .3576 * g + .1805 * b) / .9505), f(.2126 * r + .7152 * g + .0722 * b), \
        f((.0193 * r + .1192 * g + .9505 * b) / 1.089)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def changes(front, shiny):
    """{front colour: its shiny colour}: what most pixels of that colour turn into."""
    seen = collections.defaultdict(collections.Counter)
    a, b = front.load(), shiny.load()
    for y in range(front.height):
        for x in range(front.width):
            if a[x, y][3] > 127 and b[x, y][3] > 127:
                seen[a[x, y][:3]][b[x, y][:3]] += 1
    return {c: n.most_common(1)[0][0] for c, n in seen.items()}


def shiny_back(front, shiny, back, fix=()):
    to = changes(front, shiny)
    labs = {c: lab(c) for c in to}
    memo = {rgb(a): rgb(b) for a, b in dict(fix).items()}
    out = back.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            c = px[x, y]
            if not c[3]:
                continue
            k = c[:3]
            if k not in memo:
                v = lab(k)
                near = min(labs, key=lambda q: .35 * (labs[q][0] - v[0]) ** 2 + (labs[q][1] - v[1]) ** 2 + (labs[q][2] - v[2]) ** 2)
                memo[k] = tuple(max(0, min(255, k[i] + to[near][i] - near[i])) for i in range(3))
            px[x, y] = memo[k] + (c[3],)
    return out


def main():
    src = source()
    out = sys.argv[1] if len(sys.argv) > 1 else P
    os.makedirs(os.path.join(out, "back", "shiny"), exist_ok=True)
    files = sorted(os.listdir(src), key=lambda f: int(f.split("_")[0]))
    for f in files:
        n = int(f.split("_")[0])
        sheet = Image.open(os.path.join(src, f)).convert("RGBA")
        assert sheet.size == (384, 384), f
        back = sheet.resize((192, 192), Image.NEAREST).crop((0, 96, 96, 192))
        front, shiny = (Image.open(os.path.join(P, s, f"{n}.png")).convert("RGBA") for s in ("", "shiny"))
        back.save(os.path.join(out, "back", f"{n}.png"))
        shiny_back(front, shiny, back, FIX.get(n, {})).save(os.path.join(out, "back", "shiny", f"{n}.png"))
    for n in ALSO:
        front, shiny, back = (Image.open(os.path.join(P, v, f"{n}.png")).convert("RGBA") for v in ("", "shiny", "back"))
        shiny_back(front, shiny, back).save(os.path.join(out, "back", "shiny", f"{n}.png"))
    print("real backs:", len(files))


if __name__ == "__main__":
    main()
