"""Koraidon / Miraidon's jump (12-20, Jordan: "add jumping for koraidon/miraidon. that would be how climbing and soaring work"),
as in Scarlet and Violet: B - or Space with nothing to do in front of you - or the JUMP button.

    jump     from the Treasure Hunt on (pd_ceremony), on the open maps: up and down again, and you keep walking as you do
             it, tile by tile - so whoever sees you and whatever waits on the way still does. Higher with the High Jump.
    climb    (pd_ride_climb) jump at a steep face and it takes hold: then walk up, down or along it. Walking into one no
             longer climbs it by itself. A low face is still leapt in one with the High Jump, before it can climb.
    glide    (pd_tusk) jump again in the air: on and down, steered by the arrows, till the ground meets you. Again: let go.
             A wall it can climb: it takes hold there. Over water it can't swim: on to the nearest shore.
    ride     the RIDE button or R (+ on a controller): on its back till pressed again, at its running speed; your own
             Pokemon is in its Ball meanwhile (12-20, Jordan). You're on foot in buildings and caves, back on outside.
    fly      (pd_ride_fly, after The Indigo Disk) hold the button in the air to rise.

A route you walk by tapping, or the guide's, jumps at the faces on its own. What you can do: paldea_rides.has (synced with
your lead in the Terarium: what it can do). While you glide you are still on the tile you left (state._air, kind "soar":
paldea_rides.feet / height give where you're drawn); the landing is a step like any other. You never land where you could
not have got to with the abilities you have - round a road block, in a pocket with no way out (zones) - and a story scene
waiting on the ground you pass over sets you down in it (scenes). The numbers are ours."""
import bisect
import math
import re

import pygame

HOP, HOP_HIGH = (14, 1.1), (18, 1.9)   # (frames, tiles up: before and with the High Jump)
SPEED = 0.5         # (gliding, tiles a frame: a little over the Dash)
RATIO, RATIO_FLY = 4.0, 10.0   # (tiles on for each tile down)
TURN = 7.0          # (degrees a frame toward the arrows held)
RISE, CEILING = 0.2, 20.0      # (Fly: tiles up a frame, and how far over where you took off)
BEAT = 1.0          # (and at each press of the button)
LET_GO = 0.7        # (tiles down a frame, having let go)
OVER = 1.0          # (a rise this much over you stops you; less, and you land on it)
NEAR = 40           # (how far a place to land is looked for, tiles)
RIDING = "pd_riding"
JUMP_KEYS = (pygame.K_b, pygame.K_SPACE)
SHUT = "c#Trq"      # (as dev/builders/paldea_rides.py's, but water and steep faces: those by what you can do)


def _pr():
    from src.world import paldea_rides
    return paldea_rides


def _story(state):
    return state.game.story_manager


def _here(state):
    return tuple(state._fm_here())


def _live(state):
    got = getattr(state, "_dl_live", None) if hasattr(state, "run") else getattr(state, "_live", None)
    return got() if got else None


def _height(state, x, y):
    return (state._dl_height if hasattr(state, "run") else state._live_height)(x, y)


def _feet(state):
    return (state._dl_feet if hasattr(state, "run") else state._live_feet)()


def _rows(state):
    return (state._here_art().get("art") or []) if hasattr(state, "run") else (getattr(state, "rows", None) or [])


def can(state):
    """The ride (or the Pokemon you're synced with) can jump here: Paldea's open maps in 3D, on dry land."""
    pr, story = _pr(), _story(state)
    if not pr.here(story) or getattr(state, "room", None) or getattr(state, "_picnic", None) or pr.crater(getattr(state, "area_key", "")):
        return False
    from src.world import free_move, paldea_synchro, rides
    if not paldea_synchro.on(state):
        if not pr.mount(story):
            return False
        area = rides._area(state)
        if hasattr(state, "run") and (area.get("area_type") != "wild_route" or str(area.get("battle_type") or "") == "cave"):
            return False
    return free_move.on(state) and not rides.on_water(state)


# ---------------------------------------------------------------- on its back
def riding(state):
    """You got on it with the RIDE button, and are where it can carry you."""
    from src.world import paldea_synchro, rides
    if not _story(state).story_flags.get(RIDING) or not hasattr(state, "_fm_here") or getattr(state, "_backdrop", False) \
            or getattr(state, "_scene_lock", False) or getattr(state, "_picnic", None) or getattr(state, "room", None) or paldea_synchro.on(state):
        return False
    area = rides._area(state)
    return not hasattr(state, "run") or (area.get("area_type") == "wild_route" and str(area.get("battle_type") or "") != "cave")


def fast(state):
    """On its back you go at its running speed, Shift or not (swimming: as ever)."""
    from src.world import rides
    return riding(state) and bool(rides.active(state)) and not rides.on_water(state)


def toggle(state):
    """The RIDE button: on, or off again. True if it did."""
    from src.world import paldea_synchro
    if not can(state) or paldea_synchro.on(state) or hopping(state) or soaring(state) or state._fm_busy():
        return False
    flags = _story(state).story_flags
    if flags.pop(RIDING, None) is None:
        flags[RIDING] = True
    return True


def ride_button(state):
    """(label, action) of the RIDE button, or None: it can't come out here."""
    from src.world import paldea_synchro
    if not (can(state) or soaring(state)) or paldea_synchro.on(state):
        return None
    return ("GET OFF" if riding(state) else "RIDE"), lambda: toggle(state)


# ---------------------------------------------------------------- steep faces
def slope(state, t):
    """t is a steep face ("/")."""
    x, y = t
    if hasattr(state, "run"):
        f = state.run.floor
        return tuple(t) in f.__dict__.get("_scaled", {}) or str(f.decor.get(tuple(t), "")).startswith("climb:")
    rows = getattr(state, "rows", None) or []
    return 0 <= y < len(rows) and 0 <= x < len(rows[y]) and rows[y][x] == "/"


def _link(state, dx, dy):
    """(landing, "jump" | "glide") over the face beside you, before the ride climbs, or None."""
    return _pr().landing(_story(state), state.area_key, _rows(state), _here(state), dx, dy)


def wall(state, dx, dy):
    """Walking (dx, dy) from here would go onto a steep face from the ground, and that takes a jump now."""
    x, y = _here(state)
    if hopping(state) or not slope(state, (x + dx, y + dy)) or slope(state, (x, y)) or not can(state):
        return False
    return _pr().has(_story(state), "climb") or bool(_link(state, dx, dy))


def at_wall(state):
    """You face a steep face your ride can get up, down or over."""
    return hasattr(state, "_fm_here") and wall(state, *_face(state))


def step(state, dx, dy):
    """The walker's held-arrow step (dx, dy): True if it is dealt with here - a steep face, and you haven't jumped."""
    if wall(state, dx, dy):
        if getattr(state, "toast_timer", 0) <= 0:
            state.flash(hint(state), 90)
        return True
    if hopping(state):
        got = _link(state, dx, dy)
        if got and got[1] == "glide":   # (off a high face mid-jump: it spreads its wings)
            return soar(state, (dx, dy))
        if got:
            state._jump = None   # (the leap over a low face: its own arc)
        x, y = _here(state)
        if not got and slope(state, (x + dx, y + dy)) and not slope(state, (x, y)) and not _pr().has(_story(state), "climb"):
            return True   # (too steep yet: up and down in front of it)
    return False


def hint(state):
    from src.world import paldea_synchro, paldea_version
    who = "Your Pokemon" if paldea_synchro.on(state) else paldea_version.words(_story(state))["legend"]
    return "Jump at it (B or Space)! %s %s" % (who, "will take hold and climb." if _pr().has(_story(state), "climb") else "can get over that.")


# ---------------------------------------------------------------- the jump
def hopping(state):
    return bool(getattr(state, "_jump", None))


def soaring(state):
    a = getattr(state, "_air", None)
    return bool(a and a.get("soar"))


def up(state):
    """On the ride for the jump, the glide or the climb (rides.active: its picture is you on it)."""
    if hopping(state) or soaring(state):
        return True
    return slope(state, _here(state)) and can(state) if hasattr(state, "_fm_here") else False


def drawn(state, ground):
    """(the ground under you, how far over it to draw you) - your shadow stays down there."""
    if soaring(state):
        low = min(ground, state._air.get("low", ground))
        return low, ground - low
    return ground, lift(state)


def lift(state):
    """How far off the ground the jump has you now (tiles)."""
    j = getattr(state, "_jump", None)
    return j["arc"] * math.sin(math.pi * min(1.0, j["t"] / float(j["n"]))) if j else 0.0


def hop(state):
    n, arc = HOP_HIGH if _pr().has(_story(state), "jump") else HOP
    state._jump = {"t": 0, "n": n, "arc": arc}


def _free(state):
    """Nothing else is going on: you could take a step now."""
    from src.world import free_move
    if state._fm_busy() or getattr(state, "_scene_lock", False) or getattr(state, "sliding", None) or getattr(state, "_ride", None) \
            or getattr(state, "_pose_then", None) or getattr(state, "_walker", None) or getattr(state, "_stun", 0):
        return False
    return getattr(state, "anim", 0) <= 0 or free_move.gliding(state)


def _held(state):
    """The way the arrows held point on the map (a float vector), or None."""
    from src.world import free_move, third_cam
    way = free_move.keys_way(state)
    return third_cam.by_screen(way, third_cam.view_yaw(state)) if way else None


def press(state):
    """The jump button. True if it did something."""
    pr, story = _pr(), _story(state)
    if soaring(state):
        a = state._air
        if a["fly"]:
            a["z"] = min(a["top"], a["z"] + BEAT)
        else:
            a["drop"] = True   # (let go: straight down)
        return True
    if hopping(state):
        return pr.has(story, "glide") and soar(state, _held(state) or _face(state))
    if not can(state) or not _free(state):
        return False
    if slope(state, _here(state)):   # (off the wall you're on, away from it)
        return pr.has(story, "glide") and soar(state, _down(state))
    hop(state)
    face = _face(state)
    x, y = _here(state)
    if not _held(state) and not (face[0] and face[1]) and slope(state, (x + face[0], y + face[1])):
        state._fm_step(*face)   # (stood facing a wall: at it)
    return True


def _face(state):
    from src.world import third_cam
    return tuple(third_cam.face8(state)) or (0, 1)


def _down(state):
    x, y = _here(state)
    ways = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    return min(ways, key=lambda d: _height(state, x + d[0], y + d[1]) if _kind(state, (x + d[0], y + d[1])) in ("land", "face") else 1e9)


def event(state, e):
    """A key or a tap on the map: True if it's the jump's (Space: in the air, or at a steep face - else the walkers' own code
    acts first, then act() below)."""
    if e.type == pygame.KEYDOWN:
        if e.key == pygame.K_b or (e.key == pygame.K_SPACE and (hopping(state) or soaring(state) or wall(state, *_face(state)))):
            return bool(press(state)) or soaring(state)
        if e.key == pygame.K_r and toggle(state):
            return True
        return soaring(state) and e.key not in state._fm_keys() and e.key != pygame.K_c   # (in the air: only steering and the camera)
    if soaring(state) and e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
        for b in state._buttons():
            if b[0].collidepoint(e.pos) and getattr(b[3], "__name__", "") == "jump_press":
                press(state)
        return True
    return False


def button(state):
    """(label, action) of the JUMP button, or None: no ride to jump on here."""
    if soaring(state):
        label = "RISE" if state._air["fly"] else "LET GO"
    elif hopping(state) and _pr().has(_story(state), "glide"):
        label = "GLIDE"
    elif can(state):
        label = "JUMP"
    else:
        return None

    def jump_press():
        press(state)
    return label, jump_press


def act(state, e):
    """Space, with nothing in front of you to use."""
    return e.key == pygame.K_SPACE and press(state)


def _holding():
    try:
        got = pygame.key.get_pressed()
        return any(got[k] for k in JUMP_KEYS)
    except pygame.error:
        return False


# ---------------------------------------------------------------- where a glide may come down
def _swims(state):
    from src.world import hms
    return hms.usable(_story(state), "HM_SURF")


def _kind(state, t):
    """What's at tile t: "land", "water", "face" (steep), "taken" (someone there, a sign, a way out), "solid", None: off the map."""
    t = tuple(t)
    if hasattr(state, "run"):
        from src.dungeon import core
        f = state.run.floor
        if not f.inside(*t):
            return None
        if slope(state, t):
            return "face"
        if t in f.exits or f.mover_at(*t) is not None:
            return "taken"
        if f.tile(*t) in (core.SURF, core.WATER):
            return "water"
        return "land" if f.walkable(*t) and not f.decor.get(t) else "solid"
    if not (0 <= t[0] < state.w and 0 <= t[1] < state.h):
        return None
    c = state.rows[t[1]][t[0]]
    if c in "/o":
        return "face" if c == "/" else "water"
    if t in state.exits or t in state.doors or t in state.signs or t in state._people():
        return "taken"
    return "land" if state._open(t) else "solid"


class Zones:
    """The map's pieces of ground you can walk (swim, climb) across without a jump, and which of them you can get to."""
    def __init__(self, rows, shut, blocks=()):
        self.up, self.rows = [], []
        cut = {}
        for x, y in blocks:
            cut.setdefault(y, set()).add(x)
        find, pat, last = self.find, re.compile("[^" + re.escape(shut) + "]+"), []
        for y, row in enumerate(rows):
            if y in cut:
                row = "".join("c" if x in cut[y] else c for x, c in enumerate(row))
            runs, i = [], 0
            for m in pat.finditer(row):
                a, b, n = m.start(), m.end(), len(self.up)
                self.up.append(n)
                while i < len(last) and last[i][1] <= a:
                    i += 1
                j = i
                while j < len(last) and last[j][0] < b:
                    p, q = find(last[j][2]), find(n)
                    if p != q:
                        self.up[max(p, q)] = min(p, q)
                    j += 1
                runs.append((a, b, n))
            self.rows.append(runs)
            last = runs

    def find(self, n):
        while self.up[n] != n:
            self.up[n] = self.up[self.up[n]]
            n = self.up[n]
        return n

    def at(self, t):
        if not 0 <= t[1] < len(self.rows):
            return None
        runs = self.rows[t[1]]
        i = bisect.bisect_right(runs, (t[0], 1 << 30, 0)) - 1
        return self.find(runs[i][2]) if i >= 0 and runs[i][0] <= t[0] < runs[i][1] else None

    def reach(self, start, links):
        """The pieces you can get to from start by the faces crossed ({(x, y, dx, dy): (landing, kind)})."""
        ways = {}
        for (x, y, _dx, _dy), (b, _k) in links.items():
            p, q = self.at((x, y)), self.at(b)
            if p is not None and q is not None and p != q:
                ways.setdefault(p, set()).add(q)
        got, todo = {self.at(start)} - {None}, [self.at(start)]
        while todo:
            for q in ways.get(todo.pop(), ()):
                if q not in got:
                    got.add(q)
                    todo.append(q)
        return got


def zones(state):
    """(Zones, the pieces of ground you may land on: None = any) for a glide from here."""
    pr, story = _pr(), _story(state)
    from src.world import paldea_synchro
    climb, swim = pr.has(story, "climb"), _swims(state)
    blocks = sorted(t for t, w in state.run.floor.decor.items() if str(w).startswith("barrier:")) if hasattr(state, "run") \
        else sorted(tuple(t) for t in getattr(state, "barred", None) or ())
    k = (state.area_key, climb, swim, tuple(blocks))
    if state.__dict__.get("_soar_zones", (None,))[0] != k:
        state._soar_zones = (k, Zones(_rows(state), SHUT + ("" if climb else "/") + ("" if swim else "o~"), blocks))
    z = state._soar_zones[1]
    if pr.has(story, "fly") and not paldea_synchro.on(state):
        return z, None
    return z, z.reach(_here(state), pr.links(story, state.area_key, _rows(state)))


def _may_land(state, a, t, z):
    """Tile t can be landed on from height z."""
    k = _kind(state, t)
    if k != "land" and not (k == "water" and a["swim"]) and not (k == "face" and a["climb"]):
        return False
    if a["may"] is not None and a["zones"].at(t) not in a["may"]:
        return False
    if k == "water" and hasattr(state, "_has_shore") and not state._has_shore(t):
        return False
    return _ground(state, t) <= z + OVER


def _ground(state, t):
    """The ground's height at t under you (not your own height in the air)."""
    a, state._air = state._air, None
    try:
        return _height(state, *t)
    finally:
        state._air = a


def _nearest(state, a, at, z):
    """The nearest tile to `at` you can come down on, or the one you left."""
    cx, cy = int(round(at[0])), int(round(at[1]))
    best = None
    for r in range(NEAR + 1):
        if best is not None and r * r > best[0]:
            break
        for dx in range(-r, r + 1):
            for dy in ((-r, r) if abs(dx) != r else range(-r, r + 1)):
                t = (cx + dx, cy + dy)
                d = (t[0] - at[0]) ** 2 + (t[1] - at[1]) ** 2
                if (best is None or d < best[0]) and _may_land(state, a, t, z):
                    best = (d, t)
    return best[1] if best else a["from"]


def _scene_zones(state):
    """The zones of the story scenes waiting on this map."""
    sc = state._scenes() if hasattr(state, "run") else getattr(state, "scenes", None)
    out = []
    for s in getattr(sc, "list", None) or ():
        trig = s.get("trigger")
        if isinstance(trig, dict) and trig.get("zone") and sc.pending(s):
            out.append(tuple(trig["zone"]))
    return out


# ---------------------------------------------------------------- gliding
def soar(state, way):
    """Into the air from where you are, heading way. True."""
    pr, story = _pr(), _story(state)
    fx, fy = _feet(state)
    z = _height(state, fx, fy) + max(0.3, lift(state))
    here = _here(state)
    zn, may = zones(state)
    state._jump = state._fo = None
    state.walk_goal = None
    state._air = {"soar": True, "kind": "soar", "from": here, "to": here, "n": 1, "h0": z, "h1": z, "arc": 0.0,
                  "x": float(fx), "y": float(fy), "z": z, "top": z + CEILING, "ang": math.atan2(way[1], way[0]), "drop": False,
                  "swim": _swims(state), "climb": pr.has(story, "climb"), "fly": pr.has(story, "fly"),
                  "zones": zn, "may": may, "scenes": _scene_zones(state)}
    state.anim, state.anim_from = 3, here
    return True


def _top(state, t):
    """The highest ground of the scene at t (rock has no height on the walk grid), or None."""
    got = _live(state)
    try:
        return got[0].ground_at(int(t[0]), int(t[1]))
    except Exception:
        return None


def tick(state):
    """Once a frame, before the walker moves you: the jump's frames, the glide, and a path's own jump at a steep face."""
    j = getattr(state, "_jump", None)
    if j and not state._fm_busy():
        j["t"] += 1
        if j["t"] >= j["n"]:
            state._jump = None
    if soaring(state):
        return _soar_on(state)
    if hasattr(state, "run") and not getattr(state.run, "player", None):
        return
    here = _here(state)
    was, state._jump_was = state.__dict__.get("_jump_was"), here
    if was and was != here and not j and abs(was[0] - here[0]) + abs(was[1] - here[1]) == 1 \
            and slope(state, here) and not slope(state, was) and can(state):
        hop(state)   # (a tapped path, the guide's: at the wall by itself)


def _soar_on(state):
    a = state._air
    if _here(state) != a["to"]:
        state._air = None   # (moved by something else - a scene, a warp)
        return
    state.anim = 3   # (in the air: no steps till you're down)
    if state._fm_busy() or getattr(state, "_scene_lock", False):
        return   # (someone talking: you hang there till they're done)
    from src.world import free_move, third_cam
    way = _held(state)
    if way:
        diff = (math.atan2(way[1], way[0]) - a["ang"] + math.pi) % (2 * math.pi) - math.pi
        lim = math.radians(TURN)
        a["ang"] += max(-lim, min(lim, diff))
    third_cam.turn8(state, *free_move.round8(math.cos(a["ang"]), math.sin(a["ang"])))
    if a["drop"]:
        a["z"] -= LET_GO
        speed = 0.0
    else:
        a["z"] += RISE if a["fly"] and _holding() and a["z"] < a["top"] else -SPEED / (RATIO_FLY if a["fly"] else RATIO)
        speed = SPEED
    q = (a["x"] + math.cos(a["ang"]) * speed, a["y"] + math.sin(a["ang"]) * speed)
    t = (int(round(q[0])), int(round(q[1])))
    kind = _kind(state, t)
    if kind is None:   # (the map's edge)
        return land(state, _nearest(state, a, (a["x"], a["y"]), a["z"]))
    top = _top(state, t) if kind == "solid" else _ground(state, t)
    if top is not None and top > a["z"] + OVER:   # (a wall in front of you)
        if kind == "face" and _may_land(state, a, t, top):
            return land(state, t)
        return land(state, _nearest(state, a, (a["x"], a["y"]), a["z"]))
    a["x"], a["y"] = q
    if top is None:
        top = a.get("low", _ground(state, a["from"]))   # (nothing known there: the last ground you were over)
    a["low"] = top
    if kind in ("land", "water") and any(x0 <= t[0] <= x1 and y0 <= t[1] <= y1 for x0, y0, x1, y1 in a["scenes"]) and _may_land(state, a, t, a["z"]):
        return land(state, t)   # (someone's waiting for you there)
    if a["z"] <= top + 0.1:
        a["z"] = max(a["z"], top)
        land(state, t if _may_land(state, a, t, a["z"]) else _nearest(state, a, q, a["z"]))


def land(state, t):
    """Down onto tile t from where you are in the air."""
    a = state._air
    x, y, z, way = a["x"], a["y"], a["z"], free_dir(a["ang"])
    t = tuple(t)
    state._air = None
    if hasattr(state, "run"):
        state.anim = 0
        if t != _here(state) and not state._ride_land(t, "glide", *way):
            t = _here(state)
    elif t != _here(state):   # (a step onto it from beside: everything a step does)
        state.anim = 0
        left = _here(state)
        state.player = (t[0] - way[0], t[1] - way[1])
        state._step_tile(*way)
        if state.game.current_state is not state:
            return True
        if _here(state) not in (t, left) and abs(state.player[0] - t[0]) + abs(state.player[1] - t[1]) <= 1:
            state.player = t
            state.steps += 1
            state._remember()
        t = _here(state)
    n = max(2, int(math.ceil(math.hypot(t[0] - x, t[1] - y) / (SPEED * 1.6))))
    state._air = {"from": (x, y), "to": t, "n": n, "h0": z, "h1": _height(state, *t), "arc": 0.0, "kind": "glide"}
    state.anim, state.anim_from = n, t
    state.partner = state.partner_from = t
    state._jump_was = t
    (state.__dict__.get("_lead_path") or []).clear()   # (your Pokemon comes out again behind you)
    return True


def free_dir(ang):
    c, s = math.cos(ang), math.sin(ang)
    return (1 if c > 0 else -1, 0) if abs(c) >= abs(s) else (0, 1 if s > 0 else -1)
