"""Orre's Colosseum villains walk in their own clothes (R5, 11-29): Zender1752's overworld sprites (DeviantArt, Gen 5 style;
Jordan downloaded them to sources/orre - credit in CREDITS.md) made into the game's walking sheets.

Each download is a preview picture: the sheet at its own size top left, and beside it the same 12 frames twice as big on a
green grid (rows: up, down, left, right; columns: standing, one step, the other). The big frames are cut from the grid, their
green taken out (the JPEG's background and grid colours, with its blur around the edges), and scaled down together so the
person is as tall as the game's own walking people (44 px of a 48 px cell); then laid out as Essentials' 4 x 4 sheet (rows:
down, left, right, up; columns: standing, step, standing, other step).

    assets/graphics/dungeon/characters/orre_z_<name>.png

Run from the game folder:  python dev/builders/orre_zender_sheets.py [<sources/orre folder>]"""
import glob
import os
import sys

import pygame
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__).split(os.sep + ".claude")[0])))), "sources", "orre")
if not os.path.isdir(SRC):
    SRC = r"C:\Users\Dad\Games\Python Games\pokemon-games\sources\orre"
OUT = os.path.join("assets", "graphics", "dungeon", "characters")
SHEETS = {   # our name: the download's file name part (the newer "overworld_sprite" versions where there are two)
    "ein": "ein_overworld_sprite", "dakim": "dakim_overworld_sprite", "gonzap": "gonzap_overworld_sprite",
    "miror_b": "mirror_b_overworld_sprite", "nascour": "nascour_overworld_sprite", "venus": "venus_overworld_sprite",
    "cipher_peon": "cipher_peon_m_ow_commission__by_zender1752_ddyksct", "cipher_peon_2": "cipher_peon_m_ow_commission__by_zender1752_ddykscy",
}
FIGURE_H = 44
CELL_H = 48


def is_green(c):
    """The preview's background: its greens (grid lines, cells, the dark surround), JPEG-blurred."""
    r, g, b = c.r, c.g, c.b
    return g > r + 18 and g > b + 14 and g > 55


def frames(img):
    w, h = img.get_size()
    y = h - 4   # (along the bottom the small sheet has ended: the first light cell is the big grid's left edge)
    x0 = next(x for x in range(w) if img.get_at((x, y)).g > 120 and is_green(img.get_at((x, y))))
    cw, ch = (w - x0) / 3, h / 4
    out = []
    for row in range(4):
        cells = []
        for col in range(3):
            r = pygame.Rect(int(x0 + col * cw) + 2, int(row * ch) + 2, int(cw) - 4, int(ch) - 4)
            cell = img.subsurface(r).copy().convert_alpha()
            for yy in range(cell.get_height()):
                for xx in range(cell.get_width()):
                    c = cell.get_at((xx, yy))
                    if is_green(c):
                        cell.set_at((xx, yy), (0, 0, 0, 0))
            cells.append(cell)
        out.append(cells)
    return out


def tidy(cell):
    """Lone specks of green fringe left by the JPEG: a pixel with fewer than two solid neighbours goes."""
    w, h = cell.get_size()
    drop = []
    for y in range(h):
        for x in range(w):
            if cell.get_at((x, y)).a and sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                              if 0 <= x + dx < w and 0 <= y + dy < h and cell.get_at((x + dx, y + dy)).a) < 2:
                drop.append((x, y))
    for t in drop:
        cell.set_at(t, (0, 0, 0, 0))
    return cell


def build(name, path):
    img = pygame.image.load(path).convert()
    rows = [[tidy(c) for c in r] for r in frames(img)]   # up, down, left, right
    boxes = [c.get_bounding_rect() for r in rows for c in r]
    tall = max(b.height for b in boxes)
    k = FIGURE_H / tall
    wide = max(b.width for b in boxes)
    cw = max(32, int(round(wide * k)) + 2)
    sheet = pygame.Surface((cw * 4, CELL_H * 4), pygame.SRCALPHA)
    order = [1, 2, 3, 0]          # Essentials rows: down, left, right, up
    cols = [0, 1, 0, 2]           # standing, step, standing, other step
    base = max(b.bottom for b in boxes)   # (the feet on one line for every frame)
    for ri, src_row in enumerate(order):
        for ci, src_col in enumerate(cols):
            c = rows[src_row][src_col]
            b = c.get_bounding_rect()
            part = c.subsurface(b).copy()
            part = pygame.transform.smoothscale(part, (max(1, round(b.width * k)), max(1, round(b.height * k))))
            for yy in range(part.get_height()):   # (smoothing leaves soft edges: alpha back to on/off, as pixel art)
                for xx in range(part.get_width()):
                    p = part.get_at((xx, yy))
                    part.set_at((xx, yy), (p.r, p.g, p.b, 255) if p.a >= 110 else (0, 0, 0, 0))
            cx = (cw - b.width * k) / 2 + (b.x - (c.get_width() - b.width) / 2) * k * 0   # (centred in its cell)
            x = ci * cw + int(round((cw - part.get_width()) / 2))
            y = ri * CELL_H + (CELL_H - 2) - int(round((base - b.top) * k))
            sheet.blit(part, (x, y))
    dst = char_at(OUT, f"orre_z_{name}.png")
    pygame.image.save(sheet, dst)
    return dst, sheet.get_size()


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    for name, part in SHEETS.items():
        hits = sorted(glob.glob(os.path.join(SRC, f"*{part}*")))
        if not hits:
            print("missing:", name)
            continue
        print(name, *build(name, hits[0]))


if __name__ == "__main__":
    main()
