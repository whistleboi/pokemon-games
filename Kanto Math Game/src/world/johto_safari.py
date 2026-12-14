"""The Johto Safari Zone's placed objects and day counts (HGSS; Johto gaps 12-14). The data: assets/data/johto_safari_blocks.json,
read from SoulSilver's own wild tables (kanto_handoff/johto_map_tools/j_safari_blocks.py).

Each area keeps the objects placed in it (30 at most) and a day count: every midnight each area in the Safari's layout now
gets a day older (the game's hidden counter; it never goes back, and an area out of the layout waits). With the days come the
upgrades: an area's object of a type counts x2 from 10 days for Plains (20 Forest, 30 Peak, 40 Waterside), then x3, x4 ...
up to x7 (Bulbapedia's table: upgrade_days). An area's points of a type = its objects of that type x that multiplier.
Each area has ten grass slots (morning 4:00-9:59 / day / night, 10% each), and for Surf and the rods ten slots too; an
object slot stands in for its slot once the area's points reach what it needs (Peak: Vigoroth for Forest 56 + Plains 28).
The objects: none before the National Pokedex (the game: Baoba's calls once the Dex is national and his two challenges are
done - ours has no Baoba, so the Dex alone); then six, and six more every 3 hours played, till all 24 (safari.h's order).
Placed at the gatehouse receptionist's OBJECT SETUP (src/states/systems/safari_objects.py), not dropped on the map itself.
State: story flags "jsafari_objects" {area: {object: n}}, "jsafari_days" {area: n}, "jsafari_stamp" (the last date counted),
"jsafari_obj_since" (play seconds when the objects first came)."""
import datetime
import json
import os
import random

AREA = "JOHTO_SAFARI_ZONE"
_DATA = {}
SET_SIZE = 6
SET_EVERY = 3 * 3600
KIND_OF = {"land": "grass", "grass": "grass", "surf": "surf", "old": "old_rod", "good": "good_rod", "super": "super_rod",
           "OLD_ROD": "old_rod", "GOOD_ROD": "good_rod", "SUPER_ROD": "super_rod"}
TYPE_NAMES = {"plains": "Plains", "forest": "Forest", "peak": "Peak", "water": "Waterside"}


def data():
    if not _DATA:
        _DATA.update(json.load(open(os.path.join("assets", "data", "johto_safari_blocks.json"), encoding="utf-8")))
    return _DATA


def _today():
    from src.world import game_clock
    return game_clock.now().date()


def layout(story):
    lays = data()["layouts"]
    try:
        return lays[int(story.story_flags.get("safari_layout", 0) or 0)]
    except (ValueError, IndexError):
        return lays[0]


def tick(story, today=None):
    """Midnight has passed (once or more) since the last count: every area in the layout now gets those days."""
    today = today or _today()
    f = story.story_flags
    stamp = f.get("jsafari_stamp")
    f["jsafari_stamp"] = today.isoformat()
    if not stamp:
        return 0
    gone = (today - datetime.date.fromisoformat(stamp)).days
    if gone > 0:
        days = f.setdefault("jsafari_days", {})
        for a in layout(story):
            days[a] = int(days.get(a, 0)) + gone
    return max(0, gone)


def days(story, area):
    return int((story.story_flags.get("jsafari_days") or {}).get(area, 0))


def multiplier(story, area, kind):
    d = days(story, area)
    return 1 + sum(1 for n in data()["upgrade_days"][kind] if d >= n)


def placed(story, area):
    return (story.story_flags.get("jsafari_objects") or {}).get(area) or {}


def total_placed(story, area):
    return sum(int(n) for n in placed(story, area).values())


def points(story, area):
    """{type: points} for an area: its objects of each type x the area's multiplier for that type."""
    types = {o["key"]: o["type"] for o in data()["objects"]}
    out = {t: 0 for t in TYPE_NAMES}
    for k, n in placed(story, area).items():
        t = types.get(k)
        if t:
            out[t] += int(n)
    return {t: c * multiplier(story, area, t) for t, c in out.items()}


def objects_open(story):
    """The objects you can place now (a list of keys)."""
    f = story.story_flags
    if not f.get("unlocked_national_dex"):
        return []
    played = float(getattr(story, "play_seconds", 0) or 0)
    since = f.setdefault("jsafari_obj_since", played)
    sets = min(4, 1 + int(max(0.0, played - float(since)) // SET_EVERY))
    return [o["key"] for o in data()["objects"][:sets * SET_SIZE]]


def place(story, area, key, n):
    """Put n more of an object in an area (n < 0 takes them away). Returns how many moved."""
    if key not in objects_open(story):
        return 0
    have = placed(story, area).get(key, 0)
    room = data()["max_objects"] - total_placed(story, area)
    n = max(-have, min(n, room))
    if n:
        objs = story.story_flags.setdefault("jsafari_objects", {}).setdefault(area, {})
        objs[key] = have + n
        if not objs[key]:
            del objs[key]
    return n


def met(need, pts):
    return all(pts.get(t, 0) >= c for t, c in need.items())


def _tod(hour):
    return 0 if 4 <= hour < 10 else (1 if 10 <= hour < 20 else 2)


def slots(story, area, kind="grass", hour=None):
    """The area's ten slots [(species, level)] for that way of meeting, now (object slots in where their points are met)."""
    if hour is None:
        from src.world import game_clock
        hour = game_clock.now().hour
    tab = data()["areas"][area][KIND_OF.get(kind, kind)]
    t = _tod(hour)
    out = [tuple(s) for s in tab["slots"][t]]
    pts = points(story, area)
    for i, o in enumerate(tab["objects"]):
        if i < len(out) and met(o["need"], pts):
            out[i] = tuple(o["mon"][t])
    return out


def zone(story):
    z = story.story_flags.get(f"zone_{AREA}")
    return z if z in data()["areas"] else None


def pool(game, kind="grass", area=None):
    """The Safari area you're in, as a percentage pool (10 a slot), or {} when not in one."""
    story = game.story_manager
    area = area or zone(story)
    if not area:
        return {}
    tick(story)
    out = {}
    for sp, _lv in slots(story, area, kind):
        if sp:
            out[str(sp)] = out.get(str(sp), 0) + 10
    return out


def level(game, pid, kind=None, rng=random):
    """A level from the area's slots this Pokemon fills now (the game's own), or None."""
    story = game.story_manager
    area = zone(story)
    if not area:
        return None
    if kind is None:
        from src.dungeon import core
        kind = "surf" if core.CURRENT_TILE in (core.SURF, getattr(core, "WATER", None)) else "grass"
    lv = [l for sp, l in slots(story, area, kind) if sp == int(pid)]
    return rng.choice(lv) if lv else None


def next_unlocks(story, area, kind="grass"):
    """[(species, need, met)] - the object slots of an area, and whether its points reach them now."""
    pts = points(story, area)
    from src.world import game_clock
    t = _tod(game_clock.now().hour)
    return [(o["mon"][t][0], o["need"], met(o["need"], pts)) for o in data()["areas"][area][KIND_OF.get(kind, kind)]["objects"]]


# ---------------------------------------------------------------- the receptionist
EVENT_HANDLES = ("gift_item", "flag")


def event(state, ev, lines, show):
    """The gatehouse receptionist: AREA SETUP (the layouts, as before) and, with the National Pokedex, OBJECT SETUP."""
    game = state.game
    story = game.story_manager
    tick(story)
    from src.states.overworld import common

    def area_setup():
        common._run_story_event(state, {k: v for k, v in ev.items() if k != "world"}, lambda c: True, show)
    if not objects_open(story):
        return area_setup()
    from src.states.systems.pick_list import PickListState

    def picked(v):
        if v == "area":
            area_setup()
        elif v == "objects":
            from src.states.systems.safari_objects import SafariObjectsState
            game.change_state(SafariObjectsState(game, state))
        else:
            show(["Come back any time."])
    game.change_state(PickListState(game, state, "SAFARI ZONE", [("AREA SETUP", "area"), ("OBJECT SETUP", "objects")], picked))
