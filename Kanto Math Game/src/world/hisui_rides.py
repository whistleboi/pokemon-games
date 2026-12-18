"""Hisui's ride Pokemon (12-02, Jordan: "riding systems"; Pokemon Legends: Arceus). Each ride is a warden's gift (its
story flag, src/world/hms.py RIDE_FLAGS for what it opens). The Celestica Flute in the Bag picks which land ride carries
you (or none: on foot; never picked = Wyrdeer); on the water Basculegion carries you on its own. Riding is drawn by
Systems' src/world/rides.py (active(): Hisui's land ride from current() here, in the wild areas).

- Wyrdeer, Ursaluna, Sneasler: land rides - any of them goes at running speed (dungeon.skating).
- Ursaluna: its nose finds buried things - while you ride it, the map's hidden items (Hisui's: the game's own dig spots,
  dev/builders/town_maps/hisui.py) show on its panel and are dug up when you step on them; on foot they stay buried.
- Sneasler: climbs the rock walls (hms HM_ROCK_CLIMB, whichever ride you're on).
- Basculegion: the water (hms HM_SURF), drawn under you instead of the shared surfing Pokemon.
- Braviary (batch 5): Fly between the camps; (canon gaps G6, 12-14) the glide - walk off a drop of two tiles (4 m) or
  more and Braviary carries you down and on, out over what's below, landing where the ground meets its glide (GLIDE_RATIO
  tiles on for each tile down, at most GLIDE_MAX): PLA's glide-only ledges and islands open that way. Drawn in the live 3D
  view, Braviary's ride picture under you (src/world/rides.py), lasting by how far it goes (src/world/hisui_field.py).
The current ride is story_flags["hi_mount"] (a name below, or "" on foot).
"""
import math

REGION = "HISUI"
LAND = (   # (name, species id, the flag that gives it, its name to show)
    ("wyrdeer", 899, "hi_ride_wyrdeer", "Wyrdeer"),
    ("ursaluna", 901, "hi_ride_ursaluna", "Ursaluna"),
    ("sneasler", 903, "hi_ride_sneasler", "Sneasler"),
)
WATER = (902, "hi_ride_basculegion", "Basculegion")


def _here(story):
    try:
        return str(story.get_current_region()).upper() == REGION
    except Exception:
        return False


def owned(story):
    """The land rides you have: [(name, id, label)]."""
    flags = story.story_flags or {}
    return [(n, pid, label) for n, pid, flag, label in LAND if flags.get(flag)]


def current(story):
    """The land ride carrying you now (its name), or None - on foot, or not in Hisui."""
    if not _here(story):
        return None
    name = (story.story_flags or {}).get("hi_mount")
    if (story.story_flags or {}).get(GLIDING) and (story.story_flags or {}).get(GLIDE_FLAG):
        return "braviary"   # (mid-glide: Braviary has you)
    if name is None:   # (never picked: Wyrdeer, the first ride - "" is on foot, picked)
        name = "wyrdeer"
    return name if any(n == name for n, _pid, _label in owned(story)) else None


def species(name):
    return next((pid for n, pid, _f, _l in LAND if n == name), WATER[0] if name == "basculegion" else None)


def water_id(story):
    """Basculegion's species id when it carries you on the water (Hisui, its ride given), else None."""
    return WATER[0] if _here(story) and (story.story_flags or {}).get(WATER[1]) else None


def set_mount(story, name):
    """Ride name (or "" / None: get down). Returns the line to show."""
    story.story_flags["hi_mount"] = name or ""
    if not name:
        return "You get down and go on foot."
    label = next((label for n, _pid, label in owned(story) if n == name), name.title())
    words = {"wyrdeer": "Wyrdeer bounds over - hop on!", "ursaluna": "Ursaluna lumbers over, sniffing the ground.",
             "sneasler": "Sneasler leaps down from somewhere high - hold on tight!"}
    return "You play the Celestica Flute... " + words.get(name, label + " comes to carry you!")


def digs(story):
    """Riding Ursaluna: buried things show and get dug up."""
    return current(story) == "ursaluna"


_DIG = None


def dig_roll(item, rng=None):
    """A dig spot's find: "DIG:<set>" rolls the game's own loot table (search_item_set.bin -> assets/data/hisui_dig.json,
    G1b: rate out of 100, how many) - (ITEM, count); anything else is itself, one."""
    global _DIG
    if not str(item).startswith("DIG:"):
        return item, 1
    if _DIG is None:
        try:
            import json
            import os
            with open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "hisui_dig.json"), encoding="utf-8") as f:
                _DIG = json.load(f)
        except (OSError, ValueError):
            _DIG = {}
    rows = _DIG.get(item[4:]) or [["STAR_PIECE", 1, 1]]
    import random
    r = (rng or random).random() * sum(int(x[1]) for x in rows)
    for k, rate, n in rows:
        r -= int(rate)
        if r < 0:
            return k, int(n)
    return rows[-1][0], int(rows[-1][2])


# ---- Braviary's glide (canon gaps G6, 12-14; 12-17, Jordan: "shouldn't I be able to glide down off cliffs?" and "check glide
# speed. it seemed slow"): off a drop on Braviary you glide on and down, steered by the arrows held (it turns toward them, as
# in Legends: Arceus), faster than running, sinking slowly, until the ground meets you. Meeting the sea - or a wall too high
# to clear - sets you down on the nearest land, as the game puts you back on land.
GLIDE_FLAG = "hi_ride_braviary"
GLIDING = "hi_gliding"      # (set while you're in the air)
GLIDE_RATIO = 4.0           # (tiles on for each tile of height lost: ours - PLA gives no figure; a slow sink)
GLIDE_MIN = 2.0             # (the drop, in tiles of height, that's worth a glide: a ledge you'd step off isn't)
GLIDE_MAX = 100             # (tiles at most: from Veilstone Cape's cliffs, 22 tiles up, down to the sea)
GLIDE_SPEED = 0.6           # (tiles a frame, 15 a second: about twice running - 12-17, the old glide was no faster than it)
GLIDE_LIFT = 6              # (frames of take-off)
GLIDE_TURN = 7.0            # (degrees the glide turns a frame toward the arrows held)
LAND_NEAR = 40              # (how far the nearest land is looked for, tiles)
LAND_FAR = 30               # (...and the nearest shore, having met the sea - further off, no glide that way)


def can_glide(story):
    return _here(story) and bool((story.story_flags or {}).get(GLIDE_FLAG))


def _wet(f, t):
    from src.dungeon import core
    return f.tile(*t) in (core.SURF, core.WATER)


def _lands(state, t, h0):
    """Somewhere to come down on: open, dry, nobody there, not a way out, under where you were."""
    f = state.run.floor
    return (0 <= t[0] < f.w and 0 <= t[1] < f.h and f.walkable(*t) and not _wet(f, t) and f.mover_at(*t) is None
            and t not in f.exits and state._dl_height(*t) < h0 - 0.5)


def nearest_land(state, at, h0, low=None, reach=None):
    """The nearest tile to `at` (x, y, floats) you can be set down on, or None. low: the sea's height where you met it -
    the shore at that level first (a beach), not back up on the cliff you left."""
    if low is not None:
        got = nearest_land(state, at, min(h0, low + 2.5), reach=LAND_FAR)
        if got:
            return got
    cx, cy = int(round(at[0])), int(round(at[1]))
    best = None
    for r in range(0, (reach or LAND_NEAR) + 1):
        for dx in range(-r, r + 1):
            for dy in (-r, r) if abs(dx) != r else range(-r, r + 1):
                t = (cx + dx, cy + dy)
                if _lands(state, t, h0):
                    d = (t[0] - at[0]) ** 2 + (t[1] - at[1]) ** 2
                    if best is None or d < best[0]:
                        best = (d, t)
        if best:
            return best[1]
    return None


def _top(state, t):
    """The scene's highest ground over tile t (tiles), or None (12-17: Veilstone Cape's rock faces read 0 on the walk grid,
    and the glide went through them)."""
    try:
        sc = state._dl_live()[0]
        return sc.ground_at(int(t[0]), int(t[1]))
    except Exception:
        return None


def plan(state, p, h0, vx, vy):
    """Where a glide from p (x, y floats) at height h0 heading (vx, vy) comes down: the tile, or None (off the map, no land
    near where it ends)."""
    f, h = state.run.floor, state._dl_height
    n = math.hypot(vx, vy) or 1.0
    vx, vy = vx / n, vy / n
    step = 0.25
    last, wet = (p[0], p[1]), None
    start = (int(round(p[0])), int(round(p[1])))
    for k in range(1, int(GLIDE_MAX / step) + 1):
        d = k * step
        q = (p[0] + vx * d, p[1] + vy * d)
        t = (int(round(q[0])), int(round(q[1])))
        if not (0 <= t[0] < f.w and 0 <= t[1] < f.h):   # (out past the map's edge: over the sea, the shore at its level)
            return nearest_land(state, last, h0, wet or None)
        if t == start:   # (still over the tile you left)
            last = q
            continue
        line = h0 - d / GLIDE_RATIO
        if not f.walkable(*t) and not _wet(f, t):   # (rock, a cliff's face: the walk grid has no height there - the scene's
            top = _top(state, t)                    #  own ground does; a rise over you stops the glide, trees don't)
            if top is not None and top > line + 1.0:
                return nearest_land(state, last, h0)
            last = q
            continue
        ground = h(*t)
        if ground >= line - 0.5:   # (the glide meets the ground or the sea here)
            if d >= 1.5 and _lands(state, t, h0) and ground <= line + 0.75:
                return t
            return nearest_land(state, q if _wet(f, t) else last, h0, ground if _wet(f, t) else None)
        last = q
        wet = _wet(f, t) and ground
    return nearest_land(state, last, h0, wet or None)   # (still in the air at the end: down there, and onto the nearest land)


def glide(state, at, dx, dy):
    """The tile Braviary sets you down on walking off the edge at `at` that way, or None (no Braviary, not a drop, a
    flat map, nowhere to land)."""
    if (dx and dy) or not (dx or dy) or not can_glide(state.game.story_manager):
        return None
    area = getattr(state, "area_data", None) or {}
    if area.get("area_type") not in ("wild_route", "dungeon") or str(area.get("battle_type") or "") in ("cave", "indoor"):
        return None
    if not hasattr(state, "_dl_live") or not state._dl_live():
        return None
    f = state.run.floor
    h = state._dl_height
    to = (at[0] + dx, at[1] + dy)
    if not (0 <= to[0] < f.w and 0 <= to[1] < f.h):
        return None
    h0 = h(*at)
    if f.walkable(*to) and not _wet(f, to) and not state._level_edge(at, to) and not state._height_edge(at, to):
        return None   # (an ordinary step)
    if h0 - h(*to) < GLIDE_MIN:
        return None   # (not a drop: a wall, a rise, a ledge you'd only hop)
    t = plan(state, at, h0, dx, dy)
    if not t or abs(t[0] - at[0]) + abs(t[1] - at[1]) < 2 or h(*t) > h0 - GLIDE_MIN:
        return None   # (12-17: a tree or rock ahead reads as a drop - no floor there - but there's nothing to glide down to)
    return t


def glide_frames(a, b):
    """How long a glide from a to b lasts (frames): a short take-off, then GLIDE_SPEED tiles a frame."""
    return GLIDE_LIFT + int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / GLIDE_SPEED))


def steer(state, a, way):
    """Mid-glide (a: the flight, paldea_rides._air), the arrows held turning it: way (vx, vy) on the map, or None. Turns the
    glide toward it, GLIDE_TURN degrees a frame, and plans the rest from where you are."""
    if not way or not any(way):
        return False
    from src.world import paldea_rides
    fx, fy = paldea_rides.feet(state, a)
    hv = a.get("dir") or (a["to"][0] - a["from"][0], a["to"][1] - a["from"][1])
    cur = math.atan2(hv[1], hv[0])
    want = math.atan2(way[1], way[0])
    diff = (want - cur + math.pi) % (2 * math.pi) - math.pi
    if abs(diff) < math.radians(2):
        return False
    if abs(diff) > math.radians(150):   # (straight back: Braviary won't turn round in the air)
        return False
    cur += max(-math.radians(GLIDE_TURN), min(math.radians(GLIDE_TURN), diff))
    vx, vy = math.cos(cur), math.sin(cur)
    hh = paldea_rides.height(state, a) - a["arc"] * math.sin(math.pi * paldea_rides.part(state, a))
    t = plan(state, (fx, fy), hh, vx, vy)
    if not t:
        return False
    n = max(2, int(math.ceil(math.hypot(t[0] - fx, t[1] - fy) / GLIDE_SPEED)))
    a.update({"from": (fx, fy), "to": tuple(t), "h0": hh, "h1": state._dl_height(*t), "n": n, "arc": 0.0, "dir": (vx, vy)})
    state.anim = n
    state.run.player = tuple(t)
    if abs(vx) > 0.38 or abs(vy) > 0.38:
        state.facing = (int(round(vx)) if abs(vx) >= abs(vy) else 0, int(round(vy)) if abs(vy) > abs(vx) else 0)
    return True

