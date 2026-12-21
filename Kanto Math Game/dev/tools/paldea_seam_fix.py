"""paldea_seam_fix.py (12-17, Systems 2, Paldea lockdown batches 3-4): where two maps meet, the ground on both sides one surface.

Two scenes cut from Scarlet's one ground can each stand you on a different surface at the same spot - a cliff's top in one,
its foot in the other - so a crossing lifted or dropped you 4-30 m (batch 3), and the two maps' tiles side by side across a
seam stood apart (batch 4). Where one side's scene draws a surface at the other side's height there (the ground sweep's
faces), the tile moves onto it - the side whose move keeps it nearest its own neighbours, and only when that leaves it
within STEP of them (else the seam is held, listed). The moves go to assets/3d/paldea/_lifted.json, as the rock lifts.
Area Zero's rings and the Underdepths' warps are the story's own drops: held.
    python -X utf8 dev/tools/paldea_seam_fix.py cross|seam [write] [list]
    python -X utf8 dev/tools/paldea_seam_fix.py cliff [write]        (batch 5: cliffs inside a map)
    python -X utf8 dev/tools/paldea_seam_fix.py settle BEFORE.pkl [write]   (batch 6: what 1-5 buried, from a sweep before and after)
"""
import collections
import importlib.util
import json
import os
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("paldea_lockdown", os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_lockdown.py"))
PL = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PL)
STEP, NEAR = 1.0, 1.0   # (tiles: a crossing's step; how far a moved tile may then stand from any of its own neighbours)
LIFTED = "assets/3d/paldea/_lifted.json"
WRITE = "write" in sys.argv
MODE = "seam" if "seam" in sys.argv else "drops" if "drops" in sys.argv else "cross"   # (drops: no moves, only the drop list)
HELD = ("AREA_ZERO_", "UNDERDEPTHS_")

PL.load_sweep()
DUMP = dict(PL.DUMP)
PL.DUMP.clear()
PL.SWEEP.clear()
rep, seams = ({}, {}) if "cliff" in sys.argv or "settle" in sys.argv else PL.measure(sweep=False, log=lambda *_a: None)   # (the heights as the game stands you now: stored, lifts, canals)
H = {}


def heights(n):
    """{(x, y): height} the game stands you at now (stored + lifts + canals), and the sweep's faces per tile."""
    if n not in H:
        e = PL.GEO[n]
        key, room, m = PL.grid_of(e)
        z = np.load("assets/3d/paldea/%s.npz" % e["scene"])
        wh = z["pre_wh"].astype("f8")
        for (x, y), h in PL.LIFTS().get(e["scene"], {}).items():
            if 0 <= y < wh.shape[0] and 0 <= x < wh.shape[1]:
                wh[y, x] = h
        pn = None
        for c in ([key + ":" + room] if room else [key, key + "#0"]):
            if c in DUMP:
                pn = c
                break
        op, _sw, _cl, _A = PL.kinds(m["art"], m)
        H[n] = (wh, DUMP[pn][2] if pn else {}, m, op, e["scene"])
    return H[n]


def own_far(n, x, y, h, skip):
    """How far height h would stand from the furthest of the tile's own walked neighbours."""
    wh, _f, m, op, _s = heights(n)
    v = [wh[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
         if 0 <= y + dy < wh.shape[0] and 0 <= x + dx < wh.shape[1] and op[y + dy, x + dx] and (x + dx, y + dy) not in skip
         and wh[y + dy, x + dx] == wh[y + dy, x + dx]]
    return max(abs(h - float(q)) for q in v) if v else None


def best(n, x, y, want, skip):
    """The surface the scene draws at (x, y) within STEP of `want`, and how far it would stand from its own neighbours."""
    wh, faces, _m, _op, _s = heights(n)
    f = [float(v[0]) for v in (faces.get((x, y)) or (0, 0, ()))[2] if not v[4] and abs(v[0] - want) <= STEP]
    if not f:
        return None
    h = min(f, key=lambda v: abs(v - want))
    far = own_far(n, x, y, h, skip)
    return h, (far if far is not None else 0.0)


def seam_pairs(a, b):
    """Walked tiles of a and of b side by side in the world (each open in its own map only), 2-8 m apart."""
    out = []
    wa, _fa, _ma, oa, _sa = heights(a)
    wb, _fb, _mb, ob, _sb = heights(b)
    pa = [int(round(PL.GEO[a]["origin"][0] / 2)), int(round(-PL.GEO[a]["origin"][1] / 2))]
    pb = [int(round(PL.GEO[b]["origin"][0] / 2)), int(round(-PL.GEO[b]["origin"][1] / 2))]
    ox, oy = pb[0] - pa[0], pb[1] - pa[1]   # (b's (0, 0) in a's tiles)

    def b_open(x, y):   # (a's tile (x, y) in b)
        u, v = x - ox, y - oy
        return 0 <= v < ob.shape[0] and 0 <= u < ob.shape[1] and ob[v, u]
    ys, xs = np.nonzero(oa)
    for x, y in zip(xs.tolist(), ys.tolist()):
        if b_open(x, y):
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x2, y2 = x + dx, y + dy
            if not b_open(x2, y2) or (0 <= y2 < oa.shape[0] and 0 <= x2 < oa.shape[1] and oa[y2, x2]):
                continue
            ha, hb = wa[y, x], wb[y2 - oy, x2 - ox]
            if ha == ha and hb == hb and STEP < abs(ha - hb) < PL.LAYER:
                out.append((a, (x, y), b, (x2 - ox, y2 - oy)))
    return out


pairs = []   # (map a, tile a, map b, tile b): the two tiles that should stand at one height
for k, r in seams.items():
    if MODE == "cross" and ">" in k:
        a, b = k.split(">")
        if a.startswith(HELD) and b.startswith(HELD):
            continue
        ma = heights(a)[2]
        for x, y, _dh in r.get("cross_step", []):
            to = (ma.get("edge_to") or {}).get("%d,%d" % (x, y))
            if to:
                pairs.append((a, (x, y), b, tuple(to)))
    if MODE == "seam" and "|" in k and (r.get("step") or 0):
        a, b = k.split("|")
        if a.startswith(HELD) and b.startswith(HELD):
            continue
        pairs += seam_pairs(a, b)
moves, held = {}, collections.Counter()
for a, ta, b, tb in pairs:
    wa, wb = heights(a)[0], heights(b)[0]
    ha, hb = float(wa[ta[1], ta[0]]), float(wb[tb[1], tb[0]])
    if not (ha == ha and hb == hb) or abs(ha - hb) <= STEP:
        continue
    ca = best(a, ta[0], ta[1], hb, {ta})   # (a's tile onto b's height)
    cb = best(b, tb[0], tb[1], ha, {tb})   # (b's tile onto a's height)
    opts = [(c[1], n, t, c[0]) for c, n, t in ((ca, a, ta), (cb, b, tb)) if c and c[1] <= NEAR]
    if not opts:
        held["%s/%s" % (a, b)] += 1
        continue
    _cost, n, t, h = min(opts)
    moves.setdefault(n, {})[t] = round(h, 2)
print("%s: %d pairs, %d tiles moved, held %d" % (MODE, len(pairs), sum(len(v) for v in moves.values()), sum(held.values())))
for n, v in sorted(moves.items(), key=lambda kv: -len(kv[1])):
    print("   %-22s %d" % (n, len(v)))
print("held:", held.most_common(12))
if "list" in sys.argv:   # (the held seams for the report: kanto_handoff/paldea_check/paldea_lockdown.md)
    print("| maps | %s held |\n|---|---:|" % MODE)
    for k, v in held.most_common():
        print("| %s | %d |" % (k.replace("/", " > " if MODE == "cross" else " / "), v))
if WRITE and moves and "cliff" not in sys.argv and "settle" not in sys.argv:
    lifted = json.load(open(LIFTED, encoding="utf-8"))
    for n, v in moves.items():
        sc = heights(n)[4]
        have = {tuple(t): h for t, h in lifted.get(sc, [])}
        have.update(v)
        lifted[sc] = [[list(t), h] for t, h in sorted(have.items(), key=lambda kv: (kv[0][1], kv[0][0]))]
    with open(LIFTED, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lifted, f, indent=2)
    print("written:", LIFTED)


def cliffs(write):
    """(batch 5) Inside one map, walked tiles side by side over 4 m apart. (a) where one tile's scene draws the other's height
    too (it stood on a rock's top, a ledge's foot...), it moves there when no own neighbour is then a cliff away - in passes, as
    each move settles the next; (b) the rest are Scarlet's cliffs, which you drop off but never walk up: written to
    assets/3d/paldea/_cliffs.json {scene: [[x, y, dx, dy, metres]]} (from the high tile down) for the free movement to use."""
    CL = PL.CLIFF
    moves, real = {}, {}
    for n, e in PL.GEO.items():
        if not e.get("outdoor") or PL.grid_of(e)[2] is None or not os.path.exists("assets/3d/paldea/%s.npz" % e["scene"]):
            continue
        wh, faces, m, op, sc = heights(n)
        if wh.shape != op.shape:
            continue
        _o, _s, climb, _A = PL.kinds(m["art"], m)
        ok = op & ~climb & (wh == wh)
        W = wh.copy()
        top, _sea = PL.water_top("assets/3d/paldea/%s.npz" % sc, W.shape)
        near_edge = set()   # (a crossing's tiles and two round them keep their height: the seams were settled in batches 3-4)
        for k in (m.get("edge_to") or {}):
            ex, ey = map(int, k.split(","))
            near_edge.update((ex + i, ey + j) for i in range(-2, 3) for j in range(-2, 3))
        mv = {}

        def far(x, y, h):
            v = [abs(h - W[y + dy, x + dx]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                 if 0 <= y + dy < W.shape[0] and 0 <= x + dx < W.shape[1] and ok[y + dy, x + dx]]
            return max(v) if v else 0.0
        for _p in range(4):
            changed = 0
            ys, xs = np.nonzero(ok)
            for x, y in zip(xs.tolist(), ys.tolist()):
                if far(x, y, W[y, x]) <= CL or (x, y) in near_edge:
                    continue
                fs = [float(v[0]) for v in (faces.get((x, y)) or (0, 0, ()))[2] if not v[4]]
                cands = [(far(x, y, f), f) for f in fs if abs(f - W[y, x]) > STEP and not top[y, x] - f > 0.4]
                if cands:
                    c, f = min(cands)
                    if c <= CL:
                        W[y, x] = f
                        mv[(x, y)] = round(f, 2)
                        changed += 1
            if not changed:
                break
        if mv:
            moves[n] = mv
        R = []
        for dx, dy in ((1, 0), (0, 1)):
            a = ok[:W.shape[0] - dy, :W.shape[1] - dx] & ok[dy:, dx:]
            d = W[dy:, dx:] - W[:W.shape[0] - dy, :W.shape[1] - dx]
            ys, xs = np.nonzero(a & (np.abs(d) > CL))
            for x, y in zip(xs.tolist(), ys.tolist()):
                dd = float(d[y, x])
                R.append([x, y, dx, dy, round(dd * 2, 1)] if dd < 0 else [x + dx, y + dy, -dx, -dy, round(-dd * 2, 1)])
        if R:
            real[sc] = R
        print("%-22s moved %5d  cliffs %5d" % (n, len(mv), len(R)), flush=True)
    print("moved %d, cliffs %d" % (sum(len(v) for v in moves.values()), sum(len(v) for v in real.values())))
    if write:
        lifted = json.load(open(LIFTED, encoding="utf-8"))
        for n, v in moves.items():
            sc = heights(n)[4]
            have = {tuple(t): h for t, h in lifted.get(sc, [])}
            have.update(v)
            lifted[sc] = [[list(t), h] for t, h in sorted(have.items(), key=lambda kv: (kv[0][1], kv[0][0]))]
        with open(LIFTED, "w", encoding="utf-8", newline="\n") as f:
            json.dump(lifted, f, indent=2)
        with open("assets/3d/paldea/_cliffs.json", "w", encoding="utf-8", newline="\n") as f:
            json.dump(dict(sorted(real.items())), f, separators=(",", ":"))
        print("written:", LIFTED, "assets/3d/paldea/_cliffs.json")


if "cliff" in sys.argv:
    cliffs(WRITE)


def settle(write, before):
    """(batch 6) Tiles batches 1-5 moved that the new ground sweep finds buried (a rock 0.6-3.4 m over your head) and the sweep
    before them did not: land goes back to its height before; water laid under an ice floe (Polar) stands on the floe instead,
    as Scarlet's floes are walked (out of paldea_sea_beds.json, the stored heights back to land)."""
    import pickle
    A, B = pickle.load(open(before, "rb")), pickle.load(open("dev/checks/out/dump_sv.pkl", "rb"))

    def buried(v):
        return any(f[3] and not f[4] and 0.3 <= f[0] - v[0] <= 1.7 for f in v[2])
    beds = json.load(open("dev/builders/town_maps/paldea_sea_beds.json", encoding="utf-8"))
    lifted = json.load(open(LIFTED, encoding="utf-8"))
    by_scene = {e["scene"]: n for n, e in PL.GEO.items() if e.get("outdoor")}
    back, floe, log = collections.Counter(), collections.Counter(), []
    tops = {}

    def top_of(sc):
        if sc not in tops:
            p = "assets/3d/paldea/%s.npz" % sc
            tops[sc] = PL.water_top(p, np.load(p)["pre_wh"].shape)[0]
        return tops[sc]
    for p, (sc, _o, tb) in B.items():
        sc = sc[:-4] if sc.endswith(".npz") else sc
        n = by_scene.get(sc)
        ta = A.get(p, (0, 0, {}))[2]
        if n is None:
            continue
        have = {tuple(t): h for t, h in lifted.get(sc, [])}
        bset = {tuple(t) for t in beds.get(n, [])}
        z = None
        for t, v in tb.items():
            if not buried(v) or t not in ta or buried(ta[t]) or abs(v[0] - ta[t][0]) < 0.05:
                continue
            if v[1] == "o" and t not in bset:   # (laid on the water in batch 2, a low rock over it: you swim under, held)
                log.append([n, list(t), "held: swims under a rock", round(float(v[0]), 2), round(float(v[0]), 2)])
                continue
            up = [float(f[0]) for f in v[2] if f[3] and not f[4] and 0.3 <= f[0] - v[0] <= 1.7]
            nb = [tb[q][0] for q in ((t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)) if q in tb and not buried(tb[q])]
            on_top = min(up) if up and all(abs(min(up) - q) <= PL.CLIFF for q in nb) else None
            if t in bset:
                if z is None:
                    z = dict(np.load("assets/3d/paldea/%s.npz" % sc))
                bset.discard(t)
                z["pre_low"][t[1], t[0]] = False
                z["pre_wh"][t[1], t[0]] = min(up)
                floe[n] += 1
                log.append([n, list(t), "onto the floe", round(float(v[0]), 2), round(min(up), 2)])
            elif on_top is not None:
                have[t] = round(on_top, 2)
                back[n + " onto the top"] += 1
                log.append([n, list(t), "onto the top", round(float(v[0]), 2), round(on_top, 2)])
            elif t in have and not ta[t][1] == "o" and not top_of(sc)[t[1], t[0]] - ta[t][0] > 0.8:   # (never back under water)
                have[t] = round(float(ta[t][0]), 2)
                back[n] += 1
                log.append([n, list(t), "back to before", round(float(v[0]), 2), round(float(ta[t][0]), 2)])
        lifted[sc] = [[list(t), h] for t, h in sorted(have.items(), key=lambda kv: (kv[0][1], kv[0][0]))] if have else lifted.get(sc, [])
        if n in beds:
            beds[n] = sorted(bset, key=lambda q: (q[1], q[0]))
        if write and z is not None:
            np.savez_compressed("assets/3d/paldea/%s.npz" % sc, **z)
    print("back to their height:", dict(back), "onto the floe:", dict(floe))
    json.dump(log, open("dev/checks/out/settle_log.json", "w", encoding="utf-8"))
    if write:
        with open(LIFTED, "w", encoding="utf-8", newline="\n") as f:
            json.dump(lifted, f, indent=2)
        json.dump({k: [list(q) for q in v] for k, v in sorted(beds.items())}, open("dev/builders/town_maps/paldea_sea_beds.json", "w", encoding="utf-8"), separators=(",", ":"))
        print("written")


if "settle" in sys.argv:
    settle(WRITE, next(a for a in sys.argv if a.endswith(".pkl")))


def seam_drops(write):
    """(12-18, Jordan on the held crossings: "Drop down, can't climb") Every crossing between two maps a step or more apart
    is a one-way drop, as Scarlet's cliffs are: from the high side you hop down to the lower map; from below it's shut
    (round by the path, or up on Koraidon / Miraidon once it climbs). Written beside the in-scene drops, in
    assets/3d/paldea/_cliffs.json "_seams": [[high map, x, y, low map, x, y, metres]] (town-map keys, the edge tiles)."""
    PL.measure(sweep=False, log=lambda *a: None)
    rows = sorted({tuple(r[:6]): r for r in PL.STEPS}.values())
    print("crossings a step or more apart: %d (%d maps meeting)" % (len(rows), len({(r[0], r[3]) for r in rows})))
    # Only where the low map has another way up to the high one: a crossing that is every way between the two (a cave
    # mouth, a city gate, Area Zero's descent) is a passage, not a cliff beside a path - shut, it would strand you. Those
    # stay open both ways and held, listed for the report.
    up = collections.defaultdict(set)
    for r in rows:
        up[(r[3], r[0])].add((r[4], r[5]))
    only = {}
    for (lo, hi), s in up.items():
        m = PL.TM[lo.split(":")[0]]
        m = (m.get("rooms") or {}).get(lo.split(":")[1]) if ":" in lo else m
        chars = {c for c, v in (m.get("exits") or {}).items() if v == hi}
        ways = {(x, y) for y, row in enumerate(m["art"]) for x, c in enumerate(row) if c in chars}
        if ways and ways <= s:
            only[(lo, hi)] = len(ways)
    rows = [r for r in rows if (r[3], r[0]) not in only]
    print("the only way between two maps, held open (%d): %s" % (len(only), sorted(only.items())))
    print("one-way drops: %d (%d maps meeting)" % (len(rows), len({(r[0], r[3]) for r in rows})))
    if write:
        path = PL.DROPS_FILE
        have = json.load(open(path, encoding="utf-8"))
        have["_seams"] = rows
        have["_passages"] = [[lo, hi, n] for (lo, hi), n in sorted(only.items())]
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(dict(sorted(have.items())), f, separators=(",", ":"))
        print("written:", path)


if "drops" in sys.argv:
    seam_drops(WRITE)
