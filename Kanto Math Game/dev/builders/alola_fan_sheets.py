"""Alola's people from other fan artists (12-01, Region Checklist "overworld sprites, no stand-ins"): the people
Zender1752's Sun / Moon sheets (alola_people.py) don't cover. Writes assets/graphics/dungeon/characters/al_<name>.png as the same
Essentials 4 x 4 sheets of 64 px cells (rows down, left, right, up; columns stand, step, stand, step).

Sources (credited in CREDITS.md; downloaded with Jordan's OK 12-01 into pokemon-games/sources/alola/fan_overworld):
  purplezaffre_nanu.png  PurpleZaffre, "Island Kahuna Nanu" - already an Essentials 4 x 4 sheet of 64 px cells: copied
  bigboykrow_faba.png    bigboykrow, "Pokemon SM Faba Overworld" - a JPEG 4 x 4 sheet in a green frame on white: the white
                         area inside the frame is the grid; each cell's white is cleared from its edges (JPEG noise
                         tolerated), the figure bottom-centred in its 64 px cell
  shiningstar5022_sm_overworlds_v2.png  ShiningStar5022's recolours of Silentninja's, Previous for TSR's and Furs the
                         Fox's DS-style sheets ("Pokemon Sun and Moon Custom Overworld Sprites V2", DeviantArt; Jordan saved it
                         12-01): Hapu, Kahili, Molayne, Anabel. Each person is a row of 6-7 small frames - front, back, facing
                         left, front step, back step, left step(s) - doubled (nearest) into the 4 x 4: right is left mirrored,
                         the second step of front / back their first mirrored
  (Dexio and Sina: Kalos's own kx_dexio / kx_sina, from Taiga's Trainer Collection.)
  maicerochico_looker_platinum.png  maicerochico, "Platinum Looker Overworld Sprites (Ripped)" (DeviantArt; "free for
                         public use, no credit needed"; Jordan sent it 12-01): already a 4 x 4 of 64 px cells - copied
  mid117_ultra_recon_squad.png  mid117, "[COM] PKMN USUM - UltraReconSquad OverworldSprites" (DeviantArt, a commission
                         from bigboykrow; "Give Credit If Used"; Jordan sent it 12-01): four blocks of 3 x 4 frames in
                         21 x 29 cells on white - Dulse, Zossie (her ginger braid), Phyco, Soliera (her light blue, as
                         mid117's own Soliera sheet) - each frame's white cleared, doubled; the middle frame standing

    python dev/builders/alola_fan_sheets.py
"""
import os
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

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
OUT = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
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


# ShiningStar5022's sheet: each person's frame boxes (x0, y0, x1, y1), in its order: front, back, left, front step,
# back step, left step [, left step 2]
DS_ROWS = {
    "al_hapu": [(479, 120, 494, 139), (498, 120, 513, 139), (519, 120, 532, 139), (534, 120, 549, 139), (551, 120, 566, 139),
                (571, 120, 583, 139), (588, 120, 600, 139)],
    "al_kahili": [(15, 400, 28, 424), (30, 400, 43, 424), (45, 400, 58, 424), (60, 400, 73, 424), (75, 400, 88, 424),
                  (90, 400, 104, 424)],
    "al_molayne": [(14, 491, 27, 510), (29, 491, 42, 510), (44, 491, 55, 510), (57, 491, 71, 510), (73, 491, 86, 510),
                   (88, 491, 99, 510), (101, 491, 112, 510)],
    "al_anabel": [(14, 462, 27, 480), (32, 462, 45, 480), (51, 462, 66, 480), (70, 462, 85, 480), (89, 462, 102, 480),
                  (106, 462, 121, 480)],
}


def ds_row(img, boxes):
    """A DS-style row of frames (see DS_ROWS) as an Essentials 4 x 4: rows down, left, right, up; columns stand, step,
    stand, step. Each frame doubled, bottom-centred in its cell."""
    fr = []
    for x0, y0, x1, y1 in boxes:
        f = img.subsurface(pygame.Rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1)).copy()
        fr.append(pygame.transform.scale(f, (f.get_width() * 2, f.get_height() * 2)))
    flip = lambda f: pygame.transform.flip(f, True, False)   # noqa: E731
    down, up, left, down_s, up_s, left_s = fr[:6]
    left_s2 = fr[6] if len(fr) > 6 else left_s
    grid = [[down, down_s, down, flip(down_s)], [left, left_s, left, left_s2],
            [flip(left), flip(left_s), flip(left), flip(left_s2)], [up, up_s, up, flip(up_s)]]
    sheet = pygame.Surface((CELL * 4, CELL * 4), pygame.SRCALPHA)
    for r, row in enumerate(grid):
        for c, f in enumerate(row):
            bb = f.get_bounding_rect()
            f = f.subsurface(bb)
            sheet.blit(f, (c * CELL + (CELL - f.get_width()) // 2, r * CELL + CELL - 4 - f.get_height()))
    return sheet


# mid117's Ultra Recon Squad: the grid's cells (x0, x1) per block, rows (y0, y1) down / left / right / up
URS_HEIGHT = 42   # (px: the squad's tallest frame, as tall as the other walkers)
URS_ROWS = [(179, 207), (209, 237), (239, 267), (269, 297)]
URS_BLOCKS = {"al_dulse": [(2, 22), (24, 44), (46, 66)], "al_zossie": [(70, 90), (92, 112), (114, 134)],
              "al_phyco": [(138, 158), (160, 180), (182, 202)], "al_soliera": [(206, 226), (228, 248), (250, 270)]}


def block_grid(img, cols):
    """One of mid117's 3 x 4 blocks as an Essentials 4 x 4: columns stand (the middle frame), step, stand, other step."""
    sheet = pygame.Surface((CELL * 4, CELL * 4), pygame.SRCALPHA)
    raw = []
    for y0, y1 in URS_ROWS:
        row = []
        for x0, x1 in cols:
            cell = _clear_edges(img.subsurface(pygame.Rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1)).copy())
            row.append(cell.subsurface(cell.get_bounding_rect()).copy())
        raw.append(row)
    k = URS_HEIGHT / max(f.get_height() for row in raw for f in row)   # (one scale for the block: its tallest frame as tall
    for r, row in enumerate(raw):                                       #  as the other walkers - doubled, they towered)
        frames = [pygame.transform.scale(f, (max(1, round(f.get_width() * k)), max(1, round(f.get_height() * k)))) for f in row]
        for c, f in enumerate([frames[1], frames[0], frames[1], frames[2]]):
            sheet.blit(f, (c * CELL + (CELL - f.get_width()) // 2, r * CELL + CELL - 4 - f.get_height()))
    return sheet


def grimsley(img):
    """01wjmf74.webp (Jordan sent it 12-01; artist not named with the file): Grimsley as a 3 x 4 of 32 px cells - rows
    down, up, left, left again; columns stand, step, other step. As the Essentials 4 x 4: right is left mirrored, the
    figure scaled to the walkers' height (URS_HEIGHT)."""
    sheet = pygame.Surface((CELL * 4, CELL * 4), pygame.SRCALPHA)
    cells = [[img.subsurface(pygame.Rect(c * 32, r * 32, 32, 32)).copy() for c in range(3)] for r in range(4)]
    figs = [[f.subsurface(f.get_bounding_rect()).copy() for f in row] for row in cells]
    k = URS_HEIGHT / max(f.get_height() for row in figs for f in row)
    size = lambda f: pygame.transform.scale(f, (max(1, round(f.get_width() * k)), max(1, round(f.get_height() * k))))   # noqa: E731
    down, up, left = [[size(f) for f in figs[r]] for r in (0, 1, 2)]
    right = [pygame.transform.flip(f, True, False) for f in left]
    for r, row in enumerate((down, left, right, up)):
        for c, f in enumerate([row[0], row[1], row[0], row[2]]):
            sheet.blit(f, (c * CELL + (CELL - f.get_width()) // 2, r * CELL + CELL - 4 - f.get_height()))
    return sheet


def main():
    pygame.display.init()
    pygame.display.set_mode((1, 1))
    nanu = pygame.image.load(os.path.join(SRC, "purplezaffre_nanu.png")).convert_alpha()
    assert nanu.get_size() == (CELL * 4, CELL * 4)
    pygame.image.save(nanu, char_at(OUT, "al_nanu.png"))
    pygame.image.save(framed_grid(os.path.join(SRC, "bigboykrow_faba.png")), char_at(OUT, "al_faba.png"))
    ss = pygame.image.load(os.path.join(SRC, "shiningstar5022_sm_overworlds_v2.png")).convert_alpha()
    for name, boxes in DS_ROWS.items():
        pygame.image.save(ds_row(ss, boxes), char_at(OUT, name + ".png"))
    looker = pygame.image.load(os.path.join(SRC, "maicerochico_looker_platinum.png")).convert_alpha()
    assert looker.get_size() == (CELL * 4, CELL * 4)
    pygame.image.save(looker, char_at(OUT, "al_looker.png"))
    urs = pygame.image.load(os.path.join(SRC, "mid117_ultra_recon_squad.png")).convert_alpha()
    for name, cols in URS_BLOCKS.items():
        pygame.image.save(block_grid(urs, cols), char_at(OUT, name + ".png"))
    from PIL import Image   # (the sheet came as WebP: read through Pillow)
    g = Image.open(os.path.join(SRC, "01wjmf74.webp")).convert("RGBA")
    pygame.image.save(grimsley(pygame.image.fromstring(g.tobytes(), g.size, "RGBA").convert_alpha()), char_at(OUT, "al_grimsley.png"))
    print("al_nanu.png, al_faba.png, " + ", ".join(list(DS_ROWS) + ["al_looker"] + list(URS_BLOCKS) + ["al_grimsley"]))


if __name__ == "__main__":
    main()
