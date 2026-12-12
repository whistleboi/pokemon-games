"""Gemini walking sheets cut down to Gen 5 (Black 2 / White 2) size (Jordan 12-08: every overworld sheet we make is
Gen 5 style: 128x192, a 4x4 grid of 32x48 frames, rows down / left / right / up).

gen5(path, out) takes a Gemini sheet of any size laid out 4x4 on Gemini's mottled backdrop (the backdrop, unless the file has
it cut out already, is lifted the same way as galar_people.gemini, which cuts Galar's to 64 px frames), shrinks every figure by one factor for the
whole sheet so the tallest frame is HEIGHT px, and stands it in its 32x48 frame with its feet on row 46, as Black 2's
people stand (b2_c10.png).

Every sheet made here is named g5_<who>.png (dungeon.SET_ADULT draws a g5_ adult PERSON_H tall). Which sheets: one list a
region, dev/builders/gemini_sheets/<region>.json ({"sheets": {"g5_<who>.png": "<folder under sources>/<file>"}}, and
"palette_only": sheets already at Black 2's size that only get the palette). A region adds its new sheets to its own
list, so two regions' tips never touch the same lines (Sprites branch, 12-09). python dev/builders/gemini_gen5.py
re-cuts them all; "--only=<region>" one region's.

Sharp, as a game's own sheet (Jordan 12-09, settled by the Sprites branch from Alola's f044019d0 and its own try):
each output pixel the median of the middle of its block (snap: one colour, not a blend), near shades merged with
the commoner one first (small distinct colours such as a grunt's R stay), then held to at most COLOURS (16) colours
a sheet like Black 2's (~15; rare-and-close shades merge first, so accents stay), and the figure's rim drawn darker, picked from
the sheet's own colours so the count holds.
"""
import os
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import galar_people as gp   # noqa: E402  (the backdrop lifter's helpers)

FW, FH, FEET, HEIGHT, COLOURS = 32, 48, 46, 28, 16   # (28: Black 2's adult, as dungeon.SET_ADULT sizes g5_ sheets)

LISTS = os.path.join(HERE, "gemini_sheets")


def lists(only=None):
    """{region: its list}, from gemini_sheets/<region>.json."""
    import json
    out = {}
    for f in sorted(os.listdir(LISTS)):
        if f.endswith(".json") and (only is None or f[:-5] == only):
            out[f[:-5]] = json.load(open(os.path.join(LISTS, f), encoding="utf-8"))
    return out


SHEETS = {name: tuple(path.rsplit("/", 1)) for l in lists().values() for name, path in (l.get("sheets") or {}).items()}


# ---- sharp, as a game's own sheet (Jordan 12-09: "why do these come out blurrier?"). Gemini's pixel art is painted at
# ~1600 px with soft, uneven pseudo-pixels; averaging each output pixel's block (Image.BOX) mixed neighbouring colours,
# leaving ~3,000 shades a sheet where Black 2's have ~15. Now each output pixel takes the middle of its block (the
# median of the figure's pixels there: one colour, not a blend), near-identical shades are merged (palette), and
# the figure's rim gets a dark outline like a Gen 5 sheet's.
NEAR, OUTLINE = 34.0, 0.35   # (shades closer than NEAR merge; the rim drawn at OUTLINE of its colour)


def snap(cell, mask, w, h, core=0.5):
    """cell (H, W, 3) float, mask (H, W) bool -> colours (h, w, 3): each output pixel the median of the figure's
    pixels in the middle `core` of its block (the whole block if none there, then the whole block's pixels)."""
    import numpy as np
    H, W = mask.shape
    ys, xs = np.linspace(0, H, h + 1), np.linspace(0, W, w + 1)
    out = np.zeros((h, w, 3))
    m = (1 - core) / 2
    for j in range(h):
        y0, y1 = ys[j], ys[j + 1]
        cy0, cy1 = int(y0 + (y1 - y0) * m), max(int(y0 + (y1 - y0) * m) + 1, int(round(y1 - (y1 - y0) * m)))
        fy0, fy1 = int(y0), max(int(y0) + 1, int(round(y1)))
        for i in range(w):
            x0, x1 = xs[i], xs[i + 1]
            cx0, cx1 = int(x0 + (x1 - x0) * m), max(int(x0 + (x1 - x0) * m) + 1, int(round(x1 - (x1 - x0) * m)))
            fx0, fx1 = int(x0), max(int(x0) + 1, int(round(x1)))
            for (a0, a1, b0, b1, need) in ((cy0, cy1, cx0, cx1, True), (fy0, fy1, fx0, fx1, True), (fy0, fy1, fx0, fx1, False)):
                blk, mk = cell[a0:a1, b0:b1].reshape(-1, 3), mask[a0:a1, b0:b1].ravel()
                if need:
                    blk = blk[mk]
                if len(blk):
                    out[j, i] = np.median(blk, axis=0)
                    break
    return out


def palette(sheet, near=NEAR, colours=COLOURS, rim=True):
    """An RGBA uint8 sheet's opaque pixels flattened: shades within `near` of a commoner one become it (most-used
    first), so Gemini's noise goes but a small, distinct colour - a grunt's red R, Rita's neckerchief - stays (a
    median-cut palette drops those for having few pixels). Then, past `colours`, the cheapest pair merges (fewest pixels
    x distance squared: rare and close goes first, a rare but distinct accent stays) until `colours` are left. Then the figure's rim gets a darker outline, as a Gen 5 sheet's (the shrink
    loses Gemini's own): each rim pixel takes the sheet colour nearest OUTLINE of its own, so the count holds.
    See-through stays see-through."""
    import numpy as np
    a = sheet[..., 3] > 0
    if not a.any():
        return sheet
    px = sheet[a][:, :3].astype(float)
    cols, inv, cnt = np.unique(px, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    pal, to = [], np.zeros(len(cols), int)
    for c in np.argsort(-cnt):
        d = [np.sqrt(((cols[c] - q) ** 2).sum()) for q in pal]
        if d and min(d) < near:
            to[c] = int(np.argmin(d))
        else:
            to[c] = len(pal)
            pal.append(cols[c])
    pal = np.asarray(pal)
    use = np.bincount(to, weights=cnt, minlength=len(pal))
    keep = list(range(len(pal)))
    while len(keep) > colours:   # merge the cheapest: rare AND close to another (pixels x distance squared), so a
        #                            small but distinct accent - a grunt's rainbow R - outlives a common near-twin shade
        kp = pal[keep]
        dd = ((kp[:, None, :] - kp[None]) ** 2).sum(2)
        np.fill_diagonal(dd, np.inf)
        near_i = dd.argmin(1)
        cost = use[keep] * dd[np.arange(len(keep)), near_i]
        i = int(np.argmin(cost))
        r, n = keep[i], keep[int(near_i[i])]
        if use[r] > use[n]:
            r, n = n, r
        keep.remove(r)
        use[n] += use[r]
        to[to == r] = n
    out = sheet.copy()
    out[a, :3] = pal[to[inv]].astype(np.uint8)
    if rim:
        p = np.pad(a, 1)
        edge = a & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
        kp = pal[keep]
        want = out[edge, :3].astype(float) * OUTLINE
        out[edge, :3] = kp[np.argmin(((want[:, None, :] - kp[None]) ** 2).sum(2), axis=1)].astype(np.uint8)
    out[..., 3] = np.where(a, 255, 0)
    return out


def palette_only(path):
    """A sheet already at Black 2's size (a fan sheet) held to COLOURS colours; it keeps its own outline."""
    import numpy as np
    from PIL import Image
    sheet = np.asarray(Image.open(path).convert("RGBA"))
    Image.fromarray(palette(sheet, near=0.5, rim=False)).save(path)


def _mask(cell, dark=95, gap=3):
    import numpy as np
    dist = np.sqrt(((cell - gp._plane(cell)) ** 2).sum(2))
    lum = cell.mean(2)
    rim = np.r_[dist[:6].ravel(), dist[-6:].ravel(), dist[:, :6].ravel(), dist[:, -6:].ravel()]
    near = max(22.0, np.percentile(rim, 99) + 6)
    fg = ~gp._edge_reached(~gp._grow((lum < dark) & (dist >= near), gap))
    fg |= ~gp._edge_reached((lum >= 70) & (dist < near))
    for _ in range(gap + 3):
        p = np.pad(fg, 1)
        rimpx = fg & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
        fg &= ~(rimpx & ((dist < near) | (lum < dark) & (dist < near * 1.8)))
    lab, n = gp._label(fg)
    if n:
        size = np.bincount(lab.ravel())[1:]
        fg = np.isin(lab, [i + 1 for i, s in enumerate(size) if s >= size.max() * 0.03])
    return fg


def gen5(path, out, height=HEIGHT):
    import numpy as np
    from PIL import Image
    im = Image.open(path)
    rgba = np.asarray(im.convert("RGBA"))
    a = rgba[..., :3].astype(float)
    cut = rgba[..., 3] < 128
    cut = cut if cut.mean() > 0.2 else None   # (the backdrop already lifted, as Jordan's Kanto pair come: its own outline; None: an opaque sheet, 12-09)
    ch, cw = a.shape[0] // 4, a.shape[1] // 4
    cells = {}
    for r in range(4):
        for c in range(4):
            cell = a[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]
            m = ~cut[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] if cut is not None else _mask(cell)
            ys, xs = np.nonzero(m)
            cells[r, c] = (cell, m, ys.min(), ys.max(), xs.min(), xs.max())
    k = height / max(y1 - y0 + 1 for (_, _, y0, y1, _, _) in cells.values())   # one factor, the whole sheet
    sheet = np.zeros((FH * 4, FW * 4, 4), np.uint8)
    for (r, c), (cell, m, y0, y1, x0, x1) in cells.items():
        cx = (x0 + x1) / 2.0
        w, h = max(1, round(cw * k)), max(1, round(ch * k))
        al = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.BOX)) >= 128
        # colour from the figure only, each pixel the middle of its block (snap: no blending, no grey rim)
        col = snap(cell, m, w, h)
        ys, xs = np.nonzero(al)
        if not len(ys):
            continue
        dy = FEET - ys.max()
        dx = int(round(FW / 2.0 - cx * k))
        frame = np.zeros((FH, FW, 4), np.uint8)
        for y, x in zip(ys, xs):
            ty, tx = y + dy, x + dx
            if 0 <= ty < FH and 0 <= tx < FW:
                frame[ty, tx, :3] = col[y, x]
                frame[ty, tx, 3] = 255
        sheet[r * FH:(r + 1) * FH, c * FW:(c + 1) * FW] = frame
    Image.fromarray(palette(sheet)).save(out)
    return k


def main():
    from gemini_faces import touch
    only = next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--only=")), None)
    src = os.path.dirname(gp.ap._sources())
    out = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    for region, l in lists(only).items():
        for name, path in (l.get("sheets") or {}).items():
            k = gen5(os.path.join(src, *path.split("/")), char_at(out, name))
            touch(char_at(out, name))   # (the faces drawn by hand: gemini_faces.py)
            print("%s: %s from %s (shrunk x%.3f)" % (region, name, path, k))
        for name in l.get("palette_only") or ():
            palette_only(char_at(out, name))
            print("%s: %s held to %d colours" % (region, name, COLOURS))


if __name__ == "__main__":
    main()
