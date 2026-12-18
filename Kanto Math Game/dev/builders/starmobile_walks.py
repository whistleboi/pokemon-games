"""The five Starmobiles' map walking sheets (12-17, Jordan: "use the 3d models of the starmobiles to make overworld
walksheets for them" - for their battles in the OVERWORLD battle style), from Scarlet's own models.

    python -X utf8 kanto_handoff/paldea_rom_tools/starmobile_walk.py <renders>    # (each car from four sides, one scale)
    python dev/builders/starmobile_walks.py <renders>   # -> dungeon/followers/966_starmobile_<crew>.png
A sheet as a following Pokemon's: 4 x 4 cells (rows down, left, right, up), here 96 pixels a cell - half again
Revavroom's own 64: the car is far bigger than the Pokemon it is built round. Frames 1 and 3 the body dips onto its
wheels, as Revavroom's own sheet bounces. The pixels as the battle pictures' (starmobiles.py): each the mean of its
block, the lamps kept lit, one palette for the four sides, a dark line where a part stands in front of another."""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from starmobiles import CREWS, shades   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "graphics", "dungeon", "followers")
CELL, N = 96, 8   # (the cell; the renders are N times it)
VIEWS = ("down", "left", "right", "up")
INK = (24, 20, 32)


def pixels(im, z):
    """One render (N x the cell) -> its pixels: rgb, how much of each pixel is car, and how much of it is a part's edge."""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[0] // N, a.shape[1] // N
    b = a[:h * N, :w * N].reshape(h, N, w, N, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, N * N, 4)
    m = b[..., 3:] / 255
    cover = m.mean((2, 3))
    mean = (b[..., :3] * m).sum(2) / np.maximum(m.sum(2), 1e-6)
    lum = b[..., :3].max(-1) * m[..., 0]
    top = np.take_along_axis(b[..., :3], np.argsort(lum, -1)[..., -N, None, None], 2)[..., 0, :]
    sat = top.max(-1) - top.min(-1)
    lit = np.clip((top.max(-1) - 170) / 60, 0, 1) * np.clip((sat - 90) / 60, 0, 1)   # (a lamp: bright and strongly coloured)
    rgb = mean * (1 - .65 * lit[..., None]) + top * (.65 * lit[..., None])
    g = rgb.mean(-1, keepdims=True)
    rgb = np.clip(g + (rgb - g) * 1.25, 0, 255)
    rgb = 255 * np.clip(rgb / 255 * 1.15, 0, 1) ** .9
    far = np.where(z < -1e8, 1e9, z)
    edge = np.zeros_like(z, bool)
    for dy, dx in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        edge |= (np.roll(z, (dy, dx), (0, 1)) - far > .12) & (z > -1e8)
    e = edge[:h * N, :w * N].reshape(h, N, w, N).mean((1, 3))
    return rgb, cover, e


def sheet(renders, crew):
    views = []
    for v in VIEWS:
        im = Image.open(os.path.join(renders, "%s_%s.png" % (crew, v))).convert("RGBA")
        views.append(pixels(im, np.load(os.path.join(renders, "%s_%s_z.npy" % (crew, v)))))
    rgb = np.concatenate([r for r, _, _ in views], 1)
    solid = np.concatenate([c for _, c, _ in views], 1) >= .45
    rgb = shades(rgb, solid, 36)   # (one palette for the four sides)
    edges = np.concatenate([e for _, _, e in views], 1)
    rgb = np.where((edges > .07)[..., None] & solid[..., None], rgb * .5, rgb)
    out = Image.new("RGBA", (CELL * 4, CELL * 4))
    w = CELL
    for r, v in enumerate(VIEWS):
        part = np.zeros((CELL, CELL, 4), np.uint8)
        s = solid[:, r * w:(r + 1) * w]
        part[..., :3] = rgb[:, r * w:(r + 1) * w] * s[..., None]
        part[..., 3] = s * 255
        car = Image.fromarray(part)
        x0, y0, x1, y1 = car.getbbox()
        car = car.crop((x0, y0, x1, y1))
        cx, foot = (CELL - car.width) // 2, CELL - 3 - car.height
        cut = int(car.height * .72)   # (above the wheels: the body, which dips)
        for f in range(4):
            cell = Image.new("RGBA", (CELL, CELL))
            cell.paste(car, (cx, foot))
            if f % 2:
                body = car.crop((0, 0, car.width, cut))
                cell.paste(car.crop((0, cut, car.width, car.height)), (cx, foot + cut))
                cell.alpha_composite(Image.new("RGBA", (car.width, cut + 2)), (cx, foot)) if False else None
                clear = Image.new("RGBA", (car.width, 2))
                cell.paste(clear, (cx, foot))
                cell.alpha_composite(body, (cx, foot + 2))
            out.paste(cell, (f * CELL, r * CELL))
    a = np.asarray(out).copy()   # (the outline, round the whole car)
    s = a[..., 3] > 0
    near = np.zeros_like(s)
    near[1:] |= s[:-1]; near[:-1] |= s[1:]; near[:, 1:] |= s[:, :-1]; near[:, :-1] |= s[:, 1:]
    a[near & ~s] = INK + (255,)
    return Image.fromarray(a)


if __name__ == "__main__":
    for crew in sys.argv[2:] or CREWS:
        sheet(sys.argv[1], crew).save(os.path.join(OUT, "966_starmobile_%s.png" % crew))
        print(crew)
