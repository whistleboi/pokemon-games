"""Atticus's ninja suits for you (Paldea sign-off 12-15, Jordan: "a male and a female ninja suit that fit ALL player
characters"): one walking sheet each, hood and mask over the hair and face, so the same two fit all of you.

Scarlet itself has no ninja clothes (its Atticus sells replicas: Dragon Gloves, Aether Shoes...), so the look is Atticus's
own: hood, mask, wraps. Base: Black 2's Neo Team Plasma Grunts (b2_c293 the man, b2_c294 the woman: a fitted suit, gloves
and a mask already, real walking frames); the beret and hair are made a hood, with a tied headband, sash and leg wraps.

    python dev/builders/ninja_suits.py
Writes assets/graphics/dungeon/characters/paldea/g5_ninja_m.png and g5_ninja_f.png, and the riding pictures
assets/graphics/dungeon/rides/riders/g5_ninja_m.png / _f.png (+ their lines in riders.json).
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paldea_walkers import K, c, erase, frames, mirror_side, patch, recolour, save, sheet   # noqa: E402,F401

BASE = {"m": "b2_c293", "f": "b2_c294"}
PAL = {   # a / c / g the hood and suit dark, mid, light; M / N the mask; R / r / h the headband and sash; s / w the wraps
    "m": {"a": c(30, 34, 58), "c": c(50, 58, 94), "g": c(80, 92, 136), "M": c(66, 74, 106), "N": c(92, 102, 138),
          "R": c(140, 24, 32), "r": c(206, 46, 44), "h": c(244, 110, 88)},
    "f": {"a": c(58, 30, 66), "c": c(90, 48, 102), "g": c(134, 80, 146), "M": c(104, 66, 118), "N": c(138, 98, 150),
          "R": c(176, 56, 92), "r": c(236, 104, 138), "h": c(255, 176, 194)},
}
COMMON = {"s": c(150, 150, 166), "w": c(206, 206, 218), "n": c(255, 255, 255), "j": c(168, 176, 196), "J": c(112, 118, 140),
          "k": c(213, 156, 115), "m": c(255, 213, 189), "b": c(74, 44, 36)}

X0 = 3   # (the drawn rows start at this column)

# ---- the heads: the rows from the frame's top to the neck, whole ('.' clears, '#' black)
DOME = ["..........######...........", "........##cccccc##.........", ".......#ccggggggcc#........", "......#cccggggggccc#.......",
        ".....#cccccccccccccc#......", "....#aaccccccccccccaa#....."]
SIDE_DOME = ["..........#####............", "........##ccccc##..........", ".......#cggggccccc#........", "......#cgggggcccccc#.......",
             ".....#cccccccccccccc#......", ".....#ccccccccccccca#......"]
HEADS = {
    "m": {0: DOME + [          # (a headband with a metal plate)
        "....#RrrrjnnnnnnjrrrR#.....", "....#RRrrJjjjjjjJrrRR#.....", "....#aaaaaaaaaaaaaaaa#.....", "....#aaakkkkkkkkkkaaa#.....",
        "....#aaakmmmmmmmmkaaa#.....", ".....#aaknbbmmbbnkaa#......", "......#amn#mmmm#nma#.......", ".......#MMNNNNNNMM#........",
        ".......#MNNNNNNNNM#........", "........##MMMMMM##........."],
        1: SIDE_DOME + [
        ".....#nnjrrrrrrrrrrRrr#....", ".....#jjJRRRRRRRRRRRrhr#...", "......#aaaaaaaaaaaaa#Rrr#..", "......#kkkaaaaaaaaaa##Rrr#.",
        "......#mmmkaaaaaaaa#..#rR#.", "......#mbbnkaaaaaaa#...##..", "......#mm#nmaaaaaa#........", "......#MMMMMMaaaaa#........",
        "......#NNNNNNMaaa#.........", ".......#NNNMMaaa#.........."],
        3: DOME + [
        "....#RrrrrrrhhrrrrrrR#.....", "....#RRRRRRrrrrRRRRRR#.....", "....#aaaaa#rhhr#aaaaa#.....", "....#aaaa#rr##rr#aaaa#.....",
        "....#aaa#rr#aa#rr#aaa#.....", ".....#aa#Rr#aa#rR#aa#......", "......#aa##aaaa##aa#.......", ".......#aaaaaaaaaa#........",
        ".......##aaaaaaaa##........", "........##aaaaaa##........."]},
    "f": {0: DOME + [          # (a ribbon of a headband, a bow behind)
        "....#RrrrhhhhhhhhrrrR#.....", "....#RRrrrrrrrrrrrrRR#.....", "....#aaaaaaaaaaaaaaaa#.....", "....#aaakkkkkkkkkkaaa#.....",
        "....#aakmmmmmmmmmmkaa#.....", "....#aaabn#mmmm#nbaaa#.....", "....#aaamnbmmmmbnmaaa#.....", ".....#aaMMNNNNNNMMaa#......",
        ".....#aaaMNNNNNNMaaa#......", "......##aaMMMMMMaa##......."],
        1: SIDE_DOME + [
        ".....#hhrrrrrrrrrrrRrr#....", ".....#rrRRRRRRRRRRRRrhr#...", "......#aaaaaaaaaaaaa#Rrr#..", "......#kkkaaaaaaaaaa##Rrr#.",
        "......#mmmmkaaaaaaa#..#rr#.", "......#mm#nbaaaaaaa#..#rR#.", "......#mmbnmaaaaaa#....##..", "......#MMMMMMaaaaa#........",
        ".......#NNNNMaaaa#.........", "........#MMMaaaa#.........."],
        3: DOME + [
        "....#RrrrrrrhhrrrrrrR#.....", "....#RRRRRRrrrrRRRRRR#.....", "....#aa#rhr#rr#rhr#aa#.....", "....#aaa#rR#RR#Rr#aaa#.....",
        "....#aaaa##rrrr##aaaa#.....", "....#aaaa#rr##rr#aaaa#.....", ".....#aaa#Rr##rR#aaa#......", ".....#aaaa##aa##aaaa#......",
        "......#aaaaaaaaaaaa#.......", ".......##aaaaaaaa##........"]},
}
NECK = 16   # (rows of head; the body starts under them)
DARK, MID, LIGHT, PALE, BADGE = (41, 41, 41), (65, 65, 65), (115, 115, 115), (156, 156, 156), (0, 148, 189)


def head(fr, rows, pal):
    for dy, text in enumerate(rows):
        assert len(text) == 27, (dy, text)
        for x in range(32):
            ch = text[x - X0] if X0 <= x < X0 + 27 else "."
            fr.set(x, fr.top0 + dy, K if ch == "#" else (0, 0, 0, 0) if ch == "." else pal[ch])


def body(fr, pal):
    """The suit under the neck: the grunt's greys in the suit's colours, a sash, wraps round the shins and wrists."""
    top, low = fr.top0, fr.bottom
    hair = {(123, 32, 0): pal["a"], (164, 57, 16): pal["a"], (205, 74, 24): pal["a"], (238, 90, 32): pal["a"], (123, 74, 49): pal["a"]}
    under = lambda x, y, dy: y >= top + NECK
    wrist = [(x, y) for x, y, p in fr.cells() if y in (top + 19, top + 20) and p[:3] in (LIGHT, MID)
             and fr.r != 1 and (x <= 10 or x >= 21)]
    sash = []
    for y in (top + 21, top + 22):
        runs, run = [], []
        for x in range(33):
            if x < 32 and fr.opaque(x, y) and fr.get(x, y)[:3] in (DARK, MID, LIGHT):
                run.append(x)
            elif run:
                runs.append(run); run = []
        runs = [r for r in runs if len(r) >= 3]
        if runs:
            r = min(runs, key=lambda r: r[0] if fr.r == 1 else abs(sum(r) / len(r) - 15.5))
            sash.append((y, r))
    recolour(fr, dict(hair) | ({DARK: pal["a"], MID: pal["c"], LIGHT: pal["g"], PALE: pal["g"], BADGE: pal["c"]}),
             lambda x, y, dy: under(x, y, dy) and y < top + 22)
    recolour(fr, dict(hair) | ({DARK: pal["a"], MID: pal["a"], LIGHT: pal["c"], PALE: pal["c"], BADGE: pal["c"]}),
             lambda x, y, dy: y >= top + 22)
    for x, y in wrist:
        fr.set(x, y, pal["s"])
    for x, y, p in list(fr.cells()):   # (the shins)
        if y in (low - 3, low - 2) and p in (pal["a"], pal["c"]):
            fr.set(x, y, pal["w" if y == low - 3 else "s"])
    for x, y, p in list(fr.cells()):   # (boots and wraps outlined: the grunt's dark feet were their own edge)
        if y >= low - 4 and any(not fr.opaque(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1))):
            fr.set(x, y, K)
    for k, (y, r) in enumerate(sash[:1]):
        for x in r:
            fr.set(x, y, pal["R" if x in (r[0], r[-1]) else "r"])


def build(who):
    im = sheet(BASE[who])
    pal = dict(COMMON, **PAL[who])
    for fr in frames(im):
        if fr.r == 2:
            continue
        fr.top0 = fr.top
        body(fr, pal)
        head(fr, HEADS[who][fr.r], pal)
    mirror_side(im)
    return im


# ---- riding: the suit's head on Nate's sitting body (draw_riders.py's picture of him), his clothes in the suit's colours
RIDERS = os.path.join("assets", "graphics", "dungeon", "rides", "riders")
SIT_TOP = (24, 22, 22)   # (the head's top row in the down, left and up pictures)
NATE = {(41, 41, 82): "a", (32, 65, 131): "a", (57, 90, 205): "c", (189, 197, 213): "g", (255, 255, 255): "g", (156, 156, 156): "c",
        (213, 156, 115): "c", (255, 213, 189): "g", (148, 49, 32): "s", (189, 74, 41): "s", (238, 115, 65): "w",
        (57, 32, 32): "a", (82, 65, 49): "a", (115, 98, 65): "a"}


class Cell:
    """A 32 x 48 riding picture with Frame's set / get."""

    def __init__(self, im, k, top0):
        self.im, self.px, self.ox, self.top0 = im, im.load(), k * 32, top0

    def get(self, x, y):
        return self.px[self.ox + x, y] if 0 <= x < 32 and 0 <= y < 48 else (0, 0, 0, 0)

    def set(self, x, y, p):
        if 0 <= x < 32 and 0 <= y < 48:
            self.px[self.ox + x, y] = p


def rider(who, walk):
    """The riding picture (down, left, up) and its riders.json line."""
    from PIL import Image
    im = Image.open(os.path.join(RIDERS, "nate.png")).convert("RGBA")
    pal = dict(COMMON, **PAL[who])
    tall = []
    for k, row in enumerate((0, 1, 3)):
        fr = Cell(im, k, SIT_TOP[k])
        neck = fr.top0 + NECK
        keep = {(x, y): fr.get(x, y) for x in range(32) for y in range(neck, 48) if fr.get(x, y)[3]}
        for x in range(32):
            for y in range(48):
                fr.set(x, y, (0, 0, 0, 0))
        head(fr, HEADS[who][row], pal)
        for (x, y), p in keep.items():
            fr.set(x, y, pal[NATE[p[:3]]] if p[:3] in NATE else p)
        box = walk.crop((0, row * 48, 32, row * 48 + 48)).getbbox()
        tall.append(box[3] - box[1])
    mid = lambda b: (b[0] + b[2]) / 2
    cell = lambda k: im.crop((k * 32, 0, k * 32 + 32, 48))
    return im, {"tall": tall, "chin": 8, "mid": [mid(cell(0).getbbox()), mid(cell(1).crop((0, 39, 32, 42)).getbbox()), mid(cell(2).getbbox())]}


def main():
    path = os.path.join(RIDERS, "riders.json")
    with open(path, encoding="utf-8") as f:
        info = json.load(f)
    for who in BASE:
        walk = build(who)
        print(save(walk, "ninja_" + who))
        im, info["g5_ninja_" + who] = rider(who, walk)
        im.save(os.path.join(RIDERS, "g5_ninja_%s.png" % who))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
