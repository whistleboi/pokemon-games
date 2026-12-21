"""Hisui's wild Pokemon where Legends: Arceus puts them (canon gaps G10a, 12-15).

Each walked map's spawners come from the game's own file (dev/builders/hisui_wild.py -> assets/data/hisui_spawners.json):
a spot, a radius, a group size, land / water / sky, and the tables it draws on. On a map that has them, the map's usual
random scatter is off and each spawner near you keeps its own group about - picked by the slots' weights, times their
time-of-day and weather multipliers (PLA's: a night-only Pokemon is never out by day, rain brings out its own), at the
slot's own levels. An alpha slot (the file's: 3 perfect IVs) comes out an alpha - the file's fixed alphas always,
drawn big - one alpha to a group, the rest ordinary. A beaten or caught one is back after RESPAWN seconds; groups far from you are put away until you come back.
Called each frame from hisui_field.tick.
"""
import json
import os
import random
import time

ACTIVE = 30      # (tiles: spawners this close keep their groups out)
FAR = 42         # (further than this: its Pokemon go back in, unless one is after you)
NEAR_YOU = 6     # (a new one never pops out right beside you - only on arriving)
TIMES_OUT = 2    # (the file's numbers, doubled: "at least 2x the wild pokemon", Jordan 12-20; a spot only an alpha has stays its own)
RESPAWN = 90.0   # (seconds before a beaten / caught one's place is filled again)
EVERY = 0.5      # (seconds between looks)
TIMES = {"morning": 0, "day": 1, "evening": 2, "night": 3, "late_night": 3}
WEATHERS = {None: 0, "": 0, "CLOUDY": 1, "SAND": 1, "RAIN": 2, "SNOW": 3, "SUN": 4, "FOG": 5, "RAINSTORM": 6, "SNOWSTORM": 7}
_DATA = None


def data():
    global _DATA
    if _DATA is None:
        try:
            with open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "hisui_spawners.json"),
                      encoding="utf-8") as f:
                _DATA = json.load(f)
        except (OSError, ValueError):
            _DATA = {}
    return _DATA


def of(area_key):
    return data().get(str(area_key or "")) or []


def time_index(t=None):
    from src.world import game_clock
    return TIMES.get(game_clock.part(t), 1)


def weather_index(game, area_key):
    try:
        from src.world import seasons
        return WEATHERS.get(str(seasons.area_weather(game, area_key) or "").upper(), 0)
    except Exception:
        return 0


def weight(slot, tod, wx):
    w = float(slot[1])
    if slot[5]:
        w *= float(slot[5][tod])
    if slot[6]:
        w *= float(slot[6][wx])
    return w


def pick(spawner, tod, wx, rng):
    """A slot for now (None: nothing of this spawner's is out at this time / in this weather)."""
    ws = [(s, weight(s, tod, wx)) for s in spawner["slots"]]
    ws = [(s, w) for s, w in ws if w > 0]
    if not ws:
        return None
    r = rng.random() * sum(w for _s, w in ws)
    for s, w in ws:
        r -= w
        if r <= 0:
            return s
    return ws[-1][0]


def make(game, slot, rng):
    from src.world import hisui_outbreaks
    p = hisui_outbreaks.make_mon(game, int(slot[0]), rng.randint(int(slot[2]), int(slot[3])), rng, alpha=bool(slot[4]))
    try:
        from src.pokemon import variants
        p = variants.for_new(game, p, game.story_manager.current_area_key) or p
    except Exception:
        pass
    return p


def _tile_ok(floor, x, y, kind):
    from src.dungeon import core
    if not (0 <= x < floor.w and 0 <= y < floor.h):
        return False
    t = floor.tile(x, y)
    if kind == "water":
        return t in (core.SURF, core.WATER)
    return t in (core.FLOOR, core.GRASS)


def _spot(ds, sp, rng, away=0):
    f = ds.run.floor
    cx, cy = sp["at"]
    r = int(sp.get("r") or 4)
    px, py = ds.run.player
    tiles = [(cx + dx, cy + dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1) if dx * dx + dy * dy <= r * r]
    rng.shuffle(tiles)
    for x, y in tiles:
        if (_tile_ok(f, x, y, sp.get("kind")) and (x, y) != (px, py) and not f.mover_at(x, y)
                and (x, y) not in f.exits and (x, y) not in f.items and abs(x - px) + abs(y - py) >= away):
            return x, y
    return None


def _state(ds):
    f = ds.run.floor
    st = getattr(f, "_hi_spawns", None)
    if st is None:
        st = f._hi_spawns = {"want": {}, "next": {}, "init": False}
    return st


def _live(f, i):
    return [m for m in f.movers if m.kind == "wild" and getattr(m, "_hi_spawn", None) == i and not getattr(m, "gone", False)]


def _put(ds, i, sp, rng, tod, wx, away):
    from src.dungeon.core import Mover
    at = _spot(ds, sp, rng, away)
    slot = pick(sp, tod, wx, rng) if at else None
    if slot is None:
        return None
    if slot[4] and any(getattr(m.payload, "alpha", False) for m in _live(ds.run.floor, i)):
        slot = list(slot[:4]) + [0] + list(slot[5:])   # (one alpha leads a group; the rest are ordinary - PLA's)
    p = make(ds.game, slot, rng)
    p._hi_spawn = i
    m = Mover("wild", at[0], at[1], p)
    m._hi_spawn = i
    if sp.get("kind") == "sky":
        m._hi_sky = True
    from src.world import hisui_temper
    hisui_temper.dress(m)   # (the game's own temperament: skittish, aggressive, calm - G10b)
    from src.world import hisui_field_acts
    hisui_field_acts.maybe_sleep(m, rng)   # (at night, some asleep where they are: G11b)
    ds.run.floor.movers.append(m)
    return m


def tick(ds, now=None, rng=None):
    """One look: the random scatter off, each near spawner's group kept, far ones put away."""
    if getattr(getattr(ds, "run", None), "index", 0) not in (0, None):
        return
    spawners = of(ds.area_key)
    if not spawners:
        return
    now = time.time() if now is None else now
    if now - float(getattr(ds, "_hi_sp_last", 0) or 0) < EVERY:
        return
    ds._hi_sp_last = now
    rng = rng or random.Random()
    run, f = ds.run, ds.run.floor
    st = _state(ds)
    first = not st["init"]
    if first:
        st["init"] = True
        run.recipe = dict(run.recipe or {}, respawn=False)   # (the map's own scatter: off - the spawners instead)
        f.movers[:] = [m for m in f.movers if not (m.kind == "wild" and getattr(m, "_hi_spawn", None) is None
                                                   and not getattr(m.payload, "_hisui_mo", None)
                                                   and not getattr(m.payload, "_hisui_distortion", None))]
    tod, wx = time_index(), weather_index(ds.game, ds.area_key)
    px, py = run.player
    one = not first   # (walking about: one new Pokemon a look over them all, the rest on the next looks - a group made at
    #                    once held a frame 20 ms and more, 12-20; arriving, each group whole)
    for i, sp in enumerate(spawners):
        d = max(abs(sp["at"][0] - px), abs(sp["at"][1] - py))
        live = _live(f, i)
        if d > FAR:
            for m in live:
                if not getattr(m, "alert", False):
                    f.movers.remove(m)
            st["want"].pop(i, None)
            continue
        if d > ACTIVE:
            continue
        want = st["want"].get(i)
        if one is None:   # (this look's is out)
            continue
        if want is None:   # (come into reach: its whole group, never right beside you)
            want = st["want"][i] = rng.randint(int(sp["n"][0]), int(sp["n"][1])) * (1 if all(s[4] for s in sp["slots"]) else TIMES_OUT)
            n = want - len(live)
            if one or "wild_owed" in f.__dict__:   # (a floor come into over a seamless edge too: 12-18, Jordan "cut pauses")
                n = min(n, 1)
            if one and n > 0:
                one = None
            for _ in range(n):
                if _put(ds, i, sp, rng, tod, wx, 3 if first else NEAR_YOU) is None:
                    break
            continue
        if len(live) < want and now >= st["next"].get(i, 0.0):
            _put(ds, i, sp, rng, tod, wx, NEAR_YOU)
            if one:
                one = None

def gone(ds, mover):
    """A wild battle over (beaten, caught, run from): its spawner waits RESPAWN before filling the place."""
    i = getattr(mover, "_hi_spawn", None)
    if i is not None and getattr(getattr(ds, "run", None), "floor", None) is not None:
        _state(ds)["next"][i] = time.time() + RESPAWN
