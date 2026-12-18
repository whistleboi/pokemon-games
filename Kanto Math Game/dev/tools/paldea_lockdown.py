"""paldea_lockdown.py - every Paldea scene's ground, water, cliffs and seams, measured from the files the game walks (12-17, hub /
Jordan: "lock down the height leveling, water levels, cliffs, etc. for paldea maps so we have all that data before" a seamless
open world). No 3D card: each scene's stored walk heights (pre_wh, svexport3d.prebake), its water faces (the export's water
blue, live3d.is_water_sheet) and sea sheet (water/<scene>.npz quads), our walk grids (town_maps.json art) and the export's
own grids (paldea_geo.json rows), placed in the world by paldea_geo's origins (x0 east, n1 north, 2 m tiles, rows run south).

    python dev/tools/paldea_lockdown.py [OUT.json] [--pics DIR]     (game folder)

Writes {scene: counts and up to 200 tiles of each kind}, {seams: ...}; the suite paldea_lockdown compares the counts with
dev/checks/paldea_lockdown.json (the locked numbers) and fails on any rise. Heights are in tiles (1 = 2 m), as the scenes."""
import json
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.getcwd())
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame   # noqa: E402

if pygame.display.get_surface() is None:   # (run alone; inside a check the game's window is already there)
    pygame.init()
    pygame.display.set_mode((1, 1))
from src.dungeon import live3d   # noqa: E402

GEO = json.load(open("dev/builders/town_maps/paldea_geo.json", encoding="utf-8"))
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
SEA = 13.5          # Scarlet's sea, 27 m (kanto_handoff/paldea_rom_tools/sea_level.py)
STEP = 1.0          # a step you walk: 2 m (svgrid's steep rule); more is steep, at a seam a step
CLIFF = 2.0         # 4 m between two walked tiles side by side: a cliff you walk off
GAP = 0.05          # two scenes' ground at one spot: the same to 10 cm
LAYER = 4.0         # two open tiles side by side, 8 m or more apart: two layers (a cave under a field), not a seam
WATER_NEAR = 0.15   # water drawn this far over your feet: you wade (30 cm)
OVER_HEAD = 0.8     # this far: it's over your head (1.6 m)
KEEP = 200
DROPS_FILE = "assets/3d/paldea/_cliffs.json"   # "_seams": [[high map, x, y, low map, x, y, metres]] (12-18, Jordan: drop down, can't climb)
STEPS = []          # (every crossing a step apart, as the last seams() found it: the drop writer's list)
DROPS, PASSES = set(), set()


def drops():
    """The crossings written as one-way drops: {(high map, x, y, low map, x, y)}."""
    try:
        return {tuple(r[:6]) for r in json.load(open(DROPS_FILE, encoding="utf-8")).get("_seams", [])}
    except (OSError, ValueError):
        return set()


def passages():
    """{(low map, high map)}: two maps whose every way between is a step apart - a cave mouth, a gate, Area Zero's descent -
    held open both ways (DROPS_FILE "_passages"), as shutting the way up would strand you."""
    try:
        return {(r[0], r[1]) for r in json.load(open(DROPS_FILE, encoding="utf-8")).get("_passages", [])}
    except (OSError, ValueError):
        return set()
DUMP = {}           # the ground sweep's dump (live3d_ground SWEEP=sv_ DUMP=1): the height the game stands you at, per tile
SWEEP = {}          # and its counts per place (sweep_sv.jsonl)


def load_sweep(folder="dev/checks/out"):
    import pickle
    p = os.path.join(folder, "dump_sv.pkl")
    if os.path.exists(p):
        DUMP.update(pickle.load(open(p, "rb")))
    q = os.path.join(folder, "sweep_sv.jsonl")
    if os.path.exists(q):
        for line in open(q, encoding="utf-8"):
            r = json.loads(line)
            SWEEP[r["place"]] = {k[2:]: r[k] for k in r if k.startswith("n_")} | {"hops": r.get("hops", 0), "tiles": r["tiles"]}


_LIFTS = {}


def LIFTS():
    """assets/3d/paldea/_lifted.json {scene: {(x, y): height}}, read once."""
    if not _LIFTS:
        p = "assets/3d/paldea/_lifted.json"
        for sc, rows in (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}).items():
            _LIFTS[sc] = {tuple(t): float(h) for t, h in rows}
    return _LIFTS


def place_name(key, room):
    for n in ([key + ":" + room] if room else [key, key + "#0"]):
        if n in DUMP or n in SWEEP:
            return n
    return None


def world(e):
    """paldea: the mainland and Area Zero; kitakami; terarium (each its own coordinates)."""
    z = e["zone"]
    return "terarium" if z.startswith(("a_su02", "a_su2")) else "kitakami" if z.startswith("a_su01") else "paldea"


def grid_of(e):
    """Our walk grid for a geo map (town_maps art whose picture is its scene), or None."""
    want = "sv_ground/%s.png" % e["scene"]
    for k, m in TM.items():
        for room, r in [(None, m)] + list((m.get("rooms") or {}).items()):
            if str((((r or {}).get("roofs") or {}).get("_picture") or {}).get("f") or "") == want and r.get("art"):
                return k, room, r
    return None, None, None


def kinds(art, m):
    """open (walked), swim (water you swim), climb, per tile."""
    ex, surf = m.get("exits") or {}, set(m.get("surf_exits") or ())
    A = np.array([list(r) for r in art])
    swim = (A == "o") | np.isin(A, list(surf))
    climb = A == "/"
    shut = A == "c"
    return ~shut & ~swim, swim, climb, A


def is_water(rgba):
    """The game's water blue (live3d.is_water_sheet), or a see-through blue part drawn as water - the Underdepths' clear
    lake (12-17: the game draws it as a plain part, so its test leaves it out; you swim it all the same)."""
    if live3d.is_water_sheet(rgba):
        return True
    if rgba.shape[0] > 64 or rgba.shape[1] > 64 or not (rgba[..., 3] < 255).any():
        return False
    r, g, b = (float(rgba[..., k].mean()) for k in range(3))
    return b - r > 60 and g - r > 30


def water_top(path, shape):
    """Per tile, the highest water face (rivers, lakes, falls) over its middle; NaN where none. And the sea sheet's height."""
    data = np.load(path)
    H, W = shape
    top = np.full(shape, np.nan)
    for f in data.files:
        if not f.startswith("k") or not f[1:].isdigit():
            continue
        i = f[1:]
        try:
            verts, _c, rgba = live3d._part(data, i)
        except Exception:
            continue
        if not is_water(rgba):
            continue
        _tri_fill(top, verts[:, :3].reshape(-1, 3, 3).astype("f8"))
    sea = None
    wp = os.path.join(os.path.dirname(path), "water", os.path.basename(path))
    if os.path.exists(wp):   # (water_dress: the sea's sheet - Scarlet's 13.5 on the mainland - and Kitakami's and the Terarium's
        wd = np.load(wp)     #  lakes and rivers, each rectangle at its own height; "tris" their falls and bends)
        q = wd["quads"]
        for xa, za, xb, zb, y in q:
            x0, x1 = int(max(0, np.floor(min(xa, xb)))), int(min(W, np.ceil(max(xa, xb))))
            z0, z1 = int(max(0, np.floor(min(za, zb)))), int(min(H, np.ceil(max(za, zb))))
            if x1 > x0 and z1 > z0:
                top[z0:z1, x0:x1] = np.fmax(top[z0:z1, x0:x1], y)
        if "tris" in wd.files and len(wd["tris"]):
            _tri_fill(top, wd["tris"].astype("f8"))
        if len(q):
            sea = float(np.min(q[:, 4]))
    return top, sea


def _tri_fill(top, T):
    H, W = top.shape
    if True:
        for a, b, c in T:
            x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0]) - .5))), int(min(W - 1, np.ceil(max(a[0], b[0], c[0]) - .5)))
            z0, z1 = int(max(0, np.floor(min(a[2], b[2], c[2]) - .5))), int(min(H - 1, np.ceil(max(a[2], b[2], c[2]) - .5)))
            if x1 < x0 or z1 < z0:
                continue
            xs, zs = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(z0, z1 + 1) + .5)
            den = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
            if abs(den) < 1e-9:
                continue
            u = ((b[2] - c[2]) * (xs - c[0]) + (c[0] - b[0]) * (zs - c[2])) / den
            v = ((c[2] - a[2]) * (xs - c[0]) + (a[0] - c[0]) * (zs - c[2])) / den
            w = 1 - u - v
            inside = (u >= -1e-3) & (v >= -1e-3) & (w >= -1e-3)
            if inside.any():
                y = u * a[1] + v * b[1] + w * c[1]
                sl = top[z0:z1 + 1, x0:x1 + 1]
                top[z0:z1 + 1, x0:x1 + 1] = np.where(inside, np.fmax(sl, y), sl)


FULL = {}   # (each kind's whole count, for the scene being measured: the lists keep KEEP tiles)


def tiles(mask, n=KEEP, kind=None):
    if kind:
        FULL[kind] = int(mask.sum())
    ys, xs = np.nonzero(mask)
    return [[int(x), int(y)] for x, y in zip(xs[:n], ys[:n])]


def scene_report(name, e):
    path = "assets/3d/paldea/%s.npz" % e["scene"]
    key, room, m = grid_of(e)
    if m is None or not os.path.exists(path):
        return None, None
    z = np.load(path)
    if "pre_wh" not in z.files:
        return None, None
    wh = z["pre_wh"].astype("f8")
    pn = place_name(key, room)
    if pn in DUMP:   # (the game's own standing height where the sweep walked; the stored one elsewhere, water included)
        live = np.full(wh.shape, np.nan)
        for (x, y), v in DUMP[pn][2].items():
            if 0 <= y < wh.shape[0] and 0 <= x < wh.shape[1]:
                live[y, x] = v[0]
        wh = np.where(live == live, live, wh)
    else:   # (no sweep there: the stored heights and the scene folder's lifts over them, as walk_heights reads them)
        for (x, y), h in LIFTS().get(e["scene"], {}).items():
            if 0 <= y < wh.shape[0] and 0 <= x < wh.shape[1]:
                wh[y, x] = h
        wp = os.path.join(os.path.dirname(path), "water", os.path.basename(path))
        if os.path.exists(wp):   # (a canal's bed you wade through or swim on top of: its "wet" heights, as _pre_heights)
            art0, low0 = m["art"], set("o~x" + "".join(m.get("surf_exits") or ()))
            for x, y, h in np.load(wp)["wet"]:
                x, y = int(x), int(y)
                if 0 <= y < wh.shape[0] and 0 <= x < wh.shape[1] and y < len(art0) and x < len(art0[y]):
                    wh[y, x] = float(h) - (0 if art0[y][x] in low0 else live3d.WADE)
    art = m["art"]
    if (len(art), len(art[0])) != wh.shape:
        return {"map": key, "room": room, "error": "grid %dx%d, scene %dx%d" % (len(art[0]), len(art), wh.shape[1], wh.shape[0])}, None
    op, swim, climb, A = kinds(art, m)
    rows = np.array([list(r) for r in e["rows"]]) if e.get("rows") and len(e["rows"]) == len(art) else None
    top, sea = water_top(path, wh.shape)
    has = wh == wh
    R = {"map": key, "room": room, "scene": e["scene"], "world": world(e), "open": int(op.sum()), "swim": int(swim.sum()), "sea": sea,
         "place": pn, "ground": SWEEP.get(pn, {})}
    # 1) ground: open with no stored height (nothing to stand on)
    R["nofloor"] = tiles(op & ~has, kind="nofloor")
    # 2) water
    w_here = top
    R["swim_dry"] = tiles(swim & (w_here != w_here), kind="swim_dry")   # swum, no water drawn there
    d = np.where(swim & (w_here == w_here) & has, wh - w_here, 0.0)
    R["swim_off"] = tiles(np.abs(d) > 0.3, kind="swim_off")   # you swim more than 60 cm off the water you see
    R["swim_off_worst"] = round(float(np.abs(d).max()), 2) if d.size else 0
    deep = op & ~climb & has & (w_here == w_here) & (w_here > wh + OVER_HEAD)
    wade = op & ~climb & has & (w_here == w_here) & (w_here > wh + WATER_NEAR) & ~deep
    R["under_water"] = tiles(deep)   # walked with water drawn over your head
    R["wade"] = tiles(wade)
    R["sea_level"] = sea is None or abs(sea - SEA) < 0.01 if world(e) == "paldea" else True
    # 3) cliffs: two open tiles side by side, a drop over 2 m, no climb wall
    cliff = np.zeros(wh.shape, bool)
    steep = np.zeros(wh.shape, bool)
    worst = 0.0
    for dy, dx in ((0, 1), (1, 0)):
        a = (slice(0, wh.shape[0] - dy), slice(0, wh.shape[1] - dx))
        b = (slice(dy, None), slice(dx, None))
        both = op[a] & op[b] & has[a] & has[b] & ~climb[a] & ~climb[b]
        step = np.where(both, np.abs(wh[a] - wh[b]), 0.0)
        cliff[a] |= step > CLIFF
        steep[a] |= (step > STEP) & (step <= CLIFF)
        worst = max(worst, float(step.max()) if step.size else 0)
    R["cliff_walk"] = tiles(cliff)
    R["cliff_worst"] = round(worst, 2)
    if rows is not None:   # ours against the export's own grid (svgrid's rules on Scarlet's ground)
        R["shut_by_us"] = tiles((rows == ".") & (A == "c"), kind="shut_by_us")
        R["opened_by_us"] = tiles((rows == "c") & op & (A == "."), kind="opened_by_us")
    counts = {k: FULL.get(k, len(v)) for k, v in R.items() if isinstance(v, list)}
    FULL.clear()
    full = {"cliff_walk": int(cliff.sum()), "steep": int(steep.sum()), "under_water": int(deep.sum()), "wade": int(wade.sum()),
            "nofloor": int((op & ~has).sum())}
    R["counts"] = dict(counts, **full)
    return R, (wh, op, swim, w_here, m)


def seams(layers):
    """Where maps of one world meet: the ground on both sides the same, water at one height, crossings landing where you were."""
    out = {}
    by_world = defaultdict(list)
    for n, (e, (wh, op, swim, wtop, m)) in layers.items():
        by_world[world(e)].append(n)
    for wname, names in by_world.items():
        place = {}
        for n in names:
            e = layers[n][0]
            place[n] = (int(round(e["origin"][0] / 2)), int(round(-e["origin"][1] / 2)))   # world tile of the map's (0, 0)
        for i, a in enumerate(names):
            ea, (wa, oa, sa, ta, ma) = layers[a]
            ax, ay = place[a]
            for b in names[i + 1:]:
                eb, (wb, ob, sb, tb, mb) = layers[b]
                bx, by = place[b]
                # overlap box in a's tiles
                ox, oy = bx - ax, by - ay
                x0, y0 = max(0, ox), max(0, oy)
                x1, y1 = min(wa.shape[1], ox + wb.shape[1]), min(wa.shape[0], oy + wb.shape[0])
                if x1 - x0 < 1 or y1 - y0 < 1:
                    continue
                pa = (slice(y0, y1), slice(x0, x1))
                pb = (slice(y0 - oy, y1 - oy), slice(x0 - ox, x1 - ox))
                A_open, B_open = oa[pa], ob[pb]
                A_h, B_h = wa[pa], wb[pb]
                A_sw, B_sw = sa[pa], sb[pb]
                both_open = A_open & B_open
                rec = {}
                rec["open_in_both"] = int(both_open.sum())
                # where a's open ground meets b's (side by side, either way): the step there, and each scene's own ground
                # at the other's tile
                step_bad, gap_bad, wet_bad, worst_step, worst_gap = [], [], [], 0.0, 0.0
                for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    H, W = A_open.shape
                    s1 = (slice(max(0, -dy), H - max(0, dy)), slice(max(0, -dx), W - max(0, dx)))
                    s2 = (slice(max(0, dy), H - max(0, -dy) if max(0, -dy) else H), slice(max(0, dx), W - max(0, -dx) if max(0, -dx) else W))
                    s2 = (slice(s1[0].start + dy, s1[0].stop + dy), slice(s1[1].start + dx, s1[1].stop + dx))
                    meet = A_open[s1] & ~B_open[s1] & B_open[s2] & ~A_open[s2]
                    ha, hb = A_h[s1], B_h[s2]
                    ok = meet & (ha == ha) & (hb == hb)
                    st = np.where(ok, np.abs(ha - hb), 0.0)
                    same_layer = ok & (st < LAYER)
                    ys, xs = np.nonzero(same_layer & (st > STEP))
                    step_bad += [[int(xs[k] + x0 + s1[1].start), int(ys[k] + y0 + s1[0].start), round(float(st[ys[k], xs[k]]), 2)] for k in range(len(xs))]
                    if same_layer.any():
                        worst_step = max(worst_step, float(st[same_layer].max()))
                    # each scene's own ground under the seam tile: the same, so the ground meets without a step or a gap
                    for (h1, h2, mk) in ((A_h[s1], B_h[s1], same_layer), (A_h[s2], B_h[s2], same_layer)):
                        gg = mk & (h1 == h1) & (h2 == h2)
                        gd = np.where(gg, np.abs(h1 - h2), 0.0)
                        ys, xs = np.nonzero(gd > GAP)
                        gap_bad += [[int(xs[k] + x0 + s1[1].start), int(ys[k] + y0 + s1[0].start), round(float(gd[ys[k], xs[k]]), 2)] for k in range(len(xs))]
                        if gg.any():
                            worst_gap = max(worst_gap, float(gd[gg].max()))
                    # water meeting water: one height
                    wm = A_sw[s1] & B_sw[s2] & (ta[pa][s1] == ta[pa][s1]) & (tb[pb][s2] == tb[pb][s2])
                    wd = np.where(wm, np.abs(ta[pa][s1] - tb[pb][s2]), 0.0)
                    ys, xs = np.nonzero(wd > 0.1)
                    wet_bad += [[int(xs[k] + x0 + s1[1].start), int(ys[k] + y0 + s1[0].start), round(float(wd[ys[k], xs[k]]), 2)] for k in range(len(xs))]
                rec["step"] = len(step_bad)
                rec["gap"] = len(gap_bad)
                rec["water"] = len(wet_bad)
                rec["worst_step"], rec["worst_gap"] = round(worst_step, 2), round(worst_gap, 2)
                rec["tiles"] = {"step": step_bad[:KEEP], "gap": gap_bad[:KEEP], "water": wet_bad[:KEEP]}
                if any(rec[k] for k in ("open_in_both", "step", "gap", "water")) or worst_gap or worst_step:
                    out["%s|%s" % (a, b)] = rec
        # crossings: an exit tile of a map leads to a tile of the next; in one world they are the same spot. One a step or more
        # apart is held (both scenes draw both levels: a real cliff) and counts as fixed only as a one-way drop - written in
        # DROPS_FILE from the high side down, the way the heights fall now (12-18, Jordan: "Drop down, can't climb")
        key = {n: (lambda k: k[0] if k[1] is None else "%s:%s" % (k[0], k[1]))(grid_of(layers[n][0])) for n in names}
        for a in names:
            ea, (wa, oa, sa, ta, ma) = layers[a]
            ex = ma.get("exits") or {}
            for k, to in (ma.get("edge_to") or {}).items():
                x, y = map(int, k.split(","))
                c = ma["art"][y][x]
                tgt = ex.get(c)
                b = next((n for n in names if layers[n][1][4] is TM.get(tgt)), None)
                if b is None:
                    continue
                wx, wy = place[a][0] + x, place[a][1] + y
                tx, ty = place[b][0] + to[0], place[b][1] + to[1]
                off = abs(wx - tx) + abs(wy - ty)
                hb = layers[b][1][0]
                h_from = float(wa[y, x]) if wa[y, x] == wa[y, x] else None
                h_to = float(hb[to[1], to[0]]) if 0 <= to[1] < hb.shape[0] and 0 <= to[0] < hb.shape[1] and hb[to[1], to[0]] == hb[to[1], to[0]] else None
                dh = abs(h_from - h_to) if h_from is not None and h_to is not None else None
                rec = out.setdefault("%s>%s" % (a, b), {"cross": 0, "cross_far": [], "cross_step": [], "n_drop": 0})
                rec["cross"] += 1
                if off > 3:
                    rec["cross_far"].append([x, y, off])
                if dh is not None and dh > STEP:
                    hi, lo = ((key[a], x, y), (key[b], to[0], to[1])) if h_from > h_to else ((key[b], to[0], to[1]), (key[a], x, y))
                    STEPS.append(list(hi + lo) + [round(dh * 2, 1)])
                    if hi + lo in DROPS:
                        rec["n_drop"] += 1
                    elif (lo[0], hi[0]) in PASSES:
                        rec["n_pass"] = rec.get("n_pass", 0) + 1
                    else:
                        rec["cross_step"].append([x, y, round(dh, 2)])
    for k, rec in out.items():
        if ">" in k:
            rec["n_far"], rec["n_step"] = len(rec["cross_far"]), len(rec["cross_step"])
            rec["cross_far"], rec["cross_step"] = rec["cross_far"][:KEEP], rec["cross_step"][:KEEP]
    return out


def measure(sweep=True, only=None, log=print):
    """{scenes, seams}: with sweep, the ground sweep's heights where it walked (dev/checks/out/dump_sv.pkl); without, each
    scene's stored heights only (what the suite paldea_lockdown measures: no 3D card needed)."""
    rep, layers = {}, {}
    global DROPS, PASSES
    DROPS, PASSES = drops(), passages()
    del STEPS[:]
    if sweep:
        load_sweep()
    log("sweep: %d places dumped, %d counted" % (len(DUMP), len(SWEEP)))
    for n, e in GEO.items():
        if not e.get("outdoor") or only and n not in only:
            continue
        R, L = scene_report(n, e)
        if R is None:
            continue
        rep[n] = R
        if L is not None:
            layers[n] = (e, L)
        c = R.get("counts", {})
        log("%s %s" % (n, R.get("error") or {k: v for k, v in c.items() if v}))
    return rep, seams(layers)


def main():
    outp = next((a for a in sys.argv[1:] if a.endswith(".json")), "dev/checks/out/paldea_lockdown.json")
    rep, S = measure(sweep="--stored" not in sys.argv)
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    json.dump({"scenes": rep, "seams": S}, open(outp, "w", encoding="utf-8"), default=float)
    for k, v in S.items():
        bad = {a: v[a] for a in ("open_in_both", "step", "gap", "water", "n_far", "n_step", "n_drop", "n_pass") if v.get(a)}
        if bad:
            print("seam", k, bad, "worst", v.get("worst_step"), v.get("worst_gap"))
    return rep, S


if __name__ == "__main__":
    main()
