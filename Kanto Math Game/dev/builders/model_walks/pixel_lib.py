"""Turns shoot_lib.py's pictures into walking sheets in the fan-made sheets' style: each 8 x 8 block is one pixel, every
colour in 3-4 flat shades, a thin dark line where one part stands in front of another, one black pixel all round."""
import os
from collections import Counter

import numpy as np
from PIL import Image

K = 8
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))
VIEWS = ("front", "left", "right", "back")


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Sheet:
    """inks: {letter: ((the model's own colour; 6 numbers: and its shiny's), normal shades, shiny shades, line normal, line shiny, weight)};
    shades dark to light, 4 of them. jump / same: how far back a pixel must be to get a line (another part / its own)."""
    def __init__(self, shots, cell, inks, jump=.3, same=.3, step=(96, 158, 216), far=40, lines=None, touch=None, cover=.42):
        self.p, self.c, self.inks, self.jump, self.same = shots, cell, inks, jump, same
        self.step, self.far, self.lines, self.touch, self.cover = step, far, lines, touch, cover
        if os.path.exists(shots + "/px.txt"):                  # (a model of any size: jump and same are in pixels then)
            px = float(open(shots + "/px.txt").read()); self.jump, self.same = jump / px, same / px
        self.keys = list(inks); self.ref = np.array([inks[k][0] for k in self.keys], float)

    def grid(self, v):
        im = lambda k, m="RGB": np.array(Image.open(f"{self.p}/{v}_{k}.png").convert(m))
        a = im("alb", "RGBA").astype(float); al = a[..., 3] > 127
        c = np.concatenate([a[..., :3], im("rare").astype(float)], -1)[..., :self.ref.shape[1]]
        cl = ((c[..., None, :] - self.ref) ** 2).sum(-1).argmin(-1)
        li = im("light")[..., 0].astype(float); pt = im("part") > 64; pt = pt[..., 0] * 1 + pt[..., 1] * 2 + pt[..., 2] * 4
        d = np.array(Image.open(f"{self.p}/{v}_depth.png")).astype(float); d = d[..., 0] if d.ndim == 3 else d
        d = d / (65535 if d.max() > 300 else 255) * self.far
        g = {}
        for y in range(self.c):
            for x in range(self.c):
                sl = np.s_[y * K:y * K + K, x * K:x * K + K]; m = al[sl]
                if m.mean() < self.cover:
                    continue
                dd = d[sl][m]; near = dd < dd.min() + self.jump * 2.5
                near = near if near.mean() >= .35 else ~near
                cc = Counter()
                for k, n in Counter(cl[sl][m][near]).items():
                    cc[self.keys[k]] += n * self.inks[self.keys[k]][5]
                g[x, y] = [cc.most_common(1)[0][0], li[sl][m][near].mean(), dd[near].mean(),
                           Counter(pt[sl][m][near]).most_common(1)[0][0]]
        for p in [p for p in g if sum((p[0] + i, p[1] + j) in g for i, j in SIDES) < 1]:
            del g[p]
        return g

    def drawn(self, v):
        """{(x, y): (letter, shade 0-3 or "L" for a line)}"""
        g = self.grid(v); o = {}
        for (x, y), (k, l, z, q) in g.items():
            lv = sum(l >= s for s in self.step); line = False
            for i, j in SIDES:
                n = g.get((x + i, y + j)); b = g.get((x - i, y - j))
                if n and z - n[2] - (abs(b[2] - z) if b else 0) > (self.same if q == n[3] else self.jump) and self.inks[k][3]:
                    line = True
            rim = any((x + i, y + j) not in g for i, j in SIDES)      # (the outline is there already)
            o[x, y] = (k, "L") if line and not rim else (k, max(0, lv - 1) if line else lv)
        if self.touch:
            self.touch(o, v[:-1], int(v[-1]))
        return o

    def paint(self, o, shiny):
        im = Image.new("RGBA", (self.c, self.c)); px = im.load()
        for (x, y), (k, l) in o.items():
            ink = self.inks[k]
            px[x, y] = (*rgb(ink[3 + shiny] if l == "L" else ink[1 + shiny][l]), 255)
        for x, y in o:
            for i, j in SIDES:
                if (x + i, y + j) not in o and 0 <= x + i < self.c and 0 <= y + j < self.c:
                    px[x + i, y + j] = (16, 16, 16, 255)
        return im

    def sheets(self, bob=1):
        """(normal, shiny): rows down, left, right, up; steps 1, 2, 1, 3; two pixels to one."""
        c = self.c; cells = {(v, s): self.drawn(f"{v}{s}") for v in VIEWS for s in range(3)}; out = []
        for sh in (0, 1):
            w = Image.new("RGBA", (c * 4, c * 4))
            for j, v in enumerate(VIEWS):
                for i, s in enumerate((0, 1, 0, 2)):
                    one = Image.new("RGBA", (c, c)); one.paste(self.paint(cells[v, s], sh), (0, -bob if i % 2 else 0))
                    w.paste(one, (i * c, j * c))
            out.append(w.resize((c * 8, c * 8), 0))
        return out
