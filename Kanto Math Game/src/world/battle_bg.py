"""Battle backgrounds from each region's own game, used the way that game uses them (Jordan 11-23: "use the battle
backgrounds from our source games in each region ... only use the ones in the game in the way that the game uses them";
Kanto keeps its custom Gym backgrounds; the menu regions keep theirs).

A walked region lists its game's backgrounds in assets/graphics/battle_bg/<REGION>/index.json (the pictures beside it, taken from
that region's game file on its own branch):

    {"terrain": {"grass": "grass.png", "cave": "cave.png", "water": "water.png", "inside": "inside.png", ...},
     "areas": {"ROUTE_29": "grass.png",                       # one picture for every battle there, or by kind:
               "VIOLET_CITY": {"wild": "...", "trainer": "...", "water": "...", "gym": "...", "leader": "...",
                               "elite": ["e1.png", "e2.png", ...]}}}

How a battle's background is found (pick):
  - the area's entry, by the kind of battle: on the water "water" first; a Gym trainer "gym", its Leader "leader" (else
    "gym"); the Elite Four "elite" by their place in the League (else "leader"); a trainer "trainer" (else "wild"); wild
    "wild"; a plain string for every battle but a Gym / League one (those look only at their own keys);
  - a walked town's room with an entry "AREA/room" of its own (a plain string): that picture for every battle in it,
    the Leader's too (Shalour's Tower of Mastery rooms: X's Mega Evolution scene); a route map's room floor too;
  - a map whose game names a stage per zone: the index's "parts" {AREA: {"rows", "pics"}} gives the one for the tile you
    stand on (wild and trainer battles on the ground, not on the water: Galar's Isle of Armor, 12-07);
  - else the region's "terrain" by how the area looks (its battle_type: grass, cave, water, sand, inside, snow...);
  - an entry that differs by the save's version ("side": {"SCARLET": entry, "VIOLET": entry}: Paldea's other Area Zero, whose
    light is the other version's, 12-17): that side's;
  - time of day as the games do: a picture "<name>_eve.png" / "<name>_night.png" beside the chosen one is used in the
    evening / at night (assets.time_of_day: eve 5-8pm, night 8pm-6am); the season too: "<name>_summer.png" / _autumn /
    _winter (seasons.current_season; spring is the plain picture), and "<name>_<season>_<time>.png" for both;
  - nothing found (or no index for the region): None, and the battle goes on to the old rules - so a Gym the index leaves
    out keeps its own background (Kanto's custom ones), and the menu regions are untouched.
"""
import json
import os

_INDEX = {}
TERRAIN = {"grass": "grass", "field": "grass", "forest": "grass", "route": "grass", "city": "grass", "town": "grass",
           "cave": "cave", "mountain": "cave", "dungeon": "cave", "tunnel": "cave",
           "ocean": "water", "water": "water", "sea": "water", "surf": "water",
           "beach": "sand", "sand": "sand", "desert": "sand",
           "indoor": "inside", "building": "inside", "inside": "inside", "tower": "inside",
           "snow": "snow", "ice": "snow", "swamp": "swamp", "marsh": "swamp", "volcano": "volcano"}


def folder(game, region):
    return os.path.join(getattr(game.assets, "assets_dir", None) or "assets", "graphics", "battle_bg", str(region).upper())


def index(game, region):
    """The region's index (cached), or None when it has none."""
    key = str(region).upper()
    if key not in _INDEX:
        try:
            with open(os.path.join(folder(game, key), "index.json"), encoding="utf-8") as f:
                _INDEX[key] = json.load(f)
        except (OSError, ValueError):
            _INDEX[key] = None
    return _INDEX[key]


def _timed(game, region, name, now=None):
    """name, or its season's / evening / night picture when there is one: "<name>_<season>" (summer, autumn, winter -
    spring is the plain one; Black 2's changing backgrounds, Unova 11-24), "<name>_eve" / "<name>_night", or both,
    "<name>_<season>_<time>"."""
    from src.core.assets import AssetManager
    tag = AssetManager.time_of_day(now) if hasattr(AssetManager, "time_of_day") else ""
    try:
        from src.world import seasons
        season = seasons.current_season(now.date() if hasattr(now, "date") else None).lower()
    except Exception:
        season = "spring"
    season = "" if season == "spring" else season
    stem, ext = os.path.splitext(name)
    for alt in ([f"{stem}_{season}_{tag}{ext}"] if season and tag else []) + ([f"{stem}_{season}{ext}"] if season else [])             + ([f"{stem}_{tag}{ext}"] if tag else []):
        if os.path.isfile(os.path.join(folder(game, region), alt)):
            return alt
    return name


def _on_water():
    try:
        from src.dungeon import core
        return core.CURRENT_TILE in (core.SURF, getattr(core, "WATER", None))
    except Exception:
        return False


def _place(game, area_key):
    """(room, (x, y)) where you stand in area_key: a walked town's room (walk_town_room), else a route map's room floor
    (as music.place_key finds it); the tile on the outdoor ground, None in a room or unknown."""
    room = getattr(game, "walk_town_room", None) or (None, None)
    room = room[-1] if room[0] == area_key else None
    st = getattr(game, "current_state", None)
    run = getattr(st, "run", None)
    pos = None
    if run is not None and getattr(run, "recipe", None):
        art = run.recipe.get("art") or {}
        i = getattr(run, "index", 0)
        room = room or next((n for n, f in (art.get("room_floors") or {}).items() if f == i), None)
        if not room and i < max(1, int(art.get("outdoor_floors") or 1)):
            pos = getattr(run, "player", None)
    elif not room and getattr(st, "area_key", None) == area_key:
        pos = getattr(st, "player", None)
    try:
        pos = (int(pos[0]), int(pos[1])) if pos is not None else None
    except (TypeError, ValueError, IndexError):
        pos = None
    return (room if isinstance(room, str) else None), pos


def _part(ix, area_key, spot):
    """The picture of the zone at spot, from the index's "parts" {AREA: {"rows": a character a tile, "pics": {character:
    picture}}} - a map whose game names a stage per zone (Galar's Isle of Armor: Shield's swplace zone "battle",
    kanto_handoff/galar_rom_tools/swbattlebg.py parts, 12-07). None off the parts (the area's own entry then)."""
    p = (ix.get("parts") or {}).get(area_key)
    if not p or spot is None:
        return None
    x, y = spot
    rows = p.get("rows") or []
    ch = rows[y][x] if 0 <= y < len(rows) and 0 <= x < len(rows[y]) else None
    return (p.get("pics") or {}).get(ch)


def pick(game, area_key, *, trainer=False, gym=False, leader=False, elite_index=None, water=None, now=None):
    """The picture (a path) for a battle in area_key, from its region's own game, or None (see the module's notes)."""
    story = game.story_manager
    region = str(story.area_region(area_key) if area_key else story.get_current_region() or "").upper()
    ix = index(game, region) if region else None
    if not ix:
        return None
    water = _on_water() if water is None else water
    entry = (ix.get("areas") or {}).get(area_key)
    if isinstance(entry, dict) and isinstance(entry.get("side"), dict):
        from src.world import version_pools
        entry = entry["side"].get(version_pools.side(story)) or next(iter(entry["side"].values()), None)
    name = None
    room, spot = _place(game, area_key)   # (a room of a walked town or a route's room floor with a picture of its own,
    own = (ix.get("areas") or {}).get("%s/%s" % (area_key, room)) if room else None   # "AREA/room": every battle there,
    if isinstance(own, str):                                         # the Leader's too: Kalos's Tower of Mastery, 12-01;
        entry, gym, leader, elite_index = own, False, False, None     # the Isle of Armor's towers, Galar 12-07)
    part = None if (room or water or gym or leader or elite_index is not None) else _part(ix, area_key, spot)
    if part:   # (the stage of the zone you stand in: "parts", Galar 12-07)
        entry = part
    if isinstance(entry, str):
        name = None if (gym or leader or elite_index is not None) else entry
    elif isinstance(entry, dict):
        order = []
        if water:
            order.append("water")
        if elite_index is not None:
            el = entry.get("elite")
            if isinstance(el, list) and el:
                name = el[min(max(0, int(elite_index)), len(el) - 1)]
            order += ["leader", "gym"]
        elif leader:
            order += ["leader", "gym"]
        elif gym:
            order += ["gym"]
        if not (gym or leader or elite_index is not None):   # (a Gym / League battle looks only at its own keys: Kanto 11-23)
            order += (["trainer", "wild"] if trainer else ["wild"])
        name = name or next((entry[k] for k in order if isinstance(entry.get(k), str)), None)
    if not name and not (gym or leader or elite_index is not None):   # (a Gym the index doesn't name keeps its own)
        area = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(area_key) or {}
        look = "water" if water else TERRAIN.get(str(area.get("battle_type") or "").lower(), "")
        name = (ix.get("terrain") or {}).get(look) if look else None
    if not name:
        return None
    path = os.path.join(folder(game, region), _timed(game, region, name, now))
    return path if os.path.isfile(path) else None


# Platforms under both sides (12-06, Jordan: "for the regions who's battle backgrounds you rendered from the world map,
# could you generate the circular platforms similar the ones in games like platinum and heart gold?"): the regions whose
# battle scenes have no platform of their own - X's, Ultra Moon's and Legends: Arceus's fields - get a DS-style one drawn
# under each side, made from the ground it stands on (lighter top, a ring, a darker rim and its shadow). A region's
# index can say "platforms": true / false to change it (Galar: add it to its index).
PLATFORMS = {"KALOS", "ALOLA", "HISUI"}
FOE_PLATFORM = (0.30, 0.085)      # (width, height of the foe's, as parts of the screen)
PLAYER_PLATFORM = (0.44, 0.115)   # (yours, nearer: bigger, mostly under the text box as the DS draws it)


def wants_platforms(game, path):
    """True if a background picture (a path) is one of a region's own that gets platforms drawn on it."""
    if not path:
        return False
    try:
        root = os.path.normcase(os.path.abspath(os.path.join(getattr(game.assets, "assets_dir", None) or "assets", "graphics", "battle_bg")))
        here = os.path.normcase(os.path.abspath(str(path)))
    except (TypeError, ValueError):
        return False
    if not here.startswith(root + os.sep):
        return False
    region = os.path.relpath(here, root).split(os.sep)[0].upper()
    ix = index(game, region) or {}
    return bool(ix.get("platforms", region in PLATFORMS))


def _platform(surf, cx, cy, w, h):
    """One platform on surf, its top centred on (cx, cy): the ground under it, lightened, with a ring, a rim and a shadow."""
    import pygame
    W, H = surf.get_size()
    w, h = max(8, int(w)), max(4, int(h))
    rim = max(4, h // 5)
    box = pygame.Rect(0, 0, w, h)
    box.center = (int(cx), int(cy))
    # the ground under it, softened (its own texture and colour: grass, sand, snow, a hall's floor)
    src = box.clip(surf.get_rect())
    if src.w < 4 or src.h < 4:
        return
    patch = pygame.Surface((w, h)).convert()
    patch.fill((120, 120, 110))
    patch.blit(surf, (src.x - box.x, src.y - box.y), src)
    small = pygame.transform.smoothscale(patch, (max(2, w // 6), max(2, h // 6)))
    top = pygame.transform.smoothscale(small, (w, h))
    avg = pygame.transform.average_color(patch)[:3]
    dark = tuple(int(c * 0.5) for c in avg)
    edge = tuple(int(c * 0.3) for c in avg)
    lay = pygame.Surface((w + 12, h + rim + 14), pygame.SRCALPHA)
    ox, oy = 6, 4
    pygame.draw.ellipse(lay, (0, 0, 0, 70), pygame.Rect(ox - 4, oy + rim + 2, w + 8, h + 6))   # (its shadow on the ground)
    pygame.draw.ellipse(lay, dark + (255,), pygame.Rect(ox, oy + rim, w, h))                   # (the rim: the disc's side)
    pygame.draw.ellipse(lay, edge + (255,), pygame.Rect(ox, oy + rim, w, h), 2)
    # the top: the ground's own picture, a little lighter, a lighter middle and a ring as Platinum's and HeartGold's have
    top.fill((44, 44, 36), special_flags=pygame.BLEND_RGB_ADD)
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(mask, (255, 255, 255, 255), mask.get_rect())
    face = top.convert_alpha()
    face.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    glow = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(glow, (255, 255, 240, 40), pygame.Rect(w * 0.16, h * 0.14, w * 0.68, h * 0.62))
    face.blit(glow, (0, 0))
    pygame.draw.ellipse(face, (255, 255, 255, 46), pygame.Rect(w * 0.08, h * 0.08, w * 0.84, h * 0.84), max(1, h // 22))
    pygame.draw.ellipse(face, (0, 0, 0, 40), pygame.Rect(w * 0.08, h * 0.12, w * 0.84, h * 0.84), max(1, h // 30))
    lay.blit(face, (ox, oy))
    pygame.draw.ellipse(lay, edge + (255,), pygame.Rect(ox, oy, w, h), 3)
    surf.blit(lay, (box.x - ox, box.y - oy))


def add_platforms(game, surf):
    """surf (the battle's background, scaled to the field above the text box) with a platform under each side's feet."""
    from src.vfx import animations as an
    W = surf.get_width()
    Hs = game.height
    fx, fy = an.feet_spot(game, "opponent")
    px, py = an.feet_spot(game, "player")
    fw, fh = FOE_PLATFORM[0] * W, FOE_PLATFORM[1] * Hs
    pw, ph = PLAYER_PLATFORM[0] * W, PLAYER_PLATFORM[1] * Hs
    _platform(surf, fx, fy + fh * 0.12, fw, fh)          # (the foe stands a little behind its middle)
    _platform(surf, px, py - ph * 0.3, pw, ph)           # (yours: its far half above the text box)
    return surf
