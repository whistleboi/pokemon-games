"""The five Starmobiles' battle pictures (12-15, Jordan's sign-off answers), drawn down from Scarlet's own models.

    python -X utf8 kanto_handoff/paldea_rom_tools/starmobile.py <renders> -0.5 0.08 1152    # (the five cars, big)
    python dev/builders/starmobiles.py <renders>      # -> sprites/pokemon/altform/966_starmobile_<crew>.png
No fan picture of one exists (the Generation 9 Pack has Revavroom alone). A story battle asks for one with
"forms": ["starmobile_<crew>"] on its Revavroom."""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "graphics", "sprites", "pokemon", "altform")
CREWS = ("segin", "schedar", "navi", "ruchbah", "caph")


def shades(rgb, solid, n):
    """The picture's own n colours (k-means, the greys kept apart from the coloured ones)."""
    px = rgb[solid].astype(np.float32)
    g = px.mean(1, keepdims=True)
    f = np.concatenate([g, (px - g) * 1.8], 1)
    rng = np.random.default_rng(3)
    c = f[rng.integers(len(f))][None]
    for _ in range(n - 1):   # (the farthest colour not yet there)
        d = ((f[:, None] - c[None]) ** 2).sum(-1).min(1)
        c = np.concatenate([c, f[rng.choice(len(f), p=d / d.sum())][None]])
    for _ in range(25):
        i = ((f[:, None] - c[None]) ** 2).sum(-1).argmin(1)
        c = np.stack([f[i == k].mean(0) if (i == k).any() else c[k] for k in range(n)])
    out = rgb.copy()
    out[solid] = np.clip(c[i][:, :1] + c[i][:, 1:] / 1.8, 0, 255)
    return out.astype(np.uint8)


def picture(im, tall=144, colours=40):
    """One render -> a pixel picture `tall` pixels high, outline and all (a battle draws a foe 288 high at 720p: each pixel
    is then exactly two), in a square: each pixel the mean of its block, leaning to the block's brightest (the
    lights are thinner than a pixel), its shades stretched and cut to `colours`, and a dark outline."""
    im = im.crop(im.getbbox())
    k = im.height / (tall - 2)
    w, h = max(1, round(im.width / k)), max(1, round(im.height / k))
    size = (max(w, h) + 5) // 2 * 2
    n = 6
    a = np.asarray(im.resize((w * n, h * n), Image.BOX)).astype(np.float32)
    b = a.reshape(h, n, w, n, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, n * n, 4)
    m = b[..., 3:] / 255
    cover = m.mean((2, 3))
    mean = (b[..., :3] * m).sum(2) / np.maximum(m.sum(2), 1e-6)
    lum = b[..., :3].max(-1) * m[..., 0]
    top = np.take_along_axis(b[..., :3], np.argsort(lum, -1)[..., -n, None, None], 2)[..., 0, :]
    sat = top.max(-1) - top.min(-1)
    lit = np.clip((top.max(-1) - 170) / 60, 0, 1) * np.clip((sat - 90) / 60, 0, 1)   # (a lamp: bright and strongly coloured)
    rgb = mean * (1 - .65 * lit[..., None]) + top * (.65 * lit[..., None])
    g = rgb.mean(-1, keepdims=True)
    rgb = np.clip(g + (rgb - g) * 1.2, 0, 255)
    rgb = 255 * np.clip(rgb / 255 * 1.18, 0, 1) ** .9
    solid = cover >= .42
    rgb = shades(rgb, solid, colours)
    out = np.zeros((size, size, 4), np.uint8)
    y0, x0 = size - 1 - h, (size - w) // 2
    out[y0:y0 + h, x0:x0 + w, :3] = rgb * solid[..., None]
    out[y0:y0 + h, x0:x0 + w, 3] = solid * 255
    s = out[..., 3] > 0
    near = np.zeros_like(s)
    near[1:] |= s[:-1]; near[:-1] |= s[1:]; near[:, 1:] |= s[:, :-1]; near[:, :-1] |= s[:, 1:]
    out[near & ~s] = (24, 20, 32, 255)
    return Image.fromarray(out)


if __name__ == "__main__":
    for crew in CREWS:
        picture(Image.open(os.path.join(sys.argv[1], crew + ".png")).convert("RGBA")).save(
            os.path.join(OUT, "966_starmobile_%s.png" % crew))
