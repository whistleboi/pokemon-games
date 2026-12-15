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


# ---- Braviary's glide (canon gaps G6, 12-14)
GLIDE_FLAG = "hi_ride_braviary"
GLIDING = "hi_gliding"      # (set while you're in the air)
GLIDE_RATIO = 3.0           # (tiles on for each tile of height lost: ours - PLA gives no figure)
GLIDE_MIN = 2.0             # (the drop, in tiles of height, that's worth a glide: a ledge you'd step off isn't)
GLIDE_MAX = 40              # (tiles at most)


def can_glide(story):
    return _here(story) and bool((story.story_flags or {}).get(GLIDE_FLAG))


def glide(state, at, dx, dy):
    """The tile Braviary sets you down on walking off the edge at `at` that way, or None (no Braviary, not a drop, a
    flat map, nowhere to land: a wall in the way, off the map, someone there)."""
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
    if f.walkable(*to) and not state._level_edge(at, to) and not state._height_edge(at, to):
        return None   # (an ordinary step)
    if h0 - h(*to) < GLIDE_MIN:
        return None   # (not a drop: a wall, a rise, a ledge you'd only hop)
    for k in range(1, GLIDE_MAX + 1):
        t = (at[0] + dx * k, at[1] + dy * k)
        if not (0 <= t[0] < f.w and 0 <= t[1] < f.h):
            return None
        line = h0 - k / GLIDE_RATIO
        ground = h(*t)
        if ground >= line - 0.5:   # (the glide meets the ground here)
            if k >= 2 and f.walkable(*t) and f.mover_at(*t) is None and t not in f.exits and ground < h0 - 0.5:
                return t
            return None
    return None


def glide_frames(a, b):
    """How long a glide from a to b lasts (frames): longer the further it goes."""
    return min(110, 14 + 3 * (abs(b[0] - a[0]) + abs(b[1] - a[1])))

