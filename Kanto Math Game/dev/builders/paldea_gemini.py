"""Paldea's Team Star bosses on Jordan's Gemini sheets (12-09): Giacomo, Mela, Atticus, Ortega, Eri.

Jordan's two Gemini pictures (sources/paldea/gemini/gemini_giacomo_set.jpeg, gemini_star_bosses_set.jpeg) hold
several panels each. This cuts the walking panel of each boss into a 4x4 sheet (rows down / left / right / up),
lifts the light grey backdrop of every cell by a flood from the cell's edge (the figures have dark outlines, so the
flood stops at them - the bosses' own white and grey, Eri's hair, Giacomo's cap, stay), and writes it with its own
alpha (sources/paldea/gemini/gemini_<who>.png). gemini_gen5.gen5 then stands it in Black 2's 32x48 frames
(assets/graphics/dungeon/characters/g5_<who>.png).

Giacomo's panel has a full walk (4 frames a side). The other four have one frame a side, so each row repeats it.

    python dev/builders/paldea_gemini.py
"""
import os
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import galar_people as gp   # noqa: E402  (_edge_reached, _label)
import gemini_gen5 as g5    # noqa: E402

SRC = os.path.join(os.path.dirname(gp.ap._sources()), "paldea", "gemini")
WHO = ("giacomo", "mela", "atticus", "ortega", "eri")
# the boss sheet's walking rows (y0, y1); its walking columns run front, back, facing left, facing right
BOSS_ROWS = {"mela": (77, 153), "atticus": (239, 315), "ortega": (387, 461), "eri": (530, 604)}
BOSS_X = (17, 327)
GIACOMO_BOX = (17, 54, 328, 365)


def _lift(cell, tol=26.0):
    """The cell as RGBA: its backdrop (what a flood from the edge reaches within `tol` of the edge's colour, or any
    light grey) clear."""
    import numpy as np
    a = cell.astype(float)
    rim = np.concatenate([a[:3].reshape(-1, 3), a[-3:].reshape(-1, 3), a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)])
    bg = np.median(rim, 0)
    near = np.sqrt(((a - bg) ** 2).sum(2)) < tol
    near |= ((a.max(2) - a.min(2)) < 16) & (a.mean(2) > 178)   # (any light grey: a crop can span two checker tiles)
    back = gp._edge_reached(near)
    fg = ~back
    lab, n = gp._label(fg)
    if n:   # (the figure and its own bits; a sliver of the next cell or the tile seam at the edge goes)
        size = np.bincount(lab.ravel())[1:]
        edge = set(np.unique(np.r_[lab[:2].ravel(), lab[-2:].ravel(), lab[:, :2].ravel(), lab[:, -2:].ravel()])) - {0}
        big = int(size.argmax()) + 1
        fg = np.isin(lab, [i + 1 for i, s in enumerate(size)
                           if i + 1 == big or (s >= size.max() * 0.04 and i + 1 not in edge)])
    out = np.zeros(cell.shape[:2] + (4,), np.uint8)
    out[..., :3] = cell
    out[..., 3] = np.where(fg, 255, 0)
    return out


def _sheet(cells):
    """16 RGB cells (row by row) -> one RGBA 4x4 sheet, every cell lifted."""
    import numpy as np
    h = min(c.shape[0] for c in cells)
    w = min(c.shape[1] for c in cells)
    out = np.zeros((h * 4, w * 4, 4), np.uint8)
    for i, c in enumerate(cells):
        r, k = divmod(i, 4)
        out[r * h:(r + 1) * h, k * w:(k + 1) * w] = _lift(c[:h, :w])
    return out


def cut_sources():
    import numpy as np
    from PIL import Image
    made = {}
    g = np.asarray(Image.open(os.path.join(SRC, "gemini_giacomo_set.jpeg")).convert("RGB").crop(GIACOMO_BOX))
    ch, cw = g.shape[0] / 4.0, g.shape[1] / 4.0
    made["giacomo"] = _sheet([g[int(r * ch):int((r + 1) * ch), int(c * cw):int((c + 1) * cw)]
                              for r in range(4) for c in range(4)])
    b = np.asarray(Image.open(os.path.join(SRC, "gemini_star_bosses_set.jpeg")).convert("RGB"))
    x0, x1 = BOSS_X
    cw = (x1 - x0) / 4.0
    for who, (y0, y1) in BOSS_ROWS.items():
        cols = [b[y0:y1, int(x0 + i * cw):int(x0 + (i + 1) * cw)] for i in range(4)]
        made[who] = _sheet([cols[i] for i in (0, 2, 3, 1) for _ in range(4)])   # down, left, right, up
    for who, arr in made.items():
        Image.fromarray(arr).save(os.path.join(SRC, "gemini_%s.png" % who))
    return made


def main():
    cut_sources()
    out = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    for who in WHO:
        k = g5.gen5(os.path.join(SRC, "gemini_%s.png" % who), char_at(out, "g5_%s.png" % who))
        print("g5_%s.png (shrunk x%.3f)" % (who, k))


if __name__ == "__main__":
    main()
