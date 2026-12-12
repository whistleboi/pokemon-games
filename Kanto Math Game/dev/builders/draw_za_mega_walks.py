"""The Mega Dimension Megas' walking sheets from their Legends: Z-A models (Jordan 12-12):
python dev/builders/draw_za_mega_walks.py [names, or all] [--out folder] [--keep folder for the pictures]"""
import glob, os, sys, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_walks"))
from PIL import Image
from make import HOME, make
from pixel_lib import rgb

ZIPS = HOME + "sources/shared/za_models/"


def shades(h, dark=(34, 26, 52)):
    """Dark to light: two shadows drawn to a cool dark, the colour itself, a light drawn to white (less for a
    dark one, or black turns grey)."""
    c = rgb(h); mix = lambda k, to: "%02x%02x%02x" % tuple(round(a + (b - a) * k) for a, b in zip(c, to))
    return [mix(.50, dark), mix(.24, dark), h, mix(.34 if max(c) > 130 else .15, (255, 255, 255))], mix(.82, (16, 12, 24))


def inks(*rows):
    """(model's colour, its shiny's, our colour, our shiny, weight) -> pixel_lib's inks"""
    out = {}
    for i, (m, r, a, b, w) in enumerate(rows):
        (sa, la), (sb, lb) = shades(a), shades(b)
        out[chr(97 + i)] = (rgb(m) + rgb(r), sa, sb, la, lb, w)
    return out


def extra(*eye):
    """The hand-placed colours, which no pixel of the model is taken for."""
    far = (-9999,) * 6
    return {k: (far, [a] * 4, [b] * 4, "", "", 0) for k, a, b in (("E", "201c28", "201c28"), ("W", "ffffff", "ffffff"),
                                                                  ("R", "c83838", "c83838"), ("G", *(eye or ("ffffff",) * 2)))}


MEGAS = {
    "398": inks(("9f9796", "bda390", "8e8688", "b49a86", 1), ("d8522f", "365bc4", "ea4a36", "3c74dc", 1.1),
                ("554d47", "75574a", "5a5254", "7c5c50", 1), ("e6cd73", "e6cd73", "eca828", "f0d020", 1),
                ("e7a547", "e7a547", "f08c28", "f08c28", 1.1), ("d1d1d1", "d1d1d1", "eeeef2", "eeeef2", 1), ("1a1a1a", "1a1a1a", "2c2830", "2c2830", 1)),
    "623": inks(("e3b972", "81d456", "f6dc88", "a4f468", 1.1), ("6d9f9b", "85a9a9", "56a0a4", "98a8a8", 1),
                ("92599d", "a74b70", "a85cd0", "e85090", 1), ("9d8058", "9d7c61", "a8783c", "a8783c", .9),
                ("417d8d", "5f657b", "3a7c8c", "687084", 1), ("3b3836", "312f2f", "2c3038", "2c3038", 1)),
    "678": inks(("c7c7c7", "d2d2d2", "eceef6", "f4f4f8", 1), ("40608a", "d9c98f", "3c68b4", "f0d060", 1.05),
                ("b1b67d", "3f54c3", "c8c050", "5068d0", 1), ("f8f86e", "c2c2c9", "f8e840", "c8cce8", 1.4), ("72c3d7", "72c3d7", "58c8f0", "58c8f0", 2.5)),
    "740": inks(("d1d1d1", "d1d1d1", "eef0f6", "eef0f6", 1), ("575377", "65618f", "58527c", "645e90", 1), ("53c5e7", "53c5e7", "4cc4ec", "4cc4ec", 1),
                ("e4d141", "daae7d", "f0c030", "f09878", 1.1), ("4cc8e8", "e6705a", "4cc4ec", "ee4c44", 1), ("b77679", "b77679", "d04840", "d04840", 1.3),
                ("5293b2", "ab677a", "3c7cb4", "c83c44", 1)),
    "768": inks(("757c82", "9ca6ae", "8a92a8", "dce0ec", 1), ("8f4ea0", "a93d35", "b048b4", "e03838", 1.1), ("7a6368", "8d777c", "8c5c68", "9c747c", 1),
                ("4f5958", "5f6b6b", "505464", "686c7c", 1), ("5d8075", "4a94cf", "4c9c8c", "3c98e0", 1.2), ("252525", "252525", "282430", "282430", 1)),
    "801": inks(("c6c6c6", "c6c6c6", "6a6a74", "b4b6be", 1), ("a81c2d", "3f3b3c", "e42c44", "8c9098", 1), ("cdb855", "c0c8cc", "f4d070", "b0b4bc", 1),
                ("dbc960", "dbc961", "f8d858", "c8ccd4", 1),
                ("0f0f0f", "0f0f0f", "3c3438", "505460", .7), ("fdfdfd", "fdfdfd", "ffffff", "ffffff", 1.5)),
    "807": inks(("484a47", "d3d3d3", "4c4c54", "eceef4", 1), ("dfcd63", "545454", "f4d040", "5c5c64", 1), ("70b6d6", "dbbd43", "44b4ec", "f0b830", 1),
                ("8e8f94", "498189", "8c90a0", "4c98a4", 1), ("efefef", "efefef", "f8f8fc", "f8f8fc", .9)),
    "952": inks(("447455", "40718a", "3c8450", "3c7498", 1), ("383838", "0f3a4e", "3c4040", "20405c", 1), ("db4e31", "db4e31", "ec4830", "ec4830", 1),
                ("d8d2bf", "d8d2bf", "f0ece0", "f0ece0", 1), ("5eaa5c", "5eaa5c", "54bc58", "54bc58", 1), ("ea943d", "ea943d", "f8a030", "f8a030", 1),
                ("0e0e0e", "0e0e0e", "201c24", "201c24", 1.5)),
    "970": inks(("1a42cd", "0dafbc", "3450dc", "109cac", 1), ("6d72d7", "4d67ea", "7c70dc", "4878ec", 1), ("2a3b87", "017797", "2c3c9c", "0c7088", 1),
                ("a9a5dd", "5886d7", "b4acec", "6c9cec", 1), ("59cbc0", "81d6cc", "58dcc4", "84e8d4", 1), ("5c889b", "5c889b", "54808c", "54808c", 1)),
    "978": inks(("f4a8f4", "f4a8f4", "f078a8", "f078a8", .9), ("b490f0", "b490f0", "a070f0", "a070f0", .9), ("fd672c", "91482a", "fc6c38", "b0583c", 1), ("f5d62a", "da5f2f", "fcd02c", "ec7c40", 1),
                ("f2587b", "b8b8b8", "f06890", "f0f0f4", 1), ("fca072", "db804f", "fca484", "e08c5c", 1), ("8bdbfd", "8bdbfd", "58d0f4", "58d0f4", .9),
                ("ffffff", "d4d4d4", "f4f4f8", "f4f4f8", 1), ("d0d0d0", "b4b4b4", "f4f4f8", "f4f4f8", 1), ("01dc7f", "01dc7f", "30b858", "30b858", .9), ("2a2a2a", "2a2a2a", "302c38", "302c38", 1.6),
                ("ff3000", "ff3000", "e8401c", "e8401c", 1.2)),
    "998": inks(("3c6078", "356b6a", "485a7c", "3c7c6c", 1), ("77a0a0", "77a0a0", "a4dce0", "a4e0d8", 1), ("444041", "444041", "3c3850", "3c3850", 1),
                ("afcaca", "afcaca", "e0f8f8", "e0f8f8", 1), ("b95152", "d9759e", "ec3c44", "e83cc8", 1.5)),
}
for k in ("_droopy", "_stretchy"):
    MEGAS["978" + k] = MEGAS["978"]


# By hand: the eyes, too small to survive. {name: {view: "letter x y x y ... , letter x y ..."}}; E dark, W white, G the eye's
# own colour in EYES (normal, shiny), R the red round it, else a letter of MEGAS with its shade (a0), ~ the
# colour already there, ^ the one at 20 31 (the leading Tatsugiri's). "left" is mirrored for "right".
EYES = {"623": ("fff45c", "fff45c"), "678": ("48c8f4", "48c8f4"), "740": ("58d4f8", "58d4f8"), "807": ("3cb8f4", "f08c28"),
        "998": ("f8dc40", "f8dc40"), "398": ("f89c30", "f89c30"), "970": ("f89440", "f89440")}
FACES = {
    "398": {"front": "g0 19 24 20 24 27 24 28 24, W 19 25 28 25, E 20 25 27 25, e2 22 31 23 31 24 31 25 31 22 32 23 32, e1 24 32 25 32, e0 23 33 24 33, "
                     "f2 22 33 25 33 22 34 23 34 24 34 22 35 23 35, f1 25 34 24 35 25 35 23 36 24 36",
            "left": "E 17 25 17 26 16 25, W 18 25 18 26"},
    "623": {"front": "E 20 19 21 19 22 19 23 19 24 19 25 19 26 19 27 19 20 20 22 20 23 20 24 20 25 20 27 20 20 21 23 21 24 21 27 21 "
                     "21 22 22 22 23 22 24 22 25 22 26 22, G 21 20 21 21 22 21 26 20 26 21 25 21, b2 22 23 23 23 24 23 25 23, "
                     "E 24 37 24 38 24 39 24 40 24 41 24 42",
            "left": "E 14 18 15 18 16 18 17 18 14 19 16 19 17 19 14 20 17 20, G 15 19 15 20 16 20"},
    "678": {"front": "E 20 24 21 24 26 24 27 24 21 25 26 25, G 20 25 20 26 21 26 27 25 27 26 26 26, b2 19 25 19 26 22 24 22 25 22 26 23 24 23 25 23 26, "
                     "b1 19 27 20 27 21 27 22 27 23 27 20 28 21 28 22 28 23 28, a2 24 24 25 24 24 25 25 25 24 26 25 26 28 25 28 26 24 27 25 27 26 27 27 27, "
                     "a1 24 28 25 28 26 28 27 28 28 27",
            "left": "E 20 24 21 24 21 25, G 20 25 20 26 21 26, ~2 25 13 24 14 24 16 25 17 23 19 24 20 25 20, ~1 26 14 26 20 27 19 27 18 24 23 25 23 26 23"},
    "740": {"front": "E 20 23 21 23 26 23 27 23, G 21 24 22 24 22 25 25 24 26 24 25 25, R 23 24 24 24 21 25 26 25 23 25 24 25, a2 23 26 24 26",
            "left": "E 14 24 15 24 16 24, G 15 25, R 14 25 16 25 15 26"},
    "768": {"front": "E 20 26 21 26 26 26 27 26 20 27 22 27 25 27 27 27, W 21 27 26 27", "left": "E 11 25 12 25 13 25 11 26 13 26, W 12 26"},
    "801": {"front": "E 21 23 22 23 25 23 26 23, W 21 24 21 25 22 25 26 24 26 25 25 25, R 22 24 25 24", "left": "E 19 23 20 23, W 19 24 20 24 20 25, R 19 25"},
    "807": {"front": "a0 20 22 21 22 22 22 25 22 26 22 27 22, W 21 23 21 24 26 23 26 24, G 22 23 22 24 25 23 25 24, E 23 25 24 25",
            "left": "a0 14 21 15 21 16 21 17 21, G 15 22 15 23, W 16 22 16 23, c2 14 24 15 24"},
    "952": {"front": "E 12 25 13 25 13 26 14 26 19 25 18 25 18 26 17 26 28 26 29 26 29 27 30 27 35 26 34 26 34 27 33 27, c3 12 24, e2 29 28",
            "left": "E 15 27 16 27 17 27 16 28 17 28"},
    "970": {"front": "G 21 26 21 27 26 26 26 27, E 20 25 21 25 26 25 27 25"},
    "978": {"front": "^2 22 32 23 32 24 32 25 32 22 33 23 33 24 33 25 33, ^1 22 34 23 34 24 34 25 34 21 34 26 34, W 20 32 20 33 27 32 27 33, E 21 32 21 33 26 32 26 33", "left": "E 14 32 14 33 15 33 17 37 18 37, W 15 32"},
    "998": {"front": "E 20 20 21 20 26 20 27 20 22 21 25 21, G 21 21 26 21, a0 23 23 24 23 21 24 22 24 23 24 24 24 25 24 26 24, W 22 25 25 25, "
                     "b2 23 34 24 34 22 35 25 35 23 36 24 36", "left": "E 13 18 14 18 15 18 15 19, G 14 19, a0 10 22 11 22 12 22 13 23 14 23 15 23"},
}
for n, k in (("978_droopy", "978"), ("978_stretchy", "978")):
    FACES[n] = FACES[k]


def touch(name):
    def f(o, view, step):
        t = not os.environ.get('RAW') and FACES.get(name, {}).get("left" if view == "right" else view, "")
        for part in t.split(", ") if t else ():
            k, *q = part.split(); q = list(map(int, q))
            for x, y in zip(q[::2], q[1::2]):
                x = 47 - x if view == "right" else x
                if (x, y) in o:
                    c = o[x, y][0] if k[0] == "~" else o[20, 31][0] if k[0] == "^" else k[0]
                    o[x, y] = (c, int(k[1:] or 2))
    return f


def unpack(num):
    def f(folder):
        z = glob.glob(ZIPS + f"*#0{num} Mega*.zip")[0]
        zipfile.ZipFile(z).extractall(folder)
        if num == "978":                       # (the roe's colour is the game's own light, not in its picture)
            for p in glob.glob(folder + "/*body_f*alb (Composite).png"):
                Image.new("RGB", (8, 8), (255, 48, 0)).save(p)
    return f


if __name__ == "__main__":
    A = sys.argv[1:]; opt = lambda k: A.pop(A.index(k) + 1) if k in A else None
    out, keep = opt("--out"), opt("--keep"); names = [a for a in A if a[0] != "-"] or list(MEGAS)
    for n in names:
        make(n + "_mega", None, "za_shoot.py", 48, dict(MEGAS[n], **extra(*EYES.get(n, ()))), [out or os.path.join(os.path.dirname(os.path.abspath(__file__)),
             "../../assets/graphics/dungeon/followers")] + ([f"{keep}/{n}"] if keep else []), unpack=unpack(n[:3]), touch=touch(n), jump=1.2, same=3.4)
