"""paldea_water_fix.py (12-17, Systems 2, Paldea lockdown batch 1): ground you walked with the water drawn over your head.

Each walked tile whose ground the game puts more than 1.6 m under the water drawn there (the scene's own water, the water
file's sheets and Scarlet's own sea models, paldea_lockdown.water_top) is one of two things:
  land - the scene draws ground 1.2 m+ over that water (a rock island's top in the Coastal Biome, its stored height 0 m):
         you stand on the lowest such ground (assets/3d/paldea/_lifted.json, as the rock lifts);
  sea  - nothing over the water: the sea bed you walked along, as Scarlet's sea covers it. It turns to water you swim on
         (dev/builders/town_maps/paldea_sea_beds.json, which paldea.py lays on the export's rows) and the scene's stored
         heights put you on the water's top (pre_low, pre_wh), as surf_on_top.py does for the rest of the water.
Only plain ground turns to sea (not exits, doors or people's spots: those are listed). Faces come from the ground sweep:
    SWEEP=sv_ DUMP=1 bash dev/checks/run.sh live3d_ground
    python -X utf8 dev/tools/paldea_water_fix.py [write]        (without write: counts only)
    python -X utf8 dev/tools/paldea_water_fix.py swim [write]   (batch 2: water swum under its own top, laid on it)
"""
import importlib.util
import json
import os
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("paldea_lockdown", os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_lockdown.py"))
PL = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PL)
OVER, LAND, HIGH = 0.8, 0.6, 60.0   # (tiles: water over your head; land over the water; no higher than this - the sky's dome)
WRITE = "write" in sys.argv
BEDS = "dev/builders/town_maps/paldea_sea_beds.json"
LIFTED = "assets/3d/paldea/_lifted.json"
PLAIN = '.",s'

PL.load_sweep()
D = PL.DUMP
if "swim" in sys.argv:
    D = {}
beds = json.load(open(BEDS, encoding="utf-8")) if os.path.exists(BEDS) else {}
lifted = json.load(open(LIFTED, encoding="utf-8"))
left, tot = {}, [0, 0]
for n, e in ([] if "swim" in sys.argv else PL.GEO.items()):
    if not e.get("outdoor"):
        continue
    key, room, m = PL.grid_of(e)
    path = "assets/3d/paldea/%s.npz" % e["scene"]
    if m is None or not os.path.exists(path):
        continue
    art = m["art"]
    op, swim, climb, A = PL.kinds(art, m)
    z = dict(np.load(path))
    wh = z["pre_wh"].astype("f8")
    H, W = wh.shape
    top, _sea = PL.water_top(path, (H, W))
    pn = PL.place_name(key, room)
    dd = D[pn][2] if pn in D else {}
    lift, sea, odd = {}, [], []
    for y in range(min(H, len(art))):
        for x in range(min(W, len(art[y]))):
            t = top[y, x]
            if not op[y, x] or climb[y, x] or not t == t:
                continue
            h = dd[(x, y)][0] if (x, y) in dd else wh[y, x]
            if not h == h or t - h <= OVER:
                continue
            land = [float(f[0]) for f in (dd.get((x, y)) or ((),))[2] if not f[4] and t + LAND <= f[0] <= t + HIGH] if (x, y) in dd else []
            if land:
                lift[(x, y)] = round(min(land), 2)
            elif art[y][x] in PLAIN:
                sea.append((x, y, float(t)))
            else:
                odd.append((x, y, art[y][x]))
    if not (lift or sea or odd):
        continue
    tot[0] += len(lift)
    tot[1] += len(sea)
    print("%-22s land %5d  sea %5d  left %s" % (n, len(lift), len(sea), odd[:6]), flush=True)
    if odd:
        left[n] = odd
    if not WRITE:
        continue
    sc = e["scene"]
    if lift:
        have = {tuple(t): h for t, h in lifted.get(sc, [])}
        have.update(lift)
        for x, y, _t in sea:
            have.pop((x, y), None)
        lifted[sc] = [[list(t), h] for t, h in sorted(have.items(), key=lambda kv: (kv[0][1], kv[0][0]))]
    if sea:
        if sc in lifted:
            S = {(x, y) for x, y, _t in sea}
            lifted[sc] = [r for r in lifted[sc] if tuple(r[0]) not in S]
        old = {tuple(t) for t in beds.get(n, [])}
        beds[n] = sorted(old | {(x, y) for x, y, _t in sea}, key=lambda p: (p[1], p[0]))
        for x, y, t in sea:
            z["pre_low"][y, x] = True
            z["pre_wh"][y, x] = t
        np.savez_compressed(path, **z)
print("land %d, sea %d" % tuple(tot))
if WRITE and "swim" not in sys.argv:
    json.dump({k: [list(p) for p in v] for k, v in sorted(beds.items())}, open(BEDS, "w", encoding="utf-8"), separators=(",", ":"))
    with open(LIFTED, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lifted, f, indent=2)   # (as the file was)
    print("written:", BEDS, LIFTED, "and the scenes' stored heights")


def swim_on_top(write):
    """(batch 2) Water you swim whose stored height lies off the water drawn there (the Coastal Biome's sea, 90 m down; the
    Underdepths' clear lake, a metre or two over it):
    laid on the top, where the water is level round the tile (not a fall's face: those keep theirs), as surf_on_top.py."""
    n_all = 0
    for n, e in PL.GEO.items():
        if not e.get("outdoor"):
            continue
        key, room, m = PL.grid_of(e)
        path = "assets/3d/paldea/%s.npz" % e["scene"]
        if m is None or not os.path.exists(path):
            continue
        z = dict(np.load(path))
        wh, pl = z["pre_wh"], z["pre_low"]
        top, _ = PL.water_top(path, wh.shape)
        _op, swim, _cl, _A = PL.kinds(m["art"], m)
        if swim.shape != wh.shape:
            continue
        wp = "assets/3d/paldea/water/%s.npz" % e["scene"]
        wet = {(int(x), int(y)) for x, y, _h in np.load(wp)["wet"]} if os.path.exists(wp) else set()
        T = np.where(top == top, top, -1e9)
        hi = T.copy()
        lo = np.where(top == top, top, 1e9)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                hi = np.maximum(hi, np.roll(np.roll(T, dy, 0), dx, 1))
                lo = np.minimum(lo, np.roll(np.roll(np.where(top == top, top, 1e9), dy, 0), dx, 1))
        fix = swim & pl & (top == top) & (np.abs(wh - top) > 0.3) & (hi - lo < 0.5)
        for x, y in wet:
            if 0 <= y < fix.shape[0] and 0 <= x < fix.shape[1]:
                fix[y, x] = False
        k = int(fix.sum())
        if not k:
            continue
        n_all += k
        print("%-22s swim laid on top %6d" % (n, k), flush=True)
        if write:
            z["pre_wh"] = np.where(fix, top, wh).astype(wh.dtype)
            np.savez_compressed(path, **z)
    print("swim laid on top:", n_all)


if "swim" in sys.argv:
    swim_on_top(WRITE)
