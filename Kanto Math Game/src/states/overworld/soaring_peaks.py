"""Soaring's standing mountains (Jordan 12-21: "Standing mountains that appear 3D so they don't look flat as the player
flies by them"). The painted world's mountains are left off its ground (dev/builders/painted_world.py, ground=True) and
listed in world.json's "peaks"; here each one is a small 3D shape, rings of points from a wide foot up to its top,
lit from the west as the painted maps are, and drawn face by face in perspective, so you see its sides turn as you pass.

Colours are the painted maps' own (painted_map.peak): olive foot to pale top, the shaded side bluer; snowy ones white
above a ragged line; desert ones bare rock. A thin ink line round each, and down a few ridges, keeps the sketched look.
Pygame only: plain polygons, nearer ones finer, far ones a few faces.
"""
import math
import random

import pygame

INK = (64, 46, 30)
SUN = (-.62, .66, -.42)            # (x east, up, z south): light from the west-north-west, as the maps shade
_n = math.sqrt(sum(c * c for c in SUN))
SUN = tuple(c / _n for c in SUN)
LOOKS = {   # (lit foot, lit top, shaded foot, shaded top)
    "hill": ((176, 188, 116), (226, 212, 160), (112, 128, 92), (160, 146, 112)),
    "snow": ((186, 190, 178), (246, 246, 240), (124, 134, 140), (188, 200, 218)),
    "rock": ((208, 182, 136), (234, 214, 172), (148, 120, 94), (170, 140, 110)),
}
SNOW_TOP = ((246, 246, 240), (186, 198, 216))
GROUND_C = {"hill": (150, 168, 104), "snow": (206, 212, 204), "rock": (206, 184, 140)}
CELL = 8000                         # world units a bucket (to find mountains near you quickly)
SEEN = 36000                        # how far off a mountain is drawn
HAZE_FROM, HAZE_TO = 14000, 36000   # it fades into the haze between these


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


class Mountain:
    """One mountain: points (x, z, y up), faces (point indices, colour, normal, middle), and its ridge lines."""

    RINGS = ((0.0, 1.0), (.18, .86), (.38, .66), (.58, .45), (.76, .27), (.9, .12))   # (height, radius) of each ring, a part of the whole

    def __init__(self, x, z, r, h, look, rng):
        self.x, self.z, self.r, self.h, self.look = x, z, r, h, look
        n = rng.choice((11, 12, 13))
        self.rng = rng
        lean = (rng.uniform(-.14, .14) * r, rng.uniform(-.14, .14) * r)   # (its top off the middle a little)
        spin = rng.uniform(0, math.tau)
        wob = [rng.uniform(.82, 1.12) for _ in range(n)]
        pts = []
        for hy, rr in self.RINGS:
            for i in range(n):
                a = spin + i * math.tau / n + rng.uniform(-.12, .12)
                q = rr * wob[i] * rng.uniform(.92, 1.06)
                pts.append((x + lean[0] * hy + math.cos(a) * r * q, z + lean[1] * hy + math.sin(a) * r * q,
                            h * hy * (rng.uniform(.95, 1.05) if hy else 1)))
        pts.append((x + lean[0], z + lean[1], h))
        self.pts = pts
        top = len(pts) - 1
        faces = []
        rings = len(self.RINGS)
        for k in range(rings):
            for i in range(n):
                j = (i + 1) % n
                a, b = k * n + i, k * n + j
                if k + 1 < rings:
                    faces.append((a, b, b + n, a + n))
                else:
                    faces.append((a, b, top))
        self.faces = [self._face(f) for f in faces]
        # farther off: every other ring; far off: the foot ring straight to the top
        self.mid = [self._face((k * n + i, k * n + (i + 1) % n, (k + 2) * n + (i + 1) % n, (k + 2) * n + i)) for k in (0, 2)
                    for i in range(n)] + [self._face((4 * n + i, 4 * n + (i + 1) % n, top)) for i in range(n)]
        self.far = [self._face((i, (i + 1) % n, top)) for i in range(n)]
        # a few pines on the lower slopes (green mountains): (x, z, y, size)
        self.pines = []
        if look == "hill":
            for _ in range(int(r / 260)):
                a, q = rng.uniform(0, math.tau), rng.uniform(.72, .95)
                hh = h * (1 - q) ** 1.1 * .55
                self.pines.append((x + math.cos(a) * r * q, z + math.sin(a) * r * q, hh, rng.uniform(150, 240)))
        self.ridges = [[k * n + i for k in range(rings)] + [top] for i in range(0, n, max(2, n // 3))]
        self.n = n
        # each look's points: only those are worked out each frame
        self.used = {id(fs): sorted({i for f in fs for i in f[0]}) for fs in (self.faces, self.mid, self.far)}
        lf, lt, df, dt = LOOKS[look]   # (far off: two flat sides, lit and shaded)
        self.flat = (_mix(lf, lt, .55), _mix(df, dt, .55)) if look != "snow" else SNOW_TOP

    def _face(self, idx):
        p = [self.pts[i] for i in idx]
        ax, az, ay = (p[1][0] - p[0][0], p[1][1] - p[0][1], p[1][2] - p[0][2])
        bx, bz, by = (p[-1][0] - p[0][0], p[-1][1] - p[0][1], p[-1][2] - p[0][2])
        # normal (x, z, y) = a x b in (x, y, z) order, turned so it points out of the mountain
        nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
        mx, mz, my = (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p), sum(q[2] for q in p) / len(p))
        if nx * (mx - self.x) + nz * (mz - self.z) + ny * (my - self.h * .3) < 0:
            nx, ny, nz = -nx, -ny, -nz
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
        nx, ny, nz = nx / ln, ny / ln, nz / ln
        lam = nx * SUN[0] + ny * SUN[1] + nz * SUN[2]
        shade = max(0.0, min(1.0, .62 - lam * 1.15))
        up = max(0.0, min(1.0, my / self.h * 1.25))
        lf, lt, df, dt = LOOKS[self.look]
        col = _mix(_mix(lf, lt, up), _mix(df, dt, up), shade)
        line = self.rng.uniform(-.09, .09)   # (a ragged snow line)
        if self.look == "snow" and my / self.h > .42 + line or self.look == "hill" and self.h > 2600 and my / self.h > .7 + line:
            col = _mix(SNOW_TOP[0], SNOW_TOP[1], shade)
        if my < self.h * .1:   # (the foot: the ground's own green, so it grows out of the land)
            col = _mix(col, GROUND_C[self.look], .55)
        g = self.rng.uniform(.96, 1.03)   # (the wash: no two faces quite alike)
        col = tuple(min(255, c * g) for c in col)
        return idx, col, (nx, nz, ny), (mx, mz, my)


class Peaks:
    """Every standing mountain of a ground, found by bucket."""

    def __init__(self, peaks, hidden=None):
        self.cells = {}
        self.all = []
        for x, z, r, h, look in peaks or ():
            if hidden and hidden(x, z):
                continue
            m = Mountain(x, z, r, h, look if look in LOOKS else "hill", random.Random(int(x) * 31 + int(z)))
            self.all.append(m)
            self.cells.setdefault((int(x // CELL), int(z // CELL)), []).append(m)

    def near(self, x, z, reach):
        c = int(reach // CELL) + 1
        cx, cz = int(x // CELL), int(z // CELL)
        for i in range(cx - c, cx + c + 1):
            for j in range(cz - c, cz + c + 1):
                yield from self.cells.get((i, j), ())

    def ground(self, x, z):
        """How high the mountains stand under this spot (world units): to fly over them, not through."""
        best = 0.0
        for m in self.near(x, z, CELL):
            d = math.hypot(x - m.x, z - m.z)
            if d < m.r:
                best = max(best, m.h * (1 - d / m.r) ** 1.3)
        return best


def draw(view, m, cam, f, r, F, cx, hy, haze, ahead_c):
    """One mountain in the half-size view. cam: (x, z, alt); f, r: forward and right (x, z)."""
    x0, z0, alt = cam
    size = m.h * F / max(1.0, ahead_c)
    if size < 40:   # (far off: a triangle, lit side and shaded side, faded into the haze)
        dx, dz = m.x - x0, m.z - z0
        a = dx * f[0] + dz * f[1]
        if a < 120:
            return
        k = F / a
        sx, sy = cx + (dx * r[0] + dz * r[1]) * k, hy + alt * k
        w = m.r * k
        top = (sx + (m.pts[-1][0] - m.x) * r[0] * k + (m.pts[-1][1] - m.z) * r[1] * k, sy - m.h * k)
        fog = max(0.0, min(1.0, (a - HAZE_FROM) / (HAZE_TO - HAZE_FROM))) ** 1.2
        lit, dark = m.flat
        if r[0] * SUN[0] + r[1] * SUN[2] > 0:   # (the sun on your right: the right side lit)
            lit, dark = dark, lit
        pygame.draw.polygon(view, _mix(lit, haze, fog), [(sx - w, sy), top, (sx, sy)])
        pygame.draw.polygon(view, _mix(dark, haze, fog), [(sx, sy), top, (sx + w, sy)])
        if fog < .8:
            pygame.draw.lines(view, _mix(INK, haze, min(1.0, fog * 1.3)), False, [(sx - w, sy - 1), top, (sx + w, sy - 1)], 1)
        return
    faces = m.faces if size > 110 else m.mid if size > 40 else m.far
    pts = [None] * len(m.pts)
    f0, f1, r0, r1 = f[0], f[1], r[0], r[1]
    for i in m.used[id(faces)]:
        px, pz, py = m.pts[i]
        dx, dz = px - x0, pz - z0
        a = dx * f0 + dz * f1
        if a >= 120:
            k = F / a
            pts[i] = (cx + (dx * r0 + dz * r1) * k, hy + (alt - py) * k, a)
    fog = max(0.0, min(1.0, (ahead_c - HAZE_FROM) / (HAZE_TO - HAZE_FROM))) ** 1.2
    drawn = []
    for idx, col, nrm, mid in faces:
        # (facing you: its normal toward where you are)
        if nrm[0] * (x0 - mid[0]) + nrm[1] * (z0 - mid[1]) + nrm[2] * (alt - mid[2]) <= 0:
            continue
        q = [pts[i] for i in idx]
        if None in q:
            continue
        drawn.append((sum(p[2] for p in q) / len(q), q, col))
    if not drawn:
        return
    drawn.sort(key=lambda t: -t[0])
    for _d, q, col in drawn:
        c = _mix(col, haze, fog) if fog > 0 else col
        pygame.draw.polygon(view, c, [(p[0], p[1]) for p in q])
    if m.pines and size > 70 and fog < .7:   # (pines: small dark triangles standing on the slope)
        for px, pz, py, ps in m.pines:
            if (px - m.x) * (x0 - m.x) + (pz - m.z) * (z0 - m.z) < 0:   # (on the far side: hidden)
                continue
            dx, dz = px - x0, pz - z0
            a = dx * f[0] + dz * f[1]
            if a < 200:
                continue
            k = F / a
            sx, sy, s = cx + (dx * r[0] + dz * r[1]) * k, hy + (alt - py) * k, ps * k
            if s < 2:
                continue
            pygame.draw.polygon(view, (78, 112, 66), [(sx, sy - s), (sx - s * .42, sy), (sx + s * .42, sy)])
            pygame.draw.polygon(view, (104, 138, 78), [(sx, sy - s), (sx - s * .42, sy), (sx, sy)])
            if s > 5:
                pygame.draw.lines(view, INK, False, [(sx - s * .42, sy), (sx, sy - s), (sx + s * .42, sy)], 1)
    if fog < .85 and size > 14:
        ink = _mix(INK, haze, min(1.0, fog * 1.3))
        if faces is m.faces:
            for ridge in m.ridges:
                q = [pts[i] for i in ridge]
                if None not in q:
                    pygame.draw.lines(view, _mix(ink, drawn[0][2], .45), False, [(p[0], p[1]) for p in q[1:]], 1)
        hull = _hull([(p[0], p[1]) for p in pts if p])
        if len(hull) > 2:
            # (the outline above the foot only: the foot melts into the ground)
            foot = max(p[1] for p in hull) - size * .06
            for a, b in zip(hull, hull[1:] + hull[:1]):
                if a[1] < foot or b[1] < foot:
                    pygame.draw.line(view, ink, a, b, 1)


def _hull(p):
    p = sorted(set((int(a), int(b)) for a, b in p))
    if len(p) < 3:
        return p

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 0:
            hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]
