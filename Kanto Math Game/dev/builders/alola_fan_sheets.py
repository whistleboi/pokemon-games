"""Alola's people from other fan artists (12-01, Region Checklist "overworld sprites, no stand-ins"): the people
Zender1752's Sun / Moon sheets (alola_people.py) don't cover. Writes assets/dungeon/characters/al_<name>.png as the same
Essentials 4 x 4 sheets of 64 px cells (rows down, left, right, up; columns stand, step, stand, step).

Sources (credited in CREDITS.md; downloaded with Jordan's OK 12-01 into pokemon-games/sources/alola/fan_overworld):
  purplezaffre_nanu.png  PurpleZaffre, "Island Kahuna Nanu" - already an Essentials 4 x 4 sheet of 64 px cells: copied
  bigboykrow_faba.png    bigboykrow, "Pokemon SM Faba Overworld" - a JPEG 4 x 4 sheet in a green frame on white: the white
                         area inside the frame is the grid; each cell's white is cleared from its edges (JPEG noise
                         tolerated), the figure bottom-centred in its 64 px cell

    python dev/builders/alola_fan_sheets.py
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
SRC = None
for _up in range(8):
    _d = os.path.join(GAME, *([".."] * _up), "sources", "alola", "fan_overworld")
    if os.path.isdir(_d):
        SRC = os.path.normpath(_d)
        break
OUT = os.path.join(GAME, "assets", "dungeon", "characters")
CELL = 64


def _whiteish(c, tol=40):
    return c[0] > 255 - tol and c[1] > 255 - tol and c[2] > 255 - tol


def _clear_edges(cell):
    """Clear the white background reachable from the cell's edges (the figure's own whites inside stay)."""
    w, h = cell.get_size()
    seen, todo = set(), [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h):
            continue
        seen.add((x, y))
        if not _whiteish(cell.get_at((x, y))):
            continue
        cell.set_at((x, y), (0, 0, 0, 0))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return cell


def framed_grid(path):
    """A 4 x 4 sheet inside a coloured frame on white: the white box's bounds, cut into 16 cells."""
    img = pygame.image.load(path).convert_alpha()
    w, h = img.get_size()
    rows = [y for y in range(h) if sum(_whiteish(img.get_at((x, y))) for x in range(w)) > w // 2]
    cols = [x for x in range(w) if sum(_whiteish(img.get_at((x, y))) for y in range(h)) > h // 2]
    x0, x1, y0, y1 = min(cols), max(cols) + 1, min(rows), max(rows) + 1
    cw, ch = (x1 - x0) / 4.0, (y1 - y0) / 4.0
    sheet = pygame.Surface((CELL * 4, CELL * 4), pygame.SRCALPHA)
    for r in range(4):
        for c in range(4):
            box = pygame.Rect(int(x0 + c * cw), int(y0 + r * ch), int(cw), int(ch))
            cell = _clear_edges(img.subsurface(box).copy())
            bb = cell.get_bounding_rect()
            if bb.w and bb.h:
                fig = cell.subsurface(bb)
                if fig.get_height() > CELL - 2:
                    k = (CELL - 2) / fig.get_height()
                    fig = pygame.transform.scale(fig, (max(1, int(fig.get_width() * k)), CELL - 2))
                sheet.blit(fig, (c * CELL + (CELL - fig.get_width()) // 2, r * CELL + CELL - 4 - fig.get_height()))
    return sheet


def main():
    pygame.display.init()
    pygame.display.set_mode((1, 1))
    nanu = pygame.image.load(os.path.join(SRC, "purplezaffre_nanu.png")).convert_alpha()
    assert nanu.get_size() == (CELL * 4, CELL * 4)
    pygame.image.save(nanu, os.path.join(OUT, "al_nanu.png"))
    pygame.image.save(framed_grid(os.path.join(SRC, "bigboykrow_faba.png")), os.path.join(OUT, "al_faba.png"))
    print("al_nanu.png, al_faba.png")


if __name__ == "__main__":
    main()
