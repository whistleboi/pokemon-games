"""The live 3D camera on the route maps (11-21, Jordan: "Bring live 3D to the route walker first").

The towns (walk_town.WalkTownState) already walk Black 2's own models through src/dungeon/live3d.py; the routes, caves
and other route-type places (dungeon.DungeonState) drew only the flat picture, so Route 19, Route 20, Pledge Grove and
everything after them never had the live view in play. This mixin gives the route walker the same: the scene from Black
2's camera following you (its moving strips' zoom and pan too), you and everyone else stood in it (trees and buildings
hide them), the ground you walk on worked out from the scene (live3d.Scene.walk_heights), no stepping off one level onto
another (both the 3D ground and Black 2's own heights must agree), and a tap read through the camera.

DungeonState keeps everything else (wild grass, Trainers, partners, scenes, the HUD): _draw_world_live hands back the
same tile-to-screen function the flat drawing does, so the overlays drawn after it land in the right place.
"""
import math

import pygame

from src.ui import theme
from src.world import third_cam as _third

SS_THINGS = {"crack": "breakrock", "cut": "tree", "boulder": "rock"}   # (a map's obstacle -> SoulSilver's own picture, assets/graphics/tiles/ss/ow_<name>.png)
THING_FOLDER = {"SINNOH": "pt"}   # (a region whose own game's things to draw: Platinum's boulder and cracked rock, 11-24)
SS_THING_K = 1.3     # (their height in tiles per 16 of the game's pixels: as tall beside a person as on the DS)
LIVE_SPRITE = 1.5    # (as walk_town: a figure's height in tiles, per its picture's tiles)
LEVEL_STEP = 1.5     # (tiles: more than this between two neighbours' ground is a drop, not a step)
LIFT_STEP = 10.0     # (tiles: more than this is a lift carrying you, not a drop: 11-22, as walk_town)


def ground(sc, f, grid, cam, art, key=None):
    """The ground's heights over a route floor's open tiles (RouteLive._dl_height's, worked out once a visit; 12-18 its own
    function, so the seamless trial can work out the next area's on a worker thread while you walk - src/world/seamless.py).
    The same answer is kept on the scene for the same tiles (sc._wh_kept), so coming back or arriving finds it ready."""
    lift, k = cam.get("lift") or [], float(cam.get("lift_k") or 1.0) or 1.0
    base = float(cam.get("base") or 0.0)
    near = lambda a, b: float(lift[b][a]) / k + base if 0 <= b < len(lift) and 0 <= a < len(lift[b]) else None
    _g = grid
    _ch = lambda t: _g[t[1]][t[0]] if t[1] < len(_g) and t[0] < len(_g[t[1]]) else "."
    _sea = "o~x" + "".join(art.get("surf_exits") or ())   # (12-09: a map's sea ways out are water too - Paldea's seas; else the baked heights didn't match and were worked out again)
    _wet = {tuple(t) for t in art.get("wet") or ()}   # (people in the water)
    mine = key   # (by the place, its grid compared: each visit's grid is a copy of the map's - the worker's too)
    tiles, exs = [r[:f.w] for r in f.tiles[:f.h]], tuple(sorted(f.exits))
    whole = _WHOLE.get(mine)
    if (whole is not None and whole[0] == tiles and whole[1] == exs and whole[2] == (_sea, frozenset(_wet))
            and (whole[4] is grid or whole[4] == grid)):   # (the floor as
        _ts, high, low, hk = whole[3]   # it was last time, the worker's or a visit's: its tiles and their key as they were -
    else:                               #  12-18, Galar's Wild Area: 80,000 tiles listed and hashed again on the step in)
        _ts, high, low = _open_rows(f, _ch, _sea, _wet, mine, grid)
        hk = (hash(tuple(_ts)), hash(tuple(high)), hash(tuple(low)))
        if len(_WHOLE) > 16 and mine not in _WHOLE:
            _WHOLE.pop(next(iter(_WHOLE)))
        _WHOLE[mine] = (tiles, exs, (_sea, frozenset(_wet)), (_ts, high, low, hk), grid)
    kk = "%s|%s|%d|%d|%d|%d" % (key[0] if key else "", key[1] if key else "", hk[0], hk[1], hk[2], len(lift))
    kept = sc.__dict__.get("_wh_kept")
    if kept is None:
        kept = sc._wh_kept = _baked_ground(sc)
    if kk not in kept:
        kept[kk] = _patched(sc, kept, kk, _ts, near, high, low) or sc.walk_heights(_ts, near, high=high, low=low)
    return kept[kk]


_WHOLE = {}   # ((grid, area) -> (tiles, ways out, (sea, wet), (open, high, low, their hashes))): ground()'s last answer whole
_ROWS = {}   # ((grid, area) -> [(row, its exits, (open, high, low))]: ground()'s tiles row by row, kept)


def _open_rows(f, _ch, sea, wet, mine, grid=None):
    """ground()'s open tiles (f.walkable's own test, or a way out), the bridge decks and the water among them, in reading order.
    Kept row by row for the place: a floor made again with a gate opened reads only that row again (12-18, Jordan "cut
    pauses": Galar's Wild Area, 80,000 tiles, 50 ms on the step in)."""
    from src.dungeon.core import WALL as _W, WATER as _A
    _ex = f.exits
    ex_rows = {}
    for (x, y) in _ex:
        ex_rows.setdefault(y, []).append(x)
    old, was = _ROWS.get(mine) or ([], None)
    if was is not grid and was != grid:   # (another grid: nothing of it holds)
        old = []
    rows, ts, high, low = [], [], [], []
    for y, row in enumerate(f.tiles[:f.h]):
        row = row[:f.w]
        ey = tuple(sorted(ex_rows.get(y, ())))
        got = old[y] if y < len(old) and old[y][0] == row and old[y][1] == ey else None
        if got is None:
            eys = set(ey)
            o = [(x, y) for x, c in enumerate(row) if (c != _W and c != _A) or x in eys]
            got = (row, ey, (o, [t for t in o if _ch(t) in "|;"], [t for t in o if _ch(t) in sea or t in wet]))
        rows.append(got)
        ts += got[2][0]
        high += got[2][1]
        low += got[2][2]
    if len(_ROWS) > 16 and mine not in _ROWS:
        _ROWS.pop(next(iter(_ROWS)))
    _ROWS[mine] = (rows, grid)
    return ts, high, low


def _patched(sc, kept, kk, ts, near, high, low, most=64):
    """The heights of a floor a few tiles off one kept for the same place (a gate opened, a rock gone, after the floor was
    made: the copy worked out ahead on the way in had them shut - 12-18, Jordan "cut pauses"; a whole route again took up
    to a second on the step in): the kept one's, and the new tiles worked out with their neighbours round them. None:
    nothing near enough kept."""
    head = kk.split("|")[:2]
    if (getattr(sc, "_pre", None) or {}).get("pre_wh") is not None:   # (its heights stored a tile at a time: any number
        most = 2000                                                   #  patched is exact - Paldea's road was 74 off, 12-20)
    have = set(ts)
    best, miss = None, None
    for k, v in list(kept.items()):
        if k == kk or k.split("|")[:2] != head or not isinstance(v, dict):
            continue
        m = [t for t in ts if t not in v]
        if len(m) <= most and (miss is None or len(m) < len(miss)) and len(v) <= len(have) + most:
            best, miss = v, m
    if best is None:
        return None
    out = {t: best[t] for t in ts if t in best}
    if miss:
        ring = {(x + dx, y + dy) for x, y in miss for dx in range(-2, 3) for dy in range(-2, 3)} & have
        hs, ls = set(high), set(low)
        got = sc.walk_heights(sorted(ring, key=lambda t: (t[1], t[0])), near,
                              high=[t for t in ring if t in hs], low=[t for t in ring if t in ls])
        for t in miss:
            if t in got:
                out[t] = got[t]
    return out


def _baked_ground(sc):
    """ground()'s answers worked out ahead by dev/tools/seamless_ground_bake.py (Hisui's and Galar's routes, 3-4 s each
    time you came in): assets/3d/<region>/_ground/<scene>.npz, one entry per (area, floor, tiles asked). A map changed
    since asks other tiles: its entry isn't found and the heights are worked out as before."""
    import os
    out = {}
    from src.dungeon import live3d
    p = live3d.ground_file(sc)
    if os.path.exists(p):
        try:
            import numpy as np
            d = np.load(p, allow_pickle=False)
            for i, kk in enumerate(str(d["keys"]).split("\n")):
                t, h = d["t%d" % i], d["h%d" % i]
                out[kk] = {(int(a), int(b)): float(v) for (a, b), v in zip(t.tolist(), h.tolist())}
        except Exception:
            out = {}
    return out


class RouteLive:
    # ------------------------------------------------------------------ the scene
    def _dl_live(self):
        """(scene, the map's camera data) when this floor has Black 2's models and the card can draw them, else None."""
        roofs = getattr(self, "_live_roofs", None) or {}
        _p = roofs.get("_picture") or {}
        pic = str(_p.get("f") or "")
        if _p.get("when") or _p.get("until"):   # (a picture that changes with a flag has its own scene too: Cianwood Gym's
            from src.dungeon import art          #  waterfall, stopped by the switch at the top, 11-22)
            pic = str(art._version_file(_p) or pic)
        key = (getattr(self, "_floor_index", None), id(getattr(self, "_live_roofs", None)), pic)
        if getattr(self, "_dl_key", None) == key:
            return self._dl_got
        self._dl_key, self._dl_got = key, None
        if getattr(self.game, "live3d", True) is False:   # (a checks-only switch; Jordan 11-24: the DS regions are 3D only, no Options choice)
            return None
        if not pic.startswith(("b2_ground/", "w1_ground/", "ss_ground/", "pt_ground/", "xy_ground/", "sm_ground/", "la_ground/", "sw_ground/", "sv_ground/", "em_ground/", "fr_ground/", "dc_ground/")):   # (fr: the event islands in Omega Ruby's look where assets/3d/hoenn/fr_<picture>.npz exists, 12-07)
              # (pt: Platinum, 11-23; w1: Pokemon White, 11-25; xy: Pokemon X, 11-29; sm: Ultra Moon, 11-30; la: Legends: Arceus, 12-01; sw: Pokemon Shield, 12-06; sv: Pokemon Scarlet, 12-06; em: an Emerald cave with an Omega Ruby scene beside it, assets/3d/hoenn - the Hoenn pilot 12-07, the rest stay flat)
            return None
        try:   # (any trouble with the card or its libraries: the flat picture, never a crash)
            from src.dungeon import live3d
            if not live3d.available(self.game):
                return None
            sc = live3d.scene_of(self.game, pic, _p.get("at"), bool(roofs.get("_screen")) and pic.startswith("ss_ground/"))
        except Exception:
            return None
        if sc is None or sc.cam is None:
            return None
        f = self.run.floor
        if sc.zshift is None:   # (no moved grid: the tiles row by row, as f.walkable's own test - 12-18, quicker)
            from src.dungeon.core import WALL as _W, WATER as _A
            _ts = [(x, y) for y, row in enumerate(f.tiles[:f.h]) for x, c in enumerate(row[:f.w]) if c != _W and c != _A]
        else:
            _ts = [(x, int(round(sc.wz(x, y)))) for y in range(f.h) for x in range(f.w) if f.walkable(x, y)]
        if not sc.covers(_ts):   # (wz: a Johto room's moved grid, 11-21)
            return None
        self._dl_got = (sc, roofs.get("_cam") or {})
        self._dl_yaw = None
        return self._dl_got

    def _dl_props(self, sc, h):
        """Models a state stands in the live scene each frame: [(prop, (x, y, z), flip[, (yaw, tilt, scale)])]."""
        # (a bar's "prop:<name>", in the way now, as in the towns: the Loyal Three Monument, Alola Route 15's sea rocks - its
        #  corners are in the map's own tiles; 12-15: on a route it was in your way and not drawn)
        from src.dungeon import live3d
        decor, names = self.run.floor.decor, []
        for t, bar in (getattr(self, "_bars", None) or {}).items():
            look = str(bar.get("look") or "")
            if look.startswith("prop:") and look[5:] not in names and str(decor.get(t, "")).startswith("barrier:"):
                names.append(look[5:])
        out = [(p, (0.0, 0.0, 0.0), False) for p in (live3d.prop(self.game, n) for n in names) if p is not None]
        from src.world import galar_camps as _gcs   # (Galar's campers' tents: G16 12-15)
        return out + list(_gcs.props(self, sc, h) or [])

    def _dl_height(self, fx, fy):
        """The ground's height (tiles) under (fx, fy), blended between tiles (a kerb a slope mid-step)."""
        _c = getattr(self, "_climb", None)
        if _c:   # (you, on the ladder or walking to it: src/world/ladder_climb.py)
            from src.world import ladder_climb as _lc
            _f = _lc.feet(_c)
            if abs(_f[0] - fx) < 1e-6 and abs(_f[1] - fy) < 1e-6:
                return _lc.height(_c)
        if getattr(self, "_air", None):   # (you, in the air on Paldea's ride: src/world/paldea_rides.py)
            from src.world import paldea_rides as _prd
            _a = _prd.air(self)
            _f = _prd.feet(self, _a) if _a else (None, None)
            if _a and abs(_f[0] - fx) < 1e-6 and abs(_f[1] - fy) < 1e-6:
                return _prd.height(self, _a)
        _gl = getattr(self, "_glide", None)
        if _gl:   # (you, gliding in a scene: src/world/scene_glide.py)
            from src.world import scene_glide as _sg
            if _sg.is_you(_gl, fx, fy):
                self._glide = None
                try:
                    return _sg.height(_gl)
                finally:
                    self._glide = _gl
        sc, cam = self._dl_live()
        lift, k = cam.get("lift") or [], float(cam.get("lift_k") or 1.0) or 1.0
        base = float(cam.get("base") or 0.0)
        memo = self.__dict__.setdefault("_dl_ground", {})
        mk = (id(sc), self.area_key, self.run.index)
        if mk not in memo:
            _rc = getattr(self, "recipe", None)
            if not isinstance(_rc, dict) or _rc.get("seed") != self.area_key:   # (the state's own recipe: worked out once, 0.3 s on Paldea)
                from src.states.overworld.dungeon import recipe_for as _rf
                _rc = _rf(self.game, self.area_key)
            memo[mk] = ground(sc, self.run.floor, getattr(self, "_live_grid", None) or [], cam, _rc.get("art") or {}, (self.area_key, self.run.index))
        G = memo[mk]
        x, y = int(round(fx)), int(round(fy))
        own = G.get((x, y))
        if own is None:
            if 0 <= y < len(lift) and 0 <= x < len(lift[y]):
                return float(lift[y][x]) / k + base
            return base
        x0, y0 = int(math.floor(fx)), int(math.floor(fy))
        ax, ay = fx - x0, fy - y0
        c = [[G.get((x0 + i, y0 + j), own) for i in (0, 1)] for j in (0, 1)]
        return (c[0][0] * (1 - ax) + c[0][1] * ax) * (1 - ay) + (c[1][0] * (1 - ax) + c[1][1] * ax) * ay

    def _dl_feet(self):
        """Where you are now (tiles, mid-step too)."""
        if getattr(self, "_climb", None):   # (to, up or down the lighthouse's ladder)
            from src.world import ladder_climb as _lc
            return _lc.feet(self._climb)
        if getattr(self, "_glide", None):   # (a scene's glide: src/world/scene_glide.py)
            from src.world import scene_glide as _sg
            return _sg.feet(self._glide)
        from src.states.overworld.dungeon import STEP_FRAMES
        from src.world import paldea_rides as _prd   # (in the air over a steep face, on Paldea's ride: 12-12)
        _air = _prd.air(self)
        if _air:
            return _prd.feet(self, _air)
        k = 1 - self.anim / STEP_FRAMES if self.anim > 0 else 1
        (fx, fy), (tx, ty) = (self.anim_from if self.anim > 0 else self.run.player), self.run.player
        from src.world import free_move as _fm   # (off the grid: src/world/free_move.py)
        return _fm.feet(self, fx + (tx - fx) * k, fy + (ty - fy) * k, self.run.player, self.anim, self.anim_from, STEP_FRAMES)

    def _dl_cam(self):
        """Black 2's camera for this place, following you (a moving strip's zoom and pan, a scene's look elsewhere)."""
        from src.dungeon import live3d
        sc, _cam = self._dl_live()
        c = [float(v) for v in sc.cam]
        if getattr(self, "_climb", None):   # (the climb: looking at you through the building's cut-away front, 12-06)
            from src.world import ladder_climb as _lc
            return _lc.cam(self, sc, live3d)
        focus = getattr(self, "_cam_focus", None)
        fx, fy = focus[:2] if focus else self._dl_feet()
        px, pz = fx + 0.5, sc.wz(fx, fy) + 0.5
        py = self._dl_height(fx, fy)
        from src.world import third_cam   # (12-06: behind your back, turned with you - src/world/third_cam.py)
        if getattr(sc, "indoor", False):   # (indoors: looking north, never turned - third_cam.fixed, 12-06)
            yaw = self._tp_yaw = 0.0
        elif third_cam.free(self) and not focus:   # (the open-world regions: where you left it - swung() below, 12-16)
            yaw = 0.0
        else:
            yaw = third_cam.yaw(self, third_cam.face8(self)) if not focus else (getattr(self, "_tp_yaw", None) or 0.0)
        if not focus:   # (turned N / E / S / W by the CAMERA button: Hisui, Paldea - 12-06)
            yaw += third_cam.swung(self, self.game)
            if third_cam.free(self) and not getattr(sc, "indoor", False):
                self._tp_yaw = yaw   # (a scene looking elsewhere keeps your angle)
        m = getattr(self, "_live_map", None) or {}
        fl = (m.get("floors") or [])[self.run.index] if m.get("floors") and self.run.index < len(m["floors"]) else {}
        rc = (fl or {}).get("cam3d") if getattr(sc, "indoor", False) else None   # (a room's own camera: Paldea's lighthouse - 12-06)
        if rc:
            yaw += float(rc.get("yaw", 0.0))
        if focus and len(focus) > 3 and not getattr(sc, "indoor", False):   # (a scene's own way to look, degrees: "look": [x, y, None, yaw], as walk_town's - 12-17)
            yaw = float(focus[3])
        self._dl_yaw = yaw
        from src.world import night_tint   # (12-14: the light of the hour, or a story night - cam["night"], live3d keeps lamps and windows lit)
        _c = live3d.play_cam(px, py, pz, None if focus else sc, yaw, fog=(fl or {}).get("fog3d") or m.get("fog3d"), state=self, room=rc, zone=(float(focus[4]), float(focus[5])) if focus and len(focus) > 5 else live3d.zone_cam((fl or {}).get("cam") or m.get("cam"), px, pz))   # (a scene's own low, far look: "look": [x, y, None, yaw, pitch, tiles back] - Spectrala's giants, 12-20)   # (a map's fog; eased; the map's own camera angles - 12-06)   # (12-01, Jordan: Hisui's third-person camera the only one, every 3D place - live3d.PLAY_CAM;
        # the scene's own game camera below, its rails, strips and zoom, kept for reference)
        if focus and getattr(sc, "far_walls", False) and sc.clip and "fog" not in _c:   # (a scene's view sees Area Zero's far walls too, 12-17)
            _c["clip"] = (_c["clip"][0], max(_c["clip"][1], sc.clip[1]))
        return night_tint.dress(self, _c)
        zone = None if focus else self._cam_zone(fx, fy)
        if zone:   # (a moving strip from the game file: Route 4's, the view slides as you cross it)
            px, pz = px + zone[1][0], pz + zone[1][1]
        base = float((getattr(self, "_live_map", None) or {}).get("camera_zoom") or 1.0)
        closer = max(0.25, float(getattr(self, "zoom", 1.0) or 1.0) / max(0.05, base))
        yaw = 0.0
        if len(c) >= 8 and not focus:   # (12-01: a ring-road scene's camera circles its middle, as the towns' does - Lumiose's
            import math                  #  boulevards walked as Hyperspace's rifts looked straight into the buildings)
            goal = math.degrees(math.atan2(px - c[6], pz - c[7]))
            cur = getattr(self, "_dl_yaw", None)
            cur = goal if cur is None else cur + ((goal - cur + 540) % 360 - 180) * 0.12
            self._dl_yaw = yaw = cur
            a = math.radians(yaw)
            ox, oz = c[3] * math.cos(a) + c[5] * math.sin(a), -c[3] * math.sin(a) + c[5] * math.cos(a)
            return live3d.follow(px + ox, py + c[4], pz + oz, c[0], c[1] / closer, yaw, c[2])
        return live3d.follow(px + c[3], py + c[4], pz + c[5], c[0], c[1] / closer, 0.0, c[2])

    def _ss_thing(self, name):
        """The region's own game's picture of a thing on the map (a cracked rock, a boulder, a small tree), four times its
        size, crisp: SoulSilver's, or Platinum's in Sinnoh (assets/graphics/tiles/pt/ow_<name>.png) when it has one."""
        import os
        region = str((getattr(self, "area_data", None) or {}).get("region") or "").upper()
        folder = THING_FOLDER.get(region, "ss")
        cache = self.game.__dict__.setdefault("_ss_things", {})
        key = (folder, name)
        if key not in cache:
            img = None
            for fo in dict.fromkeys((folder, "ss")):
                try:
                    img = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "tiles", fo, f"ow_{name}.png")).convert_alpha()
                    break
                except Exception:
                    img = None
            cache[key] = pygame.transform.scale(img, (img.get_width() * 4, img.get_height() * 4)) if img is not None else None
        return cache[key]

    # ------------------------------------------------------------------ walking
    def _level_edge(self, a, b):
        """True when a -> b steps off one level onto another: Black 2 never lets you step between two tiles at different
        heights; the 3D ground and Black 2's own heights must both say it's a drop. Ledges, bridges and the tiles beside
        them, ways out, water are never edges (11-21, as walk_town._level_edge)."""
        if not self._dl_live():
            return False
        _sl = (getattr(self, "_live_map", None) or {}).get("slopes") or ()   # (a map's "slopes" ["x,y"]: ground the game walks up and
        if f"{a[0]},{a[1]}" in _sl or f"{b[0]},{b[1]}" in _sl:               #  down whatever its heights read - Route 18's, 11-30)
            return False
        f = self.run.floor
        grid = getattr(self, "_live_grid", None) or []
        for t in (a, b):
            if not (0 <= t[0] < f.w and 0 <= t[1] < f.h) or t in f.exits or f.decor.get(t):
                return False
            ch = grid[t[1]][t[0]] if t[1] < len(grid) and t[0] < len(grid[t[1]]) else "."
            if ch not in ".\"":
                return False
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                q = (t[0] + dx, t[1] + dy)
                if 0 <= q[1] < len(grid) and 0 <= q[0] < len(grid[q[1]]) and grid[q[1]][q[0]] in "|;":
                    return False
        _diff = abs(self._dl_height(*a) - self._dl_height(*b))
        if _diff <= LEVEL_STEP:
            return False
        if getattr(self._dl_live()[0], "bdhc", None) is not None:
            # (SoulSilver's places, 11-22: the heights ARE the game's own floors, so the drop is real with no second
            # opinion needed. The DS never lets you step between two floors far apart; our walk grid only says walkable,
            # so in Goldenrod Gym you stepped straight from the floor up onto a walkway three levels over it. A LIFT is
            # the one place the game carries you between far levels: more than LIFT_STEP apart is one (Violet Gym's
            # platform, 29 levels), never an edge. Nor is a tile where the game has two floors, one over the other
            # (Goldenrod Gym's walkway over the arch you pass under on the way to Whitney, Tohjo Falls' path behind the
            # water): our grid has one tile for both, so levels cross there.)
            if self._dl_live()[0].stacked(*a) or self._dl_live()[0].stacked(*b):
                return False
            return _diff <= LIFT_STEP
        cam = self._dl_live()[1]
        lift, k = cam.get("lift") or [], float(cam.get("lift_k") or 1.0) or 1.0
        b2 = [lift[t[1]][t[0]] / k if 0 <= t[1] < len(lift) and 0 <= t[0] < len(lift[t[1]]) else None for t in (a, b)]
        return None not in b2 and abs(b2[0] - b2[1]) > LEVEL_STEP

    def _dl_tile_at(self, pos):
        """The tile under the finger, through the live camera (on the ground where you stand)."""
        v = self._view()
        sc = self._dl_live()[0]
        hit = sc.pick(v.size, self._dl_cam(), pos[0] - v.x, pos[1] - v.y, self._dl_height(*self.run.player))
        return sc.tile_of(hit[0], hit[2], tuple(self.run.player)) if hit else tuple(self.run.player)

    # ------------------------------------------------------------------ drawing
    def _draw_world_live(self, screen, view, fonts):
        """The map from Black 2's camera with everyone stood in it; returns at(x, y) -> the tile's screen rect."""
        from src.states.overworld.dungeon import STEP_FRAMES, TILE
        from src.dungeon import core
        sc, _cam = self._dl_live()
        cam = self._dl_cam()
        self._dl_last = (sc, cam, view)   # (an OVERWORLD-style battle places its Pokemon on this same camera, 12-07)
        size = view.size
        f = self.run.floor
        h = self._dl_height
        sprites, shadows, emotes = [], [], []

        def put(img, fx, fy, lift=0.0, tall=None, z=None):
            if img is not None and img.get_width() > 1:   # (1 x 1: a spot with nobody drawn - no shadow either, 12-15)
                from src.states.overworld.dungeon import live_height
                g = h(fx, fy) if z is None else z   # (z: a height given - your Pokemon on your own path, follow_trail)
                sprites.append((img, (fx + 0.5, g + lift, sc.wz(fx, fy) + 0.55), tall or live_height(img, LIVE_SPRITE)))   # (a person: one adult height, 11-23)
                shadows.append((fx + 0.5, g, sc.wz(fx, fy) + 0.55))
        for (x, y), what in core.marked_decor(f.decor):   # (Chargestone's stones: the game's model at each one's middle, as on the flat map)
            if str(what).startswith("stone:") and str(what).split(":")[2] == f"{x},{y}" and (x, y) in f.seen:
                from src.dungeon import art as _art_s
                _got = _art_s._model(self._stone_model(int(str(what).split(":")[1])) or "")
                if _got:
                    put(_got[0], x, y)
        if getattr(sc, "bdhc", None) is None and self._here_art().get("boxes"):   # (a crate you push, stood on the 3D ground:
            for (x, y), what in core.marked_decor(f.decor):                      #  Katy's giant olive, Paldea 12-07 - box_look)
                if str(what).startswith("box:") and (x, y) in f.seen:
                    put(self._box_img(48), x, y)
        _boss = self._boss_spot() if hasattr(self, "_boss_spot") else None   # (the route's Pokemon asleep across the way: Route 7's
        _boss_prop = None                                                    #  Snorlax - Kalos 11-29: the game's own field model when
        if _boss:                                                            #  there is one, 3d/unova/prop_xy_<id>.npz, else as the flat map)
            _pid = (self.area_data.get("area_boss") or {}).get("id")
            from src.dungeon import live3d as _l3b
            _boss_prop = _l3b.prop(self.game, "xy_%s" % _pid) if _pid and str((getattr(self, "_dl_key", None) or (None, None, ""))[2]).startswith("xy_ground/") else None
            if _boss_prop is None:
                put(self._boss_sprite(_pid) if _pid else None, _boss[0], _boss[1])
        for (x, y), key in f.items.items():   # (an item lying about)
            if (x, y) in f.seen:
                put(self._item_img(key) or self._ball_img(), x, y)
        if getattr(sc, "bdhc", None) is not None:   # (SoulSilver's own obstacles: to the game they are people, not part of the map's
            for (x, y), what in core.marked_decor(f.decor):   #  model, so the scene has none; 11-22: Tohjo Falls' hidden room had lost its rocks)
                if str(what).startswith("barrier:") and (x, y) in f.seen:   # (something barring the way, drawn as on the flat map:
                    _look = str(getattr(self, "_bars", {}).get((x, y), {}).get("look") or "")   # the Warehouse's shutters, 11-22)
                    if _look.startswith(("sheet:", "ow:", "mon:")):
                        put(self._stand_in_img(_look, self._bars.get((x, y), {})), x, y)
                    continue
                thing = SS_THINGS.get(str(what).split(":")[0])
                if str(what).startswith("box:") and self._here_art().get("box_look") == "boulder":
                    thing = "rock"   # (a boulder you push, tile by tile: Platinum's Victory Road and Distortion World)
                img = self._ss_thing(thing) if thing and (x, y) in f.seen else None
                if img is not None:   # (on the game's own floor there: our map calls the tile a wall, whose height is under it)
                    near = [h(*q) for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if f.walkable(*q)]
                    want = sum(near) / len(near) if near else h(x, y)
                    hy = min(sc.surfaces(x, y) or [h(x, y)], key=lambda v: abs(v - want))
                    sprites.append((img, (x + 0.5, hy, sc.wz(x, y) + 0.55), img.get_height() / 4 / 16 * SS_THING_K))
        for m in f.movers:
            if not self.run.visible(m.x, m.y) or m is self._ow_foe or getattr(m, "_vs_hidden", False):
                continue
            mo = getattr(m, "motion", None)
            fx, fy = mo.at() if mo is not None else (m.x, m.y)
            if mo is not None and mo.emote > 0:
                emotes.append((fx, fy))
            _tf = lambda f: _third.facing(f, getattr(self, "_dl_yaw", None)) if f else f   # (as the camera behind you sees it)
            if m.kind in ("wild", "walkup"):   # (walkup: drawn in by Honey or a swarm, src/states/overworld/wild_walkup.py)
                img = self._icon(m.payload, TILE, flip=(fx < self.run.player[0]), facing=_tf(getattr(m, "facing", None)))
            elif m.kind == "escort":
                from src.world import escorts as _esc
                _lm = getattr(_esc.leader_of(m), "motion", None)
                img = _esc.image(self, m, _lm.frame() if _lm is not None else 0)
            elif m.kind == "figure":
                self._fit_jumbo(m)   # (a Max Raid den's figure: on open ground, as on the flat map - 12-07)
                img = self._figure_img(m.payload, _tf(mo.facing), mo.frame()) if mo is not None else self._figure_img(m.payload)
                if getattr(m, "size", 1) > 1:   # (stood in the middle of its 2 x 2, as tall as a giant in an
                    fx, fy = fx + 0.5, fy + 0.5                  #  OVERWORLD-style battle: 3.6 tiles of picture)
                    if img is not None:
                        _bb = img.get_bounding_rect()
                        put(img, fx, fy, tall=3.6 * img.get_height() / max(1, _bb.height))
                        continue
            else:
                img = self._trainer_img(m.payload[1], _tf(m.facing), mo.frame() if mo is not None else 0)
            if m.kind == "walkup" and img is not None:   # (lunging, struck or fainting, as on the flat map: Let's Go, a swarm - 12-15)
                _ox, _oy = getattr(m, "_wu_off", None) or (0, 0)
                fx, fy = fx + _ox / TILE, fy + _oy / TILE
                if getattr(m, "_wu_flash", False):
                    from src.vfx.map_attacks import white
                    img = white(img)
                _al = getattr(m, "_wu_alpha", 255)
                if _al <= 0:
                    continue
                if _al < 255:
                    img = img.copy()
                    img.set_alpha(_al)
            put(img, fx, fy)
        for a in self._scenes().actors:   # (a scene's cast)
            ax, ay = a["m"].at()
            _ai = self._actor_img(a["sheet"], _third.facing(a["m"].facing, getattr(self, "_dl_yaw", None)), a["m"].frame(), native=bool(a.get("native")))
            from src.world import scene_air as _sa   # (a giant, as in towns: "big" - Spectrala's, 12-20)
            _ah, _at = _sa.height(a, pygame.time.get_ticks()), _sa.size(a, _ai, LIVE_SPRITE)
            if _ah is not None and _ai is not None:   # (up in the air: no shadow of its own, as in towns)
                sprites.append((_ai, (ax + 0.5, _ah, sc.wz(ax, ay) + 0.55), _at or __import__("src.states.overworld.dungeon", fromlist=["live_height"]).live_height(_ai, LIVE_SPRITE)))
                continue
            put(_ai, ax, ay, tall=_at)
            if a["spec"].get("no_shadow") and shadows and _ai is not None and _ai.get_width() > 1:   # (an illusion: a Golurk with no shadow)
                shadows.pop()
        if self._slope_on():   # (Grusha's slope run: the gates' poles, the Glalie: src/world/slope_run.py)
            from src.world import slope_run as _slope
            for _img, _px, _py, _tall in _slope.sprites(self):
                put(_img, _px, _py, tall=_tall)
            for _gx, _gy, _gf in _slope.movers(self):
                put(self._actor_img("mon:362", _third.facing(_gf, getattr(self, "_dl_yaw", None)), pygame.time.get_ticks() // 160), _gx, _gy, tall=1.5)
        # you, with your lead Pokemon a step behind (a hop over a ledge: up and down again)
        k = 1 - self.anim / STEP_FRAMES if self.anim > 0 else 1
        if getattr(self, "_air", None):   # (in the air on Paldea's ride)
            from src.world import paldea_rides as _prd
            k = _prd.part(self) if _prd.air(self) else k
        mfx, mfy = self._dl_feet()
        hop = math.sin(math.pi * k) * 0.55 if self.hop and self.anim > 0 else 0.0
        _keep = self.facing
        self.facing = _third.facing(_third.face8(self), getattr(self, "_dl_yaw", None)) or self.facing   # (you, as the camera behind you sees you)
        try:
            me = self._snow(self._player_img())   # (deep snow: you sink in it, src/dungeon/snow.py)
            from src.world import scenery as _scenery
            me = _scenery.grass_hide(self, me)   # (in tall grass: your legs hidden, 12-14)
        finally:
            self.facing = _keep
        from src.world import paldea_jump as _pj   # (Koraidon / Miraidon's jump: drawn up over your shadow, 12-20)
        lead = None if getattr(self, "_glide", None) or _pj.soaring(self) else self.follower()   # (gliding: your Pokemon rides in its Ball)
        surfing = self._on_surf() or (self.anim > 0 and self._on_surf(self.anim_from))
        _water = surfing
        from src.world import rides as _rides
        if surfing and _rides.swimming(_rides.active(self)):   # (12-02: your own ride Pokemon: you on it is your picture)
            surfing = False
            lead = None
        if surfing and me is not None:   # (on the water you ride your Pokemon, as the flat map draws it: 11-22, the Johto
            # review: "no Surf mount, you stand on the water". The same sheet, bobbing; you sit a little up on it.)
            ride = self._sheet_frame("base_surf.png", self.facing, col=(pygame.time.get_ticks() // 160) % 4, height=int(TILE * 0.95))
            me = self._extra_frame("surf", self.facing, 0) or me
            if ride is not None:
                put(ride, mfx, mfy - 0.02, 0.03 * math.sin(pygame.time.get_ticks() / 180))
                hop += 0.3
            lead = None
        from src.world import follow_trail as _ftr
        _ftr.note(self, mfx, mfy, h(mfx, mfy))   # (your path, for your Pokemon to walk: 12-17)
        _fs = _ftr.spot(self) if lead and me is not None and not self._backdrop else None
        if _fs:   # (12-17, Jordan: off the grid as you are, on the ground you stood on - never up a stair top's cliff)
            _fx, _fy, _fz, way = _fs
            _li = self._icon(lead, TILE, flip=way[0] > 0, facing=_third.facing(way, getattr(self, "_dl_yaw", None)) or way)
            from src.states.overworld.dungeon import follower_height
            put(_li, _fx, _fy, tall=follower_height(lead, _li, LIVE_SPRITE), z=_fz)   # (by its real height beside you, 12-06)
        # whoever walks with you (Lance and Dragonite, Platinum's five, Hugh...): behind your Pokemon, as on the flat map (12-12)
        for _who, (ax, ay), (bx, by), _ahead in (self._companion_spots() if me is not None and not self._backdrop and not _water else ()):
            way = (_ahead[0] - bx, _ahead[1] - by)
            way = (max(-1, min(1, way[0])), 0) if way[0] else (0, max(-1, min(1, way[1])) or 1)
            _ci = self._companion_img(_who, _third.facing(way, getattr(self, "_dl_yaw", None)) or way)
            _tall = None
            if _who == "Dragonite":   # (by its real height, as your lead)
                import types
                from src.states.overworld.dungeon import follower_height
                _tall = follower_height(types.SimpleNamespace(id=149), _ci, LIVE_SPRITE)
            put(_ci, ax + (bx - ax) * k, ay + (by - ay) * k, tall=_tall)
        _mz, _ml = _pj.drawn(self, h(mfx, mfy))
        put(me, mfx, mfy, hop + _ml, z=_mz)
        __import__("src.world.scenery", fromlist=["live_sprites"]).live_sprites(self, sprites, h, sc, cam)   # (leaves flying up from the grass, 12-14)
        screen.fill((0, 0, 0), view)
        sc.props = [(_boss_prop, (_boss[0] + 0.5, h(*_boss), sc.wz(*_boss) + 0.5), False)] if _boss_prop is not None else []
        sc.props += self._dl_props(sc, h)   # (a state's own models: Hyperspace's rift pieces)
        screen.blit(sc.render(size, cam, sprites, shadows=shadows if getattr(self, "shadows", False) else (), you=me), view.topleft)

        def at(x, y):
            p = sc.project(size, cam, (x + 0.5, h(x, y), sc.wz(x, y) + 0.55))
            if p is None:
                return pygame.Rect(-999, -999, TILE, TILE)
            return pygame.Rect(int(view.x + p[0] - TILE / 2), int(view.y + p[1] - TILE), TILE, TILE)
        at.ground = __import__("src.world.guide_arrow", fromlist=["live_ground"]).live_ground(sc, size, cam, h, view)
        screen.set_clip(view)
        self._draw_cave_light(screen, at(*self.run.player).center)   # (a dark cave: a small light round you, till Flash)
        self._draw_tap_marks(screen, at)
        # the ways out: one sign over each road saying where it goes (as the flat map does)
        ways = {}
        for (x, y), target in (() if self._backdrop else f.exits.items()):   # (none behind a battle: a Titan's, titan_view)
            if str(target).startswith("WARP:") or target == "BOSS":
                continue
            ways.setdefault(target, []).append((x, y))
        _px, _py = self.run.player
        _placed = []
        for target, tiles in ways.items():
            tiles.sort()
            spot = tiles[len(tiles) // 2]
            if max(t[0] for t in tiles) - min(t[0] for t in tiles) > 12 or max(t[1] for t in tiles) - min(t[1] for t in tiles) > 12:
                # (G5 12-11: a way out scattered over the map - Area Zero's drop and climb spots - is signed at its
                #  spot nearest you, and not at all from far off: a far sign projects onto the horizon, over the others)
                spot = min(tiles, key=lambda t: abs(t[0] - _px) + abs(t[1] - _py))
                if abs(spot[0] - _px) + abs(spot[1] - _py) > 30:
                    continue
            r = at(*spot)
            name = (self._floor_name(self.run.index + (1 if target == core.STAIRS else -1))
                    if target in (core.STAIRS, core.STAIRS_UP) else self._area_name(target))
            tag = fonts["caption"].render(theme.pokemon_word(str(name).upper()), True, (255, 255, 255))
            pill = tag.get_rect(center=r.center).inflate(12, 6)
            if view.inflate(120, 120).colliderect(pill):
                pill.clamp_ip(view.inflate(-8, -8))
                for _o in sorted(_placed, key=lambda q: -q.y):   # (never over another sign: the next one up)
                    if pill.colliderect(_o):
                        pill.bottom = _o.top - 2
                _placed.append(pill)
                pygame.draw.rect(screen, (30, 36, 58), pill, border_radius=8)
                screen.blit(tag, tag.get_rect(center=pill.center))
        from src.world import poke_radar as _radar, dexnav as _dexnav, phenomena as _phen
        _radar.draw(self, screen, at)
        _dexnav.draw(self, screen, at)
        _phen.draw(self, screen, at)
        __import__("src.world.hisui_distortion_fx", fromlist=["draw"]).draw(self, screen, at)   # (Hisui's space-time distortions, 12-03)
        __import__("src.world.ambush", fromlist=["draw"]).draw(self, screen, at)   # (ambush spots, 11-24)
        for ex, ey in emotes:
            r = at(int(round(ex)), int(round(ey)))
            theme.shadow_text(screen, "!", fonts["label"], r.centerx - 4, r.y - 34, color=(230, 60, 50))
        if self.mode == "MAP" and not self._backdrop:
            self._draw_guide(screen, at)   # (the guide arrow: the live routes never had the marker; 12-16)
        screen.set_clip(None)
        return at
