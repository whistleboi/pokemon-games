"""Faces drawn by hand on the g5_ sheets whose Gemini original lost its eyes in the cut to 32x48 (Jordan 12-12: "the
faces seem to be a big miss for people and followers"). gemini_gen5.py calls touch() after each cut;
python dev/builders/gemini_faces.py [names] does it to the sheets as they stand (safe to run again).

FACES: sheet -> {"front": (x, y, rows), "left": (x, y, rows)} on each way's first frame; "left" is mirrored for the right.
A letter is a colour of INKS (y, z: shades of the sheet to keep), "." leaves the pixel. The other steps get the same face where
their head is (the shift that fits the head round the face best)."""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
FW, FH = 32, 48

INKS = {
    "eri": {"a": "17181a", "d": "3f6c94", "f": "58a0b8", "h": "90d0d8", "P": "fef1e6", "Q": "e88894"},
    "mela": {"a": "1e2338", "b": "221614", "d": "5f302b", "l": "ca4944", "n": "f2d8c4", "k": "b86358", "W": "f4f4f4", "B": "3c74a4", "y": "ffe4ad"},
    "ortega": {"a": "341f22", "g": "8b7d85", "S": "fbd0b4", "T": "d49c84", "W": "fff8f0", "A": "2a2030", "y": "f3c3d3", "z": "d39fae"},
    "giacomo": {"a": "131417", "n": "f6d2ac", "p": "fff1c9", "l": "cba888", "W": "fcfcfc"},
    "rr_ghetsis": {"a": "0e1022", "g": "6f6771", "o": "f6e8d6", "f": "4e6258", "h": "95886c", "i": "9cb29c", "m": "d5ebce", "R": "c42c3c", "W": "faf8fd"},
    "ryuki": {"a": "000000", "c": "3c3b3b", "p": "f7f1d1", "o": "efb17b", "f": "8e5d46", "W": "ffffff"},
    "james": {"a": "15161b", "b": "343f45", "f": "595c9f", "h": "7e80c5", "p": "fccaab", "l": "c39078", "W": "ffffff", "G": "2c9c54"},
}
FACES = {
    "eri": {"front": (11, 26, ["ahhhhhhhha", "aafhhhhfaa", "adaahhaada", "adPahhaPda", "adQPhhPQda", "affhffhffa", ".afPPPPfa.", "..aPPPPa.."]),
            "left": (8, 25, ["ahhhfda", "ahhhfda", "ahhhada", "adaaada", "adPQdda", "afQPdda", "affffda", "aPPfdda", ".aPPaa."])},
    "mela": {"front": (11, 28, ["dddllllddd", "daadlldaad", "dWBannaBWd", "dWBnnnnBWd", "lnnnnnnnnl", ".dnnkknnd."]),
             "left": (9, 29, ["bdaadl", "bnBWnl", "bnBWnd", "annnnn", ".bnnnk"])},
    "ortega": {"front": (10, 27, ["aTaaaaaaaaaTa", "aSTWASSSAWTSa", "aTTWASSSAWTTa", ".aTSSSSSSSTa.", "..aSSTTTSSa..", "...aTSSSTa..."]),
               "left": (10, 27, ["aaaaaaaa", "aSASSSTSgg", "aSASSSTTgg", "aSSSSSSTga", ".aSSSSSTa.", "..aTSSTa.."])},
    "giacomo": {"front": (12, 29, ["aaannnaaa", "pWannnaWp", "pWannnaWp", "nnnnnnnnn", "lnnnlnnnl"]),
                "left": (9, 29, ["anaann", "anaWnl", "anaWnn", "annnnn", ".annln"])},
    "rr_ghetsis": {"front": (12, 26, ["ioooooooi", "gggggofff", "gWWWgoRWo", "gWRRgoRWo", "ggggooooa", "aoohhhooa"]),
                   "left": (10, 26, ["aoooomm", "afffoim", "aoRWooi", "aoRWooo", "oooooog", ".aohoog"])},
    "ryuki": {"front": (11, 29, ["paappppaap", "pWaopooaWp", "cWaooooaWc", ".cooffooc."]),
              "left": (10, 29, ["ppaapcc", "poaWoof", "coaWooo", ".coooof"])},
    "james": {"front": (12, 25, ["hhpfhphh", "faappaaf", "pWGppGWp", "appppppa", ".apllpa."]),
              "left": (11, 25, ["ahphhh", "apaphh", "apGWpf", "appppf", ".bpplf"])},
}


def touch(path):
    """The sheet's face drawn on; True when it has one."""
    from PIL import Image
    n = os.path.basename(path)[3:-4]
    if n not in FACES:
        return False
    im = Image.open(path).convert("RGBA")
    src, px, ink = im.copy().load(), im.load(), INKS[n]
    for row, way in ((0, "front"), (1, "left"), (2, "left")):
        x0, y0, rows = FACES[n][way]
        face = {(x0 + i, y0 + j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c != "."}
        if row == 2:
            face = {(FW - 1 - x, y): c for (x, y), c in face.items()}

        def at(r, k, x, y):
            return src[k * FW + x, r * FH + y] if 0 <= x < FW and 0 <= y < FH else (0, 0, 0, 0)

        def flip(x):
            return FW - 1 - x if row == 2 else x
        # the head round the face, from the way's first frame (the right's from the left's, mirrored)
        head = [(x, y) for y in range(14, y0 + len(rows) + 1) for x in range(FW) if (x, y) not in face]
        r0 = 1 if row == 2 else row
        for k in range(4):
            def miss(s):
                t = 0
                for x, y in head:
                    a, b = at(r0, 0, flip(x), y), at(row, k, x + s[0], y + s[1])
                    t += 500 if (a[3] > 0) != (b[3] > 0) else sum(abs(p - q) for p, q in zip(a[:3], b[:3])) if a[3] else 0
                return t
            dx, dy = min(((x, y) for x in range(-3, 4) for y in range(-3, 4)), key=lambda s: (miss(s), abs(s[0]) + abs(s[1])))
            for (x, y), c in face.items():
                px[k * FW + x + dx, row * FH + y + dy] = tuple(bytes.fromhex(ink[c])) + (255,)
    hold(im, {tuple(bytes.fromhex(c)) for c in ink.values()}).save(path)
    return True


def hold(im, mine, colours=16):
    """The sheet at 16 colours again: the cheapest shade (few pixels, close to another) joins its neighbour, never
    one of the face's own (gemini_gen5.palette would merge Ghetsis's red eye into the robe's brown)."""
    cnt = {c[:3]: n for n, c in im.getcolors(99999) if c[3]}
    to = {}
    while len(cnt) > colours:
        a, b = min(((a, b) for a in cnt if a not in mine for b in cnt if b != a),
                   key=lambda t: cnt[t[0]] * sum((x - y) ** 2 for x, y in zip(*t)))
        cnt[b] += cnt.pop(a)
        to = {k: b if v == a else v for k, v in to.items()}
        to[a] = b
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3]:
                px[x, y] = to.get(px[x, y][:3], px[x, y][:3]) + (255,)
    return im


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    for p in sorted(glob.glob(os.path.join(GAME, "assets/graphics/dungeon/characters/**/g5_*.png"), recursive=True)):
        if not sys.argv[1:] or os.path.basename(p)[3:-4] in sys.argv[1:]:
            if touch(p):
                print(os.path.basename(p))
