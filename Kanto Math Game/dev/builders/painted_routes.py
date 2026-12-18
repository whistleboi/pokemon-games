"""A painted Town Map's ROUTES, from the game's own Town Map grid (Jordan 12-17: "could you give it a better source for
pathing? our game map?").

FireRed's Town Map (map_points.json region_maps KANTO "cells", or "pixel_cells" once the painted map is wired) says which
place every square of the map is: each route is a row of squares between two towns. This walks each route's squares in
order, joins it to the town or route at each end, and moves the squares onto the painted map: the towns' own squares go
exactly onto the region file's POINTS, and everything between follows smoothly. Prints ROUTES and SEA_ROUTES to paste into
dev/builders/painted_maps/<region>.py (sea routes: the ones in --sea).

    python dev/builders/painted_routes.py kanto <the artwork> --sea 19,20,21
Land routes are then pulled onto the painted land (Jordan 12-17: "don't line on land in places"): every few pixels a
point moves to the middle of the land strip nearby, so a road never runs in the water beside its coast.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import painted_map as pm   # noqa: E402


def grid(key):
    with open(os.path.join(HERE, "..", "..", "assets", "data", "map_points.json"), encoding="utf-8") as f:
        e = json.load(f)["region_maps"][key]
    cells = e.get("pixel_cells") or e.get("cells")
    if not cells:
        sys.exit(f"{key} has no Town Map grid (cells) to take routes from")
    return {tuple(map(int, k.split(","))): v[0] for k, v in cells.items()}


def warp(anchors):
    """Grid square -> painted map's artwork pixels: a straight fit through the towns, then each town's leftover pulled
    exactly onto it, fading with distance (so roads between towns bend smoothly)."""
    src = np.array([a for a, _ in anchors], float)
    dst = np.array([b for _, b in anchors], float)
    A = np.c_[src, np.ones(len(src))]
    fit, *_ = np.linalg.lstsq(A, dst, rcond=None)
    left = dst - A @ fit

    def f(c):
        p = np.array([c[0], c[1], 1.0]) @ fit
        d = np.hypot(*(src - np.array(c, float)).T)
        if d.min() < 1e-6:
            return tuple(dst[d.argmin()])
        w = 1 / d ** 2
        return tuple(p + (w[:, None] * left).sum(0) / w.sum())
    return f


def depth_map(land, most=16):
    """How far each land pixel is inside the coast (map pixels, up to most)."""
    from PIL import Image, ImageFilter
    im = Image.fromarray((land * 255).astype(np.uint8))
    depth = np.zeros(land.shape, np.float32)
    for _ in range(most):
        depth += np.asarray(im) > 0
        im = im.filter(ImageFilter.MinFilter(3))
    return depth


MOVED = {}   # (a game square's spot, once moved: every route through it uses the same)


def onto_land(pts, depth, keep):
    """A land route's points, every ~10 artwork pixels, each moved to the middle of the land near it (towns stay put).
    Walked from a town end, so each move is checked from land already reached."""
    if tuple(pts[0]) not in keep and tuple(pts[-1]) in keep:
        return onto_land(pts[::-1], depth, keep)[::-1]
    dense = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // 10))
        dense += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n)]
    dense.append(pts[-1])
    grid_pt = [t in pts for t in dense]   # (the game's squares: moved the same way in every route that has them)
    R = 46   # (map pixels searched round each point)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    dist = np.hypot(xx, yy)
    out = []
    for i, (x, y) in enumerate(dense):
        if grid_pt[i] and (x, y) in MOVED:
            out.append(MOVED[(x, y)])
            continue
        if (round(x), round(y)) in keep:
            out.append((x, y))
            continue
        X, Y = pm.P(x, y)
        X, Y = int(X), int(Y)
        y0, x0 = max(0, Y - R), max(0, X - R)
        win = depth[y0:Y + R + 1, x0:X + R + 1]
        d = dist[y0 - (Y - R):y0 - (Y - R) + win.shape[0], x0 - (X - R):x0 - (X - R) + win.shape[1]]
        if win.size == 0 or win[min(Y - y0, win.shape[0] - 1), min(X - x0, win.shape[1] - 1)] >= 12:
            out.append((x, y))   # (already well inland)
            continue
        score = np.minimum(win, 12) - .3 * d
        score[(win == 0) | (d > R)] = -1e9
        prev = pm.P(*out[-1]) if out else (X, Y)
        got = None
        for j in np.argsort(score, axis=None)[::-1]:   # (the best spot reached from the last one over land only:
            jy, jx = divmod(int(j), score.shape[1])          #  never across a channel to the far shore)
            if score[jy, jx] < -1e8:
                break
            cx, cy = x0 + jx, y0 + jy
            if all(depth[int(prev[1] + (cy - prev[1]) * t), int(prev[0] + (cx - prev[0]) * t)] > 0
                   for t in np.linspace(.15, 1, 10)):
                got = (cx / pm.K - pm.ML, cy / pm.K - pm.MT)
                break
        out.append(got or (x, y))
        if grid_pt[i]:
            MOVED[(x, y)] = out[-1]
    sm = [out[0]] + [out[i] if grid_pt[i] else tuple((np.array(out[i - 1]) + 2 * np.array(out[i]) + np.array(out[i + 1])) / 4)
                     for i in range(1, len(out) - 1)] + [out[-1]]   # (a steady hand, not a jitter)
    keep_pts = [sm[0]]
    for i in range(1, len(sm) - 1):   # (points on a straight stretch dropped)
        a, b, c = keep_pts[-1], sm[i], sm[i + 1]
        cross = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
        if grid_pt[i] or cross > 2.5 * math.hypot(c[0] - a[0], c[1] - a[1]):
            keep_pts.append(b)
    keep_pts.append(sm[-1])
    return [(round(x), round(y)) for x, y in keep_pts]


def order(sq):
    """A route's squares as one line, end to end."""
    sq = set(sq)
    nb = lambda c: [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (c[0] + dx, c[1] + dy) in sq]
    start = min(sq, key=lambda c: (len(nb(c)), c))
    line, seen = [start], {start}
    while True:
        nxt = [c for c in nb(line[-1]) if c not in seen]
        if not nxt:
            break
        line.append(nxt[0])
        seen.add(nxt[0])
    return line


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pm.use(args[0])
    sea = set()
    if "--sea" in sys.argv:
        sea = {int(n) for n in sys.argv[sys.argv.index("--sea") + 1].split(",")}
    cells = grid(pm.R.KEY)
    from PIL import Image
    land, _h, _s = pm.masks(Image.open(args[1]))
    depth = depth_map(land)
    keep = {tuple(v) for v in pm.POINTS.values()}
    places = {}
    for c, k in cells.items():
        places.setdefault(k, []).append(c)
    anchors = [(tuple(np.mean(sq, 0)), pm.POINTS[k]) for k, sq in places.items()
               if k in pm.POINTS and not k.startswith(pm.R.ROUTE_PREFIX) and len(sq) <= 4]
    f = warp(anchors)
    towns = {k for k, _ in places.items() if k in pm.POINTS and not k.startswith(pm.R.ROUTE_PREFIX)}

    def where(c):
        x, y = f(c)
        return (round(x), round(y))
    land_routes, water = [], []
    drawn = set()   # (each stretch between two squares drawn once: twice, its dots would double up)
    for k in sorted((k for k in places if k.startswith(pm.R.ROUTE_PREFIX)),
                    key=lambda k: (int("".join(ch for ch in k[len(pm.R.ROUTE_PREFIX):] if ch.isdigit()) or 0), k)):
        line = order(places[k])
        for i, end in ((0, line[0]), (-1, line[-1])):   # (join each end to the town, else the route, next to it)
            near = [(cells[(end[0] + dx, end[1] + dy)], (end[0] + dx, end[1] + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if (end[0] + dx, end[1] + dy) in cells and cells[(end[0] + dx, end[1] + dy)] != k]
            near.sort(key=lambda t: t[0] not in towns)
            line_pts = []
            if near:
                to = near[0][0]
                at = tuple(pm.POINTS[to]) if to in towns else where(near[0][1])
                edge_ = frozenset((at, where(end)))
                if edge_ not in drawn and not (i == -1 and start and start[0] == at):
                    drawn.add(edge_)
                    line_pts = [at]
            if i == 0:
                start = line_pts
            else:
                stop = line_pts
        pts = start + [where(c) for c in line] + stop
        drawn.update(frozenset((a, b)) for a, b in zip(pts, pts[1:]))
        pts = [p for j, p in enumerate(pts) if j == 0 or math.hypot(p[0] - pts[j - 1][0], p[1] - pts[j - 1][1]) > 4]
        num = int("".join(ch for ch in k[len(pm.R.ROUTE_PREFIX):] if ch.isdigit()) or 0)
        if num not in sea:
            pts = onto_land(pts, depth, keep)
        (water if num in sea else land_routes).append((k, pts))
    caves = {}   # (the game's dungeon squares - Mt. Moon, Rock Tunnel: drawn as a cave on the painting)
    with open(os.path.join(HERE, "..", "..", "assets", "data", "map_points.json"), encoding="utf-8") as fh:
        e = json.load(fh)["region_maps"][pm.R.KEY]
    for k, v in (e.get("pixel_cells") or e.get("cells")).items():
        if v[1] and any(w in v[1] for w in ("CAVE", "MT_", "MOUNT", "TUNNEL", "VICTORY_ROAD", "ISLANDS", "PATH")):
            caves.setdefault(v[1], []).append(tuple(map(int, k.split(","))))
    print("CAVES = [   # (add to LANDMARKS; move any that sit in a town or the sea; drop ones that aren't caves)")
    for k, sq in sorted(caves.items()):
        at = pm.POINTS.get(k) or where(tuple(np.mean(sq, 0)))
        print(f"    (\"cave\", {round(at[0])}, {round(at[1])}),   # {k}")
    print("]")
    for name, rows in (("ROUTES", land_routes), ("SEA_ROUTES", water)):
        print(f"{name} = [   # (from the game's own Town Map grid: dev/builders/painted_routes.py)")
        for k, pts in rows:
            print(f"    {[tuple(p) for p in pts]},   # {k[len(pm.R.ROUTE_PREFIX):]}")
        print("]")


if __name__ == "__main__":
    main()
