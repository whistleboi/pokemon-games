"""Mega Drampa's walking sheet, drawn here (Jordan 12-12): nobody had one.

In the style of its 30 x 30 menu icon (the Generation 9 Pack's, sent by Jordan), which is our walking size, with its battle
picture's colours; the icon itself looks three-quarters on, so the side view is its own drawing, looking straight left (Jordan), and the right is it mirrored.
Front and back are drawn half a side each (the 14th column is the middle; a line of 27 is a whole one). Four steps: a bob,
the paws by turns. The shiny's colours are its battle picture's.
Run from the game folder: python dev/builders/draw_mega_drampa_walk.py [output folder]
"""
import os
import sys

from PIL import Image, ImageOps

OUT = "assets/graphics/dungeon/followers"
COLOURS = {"#": "101010", "k": "343641", "a": "4d5667", "b": "677792", "c": "6f7fb0", "d": "fbfdf6", "e": "3cc49a", "f": "96a9d3",
           "n": "bccbec", "g": "288a63", "h": "afbcba", "i": "f3d62c", "m": "f179c8"}
SHINY = {"3cc49a": "fad400", "288a63": "ca961a", "f3d62c": "2a2d1c", "fbfdf6": "fffca0", "afbcba": "e8d174", "0e5431": "7a4c10"}
SOFT = (("cfn", "3c4668"), ("eg", "0e5431"))   # (an outline's lit side takes the dark of what it goes round: clouds and hair, green)
CLAWS_Y = 25   # (from here down white is claws: white in the shiny too)

HAIR = """
..........##..
.........#cc#.
.....##..#cc#.
.....#c#.#cbk#
.....#cc##cbka
......#cbkcbka
......#kbbkbab
"""
FRONT = """
...##.#kabbaba
..#dd##kaabkab
..#d##kiaabkab
..#d#gkiiaakaa
...#ddd#giikak
...##dddgmiaeg
....#ddhgmmeee
.....#hdd#eeee
......#hdeekee
.......#hgeeee
.......##hdddd
....##..###hkk
..##ff##gd#kak
.#fnnff#dh##kb
.#fnccfkadd#k#
.#fcfcfkbahd##
.#cfffckbbabhd
..#ccc#kabbabb
.#kaak#kkabbab
#kabak#akkkabk
#abbak#abbkkkk
#dhd###hdhd##k
.###..#####.##
"""
SIDE = """
.............##................
............#cc#..##...........
........##..#cc#.#cc#..........
.......#cc#.#cbk##cb#..........
.......#cbk##cbk#cbk#.##.......
........#cbkacbkacbk##cc#......
.##.....#kabbabbabbakcbk#......
#dd#...#kabbkabbkabbakk#.......
#d#....#iabkabbbakabkk#........
#d#...#giiakabbakkabak#........
#dd###eegiiakahddakbk#.........
.#ddeeeeegmmikahdddd##.........
..#dekeeeemmgghdddddd#.........
..#eeeeeeeeegghhddd##..........
..#geeeeedddhhggh##............
...#hdddddh##hgg#..............
....###kk##..#dgg#...###.......
......#ak#...#dgeg#.#ffc#.##...
......#k#...#hdgeg##fnnfc#cf#..
.......#....#ddgeg#fnccffcf#...
........#.#kdddgeekfnfcfck#....
.......#abkahdhgeekcffffckk#...
.......#bbbakhkakegkccckkfnfc#.
.......#abbbakaabkegkkakfnccfc#
......#kabbbakaabbakaakkfncffc#
.....#abkabbakkabfffckakcffffc#
....#abbak#kkkakfnnffck#kcccck#
....#hdhak##kkkkfnccfck#ahak#..
.....#####.#####cffffc##hd##...
................######.####....
"""
BACK = """
......#kbbakbb
...##.#kbbakbb
..#d##.#abkabb
..#dd##gkakaab
...#ddd#gkakag
....##hd#gkgee
......###ggeee
.........#geee
.........#geee
....##...#geee
..##ff##.#ggee
.#fnnff##kgeee
.#fnccff#kgeee
#fncffcffkagee
#ffcnfcffkbgge
#cffccffckabge
.#ccffcc#kkabg
.#kaaak###fffffff###kaaak#.
..#abak#fnnnnnnnnff#kaba#..
.#abbk#fnnccccccnnff#kbba#.
.#hdak#fncffffffcnfc#kadh#.
..###..#fcfccccfcff#..###..
........###########........
"""
# The paws that lift on step 2 and on step 4: (x0, y0, x1, y1) in the 32 x 32 cell
PAWS = {"front": (((2, 25, 8, 30), (18, 28, 23, 31)), ((23, 25, 29, 30), (8, 28, 13, 31))),
        "side": (((5, 27, 11, 30), (24, 28, 30, 31)), ((17, 27, 23, 31),)),
        "back": (((2, 25, 8, 30),), ((23, 25, 29, 30),))}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def drawn(text, x0=2):
    lines = text.strip("\n").split("\n")
    im = Image.new("RGBA", (32, 32))
    for y, row in enumerate(lines):
        row = row + row[:13][::-1] if len(row) == 14 else row
        assert len(row) in (27, 31), (y, row)
        for x, c in enumerate(row):
            if c != ".":
                im.putpixel((x + x0, y + 31 - len(lines)), rgb(COLOURS[c]) + (255,))
    return softened(im)


def softened(im):
    names = {rgb(h): c for c, h in COLOURS.items()}
    out = im.copy()

    def at(x, y):
        p = im.getpixel((x, y)) if 0 <= x < 32 and 0 <= y < 32 else (0, 0, 0, 0)
        return names[p[:3]] if p[3] else "."
    for y in range(26):   # (the ground's edge stays black)
        for x in range(32):
            if at(x, y) != "#" or at(x, y - 1) not in ".#":
                continue
            near = {at(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1))} - {".", "#"}
            for inks, dark in SOFT:
                if near and near <= set(inks) and at(x, y + 1) != ".":
                    out.putpixel((x, y), rgb(dark) + (255,))
    return out


def steps(im, paws):
    """Standing, down with some paws up, standing, down with the others up."""
    out = []
    for lift in ((), paws[0], (), paws[1]):
        cell = im.copy()
        for box in lift:
            paw = cell.crop(box)
            cell.paste((0, 0, 0, 0), box)
            cell.alpha_composite(paw, (box[0], box[1] - 1))
        if lift:
            low = Image.new("RGBA", (32, 32))
            low.paste(cell, (0, 1))
            cell = low
        out.append(cell)
    return out


def shiny(im):
    table = {rgb(a): rgb(b) for a, b in SHINY.items()}
    im = im.copy()
    for y in range(32):
        for x in range(32):
            p = im.getpixel((x, y))
            if p[3] and p[:3] in table and not (y >= CLAWS_Y and p[0] > 170 and p[2] > 170):
                im.putpixel((x, y), table[p[:3]] + (255,))
    return im


def sheet(look):
    left = steps(look(drawn(SIDE, 1)), PAWS["side"])
    rows = (steps(look(drawn(HAIR + FRONT.lstrip())), PAWS["front"]), left, [ImageOps.mirror(c) for c in left], steps(look(drawn(HAIR + BACK.lstrip())), PAWS["back"]))
    out = Image.new("RGBA", (128, 128))
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            out.paste(cell, (c * 32, r * 32))
    return out.resize((256, 256), Image.NEAREST)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(os.path.join(out, "shiny"), exist_ok=True)
    sheet(lambda im: im).save(os.path.join(out, "780_mega.png"))
    sheet(shiny).save(os.path.join(out, "shiny", "780_mega.png"))
    print("Mega Drampa: normal and shiny")


if __name__ == "__main__":
    main()
