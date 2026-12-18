"""Alola's open-world pilot (12-18, Jordan: "work on alola as a 3d-to-open pilot"): which standing models in a scene are
open or thin from behind. Ultra Moon built its towns for a camera looking north, so a building's back (and sometimes
its sides) may have no walls at all. For each lump of standing walls (live scene kind 1, faces within 30 degrees of
upright, joined over 1-tile cells) this sums the wall area facing each way; a lump whose north faces hold under a
quarter of its south faces' area is listed as open behind.
    python -X utf8 dev/tools/alola_backs.py [--md=<out.md>] <SCENE> [<SCENE> ...]     (A_IKI_TOWN ...; none: the
        scenes in assets/3d/alola/_world.json)
"""
import json
import os
import sys

import numpy as np

D = "assets/3d/alola"
WAYS = ("N", "S", "E", "W")


def walls(z):
    out = []
    for f in z.files:
        if f[0] == "k" and f[1:].isdigit() and int(z[f]) == 1:
            v = z["v" + f[1:]][:, :3].astype(np.float64).reshape(-1, 3, 3)
            n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
            a = np.linalg.norm(n, axis=1) / 2
            ok = a > 1e-6
            v, n, a = v[ok], n[ok] / (2 * a[ok, None]), a[ok]
            up = np.abs(n[:, 1]) < 0.5
            out.append((v[up], n[up], a[up]))
    if not out:
        return np.zeros((0, 3, 3)), np.zeros((0, 3)), np.zeros(0)
    return tuple(np.concatenate([o[i] for o in out]) for i in range(3))


def lumps(v, n, a, size):
    """[(cells, {way: area}, (x0, z0, x1, z1), top)] - walls joined where they share a 1-tile cell."""
    c = np.floor(v.mean(1)[:, [0, 2]]).astype(int)
    keep = (c[:, 0] >= 0) & (c[:, 1] >= 0) & (c[:, 0] < size[0]) & (c[:, 1] < size[1])
    v, n, a, c = v[keep], n[keep], a[keep], c[keep]
    occ = {}
    for i, (x, zz) in enumerate(map(tuple, c)):
        occ.setdefault((x, zz), []).append(i)
    seen, out = set(), []
    for start in occ:
        if start in seen:
            continue
        stack, cells = [start], []
        seen.add(start)
        while stack:
            p = stack.pop()
            cells.append(p)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = (p[0] + dx, p[1] + dz)
                    if q in occ and q not in seen:
                        seen.add(q)
                        stack.append(q)
        idx = np.array([i for p in cells for i in occ[p]])
        nn, aa, vv = n[idx], a[idx], v[idx]
        way = {"N": float(aa[nn[:, 2] < -0.5].sum()), "S": float(aa[nn[:, 2] > 0.5].sum()),
               "E": float(aa[nn[:, 0] > 0.5].sum()), "W": float(aa[nn[:, 0] < -0.5].sum())}
        xs, zs = [int(p[0]) for p in cells], [int(p[1]) for p in cells]
        top = float(vv[:, :, 1].max() - vv[:, :, 1].min())
        out.append((len(cells), way, (min(xs), min(zs), max(xs) + 1, max(zs) + 1), top))
    return out


def _ground(bd, x0, x1, z0, z1):
    """The game's floor height (bdhc, tiles) over x0..x1, rows z0..z1: the median of what's there, or None."""
    h, w = bd.shape[:2]
    a = bd[max(0, z0):max(0, min(h, z1)), max(0, x0):max(0, min(w, x1)), 0]
    a = a[np.isfinite(a)]
    return float(np.median(a)) if a.size else None


def report(scene, size):
    z = np.load(os.path.join(D, scene + ".npz"))
    bd = z["bdhc"]
    got = []
    for cells, way, box, top in lumps(*walls(z), size):
        if cells < 6 or top < 1.5 or way["S"] < 4:
            continue
        x0, z0, x1, z1 = box
        north, south = _ground(bd, x0, x1, z0 - 3, z0), _ground(bd, x0, x1, z1, z1 + 3)
        if north is not None and south is not None and north - south > 0.5 * top:
            continue   # (a cliff or a terrace: the ground behind it is up at its top, nothing to see from behind)
        open_back = way["N"] < 0.25 * way["S"]
        thin_sides = min(way["E"], way["W"]) < 0.15 * way["S"]
        got.append({"box": box, "height": round(top, 1), "faces": {k: round(v, 1) for k, v in way.items()},
                    "open_back": open_back, "thin_side": thin_sides})
    return got


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    md = next((a[5:] for a in sys.argv[1:] if a.startswith("--md=")), None)
    W = json.load(open(os.path.join(D, "_world.json"), encoding="utf-8"))
    lines = ["# Alola open-world pilot: models open from behind", "",
             "dev/tools/alola_backs.py: lumps of standing walls (2+ tiles high) in each scene; faces = wall area (square tiles)",
             "facing each way. **open** = the north faces hold under a quarter of the south faces' area. Cliffs and terraces (the",
             "game's floor behind them up at their top) are left out. Tiles are the scene's own (its map's x, y).", ""]
    total = 0
    for s in args or sorted(W):
        size = (W.get(s) or {}).get("size") or (10 ** 4, 10 ** 4)
        got = report(s, size)
        bad = [g for g in got if g["open_back"]]
        total += len(bad)
        lines += ["## %s: %d of %d lumps open behind" % (s, len(bad), len(got)), ""]
        for g in sorted(got, key=lambda g: (not g["open_back"], g["box"][1], g["box"][0])):
            if g["open_back"] or g["thin_side"]:
                lines.append("- tiles %s, %s high: N %.0f / S %.0f / E %.0f / W %.0f%s%s" % (
                    g["box"], g["height"], g["faces"]["N"], g["faces"]["S"], g["faces"]["E"], g["faces"]["W"],
                    "  **open behind**" if g["open_back"] else "", "  (a side thin)" if g["thin_side"] else ""))
        lines.append("")
    print("\n".join(lines))
    print("open behind in all:", total)
    if md:
        open(md, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
