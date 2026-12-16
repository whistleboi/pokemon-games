# Every way between Paldea's walked maps, and back (12-12, from the Journal lane's find at Kitakami Hall): each map's ground is
# split into the pieces you can walk, each way out is followed to the tile the game stands you on (walk_town's and dungeon's own
# landing rules), and from the start of Paldea, Kitakami and the Terarium every piece you can reach must lead back - on foot,
# then swimming, then climbing too. No way out may lead to a map with no way back. Then a few such arrivals in the game itself.
#   bash dev/checks/run.sh paldea_ways
import json, time
from collections import defaultdict
import pygame
from src.dungeon import art as A
from src.states.overworld import CityState, PlayState
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AD = g.loader.area_data["STORY_PROGRESSION"]
SIDES = ((0, -1), (1, 0), (0, 1), (-1, 0))
START = {"Paldea": "CABO_POCO", "Kitakami": "KITAKAMI", "the Terarium": "TERARIUM_CENTRAL_PLAZA"}


def group(start):
    out = [start]
    for k in out:
        out += [v for v in dict.fromkeys(T[k]["exits"].values()) if v in T and v not in out]
    return out


def town_map(k):
    return (AD.get(k) or {}).get("area_type") == "town"


def gap(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Ways:
    """The maps of one group as pieces of ground, and which piece each way out stands you on."""

    def __init__(self, maps, climb, swim):
        self.maps, self.climb, self.swim = maps, climb, swim
        self.piece, self.size, self.outs = {}, {}, defaultdict(set)
        self.lost = []
        for k in maps:
            self._pieces(k)
        self.ways = {(k, v): [(x, y) for y, r in enumerate(T[k]["art"]) for x, c in enumerate(r) if T[k]["exits"].get(c) == v]
                     for k in maps for v in set(T[k]["exits"].values())}
        self.to = defaultdict(dict)
        for p, tiles in self.outs.items():
            for t in tiles:
                self._follow(p, t)

    def ok(self, k, x, y):
        a = T[k]["art"]
        if not (0 <= y < len(a) and 0 <= x < len(a[0])):
            return False
        c = a[y][x]
        if c in T[k]["exits"]:
            return False
        if c == "/":
            return self.climb and (not town_map(k) or bool(T[k].get("rock_climb")))
        return self.swim if c in "o~" else c in A.OPEN

    def _pieces(self, k):
        a, links = T[k]["art"], defaultdict(list)
        for s, l in (T[k].get("links") or {}).items():   # (a passage under the floor: Alfornada Cavern's)
            links[tuple(int(v) for v in s.split(","))].append(tuple(l[1:3]))
        for y in range(len(a)):
            for x in range(len(a[0])):
                if (k, x, y) in self.piece or not self.ok(k, x, y):
                    continue
                me = (k, x, y)
                self.piece[me], todo, n = me, [(x, y)], 0
                while todo:
                    p = todo.pop()
                    n += 1
                    for q in [(p[0] + dx, p[1] + dy) for dx, dy in SIDES] + links.get(p, []):
                        if self.ok(k, *q):
                            if (k,) + q not in self.piece:
                                self.piece[(k,) + q] = me
                                todo.append(q)
                        elif 0 <= q[1] < len(a) and 0 <= q[0] < len(a[0]) and a[q[1]][q[0]] in T[k]["exits"]:
                            self.outs[me].add(q)
                self.size[me] = n

    def land(self, k, to, p):
        """Where you stand in map to, out of map k by a way paired with tile p there."""
        own = self.ways.get((to, k), [])
        near = lambda e: [(e[0] + dx, e[1] + dy) for dx, dy in SIDES if self.ok(to, e[0] + dx, e[1] + dy)]
        e = min(own, key=lambda q: gap(q, p), default=None)
        if town_map(to):
            if e is None:
                return None
            e = e if near(e) else min(own, key=lambda q: (not near(q), gap(q, e)))
            return next(iter(near(e)), None)
        if self.ok(to, *p) and (e is None or gap(e, p) > 2):
            return tuple(p)
        got = near(e) if e else []
        got = got or [q for o in own for q in near(o)]
        got = got or [(x, y) for y in range(p[1] - 12, p[1] + 13) for x in range(p[0] - 12, p[0] + 13) if self.ok(to, x, y)]
        return min(got, key=lambda q: (self.size[self.piece[(to,) + q]] < 8, gap(q, p)), default=None)   # (dungeon's nook())

    def _follow(self, me, t):
        k = me[0]
        to = T[k]["exits"][T[k]["art"][t[1]][t[0]]]
        p = (T[k].get("edge_to") or {}).get("%d,%d" % t)
        if to not in T or to not in self.maps or not p:
            return
        at = self.land(k, to, tuple(p))
        if at is None:
            self.lost.append((k, t, to, tuple(p)))
        else:
            self.to[me].setdefault(self.piece[(to,) + at], (t, at))

    def traps(self, start):
        first = max((p for p in self.size if p[0] == start), key=self.size.get)
        back = defaultdict(set)
        for p, l in self.to.items():
            for q in l:
                back[q].add(p)

        def reach(ways):
            seen, todo = {first}, [first]
            while todo:
                for q in ways.get(todo.pop(), ()):
                    if q not in seen:
                        seen.add(q)
                        todo.append(q)
            return seen
        there = reach(self.to)
        return there, [(p, self.size[p], [(r, self.to[r][p]) for r in back[p] if r in there][:2]) for p in there - reach(back)]


t0 = time.time()
for name, start in START.items():
    maps = group(start)
    one = sorted({(k, to) for k in maps for e, p in (T[k].get("edge_to") or {}).items()
                  for to in [T[k]["exits"].get(T[k]["art"][int(e.split(",")[1])][int(e.split(",")[0])])]
                  if to in maps and k not in T[to]["exits"].values()})
    check(not one, f"{name}: {len(maps)} maps, every way between them goes both ways {one}")
    for how, climb, swim in (("on foot", False, False), ("swimming", False, True), ("swimming and climbing", True, True)):
        if how == "swimming" and name != "Paldea":   # (the seas are Paldea's)
            continue
        w = Ways(maps, climb, swim)
        there, bad = w.traps(start)
        check(not bad, f"{name}, {how}: {len(there)} pieces of ground reached, none you can't leave {bad[:3]}")
        dry = [l for l in w.lost if T[l[2]]["art"][l[3][1]][l[3][0]] not in "o~" and "SEA" not in l[2]]
        check(not dry, f"{name}, {how}: every way out has ground to stand on at the far side {dry[:3]}")
no = [k for s in START.values() for k in group(s) if town_map(k) and any("/" in r for r in T[k]["art"]) and not T[k].get("rock_climb")]
check(not no, f"every town with slopes lets your ride climb them {no}")
from src.states.overworld import dungeon as dn   # (12-13: the mini-map of any region's map stays in its band; whole pixels where they fit)
big = []
for k, m in T.items():
    if isinstance(m.get("art"), list) and m["art"]:
        w, h = len(m["art"][0]), len(m["art"])
        s = dn.mini_scale(w, h, 268, 282)
        size = dn.mini_size(w, h, s)
        if size[0] > 260 or size[1] > 274 or (w <= 260 and h <= 274 and s != min(4, 260 // w, 274 // h)):
            big.append((k, w, h, s))
check(not big, f"every map's mini-map fits its band {big[:3]}")
print(f"   ({time.time() - t0:.0f} s)")

import numpy as _np   # (the tunnel mouths' fades left out of the scenes, F10 12-13: _skip.json's counts must fit the scenes)
_sk, _bad = json.load(open("assets/3d/paldea/_skip.json", encoding="utf-8")), []
for k, parts in _sk.items():
    z = _np.load("assets/3d/paldea/%s.npz" % k)
    for i, v in parts.items():
        n = len(z["y" + i] if "y" + i in z.files else z["x" + i]) // 3 if i != "hide" else 0
        if i != "hide" and (n != v[0] or max(b for _a, b in v[1:]) >= n):
            _bad.append((k, i, n, v[0]))
check(len(_sk) >= 39 and not _bad, f"the tunnel mouths' fade sheets are left out of {len(_sk)} scenes {_bad[:3]}")

print("in the game: arrivals with no room beside the way in, and the slopes of Kitakami Hall")
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
flags = story.story_flags
flags["received_starter_paldea"] = True
flags["paldea_version"] = "SCARLET"
story.player_team = [mk(906)]


def arrive(frm, at, to):
    """Out of map frm by its way out at tile `at`, into map to: where you stand."""
    p = T[frm]["edge_to"]["%d,%d" % at]
    story.last_area_key, story.current_area_key = frm, to
    g.walk_town_pos = g.walk_town_room = g.walk_town_exit = None
    g.arrive_edge = (frm, to, tuple(p))
    g.change_state((CityState if town_map(to) else PlayState)(g))
    if town_map(to):
        settle(5)
    st = g.current_state
    return st, tuple(st.player if hasattr(st, "player") else st.run.player), tuple(p)


def way(frm, to, near):
    return min((tuple(int(v) for v in e.split(",")) for e in T[frm]["edge_to"]
                if T[frm]["exits"].get(T[frm]["art"][int(e.split(",")[1])][int(e.split(",")[0])]) == to), key=lambda t: gap(t, near))


for frm, to, near, far in (("PALDEA_SOUTH_SIX", "PALDEA_ALFORNADA_CAVERN", (89, 102), 2),
                           ("CANYON_BIOME", "CHARGESTONE_CAVERN", (394, 120), 2),
                           ("ONI_MOUNTAIN", "ONI_MOUNTAIN_CAVE", (283, 300), 2),
                           ("INFERNAL_PASS", "ONI_MOUNTAIN_CAVE_TOP", (232, 182), 2),
                           ("ONI_MOUNTAIN_CAVE_TOP", "ONI_MOUNTAIN_CAVE_MIDDLE", (41, 24), 3),
                           ("ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE", (39, 41), 3),
                           ("APPLE_HILLS", "KITAKAMI", (194, 128), 12),
                           # (F13 tip 2: Torchlit Labyrinth's two mouths from Coastal - tip 1 lost a third, a cliff-top one)
                           ("COASTAL_BIOME", "TORCHLIT_LABYRINTH", (114, 411), 2),
                           ("COASTAL_BIOME", "TORCHLIT_LABYRINTH", (134, 485), 2),
                           ("FELLHORN_GORGE", "KITAKAMI_HALL", (56, 197), 2)):   # (last: Kitakami Hall's slope is tested next)
    st, me, p = arrive(frm, way(frm, to, near), to)
    check(gap(me, p) <= far and T[to]["art"][me[1]][me[0]] not in "c/", f"{frm} to {to}: you stand at {me}, by {p}")
walled = next((x, y) for y, r in enumerate(T["KITAKAMI_HALL"]["art"]) for x, c in enumerate(r) if c == "/")
check(not st._open(walled), f"Kitakami Hall's slope {walled} is a wall without the climb")
for lo, hi, (tx, ty) in (("ONI_MOUNTAIN_CAVE", "ONI_MOUNTAIN_CAVE_MIDDLE", (41, 39)), ("ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP", (43, 26))):
    bar = [b for b in T[lo].get("barred") or [] if [tx, ty] in [list(t) for t in b["tiles"]]]
    check(T[lo]["exits"].get(T[lo]["art"][ty][tx]) == hi and bar and bar[0]["until"] == {"condition": ["pd_ride_climb"]},
          f"{lo}: the shaft at {(tx, ty)} goes up to {hi}, once your ride climbs")
flags["pd_ride_climb"] = True
check(st._open(walled), "and your ride climbs it once it has learned to")
print(f"##### {len(fails)} failures")
