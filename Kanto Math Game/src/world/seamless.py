"""The seamless world trial (12-18, Jordan: "Do the seamless map"; then "Start hisui galar. It is the vision so push forward
with it"): Paldea's, Hisui's and Galar's open worlds walked as one, with no loading screen between their areas. A trial
behind Options > Gameplay > "Seamless world" (settings "seamless_world"); off, every map loads as before.
  - Paldea: its routes out of doors (towns, caves and rooms keep their doors); Kitakami and the Terarium each a world.
  - Hisui: each area's pieces (the Obsidian Fieldlands' and the rest) walk as one; between areas, Jubilife and the base
    camps as in the game. Its caves keep their mouths.
  - Galar: the Wild Area, the routes and the towns' edges (their buildings' doors stay); the Isle of Armor and the Crown
    Tundra each a world. The mines and tunnels keep their mouths.
  - Alola (12-18, Jordan: "work on alola as a 3d-to-open pilot"): an island's towns and routes out of doors walk as one
    (Ultra Moon lays them on one grid an island), with Alola's own game camera kept (third_cam.game_cam; Jordan 12-18:
    "keep their camera settings we made yesterday, but have the maps be seamless"). Rooms, caves and the places on their
    own grid keep their doors.
  - Johto (12-18, Jordan: "Yes all"): SoulSilver's towns and routes out of doors on its world matrix, the game's own camera
    kept; gatehouses, caves and rooms keep their doors (dev/tools/ds_seamless_bake.py).
  - Sinnoh (12-18, the same): Platinum's towns and routes on its world matrix; a map that is a crop of its zone stands where
    its crop does ("crop" in _world.json); gatehouses, caves, the Battle Zone ferry and rooms keep their doors.
  - Unova (12-18, the same): Black 2's towns and routes on its world matrix, over the maps' own edges; gatehouses, caves
    and rooms keep their doors.
  - Kalos (12-18, the same): Pokemon X's towns and routes out of doors where kalos_geo places them; Lumiose's sections
    whose edges don't meet on the grid, the Wild Zones, Hyperspace, caves and rooms keep their doors.
  - The Decolore Islands (12-20, Jordan: "build with the stitching rule in mind"): each island is one piece of land its areas
    are cut from, so they meet exactly (kanto_handoff/decolore_map_tools/shape.py); only doors change the screen.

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

NEAR = 240      # (tiles from a way into the next area: its scene starts coming onto the card - 12-18 140, too late for
#                  Jordan running or riding: 20-30 tiles a second, and a Galar or Paldea scene took 5-13 s to come in)
NEAR_RUSH = 60  # (tiles: closer than this to a way whose area isn't in yet, the card work gets up to RUSH_BUDGET a frame)
RUSH_BUDGET = 0.010
SETTLE = 0.25        # (s after a seamless step before the next areas' work starts)
HOLD_BUDGET = 0.030   # (a step over an edge held for the next area - hurry(): this much a frame on the card, the picture
#                        standing still meanwhile)
DRAW = 200      # (tiles: drawn beside this one while you're this near the way in)
MOST = 3        # (the next areas worked on at once, nearest first)
BUDGET = 0.004  # (seconds a frame for the card work)
PREF = "seamless_world"
OLD_PREF = "paldea_seamless"   # (12-18's first trial, Paldea only)
# region -> (scene kind, assets/3d folder, its picture's prefix)
REGIONS = {"PALDEA": ("sv", "paldea", "sv_ground/"), "HISUI": ("la", "hisui", "la_ground/"), "GALAR": ("sw", "galar", "sw_ground/"),
           "ALOLA": ("sm", "alola", "sm_ground/"), "JOHTO": ("ss", "johto", "ss_ground/"),
           "SINNOH": ("pt", "sinnoh", "pt_ground/"), "UNOVA": ("b2", "unova", "b2_ground/"),
           "KALOS": ("xy", "kalos", "xy_ground/"),
           "DECOLORE": ("dc", "decolore", "dc_ground/")}   # (12-20: Unova's islands past the title, on their own world grid - _region)
SHUT = {"HISUI": ("CAVE", "CAVERN", "_INSIDE"), "GALAR": ("MINE", "TUNNEL"),
        "KALOS": ("WILD_ZONE", "HYPERSPACE")}   # (Kalos: Legends Z-A's places on the same scenes keep their own doors and rules)   # (names of places that keep their mouths)

PALDEA_DOORS = ("PALDEA_ACADEMY", "PALDEA_LEAGUE_ROOF", "KITAKAMI_HALL", "DREADED_DEN", "UNDERDEPTHS_CHAMBER")   # (Paldea's
#  "towns" that are a building or a cave in the game: their doors stay)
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
        if not (settings.get(story, PREF) or getattr(story, "prefs", {}).get(OLD_PREF)):
            return False
        return _region(game) in REGIONS
    except Exception:
        return False


def _region(game):
    r = str(game.story_manager.get_current_region()).upper()
    if r == "UNOVA" and str((game.story_manager.get_current_area_data() or {}).get("subregion")) == "DECOLORE":   # (its islands: their own scenes)
        return "DECOLORE"
    return r


def _world(game):
    r = _region(game)
    if r not in _WORLD:
        p = os.path.join(game.assets.assets_dir, "3d", REGIONS.get(r, ("", "paldea"))[1], "_world.json")
        _WORLD[r] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    return _WORLD[r]


def _tm(game, key):
    from src.states.overworld.walk_town import story_map
    m = story_map(game, key)
    return m if isinstance(m, dict) else None


def scene_name(game, key):
    """The open-world scene of an area (its map's picture "sv_ground/<name>.png"), or None."""
    m = _tm(game, key)
    pic = str((((m or {}).get("roofs") or {}).get("_picture") or {}).get("f") or "")
    if not pic.startswith(REGIONS.get(_region(game), ("", "", "?"))[2]):
        return None
    name = os.path.splitext(os.path.basename(pic))[0]
    return name if name in _world(game) else None


def open_world(game, key):
    """An area walked as part of the open world (the module's head says which, region by region)."""
    a = game.loader.area_data.get("STORY_PROGRESSION", {}).get(key) or {}
    r = _region(game)
    if r == "PALDEA" and (a.get("area_type") == "dungeon" or key in PALDEA_DOORS):   # (12-18, Jordan met screens at Paldea's
        return False                                                               #  towns: in Scarlet they're open ground too)
    if r == "HISUI" and a.get("area_type") in ("town", "city"):
        return False
    if any(w in str(key) for w in SHUT.get(r, ())):
        return False
    return scene_name(game, key) is not None


def ways(game, key):
    """{next open-world area in the same world: [its edge tiles here]}."""
    ck = (key, bool(on(game)))
    if ck not in _WAYS:
        out = {}
        m, me = _tm(game, key), scene_name(game, key)
        if m and me:
            ex, art = m.get("exits") or {}, m.get("art") or []
            E = edges(game, key, m)
            for k in E:
                x, y = (int(v) for v in k.split(","))
                t = ex.get(art[y][x]) if 0 <= y < len(art) and 0 <= x < len(art[y]) else None
                if isinstance(t, str) and t != key and open_world(game, t) and \
                        _world(game)[scene_name(game, t)]["world"] == _world(game)[me]["world"] and _agrees(game, key, (x, y), t, E[k]):
                    out.setdefault(t, []).append((x, y))
        _WAYS[ck] = out
    return _WAYS[ck]


def _agrees(game, key, at, there, to):
    """A map's own edge pair stands where the world grid has it (the game-camera regions: GRID_CHECK): out of here by at,
    in at to there, within NEAR_EXIT tiles - else it isn't a seam (Kalos's Lumiose sections pair up far apart)."""
    if _region(game) not in GRID_CHECK or not isinstance(to, (list, tuple)) or len(to) < 2:
        return True
    dx, dz = offset(game, key, there)
    return abs(at[0] - (to[0] + dx)) + abs(at[1] - (to[1] + dz)) <= NEAR_EXIT + 1


_EDGES = {}
GRID_CHECK = {"ALOLA", "JOHTO", "SINNOH", "UNOVA", "KALOS", "DECOLORE"}   # (12-18: regions whose edge pairs must agree with the world grid)
GRID_PAIRS = {"ALOLA", "JOHTO", "SINNOH", "UNOVA", "KALOS", "DECOLORE"}   # (regions whose unpaired exits are paired on the grid; the others keep their maps' own pairs)
NEAR_EXIT = 4   # (tiles: an exit with no partner given is paired with the next map's nearest exit back, this near on the grid)


def edges(game, key, m):
    """The map's edge_to (out by this edge tile: in at its partner on the next map), and, while the trial is on, a partner for
    each exit into the next open-world map of the same world that has none (Alola 12-18: Hau'oli City's road north to Route 2
    is an exit tile each side): the next map's exit back nearest to it on the world's grid."""
    own = (m or {}).get("edge_to") or {}
    t0 = _tm(game, key) if m else None
    if not (t0 and _region(game) in GRID_PAIRS and on(game) and (m is t0 or m.get("art") == t0.get("art")) and scene_name(game, key)):   # (not a room's)
        return own
    if key not in _EDGES:
        m = t0
        out = dict(own)
        W, me = _world(game), scene_name(game, key)
        ex, art = m.get("exits") or {}, m.get("art") or []
        backs = {}
        for y, row in enumerate(art):
            for x, c in enumerate(row):
                t = ex.get(c)
                if not isinstance(t, str) or t == key or "%d,%d" % (x, y) in out:
                    continue
                if t not in backs:
                    o, there = _tm(game, t), scene_name(game, t)
                    if not (o and there and W[there]["world"] == W[me]["world"] and open_world(game, t)):
                        backs[t] = None
                        continue
                    oex = o.get("exits") or {}
                    bx, bz = W[there]["at"][0] - W[me]["at"][0], W[there]["at"][1] - W[me]["at"][1]
                    backs[t] = [(xx, yy, xx + bx, yy + bz) for yy, r in enumerate(o.get("art") or []) for xx, cc in enumerate(r) if oex.get(cc) == key]
                got = backs[t] and min(backs[t], key=lambda b: abs(b[2] - x) + abs(b[3] - y))
                if got and abs(got[2] - x) + abs(got[3] - y) <= NEAR_EXIT:
                    out["%d,%d" % (x, y)] = [got[0], got[1]]
        _EDGES[key] = out
    return _EDGES[key]


def offset(game, here, there):
    """Where there's scene's (0, 0) stands in here's tiles."""
    W = _world(game)
    a, b = W[scene_name(game, here)]["at"], W[scene_name(game, there)]["at"]
    return float(b[0] - a[0]), float(b[1] - a[1])


def _kind(game):
    return REGIONS.get(_region(game), ("sv",))[0]


def _path(game, name):
    from src.dungeon import live3d
    if _kind(game) == "b2" and name.isdigit():   # (Unova: today's season's own file, as live3d.scene loads it)
        own = live3d.season_file(game, int(name))
        if own:
            return own
    return os.path.join(live3d.scene_dir(game.assets.assets_dir, _kind(game)), name + ".npz")


def _key(name, kind="sv", game=None):
    """The scene's key on the card: a map that is a crop of its zone (Sinnoh's, _world.json "crop") is the scene moved by it,
    as live3d.scene_of keeps it."""
    if kind == "b2" and str(name).isdigit() and game is not None:   # (Unova: live3d.scene's own key - the zone, and its season's file)
        from src.dungeon import live3d
        own = live3d.season_file(game, int(name))
        return (int(name), own) if own else int(name)
    c = ((_world(game).get(name) or {}).get("crop") if game is not None else None) or (0, 0)
    return (kind, name, (int(c[0]), int(c[1])))


def ready(game, key):
    """The area's scene is whole on the card (so crossing into it needs no load)."""
    from src.dungeon import live3d
    name = scene_name(game, key)
    k = _key(name, _kind(game), game)
    if name is None or live3d._SCENES.get(k) is None:
        return False
    if any(("prop:" + n) not in live3d._SCENES for n in _PROP_NAMES.get(key, ())):   # (its single models in too: 12-18)
        return False
    return not _route(game, key) or _GROUND.get((key, k)) is True or bool(live3d._SCENES[k].__dict__.get("_pre", {}).get("pre_wh") is not None)


def _here(state):
    """(scene, (x, y) you stand on, area key) of a route's or a town's live view, or None."""
    try:
        if hasattr(state, "_dl_live") and getattr(state, "run", None) is not None:
            got = state._dl_live()
            return (got[0] if got else None), tuple(int(v) for v in state.run.player[:2]), state.area_key
        if hasattr(state, "_live") and hasattr(state, "player"):   # (a walked town: Galar's town edges)
            got = state._live()
            return (got[0] if got else None), tuple(int(v) for v in state.player[:2]), state.area_key
    except Exception:
        return None
    return None


from time import perf_counter as _clock
EDGE = [(9999, 0.0)]   # (tiles to the nearest seamless edge, and when it was measured: guide_look keeps quiet near one)


def edge_near(tiles):
    """Within tiles of a seamless edge (measured this last moment)."""
    d, at = EDGE[0]
    return d <= tiles and _clock() - at < 0.5


_MODS = []
WALK_MODULES = ("src.coop.raid", "src.coop.roster", "src.coop.travel", "src.coop.world", "src.core.speech",
                "src.dungeon.camera3d", "src.dungeon.far_land", "src.dungeon.snow", "src.pokemon.pokerus",
                "src.pokemon.rowdy", "src.pokemon.variants", "src.pokemon.wild_items",
                "src.states.overworld.stream_overlay", "src.states.version_pick", "src.world.accessories",
                "src.world.alola_side", "src.world.alola_story", "src.world.ash", "src.world.battle_bg",
                "src.world.beast_hunt", "src.world.berries", "src.world.berry_farm", "src.world.blueberry_story",
                "src.world.cliff_drops", "src.world.daily_hidden", "src.world.day_light", "src.world.dexnav",
                "src.world.drayden_gym", "src.world.escorts", "src.world.follow_trail", "src.world.free_move",
                "src.world.frontier_arcade", "src.world.frontier_castle", "src.world.frontier_hall",
                "src.world.frontier_rules", "src.world.galar_bike", "src.world.galar_camps", "src.world.galar_card",
                "src.world.galar_dynamax", "src.world.galar_watts", "src.world.grottoes", "src.world.guide_arrow",
                "src.world.guide_look", "src.world.hisui_craft", "src.world.hisui_distortion_fx",
                "src.world.hisui_distortions", "src.world.hisui_field", "src.world.hisui_field_acts",
                "src.world.hisui_outbreaks", "src.world.hisui_research", "src.world.hisui_rides",
                "src.world.hisui_spawns", "src.world.hisui_temper", "src.world.honey_trees", "src.world.itemfinder",
                "src.world.johto_phone", "src.world.kalos_pss", "src.world.kalos_story", "src.world.lets_go",
                "src.world.meals", "src.world.mom_savings", "src.world.night_tint", "src.world.odd_egg",
                "src.world.oras_stage", "src.world.paldea_outbreaks", "src.world.paldea_photos",
                "src.world.paldea_picnic", "src.world.paldea_raids", "src.world.paldea_rides",
                "src.world.paldea_synchro", "src.world.partners", "src.world.phenomena", "src.world.poke_radar",
                "src.world.pokeathlon_dome", "src.world.pokewalker", "src.world.purify_chamber", "src.world.radio",
                "src.world.ramanas", "src.world.rides", "src.world.rui", "src.world.scenery",
                "src.world.sinnoh_version", "src.world.swarms", "src.world.underground", "src.world.unova_city",
                "src.world.vs_seeker", "src.world.walk_partners", "src.world.weather_fx", "src.world.yearly_weather")
#  (what a route's or town's first frames import after a save is loaded: seamless_real_save, 12-19; every region's, 12-20)


_TOUCHED = [None]   # (the area whose neighbours' ready files were last read ahead)


def _touch_ready(game, area, names):
    """The ready files (live3d.ready_file, 50-250 MB each) of the areas round this one read once, nearest first, and let
    go: the system keeps them in memory, so the one you step into comes in 0.07 s, not 0.5 off the disk (12-20)."""
    from src.core import pace
    from src.dungeon import live3d
    files = [live3d.ready_file(_path(game, n)) for n in names if n]

    def run():
        pace.tag("files")   # (not for a held step's area: it stands aside, the disk free for that one)
        into = memoryview(bytearray(1 << 20))   # (the same small piece of memory each time: live3d.read_file)
        for p in files:
            try:
                with open(p, "rb", buffering=0) as fh:
                    while _TOUCHED[0] == area and fh.readinto(into):
                        pass
            except OSError:   # (none made yet)
                pass
    pace.spawn(run)


def _read_modules():
    import importlib
    for m in WALK_MODULES:
        try:
            importlib.import_module(m)
        except Exception:
            pass


def _read_data(game):
    """On a worker thread: the data files a walk first asks for, kept where each is looked up - opened and read on the step
    over a seam, the first one after starting the PC took 50-275 ms (the system had none of them in memory: 12-20)."""
    from src.dungeon import live3d
    from src.pokemon import forms, wild_items
    from src.states.overworld import dungeon
    from src.world import (cliff_drops, hisui_craft, hisui_research, hisui_spawns, hisui_temper, levels, night_tint,
                           paldea_photos)
    region = _region(game)
    jobs = [lambda: dungeon.sprite_map(game), dungeon.heights, lambda: night_tint.rules(game), live3d.game_cams,
            lambda: forms.all_forms(game.assets), lambda: paldea_photos.data(game), lambda: levels._area_levels(game),
            wild_items._data]
    if region in cliff_drops.FILES:
        jobs.insert(0, lambda: cliff_drops._ups(region))
    if region == "HISUI":
        jobs = [hisui_spawns.data, hisui_craft.data, hisui_research.data, hisui_temper.data] + jobs
    for job in jobs:
        try:
            job()
        except Exception:
            pass


def prefetch_code():
    """The game's own program code - Python, numpy, pygame, the graphics driver (about 340 MB) - asked into memory at once
    (Windows' PrefetchVirtualMemory; nothing elsewhere). 12-20: after the PC had read much else, Windows had let go of it;
    code run for the first time then waited on the disk, Python's lock in hand - 100-260 ms with nothing running."""
    import sys
    if sys.platform != "win32":
        return False
    import ctypes
    from ctypes import wintypes as w

    class _Mod(ctypes.Structure):
        _fields_ = [("base", ctypes.c_void_p), ("size", w.DWORD), ("entry", ctypes.c_void_p)]

    class _Range(ctypes.Structure):
        _fields_ = [("addr", ctypes.c_void_p), ("n", ctypes.c_size_t)]
    try:
        k, ps = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
        k.GetCurrentProcess.restype = w.HANDLE
        ps.EnumProcessModulesEx.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), w.DWORD]
        ps.GetModuleInformation.argtypes = [w.HANDLE, ctypes.c_void_p, ctypes.POINTER(_Mod), w.DWORD]
        k.PrefetchVirtualMemory.argtypes = [w.HANDLE, ctypes.c_size_t, ctypes.c_void_p, w.ULONG]
        me = k.GetCurrentProcess()
        mods, need = (ctypes.c_void_p * 2048)(), w.DWORD()
        if not ps.EnumProcessModulesEx(me, mods, ctypes.sizeof(mods), ctypes.byref(need), 3):
            return False
        n = min(2048, need.value // ctypes.sizeof(ctypes.c_void_p))
        ranges = (_Range * n)()
        for i in range(n):
            m = _Mod()
            if ps.GetModuleInformation(me, mods[i], ctypes.byref(m), ctypes.sizeof(m)):
                ranges[i].addr, ranges[i].n = m.base, m.size
        return bool(k.PrefetchVirtualMemory(me, ctypes.c_size_t(n), ranges, 0))   # (Python's lock let go meanwhile: ctypes)
    except (OSError, AttributeError):
        return False


_CODE_AT = [None]   # (the region the code was last asked into memory for)


def _read_ahead(game):
    """A walk's modules, data files and small pictures, on a polite thread of its own (pace.spawn), tagged "files": never in
    the workers' queue ahead of the next area's scene, and standing aside while a step is held for one (12-20: in the
    workers' queue they put the first step's scene back - a 0.8 s hold, not 0.2)."""
    from src.core import pace

    def run():
        pace.tag("files")
        _CODE_AT[0] = _region(game)   # (12-20: not the program code here - it was just loaded, and asking 340 MB of it
        _read_modules()               #  in kept the disk from a first step's own import: 473 ms)
        _read_data(game)
        _touch_sheets(game)
    pace.spawn(run)


def _touch_sheets(game):
    """Every small picture a walk may draw read once and let go, this region's first - the system keeps them in memory
    (about 45 MB), so a sheet first drawn on a step over a seam isn't waited for (12-20)."""
    root = os.path.join(getattr(game.assets, "assets_dir", None) or "assets", "graphics")
    chars = os.path.join(root, "dungeon", "characters")
    region = _region(game).lower()
    seen = set()
    for top in (os.path.join(chars, region), os.path.join(root, "dungeon", "followers"), os.path.join(root, "dungeon", "effects"),
                os.path.join(root, "dungeon", "rides"), os.path.join(root, "dungeon", "berries"),
                os.path.join(root, "sprites", "items"), os.path.join(root, "sprites", "icons", "tera"), chars):
        for at, _dirs, files in os.walk(top):
            if at in seen:
                continue
            seen.add(at)
            for n in files:
                try:
                    with open(os.path.join(at, n), "rb", buffering=0) as fh:
                        fh.read()
                except OSError:
                    pass


def tick(state):
    """Each frame on a route: the next areas' scenes streamed in, and drawn beside this one's."""
    game = state.game
    from src.core import area_memory
    area_memory.hold_full(on(game))   # (Python's full collection at a screen change, not mid-walk: 12-18)
    if not on(game):   # (the switch off: nothing at all, bar letting go of what was drawn beside)
        if _STREAM or _SWITCH:
            _STREAM.clear()
            _share(False)
        while _DRAWN:
            _DRAWN.pop().neighbours = []
        return
    if _MODS and _CODE_AT[0] not in (None, _region(game)):   # (another region: the code asked in again, 12-20)
        _CODE_AT[0] = _region(game)
        from src.core import pace as _pc
        _pc.spawn(prefetch_code)
    if not _MODS:   # (12-19: the modules a walk first asks for read ahead - 50 ms of the step into a route after a save loads)
        _MODS.append(True)
        _read_ahead(game)
        from src.dungeon import live3d
        live3d.warm_pool()   # (the scene workers too: never started on a step over a seam)
    if not _SHEETS:   # (the characters folder indexed on a worker before a town first asks: sprite_paths.scan_ahead)
        _SHEETS.append(1)
        from src.core import sprite_paths
        background(lambda: sprite_paths.scan_ahead(game))
    got = _here(state)
    sc = got[0] if got else None
    if sc is None:
        return
    (px, py), area = got[1], got[2]
    if _HURRY[0] is False:
        _still(game, (px, py))
    if not open_world(game, area) or getattr(sc, "indoor", False) or getattr(state, "room", None):
        sc.neighbours = []
        return
    from src.dungeon import live3d
    kind = _kind(game)
    near = sorted((min(abs(px - x) + abs(py - y) for x, y in tiles), t) for t, tiles in ways(game, area).items())
    EDGE[0] = (near[0][0] if near else 9999, _clock())
    if _TOUCHED[0] != area:
        _TOUCHED[0] = area
        _touch_ready(game, area, [scene_name(game, t) for _d, t in near])
    near = [(d, t) for d, t in near if d < NEAR and (_HURRY[0] in (False, t))][:MOST]   # (held for one: that one alone)
    import time as _time
    if _HURRY[0] is False and _time.perf_counter() - getattr(game, "_seam_at", -9.0) < SETTLE:   # (just stepped over: the
        near = [(d, t) for d, t in near if live3d._SCENES.get(_key(scene_name(game, t), kind, game)) is not None]   # new place's
        #  first frames first - nothing new started for SETTLE s; 12-18, Paldea's 110 ms steps in)
    beside, budget = [], BUDGET
    if _HURRY[0] is not False:
        budget = HOLD_BUDGET
    elif near and near[0][0] < NEAR_RUSH and not ready(game, near[0][1]):   # (nearly at a way in that isn't ready: on faster)
        budget = BUDGET + (RUSH_BUDGET - BUDGET) * (1 - near[0][0] / NEAR_RUSH)
    _ways_done = [False]
    for d, t in near:
        name = scene_name(game, t)
        k = _key(name, kind, game)
        if t not in _PRE and _route(game, t):   # (its recipe worked out ahead, while its scene comes in - or is in already)
            _warm(game, t)
        nb = live3d._SCENES.get(k)
        if nb is None:
            nb = _STREAM.get(name)
            if nb is None:
                nb = _STREAM[name] = live3d.Scene(_path(game, name), k[2] if isinstance(k, tuple) and len(k) == 3 else (0, 0), stream=True)
                nb._tag = t   # (its threads' work is for area t: pace.rush)
                STATS["started"] += 1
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
        if (t, bool(on(game))) not in _WAYS and not _ways_done[0]:   # (its own ways on, one area a frame: the step in found them
            _ways_done[0] = True                                     #  all to list - 12-18, Paldea's 15 ms)
            ways(game, t)
        budget = min(budget, _props_ahead(game, t, max(budget, PROP_BUDGET)))   # (a little time of their own each frame)
        if "_wh_kept" not in nb.__dict__ and id(nb) not in _KEPT:
            _kept_ahead(nb, t)
        elif not _route(game, t) and d < DRAW:   # (a town that may be drawn flat: its picture ahead)
            from src.states.overworld.walk_town import picture_ahead
            picture_ahead(game, t, nb)
            if t not in _SHEETS_AT:   # (its people's sheets read from disk too)
                _SHEETS_AT.add(t)
                from src.states.overworld import dungeon as _dn
                from src.states.overworld.walk_town import story_map
                _m = story_map(game, t)
                background(lambda g=game, k=t, mm=_m: _dn.sheets_ahead(g, k, mm), t)
        if d < DRAW and t not in _SHEETS_AT and _route(game, t):   # (a route's people too, and who walks with you: 12-20)
            _SHEETS_AT.add(t)
            from src.states.overworld import dungeon as _dn
            background(lambda g=game, kk=t: _dn.sheets_ahead(g, kk, _tm(g, kk)), t)
        if (t, k) not in _GROUND and _route(game, t) and _PRE.get(t):
            _ground(game, t, nb)
        if d < DRAW:
            _box(game, nb, name)
            _box(game, sc, scene_name(game, area))
            beside.append((nb, *offset(game, area, t)))
    sc.neighbours = beside
    if beside:
        _DRAWN.add(sc)
    _share(bool(_STREAM) or any(v is None for v in _PRE.values()))


_JOBS = None
WORKERS = 2


def background(fn, area=None):
    """fn() on one of the seamless world's own worker threads, started once (12-18, Jordan "cut pauses": a thread started
    for each piece of work ahead made the main thread wait its turn to start it, often on the step over an edge). area:
    the area it's for - a step held for that area puts its jobs still waiting first (first())."""
    global _JOBS
    if _JOBS is None:
        import queue
        import threading
        _JOBS = queue.PriorityQueue()

        def work():
            from src.core import pace
            pace.polite()   # (in the game loop's spare time: src/core/pace.py)
            while True:
                _, _, area, job = _JOBS.get()
                pace.tag(area if area is not None else "other")   # (other areas' work stands aside while a step is
                try:                                                #  held for one: pace.rush)
                    job()
                except Exception:
                    pass
                pace.tag(None)
        for _ in range(WORKERS):
            threading.Thread(target=work, daemon=True).start()
    box = {}

    def once():
        if not box:   # (queued twice, done once: first())
            box["on"] = True
            try:
                _AREA_JOBS.get(area, []).remove(once)
            except ValueError:
                pass
            fn()
    from src.core import pace
    if area is not None and pace._RUSH[0] and area in pace._RUSH[1]:   # (for the area a step is held for: now)
        _spawn(area, once)
        return
    if area is not None:
        _AREA_JOBS.setdefault(area, []).append(once)
    _JOB_N[0] += 1
    _JOBS.put((0 if area is not None and _HURRY[0] == area else 1, _JOB_N[0], area, once))


_AREA_JOBS = {}   # (area -> its jobs still waiting)
_JOB_N = [0]


def first(area):
    """Jobs for area still waiting: started now, each on a thread of its own (a step held for it - the workers may be
    busy with other areas' work, which stands aside meanwhile: pace.rush)."""
    for job in list(_AREA_JOBS.get(area, ())):
        _spawn(area, job)
    _AREA_JOBS.pop(area, None)


def _spawn(area, job):
    import threading

    def run():
        from src.core import pace
        pace.polite()
        pace.tag(area)
        try:
            job()
        except Exception:
            pass
    threading.Thread(target=run, daemon=True).start()


_SHEETS = []   # (the characters folder's index asked for)
_SHEETS_AT = set()   # (towns whose people's sheets were read ahead)
_PROPS = {}   # (prop name -> its scene coming in)
PROP_BUDGET = 0.002   # (s a frame the props may have, whatever the scenes took)
_PROP_NAMES = {}


def _props_ahead(game, key, budget):
    """The next area's single models ("prop:<name>" in its "barred" looks: Alola Route 15's sea rocks) streamed in as its
    scene was, so its first frame needn't load them (12-18, Jordan "cut pauses"). Returns the budget left."""
    import os
    import time
    from src.dungeon import live3d
    names = _PROP_NAMES.get(key)
    if names is None:
        m = _tm(game, key) or {}
        names = _PROP_NAMES[key] = sorted({str(b.get("look"))[5:] for b in m.get("barred") or ()
                                           if isinstance(b, dict) and str(b.get("look") or "").startswith("prop:")})
    for n in names:
        pk = "prop:" + n
        if pk in live3d._SCENES or budget <= 0:
            continue
        sc = _PROPS.get(n)
        if sc is None:
            path = os.path.join(live3d.scene_dir(game.assets.assets_dir, "b2"), "prop_%s.npz" % n)
            if not os.path.exists(path):
                live3d._SCENES[pk] = None
                continue
            sc = _PROPS[n] = live3d.Scene(path, stream=True)
        t0 = time.perf_counter()
        if sc.step(budget):
            live3d._SCENES[pk] = _PROPS.pop(n)
        budget -= time.perf_counter() - t0
    return budget


_STILL = {"at": None, "n": 0}
STILL_FRAMES = 40   # (frames standing on one tile before an owed save is written: 12-18 "cut pauses")


def _still(game, at):
    """A seamless step's autosave (game.save_owed, area_transition) written once you stand still a moment - not mid-walk."""
    if _STILL["at"] != at:
        _STILL["at"], _STILL["n"] = at, 0
        return
    _STILL["n"] += 1
    if _STILL["n"] == STILL_FRAMES:   # (and memory let go of, if it has grown a lot: area_memory.settle)
        from src.core import area_memory
        area_memory.settle(game)
    if _STILL["n"] >= STILL_FRAMES and getattr(game, "save_owed", False):
        game.save_owed = False
        from src.states.overworld.area_transition import autosave
        autosave(game)


def _route(game, key):
    """Walked as a route (a recipe to work out ahead), not a town."""
    a = game.loader.area_data.get("STORY_PROGRESSION", {}).get(key) or {}
    return a.get("area_type") not in ("town", "city")


def _box(game, sc, name):
    """A scene with no far file (Hisui's, Galar's): the tiles it covers taken as its map's box (_world.json "size"), so the
    scenery round its edge isn't drawn twice over the next area's own (live3d.Scene.draw_beside)."""
    if sc is not None and getattr(sc, "far", None) is None and getattr(sc, "seam_box", None) is None:
        size = (_world(game).get(name) or {}).get("size")
        if size:
            sc.seam_box = (0.0, 0.0, float(size[0]), float(size[1]))


import threading as _threading
_ONE = _threading.Lock()
_GROUND = {}    # ((area key, scene key) -> None while worked out, True once kept on the scene)


_KEPT = set()   # (scenes whose baked heights and covers are being read ahead)


def _kept_ahead(sc, area=None):
    """On a worker thread: the next scene's baked walk heights and covers (its _ground file - a quarter second read on the
    step in otherwise; 12-18, Jordan "cut pauses"), kept on the scene as walk_town and dungeon_live look for them."""
    _KEPT.add(id(sc))

    def run():
        try:
            from src.dungeon import live3d
            from src.states.overworld.dungeon_live import _baked_ground
            got = _baked_ground(sc)
            cur = sc.__dict__.get("_wh_kept")
            if cur is None:
                sc._wh_kept = got
            else:   # (worked out meanwhile on the other thread: both kept)
                for kk, v in got.items():
                    cur.setdefault(kk, v)
            if "_covers_baked" not in sc.__dict__:
                sc._covers_baked = live3d._baked_covers(sc)
        except Exception as e:
            STATS["kept_err"] = repr(e)[:120]
    background(run, area)


def _ground(game, key, sc):
    """On a worker thread: the next route's ground heights (dungeon_live.ground), kept on its scene for when you arrive -
    Hisui's and Galar's aren't baked, 3-4 s each time you came in."""
    import copy
    import random
    gk = (key, _key(scene_name(game, key), _kind(game), game))
    _GROUND[gk] = None
    m = _tm(game, key)
    seen = _PRE.get(key)
    if not m or not seen or not seen[1]:
        return
    recipe = copy.deepcopy(seen[1][0])
    cam = (m.get("roofs") or {}).get("_cam") or {}
    many = bool(m.get("floors"))   # (floors of its own: its heights worked out there as you walk; its holes asked here all the same)

    def run():
        try:
            from src.dungeon import core
            from src.states.overworld.dungeon_live import ground
            from src.core import pace
            f = core.Run(recipe, random.Random()).floor
            got = _ONE.acquire(timeout=0.02)   # (one at a time, nearest first: three at once each took three times as long -
            while not got and not (pace._RUSH[0] and key in pace._RUSH[1]):   # bar the area a step is held for, which
                got = _ONE.acquire(timeout=0.02)   # goes now: the one ahead of it stands aside meanwhile, 12-19)
            try:
                if not many:
                    ground(sc, f, m.get("art") or [], cam, recipe.get("art") or {}, (key, 0))
                sc.covers([(x, int(round(sc.wz(x, y)))) for y in range(f.h) for x in range(f.w) if f.walkable(x, y)])   # (as
                #  dungeon_live._dl_live asks on the step in: answered now - 1.7 s on Galar's Wild Area; 12-18 "cut pauses")
                sc.holes([(0, 0)])   # (its triangles' cell index made here too: a gate's few tiles asked on the step in)
            finally:
                if got:
                    _ONE.release()
            STATS["ground"] = STATS.get("ground", 0) + 1
            _GROUND[gk] = True
        except Exception as e:
            STATS["ground_err"] = repr(e)[:120]
    background(run, key)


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
    if key in _PRE:
        return
    _PRE[key] = None

    def run():
        try:
            from src.states.overworld.dungeon import recipe_for
            seen = _flags(game)
            r = recipe_for(game, key)
            rs = [r] + [copy.deepcopy(r) for _ in range(COPIES - 1)]
            from src.dungeon import core   # (12-18, "cut pauses": each copy's floors known by their text, and the text read
            for c in rs:                   #  - the step in only copies it)
                for i in range(len(c.get("layout") or ())):
                    core.plan_sig(c, i)
            try:
                game.assets.background_ahead("routes", key)   # (its flat picture read from disk too)
            except Exception:
                pass
            for i in range(len(r.get("layout") or ())):
                core.parse_floor(r, i)
                core.base_ahead(r, i)   # (its open tiles listed for the loot too)
            _PRE[key] = (seen, rs)
        except Exception:
            _PRE.pop(key, None)
    background(run, key)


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
    """AreaTransitionState: walking from here into there is one step in the open world - no wipe, no screen between. Never
    a wipe for want of the next area (12-18, Jordan running and riding met screens): one not in yet is held for (hurry)."""
    if not joined(game, here, there):
        return False
    STATS["crossed"] += 1
    return True


def joined(game, here, there):
    """here and there meet in the open world, with the switch on: the step between them is one step."""
    return bool(on(game) and here and there and open_world(game, here) and open_world(game, there) and there in ways(game, here))


_HURRY = [False, None]   # (the area a step is held for now; the last one its jobs were put first for)
STATS["held"] = 0


def hurry(state, there, n=0):
    """A frame of a step over an edge held for its next area (AreaTransitionState): the area you're leaving still drawn,
    the next one's scene, ground and models brought in as fast as it goes - HOLD_BUDGET a frame on the card, and the
    threads working ahead flat out (pace.rush: polite, Paldea's next area took 10 s to come in; flat out, 2-7 s at
    20 frames a second - the picture stands still meanwhile, so the wait is what shows). True once it's in."""
    from src.core import pace
    game = state.game
    if _held_ready(game, there, n):
        pace.rush(False)
        return True
    if _HURRY[1] != there:   # (its jobs waiting behind the others' go first)
        _HURRY[1] = there
        first(there)
    _HURRY[0] = there
    _sc = _STREAM.get(scene_name(game, there))
    pace.rush(True, {there, getattr(_sc, "_tag", there)})   # (its scene's work too, should another area have started it)
    from src.dungeon import live3d
    live3d.kick()   # (its scene's work, queued before the step was held, given a worker if all are busy)
    try:
        tick(state)
    finally:
        _HURRY[0] = False
    done = _held_ready(game, there, n)
    if done:
        pace.rush(False)
    return done


HOLD_GROUND = 180   # (frames a held step waits for the route's ground worked out too, at most: past that it's made on arrival)


def _held_ready(game, there, n=0):
    """Held for (n frames so far): its scene in, and a route's recipe and ground worked out too (else the step in makes
    them - 120-200 ms, Paldea's fields)."""
    if not ready(game, there):
        return False
    from src.dungeon import live3d
    k = _key(scene_name(game, there), _kind(game), game)
    if "_covers_baked" not in live3d._SCENES[k].__dict__ and n <= HOLD_GROUND:   # (its baked heights and covers read: _kept_ahead)
        return False
    if not _route(game, there):
        return True
    if _PRE.get(there) is None:
        return False
    return _GROUND.get((there, k)) is True or n > HOLD_GROUND
