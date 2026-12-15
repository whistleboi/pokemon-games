"""Paldea's steep faces for the ride's High Jump and Glide (F11, 12-12) -> assets/data/paldea_rides.json.

    python -I -X utf8 dev/builders/paldea_rides.py      (after build_town_maps.py --only=paldea)

Every "/" line of Paldea's live-3D maps (a steep face 1-3 tiles across, kitakami too) with how much higher its far end is than its
near end, from the scene's own heights (assets/3d/paldea/P_*.npz "pre_wh"):
    {area: {"x,y,e" or "x,y,s": tiles up}}    x, y: the line's west / north tile; e: it runs east, s: south
A "!" after the key's number is a drop you could not walk back from on foot (a pocket with no way out): the glide stays
off there, so nobody lands somewhere they can't leave before the ride climbs. src/world/paldea_rides.py reads it."""
import collections
import json
import os

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "assets", "data", "paldea_rides.json")
RUN = 3
SHUT = set("c/o~Tr#q")
# (the Terarium's routes: a route's "/" needs no "rock_climb"; their lines are the Synchro Machine's jumps and glides, 12-15)
TERARIUM = {"SAVANNA_BIOME", "COASTAL_BIOME", "CANYON_BIOME", "POLAR_BIOME", "CHARGESTONE_CAVERN", "TORCHLIT_LABYRINTH"}


def maps():
    with open(os.path.join(ROOT, "assets", "data", "town_maps.json"), encoding="utf-8") as f:
        m = json.load(f)
    return m.get("towns", m)


def pockets(art, way):
    """Each tile's walked pocket (0: not walked), on foot only; the pockets with a way out (or the biggest)."""
    H, W = len(art), len(art[0])
    own = np.zeros((H, W), int)
    out, size, n = set(), collections.Counter(), 0
    for y in range(H):
        for x in range(W):
            if own[y, x] or not way(x, y):
                continue
            n += 1
            own[y, x] = n
            q = [(x, y)]
            while q:
                cx, cy = q.pop()
                size[n] += 1
                if art[cy][cx] in "^v<>":
                    out.add(n)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = cx + dx, cy + dy
                    if 0 <= a < W and 0 <= b < H and not own[b, a] and way(a, b):
                        own[b, a] = n
                        q.append((a, b))
    if size:
        out.add(size.most_common(1)[0][0])
    return own, out


def lines(m, wh):
    """[(x, y, axis, the far end's rise, near tile, far tile)] of a map's "/" lines."""
    art = m["art"]
    H, W = len(art), len(art[0])
    out = []
    for y in range(H):
        for x in range(W):
            if art[y][x] != "/":
                continue
            for dx, dy, ax in ((1, 0, "e"), (0, 1, "s")):
                a, b = x - dx, y - dy
                if a < 0 or b < 0 or art[b][a] in SHUT:
                    continue
                cx, cy, n = x, y, 0
                while cx < W and cy < H and art[cy][cx] == "/":
                    cx, cy, n = cx + dx, cy + dy, n + 1
                if n > RUN or cx >= W or cy >= H or art[cy][cx] in SHUT:
                    continue
                d = float(wh[cy][cx] - wh[b][a])
                if d == d:
                    out.append((x, y, ax, round(d, 1), (a, b), (cx, cy)))
    return out


def build(report=False):
    out = {}
    for key, m in maps().items():
        pic = os.path.basename(str(((m.get("roofs") or {}).get("_picture") or {}).get("f", "")))
        path = os.path.join(ROOT, "assets", "3d", "paldea", pic[:-4] + ".npz")
        if not (m.get("rock_climb") or key in TERARIUM) or not pic.startswith("P_") or not os.path.isfile(path):
            continue
        with np.load(path, allow_pickle=True) as z:
            wh = z["pre_wh"] if "pre_wh" in z.files else None
        if wh is None or wh.shape != (len(m["art"]), len(m["art"][0])):
            print("no heights:", key)
            continue
        art = m["art"]
        own, fine = pockets(art, lambda x, y: art[y][x] not in SHUT)
        got = lines(m, wh)
        downs = [((own[a[1], a[0]], own[b[1], b[0]]) if d < 0 else (own[b[1], b[0]], own[a[1], a[0]])) for *_x, d, a, b in got]
        safe = set(fine)   # (a pocket you can leave: a way out on foot, or a glide on into one that has)
        while True:
            more = {hi for hi, lo in downs if lo in safe} - safe
            if not more:
                break
            safe |= more
        rec = {}
        for (x, y, ax, d, a, b), (hi, lo) in zip(got, downs):
            rec["%d,%d,%s%s" % (x, y, ax, "" if lo in safe or lo == hi else "!")] = d
        if rec:
            out[key] = rec
        if report:
            bad = sum(k.endswith("!") for k in rec)
            join = sum(hi != lo for hi, lo in downs)
            print("%-28s %4d lines, %3d between pockets, %3d no glide" % (key, len(rec), join, bad))
    return out


if __name__ == "__main__":
    data = build(report=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(' "%s": %s' % (k, json.dumps(v, separators=(",", ":"))) for k, v in sorted(data.items())) + "\n}\n")
    print("wrote", OUT, len(data), "maps,", sum(len(v) for v in data.values()), "lines,", os.path.getsize(OUT), "bytes")
