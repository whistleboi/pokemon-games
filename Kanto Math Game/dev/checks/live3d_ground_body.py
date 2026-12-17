# SWEEP tool (working copy)
import json, os, time, gc, traceback
import numpy as np
from src.states.overworld import PlayState as _PS
from src.states.overworld.walk_town import WalkTownState
from src.dungeon import live3d
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
live3d.ALLOW_HOLES = True
story.story_flags.update({"unova_version": "BLACK_2", "kalos_version": "X", "alola_version": "ULTRA_MOON", "galar_version": "SHIELD", "paldea_version": "SCARLET"})
KIND = os.environ.get("SWEEP", "b2_").split(",")
ONLY = [x for x in os.environ.get("ONLY", "").split(",") if x]
CAP = []
_fix0, _init0 = live3d._fix, live3d.Scene.__init__
def _fix(kind, rgba, verts):
    out = _fix0(kind, rgba, verts); CAP.append((out[0], out[1], np.asarray(out[2]))); return out
def _init(self, *a, **k):
    CAP.clear(); _init0(self, *a, **k); self.cap = list(CAP); CAP.clear()
live3d._fix, live3d.Scene.__init__ = _fix, _init

def hits(sc, tiles):
    """per tile: [(height, kind, part)] of every opaque, fairly level face drawn under its middle"""
    P = np.array([(x + .5, sc.wz(x, y) + .5) for x, y in tiles], "f8")
    out = [[] for _ in tiles]
    x0, z0 = np.floor(P.min(0)).astype(int); x1, z1 = np.floor(P.max(0)).astype(int)
    W, H = x1 - x0 + 1, z1 - z0 + 1
    cell = {}
    for i, (px, pz) in enumerate(P): cell.setdefault((int(pz // 1) - z0) * W + int(px // 1) - x0, []).append(i)
    occ = np.zeros(W * H, bool); occ[list(cell)] = True
    for pi, (kind, rgba, v) in enumerate(sc.cap):
        if not len(v): continue
        solid = kind not in (2, 3) and (rgba.shape[-1] < 4 or (rgba[..., 3] >= 100).mean() > .9)
        T = v[:, :3].reshape(-1, 3, 3).astype("f8"); UV = v[:, 3:5].reshape(-1, 3, 2)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1)
        ok = np.abs(n[:, 1]) > np.maximum(1e-9, .5 * L)
        if kind == 4: ok &= n[:, 1] > 0
        lo, hi = T.min(1), T.max(1)
        ok &= (hi[:, 0] >= x0) & (lo[:, 0] <= x1 + 1) & (hi[:, 2] >= z0) & (lo[:, 2] <= z1 + 1)
        T, UV, lo, hi = T[ok], UV[ok], lo[ok], hi[ok]
        if not len(T): continue
        gx0 = np.clip(np.floor(lo[:, 0]).astype(int) - x0, 0, W - 1); gx1 = np.clip(np.floor(hi[:, 0]).astype(int) - x0, 0, W - 1)
        gz0 = np.clip(np.floor(lo[:, 2]).astype(int) - z0, 0, H - 1); gz1 = np.clip(np.floor(hi[:, 2]).astype(int) - z0, 0, H - 1)
        nx, nz = gx1 - gx0 + 1, gz1 - gz0 + 1; cnt = nx * nz
        s = 0
        while s < len(T):
            e, tot = s, 0
            while e < len(T) and (tot + cnt[e] <= 2000000 or e == s): tot += int(cnt[e]); e += 1
            t = np.repeat(np.arange(s, e), cnt[s:e]); k = np.arange(tot) - np.repeat(np.cumsum(cnt[s:e]) - cnt[s:e], cnt[s:e]); s = e
            c = (gz0[t] + k // nx[t]) * W + gx0[t] + k % nx[t]
            m = occ[c]; t, c = t[m], c[m]
            if not len(t): continue
            for j in range(max(len(x) for x in cell.values())):
                idx = np.array([cell[q][j] if len(cell[q]) > j else -1 for q in c]) if len(c) < 200000 or j else np.fromiter((cell[q][0] for q in c), int, len(c))
                mm = idx >= 0; tt, ii = t[mm], idx[mm]
                if not len(tt): continue
                px, pz = P[ii, 0], P[ii, 1]; a, b, d = T[tt, 0], T[tt, 1], T[tt, 2]
                den = (b[:, 2] - d[:, 2]) * (a[:, 0] - d[:, 0]) + (d[:, 0] - b[:, 0]) * (a[:, 2] - d[:, 2]); g_ = np.abs(den) > 1e-9; den = np.where(g_, den, 1)
                u = ((b[:, 2] - d[:, 2]) * (px - d[:, 0]) + (d[:, 0] - b[:, 0]) * (pz - d[:, 2])) / den
                w = ((d[:, 2] - a[:, 2]) * (px - d[:, 0]) + (a[:, 0] - d[:, 0]) * (pz - d[:, 2])) / den
                r = 1 - u - w; h = g_ & (u >= -1e-3) & (w >= -1e-3) & (r >= -1e-3)
                if not h.any(): continue
                ys = (u * a[:, 1] + w * b[:, 1] + r * d[:, 1])[h]
                q = (u[:, None] * UV[tt, 0] + w[:, None] * UV[tt, 1] + r[:, None] * UV[tt, 2])[h]
                th, tw = rgba.shape[:2]
                al = rgba[np.floor(np.nan_to_num(q[:, 1]) * th).astype(int) % th, np.floor(np.nan_to_num(q[:, 0]) * tw).astype(int) % tw, 3] if rgba.shape[-1] > 3 else np.full(len(ys), 255)
                for i, y, al_ in zip(ii[h], ys, al):
                    if al_ >= 100 or kind in (2, 3): out[i].append((round(float(y), 2), kind, pi, solid))
    return out

DUMP = {} if os.environ.get('DUMP') else None
OUT = open(os.path.join(S, "sweep_%s.jsonl" % "_".join(k.strip("_") for k in KIND)), "w", encoding="utf-8")
def look(name, sc, tiles, H, ch, start):
    hh = hits(sc, tiles); bad = {"buried": [], "float": [], "nofloor": [], "far": []}; over = 0; cov = {}
    for t, ys in zip(tiles, hh):
        h = H(*t)
        if not ys: bad["nofloor"].append((t, round(h, 2), ch(t))); continue
        up = [y for y in ys if y[3] and h + .3 < y[0] <= h + 1.7]
        for y in ys:
            if y[3] and y[0] > h + .3: cov.setdefault("k%d%s" % (y[1], "low" if y[0] <= h + 1.7 else "high"), {}).setdefault(t, round(y[0] - h, 2))
        near = min(ys, key=lambda y: abs(y[0] - h))
        if up: bad["buried"].append((t, round(h, 2), ch(t), up[:2]))
        elif abs(near[0] - h) > .4: bad["float" if near[0] < h else "far"].append((t, round(h, 2), ch(t), near))
        if any(y[3] and y[0] > h + 1.7 for y in ys): over += 1
    HS = {t: H(*t) for t in tiles}
    if DUMP is not None: DUMP[name] = (os.path.basename(sc.path), sc.origin, {t: (round(HS[t], 3), ch(t), ys) for t, ys in zip(tiles, hh)})
    hop = [(p, q, round(HS[p], 1), round(HS[q], 1)) for p in HS for q in ((p[0] + 1, p[1]), (p[0], p[1] + 1)) if q in HS and abs(HS[p] - HS[q]) > 4]
    n = {k: len(v) for k, v in bad.items()}
    OUT.write(json.dumps({"place": name, "scene": os.path.basename(sc.path), "tiles": len(tiles), "over": over, "cov": {k: [len(v), [[list(a), b] for a, b in v.items()][:400]] for k, v in cov.items()}, "hops": len(hop), "hop": hop[:8], **{"n_" + k: v for k, v in n.items()}, **{k: v[:400] for k, v in bad.items()}}, default=float) + "\n"); OUT.flush()
    if any(n.values()) or hop: print("##", name, os.path.basename(sc.path), len(tiles), n, "cov", {k: len(v) for k, v in cov.items()}, "hops", len(hop))

def reach(ts, seeds, ch):
    S_ = set(ts); todo = [q for q in seeds if q in S_]
    if not todo: return ts
    seen = set(todo)
    while todo:
        x, y = todo.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, y + b)
            if q not in S_ and ch(q) in "^v<>": q = (x + 2 * a, y + 2 * b)   # (over a ledge)
            if q in S_ and q not in seen: seen.add(q); todo.append(q)
    return [q for q in ts if q in seen]

def near(xs): return [(x + a, y + b) for x, y in xs for a in (-1, 0, 1) for b in (-1, 0, 1)]

def drop():
    for sc in live3d._SCENES.values():
        if sc is not None and hasattr(sc, "cap"): sc.cap = None; sc.release()
    live3d._SCENES.clear(); live3d._GROUPS.clear(); gc.collect()

TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
pic = lambda m: str((((m or {}).get("roofs") or {}).get("_picture") or {}).get("f") or "")
t0 = time.time(); seen = 0
for area, m in TM.items():
    if ONLY and area not in ONLY: continue
    rooms = [n for n, r in [(None, m)] + list((m.get("rooms") or {}).items()) if pic(r).startswith(tuple(KIND))]
    if not rooms: continue
    info = g.loader.area_data.get("STORY_PROGRESSION", {}).get(area)
    if info is None: print("-- no area", area); continue
    story.current_area_key = area
    try:
        if info.get("area_type") == "town":
            for room in rooms:
                g.walk_town_pos = None; g.walk_town_room = (area, room) if room else None
                t = WalkTownState(g); g.current_state = t
                if getattr(t, "room", None) != room: t._go(room, None); t = g.current_state
                if getattr(t, "room", None) != room: print("-- can't enter", area, room); continue
                lv = t._live()
                if not lv: print("-- not live", area, room); continue
                pp = t._people()
                ts = reach([(x, y) for y in range(t.h) for x in range(t.w) if (t._open((x, y), pp) or (x, y) in pp) and (x, y) not in t.exits], near(list(t.exits) + list(t.doors) + [tuple(t.player)]), t._art_char)
                look(area + (":" + room if room else ""), lv[0], ts, t._live_height, t._art_char, t.player); seen += 1; drop()
        else:
            g.walk_town_pos = g.walk_town_room = None
            t = _PS(g); g.current_state = t
            if type(t).__name__ != "DungeonState": print("-- not a route walker", area, type(t).__name__); continue
            for i in range(t.run.n_floors):
                if i != t.run.index: t._warp(i, 1, 1)
                t._render_floor(); t._dl_key = None
                lv = t._dl_live()
                if not lv:
                    if pic({"roofs": t._live_roofs}).startswith(tuple(KIND)): print("-- not live", area, i)
                    continue
                f = t.run.floor; gr = t._live_grid or []
                ts = [(x, y) for y in range(f.h) for x in range(f.w) if f.walkable(x, y)]
                ch = lambda q: gr[q[1]][q[0]] if 0 <= q[1] < len(gr) and 0 <= q[0] < len(gr[q[1]]) else "."
                ts = reach(ts, near(list(f.exits) + [tuple(t.run.player)]), ch)
                if ts: look("%s#%d" % (area, i), lv[0], ts, t._dl_height, ch, None); seen += 1
                drop()
    except Exception as e:
        print("-- error", area, type(e).__name__, str(e)[:150], traceback.format_exc().strip().splitlines()[-3][:150]); drop()
if DUMP is not None:
    import pickle; pickle.dump(DUMP, open(os.path.join(S, "dump_%s.pkl" % "_".join(k.strip("_") for k in KIND)), "wb"))
print("places", seen, "seconds", round(time.time() - t0))
print("##### 0 failures")
