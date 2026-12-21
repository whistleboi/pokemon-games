"""Wild Pokemon about you on the big open maps (12-20, Jordan: "for the large wild areas you should at least 2x the wild
pokemon. it feels a little empty").

A walked map puts 4 to 6 wild Pokemon on its floor, wherever it is: right for a route, next to nobody on Paldea's provinces
(up to 180,000 open tiles). On a map of BIG open tiles or more they are kept about you instead: one for every EACH open
tiles within ACTIVE of you, LEAST to MOST of them, each where it would stand anyway (grass first, the sea's in the sea, its
own part of the map's kinds); the ones left far behind go, unless they're after you. One comes in at a time, never near you,
and slowly while you stand still - a place you've cleared stays clear for a bit. Hisui's maps have the game's own spawners
(src/world/hisui_spawns.py), twice their number out. The numbers are ours. Called each frame from DungeonState.update."""
import time

BIG = 15000      # (open tiles: Paldea's, Kitakami's and the Terarium's maps, Galar's Wild Areas)
ACTIVE = 32      # (tiles either way of you: where they are kept)
FAR = 46         # (further: gone)
EACH = 180       # (open tiles near you for each)
LEAST, MOST = 4, 18
ARRIVE = 7       # (tiles off, as you arrive)
AWAY = 20        # (tiles off, while you're here)
EVERY = 0.4      # (seconds between looks, walking)
SLOW = 8.0       # (seconds before another comes while you stay about the same place)
TRIES = 40


def _open(floor):
    """How many tiles of the floor are walked (or swum) on, counted once."""
    n = floor.__dict__.get("_wn_open")
    if n is None:
        from src.dungeon.core import WALL, WATER
        n = floor.__dict__["_wn_open"] = sum(len(r) - r.count(WALL) - r.count(WATER) for r in floor.tiles)
    return n


def on(state):
    """Kept about you here: a big outdoor or cave map of wild Pokemon, not one with its own spawners."""
    run = getattr(state, "run", None)
    if run is None or getattr(state, "contest", None) or getattr(state, "safari", None):
        return False
    f = run.floor
    if f.w * f.h < BIG or f.__dict__.get("_wn_off"):
        return False
    r = run.recipe
    if not f.__dict__.get("_wn_on"):
        from src.world import hisui_spawns
        if not r.get("layout") or r.get("respawn", True) is False or not (r.get("wild") or [4, 6])[-1] or run._indoors(run.index) \
                or hisui_spawns.of(state.area_key) or _open(f) < BIG:
            f.__dict__["_wn_off"] = True
            return False
        f.__dict__["_wn_on"] = True
    return True


def want(state):
    """How many are kept about you now."""
    from src.dungeon.core import WALL, WATER
    run = state.run
    f, (px, py) = run.floor, run.player
    x0, x1 = max(0, px - ACTIVE), px + ACTIVE + 1
    n = 0
    for row in f.tiles[max(0, py - ACTIVE):py + ACTIVE + 1]:
        part = row[x0:x1]
        n += len(part) - part.count(WALL) - part.count(WATER)
    n = max(LEAST, min(MOST, int(round(n / float(EACH)))))
    radio = getattr(run, "radio", None)
    n = n + 2 if radio == "more" else max(1, n // 2) if radio == "fewer" else n
    lo = (run.recipe.get("wild") or [4, 6])[-1]
    if lo < 6:   # (a Cleanse Tag on your lead: a third fewer)
        n = max(1, n * lo // 6)
    return max(1, int(round(n * min(getattr(run, "pp_encounter", 1.0) or 1.0, 1.5))))


def spot(run, away):
    """An open tile about you, away tiles off or more: grass first, three times in four."""
    from src.dungeon.core import GRASS
    f, rng, (px, py) = run.floor, run.rng, run.player
    grass = rng.random() < 0.75
    best = None
    for _ in range(TRIES):
        x, y = px + rng.randint(-ACTIVE, ACTIVE), py + rng.randint(-ACTIVE, ACTIVE)
        if not f.inside(x, y) or not f.walkable(x, y) or abs(x - px) + abs(y - py) < away or (x, y) in f.exits \
                or (x, y) in f.items or (x, y) in f.tm_spots or f.decor.get((x, y)) or f.mover_at(x, y) is not None \
                or any(abs(x - a) + abs(y - b) < away for a, b in run.others):
            continue
        if not grass or f.tile(x, y) == GRASS:
            return x, y
        best = best or (x, y)
    return best


def tick(state, now=None):
    if not on(state) or getattr(state, "mode", "MAP") != "MAP":
        return
    run = state.run
    f = run.floor
    st = f.__dict__.get("_wn")
    now = time.time() if now is None else now
    if st is None:   # (just arrived: the map's own few off, and everyone out at once - over a seamless edge one by one)
        seam = "wild_owed" in f.__dict__
        f.__dict__["wild_owed"] = 0
        st = f.__dict__["_wn"] = {"at": tuple(run.player), "next": now + EVERY, "slow": 0.0, "n": 0, "fill": want(state)}
        run.recipe = dict(run.recipe, respawn=False)
        f.movers[:] = [m for m in f.movers if m.kind != "wild" or abs(m.x - run.player[0]) + abs(m.y - run.player[1]) <= FAR]
        if not seam:
            near = _near(run)
            for _ in range(st["fill"] - near):
                t = spot(run, ARRIVE)
                if t:
                    run._spawn_wild(f, at=t)
            st["fill"] = 0
        return
    if now < st["next"]:
        return
    st["next"] = now + EVERY
    px, py = run.player
    gone = [m for m in f.movers if m.kind == "wild" and max(abs(m.x - px), abs(m.y - py)) > FAR and not getattr(m, "alert", False)]
    if gone:
        f.movers[:] = [m for m in f.movers if m not in gone]
    if _near(run) >= want(state):
        st["fill"] = 0
        return
    moved = abs(px - st["at"][0]) + abs(py - st["at"][1]) >= 2
    if st["fill"] <= 0 and not moved and now < st["slow"]:
        return
    t = spot(run, AWAY)
    if t and run._spawn_wild(f, at=t) is not None:
        st["fill"] -= 1
        if moved:
            st["at"] = (px, py)
        st["slow"] = now + SLOW


def _near(run):
    px, py = run.player
    return sum(1 for m in run.floor.movers if m.kind == "wild" and max(abs(m.x - px), abs(m.y - py)) <= ACTIVE + 2)
