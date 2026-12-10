"""Zisu's walking sheet (12-01, Jordan: "give 16 red hair and a large ponytail for zisu"): sheet 16 of his DeviantArt
saves in sources/hisui (dm1uv51-302f..., a young woman in orange) with her hair turned red and a big ponytail drawn on
- behind her head when she faces left or right, down her back when she faces away (hidden when she faces you). Writes
assets/graphics/dungeon/characters/hisui/hi_zisu.png (the 64 px cells kept). Run by dev/builders/hisui_people.py.

    python dev/builders/hisui_zisu.py
"""
import glob
import os
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
# the sheet's hair colours -> reds (light to dark), the outline kept black; its blush (172, 104, 95) stays
HAIR = {(132, 83, 86): (214, 62, 50), (120, 64, 64): (182, 44, 40),
        (90, 65, 57): (140, 32, 30), (57, 41, 41): (92, 20, 22)}
RED = ((244, 112, 84), (214, 62, 50), (140, 32, 30))
OUT = (0, 0, 0, 255)


def _src():
    d = GAME
    for _ in range(8):
        hits = glob.glob(os.path.join(d, "sources", "hisui", "dm1uv51-302f*.png"))
        if hits:
            return hits[0]
        d = os.path.dirname(d)
    raise SystemExit("sources/hisui/dm1uv51-302f*.png not found")


def _hair_box(cell):
    px = cell.load()
    pts = [(x, y) for y in range(40) for x in range(64) if px[x, y][3] and tuple(px[x, y][:3]) in HAIR]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    top = min(ys)
    top_xs = [x for x, y in pts if y <= top + 1]
    return min(xs), max(xs), top, max(ys), sum(top_xs) / len(top_xs)


def _tail(draw, pts):
    draw.polygon(pts, fill=RED[1] + (255,), outline=OUT)


def zisu(out):
    sheet = Image.open(_src()).convert("RGBA")
    orig = sheet.copy()
    px = sheet.load()
    for y in range(sheet.height):          # red hair
        for x in range(sheet.width):
            c = px[x, y]
            if c[3] and y % 64 < 40 and tuple(c[:3]) in HAIR:
                px[x, y] = HAIR[tuple(c[:3])] + (c[3],)
    res = Image.new("RGBA", sheet.size)
    for row in range(4):                   # rows: down, left, right, up
        for col in range(4):
            box = (col * 64, row * 64, col * 64 + 64, row * 64 + 64)
            cell = sheet.crop(box)
            x0, x1, top, bot, bx = _hair_box(orig.crop(box))
            back = Image.new("RGBA", (64, 64))
            front = Image.new("RGBA", (64, 64))
            if row == 1:                   # facing left: the tail streams out behind, to the right
                d = ImageDraw.Draw(back)
                _tail(d, [(bx - 1, top + 1), (bx + 8, top + 2), (x1 + 8, top + 9), (x1 + 9, top + 20), (x1 + 6, top + 29),
                          (x1 + 2, top + 24), (x1 + 1, top + 12), (bx + 1, top + 6)])
                d.line([(bx + 6, top + 4), (x1 + 6, top + 12), (x1 + 6, top + 24)], fill=RED[2] + (255,))
                d.line([(bx + 4, top + 3), (x1 + 4, top + 9)], fill=RED[0] + (255,))
            elif row == 2:                 # facing right: behind, to the left
                d = ImageDraw.Draw(back)
                _tail(d, [(bx + 1, top + 1), (bx - 8, top + 2), (x0 - 8, top + 9), (x0 - 9, top + 20), (x0 - 6, top + 29),
                          (x0 - 2, top + 24), (x0 - 1, top + 12), (bx - 1, top + 6)])
                d.line([(bx - 6, top + 4), (x0 - 6, top + 12), (x0 - 6, top + 24)], fill=RED[2] + (255,))
                d.line([(bx - 4, top + 3), (x0 - 4, top + 9)], fill=RED[0] + (255,))
            elif row == 3:                 # facing away: down her back, over her coat
                d = ImageDraw.Draw(front)
                c = round(bx)
                _tail(d, [(c - 3, top + 3), (c + 3, top + 3), (c + 6, top + 14), (c + 5, top + 30), (c + 2, top + 38),
                          (c - 2, top + 38), (c - 5, top + 30), (c - 6, top + 14)])
                d.line([(c + 3, top + 8), (c + 3, top + 34)], fill=RED[2] + (255,))
                d.line([(c - 2, top + 6), (c - 3, top + 26)], fill=RED[0] + (255,))
                d.rectangle([c - 3, top + 3, c + 3, top + 4], fill=(240, 200, 90, 255))   # (the tie)
            # (facing you: the tail hangs behind her, out of sight)
            merged = Image.alpha_composite(Image.alpha_composite(back, cell), front)
            res.paste(merged, box[:2])
    res.save(out)


if __name__ == "__main__":
    zisu(char_at(os.path.join(GAME, "assets", "graphics", "dungeon", "characters"), "hi_zisu.png"))
    print("hi_zisu.png written")
