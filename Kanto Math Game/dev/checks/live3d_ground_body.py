# The ground under your feet in the live 3D places: you are drawn on the floor you see there, not under it, over it or off it
# (Jordan 12-16: "at the pokemon league the sprite location did not match up to the map on screen. i also walked under the map").
#   bash dev/checks/run.sh live3d_ground                     the check: the League of both eras, its stairs, loading there, and one
#                                                            place of each kind that was wrong (PLACES: tiles allowed to be off)
#   SWEEP=sv_ DUMP=1 bash dev/checks/run.sh live3d_ground    the tool: every place whose scenes start so (ss_ pt_ em_,fr_ xy_ sm_ la_
#                                                            sw_ sv_ b2_ w1_; ONLY=AREA,AREA for some), listed, and kept in
#                                                            dev/checks/out/sweep_<kind>.jsonl. Needs an OpenGL 3.3 card.
# Counts a tile as: buried, a solid floor lies 0.3 to 1.7 over your feet; float, the nearest floor is under them; far, over
# them; nofloor, nothing is drawn there. Sloping ground, shallow water, counters and bridges give small honest numbers.
import json, os, time, gc, traceback
import numpy as np
from src.states.overworld import PlayState as _PS
from src.states.overworld.walk_town import WalkTownState
from src.dungeon import live3d
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
live3d.ALLOW_HOLES = True
story.story_flags.update({"unova_version": "BLACK_2", "kalos_version": "X", "alola_version": "ULTRA_MOON", "galar_version": "SHIELD", "paldea_version": "SCARLET"})
# area: {room or floor: tiles allowed off}; every other room or floor of it 0
# (Skyarrow's 6: the gate's sill, 0.31 high on 5 tiles)
# (Caitlin's 21: her arena's floor is see-through, the pit shows under it)
PLACES = {"UNOVA_POKEMON_LEAGUE": {"plaza": 2, "temple": 7, "approach": 3, "shauntal": 1, "grimsley": 7, "caitlin": 21},
          "PAST_POKEMON_LEAGUE": {"plaza": 2},
          "SKYARROW_BRIDGE": {0: 6}, "UNOVA_ROUTE_12": {}, "TWIST_MOUNTAIN_UPPER": {}, "PAST_WHITE_FOREST": {}, "PAST_RELIC_CASTLE": None,
          "CHARGESTONE_CAVE": None, "MARVELOUS_BRIDGE": None, "DESERT_RESORT_ENTRANCE": None,
          "JOHTO_ROUTE_35": {}, "SINNOH_ROUTE_230": {}, "BOLDEROLL_SLOPE": {0: 130}}
CHECK = "SWEEP" not in os.environ
KIND = os.environ.get("SWEEP", "b2_,w1_,ss_,pt_,la_,L_").split(",")
ONLY = [x for x in os.environ.get("ONLY", "").split(",") if x] or (list(PLACES) if CHECK else [])
fails, FOUND, UNDER = [], {}, {}


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


CAP = []
_fix0, _init0 = live3d._fix, live3d.Scene.__init__
def _fix(kind, rgba, verts, **k):
    out = _fix0(kind, rgba, verts, **k); CAP.append((out[0], out[1], np.asarray(out[2]))); return out
def _init(self, *a, **k):
    CAP.clear(); _init0(self, *a, **k); self.cap = list(CAP); CAP.clear()
live3d._fix, live3d.Scene.__init__ = _fix, _init
live3d.READY_FOLDERS, live3d.ready_file = (), lambda path, *a: ""   # (hub 12-20: every scene built here - one read ready from disk never passes _fix, and its floor went unseen)

PALDEA_SCENE = [False]
def hits(sc, tiles):
    """per tile: [(height, kind, part, solid, water, looks up)] of every opaque, fairly level face drawn under its middle"""
    PALDEA_SCENE[0] = os.path.basename(sc.path).startswith("P_")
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
        wet = bool(live3d.is_water_sheet(rgba) if PALDEA_SCENE[0] else live3d._water(rgba, v, flat=False))   # (12-17: a sea, lake or river sheet - lift_sweep never
        #  stands you on it. Paldea: its export's own water colour only, the blue test takes the Polar Biome's ice for water)
        if wet and not PALDEA_SCENE[0]:   # (Systems 12-17, Galar's Crown Shrine: the blue test took its snow for water too - snow
            _op = rgba[..., 3] >= 100 if rgba.shape[-1] > 3 else np.ones(rgba.shape[:2], bool)   #  and ice are pale, every channel bright)
            wet = not (_op.any() and rgba[..., :3][_op].mean(0).min() > 150)
        T = v[:, :3].reshape(-1, 3, 3).astype("f8"); UV = v[:, 3:5].reshape(-1, 3, 2)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1)
        ok = np.abs(n[:, 1]) > np.maximum(1e-9, .5 * L)
        if kind == 4: ok &= n[:, 1] > 0
        lo, hi = T.min(1), T.max(1)
        ok &= (hi[:, 0] >= x0) & (lo[:, 0] <= x1 + 1) & (hi[:, 2] >= z0) & (lo[:, 2] <= z1 + 1)
        T, UV, lo, hi, fy = T[ok], UV[ok], lo[ok], hi[ok], n[ok][:, 1] > 0   # (fy: which way the face looks - a top or an underside, 12-17)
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
                for i, y, al_, f_ in zip(ii[h], ys, al, fy[tt][h]):
                    if al_ >= 100 or kind in (2, 3): out[i].append((round(float(y), 2), kind, pi, solid, wet, bool(f_)))
    return out

DUMP = {} if os.environ.get('DUMP') else None
OUT = open(os.path.join(S, "sweep_%s.jsonl" % ("check" if CHECK else "_".join(k.strip("_") for k in KIND))), "w", encoding="utf-8")
def own(sc, HS, ch):
    """Unova: the tiles where you stand well under the height the game's own grid or rails give [(tile, ours, the game's)]"""
    rail, flat = live3d._floors(sc.path); ox, oy = int(sc.origin[0]), int(sc.origin[1]); out = []
    for (x, y), h in HS.items():
        for A in (rail, flat):
            v = float(A[y + oy, x + ox]) if A is not None and 0 <= y + oy < A.shape[0] and 0 <= x + ox < A.shape[1] else float("nan")
            if v == v:
                if h < v - 1.2 and ch((x, y)) not in "o~xw": out.append(((x, y), round(h, 2), round(v, 2)))
                break
    return out

def look(name, sc, tiles, H, ch, start):
    hh = hits(sc, tiles); bad = {"buried": [], "float": [], "nofloor": [], "far": [], "sunk": [], "under": []}; over = 0; cov = {}
    # (WORLD BRAIN 12-17, Paldea's Infernal Pass: land drawn at your feet AND a boulder drawn over it. Which way is "up" for
    #  this scene's faces: the way most floors at the feet face. A solid face 0.3-1.7 over you facing that way is the top of
    #  something you're sunk into (rock, ledge, plank, step) - "sunk"; facing down it's the underside of a roof - "under")
    _fl = [y[5] for t, ys in zip(tiles, hh) for y in ys if y[3] and abs(y[0] - H(*t)) <= .2]
    UP = sum(_fl) * 2 >= len(_fl)
    for t, ys in zip(tiles, hh):
        h = H(*t)
        if not ys: bad["nofloor"].append((t, round(h, 2), ch(t))); continue
        up = [y for y in ys if y[3] and h + .3 < y[0] <= h + 1.7]
        for y in ys:
            if y[3] and y[0] > h + .3: cov.setdefault("k%d%s" % (y[1], "low" if y[0] <= h + 1.7 else "high"), {}).setdefault(t, round(y[0] - h, 2))
        near = min(ys, key=lambda y: abs(y[0] - h))
        if up:
            bad["buried"].append((t, round(h, 2), ch(t), up[:2]))
            low = min(up)   # (the nearest face over you: a top, unless an underside is as low or lower)
            dn = [y for y in up if y[5] != UP]
            bad["under" if dn and min(dn)[0] <= low[0] + .05 else "sunk"].append((t, round(h, 2), ch(t), low[:3], [y[0] for y in ys if y[3] and abs(y[0] - h) <= .2][:1]))
        elif abs(near[0] - h) > .4: bad["float" if near[0] < h else "far"].append((t, round(h, 2), ch(t), near))
        if any(y[3] and y[0] > h + 1.7 for y in ys): over += 1
    HS = {t: H(*t) for t in tiles}
    if DUMP is not None: DUMP[name] = (os.path.basename(sc.path), sc.origin, {t: (round(HS[t], 3), ch(t), ys) for t, ys in zip(tiles, hh)})
    hop = [(p, q, round(HS[p], 1), round(HS[q], 1)) for p in HS for q in ((p[0] + 1, p[1]), (p[0], p[1] + 1)) if q in HS and abs(HS[p] - HS[q]) > 4]
    n = {k: len(v) for k, v in bad.items()}
    FOUND[name] = (len(tiles), n, hop); UNDER[name] = own(sc, HS, ch)
    if CHECK:
        return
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

if CHECK:
    for area, allow in PLACES.items():
        got = {k: v for k, v in FOUND.items() if k.split("#")[0].split(":")[0] == area}
        off = []
        for k, (tiles, n, _h) in got.items():
            part = int(k.split("#")[1]) if "#" in k else k.split(":")[1] if ":" in k else None
            most = tiles // 12 if allow is None else allow.get(part, 0)   # (None: a step here and there on a rough cave floor)
            if sum(v for k, v in n.items() if k not in ("sunk", "under")) > most:   # (those two are parts of buried)
                off.append((k, tiles, n, most))
        check(bool(got) and not off, "%s: you stand on the floor you see in all %d places, %d tiles %s" % (area, len(got), sum(v[0] for v in got.values()), off or ""))
    # (WORLD BRAIN 12-17, after Paldea's Infernal Pass: standing sunk in a rock, a step or snow drawn over your feet - one
    #  spot of each kind fixed per region stands on top; dev/tools/lift_sweep.py SUNK=1, kanto_handoff/unova_check/ground_level_sweep.md)
    #  (WORLD BRAIN's later word: Paldea's covered rule - gently rising, steps 0.6 at most, 1.7 up, models 10 tiles or more)
    _want = {("galar", "G_WILD_AREA_NORTH", (196, 93)): "a Wild Area rock", ("galar", "G_CROWN_TUNDRA_SOUTH", (215, 21)): "a Crown Tundra rock",
             ("galar", "G_WILD_AREA_NORTH", (177, 200)): "a taller Wild Area rock", ("hisui", "L_BONECHILL_WASTES", (29, 10)): "Bonechill's snow bank",
             ("hisui", "L_ICE_ROCK", (20, 28)): "the Ice Rock's ground"}
    _miss = [w for (r, sc, t), w in _want.items() if t not in {tuple(q) for q, h in live3d._lifted_index(os.path.abspath("assets/3d/%s/_lifted.json" % r)).get(sc, [])}]
    check(not _miss, "stood on top, not sunk in: %d spots in Galar and Hisui %s" % (len(_want), _miss or ""))
    rooms = [k for k in FOUND if "POKEMON_LEAGUE" in k]
    # (a filler floor down in the pit fooled the count above: Iris and Caitlin stood 13 and 36 under their arenas)
    drops = [(k, FOUND[k][2][:3]) for k in rooms if FOUND[k][2]]
    check(not drops, "no drop of 4 or more between two tiles side by side in either League %s" % (drops or ""))
    # (nor did it see the plaza's empty lift shaft, Jordan's "I walked under the map": it had a filler floor too. Where the
    # game's own height is known you stand at it)
    for k in ("UNOVA_POKEMON_LEAGUE:plaza", "UNOVA_POKEMON_LEAGUE:chamber", "PAST_POKEMON_LEAGUE:plaza", "PAST_POKEMON_LEAGUE:chamber",
              "CHARGESTONE_CAVE#0", "MARVELOUS_BRIDGE#0", "DESERT_RESORT_ENTRANCE#0"):
        check(k in FOUND and not UNDER[k], "%s: nowhere over 1.2 under the game's own floor %s" % (k, UNDER.get(k, "not looked at")[:4] or ""))
    check(len(rooms) == 22, "every room of both Leagues looked at: %d" % len(rooms))

    # the past Elite Four's stairs: walked round, up to the arena and down again, at the stairs' own height all the way
    for room, foot, top in (("shauntal", (15, 25), (15, 13)), ("grimsley", (15, 25), (15, 13)), ("caitlin", (11, 24), (11, 17)), ("marshal", (15, 25), (15, 13))):
        story.current_area_key = "PAST_POKEMON_LEAGUE"; g.walk_town_pos = None; g.walk_town_room = ("PAST_POKEMON_LEAGUE", room)
        t = WalkTownState(g); g.current_state = t
        t.start(); t._go(room, foot) if t.room != room else None; t = g.current_state
        t.player = t.anim_from = t.partner = t.partner_from = foot; t.anim = 0; t.facing = (0, -1)
        t._step_tile(0, -1); hs = []
        for _ in range(900):
            if not t._ride:
                break
            t._ride_tick(); t._live_cam(); hs.append(t._live_height(*t._live_feet()))
        jump = max([abs(a - b) for a, b in zip(hs, hs[1:])] or [99])
        check(not t._ride and t.player == top and jump < 1.0 and max(hs) - min(hs) > 8, "%s's stairs: up to %s in %d frames, %.1f to %.1f high, no jump (%.2f)"
              % (room, t.player, len(hs), min(hs or [0]), max(hs or [0]), jump))
        t._step_tile(0, 1)
        for _ in range(900):
            if not t._ride:
                break
            t._ride_tick()
        check(not t._ride and t.player[1] >= foot[1] - 1, "  and down again: %s" % (t.player,))
        up = (top[0], top[1] - 1)
        g.walk_town_pos = ("PAST_POKEMON_LEAGUE", up, (0, -1)); g.walk_town_room = ("PAST_POKEMON_LEAGUE", room)
        t = WalkTownState(g); g.current_state = t
        check(t.room == room and t.player == up, "  after the battle you're still in the arena: %s" % (t.player,))
        # a save made where the old map went straight up through the air: you're put back on a floor
        g.walk_town_pos = ("PAST_POKEMON_LEAGUE", (15, 19), (0, -1)); g.walk_town_room = ("PAST_POKEMON_LEAGUE", room)
        t = WalkTownState(g); g.current_state = t
        check(t._open(t.player, {}) or t.player in t.exits, "  a save from its old way up loads on a floor: %s %s" % (t.room, t.player))
    for area in ("UNOVA_POKEMON_LEAGUE", "PAST_POKEMON_LEAGUE"):   # (loaded in each room, then out by its door and in again)
        bad = []
        for room in [None] + list(TM[area]["rooms"]):
            story.current_area_key = area; g.walk_town_pos = None; g.walk_town_room = (area, room) if room else None
            t = WalkTownState(g); g.current_state = t
            lv = t._live()
            sc = lv[0] if lv else None
            h = t._live_height(*t.player); ys = hits(sc, [t.player])[0] if sc is not None else []
            if not ys or min(abs(y[0] - h) for y in ys) > 0.45:
                bad.append((room, t.player, round(h, 2), [y[0] for y in ys][:4]))
            drop()
        check(not bad, "%s: loaded in each room, you stand on its floor %s" % (area, bad or ""))
print("##### %d failures" % len(fails))
