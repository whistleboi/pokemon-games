"""The seamless Paldea trial (12-18, Jordan: "Do the seamless map"): Paldea's open world walked as one, with no loading
screen between its areas. A trial behind Options > Gameplay > "Paldea world" (settings "paldea_seamless"); off, every map
loads as before.

How it goes, on a Paldea route (DungeonState) out of doors:
  - the next areas' scenes - each map's own 3D scene is the ready-made piece of the world - come onto the card while you
    walk toward the way into them: their files read and worked out on a worker thread, put on the card a little each
    frame (live3d.Scene(stream=True)), within NEAR tiles of the way in;
  - once whole, each is drawn beside the one you're on, where that one draws nothing (live3d.Scene.draw_beside), at its
    place in the world (assets/3d/paldea/_world.json, from dev/tools/paldea_seamless_bake.py) - so the land past the edge
    is the next area itself, the far land (src/dungeon/far_land.py) behind it to the horizon;
  - walking over the edge into one whose scene is whole changes area with no wipe and no in-between screen
    (AreaTransitionState asks crossing()); the map's own one-way drops, swimming, rides, the Journal's marker, wild
    Pokemon and the light of the hour are the next map's own, as before. Towns, caves and rooms keep their doors.
"""
import json
import os

NEAR = 140      # (tiles from a way into the next area: its scene starts coming onto the card)
DRAW = 200      # (tiles: drawn beside this one while you're this near the way in)
MOST = 3        # (the next areas worked on at once, nearest first)
BUDGET = 0.004  # (seconds a frame for the card work)
PREF = "paldea_seamless"

_WORLD = {}
_STREAM = {}    # (scene name -> live3d.Scene still coming onto the card)
_WAYS = {}      # (area key -> {next area: [edge tiles]})
STATS = {"started": 0, "ready": 0, "crossed": 0}


def on(game):
    story = getattr(game, "story_manager", None)
    if story is None:
        return False
    from src.core import settings
    try:
        if not settings.get(story, PREF):
            return False
        return str(story.get_current_region()).upper() == "PALDEA"
    except Exception:
        return False


def _world(game):
    if not _WORLD:
        p = os.path.join(game.assets.assets_dir, "3d", "paldea", "_world.json")
        _WORLD.update(json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {})
    return _WORLD


def _tm(game, key):
    from src.states.overworld.walk_town import story_map
    m = story_map(game, key)
    return m if isinstance(m, dict) else None


def scene_name(game, key):
    """The open-world scene of an area (its map's picture "sv_ground/<name>.png"), or None."""
    m = _tm(game, key)
    pic = str((((m or {}).get("roofs") or {}).get("_picture") or {}).get("f") or "")
    if not pic.startswith("sv_ground/"):
        return None
    name = os.path.splitext(os.path.basename(pic))[0]
    return name if name in _world(game) else None


def open_world(game, key):
    """An area walked as part of the open world: a Paldea route out of doors (not a town, a cave or a room)."""
    a = game.loader.area_data.get("STORY_PROGRESSION", {}).get(key) or {}
    if a.get("area_type") in ("town", "city", "dungeon"):
        return False
    return scene_name(game, key) is not None


def ways(game, key):
    """{next open-world area in the same world: [its edge tiles here]}."""
    if key not in _WAYS:
        out = {}
        m, me = _tm(game, key), scene_name(game, key)
        if m and me:
            ex, art = m.get("exits") or {}, m.get("art") or []
            for k in (m.get("edge_to") or {}):
                x, y = (int(v) for v in k.split(","))
                t = ex.get(art[y][x]) if 0 <= y < len(art) and 0 <= x < len(art[y]) else None
                if isinstance(t, str) and t != key and open_world(game, t) and \
                        _world(game)[scene_name(game, t)]["world"] == _world(game)[me]["world"]:
                    out.setdefault(t, []).append((x, y))
        _WAYS[key] = out
    return _WAYS[key]


def offset(game, here, there):
    """Where there's scene's (0, 0) stands in here's tiles."""
    W = _world(game)
    a, b = W[scene_name(game, here)]["at"], W[scene_name(game, there)]["at"]
    return float(b[0] - a[0]), float(b[1] - a[1])


def _path(game, name):
    from src.dungeon import live3d
    return os.path.join(live3d.scene_dir(game.assets.assets_dir, "sv"), name + ".npz")


def _key(name):
    return ("sv", name, (0, 0))


def ready(game, key):
    """The area's scene is whole on the card (so crossing into it needs no load)."""
    from src.dungeon import live3d
    name = scene_name(game, key)
    return name is not None and live3d._SCENES.get(_key(name)) is not None


def tick(state):
    """Each frame on a route: the next areas' scenes streamed in, and drawn beside this one's."""
    game = state.game
    if not on(game):   # (the switch off: nothing at all, bar letting go of what was drawn beside)
        if _STREAM or _SWITCH:
            _STREAM.clear()
            _share(False)
        while _DRAWN:
            _DRAWN.pop().neighbours = []
        return
    got = state._dl_live() if hasattr(state, "_dl_live") else None
    sc = got[0] if got else None
    if sc is None:
        return
    if not on(game) or not open_world(game, state.area_key) or getattr(sc, "indoor", False):
        sc.neighbours = []
        return
    from src.dungeon import live3d
    px, py = (int(v) for v in state.run.player[:2])
    near = sorted((min(abs(px - x) + abs(py - y) for x, y in tiles), t) for t, tiles in ways(game, state.area_key).items())
    near = [(d, t) for d, t in near if d < NEAR][:MOST]
    beside, budget = [], BUDGET
    for d, t in near:
        name = scene_name(game, t)
        k = _key(name)
        nb = live3d._SCENES.get(k)
        if nb is None:
            nb = _STREAM.get(name)
            if nb is None:
                nb = _STREAM[name] = live3d.Scene(_path(game, name), (0, 0), stream=True)
                STATS["started"] += 1
            if t not in _PRE:
                _warm(game, t)
            if budget > 0:
                import time
                t0 = time.perf_counter()
                if nb.step(budget):
                    live3d._SCENES[k] = _STREAM.pop(name)
                    STATS["ready"] += 1
                budget -= time.perf_counter() - t0
            if not nb.ready:
                continue
        live3d._keep(game, k)
        if d < DRAW:
            beside.append((nb, *offset(game, state.area_key, t)))
    sc.neighbours = beside
    if beside:
        _DRAWN.add(sc)
    _share(bool(_STREAM) or any(v is None for v in _PRE.values()))


_SWITCH = []
_DRAWN = set()   # (scenes drawn with others beside them: let go when the switch goes off)


def _share(busy):
    """While areas load on the worker threads, Python hands the main thread its turn more often (a frame waited up to
    0.1 s on the worker otherwise); back to the usual once all is in."""
    import sys
    if busy and not _SWITCH:
        _SWITCH.append(sys.getswitchinterval())
        sys.setswitchinterval(0.001)
    elif not busy and _SWITCH:
        sys.setswitchinterval(_SWITCH.pop())


_PRE = {}       # (area key -> (story flags seen, [recipes]): the next area's walk recipe worked out ahead, one copy a use)
COPIES = 3      # (entering a route asks for its recipe this many times)


def _flags(game):
    s = game.story_manager
    return len(s.story_flags), str(s.current_area_key)   # (the area it was worked out from: used only on the way out of it)


def _warm(game, key):
    """On a worker thread: the next area's recipe (0.3 s each time, three times as you come in) - ready copies."""
    import copy
    import threading
    if key in _PRE:
        return
    _PRE[key] = None

    def run():
        try:
            from src.states.overworld.dungeon import recipe_for
            seen = _flags(game)
            r = recipe_for(game, key)
            _PRE[key] = (seen, [r] + [copy.deepcopy(r) for _ in range(COPIES - 1)])
        except Exception:
            _PRE.pop(key, None)
    threading.Thread(target=run, daemon=True).start()


def take_recipe(game, key):
    """dungeon.recipe_for: a copy worked out ahead for this area, if the story hasn't moved on since; else None."""
    got = _PRE.get(key)
    if not got:
        return None
    seen, rs = got
    s = game.story_manager
    if seen[1] not in (str(s.current_area_key), str(getattr(s, "last_area_key", None))) or not rs:   # (worked out on the way here)
        _PRE.pop(key, None)
        return None
    r = rs.pop()
    if not rs:
        _PRE.pop(key, None)
    return r


def crossing(game, here, there):
    """AreaTransitionState: walking from here into there is one step in the open world - no wipe, no screen between."""
    if not (on(game) and here and there and open_world(game, here) and open_world(game, there) and there in ways(game, here)):
        return False
    if not ready(game, there):
        return False
    STATS["crossed"] += 1
    return True
