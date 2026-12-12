"""Walking sheets drawn here for the Megas nobody had one for (Jordan 12-12; Mega Drampa's, the first, has its own builder).

One file a Mega in dev/builders/mega_walks/<dex>.txt, read top to bottom:
  <letter> <normal colour> [<shiny colour>]           an ink (the colours are its battle pictures')
  soft <letters> <normal> [<shiny>]                    the outline's lit side round these inks takes this dark colour, not black
  cell <size>                                          a bigger cell than 32 (a Mega with a long reach: Barbaracle's arms)
  lift <front|side|back> x0,y0,x1,y1 ... | x0,...      the parts that lift on step 2 | on step 4 (px of the cell)
  [front] [side] [back]                                the drawing, a letter a pixel, "." clear; its last line stands on the cell's foot.
                                                       A line ending in "|" is the left half and its middle column, mirrored.
The side looks STRAIGHT left (Jordan), never the menu icon's three-quarter pose; the right is it mirrored.
Run from the game folder: python dev/builders/draw_mega_walks.py [output folder] [dex ...]
"""
import os
import sys

from PIL import Image, ImageOps

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mega_walks")
OUT = "assets/graphics/dungeon/followers"


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def read(dex):
    inks, soft, lift, views, view, size = {}, [], {}, {}, None, 32
    with open(os.path.join(HERE, f"{dex}.txt"), encoding="utf-8") as f:
        lines = f.read().split("\n")
    for line in lines:
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        if line[0] == "[":
            view = line.strip("[]")
            views[view] = []
        elif view:
            views[view].append(line[:-1] + line[:-2][::-1] if line.endswith("|") else line)
        elif line.startswith("soft "):
            _, letters, *hexes = line.split()
            soft.append((set(letters), hexes[0], hexes[-1]))
        elif line.startswith("cell "):
            size = int(line.split()[1])
        elif line.startswith("lift "):
            _, name, boxes = line.split(" ", 2)
            lift[name] = [[tuple(map(int, b.split(","))) for b in half.split()] for half in boxes.split("|")]
        else:
            letter, *hexes = line.split()
            inks[letter] = (hexes[0], hexes[-1])
    return inks, soft, lift, views, size


def drawn(rows, inks, soft, which, size):
    """One view in its cell, in the normal (0) or shiny (1) colours."""
    wide = max(map(len, rows))
    assert wide <= size and len(rows) < size, (wide, len(rows))
    for y, row in enumerate(rows):
        assert len(row) == wide, f"line {y} is {len(row)} wide, not {wide}: {row}"
    x0, y0 = (size + 1 - wide) // 2, size - 1 - len(rows)
    cell = {(x + x0, y + y0): c for y, row in enumerate(rows) for x, c in enumerate(row) if c != "."}
    im = Image.new("RGBA", (size, size))
    for (x, y), c in cell.items():
        colour = inks[c][which]
        if c == "#" and y < size - 6 and cell.get((x, y - 1), "#") == "#" and (x, y + 1) in cell:   # (the ground's edge stays black)
            near = {cell.get(p, "#") for p in ((x + 1, y), (x - 1, y), (x, y + 1))} - {"#"}
            colour = next((s[1 + which] for s in soft if near and near <= s[0]), colour)
        im.putpixel((x, y), rgb(colour))
    return im


def steps(im, lift):
    """Standing, down a pixel with some parts lifted, standing, down with the others lifted."""
    out = []
    for boxes in ((), lift[0], (), lift[1]):
        cell = im.copy()
        for box in boxes:
            part = cell.crop(box)
            cell.paste((0, 0, 0, 0), box)
            cell.alpha_composite(part, (box[0], box[1] - 1))
        if boxes:
            low = Image.new("RGBA", im.size)
            low.paste(cell, (0, 1))
            cell = low
        out.append(cell)
    return out


def sheet(dex, which):
    inks, soft, lift, views, size = read(dex)
    front, left, back = (steps(drawn(views[v], inks, soft, which, size), lift[v]) for v in ("front", "side", "back"))
    out = Image.new("RGBA", (size * 4, size * 4))
    for r, row in enumerate((front, left, [ImageOps.mirror(c) for c in left], back)):
        for c, cell in enumerate(row):
            out.paste(cell, (c * size, r * size))
    return out.resize((size * 8, size * 8), Image.NEAREST)


def main():
    args = sys.argv[1:]
    out = args.pop(0) if args and not args[0].isdigit() else OUT
    os.makedirs(os.path.join(out, "shiny"), exist_ok=True)
    for dex in args or sorted((f[:-4] for f in os.listdir(HERE) if f.endswith(".txt")), key=int):
        sheet(dex, 0).save(os.path.join(out, f"{dex}_mega.png"))
        sheet(dex, 1).save(os.path.join(out, "shiny", f"{dex}_mega.png"))
        print(f"{dex}: normal and shiny")


if __name__ == "__main__":
    main()
