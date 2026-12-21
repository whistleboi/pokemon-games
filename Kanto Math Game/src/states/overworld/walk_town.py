"""Walkable towns (Jordan, 11-06): a town you walk around, on its Pokemon Journeys V18 map, like the route
maps but wide open (no fog, no narrow halls). The town screen underneath is the same (CityState: its
people, its events, the Center, the Mart, the Gym), only reached by walking:
- walk into a building's door: what's inside (the Pokemon Center, the Mart, the Gym, Oak's Lab, your home);
- the town's other people stand about (a tap, or walk into them, to talk);
- walk off the map's edge: the route that side (its conditions and all);
- no TRAVEL button (Jordan, 11-10: you walk now): boats are a harbour's door, Fly is in MENU.
The maps come from dev/builders/build_walk_towns.py (assets/walk_towns.json and assets/walk_towns/).
CityState(game) is this when the town has a map (its __new__); headless, only with game.walk_towns = True."""
import json
import math
import os
from src.core.sprite_paths import char_sheet  # (a sheet found in characters/ or a folder under it)
from collections import deque

import pygame

from src.world import follow_gap as _follow_gap   # (how far behind you your Pokemon walks: Hisui 2 tiles)

from src.config import FPS
from src.ui import theme
from src.states.overworld.town import CityState
from src.states.overworld import dungeon as dn

TILE, STEP = dn.TILE, dn.STEP_FRAMES
DIRS = ((0, 1), (0, -1), (1, 0), (-1, 0))
KEYS = {pygame.K_UP: (0, -1), pygame.K_w: (0, -1), pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
        pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0), pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0)}
LABELS = {"steven": "STEVEN'S HOUSE", "space": "SPACE CENTER", "cozmo": "PROF. COZMO'S HOUSE", "wally": "WALLY'S UNCLE'S HOUSE", "contest": "CONTEST HALL", "shipyard": "STERN'S SHIPYARD", "market": "SLATEPORT MARKET", "devon": "DEVON CORP.", "center": "POKEMON CENTER", "mart": "POKE MART", "gym": "GYM", "lab": "LAB", "home": "HOME", "fire_station": "FIRE STATION", "festival": "FESTIVAL HOUSE", "stadium": "PUMMELO STADIUM", "palace": "PALACE OF VICTORY",
          "school": "TRAINER SCHOOL", "rival": "RIVAL'S HOUSE", "assistant": "ASSISTANT'S HOUSE", "poketch": "POKETCH CO.", "gts": "GLOBAL TERMINAL", "tv": "JUBILIFE TV", "condo": "CONDOMINIUMS", "flower": "FLOWER SHOP", "library": "CANALAVE LIBRARY", "poffin": "POFFIN HOUSE", "ruins": "CELESTIC RUINS", "elder": "ELDER'S HOUSE", "lighthouse": "VISTA LIGHTHOUSE", "amity": "AMITY SQUARE", "museum": "MUSEUM", "bike": "BIKE SHOP", "mayor": "MAYOR'S HOUSE", "mayor_office": "MAYOR'S OFFICE", "cycle": "YOUR BIKE", "realgam": "REALGAM TOWER",
          "harbor": "HARBOR", "fanclub": "FAN CLUB", "radio": "RADIO TOWER", "ptower": "POKEMON TOWER",
          "fuji": "MR. FUJI'S HOUSE", "dept": "DEPT. STORE", "mansion": "CELADON MANSION", "hotel": "CELADON HOTEL",
          "game corner": "GAME CORNER", "prize corner": "PRIZE CORNER", "tower": "POKEMON TOWER", "mansion": "MANSION", "silph": "SILPH CO.",
          "warden": "WARDEN'S HOUSE", "brother": "FISHING HOUSE", "safari": "SAFARI ZONE",
          "fossil": "POKEMON LAB", "copycat": "COPYCAT'S HOUSE", "dojo": "FIGHTING DOJO", "station": "MAGNET TRAIN",
          "league": "ELITE FOUR", "johto": "TO JOHTO", "sprout": "SPROUT TOWER", "kurt": "KURT'S HOUSE", "ruins": "THE RUINS", "kabuto": "KABUTO CHAMBER", "omanyte": "OMANYTE CHAMBER",
          "aerodactyl": "AERODACTYL CHAMBER", "hooh": "HO-OH CHAMBER",
          "flower": "FLOWER SHOP", "bill": "BILL'S HOUSE",
          "burned": "BURNED TOWER", "bellchime": "BELLCHIME TRAIL", "theater": "DANCE THEATER", "pharmacy": "PHARMACY", "souvenir": "SOUVENIR SHOP", "leaguegate": "VICTORY ROAD", "dome": "POKEATHLON DOME"}

# Name tags (Jordan, 11-14: "nametags only show overhead for important places and people, it overcrowds the screen"):
# a building is named when it's a landmark (LABELS) or a story option names it; a person when they do something (heal,
# sell, a story errand, a gift, a trade, a quest); not the townsfolk who only chat, the trainers, things lying about.
_ERRANDS = ("gift_item", "trade", "heal", "requires", "starter", "pay", "gift_pokemon", "give", "take_item", "story")


def important_person(opt):
    if isinstance(opt, dict) and "any" in opt:   # (one spot, the story's versions of them: the first that has a tag decides)
        return any(important_person(o) for o in opt["any"])
    if not isinstance(opt, dict) or opt.get("found") or opt.get("no_tag"):   # (no_tag: a thing, not a person - an Apricorn tree)
        return False
    if str(opt.get("_look") or "").endswith("item_ball.png"):   # (an item ball on the ground: a thing, no tag; Prime Pier's, 11-21)
        return False
    if opt.get("action") not in (None, "EVENT"):
        return True
    ev = opt.get("event") or {}
    if ev.get("battle") and not opt.get("door") and set(ev) <= {"lines", "battle", "flag", "done", "requires", "fail"}:
        return False   # (a trainer who only battles: no tag, as on the routes. 11-17, Jordan: Seven Island's Psychics)
    return opt.get("color") == "GOLD" or any(k in ev for k in _ERRANDS)


def held_way(keys_map):
    """The way a held arrow key (or WASD) points, or None (Jordan, 11-07: hold to keep walking)."""
    from src.vfx import area_changes as _ac
    if _ac.ACTIVE is not None and _ac.ACTIVE.t > 0:   # (a door's wipe playing on screen: no one walks on)
        return None
    try:
        pressed = pygame.key.get_pressed()
    except pygame.error:
        return None
    for key, way in keys_map.items():
        if pressed[key]:
            return way
    return None


def held_pointer():
    """Where a held tap (the mouse button, a finger) is, or None."""
    try:
        if pygame.mouse.get_pressed()[0]:
            return pygame.mouse.get_pos()
    except pygame.error:
        pass
    return None


def custom(game):
    """Our own maps (assets/data/town_maps.json, dev/builders/build_town_maps.py): towns and routes."""
    if "all" not in _CUSTOM:
        path = os.path.join(game.assets.assets_dir or "assets", "data", "town_maps.json")
        try:
            with open(path, encoding="utf-8") as f:
                _CUSTOM["all"] = json.load(f)
        except (OSError, ValueError):
            _CUSTOM["all"] = {}
        from src.world import mystery_dungeon   # (the Giant Volcano easter egg's lab scientist and walk, laid over Cinnabar)
        mystery_dungeon.overlay(_CUSTOM["all"])
    return _CUSTOM["all"]


_CUSTOM = {}
_WAYS_ON_MEMO = {}   # (hop, next stop, id(its art)) -> {tile of that map: leads on} - _ways_on's floods, kept (12-09)


def _flags_hold(game, when):
    """Every condition holds: a flag, "not:flag", or one of the story's own ("season:AUTUMN": Route 20's autumn map, 11-20)."""
    sm = getattr(game, "story_manager", None)
    flags = getattr(sm, "story_flags", None) or {}

    def one(c):
        c = str(c)
        if c.startswith("not:"):
            return not one(c[4:])
        special = sm.special_condition(c) if sm is not None and ":" in c else None
        return bool(special) if special is not None else bool(flags.get(c))
    return all(one(c) for c in (when or []))


def _cleared_of(game):
    """What stands in the way till you have the move for it, cleared now: small trees (Cut), cracked rocks (Rock Smash),
    muddy slopes (the Bicycle) - their letters."""
    from src.world.hms import usable as _usable
    return "".join(c for c, item in (("2", "HM_CUT"), ("0", "HM_ROCK_SMASH")) if _usable(game.story_manager, item)) \
        + ("7" if __import__("src.world.bikes", fromlist=["can"]).can(game.story_manager, "slope") else "")   # (Hoenn: the Mach Bike, G5b)


def _pic_key(m):
    from src.dungeon import art
    _pic = (m.get("roofs") or {}).get("_picture")
    if _pic and (_pic.get("until") or _pic.get("when") or _pic.get("by_version")):
        return "|pic:" + art._version_file(_pic)  # (a picture that changes with a flag: Mauville Gym's barriers, flipped by its switches)
    return ""


_AHEAD_PICS = set()


def picture_ahead(game, key, sc):
    """The seamless world, walking up to a town whose 3D scene sc may have holes where you walk (then it's drawn flat: Sinnoh's
    Pokemon League on a late save): its flat picture drawn on a worker thread now, kept where WalkTownState looks for it -
    not on the step in (0.11 s; 12-18, Jordan "cut pauses"). Holes looked for over every tile that could be open (the
    town's own test, _live, asks fewer: none here, none there). A map with rocks broken one by one, or past BIG_MAP: as before."""
    m = story_map(game, key)
    if not isinstance(m, dict) or not m.get("art") or m.get("smash_wild") or m.get("floors"):
        return
    cleared = _cleared_of(game)
    ck = key + ("|" + cleared if cleared else "") + _pic_key(m)
    cache = game.__dict__.setdefault("_walk_town_imgs", {})
    if ck in cache or ck in _AHEAD_PICS:
        return
    grid = m["art"]
    for c in cleared:
        grid = [row.replace(c, ".") for row in grid]
    if max(len(grid), len(grid[0])) > WalkTownState.BIG_MAP:
        return
    _AHEAD_PICS.add(ck)
    _p = (m.get("roofs") or {}).get("_picture") or {}

    def run():
        try:
            from src.dungeon import art
            could = [(x, int(round(sc.wz(x, y)))) for y, row in enumerate(grid) for x, c in enumerate(row) if c in ".o$/2"]
            whole = not sc.holes(could)
            sc.holes(could[:1])   # (its triangles' cell index made here too: a few tiles asked on the step in)
            if whole:   # (the town's own test, _live's covers, then answered from this set: no tile asked on the step in)
                got = sc.__dict__.setdefault("_covered", [])
                got.append(frozenset(could))
                del got[:-4]
            if _p.get("f") and not (m.get("roofs") or {}).get("_screen") and whole:   # (whole: walked in 3D, no flat picture)
                return
            img = art.surface(grid, m.get("buildings", {}), TILE, m.get("roofs"), m.get("theme"))
            if ck not in cache:
                while len(cache) >= WalkTownState.TOWN_PICTURES:
                    cache.pop(next(iter(cache)))
                cache[ck] = img
            _AHEAD_PICS.discard(ck)   # (drawn: in the pictures kept; tried again once let go of. Whole: never asked again)
        except Exception:
            _AHEAD_PICS.discard(ck)
    __import__("src.world.seamless", fromlist=["background"]).background(run)


def story_map(game, key):
    """The map an area is walked on now (Orange 5.7, 11-18): its own, or the one its "story_maps" [{"when": [flag,
    "not:flag", ...], "map": {a whole map}}] swaps in while those flags stand, the first that does. The swapped-in map
    is drawn in the same frame (same size, same tiles for the same spots: story data, scenes and the Journal's steps
    need no change); its "view_top" keeps the view off rows it leaves empty. Shamouti in the storm: 5.7's 3.60, from
    the force that carries you to the shrine until Lugia's song."""
    m = custom(game).get(key)
    if isinstance(m, dict):
        flags = getattr(getattr(game, "story_manager", None), "story_flags", None) or {}
        for sw in m.get("story_maps") or []:
            if isinstance(sw.get("map"), dict) and _flags_hold(game, sw.get("when")) and (not sw.get("via") or flags.get(on_story_flag(key))):
                return sw["map"]
    return m


def on_story_flag(key):
    return "on_story_map_" + str(key)


def mark_story_arrival(game, key, room=None):
    """A story map with "via" (Orange 5.7, Jordan's Q59: the storm map 3.60 only by the caves, the festival house and the
    force; Fly or the sea bring you to Shamouti as it is): arriving from one of its "via" areas, or out of one of its
    "via_rooms", puts you on it (a story flag, kept in the save: back from a battle you're still there); arriving any
    other way, on the place's own map."""
    m = custom(game).get(key)
    sws = [sw for sw in ((m or {}).get("story_maps") or []) if sw.get("via") or sw.get("via_rooms")] if isinstance(m, dict) else []
    if not sws:
        return
    story = game.story_manager
    sw = next((w for w in sws if _flags_hold(game, w.get("when"))), None)
    if room is not None:   # (out of a building)
        if sw and room in (sw.get("via_rooms") or []):
            story.story_flags[on_story_flag(key)] = True
        return
    came = getattr(story, "last_area_key", None)
    was = getattr(game, "walk_town_pos", None)
    if sw and came in (sw.get("via") or []):
        story.story_flags[on_story_flag(key)] = True
    elif not (was and was[0] == key):
        story.story_flags.pop(on_story_flag(key), None)


def available(game, key):
    if not getattr(game, "walk_towns", os.environ.get("SDL_VIDEODRIVER") != "dummy"):
        return False
    return bool(key) and key in custom(game)   # (11-23: the Journeys-picture pilot, assets/walk_towns.json, is gone)


def option_kind(opt):
    """Which building a town option is in (None: someone standing outside)."""
    if opt.get("door"):  # (said in the town's data: which house it's in)
        return opt["door"]
    a = str(opt.get("action") or "").upper()
    t = str(opt.get("text") or "").lower()
    if a in ("HEAL", "CENTER") or "pokemon center" in t:
        return "center"
    if a == "SHOP" or "mart" in t or "dept" in t:
        return "mart"
    if a == "GYM":
        return "gym"
    if a == "GAMECORNER" or "game corner" in t:
        return "game corner"
    if "mansion" in t:
        return "mansion"
    if "tower" in t:
        return "tower"
    if "rocket" in t or "silph" in t:
        return "silph"
    if "lab" in t or "oak" in t:
        return "lab"
    if "mom" in t:
        return "home"
    return None


MORE_EXIT_CHARS = set("ghijklqtyz")   # (more ways out where a map lists them in its "exits": Castelia's avenue and streets have up to
#  ten; unova.py castelia_room. Without this they were walls: you couldn't walk into the streets, 11-21)
LIVE_SPRITE = 1.5   # (people in the live 3D view: Black 2's 32-pixel characters stand two of its 16-pixel tiles tall)


from src.states.overworld.wild_walkup import TownWalkUps   # (a town's swarm walking up to you: region/systems)


def _fog_here(fog, m, x, y):
    """A map's fog where you stand (12-11, F5 plan 2 LOOK_PASS G3-5): a map with "fog_tiles" ([[row, from x, to x], ...] -
    Dalizapa's passage, its outdoor slopes at either end on the same map) has its fog only on those tiles; off them, the
    outdoors' own sky."""
    runs = m.get("fog_tiles")
    if not fog or not runs:
        return fog
    xi, yi = int(x), int(y)
    return fog if any(r == yi and a <= xi <= b for r, a, b in runs) else None


def _pp_enc(town):
    """An Encounter Pass Power working (Black 2's C-Gear, src/world/funfest.py): more or fewer wild Pokemon."""
    from src.world import funfest
    from src.pokemon import field_abilities   # (the lead's Stench / Arena Trap and the like, 12-13)
    from src.world import boosts   # (an Encounter / Stealth boost from any source: src/world/boosts.py)
    if getattr(town, "_picnic", None):   # (no wild Pokemon come up to a picnic: Paldea, 12-15)
        return 0.0
    return boosts.encounter_mult(town.game.story_manager) * field_abilities.rate_mult(town.game, getattr(town, "area_key", None))


class WalkTownState(TownWalkUps, CityState):
    is_walked = True   # (CityState skips the menu's town picture for it)
    HONEY_PACK = dn.DungeonState.HONEY_PACK
    # (the route map's own drawing: your trainer, the Pokemon following you, townsfolk)
    _sprite = dn.DungeonState._sprite
    _sheet_frame = dn.DungeonState._sheet_frame
    _player_img = dn.DungeonState._player_img
    _player_extra = dn.DungeonState._player_extra   # (your own extra sheets: running, the fishing cast; Orange 5.7's Ash)
    _extra_frame = dn.DungeonState._extra_frame
    _pose_start = dn.DungeonState._pose_start
    _pose_img = dn.DungeonState._pose_img
    _follower_img = dn.DungeonState._follower_img
    _icon = dn.DungeonState._icon
    _trainer_scale = dn.DungeonState._trainer_scale
    _jumbo = dn.DungeonState._jumbo
    _figure_img = dn.DungeonState._figure_img
    _stand_in_img = dn.DungeonState._stand_in_img
    _mon_img = dn.DungeonState._mon_img
    _actor_img = dn.DungeonState._actor_img
    _trainer_img = dn.DungeonState._trainer_img
    _item_img = dn.DungeonState._item_img
    # (the Journal's mission under MENU, and the gold marker toward it: as on the route maps, Jordan 11-10)
    _journal_mission = dn.DungeonState._journal_mission
    _journal_rect = dn.DungeonState._journal_rect
    _draw_journal, _draw_mission = dn.DungeonState._draw_journal, dn.DungeonState._draw_mission
    _exit_label = dn.DungeonState._exit_label

    def __init__(self, game):
        super().__init__(game)
        self._sprites = {}
        self.facing, self.anim, self.steps = (0, 1), 0, 0
        self.walk_goal = None
        self.toast, self.toast_timer, self.banner = "", 0, 120
        if game.story_manager.get_current_region() == "PALDEA":   # (a mass outbreak here today: F9 12-12)
            from src.world import paldea_outbreaks
            self.toast = paldea_outbreaks.banner(game, self.area_key)
            self.toast_timer = 240 if self.toast else 0
        self.signs, self.water_exits, self.locked = {}, set(), {}
        mark_story_arrival(game, self.area_key)
        mine = story_map(game, self.area_key)   # (its own map, or the one the story swaps in now: Shamouti in the storm)
        self.own_map = bool(mine)
        self.town_map, self.room = mine, None
        if mine:  # our own map (the way forward: Jordan, 11-06)
            # (back from a screen or a battle begun inside one of its buildings: inside it again)
            was, room = getattr(game, "walk_town_pos", None), getattr(game, "walk_town_room", None)
            if was and room and was[0] == room[0] == self.area_key and room[1] in (mine.get("rooms") or {}):
                self.room = self._room_becomes(room[1])
            elif not (was and was[0] == self.area_key):  # (a place made of rooms, come into from outside: the room whose way out leads back there)
                came = getattr(game.story_manager, "last_area_key", None)
                if came and came not in (mine.get("exits") or {}).values():
                    self.room = next((n for n, r in (mine.get("rooms") or {}).items() if came in (r.get("exits") or {}).values()), None)
            self._from_art(mine["rooms"][self.room] if self.room else mine)
        self._arrive()
        from src.vfx import area_changes   # (the name sign in this region's game's look: Jordan 11-24)
        self.sign = area_changes.arrival(self, self._sign_word, inside=bool(getattr(self, "room", None)))
        if self.sign is not False:
            self.banner = 0

    BIG_MAP = 300   # (tiles a side past which the flat picture waits until it is drawn: map_img)

    @property
    def map_img(self):
        img = self.__dict__.get("_map_img")
        if img is None and "_map_img_make" in self.__dict__:
            img = self.__dict__["_map_img"] = self.__dict__.pop("_map_img_make")()
        return img

    def _map_part(self, need):
        """(picture, its top-left tile) covering need (a Rect of map px) on a map past BIG_MAP drawn flat: a window of the
        map's picture round it with 12 tiles to spare, drawn again when need leaves it (G6 12-11, as DungeonState._floor_part)."""
        pad = 12
        tx0, ty0 = max(0, need.left // TILE), max(0, need.top // TILE)
        tx1, ty1 = min(self.w, need.right // TILE + 1), min(self.h, need.bottom // TILE + 1)
        ch = self.__dict__.get("_map_chunk")
        if ch and ch[1][0] <= tx0 and ch[1][1] <= ty0 and tx1 <= ch[1][2] and ty1 <= ch[1][3]:
            return ch[0], ch[1][:2]
        x0, y0 = max(0, tx0 - pad), max(0, ty0 - pad)
        x1, y1 = min(self.w, max(tx1, tx0 + 1) + pad), min(self.h, max(ty1, ty0 + 1) + pad)
        img = self.__dict__["_map_win"](x0, y0, x1 - x0, y1 - y0)
        self.__dict__["_map_chunk"] = (img, (x0, y0, x1, y1))
        return img, (x0, y0)

    @map_img.setter
    def map_img(self, img):
        self.__dict__["_map_img"] = img
        if img is not None:
            self.__dict__.pop("_map_img_make", None)

    TOWN_PICTURES = 2   # (how many drawn town / room pictures are kept: two, a town and one of its rooms - phones' memory)

    def _from_art(self, m):
        from src.dungeon import art
        grid = m["art"]
        # what stands in the way till you have the move for it, as on the routes: small trees (Cut), cracked rocks (Rock Smash), muddy slopes (the Bicycle)
        self._cleared = _cleared_of(self.game)
        # (a map with "smash_wild": its cracked rocks stay till you break each one by walking into it, and some hide a wild
        #  Pokemon - HGSS's Cianwood, as the routes' dungeon._smash; Johto 11-24)
        self._smash_map = bool(m.get("smash_wild")) and "0" in self._cleared
        _broken = self._smashed_here() if self._smash_map else set()
        for _c in self._cleared:
            if _c == "0" and self._smash_map:
                continue
            grid = [row.replace(_c, ".") for row in grid]
        if _broken:
            grid = ["".join("." if (x, y) in _broken else c for x, c in enumerate(row)) for y, row in enumerate(grid)]
        self.h, self.w = len(grid), len(grid[0])
        self.grid = grid  # (kept for its ledges: hopped over one way, as on the routes)
        kinds = m.get("buildings", {})
        doors = art.doors(grid)
        self.doors, self.exits, self.people = {}, {}, {}
        for (x, y), letter in doors.items():  # (a building's door can be a way out: {"Q": "DIGGLETT_CAVE"})
            target = m.get("exits", {}).get(letter) or (m.get("exits", {}).get("D") if kinds.get(letter) == "gate" else None)
            if target:
                self.exits[(x, y)] = target
            else:
                self.doors[(x, y)] = kinds.get(letter, "house")
        deep = art.SEA_CHARS if m.get("surf", True) else ""  # (a town's water is crossed with Surf, as on the routes (11-18: every town and room, as in the games: Cerulean
        wade = {tuple(t) for t in m.get("wade", [])}   # and Mikan Gyms' pools too); "surf": false walks it. "wade": water tiles walked anyway, Tangelo's to Lapras)
        wet = {tuple(t) for t in m.get("wet", [])}   # ("wet": people standing in the water - a wild Tera Slowbro on its lake, 12-15: their
        #  tile is water under them, surfed over once they are gone)
        self.rows = ["".join("D" if (x, y) in doors else "$" if c == "$" else "/" if c == "/" and m.get("rock_climb") else "o" if (c in deep or (c == "N" and deep and (x, y) in wet)) and (x, y) not in wade else "2" if c == "2" else ("." if c in art.OPEN and (not m.get("walk_on") or c in m["walk_on"]) else "#") for x, c in enumerate(row))
                     for y, row in enumerate(grid)]
        _soil = {(int(t[0]), int(t[1])) for t in (m.get("berry_soil") or [])}
        if _soil:   # (a town's soft soil: plain ground in the flat picture, the soil and its plant drawn over it - _draw_town_soil;
            grid = ["".join("." if (x, y) in _soil else c for x, c in enumerate(row)) for y, row in enumerate(grid)]   # still in
            self.grid = grid                                                                                       # the way: rows)
        self.locked = dict(m.get("locked", {}))  # (a shut door's own words: the Radio Tower with no power)
        # a warp pad (tile 1 with the map's "links" {"x,y": [floor, x, y]}, as on the routes): step on it and you stand on its far pad
        self.links = {tuple(int(v) for v in k.split(",")): (to[1], to[2]) for k, to in (m.get("links") or {}).items()}
        self.room_links = {tuple(int(v) for v in k.split(",")): to[0] for k, to in (m.get("links") or {}).items()
                           if isinstance(to[0], str)}  # (a pad into another room, the same spot there: Lavaridge Gym's sand holes)
        self.stops = {tuple(t) for t in m.get("stops", [])}  # (where a spin tile's slide ends: Viridian Gym's stop tiles)
        self.switches = m.get("switches")  # (floor switches: step on one and every barrier flips: Mauville Gym)
        self.cocoons = dict(m.get("cocoons") or {})  # (Castelia Gym's cocoons, Black 2: walk into one facing a way and its thread carries you on: "x,y,d": [room, x, y, face, condition])
        self.dark = m.get("dark")  # (a dark room: only a circle round you lit, wider with each of its flags: Dewford Gym's trainers)
        # someone standing in the way till the story moves on (the map's "barred", as on the routes: Snowpoint Temple's guard)
        self._bar_list = m.get("barred", [])
        # (ground crossed on a ride, {ride: [[x, y], ...]} - Route 12's rough ground on Mudsdale: rides.active, 12-09)
        self._ride_tiles = {k: {tuple(t) for t in v} for k, v in (m.get("ride_ground") or {}).items()}
        self._edge_to = __import__("src.world.seamless", fromlist=["edges"]).edges(self.game, self.area_key, m)  # (out by this edge tile: in at its partner on the next map, Emerald's own connection)
        self.slide_ice = m.get("slide_ice")  # (its "%" floor is ice you slide across till something stops you; a "smash" bar you slide into breaks: Snowpoint Gym's snowballs, Platinum)
        self._slide = None
        # (12-13, Pokemon White's Icirrus Gym: "flips" {"x,y": {"flag", "lines"}} - step on it and its flag flips (a switch
        #  turning a curve); "slide_turns" [{"at", "turn": {way in: way out}, "fling": {way in: [x, y, way]}, "when"}] - a
        #  slide on that tile turns, or bounces you through the air to x, y (a curve's pocket: White's rides); "leaps" {"x,y,way": [x, y(, way on)]} - onto that ramp going that way and you're flung to x, y (over a
        #  ravine), then slide on that way, or the way given)
        self.flips = dict(m.get("flips") or {})
        self.slide_turns = list(m.get("slide_turns") or [])
        self.leaps = dict(m.get("leaps") or {})
        self.thin_ice = m.get("thin_ice")  # (Sootopolis Gym's: crack every tile of a section and its stairs open; twice, and you fall)
        self.gardens = m.get("gardens")  # (a number garden: step on beds whose numbers make the target - Orre's Agate Gym, src/world/number_garden.py)
        self.gusts = m.get("gusts")  # (timed wind that blows you back: Mistralton Gym's wind tunnel, src/world/gusts.py)
        self.teacup = m.get("teacup")  # (Stow-on-Side Gym's cup ride: sliding downhill, steered, flung by hands - src/world/galar_teacup.py)
        self._tc_t, self._tc_launch, self._tc_cool = 0, None, 0
        self._gust_t, self._gust_slide, self._gust_said = 0, False, None
        self.pits = m.get("pits")  # (a pit round the path: step off it and you fall back to "to", HGSS's Ecruteak Gym: {"chars", "to", "lines"};
                                   #  "by_row": [[y0, y1, x, y], ...] - fall between rows y0-y1, land at x, y: Circhester's fields, Shield)
        self.turnstiles = m.get("turnstiles")  # (Emerald's rotating gates: Fortree Gym's, turned by walking into an arm)
        self.rotators = m.get("rotators")  # (Emerald's rotating tile puzzle: Mossdeep Gym's blocks, turned by its coloured switches)
        self.barred = {tuple(t): bar for bar in m.get("barred", []) if not self._bar_met(bar) and self._bar_here(bar) for t in bar.get("tiles", [])}
        self.barred.update(self._rot_bars())
        self.sign_scenes = {tuple(int(v) for v in k.split(",")): s for k, s in (m.get("sign_scenes") or {}).items()}  # (reading this sign starts a scene)
        self.sign_events = {tuple(int(v) for v in k.split(",")): e for k, e in (m.get("sign_events") or {}).items()}  # (reading this sign runs an event till its flag is set: Cinnabar Gym's quiz machines)
        # a bridge in town has two levels, like a route's: its deck, crossed along its length, and the street under it, crossed along its width
        self.bridge = {(x, y): art.BRIDGES[c] for y, row in enumerate(grid) for x, c in enumerate(row) if c in art.BRIDGES}
        self.deck = True
        names = list(m.get("people", []))
        options = {o.get("text"): o for o in self.area_data.get("explore_options", [])}
        by_sea = set(m.get("surf_exits") or ())   # (a town's own sea letters, as a route's: Paldea's harbours, 12-15)
        for y, row in enumerate(grid):
            for x, c in enumerate(row):
                if (c in art.EXIT_CHARS or c in MORE_EXIT_CHARS or c in by_sea) and c in m.get("exits", {}):   # (MORE: Castelia's many ways out, 11-21)
                    self.exits[(x, y)] = m["exits"][c]
                    if c in "wu" or c in by_sea or art.at_sea(grid, x, y):
                        self.water_exits.add((x, y))
                elif c == "N" and names:
                    who = names.pop(0)  # (a town option by its text, or an option of its own: Oak at the gap)
                    opt = who if isinstance(who, dict) else None if isinstance(who, list) else options.get(who)
                    if isinstance(who, str) and who.startswith("door:"):  # (whoever runs a building from inside it: everything its door would offer; a harbour's sailor and the boats)
                        kind = who[5:]
                        opt = {"any": [o for o in self.area_data.get("explore_options", []) if option_kind(o) == kind]
                               + [dict(o, action="TRAVEL") for o in self.area_data.get("travel_options", []) if o.get("door") == kind]}
                    if isinstance(who, list):  # (someone with several things to say or do, by the story: the first of these options showing now)
                        opt = {"any": [w if isinstance(w, dict) else options[w] for w in who if isinstance(w, dict) or w in options]}
                    if opt:
                        self.people[(x, y)] = opt
        for spot, lines in zip(art.signs(grid), m.get("signs", [])):
            self.signs[spot] = lines
        for (x, y) in self.exits:  # (a way out is walked onto)
            self.rows[y] = self.rows[y][:x] + "." + self.rows[y][x + 1:]
        cache = self.game.__dict__.setdefault("_walk_town_imgs", {})
        _ck = self.area_key + ("|" + self._cleared if self._cleared else "")  # (redrawn once a tree is cut or a rock broken)
        if getattr(self, "_smash_map", False):
            _ck += "|smash:" + ",".join(f"{x}.{y}" for x, y in sorted(self._smashed_here()))
        if getattr(self, "room", None):
            _ck += "|room:" + self.room  # (a room inside one of its buildings: its own picture)
        _ck += _pic_key(m)
        _pic = (m.get("roofs") or {}).get("_picture")
        def _make(_ck=_ck, grid=grid, kinds=kinds, m=m):
            if _ck not in cache:
                while len(cache) >= self.TOWN_PICTURES:   # (the oldest goes: a town and the building you're in stay drawn, so in and back
                    cache.pop(next(iter(cache)))           #  out doesn't redraw the whole town; the Checks branch's C4, 11-24)
                cache[_ck] = art.surface(grid, kinds, TILE, m.get("roofs"), m.get("theme"))
            else:
                cache[_ck] = cache.pop(_ck)   # (now the newest)
            return cache[_ck]
        self.__dict__.pop("_map_win", None)
        self.__dict__["_map_chunk"] = None
        if max(self.w, self.h) > self.BIG_MAP and _ck not in cache:   # (12-07, Paldea's whole-area maps: 512 tiles a side is a
            self.map_img = None                                        #  flat picture of gigabytes; drawn only if the flat
            self.__dict__["_map_img_make"] = _make                     #  view ever needs it - in live 3D it never does)
            _r0 = m.get("roofs") or {}
            def _win(x0, y0, w, h, _g=grid, _b=kinds, _r0=_r0, _t=m.get("theme")):   # (G6 12-11: the flat view draws such a map a window at a
                r = dict(_r0)                                                         #  time, as dungeon.py's routes do - its whole picture, gigabytes,
                if isinstance(r.get("_picture"), dict):                               #  crashed pygame on entering Casseroya with no live 3D: a phone)
                    pc = dict(r["_picture"]); a0 = pc.get("at") or [0, 0]
                    pc["at"] = [a0[0] + x0, a0[1] + y0]; r["_picture"] = pc
                return art.surface([row[x0:x0 + w] for row in _g[y0:y0 + h]], _b, TILE, r or None, _t)
            self.__dict__["_map_win"] = _win
        elif _ck in cache:
            self.map_img = _make()
        else:   # (12-18, Jordan "cut pauses": drawn the first time the flat view asks - in live 3D it never does, and drawing it
            self.map_img = None                       #  took 0.1-0.35 s of a seamless step into a town)
            self.__dict__["_map_img_make"] = _make
        self.overheads = [(o, *art.overhead(o, TILE)) for o in m.get("overheads", [])]
        self._pic_now = art._version_file(_pic) if _pic else None
        # seen as the DS camera sees it (B2W2's towns: src/dungeon/camera3d.py): the ground lifted by height, leaning buildings
        self.cam3d = None
        _c = (m.get("roofs") or {}).get("_cam")
        if _c:
            from src.dungeon import camera3d
            try:
                self.cam3d = camera3d.Cam3D(_c, (m.get("roofs") or {}).get("_objects") or [], TILE, self.w, self.h,
                                             set(art.doors(grid)))
            except (pygame.error, OSError, KeyError, ValueError):
                self.cam3d = None
        self.shadows = bool((m.get("roofs") or {}).get("_shadows"))   # (an oval under everyone's feet, as the DS games)
        self.cameras = m.get("cameras") or []   # (the camera closer or further: the map's "camera_zoom", its "cameras" [{"rect": [x, y, w, h], "zoom"}])
        self.zoom_base = float(m.get("camera_zoom") or 1.0)
        self._npc_init(m)

    def _swap_story_map(self):
        """A flag changed which map the area is walked on (story_map: Lugia's song ends Shamouti's storm): the new one,
        you standing where you were (the same frame), its people and scenes from the start."""
        if not getattr(self, "own_map", False) or getattr(self, "room", None):
            return
        new = story_map(self.game, self.area_key)
        if not isinstance(new, dict) or new is self.town_map:
            return
        keep, face = tuple(self.player), self.facing
        self.town_map = new
        self.__dict__.pop("_guide_parts", None)
        self.game.__dict__.setdefault("_walk_town_imgs", {}).clear()
        self._from_art(new)
        self.player = keep if self._open(keep) else self._nearest_open(keep)
        self.facing = face
        self.anim = 0
        self.anim_from = self.partner = self.partner_from = self.player
        self._mini = None
        self._remember()

    def _refresh_picture(self):
        """A flag changed the picture of the map you're on (the S.S. Anne sails out of the harbour): draw the new one,
        without starting its people and scenes over."""
        from src.dungeon import art
        m = ((self.town_map.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else self.town_map) if getattr(self, "town_map", None) else None
        pic = ((m or {}).get("roofs") or {}).get("_picture")
        if not pic or not (pic.get("until") or pic.get("when")) or art._version_file(pic) == getattr(self, "_pic_now", None):
            return
        self._pic_now = art._version_file(pic)
        _w = next((w for w in (pic.get("when") if isinstance(pic.get("when"), list) else [pic.get("when") or {}])
                   if w.get("f") == self._pic_now and w.get("play")), None)
        if _w:   # (and the live scene plays the change through on its way there: Cianwood Gym's winch lifting the pipe as the
            self._pic_play = (list(_w["play"]), pygame.time.get_ticks(), float(_w.get("secs") or 2.0) * 1000)   # waterfall stops, 11-23)
        self.map_img = art.surface(self.grid, m.get("buildings", {}), TILE, m.get("roofs"), m.get("theme"))
        self.overheads = [(o, *art.overhead(o, TILE)) for o in m.get("overheads", [])]

    # ---------------------------------------------------------------- people who move (src/dungeon/npc.py)
    def _npc_init(self, m):
        """Each person's way of moving (the map's "moves", by their spot) and the map's story scenes."""
        from src.dungeon import npc
        moves = self._add_partners(m)
        self.motions = {home: npc.Motion(home, npc.spec_at(moves, home), seed=self.area_key) for home in self.people}
        self.scenes = npc.Scenes(m.get("scenes"), self)
        self._scene_lock = False
        # (an arrival event a scene acts out in its place: Norman outside the Gym instead of the old text)
        self._scene_instead = {s["instead_of"] for s in self.scenes.list if s.get("instead_of") and self.scenes.pending(s)}
        if self.area_key == "TURFFIELD" and getattr(self, "room", None) == "gym":   # (Turffield Gym's Wooloo herding: its frame step, src/world/galar_wooloo.py, 12-10)
            from src.world import galar_wooloo as _gw
            _gw.start(self)

    def _add_partners(self, m):
        """The important people's partner Pokemon (src/world/partners.py: Gym Leaders, the League, rivals, villain
        bosses and admins - their ace), each on a free tile beside them, following them (a "trail" move). The map's moves
        with theirs added. A person the map already gives a Pokemon to follow (Lance's Dragonite) keeps that one."""
        from src.world import partners
        moves = dict(m.get("moves") or {})
        followed = {str(s.get("who") or "").strip() for s in moves.values() if isinstance(s, dict) and s.get("m") == "trail"}
        taken = set(self.people) | set(self.doors) | set(self.signs) | set(self.exits)
        grid = getattr(self, "grid", None) or self.rows
        for home, opt in list(self.people.items()):
            if not isinstance(opt, dict) or opt.get("_partner_of") is not None:
                continue
            who = opt
            if opt.get("any"):   # (a spot several people share by the story or the day: the one standing there now - Platinum's
                now = next((o for o in opt["any"] if isinstance(o, dict) and self._shown(o)), None)   # Battleground, Sinnoh 11-24 -
                if now is not None:                                                                  # with any of their own options
                    who = {"any": [o for o in opt["any"] if isinstance(o, dict) and o.get("text") == now.get("text")]}   # that battles)
            text = who.get("text") or next((o.get("text") for o in who.get("any") or [] if isinstance(o, dict)), None)
            if not text or str(text).strip() in followed:
                continue
            got = partners.partner_for(self.game, self.area_data, who)
            if not got:
                continue
            species, owner = got
            _free = lambda t: (0 <= t[0] < self.w and 0 <= t[1] < self.h and self.rows[t[1]][t[0]] == "."
                               and grid[t[1]][t[0]] not in "_()" and t not in taken and t not in self.people)
            _me = getattr(self, "player", None)
            _ground = lambda t: (0 <= t[0] < self.w and 0 <= t[1] < self.h and (self.rows[t[1]][t[0]] == "." or t in self.exits))
            spot = partners.pick_spot(home, _free, _me, _ground)   # (always: never the owner's last open side - after a battle the room is
                                                          #  rebuilt before you're placed, and Erika's Vileplume took her one side; Kanto 11-24)
            if spot is None:
                continue
            taken.add(spot)
            self.people[spot] = {"text": species, "_partner_of": home, "action": "EVENT",
                                 "event": {"lines": partners.line(owner, species)}}
            moves[f"{spot[0]},{spot[1]}"] = {"m": "trail", "who": text}
        return moves

    def _home_at(self, spot):
        """The spot a person was placed on (their key in self.people), from where they stand now."""
        for home, mo in getattr(self, "motions", {}).items():
            if mo.pos == tuple(spot) and not mo.gone:
                return home
        return tuple(spot)

    def _npc_free(self, t, mover=None):
        """Can someone step onto t now: plain open ground, nobody there or arriving, not you, not a door, sign or way out."""
        x, y = t
        if not (0 <= x < self.w and 0 <= y < self.h) or self.rows[y][x] != "." or t in self.exits or t in self.doors or t in self.signs \
                or t in getattr(self, "barred", {}) or (getattr(self, "grid", None) and self.grid[y][x] in "_()"):
            return False
        if t == tuple(self.player) or (self.anim > 0 and t == tuple(self.anim_from)) or t == tuple(getattr(self, "partner", ())):
            return False
        shown = getattr(self, "_shown_homes", None)   # (someone not here yet doesn't stand in the way: Oak before he walks into his Lab)
        return not any(o is not mover and not o.gone and t in (o.pos, o.frm) and (shown is None or h in shown) for h, o in self.motions.items())

    def _npc_tick(self):
        for _fn in list((getattr(self, "_tickers", None) or {}).values()):   # (a region mechanic's frame step: src/world/<module>,
            _fn(self)                                                        #  Veilstone Gym's sliding bags, 11-24)
        self._bar_tick = getattr(self, "_bar_tick", 0) + 1
        if self._bar_tick % 20 == 0 and not self._busy() and getattr(self, "_bar_list", None):   # (a gift or a battle moved the story on:
            self.barred = {tuple(t): bar for bar in self._bar_list if not self._bar_met(bar) and self._bar_here(bar) for t in bar.get("tiles", [])}   # the Amber gone from its case)
            self.barred.update(self._rot_bars())
            self._refresh_picture()   # (and its picture: a quiz machine answered, a Cinnabar Gym gate drawn open)
        motions = getattr(self, "motions", None) or {}   # (a room with nobody in it still plays its scenes: Black 2's Battle Subway
        if motions:                                       #  car, empty till each Trainer walks in by an "enter" scene; Unova 11-23)
            self._shown_homes = {h for h, o in self.people.items() if self._shown(o)}
        shown = set(self._people()) if motions else set()
        _leads = None
        for home, mo in motions.items():
            if mo.kind == "trail":   # (a Pokemon at its trainer's heels, at their side when they stop: npc.trail)
                if _leads is None:
                    _leads = {(o.get("text") if isinstance(o, dict) else o): self.motions.get(h) for h, o in self.people.items()}
                from src.dungeon import npc as _npc
                _npc.trail(mo, _leads.get(mo.leader), lambda t, mo=mo: self._npc_free(t, mo))
                continue
            if mo.pos in shown or mo.moving() or mo.path:
                mo.tick(lambda t, mo=mo: self._npc_free(t, mo))
        if getattr(self, "scenes", None) is None:
            return
        self.scenes.sweep()
        if self.scenes.busy():
            self.scenes.tick()
        elif self.anim == 0 and not self._busy():
            self.scenes.check()

    # (the scene runner's host: src/dungeon/npc.py Scenes)
    def npc_person(self, who):
        for home, opt in self.people.items():
            texts = [o.get("text") for o in opt.get("any", [opt])]
            if who in texts and self._shown(opt):
                return self.motions.get(home)
        return None

    def npc_music(self, kind):
        """A scene's own music (a music kind: "oak"), or None: this place's own again (src/dungeon/npc.py "music")."""
        mu = getattr(self.game, "music", None)
        if mu is None:
            return
        if kind:
            mu.play(kind, force=True)
        else:
            mu.for_state(self)

    def npc_cue(self):
        """A story scene starts: the alert chime (src/dungeon/npc.py Scenes.start)."""
        snd = getattr(self.game.assets, "alert_sfx", None)
        if snd:
            snd.play()

    def npc_player(self):
        return tuple(self.player)

    def npc_passable(self, t, m):
        return self._npc_free(t, m)

    def npc_shown(self, scene):
        return self._shown(scene)

    def npc_flag(self, name):
        self.game.story_manager.story_flags[name] = True
        self._swap_story_map()
        self._refresh_picture()
        # (a scene that moves the story on: stand-ins come and go at once, the Shroomish back beside its girl)
        self.barred = {tuple(t): bar for bar in getattr(self, "_bar_list", []) if not self._bar_met(bar) and self._bar_here(bar) for t in bar.get("tiles", [])}
        self.barred.update(self._rot_bars())

    def npc_flagged(self, name):
        return bool(self.game.story_manager.story_flags.get(name))

    def npc_say(self, lines, then):
        from src.states.overworld.common import _fill_names

        def done():
            self.end_npc_interaction()
            then()
        self.show_message([_fill_names(self.game, line) for line in lines], callback=done)

    def npc_run(self, who):
        home = next((h for h, o in self.people.items() if who in [p.get("text") for p in o.get("any", [o])]), None)
        if home is not None and home in self.motions:
            self._talk(self.motions[home].pos)

    def npc_push(self, dx, dy):
        self._scene_lock = False
        self.walk_goal = None
        self.step(dx, dy)

    def npc_event(self, key, then):
        from src.states.overworld.common import _run_story_event
        shown = []

        def show(lines):
            shown.append(1)
            self.npc_say(lines, then)
        _run_story_event(self, key, self._check_menu_condition, show)
        if not shown:  # (a battle or a scene of its own began instead: the scene carries on once you're back)
            then()

    def npc_heal(self):
        for p in self.game.story_manager.player_team:
            if p:
                p.heal_full()
        if getattr(self.game.assets, "heal_sfx", None):
            self.game.assets.heal_sfx.play()

    def npc_sheet(self, token):
        return dn.scene_sheet(self.game, token)

    def npc_follow(self, t):
        t = tuple(t)
        if abs(t[0] - self.player[0]) + abs(t[1] - self.player[1]) != 1:
            return
        self.facing = (t[0] - self.player[0], t[1] - self.player[1])
        self.anim_from, self.anim = self.player, STEP
        self.rui_from, self.rui = getattr(self, "rui", self.partner), self.partner   # (Orre: Rui, a step behind your Pokemon)
        self._trail_step()
        self.partner_from, self.partner = self.partner, _follow_gap.next_partner(self, self.player)
        self.player = t
        self._remember()

    def npc_glide(self, me, stops, g):
        """A scene's glide (src/world/scene_glide.py): only in the live 3D view; the frames it takes, else 0."""
        try:
            if not self._live():
                return 0
        except Exception:
            return 0
        from src.world import scene_glide as _sg
        self._glide = None
        _sc = self._live()[0]
        return _sg.start(self, me, stops, g, self._live_height, lambda x, y: max(_sc.surfaces(x, y), default=None))

    def npc_glide_at(self, t):
        if getattr(self, "_glide", None):
            from src.world import scene_glide as _sg
            self._glide["t"] = t
            self.facing = _sg.way(self._glide)

    def npc_glide_end(self):
        gl = getattr(self, "_glide", None)
        if not gl:
            return
        self._glide = None
        t = (int(round(gl["pts"][-1][0])), int(round(gl["pts"][-1][1])))
        self.player = self.anim_from = self.partner = self.partner_from = t
        self.anim = 0
        self._remember()

    def npc_lock(self, on):
        self._scene_lock = on
        if on:
            self.walk_goal = None
        else:
            if getattr(self, "_cam_focus", None):
                self._cam_ease_until = pygame.time.get_ticks() + 1500   # (gliding back to you)
            self._cam_focus = None   # (the scene's over: the view back on you)
            self._scene_zoom = None
            if hasattr(self, "_own_img"):   # (and the map drawn as it is again)
                self.npc_picture(None)

    def npc_ground(self, t):
        """The map's character at a tile (what a scene's walker or swimmer may cross: npc.route), None off the map."""
        x, y = t
        return self.grid[y][x] if 0 <= y < len(self.grid) and 0 <= x < len(self.grid[0]) else None

    def npc_look(self, t):
        """A scene moves the view to a tile (None: back to you)."""
        self._cam_ease_until = pygame.time.get_ticks() + 1500
        self._cam_focus = tuple(t) if t else None

    def npc_picture(self, name):
        """A scene draws the map with another picture of it (oi_ground/<name>.png and oi_top/<name>.png), None: its own again."""
        from src.dungeon import art
        m = ((self.town_map.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else self.town_map) or {}
        if not hasattr(self, "_own_img"):
            self._own_img = (self.map_img, self.overheads)
        if not name:
            self.map_img, self.overheads = self.__dict__.pop("_own_img")
            return
        roofs = dict(m.get("roofs") or {})
        pic = dict(roofs.get("_picture") or {})
        pic = {"f": f"oi_ground/{name}.png", "at": pic.get("at", [0, 0])}
        roofs["_picture"] = pic
        self.map_img = art.surface(self.grid, m.get("buildings", {}), TILE, roofs, m.get("theme"))
        tops = [dict({k: v for k, v in o.items() if k not in ("when", "until", "by_version")}, f=f"oi_top/{name}.png") if o.get("kind") == "picture" else o
                for o in m.get("overheads", [])]
        self.overheads = [(o, *art.overhead(o, TILE)) for o in tops]

    def npc_open(self, t):
        return 0 <= t[0] < self.w and 0 <= t[1] < self.h and self.rows[t[1]][t[0]] == "." and t not in self.signs

    def npc_face_player(self, spot):
        self.facing = (max(-1, min(1, spot[0] - self.player[0])), max(-1, min(1, spot[1] - self.player[1])))

    def npc_edge(self, m):
        edge = [(x, y) for (x, y) in self.exits if not (x, y) in self.water_exits]
        return min(edge, key=lambda t: abs(t[0] - m.pos[0]) + abs(t[1] - m.pos[1]), default=None)

    def _may_skate(self):
        """Roller Skates on (Kalos, dn.skating): on foot, not surfing, not following someone in a scene."""
        if not dn.skating(self.game) or getattr(self, "_scene_lock", False):
            return False
        x, y = self.player
        return not (0 <= y < self.h and 0 <= x < self.w and self.rows[y][x] == "o")

    def _may_run(self):
        """Running (Shift held) on foot: not surfing, not following someone in a scene."""
        if not dn.running() or getattr(self, "_scene_lock", False):
            return False
        x, y = self.player
        return not (0 <= y < self.h and 0 <= x < self.w and self.rows[y][x] == "o")

    def _town_soil_imgs(self):
        """[((x, y), soil picture or None, plant picture or None)] for this town's soft soil (outdoors only): the routes' pictures
        (dungeon._berry_img - dry or damp soil, the plant at its stage)."""
        if getattr(self, "room", None) or not getattr(self, "town_map", None) or not self.town_map.get("berry_soil"):
            return []
        from src.world import berries
        story, out = self.game.story_manager, []
        for x, y, first in self.town_map["berry_soil"]:
            rec = berries.record(story, self.area_key, (int(x), int(y)), first)
            _soil, plant = dn.DungeonState._berry_img(self, rec, berries.stage(rec))
            if _soil is None:   # (dry: the routes' maps draw their own, a town's flat picture doesn't)
                cache = self.__dict__.setdefault("_berry_imgs", {})
                if "_dry" not in cache:
                    try:
                        cache["_dry"] = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "berries", "_dry.png")).convert_alpha()
                    except (pygame.error, FileNotFoundError):
                        cache["_dry"] = None
                _soil = cache["_dry"]
            out.append(((int(x), int(y)), _soil, plant))
        return out

    def _draw_town_soil(self, screen, at):
        """The flat view's soft soil: the soil (dry, or damp once watered) and the plant at its stage, as on the routes."""
        for t, soil, plant in self._town_soil_imgs():
            r = at(t)
            if soil is not None:
                screen.blit(pygame.transform.scale(soil, (r.w, r.h)), r)
            if plant is not None:
                k = r.w / plant.get_width()
                p2 = pygame.transform.scale(plant, (r.w, int(plant.get_height() * k)))
                screen.blit(p2, p2.get_rect(midbottom=(r.centerx, r.bottom - 2)))

    def _town_soil(self, t):
        """A town's own soft soil (town map "berry_soil" [[x, y, first Berry]...], outdoors only; Platinum's patches in
        Floaroma, Solaceon, Pastoria, Eterna, the Fight Area and the Resort Area - Sinnoh G3, 12-13): the routes' soil
        (dungeon._soil_patch, src/world/berries.py) - pick, water, plant. Returns True when t was a patch."""
        if getattr(self, "room", None) or not getattr(self, "town_map", None):
            return False
        first = next((b for x, y, b in self.town_map.get("berry_soil") or [] if (int(x), int(y)) == tuple(t)), None)
        if first is None:
            return False
        from src.world import berries
        story = self.game.story_manager
        lines, empty = berries.touch(story, self.area_key, tuple(t), first)
        if not empty:
            self.show_message(lines)
            return True
        if not berries.plantable(story):
            self.show_message(lines + ["You could plant a Berry here, if you had one."])
            return True

        def ask():
            from src.states.berry_patch import PlantBerryState
            self.end_npc_interaction()
            self.game.change_state(PlantBerryState(self.game, self, lambda b: self.show_message(berries.plant(story, self.area_key, tuple(t), b))))
        self.show_message(lines + ["Plant a Berry here?"], ask)
        return True

    def _trash_can(self, t):
        """A room's "trashcans" {"cans": [[x, y]...] in rows of "cols", "first": flag, "open": flag} (FireRed's Vermilion
        Gym): two switches hide in the cans, the second always beside the first (left, right, up or down in the grid).
        Find the first and one lock opens; the second next opens the door; a wrong can after the first resets both and
        hides the switches somewhere new. Returns True when t was a can."""
        tc = (((self.town_map or {}).get("rooms") or {}).get(getattr(self, "room", None)) or {}).get("trashcans") if getattr(self, "town_map", None) else None
        if not tc or [t[0], t[1]] not in tc["cans"]:
            return False
        import random
        story = self.game.story_manager
        flags = story.story_flags
        cans, cols = [tuple(c) for c in tc["cans"]], int(tc.get("cols", 5))
        i = cans.index(tuple(t))

        def hide():
            first = random.randrange(len(cans))
            r, c = divmod(first, cols)
            near = [rr * cols + cc for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                    if 0 <= cc < cols and 0 <= rr * cols + cc < len(cans) and 0 <= rr]
            flags[tc["first"] + "_where"] = [first, random.choice(near)]
        if flags.get(tc["open"]):
            self.show_message(["Nope, there's only trash in here."])
            return True
        if not flags.get(tc["first"] + "_where"):
            hide()
        first, second = flags[tc["first"] + "_where"]
        if not flags.get(tc["first"]):
            self._can_first, self._cans_tried = (i, set()) if i == first else (None, getattr(self, "_cans_tried", set()) | {i})  # (for the Journal's marker: which cans you've looked in)
            if i == first:
                flags[tc["first"]] = True
                self._from_art(self.town_map["rooms"][self.room])
                self.show_message(["Hey! There's a switch under the trash!", "Click! The first electric lock opened!"])
            else:
                self.show_message(["Nope, there's only trash in here."])
            return True
        if i == second:
            flags[tc["open"]] = True
            self._from_art(self.town_map["rooms"][self.room])
            self.show_message(["There's another switch under the trash!", "Click! The second electric lock opened! The door to the Leader is open!"])
        else:
            flags.pop(tc["first"], None)
            self._can_first, self._cans_tried = None, set()
            hide()
            self._from_art(self.town_map["rooms"][self.room])
            self.show_message(["Nope, there's only trash in here.", "Hey! The electric locks were reset!"])
        return True

    def _town_hidden(self, t):
        """An item hidden in town (the map's or room's "hidden" {"x,y": item}: the game's own hidden items, as on the
        routes): found by stepping on its spot, or walking into it where it's solid (or into whoever stands on it). Once each.
        "hidden_when" {"x,y": conditions}: not there to find till they are met (Viridian Gym's Macho Brace, once Giovanni is beaten)."""
        from src.world import daily_hidden
        here = self._hidden_now()
        item = here.get(f"{t[0]},{t[1]}")
        story = self.game.story_manager
        flag = f"hidden_{self.area_key}_{getattr(self, 'room', None) or ''}_{t[0]}_{t[1]}"
        if not item or daily_hidden.found(story, flag):
            return False
        item = daily_hidden.today(story, here, flag, item)   # (Paldea: new ones each day; F9 12-12)
        daily_hidden.mark(story, flag)
        if item == "POKE_BALLS":   # (Poke Balls are the one ball count)
            story.balls_left = getattr(story, "balls_left", 0) + 1
        else:
            story.add_item(item)
        from src.pokemon import forms as _forms
        self.walk_goal = None
        self.show_message([f"Something was hidden here... You found a {_forms.item_label(item).upper()}!"])
        return True

    def _hidden_now(self):
        """This map's (or room's) hidden items that are there to find now: {"x,y": item}."""
        m = ((self.town_map.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else self.town_map) if getattr(self, "town_map", None) else None
        when = (m or {}).get("hidden_when") or {}
        return {k: v for k, v in ((m or {}).get("hidden") or {}).items() if k not in when or self._check_menu_condition(when[k])}

    def _itemfinder(self, here):
        """With the Itemfinder, a hidden item on screen makes it beep (once each visit)."""
        from src.world import itemfinder
        heard = self.__dict__.setdefault("_heard", {}).setdefault(getattr(self, "room", None) or "", set())
        line = itemfinder.beep(self.game.story_manager, self._hidden_now(), here,
                               lambda x, y: f"hidden_{self.area_key}_{getattr(self, 'room', None) or ''}_{x}_{y}", heard)
        if line:
            self.flash(line, 150)

    def npc_room(self, room, x, y):
        """A scene ends with you inside one of the town's rooms, standing at (x, y) (Oak walks you into his Lab)."""
        if room not in ((getattr(self, "town_map", None) or {}).get("rooms") or {}):
            return
        self._go(room, "")
        self.player, self.facing = (x, y), (0, -1)
        self.anim = 0
        self.anim_from = self.partner = self.partner_from = self.player
        self._remember()

    # ---------------------------------------------------------------- the map
    def _options(self):
        """The town's EXPLORE options shown right now (their conditions met), as the menu would list them."""
        from src.states.overworld.pokecenter import center_entrance, combined_center
        options = self.area_data.get("explore_options", [])
        if combined_center(self.game):
            options = center_entrance(options)
        return [o for o in options if self._shown(o)]

    def _bar_here(self, bar):
        """A stand-in that only turns up once the story says so ("when": its conditions, as an option's): the Shroomish back with its girl."""
        return not bar.get("when") or self._shown(bar["when"])

    def _bar_met(self, bar):
        story = self.game.story_manager
        if bar.get("until_any"):  # (gone once any of these is true: the Museum queue, once you've seen Dock or cleared the Museum)
            return any(self._shown(u) for u in bar["until_any"])
        if bar.get("item"):
            return story.inventory.get(bar["item"], 0) > 0
        if bar.get("until"):
            u = bar["until"]
            if u.get("area_cleared"):
                pool = (self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(u["area_cleared"]) or {}).get("trainer_pool") or []
                if len(story.defeated_trainers.get(u["area_cleared"], set())) < len(pool):
                    return False
            return self._shown(u)
        return bool(story.story_flags.get(bar.get("flag")))

    def _shown(self, opt):
        if opt.get("_partner_of") is not None:   # (a partner Pokemon: there while its trainer is)
            lead = self.people.get(opt["_partner_of"])
            return lead is not None and self._shown(lead)
        if "any" in opt:
            return any(self._shown(o) for o in opt["any"])
        story = self.game.story_manager
        fc = opt.get("flag_condition")
        if fc:
            parts = fc.split()
            if len(parts) == 2 and parts[0] == "not" and story.story_flags.get(parts[1]):
                return False
            if len(parts) == 1 and not story.story_flags.get(parts[0]):
                return False
        if opt.get("item_condition") and not __import__("src.world.hms", fromlist=["field"]).field(story, opt["item_condition"]):   # (an HM: Kanto asks for its badge too)
            return False
        return not opt.get("condition") or self._check_menu_condition(opt["condition"])

    def _landings(self):
        """This map's or room's "landings": tiles you reach only by a scene's ride (Nimbasa's roller coaster platforms,
        Unova 11-23) or a fall - places you can stand on that need no walk out."""
        tm = self.town_map if isinstance(getattr(self, "town_map", None), dict) else {}
        m = (tm.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else tm
        stairs = {tuple(int(v) for v in k.split(",")[:2]) for k, c in ((m or {}).get("cocoons") or {}).items() if len(c) > 5 and c[5]}
        return stairs | {tuple(t) for t in ((m or {}).get("landings") or [])}   # (and the past Elite Four's winding stairs: their arenas)

    def _reaches_out(self, start):
        """True when a way out (an exit or a door) can be walked to from start - or one of the room's landings (a platform
        a ride brought you to: back there after a battle, not at the entrance, Unova 11-23)."""
        seen, todo = {start}, [start]
        goals = self._landings()
        if start in goals:
            return True
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in self.exits or q in self.doors or q in goals:
                    return True
                if q not in seen and self._open(q):
                    seen.add(q)
                    todo.append(q)
        return False

    def _arrive(self):
        """Where you stand: as you left it (back from a building or a battle), else at the edge you came
        in by, else outside the Pokemon Center (or in the middle)."""
        story = self.game.story_manager
        was = getattr(self.game, "walk_town_pos", None)
        if was and was[0] != self.area_key:
            self.game.spot_loaded = None
        landing, self.game.fly_landing = getattr(self.game, "fly_landing", None), None   # (Fly, Orange 11-17: down outside the Center's door)
        fly_door = next((t for t, k in self.doors.items() if k == "center"), None) if landing == self.area_key else None
        if fly_door:   # (every region, 11-18: Fly lands you outside the Center)
            spot = (fly_door[0], fly_door[1] + 1)
            self.player, self.facing = (spot if self._open(spot) else self._nearest_open(spot)), (0, 1)
        elif was and was[0] == self.area_key and self._open(was[1]) and (not self.room or not self.exits or self._reaches_out(tuple(was[1]))):
            self.player, self.facing = tuple(was[1]), tuple(was[2])
        elif was and was[0] == self.area_key and self.room and self.exits:   # (saved shut in a room's pocket, 11-21: Castelia's
            t = min(self.exits, key=lambda m: (self.exits[m] != "ROOM:MAIN", m[1] * -1))   # Center behind the Mart counter):
            self.player = next(((t[0] + dx, t[1] + dy) for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0))   # just inside its way out
                                if self._open((t[0] + dx, t[1] + dy)) and (t[0] + dx, t[1] + dy) not in self.exits), t)
            self.facing = (0, -1)
        elif was and was[0] == self.area_key and not self.room and getattr(self.game, "spot_loaded", None) == self.area_key:
            self.player, self.facing = self._nearest_open(was[1]), tuple(was[2])   # (a save on a tile that is sea now: the nearest ground; 12-15)
        else:
            came = getattr(story, "last_area_key", None)  # (a loaded save hasn't come from anywhere)
            edge = [t for t, target in self.exits.items() if target == came]
            if edge:
                land = [t for t in edge if t not in self.water_exits]  # (a place entered by land and by sea: by land, unless you came in at a matching tile)
                t = (land or edge)[len(land or edge) // 2]
                used = getattr(self.game, "walk_town_exit", None)  # (several ways between two places: in by the matching one: Mauville's four staircases)
                if used and used[0] == came and used[2] == len(edge):
                    t = edge[used[1]]
                at_edge = getattr(self.game, "arrive_edge", None)  # (out by an edge tile there: in at its own partner here)
                self.game.arrive_edge = None
                if at_edge and at_edge[0] == came and at_edge[1] == self.area_key:  # (its partner, or the nearest of these to it)
                    p2 = tuple(at_edge[2])
                    t = min(edge, key=lambda e: abs(e[0] - p2[0]) + abs(e[1] - p2[1]))
                self.game.walk_town_exit = None
                _in = lambda e: [(e[0] + dx, e[1] + dy, dx, dy) for dx, dy in DIRS if self._open((e[0] + dx, e[1] + dy))
                                 and (e[0] + dx, e[1] + dy) not in self.exits]
                if not _in(t):   # (an end tile of a wide way out with no way in beside it: the nearest that has one; Goldenrod from Route 34, 11-22)
                    t = min(edge, key=lambda e: (not _in(e), abs(e[0] - t[0]) + abs(e[1] - t[1])))
                _out = _in(t)
                _out.sort(key=lambda o: self._open((t[0] - o[2], t[1] - o[3])))   # (out the way the door faces: away from its building. A gatehouse's side door, Saffron's)
                inward = (_out[0][0], _out[0][1]) if _out else t
                self.player = inward
                self.facing = (inward[0] - t[0], inward[1] - t[1]) if inward != t else (0, 1)
            else:
                via = next((o.get("door") for o in self.area_data.get("travel_options", []) if o.get("door")
                            and (o.get("target_area") or o.get("target")) == came), None)  # (back from a place you reach through a door here: at that door: the Reception Gate's great door)
                if via is None and came:   # (no way back from here - a one-way crossing, FireRed's Seagallop from Cinnabar to One
                    _there = (self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(came) or {})   # Island: at the kind of door
                    via = next((o.get("door") for o in _there.get("travel_options", []) if o.get("door")   # you set off by there,
                                and (o.get("target_area") or o.get("target")) == self.area_key), None)   # its harbour; Kanto 11-23)
                own = [t for t, k in self.doors.items() if came and (k == via or k.upper().replace(" ", "_") in came)]
                own = sorted(own, key=lambda t: (self.doors[t] != via, -t[1]))
                door = (own[0] if own else None) or next((t for t, k in self.doors.items() if k == "center"), None) or \
                    next((t for t, k in self.doors.items() if k == "home"), None)  # (out of a building that's an area of its own, the Game Corner: at its own door)
                spot = (door[0], door[1] + 1) if door else (self.w // 2, self.h // 2)
                self.player = spot if self._open(spot) else self._nearest_open(spot)
                self.facing = (0, 1)
        self.anim_from = self.partner = self.partner_from = self.player
        self._remember()

    def _people(self):
        """The people standing about now (each option's conditions met)."""
        mos = getattr(self, "motions", {})
        out = {}
        for spot, opt in self.people.items():
            if not self._shown(opt) or (spot in mos and mos[spot].gone):
                continue
            out[mos[spot].pos if spot in mos else spot] = next(o for o in opt["any"] if self._shown(o)) if "any" in opt else opt
        return out

    def _open(self, t, people=None):
        """people: the _people() of now, when many tiles are asked at once (12-07: the whole map's tiles on arrival)."""
        x, y = t
        if getattr(self, "_picnic", None) and __import__("src.world.paldea_picnic", fromlist=["blocks"]).blocks(self, t):   # (12-15)
            return False
        return 0 <= x < self.w and 0 <= y < self.h and (self.rows[y][x] == "." or tuple(t) in self.exits or (self.rows[y][x] == "$" and self._has_waterfall()) or (self.rows[y][x] == "/" and self._has("HM_ROCK_CLIMB"))
                                                       or (self.rows[y][x] == "o" and self._has("HM_SURF")) or (self.rows[y][x] == "2" and self._has("HM_CUT")))             and tuple(t) not in (self._people() if people is None else people) and tuple(t) not in getattr(self, "barred", {})

    def _has(self, item):
        from src.world.hms import usable
        return usable(self.game.story_manager, item)

    def _has_waterfall(self):
        from src.world.hms import field
        return field(self.game.story_manager, "HM_WATERFALL")   # (Kanto: with the Volcano Badge, FireRed's rule)

    def _nearest_open(self, t):
        best = min(((x, y) for y in range(self.h) for x in range(self.w) if self._open((x, y)) and (x, y) not in self.exits),
                   key=lambda c: abs(c[0] - t[0]) + abs(c[1] - t[1]), default=(0, 0))
        return best

    def _remember(self):
        self.game.walk_town_pos = (self.area_key, self.player, self.facing)
        self.game.walk_town_room = (self.area_key, self.room) if getattr(self, "room", None) else None
        self.game.last_spot = {"area": self.area_key, "kind": "town", "room": getattr(self, "room", None),   # (for the save file:
                               "x": int(self.player[0]), "y": int(self.player[1]), "face": list(self.facing)}   #  Continue puts you back; 11-20)

    # ---------------------------------------------------------------- rooms (Jordan, 11-11: the insides of a town's buildings, walked)
    # A town map's "rooms" {name: a map of its own (art, people, signs, theme "room")} and "inside" {"x,y" of a door: room name}.
    # A room's ways out lead "OUT:x,y" (back outside, below that door) or "ROOM:name" (stairs to another room). The town's
    # options are the same inside: the people standing in a room are its options (the nurse: Heal; the clerk: Shop).
    def _room_for(self, door):
        if getattr(self, "room", None) or not getattr(self, "town_map", None):
            return None
        return (self.town_map.get("inside") or {}).get("%d,%d" % tuple(door))

    def _room_becomes(self, room):
        """room, or the room it "becomes" while that one's condition holds: a Gym that differs by version (Galar's Stow-on-Side
        and Circhester - Bea's and Gordie's halls on a Sword save, Jordan 12-06), whose events still name the plain room."""
        _alt = ((self.town_map.get("rooms") or {}).get(room) or {}).get("becomes") if room else None
        if _alt and _alt.get("room") in (self.town_map.get("rooms") or {}) and self._shown({"condition": list(_alt.get("condition") or [])}):
            return _alt["room"]
        return room

    def _go(self, room, came):
        """Into a room (or back out to the town: room None), arriving by the way out there that leads back to came."""
        if room is None and getattr(self, "room", None):   # (out of a building the story map is entered by: the festival house)
            mark_story_arrival(self.game, self.area_key, room=self.room)
            new = story_map(self.game, self.area_key)
            if isinstance(new, dict) and new is not self.town_map:
                self.town_map = new
                self.game.__dict__.setdefault("_walk_town_imgs", {}).clear()
        room = self._room_becomes(room)
        _was = getattr(self, "room", None)   # (where you came from: a door brings you to the room's own way back there)
        self.room = room
        _dyn = ((self.town_map.get("rooms") or {}).get(room) or {}).get("dynamic_exit") if room else None
        if _dyn and str(came).startswith("ROOM:"):   # (into a lift car: its doors are on the floor you came from, till it rides)
            self.game.story_manager.story_flags[_dyn["flag"]] = came[5:]
        self.signs, self.water_exits = {}, set()
        self._mini = None
        self.walk_goal = None
        self._ice_cracked = set()  # (the ice is whole again each time you come in)
        self._from_art(self.town_map["rooms"][room] if room else self.town_map)
        if room is None and str(came).startswith("ROOM:") and came not in self.exits.values():   # (out of a building whose
            _door = next((k for k, v in (self.town_map.get("inside") or {}).items() if v == came[5:]), None)   # way out says the
            if _door:   # map but which is walked into by its door: out at that door, not the map's bottom (Castelia's Center, 11-21)
                came = "OUT:" + _door
        if room is None and came.startswith("OUT:"):  # back outside: below the door you went in by
            x, y = (int(v) for v in came.split(":", 1)[1].split(","))
            spot = (x, y + 1)
            back = not self._open(spot) and self._open((x, y - 1))  # (a back door, on the far side of its building: out above it: Fuchsia's fishing house)
            if back:
                spot = (x, y - 1)
            self.player = spot if self._open(spot) else self._nearest_open(spot)
            self.facing = (0, -1) if back else (0, 1)
        else:
            came = ((self.town_map["rooms"][room] if room else self.town_map).get("arrive_as") or {}).get(came, came)   # (out of a lift car
            mats = [t for t, target in self.exits.items() if target == came]   #  that rode up: at the floor's own lift door, Kumquat's)
            if not mats and room and str(came).startswith("OUT:"):   # (in by a door: at the room's way back out, wherever it is in the
                mats = [t for t, target in self.exits.items() if target == "ROOM:" + (_was or "MAIN")]   # grid, 11-21: Castelia's Center
                if not mats:   # (a way out marked a tile or two off its door, 38 rooms + Floccesy's Center: the one nearest the door)
                    _dx, _dy = (int(v) for v in str(came)[4:].split(","))
                    _outs = {}
                    for t, target in self.exits.items():
                        if str(target).startswith("OUT:"):
                            ox, oy = (int(v) for v in target[4:].split(","))
                            _outs.setdefault(abs(ox - _dx) + abs(oy - _dy), []).append(t)
                    mats = _outs[min(_outs)] if _outs and (min(_outs) <= 3 or len(_outs) == 1) else []
            t = (min(mats, key=lambda m: abs(m[0] - self.w // 2) + abs(m[1] - (self.h - 2))) if str(came).startswith("OUT:")
                 else mats[len(mats) // 2]) if mats else self._nearest_open((self.w // 2, self.h - 2))
            inward = next(((t[0] + dx, t[1] + dy) for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0))
                           if self._open((t[0] + dx, t[1] + dy)) and (t[0] + dx, t[1] + dy) not in self.exits), t)
            self.player = inward
            self.facing = (inward[0] - t[0], inward[1] - t[1]) if inward != t else (0, -1)
        self.anim = 0
        self.anim_from = self.partner = self.partner_from = self.player
        self._remember()
        if self._live():   # (out of the lighthouse's top: down its ladder first - src/world/ladder_climb.py)
            from src.world import ladder_climb as _lc
            _lc.after_go(self, room, came)

    def start(self):
        super().start()
        if self.action_menu in self.game.ui_manager.elements:  # (the map's own buttons instead)
            self.game.ui_manager.elements.remove(self.action_menu)

    # ---------------------------------------------------------------- walking
    def _busy(self):
        return (self.mode != "MAP" or self.npc_active or bool(self.hover_menu_active) or getattr(self, "_scene_lock", False) or bool(getattr(self, "_ride", None))
                or bool(getattr(self, "_dride", None))   # (riding a dragon head: Drayden's Gym, src/world/drayden_gym.py)
                or bool(getattr(self, "_climb", None)))   # (up or down a ladder inside a building: src/world/ladder_climb.py)

    def _cocoon_ride(self, c):
        """Into a cocoon: its silk thread pulls you up or down to another floor (Castelia Gym, Black 2's gym_insect overlay)."""
        if len(c) > 5 and c[5]:   # (a stair winding round the room: the past Elite Four's, src/world/spiral_stairs.py)
            from src.world import spiral_stairs as _ss
            return _ss.start(self, c)
        room, x, y = c[0], int(c[1]), int(c[2])
        face = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}.get(c[3] if len(c) > 3 else "d", (0, 1))
        self.walk_goal = None
        into = (self.player[0] + self.facing[0], self.player[1] + self.facing[1])
        self._ride = {"n": 0, "room": room, "to": (x, y), "face": face, "into": into, "moved": False}   # (played out: _ride_tick, drawn in draw)

    RIDE_IN, RIDE_GO, RIDE_OUT = 26, 22, 26   # (frames: drawn into the cocoon, along the thread, out of the other)

    def _ride_tick(self):
        r = self._ride
        if r.get("stairs"):
            from src.world import spiral_stairs as _ss
            return _ss.tick(self)
        r["n"] += 1
        if r["n"] == self.RIDE_IN + self.RIDE_GO // 2 and not r["moved"]:   # (halfway along the thread: the other floor)
            r["moved"] = True
            if r["room"] != getattr(self, "room", None):
                self._go(r["room"], "COCOON")
            self.player = self.anim_from = self.partner = self.partner_from = r["to"]
            self.facing = r["face"]
            self.anim = 0
            self._remember()
        if r["n"] >= self.RIDE_IN + self.RIDE_GO + self.RIDE_OUT:
            self._ride = None

    def _ride_pose(self):
        """(dx, dy tiles from your tile, scale, hidden) for the cocoon ride now."""
        r = self._ride
        if r.get("stairs"):   # (walked, not carried: drawn at your feet on the stair)
            return None
        n = r["n"]
        if n < self.RIDE_IN:   # (pulled in: toward the cocoon, shrinking into it)
            t = n / self.RIDE_IN
            ix, iy = r["into"][0] - self.player[0], r["into"][1] - self.player[1]
            return ix * t * 0.9, iy * t * 0.9 - 0.4 * t * (1 - t) * 4, max(0.08, 1 - t * 0.95), False
        if n < self.RIDE_IN + self.RIDE_GO:
            return 0, 0, 0, True
        t = (n - self.RIDE_IN - self.RIDE_GO) / self.RIDE_OUT   # (set down: out of the cocoon in front of you)
        fx, fy = self.facing
        return fx * (1 - t), fy * (1 - t) - 0.4 * t * (1 - t) * 4, 0.08 + 0.92 * t, False

    def _draw_ride_silk(self, screen, ox, oy, centre=None):
        """Silk round the cocoon as it pulls you in or lets you out; along the thread, the view streams with silk.
        centre(tile): the cocoon's middle on screen, from the live 3D camera (11-21); else the flat map's ox, oy."""
        import math
        r = self._ride
        if r.get("stairs"):
            return
        n = r["n"]
        view = self._view()
        if self.RIDE_IN <= n < self.RIDE_IN + self.RIDE_GO:
            t = (n - self.RIDE_IN) / self.RIDE_GO
            veil = pygame.Surface(view.size, pygame.SRCALPHA)
            veil.fill((246, 246, 252, int(235 * math.sin(math.pi * t))))
            up = -1 if r["face"][1] <= 0 else 1
            for i in range(22):   # (threads streaming past)
                x = (i * 53 + 17) % view.w
                y = int(((i * 97 + n * 38 * up) % (view.h + 120)) - 60)
                pygame.draw.line(veil, (150, 158, 190, 255), (x, y), (x + 6, y + 110), 6)
                pygame.draw.line(veil, (255, 255, 255, 255), (x, y), (x + 6, y + 110), 2)
            screen.blit(veil, view.topleft)
            return
        cx, cy = (r["into"] if n < self.RIDE_IN else (self.player[0] + self.facing[0], self.player[1] + self.facing[1]))
        px, py = centre((cx, cy)) if centre else (int(ox + (cx + 0.5) * TILE), int(oy + (cy + 0.5) * TILE))
        spin = n * 0.35
        for i in range(6):   # (the cocoon's silk winding round)
            a = spin + i * math.pi / 3
            rad = TILE * (0.55 + 0.15 * math.sin(n * 0.4 + i))
            box = pygame.Rect(px - rad, py - rad, rad * 2, rad * 2)
            pygame.draw.arc(screen, (120, 128, 160), box.inflate(4, 4), a, a + 1.1, 6)   # (an outline: silk shows on the white floor)
            pygame.draw.arc(screen, (250, 250, 255), box, a, a + 1.1, 3)

    def flash(self, text, frames=90):
        self.toast, self.toast_timer = text, frames

    def _snow(self, img):
        """Your figure in deep snow, sunk to Platinum's depth there (src/dungeon/snow.py; the map's "snow_depth")."""
        m = ((self.town_map.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else self.town_map) if getattr(self, "town_map", None) else None
        grid = getattr(self, "grid", None)
        if img is None or not m or not grid:
            return img
        from src.dungeon import snow as _snow
        return _snow.sink(img, _snow.depth_at(grid, m, tuple(self.player)))

    def step(self, dx, dy, by_key=False):
        """One step (dx, dy) on the map. by_key: an arrow key, a way on screen: on the avenue it is turned by the live
        camera and follows the road's bend, and you face the key (11-21: a tapped path's or a scene's steps are the map's
        own ways, never turned)."""
        if self._busy() or self.anim > 0:
            return
        if by_key and self._live():   # (12-06: the camera behind you - up walks on, left / right turn, down turns round)
            from src.world import third_cam
            self._key_face = None
            hold = getattr(self, "_tp_hold", None)   # (held down: the way it meant when pressed - holding left doesn't circle)
            if not hold or hold[0] != (dx, dy):   # (a town or a room: the camera looks north, the arrows go by the screen)
                hold = self._tp_hold = ((dx, dy), third_cam.fixed_way(self, self.game, (dx, dy)) if self._tp_fixed() or third_cam.game_cam(self.game) else third_cam.key_way(third_cam.face8(self), (dx, dy)))
            wx, wy = hold[1]
            if wx and wy:   # (two arrows: the diagonal between them, 12-06 - or, where it can't be walked, the straight step)
                if self._diag_ok(wx, wy):
                    return self._step_tile(wx, wy)
                for s in third_cam.side_step(third_cam.face8(self), (wx, wy)):
                    if self._open((self.player[0] + s[0], self.player[1] + s[1])):
                        return self._step_tile(*s)
                return
            return self._step_tile(wx, wy)
        turned = self._curve_step(dx, dy) if by_key else None   # (the avenue: along its curve, by the camera's way)
        if turned is not None:
            key = (dx, dy)
            if turned is not True:
                self._step_tile(*turned)
            self._key_face = (key, tuple(self.facing))   # (drawn facing the key while the map's facing is this one)
            return
        self._key_face = None
        return self._step_tile(dx, dy)

    # ---------------------------------------------------------------- free movement (src/world/free_move.py, 12-07: Kalos first)
    def _fm_here(self):
        return tuple(self.player)

    def _fm_fast(self):
        return self._may_run() or __import__("src.world.paldea_jump", fromlist=["fast"]).fast(self) or self._may_skate()

    def _fm_pace(self):
        return dn._run_pace(self, self._fm_fast())

    def _fm_busy(self):
        return bool(self._busy()) or self.game.current_state is not self

    def _fm_keys(self):
        return KEYS

    def _fm_step_frames(self):
        return STEP

    def _fm_step(self, dx, dy):
        if self._busy():
            return
        self._key_face = None
        from src.world import paldea_jump as _pj   # (Koraidon / Miraidon: a steep face takes a jump, 12-20)
        if _pj.step(self, dx, dy):
            return
        return self._step_tile(dx, dy)

    def _fm_plain(self, dx, dy):
        """The neighbouring tile (dx, dy) is plain open ground, walked over freely: no door, way out, sign, person, bar, warp
        pad, bridge, ledge, ice, cracked rock, counter, pit or level edge (as _diag_ok's tiles)."""
        x, y = self.player
        here, q = (x, y), (x + dx, y + dy)
        if getattr(self, "turnstiles", None) or getattr(self, "cocoons", None) or getattr(self, "_slide", None) or getattr(self, "gusts", None)                 or getattr(self, "teacup", None):
            return False
        spans = getattr(self, "bridge", None) or {}
        if here in spans or q in spans:
            return False
        if not (0 <= q[0] < self.w and 0 <= q[1] < self.h) or not self._open(q):
            return False
        if q in self.exits or q in self.doors or q in self.signs or q in self._people() or q in getattr(self, "barred", {}) \
                or q in getattr(self, "links", {}):
            return False
        grid = getattr(self, "grid", None)
        if grid and q[1] < len(grid) and q[0] < len(grid[q[1]]):
            from src.dungeon import art as _art
            ch = grid[q[1]][q[0]]
            if ch in "%0279$/m3456" or ch in _art.LEDGES or ch in ((getattr(self, "pits", None) or {}).get("chars", "") if getattr(self, "pits", None) else ""):
                return False
        return not self._level_edge(here, q)

    def _tp_fixed(self):
        """True here if the live camera stays looking north (a room, a town - third_cam.fixed, 12-06)."""
        from src.world import third_cam
        live = self._live()
        return third_cam.fixed(self.game, getattr(self, "area_key", None), bool(getattr(self, "room", None)) or bool(live and getattr(live[0], "indoor", False)))

    def _live_me_face(self):
        """The way you're drawn facing in the live view: the arrow key you pressed (while the map's facing is still the one
        it gave), else your facing turned with the camera."""
        kf = getattr(self, "_key_face", None)
        from src.world import third_cam
        return kf[0] if kf and kf[1] == tuple(self.facing) else self._live_face(tuple(third_cam.face8(self)))

    def _live_face(self, face):
        """A facing on the map as the live camera shows it: turned with the avenue's camera, to the nearest of four."""
        yaw = getattr(self, "_live_yaw", None)
        if not face:
            return face
        if not yaw:
            return (face[0], 0) if face[0] and face[1] else face   # (a diagonal: its side view)
        a = math.radians(yaw)
        wx, wz = face
        dx, dy = wx * math.cos(a) - wz * math.sin(a), wx * math.sin(a) + wz * math.cos(a)
        return (1 if dx > 0 else -1, 0) if abs(dx) >= abs(dy) else (0, 1 if dy > 0 else -1)

    def _curve_step(self, dx, dy):
        """Black 2's avenue (Jordan 11-20, "follow the curve"): where the live camera circles the city, a key means a way
        on screen (up: in toward the city, left / right: along the road), turned by the camera, and the step goes to the
        neighbouring tile, diagonals too, that best keeps that way and is open: the road's bend is followed, not walked
        into. Returns None (a plain step), (dx, dy) a plain step that way (a door, a person, a sign ahead: the usual
        thing happens), or True (stepped diagonally, or nowhere to go: turned to face it)."""
        live = self._live() if hasattr(self, "_live") else None
        if not live or live[0].cam is None or len(live[0].cam) < 8:
            return None
        yaw = math.radians(getattr(self, "_live_yaw", None) or 0.0)
        wx, wz = dx * math.cos(yaw) + dy * math.sin(yaw), -dx * math.sin(yaw) + dy * math.cos(yaw)
        want = math.atan2(wz, wx)
        face = (1 if wx > 0 else -1, 0) if abs(wx) >= abs(wz) else (0, 1 if wz > 0 else -1)
        x, y = self.player
        ways = []
        for ddx in (-1, 0, 1):
            for ddy in (-1, 0, 1):
                if ddx or ddy:
                    d = abs((math.atan2(ddy, ddx) - want + math.pi) % (2 * math.pi) - math.pi)
                    if d <= math.radians(70):
                        ways.append((d, ddx, ddy))
        for _d, ddx, ddy in sorted(ways):   # (a way out or a door that way first: the alleys' mouths, 11-21)
            t = (x + ddx, y + ddy)
            if not (ddx and ddy) and _d <= math.radians(30) and (t in self.exits or t in self.doors):
                return (ddx, ddy)
        for _d, ddx, ddy in sorted(ways):
            t = (x + ddx, y + ddy)
            if ddx and ddy:
                if t in self.exits or t in self.doors or t in self.signs or not self._open(t):
                    continue
                if not (self._open((x + ddx, y)) or self._open((x, y + ddy))):
                    continue   # (no cutting a wall's corner)
                self.facing = face
                self.anim_from, self.anim = self.player, STEP
                self._trail_step()
                self.partner_from, self.partner = self.partner, _follow_gap.next_partner(self, self.player)
                self.player = t
                self.steps += 1
                self._remember()
                return True
            if self._open(t) or t in self.exits or t in self.doors or t in self.signs or t in self._people():
                return (ddx, ddy)
        self.facing = face
        self.walk_goal = None
        return True

    def _diag_ok(self, dx, dy):
        """A diagonal step (12-06, the 8 ways) is walked only between plain open tiles: the tile and both beside the way,
        no door, way out, sign, person, bar, bridge, ledge, ice or level edge - never cutting a wall's corner."""
        x, y = self.player
        here, a, b, t = (x, y), (x + dx, y), (x, y + dy), (x + dx, y + dy)
        if getattr(self, "turnstiles", None) or getattr(self, "cocoons", None) or getattr(self, "_slide", None):
            return False
        people = self._people()
        spans = getattr(self, "bridge", None) or {}
        for q in (a, b, t):
            if not self._open(q) or q in self.exits or q in self.doors or q in self.signs or q in people                     or q in getattr(self, "barred", {}) or q in spans:
                return False
            ch = self.grid[q[1]][q[0]] if getattr(self, "grid", None) else "."
            if ch in "%0279$/m" or ch in __import__("src.dungeon.art", fromlist=["LEDGES"]).LEDGES:
                return False
        if here in spans:
            return False
        return not any(self._level_edge(p, q) for p, q in ((here, a), (a, t), (here, b), (b, t)))

    def _step_tile(self, dx, dy):
        from src.world import third_cam as _tc   # (a diagonal turns you to it, drawn side on: 12-06, the 8 ways)
        _tc.turn8(self, dx, dy)
        to = (self.player[0] + dx, self.player[1] + dy)
        _coc = getattr(self, "cocoons", None) and self.cocoons.get("%d,%d,%s" % (to[0], to[1], {(0, -1): "u", (0, 1): "d", (-1, 0): "l", (1, 0): "r"}.get((dx, dy), "")))
        if _coc and (len(_coc) < 5 or not _coc[4] or self._check_menu_condition(_coc[4])):
            return self._cocoon_ride(_coc)
        _lp = getattr(self, "leaps", None) and self.leaps.get("%d,%d,%s" % (to[0], to[1], {(0, -1): "u", (0, 1): "d", (-1, 0): "l", (1, 0): "r"}.get((dx, dy), "")))
        if _lp:   # (a ramp, taken its way: flung over to the far side - Icirrus Gym's ravines, White)
            return self._leap(tuple(_lp[:2]), {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}.get(_lp[2] if len(_lp) > 2 else "", (dx, dy)))
        if getattr(self, "turnstiles", None):
            arm = self._gate_edges().get(frozenset((tuple(self.player), tuple(to))))
            if arm is not None and not self._turn_gate(arm, (dx, dy)):
                self.walk_goal = None
                return self.flash("The gate won't turn that way.", 80)
        if self._game_machine(to):   # (a Game Corner's machines: walk up to one and play, 11-22; before the level edge, the
            self.walk_goal = None      #  machine's top stands higher than the floor)
            return self._play_machine(to)
        if self._level_edge(tuple(self.player), tuple(to)):   # (a drop between two levels: no stepping off it, as in Black 2)
            self.walk_goal = None
            return
        from src.coop import roster
        if roster.host_tethered(self.game, to):
            self.walk_goal = None
            return self.flash("Your team fainted: stay close to a friend.")
        if roster.world.occupied(self.game, to):
            self.walk_goal = None  # (a friend or their Pokemon is standing there)
            return
        if self._town_soil(to):   # (soft soil in a town: walk into it to pick, water or plant - Sinnoh G3, 12-13)
            self.walk_goal = None
            return
        if self._trash_can(to):   # (Vermilion Gym's trash cans: search one by walking into it)
            self.walk_goal = None
            return
        if tuple(to) in getattr(self, "barred", {}):
            self.walk_goal = None
            bar = self.barred[tuple(to)]
            if bar.get("ambush") and self._gym_ambush_due():   # (Viridian: Jessie & James jump you at the locked Gym; Jordan's)
                return self.start_gym_battle()
            if bar.get("on_bump"):  # (walking into it moves the story: Fortree's Kecleon, seen with the Devon Scope, runs off)
                ob = bar["on_bump"]
                if ob.get("need") and not self._check_menu_condition(ob["need"]):   # (only with the right thing: the Ruins of Alph's
                    from src.states.overworld.common import _fill_names              #  walls - an Escape Rope, Flash, a Water Stone, Ho-Oh)
                    return self.show_message([_fill_names(self.game, x) for x in ob.get("no") or bar.get("lines") or ["..."]])
                if ob.get("event"):   # (an event of its own, told the tile you walked into: Veilstone Gym's punching bags, 11-24)
                    from src.states.overworld.common import _run_story_event
                    return _run_story_event(self, dict(ob["event"], at=list(to)), self._check_menu_condition, self.show_message)
                if ob.get("flag"):
                    self.npc_flag(ob["flag"])
                from src.states.overworld.common import _fill_names
                return self.show_message([_fill_names(self.game, x) for x in ob.get("lines") or ["..."]])
            if str(bar.get("look") or "").startswith("ribbon:"):  # (a portrait: who it shows, in the words under it)
                p = self.game.story_manager.ribbon_holder(bar["look"][7:])
                from src.states.overworld.common import _fill_names
                name = getattr(p, "display_name", None) or getattr(p, "name", "") if p else ""
                return self.show_message([_fill_names(self.game, x).replace("{ribbon_mon}", str(name)) for x in bar.get("lines") or ["..."]])
            return self.flash((self.barred[tuple(to)].get("lines") or ["Someone is standing in the way."])[0], 130)
        if to in self.signs:
            self.walk_goal = None
            return self._read(to)
        if to in self._people():
            self.walk_goal = None
            if self._town_hidden(to):   # (an item hidden on the tile they stand on: found first, once)
                return
            return self._talk(to)
        if getattr(self, "room", None) and 0 <= to[0] < self.w and 0 <= to[1] < self.h and self.grid[to[1]][to[0]] == "m":
            across = (to[0] + dx, to[1] + dy)  # (someone behind a counter: talk across it, as in the original)
            if across in self._people():
                self.walk_goal = None
                return self._talk(across)
            far = (to[0] + 2 * dx, to[1] + 2 * dy)  # (a counter two tiles deep: the nurse stands clear of its top)
            if 0 <= across[1] < self.h and 0 <= across[0] < self.w and self.grid[across[1]][across[0]] == "m" and far in self._people():
                self.walk_goal = None
                return self._talk(far)
        if to in self.doors:
            self.walk_goal = None
            return self._enter(to)
        grid = getattr(self, "grid", None)
        if grid and 0 <= to[0] < self.w and 0 <= to[1] < self.h:
            from src.dungeon import art as _art
            if _art.LEDGES.get(grid[to[1]][to[0]]) == (dx, dy):  # (a ledge, from its high side: hop over it)
                over = (to[0] + dx, to[1] + dy)
                if self._open(over) and over not in self.doors and over not in self.signs:
                    to = over
        _tmh = self.town_map if isinstance(getattr(self, "town_map", None), dict) else {}
        _hops = (((_tmh.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else _tmh) or {}).get("hops")
        if _hops and "%d,%d" % tuple(self.player) in _hops and not self._open(to):
            over = (to[0] + dx, to[1] + dy)   # (a map's "hops": stepping pillars - from one, over the gap onto the next two tiles
            if "%d,%d" % over in _hops and self._open(over) and over not in self._people():   # on, both ways: Kalos's Route 8 / 19, 12-14)
                to = over
        _lk = None
        if 0 <= to[0] < self.w and 0 <= to[1] < self.h and self.rows[to[1]][to[0]] == "/" and not getattr(self, "room", None):
            from src.world import paldea_rides as _prd   # (over a steep face on Paldea's ride - High Jump, Glide: 12-12)
            _lk = _prd.landing(self.game.story_manager, self.area_key, (self.town_map or {}).get("art") or [], tuple(self.player), dx, dy)
            if _lk and self._open(_lk[0]) and _lk[0] not in self.doors and _lk[0] not in self.signs:
                to = _lk[0]
            else:
                _lk = None
        if grid and 0 <= to[0] < self.w and 0 <= to[1] < self.h and grid[to[1]][to[0]] == "0" and getattr(self, "_smash_map", False):
            self.walk_goal = None   # (a cracked rock on a "smash_wild" map: your Pokemon breaks it; a wild Pokemon may jump out)
            return self._town_smash(tuple(to))
        if grid and 0 <= to[0] < self.w and 0 <= to[1] < self.h and grid[to[1]][to[0]] in "207":
            self.walk_goal = None
            _rw = __import__("src.world.hms", fromlist=["ride_words"]).ride_words(self.game.story_manager, "HM_ROCK_SMASH")   # (Alola: Tauros Charge)
            return self.flash({"2": "A small tree is in the way. CUT could cut it down!", "0": " ".join(_rw) if _rw else "A cracked rock is in the way. ROCK SMASH could break it!",
                               "7": "A steep, muddy slope. A BICYCLE could ride up it!"}[grid[to[1]][to[0]]], 110)
        if 0 <= to[0] < self.w and 0 <= to[1] < self.h and self.rows[to[1]][to[0]] == "/" and not self._has("HM_ROCK_CLIMB"):
            self.walk_goal = None  # (a rock wall in town, on a map with "rock_climb": Acuity Lakefront's lumpy rocks)
            _rw = __import__("src.world.hms", fromlist=["ride_words"]).ride_words(self.game.story_manager, "HM_ROCK_CLIMB")   # (Hisui: Sneasler; Paldea: Koraidon)
            return self.flash(" ".join(_rw) if _rw else "A steep, lumpy rock wall. ROCK CLIMB could scale it!", 110)
        if 0 <= to[0] < self.w and 0 <= to[1] < self.h and self.rows[to[1]][to[0]] == "$" and not self._has_waterfall():
            self.walk_goal = None  # (a waterfall in town: Ever Grande's, below the League)
            return self.flash("The water pours down too hard. WATERFALL could climb it!", 110)
        pits = getattr(self, "pits", None)
        if pits and grid and 0 <= to[0] < self.w and 0 <= to[1] < self.h and grid[to[1]][to[0]] in pits.get("chars", "m"):
            self.walk_goal = None   # (off the unseen path: you fall, and land back at the start)
            land = next((r[2:4] for r in pits.get("by_row") or () if r[0] <= to[1] <= r[1]), pits["to"])   # (the start of
            self.player = self.partner = self.partner_from = self.anim_from = tuple(land)   # the field you fell in: Circhester's Gym)
            self.anim = 0
            self.facing = (0, -1)
            self._remember()
            return self.show_message(list(pits.get("lines") or ["You stepped into the dark... and fell!", "You landed back by the entrance."]))
        if not self._open(to):
            self.walk_goal = None
            if self._town_hidden(to):   # (an item hidden in something solid: walk into it)
                return
            if 0 <= to[0] < self.w and 0 <= to[1] < self.h and self.rows[to[1]][to[0]] in "o2" and to not in self._people():
                self.flash("The water's deep here. You'll need Surf to cross it!" if self.rows[to[1]][to[0]] == "o" else "A small tree is in the way. CUT could clear it!", 110)
            return
        spans = getattr(self, "bridge", None)
        if spans:
            here = tuple(self.player)
            if here in spans and tuple(to) not in spans and ((abs(dx), abs(dy)) == spans[here]) != self.deck:
                self.walk_goal = None  # (off a bridge only the way you came onto it: along its deck, or out from under it)
                return
            if tuple(to) in spans and here not in spans:
                self.deck = (abs(dx), abs(dy)) == spans[tuple(to)]
            elif tuple(to) not in spans:
                self.deck = True
        self.anim_from, self.anim = self.player, STEP
        if _lk:
            self.anim = _prd.take_off(self, tuple(self.player), tuple(to), _lk[1], self._live_height if self._live() else None)
        elif grid and 0 <= to[1] < len(grid) and 0 <= to[0] < len(grid[to[1]]) and grid[to[1]][to[0]] in "89":
            self.anim = STEP * 2  # (deep snow, marsh mud: each step takes twice as long)
        self.rui_from, self.rui = getattr(self, "rui", self.partner), self.partner   # (Orre: Rui, a step behind your Pokemon)
        self._trail_step()
        self.partner_from, self.partner = self.partner, _follow_gap.next_partner(self, self.player)
        if self._live():
            self._note_level(self.player, to)   # (which floor you're on, where the game has two: _stack_level)
        self.player = to
        self.steps += 1
        from src.world import scenery as _scenery
        _scenery.stepped(self)   # (into tall grass: its leaves fly up, 12-14)
        from src.world import vs_seeker as _vs
        _vs.step(self.game.story_manager)
        from src.world import shadow as _shadow, purify_chamber as _chamber
        from src.world import poke_snacks as _snacks
        _said = _shadow.walked(self.game) + _chamber.walked(self.game) + _snacks.walked(self.game)   # (Orre: walking opens Shadow hearts, with you or in the
        if _said:                                                       #  Purify Chamber - src/states/overworld/dungeon.py too)
            self.flash(_said[-1], 150)
        from src.world import paldea_picnic as _pic   # (Paldea: Eggs hatch as you walk, G8 12-15)
        _hatch = _pic.walked(self.game)
        _herb_line = _pic.walked_line(self.game)   # (a Titan's Herba Mystica from Arven, G9)
        if _herb_line:
            self.flash(_herb_line, 200)
        self._remember()
        if _hatch is not None:
            return _pic.hatch(self, _hatch)
        if not self._town_hidden(to):
            self._itemfinder(to)
        if getattr(self, "thin_ice", None) and self._step_ice(to):
            return
        self._slide = (dx, dy) if getattr(self, "slide_ice", None) and grid and grid[to[1]][to[0]] == "%" else None   # (on ice: carried on next frame)
        self._step_switch(to)
        if getattr(self, "gardens", None):
            from src.world import number_garden as _garden
            _garden.step(self, to)
        from src.world import meals as _meals   # (a meal's power wears down a step at a time, 12-07)
        _worn = _meals.on_step(self.game)
        if _worn:
            self.flash(_worn, 150)
        from src.world import pokewalker as _pw   # (a Pokemon on a Pokewalker Stroll walks with you, 12-14)
        _pw.on_step(self.game)
        from src.world import funfest as _ff
        _ffl = _ff.on_town_step(self)   # (a Funfest Mission's timer runs out in town too, 12-13)
        if _ffl:
            self.show_message(_ffl)
            return
        _party = any(p is not None and not getattr(p, "is_egg", False) for p in (self.game.story_manager.player_team or []))
        if to not in self.exits and _party and (self._surf_wild(to) or self._grass_wild(to) or self._room_wild(to)):   # (no Pokemon yet: no
            #  wild battle - Alola's Hau'oli Outskirts has town grass before Kukui's starter; the battle screen had nothing to send
            #  out and crashed. Alola playthrough, 12-01)
            return
        if to in self.exits:
            self.walk_goal = None
            self._leave(self.exits[to])
        elif to in getattr(self, "links", {}):  # a warp pad: on to its far pad (no stepping back through by itself)
            self.walk_goal = None
            far = self.links[to]
            from src.world import drayden_gym as _dg   # (Drayden's Gym: the black dragon head under the pad carries you)
            if to not in getattr(self, "room_links", {}) and _dg.start(self, to, far):
                return
            from src.vfx import area_changes   # (a warp panel's fade, as this region's game)

            def _pad():
                if to in getattr(self, "room_links", {}):  # (in another room: Lavaridge Gym's holes down, its vents up)
                    self._go(self.room_links[to], "")
                self.player = self.partner = self.partner_from = self.anim_from = far
                self.anim = 0
            area_changes.change(self, "fall" if to in getattr(self, "room_links", {}) else "warp", _pad)
            self._remember()
        elif grid and grid[to[1]][to[0]] in "3456":  # a spin tile: it carries you its way till something stops you, or a stop tile does
            self.walk_goal = None
            way = {"3": (-1, 0), "4": (1, 0), "5": (0, -1), "6": (0, 1)}
            d, cur = way[grid[to[1]][to[0]]], to
            for _ in range(self.w * self.h):
                nxt = (cur[0] + d[0], cur[1] + d[1])
                if not self._open(nxt) or nxt in self.doors or nxt in self.signs:
                    break
                cur = nxt
                if grid[cur[1]][cur[0]] in way:
                    d = way[grid[cur[1]][cur[0]]]
                elif cur in self.stops or cur in self.exits or cur in self.links:
                    break
            self.player = cur
            self.facing = d
            self._remember()
            if cur in self.exits:
                self._leave(self.exits[cur])

    def _path(self, goal):
        """The steps to goal (a door or a person: up to it), or []."""
        start = self.player
        target = set()
        people = dict(self._people())
        people.update({s: None for s in self.signs})  # (walk up to a sign to read it)
        if goal in self.doors or goal in people:
            target = {(goal[0] + dx, goal[1] + dy) for dx, dy in DIRS}
        elif self._open(goal):
            target = {goal}
        prev, q = {start: None}, deque([start])
        while q:
            cur = q.popleft()
            if cur in target:
                out = []
                while cur != start:
                    out.append(cur)
                    cur = prev[cur]
                return out[::-1] + ([goal] if goal in self.doors or goal in people else [])
            for dx, dy in DIRS:
                nxt = (cur[0] + dx, cur[1] + dy)
                if nxt not in prev and self._open(nxt) and (nxt not in self.exits or nxt == goal) and not self._level_edge(cur, nxt):
                    prev[nxt] = cur
                    q.append(nxt)
        return []

    # ---------------------------------------------------------------- doors, people, ways out
    def _door_options(self, kind):
        """What's through a door: the town's options of that kind; a harbour's, its boats (the travel options
        marked "door": "harbor", each shown only when you can take it)."""
        opts = [o for o in self._options() if option_kind(o) == kind]
        opts += [dict(o, action="TRAVEL") for o in self.area_data.get("travel_options", [])
                 if o.get("door") == kind and self._shown(o)]
        return opts

    def _enter(self, door):
        kind = self.doors[door]
        inside = self._room_for(door)
        if inside and self._live():   # (a ladder inside: climb it first, seen through the cut-away front - ladder_climb)
            from src.world import ladder_climb as _lc
            _s = _lc.spec(self, door)
            if _s:
                from src.vfx import area_changes
                return _lc.start(self, _s, door, then=lambda: (area_changes.change(self, "door_in", lambda: self._go(inside, "OUT:%d,%d" % tuple(door))), self._room_sign(False)))
        if inside:  # (a building with its inside built: walk in)
            from src.vfx import area_changes   # (the door's fade, as this region's game: Jordan 11-24)
            out = area_changes.change(self, "door_in", lambda: self._go(inside, "OUT:%d,%d" % tuple(door)))
            self._room_sign(False)   # (no sign inside; out again, the town's)
            return out
        if kind == "home":  # (the first home is yours; the others aren't open)
            first = min((t for t, k in self.doors.items() if k == "home"), default=None)
            if door != first:
                return self.flash("Nobody seems to be home.")
        opts = self._door_options(kind)
        if not opts:
            if kind in self.locked:
                return self.flash(self.locked[kind])
            if kind == "house":
                return self.flash("The door is locked.")
            if kind in LABELS:
                return self.flash(f"{LABELS[kind].title()}: nothing to do here right now.")
            return self.flash("Nobody seems to be home.")
        if len(opts) == 1:
            cb = self._get_callback_for_option(opts[0])
            if cb:
                cb()
            return
        self._create_hover_menu(opts, None)  # (a building with several things inside: pick one)

    def _read(self, spot):
        ev = getattr(self, "sign_events", {}).get(tuple(spot))
        if ev and not self.game.story_manager.story_flags.get((ev.get("event") or {}).get("flag")):
            cb = self._get_callback_for_option(ev)
            if cb:
                cb()
                return
        sc = getattr(self, "sign_scenes", {}).get(tuple(spot))
        if sc and getattr(self, "scenes", None) and not self.scenes.busy() and self.scenes.pending(sc):  # (something behind the sign)
            self.scenes.start(sc, None)
            return
        return self._read_plain(spot)

    def _game_machine(self, t):
        """True if t is one of a Game Corner's machines: in a room with the Game Corner's counter (a GAMECORNER person),
        an "m" tile in a column of three or more (the machines stand in tall rows; counters and shelves are one or two deep).
        Goldenrod's, 11-22: Jordan, "it should open the interior walkable building"."""
        if not getattr(self, "room", None) or not any(str((o or {}).get("action", "")).upper() == "GAMECORNER" for o in self.people.values()):
            return False
        x, y = t
        col = lambda yy: 0 <= yy < self.h and self.grid[yy][x] == "m"
        if not col(y):
            return False
        up = down = 0
        while col(y - up - 1):
            up += 1
        while col(y + down + 1):
            down += 1
        return up + down + 1 >= 3

    def _play_machine(self, tile=None):
        """A Game Corner machine: Voltorb Flip, HeartGold and SoulSilver's game (Celadon's walk-in floor has its slots;
        Veilstone's are Platinum's Clefairy slots: game_corner.MACHINES)."""
        if self.game.story_manager.inventory.get("COIN_CASE", 0) <= 0:
            return self.show_message(["The machine needs coins. You'll want a Coin Case to hold them."])
        from src.states.game_corner import machine_state
        self.game.change_state(machine_state(self.game, self, tile=tile))   # (the tile: Mauville's roulette tables, 12-14)

    def _read_plain(self, spot):
        from src.states.overworld.common import _fill_names
        if str((self.signs[spot] or [""])[0]).upper().startswith("TRAINER TIPS"):   # (Black 2's signboard Medals, 12-13)
            self.game.story_manager.story_flags["tips_read_%s_%s" % (self.area_key, spot)] = True
        self.show_message([_fill_names(self.game, line) for line in self.signs[spot]])

    def _get_callback_for_option(self, opt_data):
        """As the town's, but on the walked map nothing opens a scene of its own (Jordan, 11-12: those are the old map
        style's): the nurse heals your team where you stand and says so from the map."""
        if str(opt_data.get("action") or "").upper() == "HEAL":
            return self._heal_here
        if str(opt_data.get("action") or "").upper() == "LEAGUE":  # (an Elite Four member, or the Champion, in their own room)
            from src.states.overworld.gym_lobby import league_member
            return lambda: league_member(self, opt_data)
        if str(opt_data.get("action") or "").upper() == "MAX_RAID":   # (a raid crystal on a town's map: Mesagoza West's black one)
            return lambda: self._town_raid(opt_data)
        return super()._get_callback_for_option(opt_data)

    def _town_raid(self, item):
        """A raid crystal standing in a town (Mesagoza West's black 7-star one, Paldea G10): the routes' raid (roll, intro, the
        battle), its words in the town's box, then back here where you stood. It used to be reached only through the old route
        menu, gone 12-17; on the town's map it did nothing."""
        from src.states.overworld.route import PlayState
        raid = PlayState(self.game)   # (in a town: the bare helper the battles use, never shown)
        if not raid.roll_raid(item):
            return self.flash("The crystal is quiet for now.")
        raid.raid_town = True
        raid.show_dialogue = lambda lines, callback=None: self.show_message(list(lines), callback=callback)
        self._remember()
        raid.action_max_raid(item)

    def _heal_here(self):
        story = self.game.story_manager
        story.last_center = story.current_area_key
        for p in story.player_team:
            p.heal_full()
        from src.pokemon import zpower as _zp
        _zp.recharge(story)   # (Paldea: a Center charges the Tera Orb; 12-21)
        from src.world import feats as _feats
        _feats.note(story, "heals")   # (a rest at a Center: Black 2's Pokemon Center Fan Medal, 11-25)
        if hasattr(self.game, "music"):
            self.game.music.jingle("pokemon_healed")
        from src.pokemon import pokerus as _pkrs   # (the nurse mentions Pokerus: 12-13)
        self.show_message(["Welcome to the Pokémon Center!", "We've restored your team to full health."] + _pkrs.nurse_lines(story))

    def _talk(self, spot):
        home = self._home_at(spot)
        mo = getattr(self, "motions", {}).get(home)
        if mo is not None:  # (they stop and turn to you)
            if mo.moving():
                return
            mo.path = []
            mo.face(self.player)
            mo.hold = 150
        opt = self.people[home]
        if not self._shown(opt):
            return self.flash("They don't have anything to say right now.")
        if "any" in opt:
            now = [o for o in opt["any"] if self._shown(o)]
            if len(now) > 1:  # (several things to do with them right now: pick one, as at a door)
                return self._create_hover_menu(now, None)
            opt = now[0]
        if getattr(self, "scenes", None) and self.scenes.on_talk(opt.get("text")):  # (a scene of theirs plays instead: the clerk shows you round)
            return
        cb = self._get_callback_for_option(opt)
        if cb:
            cb()

    def _travel_option(self, target):
        opt = next((o for o in self.area_data.get("travel_options", [])
                    if (o.get("target_area") or o.get("target")) == target), None)
        if opt is None:   # (a place listed with the town's own things to do: Cinnabar's Pokemon Mansion, whose door is a way out; 11-16)
            opt = next((o for o in self.area_data.get("explore_options", [])
                        if o.get("action") == "TRAVEL" and o.get("target_area") == target), None)
        return opt

    def _leave(self, target):
        if str(target).startswith("OUT:"):  # (out of a room, back to the town)
            from src.vfx import area_changes
            out = area_changes.change(self, "door_out", lambda: self._go(None, target))
            self._room_sign(True)
            return out
        if str(target).startswith("ROOM:") and self._car_floor(getattr(self, "room", None)):   # (out of a lift car: on the floor it's at)
            target = "ROOM:" + self._car_floor(self.room)
        if str(target).startswith("ROOM:"):  # (stairs to another room of the building; "ROOM:MAIN" is the place's own first map)
            from src.vfx import area_changes
            _to = None if target[5:] == "MAIN" else target[5:]
            out = area_changes.change(self, "door_out" if _to is None else "stairs",
                                      lambda: self._go(_to, "ROOM:" + (self.room or "MAIN")))
            self._room_sign(_to is None)
            return out
        _up = None if getattr(self, "room", None) else getattr(self, "_edge_to", {}).get(f"{self.player[0]},{self.player[1]}")
        _no = _up and __import__("src.world.cliff_drops", fromlist=["shut"]).shut(self.game.story_manager, self.area_key, self.player, target, _up)
        if _no:   # (a cliff between two maps: you drop off the high side, never walk up it - Paldea 12-18, Jordan)
            self.flash(_no)
            return self._step_back()
        opt = self._travel_option(target)
        if opt is None and __import__("src.world.seamless", fromlist=["joined"]).joined(self.game, self.area_key, target):
            opt = {"text": target, "target_area": target}   # (12-18: an edge the open world joins is a way out, listed or not -
        if opt is None or not self._shown(opt):             #  Paldea's towns list few of theirs: Mesagoza none)
            here = self.player
            self.flash(self.locked.get(target) or ("The water's deep here. You'll need Surf to cross it!"
                       if here in self.water_exits else "You can't go that way yet."))
            return self._step_back()
        cb = self._get_callback_for_option(dict(opt, action="TRAVEL"))
        if not cb:
            return self._step_back()
        from src.coop import travel
        if travel.held(self.game, travel.area_name(self.game, target), lambda: self._leave(target), self._step_back):
            return  # (co-op: the others have a say)
        self.game.walk_town_pos = None  # (next time: in by the way you come)
        same = [t for t, v in self.exits.items() if v == target]
        at = tuple(self.player)
        from src.vfx import area_changes   # (how you leave: over the map's edge, or through a door; the area change's wipe)
        area_changes.note_leave(self.game, self.area_key, room=bool(getattr(self, "room", None)),
                                edge=area_changes.edge_exit(self.grid[at[1]][at[0]] if 0 <= at[1] < len(self.grid) and 0 <= at[0] < len(self.grid[at[1]]) else None,
                                                            at, (self.w, self.h)))
        self.game.walk_town_exit = (self.area_key, same.index(at), len(same)) if at in same else None
        _to = getattr(self, "_edge_to", {}).get(f"{at[0]},{at[1]}")
        self.game.arrive_edge = (self.area_key, target, tuple(_to)) if _to else None
        dn.core.ENTRANCE_INDEX = same.index(at) if at in same and len(same) > 1 else 0  # (the same, into a route or cave)
        dn.core.ENTRANCE_COUNT = len(same) if at in same else 0
        dn.core.ENTRANCE_WATER = (at in self.water_exits) if at in same else None   # (by sea or by land: Sinnoh 11-24)
        cb()

    def _step_back(self):
        self.player, self.anim = self.anim_from, 0
        self.partner = self.partner_from
        self._remember()

    # ---------------------------------------------------------------- input
    # ---------------------------------------------------------------- fishing from the town's shore (Jordan, 11-17: as the games)
    def _fish_spot(self):
        """The water beside you (the way you face first) that you can fish in, or None: the town has rod Pokemon (its
        "can_fish"), you have a rod, and you're outdoors on our own map, or in a room of it that is out of doors (the
        room's own "can_fish": Vermilion's harbour)."""
        from src.states.overworld.route_actions import RouteActions as _RA
        if not self.own_map or not _RA.fishable(self.game, self.area_key, self.area_data):
            return None
        if getattr(self, "room", None) and not ((self.town_map.get("rooms") or {}).get(self.room) or {}).get("can_fish"):
            return None
        inv = self.game.story_manager.inventory
        if not any(inv.get(r, 0) > 0 for r in ("OLD_ROD", "GOOD_ROD", "SUPER_ROD")):
            return None
        from src.dungeon import art
        for dx, dy in [self.facing] + [d for d in DIRS if d != self.facing]:
            x, y = self.player[0] + dx, self.player[1] + dy
            if 0 <= x < self.w and 0 <= y < self.h and (self.grid[y][x] == "~" or self.grid[y][x] in art.SEA_CHARS or (x, y) in self.water_exits):
                return (x, y)
        return None

    SURF_RATE = 0.05   # (a wild Pokemon each step on a town's water: about one in twenty, near the games' own sea rate)
    COMMON_SURF = {"72": 85, "73": 15}   # (the last resort: Tentacool, now and then Tentacruel, as on almost every sea)

    def _surf_wild(self, to):
        """Surfing on a town's water (11-18, Jordan: "if a player is able to Surf it in the game ... able to Surf it in
        our game"): a wild Pokemon now and then, as out at sea. Not on the first step in, not in a building, not with a
        Repel going. Returns True if a battle starts."""
        import random
        if getattr(self, "room", None) or self.anim_from == to or getattr(self.game.story_manager, "repel_routes", 0) > 0:
            return False
        rows = self.rows
        x0, y0 = self.anim_from
        if rows[to[1]][to[0]] != "o" or rows[y0][x0] != "o" or random.random() >= self.SURF_RATE * _pp_enc(self):
            return False
        mon = self._surf_mon()
        from src.pokemon import field_abilities as _fab
        if mon is None or _fab.scared_off(self.game, mon):   # (the lead's Intimidate / Keen Eye: a weak one swims off, 12-13)
            return False
        self.walk_goal = None
        self.anim = 0
        ahead = next(((to[0] + dx, to[1] + dy) for dx, dy in [self.facing] + list(DIRS)
                      if self._wu_free((to[0] + dx, to[1] + dy), water=True)), None)
        if self._wu_town_swarm(mon, ahead, "surf"):   # (today's swarm: it calls its friends over the water)
            return True
        self._remember()
        from src.states.battle import WildBattleState
        battle = WildBattleState(self.game, mon, self.area_key,
                                 background_image=random.choice(["battle_ocean1.png", "battle_ocean2.png", "battle_ocean3.png"]))
        battle.back_to_town = True
        self.game.change_state(battle)
        return True

    def _surf_table(self):
        """(pool {id: weight}, the area its levels come from) for this town's water: its own Surf table; else the
        nearest place its ways out lead to with one (a sea route's whole table, out by the water); else Tentacool."""
        data = self.game.loader.area_data
        places = data.get("STORY_PROGRESSION", {})
        from src.world import version_pools as _vp   # (the save's version's own: Levincia's Clauncher is Violet's, 12-15)

        def own(key, by_sea=False):
            entry = places.get(key) or {}
            named = lambda k: _vp.pool_name(self.game.story_manager, entry, k)   # noqa: E731
            for name in (named(entry.get("surf_pool_percentages")), named(f"{key}_SURF_PERCENTAGES")):
                if name and isinstance(data.get(name), dict) and data[name]:
                    return data[name]
            sea = named(entry.get("wild_pool_percentages"))
            if by_sea and isinstance(data.get(sea), dict):
                return data[sea] or None
            return None
        pool = own(self.area_key)
        if pool:
            return pool, self.area_key
        seen, todo = {self.area_key}, [(self.area_key, 0)]
        maps = custom(self.game)
        while todo:   # (the nearest water a step or two out: the next route, then the one past it)
            key, depth = todo.pop(0)
            m = maps.get(key) if isinstance(maps.get(key), dict) else {}
            exits = dict(m.get("exits") or {})
            for c, target in sorted(exits.items(), key=lambda kv: kv[0] not in "wu"):
                if not isinstance(target, str) or target in seen or target.startswith(("ROOM:", "OUT:")):
                    continue
                seen.add(target)
                pool = own(target, by_sea=(c in "wu" or self._sea_route(target)))
                if pool:
                    return pool, target
                if depth < 2:
                    todo.append((target, depth + 1))
        return dict(self.COMMON_SURF), self.area_key

    def _sea_route(self, key):
        """A route that is mostly sea (its whole table is what you meet surfing: Hoenn's Route 124)."""
        m = custom(self.game).get(key)
        if not isinstance(m, dict) or "art" not in m:
            return False
        from src.dungeon import art
        cells = [c for r in m["art"] for c in r]
        return bool(cells) and sum(c in art.SEA_CHARS for c in cells) * 2 > len(cells)

    GRASS_RATE = 0.1   # (a town's tall grass: about one step in ten, like a route's)

    SMASH_WILD = 0.4   # (as the routes: how often a broken rock hides a wild Pokemon)

    def _smashed_here(self):
        """The cracked rocks broken on this map (or room) this visit."""
        return self.__dict__.setdefault("_town_smashed", {}).setdefault((self.area_key, getattr(self, "room", None)), set())

    def _town_smash(self, t):
        """Walked into a cracked rock with Rock Smash: it breaks; now and then a wild Pokemon from the area's Rock Smash
        table jumps out (its game's slots, the room's or the area's "wild_tables" "rock_smash", levels and all - X / Y's, 12-17 -
        else "rock_smash_pool_percentages"). True if a battle starts."""
        import random
        from src.utils import Utils
        from src.world import levels, feats as _feats
        from src.pokemon.data import Pokemon
        self._smashed_here().add(tuple(t))
        m = self.town_map["rooms"][self.room] if getattr(self, "room", None) else self.town_map
        self._from_art(m)
        data = self.game.loader.area_data
        area = data.get("STORY_PROGRESSION", {}).get(self.area_key) or {}
        from src.world import wild_tables as _wt
        slots = next((p for p in (m, area) if _wt.has(p, "rock_smash")), None)
        pool = data.get(area.get("rock_smash_pool_percentages") or "")
        if not (slots or (isinstance(pool, dict) and pool)) or random.random() >= self.SMASH_WILD:
            self.flash("Your Pokemon used Rock Smash! The rock crumbled away.", 90)
            return False
        pid, level = (_wt.pick(slots, "rock_smash") if slots else
                      (int(__import__("src.pokemon.field_abilities", fromlist=["pick"]).pick(self.game, pool)), None))
        raw = self.game.loader.fetch_specific(pid)
        if not raw:
            self.flash("Your Pokemon used Rock Smash! The rock crumbled away.", 90)
            return False
        mon = Pokemon(raw, self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, mon, self.area_key, kind="smash")
        if level:
            mon.level = level
            mon.current_hp = mon.get_max_hp()
        self.game.data.mark_seen(mon.id)
        _feats.note(self.game.story_manager, "finds")
        _feats.note(self.game.story_manager, "smash")
        self.flash(f"Your Pokemon used Rock Smash! A wild {mon.display_name.upper()} jumped out!", 90)
        self.anim = 0
        self._remember()
        from src.states.battle import WildBattleState
        battle = WildBattleState(self.game, mon, self.area_key)
        battle.back_to_town = True
        self.game.change_state(battle)
        return True

    def _room_wild(self, to):
        """A room with wild Pokemon on its floor (its "wild": {"pool": the area data's table, "rate", "when": a condition}):
        the Ruins of Alph's underground hall, its Unown once a puzzle has called them (11-22). True if a battle starts."""
        import random
        from src.utils import Utils
        from src.world import levels
        from src.pokemon.data import Pokemon
        room = getattr(self, "room", None)
        wild = (((getattr(self, "town_map", None) or {}).get("rooms") or {}).get(room) or {}).get("wild") if room else None
        if not wild or self.anim_from == to or getattr(self.game.story_manager, "repel_routes", 0) > 0:
            return False
        if wild.get("when") and not self._check_menu_condition(wild["when"]):
            return False
        pool = self.game.loader.area_data.get(wild.get("pool"))
        if not isinstance(pool, dict) or not pool or random.random() >= float(wild.get("rate", 0.08)):
            return False
        pid, form = int(__import__("src.pokemon.field_abilities", fromlist=["pick"]).pick(self.game, pool)), "normal"
        if pid == 201:   # (which Unown: one of the letters the solved puzzles have called)
            from src.world import alph
            form = alph.pick(self.game.story_manager, ((self.area_data or {}).get("alt_forms") or {}).get("weights")) or "normal"
        raw = self.game.loader.fetch_specific(pid, form)
        if not raw:
            return False
        mon = Pokemon(raw, self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, mon, self.area_key)
        self.walk_goal = None
        self.anim = 0
        self._remember()
        from src.states.battle import WildBattleState
        battle = WildBattleState(self.game, mon, self.area_key)
        battle.back_to_town = True
        self.game.change_state(battle)
        return True

    def _grass_wild(self, to):
        """A town's own tall grass (the area's "grass_pool_percentages"; 11-19, Jordan: the Ruins of Alph's outside grass has
        SoulSilver's Natu and Smeargle, its Unown only inside). Not in a building, not with a Repel going. True if a battle starts."""
        import random
        from src.utils import Utils
        from src.world import levels
        from src.pokemon.data import Pokemon
        if getattr(self, "room", None) or self.anim_from == to or getattr(self.game.story_manager, "repel_routes", 0) > 0:
            return False
        data = self.game.loader.area_data
        _ad = data.get("STORY_PROGRESSION", {}).get(self.area_key) or {}
        from src.world import version_pools as _vp   # (the save's version's own: Galar's Sword / Shield, 12-06)
        name = _vp.pool_name(self.game.story_manager, _ad, _ad.get("grass_pool_percentages"))
        pool = data.get(name) if name else None
        patch = next((p for p in ((getattr(self, "town_map", None) or {}).get("wild_patches") or [])   # (a patch of its own: the map's
                      if list(to) in p.get("tiles", [])), None)   #  "wild_patches" [{"tiles", "pool", "levels"}] - the Hau'oli Outskirts'
        if patch:                                                  #  beach grass, USUM; Alola batch 19, 12-01)
            pool = patch.get("pool")
        if not isinstance(pool, dict) or not pool or (getattr(self, "grid", None) or self.rows)[to[1]][to[0]] != '"' or random.random() >= self.GRASS_RATE * _pp_enc(self):
            return False
        _fab_pick = __import__("src.pokemon.field_abilities", fromlist=["pick"]).pick   # (an Encounter Power meal or sandwich:
        _pid = __import__("src.world.meals", fromlist=["pick_id"]).pick_id(self.game, lambda: _fab_pick(self.game, pool))   #  its type, G9)
        raw = self.game.loader.fetch_specific(int(_pid)) if _pid else None
        if not raw:
            return False
        mon = Pokemon(raw, self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, mon, self.area_key, kind="land")
        if patch and patch.get("levels"):
            mon.level = random.randint(int(patch["levels"][0]), int(patch["levels"][-1]))
            mon.current_hp = mon.get_max_hp()
        from src.pokemon import field_abilities as _fab
        if _fab.scared_off(self.game, mon):   # (the lead's Intimidate / Keen Eye: a weak one runs off, 12-13)
            return False
        self.walk_goal = None
        self.anim = 0
        self._remember()
        from src.states.battle import WildBattleState
        battle = WildBattleState(self.game, mon, self.area_key)
        battle.back_to_town = True
        self.game.change_state(battle)
        return True

    def _surf_mon(self):
        """A wild Pokemon from this town's water, at its place's level."""
        from src.utils import Utils
        from src.world import seasons, levels, regional_forms
        from src.pokemon.data import Pokemon
        pool, level_key = self._surf_table()
        if level_key == self.area_key:
            from src.world import swarms as _swarms   # (a swarm on this town's water, 11-19)
            pool = _swarms.adjust(self.game, pool, self.area_key, "surf")
        pool = seasons.adjust_pool(self.game, regional_forms.extend_pool(self.game, pool), self.area_key)
        if not pool:
            return None
        raw = self.game.loader.fetch_specific(int(__import__("src.pokemon.field_abilities", fromlist=["pick"]).pick(self.game, pool)))
        if not raw:
            return None
        mon = Pokemon(raw, self.game.assets, size_mult=3.125)
        levels.set_wild(self.game, mon, level_key, kind="surf")
        return mon

    def _fishing_pool(self, rod):
        from src.states.overworld.route_actions import RouteActions
        return RouteActions._fishing_pool(self, rod)

    def fish_here(self):
        """Cast into the water beside you: a bite is a wild battle (the town's own rod Pokemon), then back here."""
        spot = self._fish_spot()
        if not spot or self._busy() or self.anim > 0:
            return
        from src.states.overworld.route_actions import RouteActions
        self.walk_goal = None
        self.facing = (spot[0] - self.player[0], spot[1] - self.player[1])
        self._pose_start("fish")   # (your own casting frames, if you have them: Orange 5.7's Ash)
        mon = RouteActions._fish_bite(self)
        if mon is None:
            return self.flash("Not even a nibble...")
        mon._hooked = True   # (on a rod: Galar's Fishing Mark, src/world/galar_marks.py)
        if self._wu_town_swarm(mon, spot, "fish", first=["Oh! A bite!"]):   # (today's swarm on the line: its friends come up too)
            return
        self._remember()

        def bite():
            import random
            from src.states.battle import WildBattleState
            battle = WildBattleState(self.game, mon, self.area_key,
                                     background_image=random.choice(["battle_ocean1.png", "battle_ocean2.png", "battle_ocean3.png"]))
            battle.back_to_town = True
            self.game.change_state(battle)
        self.show_message(["Oh! A bite!"], callback=bite)

    def _buttons(self):
        side = dn.side_buttons(self.game)  # (stacked in the right band, beside the map)
        out = [(side[3].move(0, -70).inflate(0, -14).move(0, 7), "BAG", (198, 132, 60), self._open_bag),  # (Jordan, 11-12: the Bag one press away on the map, with the others)
               (side[3], theme.pokemon_word("POKEMON"), theme.POKEMON, self._open_party),
               (side[2], theme.pokemon_word("POKEDEX"), theme.BAG, self._open_pokedex)]
        if self._fish_spot():   # (beside the water with a rod, as on the routes)
            out.append((side[1], "FISH", (232, 132, 40), self.fish_here))
        from src.world import paldea_jump as _pj   # (Koraidon / Miraidon's jump and glide: 12-20)
        _jb = _pj.button(self)
        if _jb and (_pj.up(self) or len(out) == 3):
            out[3:] = [(side[1], _jb[0], (232, 132, 40), _jb[1])]
        from src.world import paldea_picnic as _pic   # (Paldea's fields: a picnic, Scarlet's own set - G8 12-15)
        from src.world import paldea_photos as _pho   # (Perrin's photo survey in the Timeless Woods: G14 12-15)
        if _pho.on(self):
            out.append((side[0], "PHOTO", (70, 120, 190), lambda: _pho.snap(self)))
        elif _pic.on(self):   # (walking round your own picnic: its menu, 12-15)
            out.append((side[0], "PICNIC", (90, 160, 90), lambda: _pic.menu(self)))
        elif _pic.can(self):
            out.append((side[0], "PICNIC", (90, 160, 90), lambda: _pic.start(self)))
        _rb = _pj.ride_button(self)
        if _rb:   # (on Koraidon / Miraidon, and off: Jordan 12-20)
            out.append((out[0][0].move(0, -56), _rb[0], (150, 80, 170), _rb[1]))
        from src.world import third_cam as _tc
        if _tc.can_swing(self.game) and self._live():   # (12-06, Jordan: turn the camera N / E / S / W - Hisui, Paldea)
            out.append((dn.camera_rect(self.game), "CAMERA " + _tc.swing_name(self), (90, 110, 150), lambda: _tc.swing(self)))
        mega = self._map_mega_button()   # (Jordan 11-15: the MEGA button in towns too; the Mega's own clock carries between areas)
        if mega:
            r, label, col, fn, enabled, sub = mega
            out.append((r, f"{label} {sub}" if not enabled and sub else label, col, fn if enabled else (lambda: None)))
        return out

    # the map's MEGA button, as on the routes (src/states/overworld/overworld_battle.py; src/pokemon/mega_clock.py)
    from src.states.overworld.overworld_battle import OverworldBattles as _OB
    _mega_rect = _OB._mega_rect
    _map_mega_button = _OB._map_mega_button
    _map_mega = _OB._map_mega
    del _OB

    def _camera(self):
        px, py = self.player
        if getattr(self, "_cam_focus", None):   # (a scene looking somewhere else: 5.7's camera pans)
            px, py = self._cam_focus[:2]
        elif self.anim > 0:
            k = 1 - self.anim / STEP
            fx, fy = self.anim_from
            px, py = fx + (px - fx) * k, fy + (py - fy) * k
        cx, cy = px * TILE + TILE / 2, py * TILE + TILE / 2
        _zone = None if getattr(self, "_cam_focus", None) else self._cam_zone(px, py)
        if _zone:   # (a strip where Black 2's camera moves as you cross it: the view slides with you)
            cx, cy = cx + _zone[1][0] * TILE, cy + _zone[1][1] * TILE
        W, H = self._view().size
        mw, mh = self.w * TILE, self.h * TILE  # (the map fills its frame: no black past its edges)
        top = int(((self.town_map or {}).get("view_top") or 0) if not getattr(self, "room", None) and isinstance(getattr(self, "town_map", None), dict) else 0) * TILE
        c3 = getattr(self, "cam3d", None)
        if c3:   # (the view follows you up and down the stairs, and shows the raised ground above row 0)
            cy -= c3.lift(px, py) * TILE
            top, mh = c3.span()
        cx = mw / 2 if mw <= W else min(max(cx, W / 2), mw - W / 2)   # ("view_top": rows left empty above a swapped-in story map)
        cy = (top + mh) / 2 if mh - top <= H else min(max(cy, top + H / 2), mh - H / 2)
        ease = getattr(self, "_cam_ease", None)
        if ease is not None:   # (a scene's pan: the view glides there and back, as the DS camera does)
            return ease
        return cx, cy

    def _cam_tick(self):
        """Once a frame: the view glides toward where it should be while a scene pans it (and back after), and the zoom
        eases toward the map's, its camera zone's or the scene's."""
        now = pygame.time.get_ticks()
        if getattr(self, "_cam_focus", None) or now < getattr(self, "_cam_ease_until", 0):
            self._cam_ease = None
            goal = self._camera()
            cur = getattr(self, "_cam_cur", None) or goal
            cur = (cur[0] + (goal[0] - cur[0]) * 0.12, cur[1] + (goal[1] - cur[1]) * 0.12)
            if abs(cur[0] - goal[0]) < 1 and abs(cur[1] - goal[1]) < 1 and not getattr(self, "_cam_focus", None):
                self._cam_ease_until = 0
            self._cam_ease = cur
            self._cam_cur = cur
        else:
            self._cam_ease = None
            self._cam_cur = self._camera()
        want = getattr(self, "_scene_zoom", None) or self.zoom_now_goal()
        z = getattr(self, "zoom", 1.0)
        self.zoom = want if abs(want - z) < 0.004 else z + (want - z) * 0.1

    def zoom_now_goal(self):
        """The zoom where you stand: a camera zone's (the map's "cameras"), else the map's own (a room's its own)."""
        px, py = self.player
        if self.anim > 0:
            k = 1 - self.anim / STEP
            fx, fy = self.anim_from
            px, py = fx + (px - fx) * k, fy + (py - fy) * k
        _zone = self._cam_zone(px, py)
        return _zone[0] if _zone else getattr(self, "zoom_base", 1.0)

    def _cam_zone(self, fx, fy):
        """(zoom, pan) of the camera zone at (fx, fy), else None (camera3d.camera_zone)."""
        from src.dungeon import camera3d as _c3
        return _c3.camera_zone(getattr(self, "cameras", None), fx, fy)

    def npc_zoom(self, z):
        """A scene moves the camera in or out (None or 1: back to the map's)."""
        self._scene_zoom = float(z) if z and float(z) != 1.0 else None

    def _view(self):
        if getattr(self, "_view_override", None) is not None:   # (drawing zoomed: the smaller picture that's scaled up into the frame)
            return self._view_override
        return dn.map_view(self.game)  # (the map's frame: src/states/overworld/dungeon.py)

    def _origin(self):
        cx, cy = self._camera()
        v = self._view()
        return int(v.centerx - cx) + dn.shake_dx(self), int(v.centery - cy)

    def shake(self, ms=700):
        """The screen shakes a moment (a story scene's tremor)."""
        self._shake_until = pygame.time.get_ticks() + int(ms)

    def _tile_at(self, pos):
        if self._live():   # (the live camera: the tile under the finger, on the ground where you stand)
            v = self._view()
            hit = self._live()[0].pick(v.size, self._live_cam(), pos[0] - v.x, pos[1] - v.y, self._live_height(*self.player))
            return self._live()[0].tile_of(hit[0], hit[2], tuple(self.player)) if hit else tuple(self.player)
        z = getattr(self, "zoom", 1.0)
        if abs(z - 1.0) > 0.01:   # (the camera zoomed: the point in the map's own picture first)
            v = self._view()
            self._view_override = pygame.Rect(0, 0, round(v.w / z), round(v.h / z))
            try:
                ox, oy = self._origin()
            finally:
                self._view_override = None
            pos = ((pos[0] - v.x) / z, (pos[1] - v.y) / z)
        else:
            ox, oy = self._origin()
        ox -= dn.shake_dx(self)
        if getattr(self, "cam3d", None):   # (raised ground is drawn higher: the tile whose lifted square is under the finger)
            return self.cam3d.tile_at(pos[0] - ox, pos[1] - oy)
        return int((pos[0] - ox) // TILE), int((pos[1] - oy) // TILE)

    def _facing_tile(self):
        from src.world import third_cam   # (facing a diagonal: the tile that way, 12-06)
        f = third_cam.face8(self)
        ahead = (self.player[0] + f[0], self.player[1] + f[1])
        if self._live() and third_cam.free_walk(self):   # (off the grid, at any angle: someone or something a little to one side will do)
            there = lambda t: t in self._people() or t in self.signs or t in self.doors
            if not there(ahead):
                side = [(f[0], 0), (0, f[1])] if f[0] and f[1] else [(f[0] or i, f[1] or i) for i in (-1, 1)]
                ahead = next((t for t in ((self.player[0] + a, self.player[1] + b) for a, b in side) if there(t)), ahead)
        return ahead

    def handle_events(self, events):
        if self.mode in ("WALKUP", "SWARM") and not self.npc_active:   # (a swarm walking up, or battling you on the map)
            for e in events:
                if self.mode == "SWARM":
                    self._sw_event(e)
            return
        from src.world import third_cam as _tcm   # (middle mouse held: the camera turned freely, 12-10 - talking or walking)
        events = [e for e in events if not _tcm.mouse(self, self.game, e, self._live())]
        if self._busy():
            return super().handle_events(events)
        from src.world import paldea_jump as _pj   # (Koraidon / Miraidon's jump and glide: B or Space, 12-20)
        for e in events:
            if _pj.event(self, e):
                continue
            if e.type == pygame.KEYDOWN:
                if e.key in KEYS:
                    self.walk_goal = None
                    self._tp_hold = None   # (a new press: its way from where you face now)
                    if __import__("src.world.free_move", fromlist=["on"]).on(self):
                        continue   # (free movement: the held arrows walk you each frame - update)
                    from src.world import third_cam as _tc   # (two arrows held: the diagonal, 12-06)
                    self.step(*(_tc.screen_way(KEYS, KEYS[e.key]) if self._live() else KEYS[e.key]), by_key=True)
                elif e.key == pygame.K_b and __import__("src.world.galar_bike", fromlist=["here"]).here(self):
                    from src.world import galar_bike as _gbike   # (B: the Rotom Bike's turbo boost, Galar G11 batch 2)
                    if not _gbike.boost(self):
                        self.flash("The turbo is still recharging...") if hasattr(self, "flash") else None
                elif e.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_f):
                    t = self._facing_tile()
                    _pk = __import__("src.world.pika_talk", fromlist=["at"]).at(self, t)
                    if getattr(self, "_picnic", None) and __import__("src.world.paldea_picnic", fromlist=["touch"]).touch(self, t):
                        return   # (your own picnic: its table, or one of your Pokemon - Paldea 12-15)
                    if _pk is not None:   # (Yellow: turn round to the rowdy Pikachu and it shows how it feels; Kanto G7)
                        __import__("src.world.pika_talk", fromlist=["speak"]).speak(self, _pk)
                    elif t in self.signs:
                        self._read(t)
                    elif t in self._people():
                        self._talk(t)
                    elif t in self.doors:
                        self._enter(t)
                    elif self._fish_spot() == t:
                        self.fish_here()
                    elif __import__("src.world.honey_trees", fromlist=["ahead"]).ahead(self):   # (a Honey Tree: Route 205's north one, on Eterna's map)
                        from src.world import honey_trees as _ht
                        _ht.slather(self, _ht.ahead(self))
                    else:
                        _pj.act(self, e)
                elif e.key == pygame.K_j:
                    __import__("src.world.journal_news", fromlist=["event"]).event(self, e)   # (the Journal, at what's new; Jordan 12-20)
                    return
                elif e.key == pygame.K_q:
                    __import__("src.world.guide_look", fromlist=["ask"]).ask(self)   # (the way to go: Jordan 12-16)
                elif e.key == pygame.K_p:
                    self._open_party()
                elif e.key == pygame.K_c and self._live():   # (the camera a quarter round: Hisui, Paldea - third_cam.swing)
                    from src.world import third_cam as _tc
                    if _tc.can_swing(self.game):
                        _tc.swing(self)
                        self._tp_hold = None
                elif e.key in (pygame.K_ESCAPE, pygame.K_m) and self.hud_buttons:
                    self.hud_buttons[0].callback()  # MENU
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if any(b.rect.collidepoint(e.pos) for b in self.hud_buttons):
                    continue
                if __import__("src.world.journal_news", fromlist=["event"]).event(self, e):
                    return
                if __import__("src.world.guide_arrow", fromlist=["event"]).event(self, e):
                    continue
                jr = self._journal_rect()
                if jr is not None and jr.collidepoint(e.pos):  # (a tap on the mission: the Journal)
                    from src.states.systems.journal import JournalState
                    self.game.change_state(JournalState(self.game, self))
                    return
                hit = next((b for b in self._buttons() if b[0].collidepoint(e.pos)), None)
                if hit:
                    hit[3]()
                    return
                from src.states.overworld import stream_overlay as _so
                if _so.tap(self, self._view(), e.pos):   # (a tap on the livestream window folds it or opens it)
                    continue
                goal = self._tile_at(e.pos)
                if self._minimap_rect().collidepoint(e.pos) or not self._view().collidepoint(e.pos):
                    continue  # (the black round the map: nothing there)
                self.tap_mark = [goal, bool(self._open(goal)) or goal in self.doors or goal in self.signs or goal in self._people(), 12]
                if goal == self.player:
                    continue
                if getattr(self, "_picnic", None) and abs(goal[0] - self.player[0]) <= 2 and abs(goal[1] - self.player[1]) <= 2 \
                        and __import__("src.world.paldea_picnic", fromlist=["touch"]).touch(self, goal):
                    return   # (a tap on one of your Pokemon by you, or the table: Paldea's picnic, 12-15)
                if abs(goal[0] - self.player[0]) + abs(goal[1] - self.player[1]) == 1 and not self._busy() \
                        and __import__("src.world.pika_talk", fromlist=["at"]).at(self, goal) is not None:
                    self.walk_goal = None   # (a tap on the rowdy Pikachu beside you: turn to it and it answers - Yellow, Kanto G7)
                    self.facing = (goal[0] - self.player[0], goal[1] - self.player[1])
                    __import__("src.world.pika_talk", fromlist=["speak"]).speak(self, __import__("src.world.pika_talk", fromlist=["at"]).at(self, goal))
                elif abs(goal[0] - self.player[0]) + abs(goal[1] - self.player[1]) == 1:
                    self.walk_goal = None
                    self.step(goal[0] - self.player[0], goal[1] - self.player[1])
                    if self.player != goal and self.anim == 0 and not self._busy() and self._fish_spot() == goal \
                            and not self._open(goal):
                        self.toast_timer = 0   # (a tap on water beside you that you can't walk onto: fish, as on the routes)
                        self.fish_here()
                elif goal in self.doors or goal in self._people() or goal in self.signs or self._open(goal):
                    self.walk_goal = goal
                self._map_press = True  # (held: it keeps walking toward the finger)
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                self._map_press = False

    def update(self):
        from src.states.overworld import stream_overlay as _so
        _so.tick(self)
        __import__("src.world.seamless", fromlist=["tick"]).tick(self)   # (the seamless trial: Galar's town edges, 12-18)   # (a livestream over the map - Iono's Gym Test: its chat moves on, even while someone talks)
        if self.npc_active:
            return super().update()
        self._npc_tick()
        self._wu_leavers_tick()   # (a swarm running off)
        if self.mode in ("WALKUP", "SWARM"):   # (a swarm walking up to you; its battle on the map: wild_walkup.py)
            if self.anim > 0:
                self.anim = max(0, self.anim - 1)
            self._wu_tick() if self.mode == "WALKUP" else self._sw_tick()
            return
        if getattr(self, "_ride", None):   # (riding a cocoon's thread: Castelia Gym)
            return self._ride_tick()
        if getattr(self, "_dride", None):   # (riding a dragon head: Drayden's Gym)
            from src.world import drayden_gym as _dg
            return _dg.tick(self)
        if getattr(self, "_climb", None):   # (up or down the lighthouse's ladder: src/world/ladder_climb.py)
            from src.world import ladder_climb as _lc
            return _lc.tick(self)
        if not self._busy() and getattr(self, "_phone_area", None) != self.area_key:   # (the phone: a call as you arrive; src/world/phone.py)
            self._phone_area = self.area_key
            from src.world import phone as _phone, vs_seeker as _vs
            _lines = _phone.ring(self.game, self.area_key, town=True) or _vs.gift(self.game, self.area_key)   # (the VS Seeker: Vermilion, or a 2nd badge)
            if _lines:
                self.show_message(_lines)
        if self.toast_timer > 0:
            self.toast_timer -= 1
        if self.banner > 0:
            self.banner -= 1
        if getattr(self, "sign", None):
            self.sign.tick(busy=bool(self.npc_active))   # (a text box up: Gen 4's plate and Orre's window go)
        if not self._busy():   # (what the old in-between screen said: said here on arrival, src/vfx/area_changes.py)
            from src.vfx import area_changes as _ac
            _said = _ac.take_arrival_lines(self.game, self.area_key)
            if _said:
                self.show_message(_said)
        if getattr(self, "gusts", None):   # (a gust blowing you back: no other moves till it's done - Mistralton Gym)
            from src.world import gusts as _gusts
            if _gusts.tick(self):
                return
        if getattr(self, "teacup", None):   # (riding Stow-on-Side Gym's teacup: it slides on downhill, hands fling it - Galar 12-09)
            from src.world import galar_teacup as _tcup
            if _tcup.tick(self):
                return
        from src.world import paldea_jump as _pj   # (Koraidon / Miraidon's jump and glide: 12-20)
        _pj.tick(self)
        from src.world import free_move as _fm   # (free movement, off the grid: Kalos first - src/world/free_move.py, 12-07)
        _free = _fm.on(self)
        if not _free:
            _fm.off(self)
        if self.anim > 0:
            self.anim = max(0, self.anim - dn._run_pace(self, self._may_run() or __import__("src.world.paldea_jump", fromlist=["fast"]).fast(self) or self._may_skate()))   # (Shift held: running, Jordan 11-14;
            #  Kalos's Roller Skates: always, 11-29)
            if not (_free and _fm.gliding(self)):   # (walked onto freely: the step's frames are only your legs and your Pokemon)
                return
        if getattr(self, "_slide", None) and not self._busy():   # (on ice: on you slide, the keys can't stop you)
            return self._slide_on()
        if _free and not self._busy() and _fm.tick(self):
            self.walk_goal = None
            return
        if not self._busy():  # held down: keep walking (a key), or keep heading for the finger
            way = held_way(KEYS)
            if way and self._live():   # (two arrows held: the diagonal, 12-06)
                from src.world import third_cam as _tc
                way = _tc.screen_way(KEYS, way)
            if way:
                self.walk_goal = None
                return self.step(*way, by_key=True)
            at = held_pointer() if getattr(self, "_map_press", False) else None
            if at is None:
                self._map_press = False
            elif self._view().collidepoint(at):
                goal = self._tile_at(at)
                if goal != self.player and (self._open(goal) or goal in self.doors or goal in self._people()):
                    self.walk_goal = goal
        if self.walk_goal and not self._busy():
            path = self._path(self.walk_goal)
            if not path:
                self.walk_goal = None
                return
            nxt = path[0]
            if nxt == self.walk_goal and (nxt in self.doors or nxt in self._people() or nxt in self.signs):
                self.walk_goal = None
            self.step(nxt[0] - self.player[0], nxt[1] - self.player[1])
            if self.player == self.walk_goal:
                self.walk_goal = None

    # ---------------------------------------------------------------- drawing
    def lead(self):
        team = self.game.story_manager.player_team
        return next((p for p in team if p and p.current_hp > 0), team[0] if team else None)

    # ---- Pokemon walking in a line behind your own (Paldea 12-07: Artazon's Sunflora, Brassius's Gym test). The map's
    # "trail_followers": {"species": id, "flags": [...], "while": [flags], "until": flag}: one of that species for each of
    # its flags set, while "while" all hold and till "until". Each steps where the one ahead of it stood.
    TRAIL_MAX = 12

    def trail_followers(self):
        tf = (getattr(self, "town_map", None) or {}).get("trail_followers")
        if not tf:
            return []
        fl = self.game.story_manager.story_flags
        if not all(fl.get(f) for f in tf.get("while") or []) or (tf.get("until") and fl.get(tf["until"])):
            return []
        return [int(tf["species"])] * min(self.TRAIL_MAX, sum(1 for f in tf.get("flags") or [] if fl.get(f)))

    def _trail_step(self):
        """Your Pokemon is about to step on: the line behind it moves up a place (the first takes its spot)."""
        t = getattr(self, "_ftrail", None)
        if not t or abs(t[0][0] - self.partner[0]) + abs(t[0][1] - self.partner[1]) > 2:
            t = [tuple(self.partner)] * self.TRAIL_MAX
        self._ftrail_from = list(t)
        self._ftrail = [tuple(self.partner)] + t[:-1]

    def _trail_spots(self, k, back=0):
        """[(species, x, y, facing)] for the line behind your Pokemon, part way (k) through the step, nearest first; back:
        each drawn that many places further down the line (3D, where your Pokemon itself is drawn a tile back)."""
        mons = self.trail_followers()
        t, tf = getattr(self, "_ftrail", None), getattr(self, "_ftrail_from", None)
        if not mons or not t or not tf or abs(t[0][0] - self.partner[0]) + abs(t[0][1] - self.partner[1]) > 2:
            return []
        out = []
        for i, sp in enumerate(mons):
            if i + back >= len(t):
                break
            (ax, ay), (bx, by) = tf[i + back], t[i + back]
            if (bx, by) in (tuple(self.partner), tuple(self.player)) or (i and (bx, by) == t[i - 1]):
                continue   # (not out yet: they come out from behind)
            ahead = t[i + back - 1] if i + back else tuple(self.partner)
            way = (ahead[0] - bx, ahead[1] - by)
            way = (max(-1, min(1, way[0])), 0) if way[0] else (0, max(-1, min(1, way[1])) or 1)
            out.append((sp, ax + (bx - ax) * k, ay + (by - ay) * k, way))
        return out

    def follower(self):
        """The Pokemon walking behind you: the rowdy Pikachu whenever it's in the party (Yellow), else your lead."""
        if getattr(self, "_picnic", None):   # (out at the picnic with the rest: Paldea, 12-15)
            return None
        if getattr(self.game, "fly_lift", None):   # (in its Ball while Fly's scene carries you)
            return None
        from src.pokemon import rowdy
        if getattr(self, "teacup", None):   # (riding Stow-on-Side Gym's teacup alone: none behind you, as in Shield - 12-09)
            from src.world import galar_teacup as _tcup
            if _tcup.course(self) is not None:
                return None
        from src.world import rides, paldea_synchro
        if rides.on_partner(self) or paldea_synchro.on(self):   # (it carries you: Kanto, 12-12; synced, it's you: Paldea G11, 12-15)
            return None
        return rowdy.in_party(self.game.story_manager) or self.lead()

    GATE_ARMS = [[1, 0, 1, 0, 0, 0, 0, 0], [1, 1, 1, 0, 0, 0, 0, 0], [1, 0, 1, 1, 0, 0, 0, 0], [1, 1, 1, 1, 0, 0, 0, 0],
                 [1, 0, 1, 0, 1, 0, 0, 0], [1, 1, 1, 0, 1, 0, 0, 0], [1, 0, 1, 1, 1, 0, 0, 0], [1, 0, 1, 0, 1, 1, 0, 0]]  # (Emerald's own: per shape, N E S W arms, 1 or 2 long)
    GATE_DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    # (Emerald's own, ROM 0x592038 / 0x592058: the tile each arm's near and far half sweeps through, turning each way)
    GATE_SWEEP_CW = [(0, -1), (1, -2), (0, 0), (1, 0), (-1, 0), (-1, 1), (-1, -1), (-2, -1)]
    GATE_SWEEP_ACW = [(-1, -1), (-1, -2), (0, -1), (1, -1), (0, 0), (0, 1), (-1, 0), (-2, 0)]

    def _gate_turn(self, i):
        g = self.turnstiles["gates"][i]
        return int(self.game.story_manager.story_flags.get(f"{self.turnstiles['flag']}_{i}", g["orient"])) % 4

    def _gate_arms(self, i, turn=None):
        """A gate's arms now: [(direction, length)]; its pivot is the top-left corner of its tile "at"."""
        g = self.turnstiles["gates"][i]
        turn = self._gate_turn(i) if turn is None else turn
        row = self.GATE_ARMS[g["shape"]]
        return [((d + turn) % 4, 2 if row[d * 2 + 1] else 1) for d in range(4) if row[d * 2]]

    def _gate_edges(self):
        """The tile edges the gates' arms lie on: {frozenset(tile, tile): (gate, arm direction, its length)}."""
        out = {}
        for i, g in enumerate(self.turnstiles["gates"]):
            px, py = g["at"]
            for d, n in self._gate_arms(i):
                for k in range(1, n + 1):
                    a, b = {0: ((px - 1, py - k), (px, py - k)), 2: ((px - 1, py + k - 1), (px, py + k - 1)),
                            1: ((px + k - 1, py - 1), (px + k - 1, py)), 3: ((px - k, py - 1), (px - k, py))}[d]
                    out[frozenset((a, b))] = (i, d, n)
        return out

    def _turn_gate(self, arm, move):
        """Walking across an arm pushes its gate a quarter turn (its way: the side you push from), if every arm has room
        to swing (Emerald's: the tiles each arm sweeps through)."""
        i, d, _n = arm
        ax, ay = self.GATE_DIRS[d]
        cw = ax * move[1] - ay * move[0] > 0
        if ax * move[1] - ay * move[0] == 0:
            return False
        px, py = self.turnstiles["gates"][i]["at"]
        sweep = self.GATE_SWEEP_CW if cw else self.GATE_SWEEP_ACW
        for d0, n in self._gate_arms(i):
            for k in range(n):
                ox, oy = sweep[d0 * 2 + k]
                t = (px + ox, py + oy)
                if not (0 <= t[0] < self.w and 0 <= t[1] < self.h) or self.rows[t[1]][t[0]] != "." or t in self._people():
                    return False
        flags = self.game.story_manager.story_flags
        flags[f"{self.turnstiles['flag']}_{i}"] = (self._gate_turn(i) + (1 if cw else -1)) % 4
        return True

    def _gate_pieces(self):
        """Emerald's own gate pictures (kanto_handoff em_gate_art.py): a short arm, a long arm (pointing north, the pivot at
        their bottom edge) and the pivot, at this map's scale; each arm turned to each way it can point."""
        cache = self.game.__dict__.setdefault("_gate_pieces", {})
        if TILE not in cache:
            k = TILE / 16
            load = lambda n: pygame.image.load(char_sheet(self.game, f"em_gate_{n}.png")).convert_alpha()
            arms = {}
            for n, name in ((1, "arm1"), (2, "arm2")):
                img = load(name)
                img = pygame.transform.scale(img, (round(img.get_width() * k), round(img.get_height() * k)))
                arms[n] = {d: pygame.transform.rotate(img, (0, -90, 180, 90)[d]) for d in range(4)}
            piv = load("pivot")
            cache[TILE] = (arms, pygame.transform.scale(piv, (round(piv.get_width() * k), round(piv.get_height() * k))))
        return cache[TILE]

    def _draw_gates(self, screen, ox, oy):
        try:
            arms, piv = self._gate_pieces()
        except (pygame.error, FileNotFoundError):
            return
        for i, g in enumerate(self.turnstiles["gates"]):
            c = (ox + g["at"][0] * TILE, oy + g["at"][1] * TILE)
            for d, n in self._gate_arms(i):
                img = arms[n][d]
                r = img.get_rect()
                setattr(r, ("midbottom", "midleft", "midtop", "midright")[d], c)
                screen.blit(img, r)
            screen.blit(piv, piv.get_rect(center=c))

    def _step_ice(self, t):
        """Onto thin ice (the room's "thin_ice": {"sections": [{"tiles", "flag"}], "fall": the room below, "lines"}): it
        cracks; a cracked one breaks, and you fall to the same spot below. Every tile of a section cracked: its flag (its
        stairs open). True if you fell."""
        ice = self.thin_ice
        cracked = self.__dict__.setdefault("_ice_cracked", set())
        sec = next((s for s in ice["sections"] if list(t) in s["tiles"]), None)
        if sec is None:
            return False
        if tuple(t) in cracked:
            spot = tuple(t)
            self._go(ice["fall"], "")
            self.player = self.partner = self.partner_from = self.anim_from = spot
            self.anim = 0
            self._remember()
            self.flash("The ice broke! You fell to the floor below!", 120)
            return True
        cracked.add(tuple(t))
        flags = self.game.story_manager.story_flags
        if not flags.get(sec["flag"]) and all(tuple(v) in cracked for v in sec["tiles"]):
            flags[sec["flag"]] = True
            keep = (self.player, self.facing)
            self._from_art(self.town_map["rooms"][self.room] if self.room else self.town_map)
            self.player, self.facing = keep
            self.flash("Every tile is cracked! The stairs opened!", 120)
        return False

    def _draw_ice(self, screen, at):
        for t in getattr(self, "_ice_cracked", ()):
            r = at(t)
            c = (236, 248, 255)
            pygame.draw.line(screen, c, (r.x + r.w * 0.2, r.y + r.h * 0.25), (r.centerx, r.centery), 2)
            pygame.draw.line(screen, c, (r.centerx, r.centery), (r.right - r.w * 0.15, r.y + r.h * 0.4), 2)
            pygame.draw.line(screen, c, (r.centerx, r.centery), (r.x + r.w * 0.45, r.bottom - r.h * 0.15), 2)
            pygame.draw.line(screen, (150, 190, 220), (r.x + r.w * 0.45, r.bottom - r.h * 0.15), (r.x + r.w * 0.2, r.bottom - r.h * 0.3), 2)

    def _rot_bars(self):
        """Where the rotating puzzle's blocks stand now (the room's "rotators": {"blocks": {colour: [[TL, BL, BR, TR], ...]}
        each square's corners in the order its arrows carry a block round, "objects": the blocks' first spots, "switches":
        {"x,y": colour}, "flag", "look", "lines"}): each block, as many corners on round its square as its colour's switches
        have been stepped on."""
        rot = getattr(self, "rotators", None)
        if not rot:
            return {}
        flags = self.game.story_manager.story_flags
        out = {}
        for x, y in rot["objects"]:
            spot = (x, y)
            for colour, squares in rot["blocks"].items():
                for sq in squares:
                    cyc = [tuple(c) for c in sq]
                    if spot in cyc:
                        turns = int(flags.get(f"{rot['flag']}_{colour}", 0)) % 4
                        spot = cyc[(cyc.index(spot) + turns) % 4]
            out[spot] = {"look": rot.get("look", "boulder"), "lines": rot.get("lines") or ["It won't budge."]}
        return out

    def _slide_on(self):
        """One more tile of a slide on ice (a room's "slide_ice"): on that way till a wall, a person or plain floor stops you. A bar
        with "smash" (its flag) in the way is crushed by your slide and you carry on: Snowpoint Gym's snowballs, Platinum (11-24)."""
        d, self._slide = self._slide, None
        _ways = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}
        for _st in getattr(self, "slide_turns", None) or ():   # (a curve's pocket: into one arm, out the way it opens)
            if tuple(_st["at"]) == tuple(self.player) and (not _st.get("when") or self._shown(_st["when"])):
                _fl = (_st.get("fling") or {}).get({v: k for k, v in _ways.items()}.get(tuple(d)))
                if _fl:   # (bounced off the curve's rail, through the air to its blue tile: Icirrus Gym, White)
                    return self._leap(tuple(_fl[:2]), _ways[_fl[2]])
                _out = (_st.get("turn") or {}).get({v: k for k, v in _ways.items()}.get(tuple(d)))
                if _out:
                    d = _ways[_out]
                    self.facing = d
                break
        nxt = (self.player[0] + d[0], self.player[1] + d[1])
        bar = (getattr(self, "barred", None) or {}).get(nxt)
        if bar and bar.get("smash"):
            self.game.story_manager.story_flags[bar["smash"]] = True
            self.barred = {tuple(t): b for b in self._bar_list if not self._bar_met(b) and self._bar_here(b) for t in b.get("tiles", [])}
            self.barred.update(self._rot_bars())
            self.flash((bar.get("smashed") or ["The snowball was crushed!"])[0], 80)
        if self._open(nxt) and nxt not in self.doors and nxt not in self.signs:
            self.walk_goal = None
            self._step_tile(*d)

    def _leap(self, to, d):
        """Off a ramp: through the air to `to`, then on sliding that way if it's ice (Icirrus Gym, Pokemon White)."""
        from src.world import paldea_rides as _prd
        self.walk_goal = None
        self.facing = d
        self.anim_from = self.player
        self.anim = _prd.take_off(self, tuple(self.player), tuple(to), "leap", self._live_height if self._live() else None)
        self.partner_from, self.partner = self.partner, tuple(to)
        self.player = tuple(to)
        self._remember()
        grid = getattr(self, "grid", None)
        self._slide = d if getattr(self, "slide_ice", None) and grid and grid[to[1]][to[0]] == "%" else None

    def _step_switch(self, t):
        fl = (getattr(self, "flips", None) or {}).get("%d,%d" % tuple(t))
        if fl:   # (a switch: its flag flips, and what stands by that flag moves - Icirrus Gym's curves)
            flags = self.game.story_manager.story_flags
            flags[fl["flag"]] = not flags.get(fl["flag"])
            self.barred = {tuple(tl): bar for bar in getattr(self, "_bar_list", []) if not self._bar_met(bar) and self._bar_here(bar) for tl in bar.get("tiles", [])}
            self.barred.update(self._rot_bars())
            self.flash((fl.get("lines") or ["Click!"])[0], 90)
            return
        rot = getattr(self, "rotators", None)
        if rot and "%d,%d" % tuple(t) in rot.get("switches", {}):  # (a coloured switch: that colour's blocks go round one corner)
            colour = rot["switches"]["%d,%d" % tuple(t)]
            flags = self.game.story_manager.story_flags
            key = f"{rot['flag']}_{colour}"
            flags[key] = (int(flags.get(key, 0)) + 1) % 4
            self.barred = {tuple(tl): bar for bar in getattr(self, "_bar_list", []) if not self._bar_met(bar) and self._bar_here(bar) for tl in bar.get("tiles", [])}
            self.barred.update(self._rot_bars())
            self.flash("Click! The blocks turned!")
            return
        self._mauville_switch(t)

    def _mauville_switch(self, t):
        """On a floor switch (the room's "switches": {"tiles", "flag" flipped, "pressed": the flag that keeps which one is
        down, "start": the one down to begin with, "lines"}): if it isn't down already, it goes down, the rest pop up, and
        the flag flips (the room's barriers and its picture with it)."""
        sw = getattr(self, "switches", None)
        if not sw:
            return
        tiles = [tuple(v) for v in sw["tiles"]]
        if tuple(t) not in tiles:
            return
        flags = self.game.story_manager.story_flags
        i = tiles.index(tuple(t)) + 1
        if flags.get(sw["pressed"], sw.get("start", 0)) == i:
            return
        flags[sw["pressed"]] = i
        flags[sw["flag"]] = not flags.get(sw["flag"])
        self._from_art(self.town_map["rooms"][self.room] if self.room else self.town_map)
        self.flash((sw.get("lines") or ["Click! The barriers changed!"])[0])

    def _gym_ambush_due(self):
        """The Gym's story battle at its door is still to come (its pre_battle_event's flag), before the region's first badge."""
        pe = (self.area_data.get("gym") or {}).get("pre_battle_event") or {}
        if not pe.get("trainer"):
            return False
        story = self.game.story_manager
        if story.badges.get(story.get_current_region()):
            return False
        on = bool(story.story_flags.get(pe.get("flag_check")))
        return (not on) if pe.get("invert_flag") else on

    def start_gym_battle(self):
        """The Leader, in their Gym's room: they want a game first (src/states/overworld/gym_lobby.py leader_in_room). A town
        whose map says "gym_here" is its own Gym, out in the open: Spikemuth's street, Galar 12-06 (no stadium - Piers's stage)."""
        room = getattr(self, "room", None)
        if (room and str(room).startswith(("gym", "league"))) or (not room and (getattr(self, "town_map", None) or {}).get("gym_here")):
            from src.states.overworld.gym_lobby import leader_in_room
            if self.gym_closed() or (self.area_data.get("gym") or {}).get("pre_battle_event"):
                return super().start_gym_battle()  # (not yet: the Gym's own "come back later"; a story battle first)
            return leader_in_room(self)
        return super().start_gym_battle()

    def light_radius(self):
        """A dark room's light, in tiles (None: fully lit): its "radius" list by how many of its "flags" are set. A room
        with "lit" sections keeps its first radius round you: the sections do the rest (_lit_sections)."""
        d = self.dark or {}
        flags = self.game.story_manager.story_flags
        n = sum(1 for f in d.get("flags", []) if flags.get(f))
        radii = d.get("radius") or [2]
        if n >= len(radii):
            return None
        return radii[0] if d.get("lit") else radii[n]

    def _lit_sections(self):
        """A dark room's sections lit now: its "lit" [[x0, y0, x1, y1, flag or null], ...] whose flag is set (or none) - Black 2's
        Nimbasa Gym, a new part of the catwalk lit as you reach each trainer (gym_elec.c; Unova 11-23)."""
        flags = self.game.story_manager.story_flags
        return [tuple(int(v) for v in sec[:4]) for sec in ((self.dark or {}).get("lit") or [])
                if len(sec) >= 4 and (len(sec) < 5 or not sec[4] or flags.get(sec[4]))]

    def _draw_dark(self, screen, view, centre, at=None):
        r = self.light_radius()
        if r is None:
            return
        veil = pygame.Surface(view.size, pygame.SRCALPHA)
        veil.fill((0, 0, 0, 250))
        cx, cy = centre[0] - view.x, centre[1] - view.y
        rad = int(r * TILE)
        for i in range(6):  # (a soft edge)
            pygame.draw.circle(veil, (0, 0, 0, 250 - 40 * (i + 1)), (cx, cy), max(1, rad - i * TILE // 8))
        if at is not None:   # (lit sections: each a rectangle of tiles cut out of the veil, soft-edged like the circle)
            for x0, y0, x1, y1 in self._lit_sections():
                a, b = at((min(x0, x1), min(y0, y1))), at((max(x0, x1), max(y0, y1)))
                box = pygame.Rect(a.x - view.x, a.y - view.y, b.right - a.x, b.bottom - a.y)
                cut = pygame.Surface(view.size, pygame.SRCALPHA)
                cut.fill((0, 0, 0, 250))
                for i in range(6):
                    pygame.draw.rect(cut, (0, 0, 0, 250 - 40 * (i + 1)), box.inflate(TILE // 2 - i * TILE // 8, TILE // 2 - i * TILE // 8))
                veil.blit(cut, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)   # (the darker of the two never wins: either light shows)
        screen.blit(veil, view.topleft)

    def _draw_story_weather(self, screen, view):
        """Weather the story brings to a town, drawn over it outdoors (the area's "story_weather" with "show": "snow": Orange
        5.7's storm over Shamouti during the spheres story; src/world/seasons.py story_weather): a grey sky and falling snow."""
        from src.world import seasons, weather_fx as _wfx
        _fx = _wfx.map_fx(self.game, self.area_key, room=getattr(self, "room", None) or None, pos=tuple(getattr(self, "player", ()) or ()))
        if _fx:   # (the place's own look: Emerald's fog in Lavaridge Gym's steam - G5)
            _wfx.draw_fx(screen, view, _fx)
        from src.world import seasons
        w = seasons.story_weather(self.game, self.area_key)
        if getattr(self, "room", None):
            return
        if not w or w.get("show") not in ("snow", "rain"):
            from src.world import weather_fx   # (12-01: the day's weather - rain, sun, sand, snow - over the town: src/world/weather_fx.py)
            _w = weather_fx.shown(self.game, self.area_key)
            _l = self._live() if _w else None
            if _w and not (_l and getattr(_l[0], "indoor", False)):   # (a tower or a cave walked as a town: no sky)
                weather_fx.draw(screen, view, _w)
            return
        if w.get("show") == "rain":   # (5.7's heavy rain over Shamouti while you look for the Fire Sphere: dark sky, streaks)
            veil = pygame.Surface(view.size, pygame.SRCALPHA)
            veil.fill((30, 40, 60, 90))
            t = pygame.time.get_ticks()
            for i in range(160):
                x = (i * 97 + int(t * 0.25)) % (view.w + 40) - 20
                y = (i * 61 + int(t * (0.9 + (i % 4) * 0.1))) % view.h
                pygame.draw.line(veil, (200, 215, 240, 170), (x, y), (x - 5, y + 14), 2)
            screen.blit(veil, view.topleft)
            return
        veil = pygame.Surface(view.size, pygame.SRCALPHA)
        veil.fill((60, 70, 95, 95))
        t = pygame.time.get_ticks()
        for i in range(140):   # (each flake drifts down and a little sideways, wrapping round the view)
            sp = 0.04 + (i % 5) * 0.012
            x = (i * 137 + int(t * sp * 0.4) + int(6 * ((t // 400 + i) % 3))) % view.w
            y = (i * 89 + int(t * sp)) % view.h
            pygame.draw.circle(veil, (245, 248, 255, 220), (x, y), 2 if i % 3 else 3)
        screen.blit(veil, view.topleft)

    def draw(self):
        # (Jordan, 11-12: no separate scene for someone you talk to: no other background, no picture sliding in. They speak from the map)
        screen = self.game.screen
        fonts = self.game.assets.fonts
        view = self._view()
        screen.fill(dn.FRAME_BLACK)
        z = 1.0 if self._live() else getattr(self, "zoom", 1.0)   # (the live camera has its own distance: no picture zoom)
        if abs(z - 1.0) > 0.01:   # (the camera in closer or further: the map drawn into a smaller or bigger picture, scaled into the frame)
            small = pygame.Rect(0, 0, max(1, round(view.w / z)), max(1, round(view.h / z)))
            off = pygame.Surface(small.size)
            self._view_override = small
            try:
                self._cam_tick()
                self._draw_world(off, small, fonts)
            finally:
                self._view_override = None
            screen.blit(pygame.transform.smoothscale(off, view.size), view.topleft)
        else:
            self._cam_tick()
            self._draw_world(screen, view, fonts)
        if not self._live():   # (12-10: a story night on the flat map - src/world/night_tint.py; the live view tints in 3D)
            from src.world import night_tint
            night_tint.overlay(screen, view, night_tint.of_state(self))
        _sc = getattr(self, "scenes", None)
        if _sc is not None and getattr(_sc, "fade_left", 0) > 0 and _sc.fade_n:   # (a scene's fade: to black and back, G10)
            half = _sc.fade_n / 2.0
            _dark = pygame.Surface(view.size)
            _dark.set_alpha(int(255 * max(0.0, 1.0 - abs(_sc.fade_left - half) / half)))
            screen.blit(_dark, view.topleft)
        dn.draw_frame(screen, view)
        if getattr(self.game, "fly_bare", False):   # (Fly's scene: the map alone - src/states/systems/fly_scene.py)
            return
        self._draw_hud(screen, fonts)
        from src.world import funfest as _ff
        _ff.hud(self.game, screen)   # (a Funfest Mission's name, score and time)
        if self.mode == "SWARM" and getattr(self, "_wu_at", None):   # (the swarm's battle over the map)
            self._draw_swarm(screen, lambda x, y: self._wu_at((x, y)))
        if self.hover_menu_active and self.hover_bg_rect:
            theme.draw_panel(screen, self.hover_bg_rect, radius=12, tab=False)
        if self.npc_active and self.npc_dialogue:
            self.npc_dialogue.draw(screen)
        if getattr(self, "_pika_face", None):   # (Yellow's Pikachu: its face over its words, gone with them - src/world/pika_talk.py)
            __import__("src.world.pika_talk", fromlist=["draw_face"]).draw_face(self, screen)
        self.game.ui_manager.draw(screen)

    def _draw_world(self, screen, view, fonts):
        """The map in its frame: ground, people, buildings, tags, the guide (draw() adds the frame and the HUD)."""
        screen.fill((10, 14, 24), view)
        screen.set_clip(view)  # (the map stays in its frame)
        if __import__("src.world.oras_stage", fromlist=["draw"]).draw(self, screen, view, fonts) is not None:   # (12-14, Hoenn:
            screen.set_clip(None)   #  a story scene played on Omega Ruby's own 3D place - src/world/oras_stage.py)
            return
        if self._live():   # (Black 2's own models from a moving camera: Castelia, 11-20)
            self._draw_world_live(screen, view, fonts)
            screen.set_clip(None)
            return
        ox, oy = self._origin()
        c3 = getattr(self, "cam3d", None)

        def lp(fx, fy):   # (how many px the ground there is raised on screen: B2W2's terraces and stairs)
            return round(c3.lift(fx, fy) * TILE) if c3 else 0

        _base, _base_at = None, (0, 0)
        if c3:
            c3.draw_ground(screen, ox, oy)
        elif self.__dict__.get("_map_win") is not None and getattr(self, "room", None) is None:   # (a big map drawn flat: a window of it, G6 12-11)
            _base, _base_at = self._map_part(pygame.Rect(view.x - ox, view.y - oy, view.w, view.h))
            screen.blit(_base, (ox + _base_at[0] * TILE, oy + _base_at[1] * TILE))
        else:
            _base = self.map_img
            screen.blit(_base, (ox, oy))

        def at(t):
            return pygame.Rect(ox + t[0] * TILE, oy + t[1] * TILE - lp(t[0], t[1]), TILE, TILE)

        feet = {}   # (whose shadow goes under them: id of their drawn rect -> where their feet are)

        if getattr(self, "thin_ice", None):
            self._draw_ice(screen, at)
        self._draw_town_soil(screen, at)
        if getattr(self, "gardens", None):
            from src.world import number_garden as _garden
            _garden.draw(self, screen, at, fonts)
        if getattr(self, "gusts", None):
            from src.world import gusts as _gusts
            _gusts.draw(self, screen, at, fonts)
        if self.walk_goal:
            theme.tap_marker(screen, at(self.walk_goal))
        if self.tap_mark and self.tap_mark[2] > 0 and self.tap_mark[0] != self.walk_goal:
            theme.tap_marker(screen, at(self.tap_mark[0]), self.tap_mark[1])
            self.tap_mark[2] -= 1
        drawn = []
        people = self._people()
        mos = getattr(self, "motions", {})
        by_pos = {mo.pos: mo for mo in mos.values() if not mo.gone}
        emotes = []
        for spot, opt in people.items():
            mo = by_pos.get(spot)
            img = self._figure_img(opt, mo.facing, mo.frame()) if mo else self._figure_img(opt)
            if mo:  # (mid-step: between the two tiles)
                fx, fy = mo.at()
                r = pygame.Rect(int(ox + fx * TILE), int(oy + fy * TILE) - lp(fx, fy), TILE, TILE)
            else:
                fx, fy = spot
                r = at(spot)
            if img is not None:
                drawn.append((int(oy + (fy + 1) * TILE), img, img.get_rect(midbottom=(r.centerx, r.bottom - 2))))
                feet[id(drawn[-1][2])] = (r.centerx, r.bottom - 3)
            if mo and mo.emote > 0:  # (they've noticed you: a "!" over them, drawn after everyone)
                emotes.append((r.centerx - 4, r.y - 34))
            _ev = next((o["event"] for o in ((opt.get("any") or [opt]) if isinstance(opt, dict) else [])
                        if isinstance(o, dict) and isinstance(o.get("event"), dict) and (o["event"].get("battle") or {}).get("rematch")), None)
            if _ev is not None:   # (the VS Seeker called it back: Seven Island's Psychics; a "!" over them)
                from src.world import vs_seeker as _vsm
                if _vsm.is_ready(self.game.story_manager, self.area_key, _vsm.town_key(_ev)):
                    emotes.append((r.centerx - 4, r.y - 34))
        self._wu_draw_movers(ox, oy, lp, drawn)   # (a swarm walking up, battling you, running off)
        self._wu_at = at
        k = 1 - self.anim / STEP if self.anim > 0 else 1
        lead = self.follower()
        me = self._snow(self._player_img())   # (deep snow: you sink in it, src/dungeon/snow.py)
        from src.world import scenery as _scenery
        me = _scenery.grass_hide(self, me)   # (in tall grass: your legs hidden, 12-14)
        _pose = self._ride_pose() if getattr(self, "_ride", None) else None
        if _pose:   # (the cocoon ride: you shrink into one cocoon and grow out of the other; your Pokemon rides in your Ball)
            lead = None
            if _pose[3] or me is None:
                me = None
            else:
                me = pygame.transform.smoothscale(me, (max(1, int(me.get_width() * _pose[2])), max(1, int(me.get_height() * _pose[2]))))
        _mine_rects = []   # (you and your Pokemon: (rect, from, to), drawn under a bridge you pass beneath)
        pr = pygame.Rect(0, 0, TILE, TILE)
        fx, fy = self.anim_from
        tx, ty = self.player
        pr.topleft = (int(ox + (fx + (tx - fx) * k) * TILE), int(oy + (fy + (ty - fy) * k) * TILE))
        if _pose:
            pr.move_ip(int(_pose[0] * TILE), int(_pose[1] * TILE))
        _me_key = pr.bottom
        pr.y -= lp(fx + (tx - fx) * k, fy + (ty - fy) * k)   # (up and down the stairs, smoothly)
        self._me_drawn = (pr.copy(), (ox, oy))   # (where you were drawn, for the checks)
        if lead and self.partner != self.player:
            (ax, ay), (bx, by) = self.partner_from, self.partner
            r = pygame.Rect(int(ox + (ax + (bx - ax) * k) * TILE), int(oy + (ay + (by - ay) * k) * TILE), TILE, TILE)
            _key = r.bottom
            r.y -= lp(ax + (bx - ax) * k, ay + (by - ay) * k)
            way = (tx - bx, ty - by)
            way = (max(-1, min(1, way[0])), 0) if way[0] else (0, max(-1, min(1, way[1])) or 1)
            img = self._icon(lead, TILE, flip=(tx > bx), facing=way)
            if img is not None:
                drawn.append((_key, img, img.get_rect(midbottom=(r.centerx, r.bottom - 2))))
                feet[id(drawn[-1][2])] = (r.centerx, r.bottom - 3)
                _mine_rects.append((drawn[-1][2], tuple(self.partner_from), tuple(self.partner)))
        for _sp, _x, _y, _way in (self._trail_spots(k) if me is not None and lead else ()):   # (Artazon's Sunflora in a line)
            _tr = pygame.Rect(int(ox + _x * TILE), int(oy + _y * TILE), TILE, TILE)
            _key = _tr.bottom
            _tr.y -= lp(_x, _y)
            _ti = self._mon_img(_sp, _way)
            if _ti is not None:
                drawn.append((_key, _ti, _ti.get_rect(midbottom=(_tr.centerx, _tr.bottom - 2))))
                feet[id(drawn[-1][2])] = (_tr.centerx, _tr.bottom - 3)
        from src.world import rui as _rui
        if me is not None and _rui.active(self.game.story_manager):   # (Rui walking with you through Orre, Q4)
            rb, ra = tuple(getattr(self, "rui", self.partner)), tuple(getattr(self, "rui_from", self.partner))
            if abs(rb[0] - self.partner[0]) + abs(rb[1] - self.partner[1]) > 2:   # (a new map or a jump: she catches up)
                self.rui = self.rui_from = rb = ra = tuple(self.partner)
            if rb != tuple(self.partner) and rb != tuple(self.player):
                rr = pygame.Rect(int(ox + (ra[0] + (rb[0] - ra[0]) * k) * TILE), int(oy + (ra[1] + (rb[1] - ra[1]) * k) * TILE), TILE, TILE)
                way = (self.partner[0] - rb[0], self.partner[1] - rb[1])
                way = (max(-1, min(1, way[0])), 0) if way[0] else (0, max(-1, min(1, way[1])) or 1)
                ri = self._sheet_frame(_rui.SHEET, way, frame=(1 + 2 * (getattr(self, "steps", 0) % 2)) if self.anim > 0 else 0)
                if ri is not None:
                    drawn.append((rr.bottom, ri, ri.get_rect(midbottom=(rr.centerx, rr.bottom - 2))))
        if me is not None:
            drawn.append((_me_key, me, me.get_rect(midbottom=(pr.centerx, pr.bottom))))
            feet[id(drawn[-1][2])] = (pr.centerx, pr.bottom - 2)
            _mine_rects.append((drawn[-1][2], tuple(self.anim_from) if self.anim > 0 else tuple(self.player), tuple(self.player)))
        _shadow = None
        if getattr(self, "shadows", False):
            from src.dungeon import camera3d as _c3
            _shadow = _c3.shadow(TILE)
        _all = drawn + (c3.buildings_drawn(ox, oy, view) if c3 else [])   # (the buildings in depth order with everyone: you walk behind them)
        _scenery.draw(self, screen, lambda x, y: at((x, y)))   # (the leaves you threw up stepping into the grass: under you)
        for _b, img, rect in sorted(_all, key=lambda t: t[0]):
            if _shadow is not None and id(rect) in feet:
                screen.blit(_shadow, _shadow.get_rect(center=feet[id(rect)]))
            screen.blit(img, rect)
        for a in (self.scenes.actors if getattr(self, "scenes", None) else []):  # a scene's cast, walking in and out
            ax, ay = a["m"].at()
            img = self._actor_img(a["sheet"], a["m"].facing, a["m"].frame(), native=bool(a.get("native")))
            if img is not None:
                r = pygame.Rect(int(ox + ax * TILE), int(oy + ay * TILE) - lp(ax, ay), TILE, TILE)
                if _shadow is not None:
                    screen.blit(_shadow, _shadow.get_rect(center=(r.centerx, r.bottom - 3)))
                screen.blit(img, img.get_rect(midbottom=(r.centerx, r.bottom - 2)))
            if a["m"].emote > 0:   # (a scene's "!": ORAS's surprised people, G10)
                emotes.append((r.centerx - 4, r.y - 34))
        if getattr(getattr(self, "scenes", None), "you_emote", 0) > 0:   # (your own "!" in a scene)
            emotes.append((pr.centerx - 4, pr.y - 34))
        for ex, ey in emotes:
            theme.shadow_text(screen, "!", fonts["label"], ex, ey, color=(230, 60, 50))
        if getattr(self, "_ride", None):
            self._draw_ride_silk(screen, ox, oy)
        for _t, _bar in getattr(self, "barred", {}).items():
            _look = str(_bar.get("look") or "person")
            if _look == "unseen" or _look.startswith("prop:"):  # (something invisible in the way: Fortree's Kecleon, till the Devon
                continue   # Scope; a 3D model's - the flat picture already shows it)
            if _look.startswith("img:"):  # (a still picture of the real game's own, a tile's size: Mossdeep Gym's blocks)
                _ic = self.game.__dict__.setdefault("_bar_imgs", {})
                if _look not in _ic:
                    try:
                        _ic[_look] = pygame.transform.scale(pygame.image.load(char_sheet(
                            self.game, _look[4:])).convert_alpha(), (TILE, TILE))
                    except (pygame.error, FileNotFoundError):
                        _ic[_look] = None
                if _ic[_look] is not None:
                    screen.blit(_ic[_look], at(_t))
                continue
            _img = self._stand_in_img(_look, _bar) if _look.startswith(("sheet:", "ow:", "mon:", "ribbon:")) else None
            if _img is None and _look.startswith("ribbon:"):
                continue
            if _img is not None:  # (a real game's own sprite: a boat at the pier, someone in the way)
                _nx, _ny = _bar.get("nudge") or (0, 0)   # (drawn off its tile's centre, in tiles: a portrait across its two-tile frame)
                screen.blit(_img, _img.get_rect(midbottom=(int(at(_t).centerx + _nx * TILE), int(at(_t).bottom - 2 + _ny * TILE))))
                continue
            from src.dungeon import art
            art.blocker(screen, at(_t), _look)
        if getattr(self, "bridge", None):  # (passing under a bridge: it goes over your head, every tile you overlap; Virbank's
            #  underpass beneath its main street too, 11-20)
            from src.dungeon import art as _ab
            _under = [rc for rc, fr_, to_ in _mine_rects if _ab.under_bridge(self.bridge, fr_, to_, self.deck)]
            _ab.bridge_over(screen, self.bridge, _under, (ox, oy), TILE, _base if _base is not None else self.map_img, _base_at)
        for _o, img, (bx, by) in getattr(self, "overheads", []):  # (solid, over you: you walk under it, out of view)
            screen.blit(img, (ox + bx, oy + by))
        from src.dungeon import art as _art
        _art.over_uncovered(screen, drawn, [(img, at_) for _o, img, at_ in getattr(self, "overheads", [])], (ox, oy))
        self._sheen(screen, view)
        self._draw_tags(screen, view, fonts, at, people, pr.center)
        screen.set_clip(None)

    # ---------------------------------------------------------------- the live 3D camera (Jordan 11-20: Castelia, "Live 3D camera")
    # Where a place has Black 2's models exported (assets/3d/unova/<zone>.npz: kanto_handoff/unova_map_tools/export3d.py) and the
    # card can draw them (src/dungeon/live3d.py), the map is drawn every frame from Black 2's own camera for it, following
    # you: perspective, buildings turning as you pass, the avenue's camera swinging round its centre. People are drawn into
    # the same scene. The DS regions are 3D only (Jordan 11-24; their flat pictures are gone): headless (the checks), with no
    # card and no bundled Mesa (live3d._mesa), or game.live3d False (a checks-only switch), the map's plain tile drawing.
    def _live(self):
        """(scene, the place's camera data from its map) here, or None."""
        if getattr(self.game, "live3d", True) is False:   # (a checks-only switch; Jordan 11-24: the DS regions are 3D only, no Options choice)
            return None
        tm = getattr(self, "town_map", None)
        m = ((tm.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else tm) if isinstance(tm, dict) else None
        roofs = (m or {}).get("roofs") or {}
        _p = roofs.get("_picture") or {}
        pic = str(_p.get("f") or "")
        if _p.get("when") or _p.get("until"):   # (a picture that changes with a flag has its own scene too: Cianwood Gym's
            from src.dungeon import art          #  waterfall, stopped by the switch at the top, 11-22)
            pic = str(art._version_file(_p) or pic)
        _play = getattr(self, "_pic_play", None)
        if _play:   # (a change being played through: its in-between scenes in turn, then the one it ends on - _refresh_picture)
            k = int((pygame.time.get_ticks() - _play[1]) * len(_play[0]) // max(1.0, _play[2]))
            if 0 <= k < len(_play[0]):
                pic = str(_play[0][k])
            else:
                self._pic_play = None
        key = (id(m), getattr(self, "room", None), pic)
        if getattr(self, "_live_key", None) == key:
            return self._live_got
        self._live_key, self._live_got = key, None
        if not pic.startswith(("b2_ground/", "w1_ground/", "ss_ground/", "pt_ground/", "xy_ground/", "sm_ground/", "la_ground/", "sw_ground/", "sv_ground/", "em_ground/", "fr_ground/", "dc_ground/")):   # (fr: the event islands in Omega Ruby's look where assets/3d/hoenn/fr_<picture>.npz exists, 12-07)
              # (em: an Emerald place with an Omega Ruby scene, 12-06 Hoenn pilot; pt: Platinum, 11-23; w1: Pokemon White, 11-25; xy: Pokemon X, 11-29; sm: Ultra Moon, 11-30; la: Legends: Arceus, 12-01; sw: Pokemon Shield, 12-06)
            return None
        try:   # (any trouble with the card or its libraries: the baked picture, never a crash)
            from src.dungeon import live3d
            if not live3d.available(self.game):
                return None
            sc = live3d.scene_of(self.game, pic, _p.get("at"), bool(roofs.get("_screen")) and pic.startswith("ss_ground/"))
        except Exception:
            return None
        if sc is None or sc.cam is None:
            return None
        _pp = self._people()   # (once, not once a tile: Paldea's whole-area maps, 12-07)
        if not sc.covers([(x, int(round(sc.wz(x, y)))) for y in range(self.h) for x in range(self.w) if self._open((x, y), _pp)
                          and (x, y) not in self.exits]):   # (a way out you step into and leave: a lift's dark doorway, 11-24)
            return None   # (a scene exported with holes where you can walk: the avenue's middle, 11-21: the baked picture till it's whole)
        self._live_got = (sc, roofs.get("_cam") or {})
        self._live_yaw = None
        return self._live_got

    def _live_height(self, fx, fy):
        """The ground's height (tiles) under (fx, fy): the live scene's own road there (11-21: the flat picture's heights
        have none at the avenue's street mouths and stood you under the road), else the place's camera lift, per tile."""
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
        _r = getattr(self, "_dride", None)
        if _r and _r.get("n", 0) > 0:   # (you, on a dragon head mid-ride: its height, Drayden's Gym)
            from src.world import drayden_gym as _dg
            _f = _dg.feet(_r)
            if abs(_f[0] - fx) < 1e-6 and abs(_f[1] - fy) < 1e-6:
                return _dg.height(_r)
        sc, cam = self._live()
        lift, k = cam.get("lift") or [], float(cam.get("lift_k") or 1.0) or 1.0
        x, y = int(round(fx)), int(round(fy))
        if hasattr(sc, "walk_heights"):   # (the ground you walk on, worked out over the whole place once: 11-21)
            memo = self.__dict__.setdefault("_live_ground", {})
            if (id(sc), getattr(self, "room", None)) not in memo:   # (per room: the Gym's three floors share one scene)
                near = lambda a, b: float(lift[b][a]) / k + float(cam.get("base") or 0.0) if 0 <= b < len(lift) and 0 <= a < len(lift[b]) else None
                _ts = [(a, b) for b in range(self.h) for a in range(self.w) if self.rows[b][a] != "#" or (a, b) in self.people]
                _sea = "o~x" + "".join(((getattr(self, "town_map", None) or {}).get("surf_exits") or ()) if isinstance(getattr(self, "town_map", None), dict) else ())
                _hi, _lo = [t for t in _ts if self._art_char(t) in "|;"], [t for t in _ts if self._art_char(t) in _sea]   # (a bridge's deck, the water: 11-22; 12-09 a map's sea ways out are water too - Paldea's coast, else its baked heights didn't match and were worked out again, minutes on Casseroya)
                _kk = "town|%s|%s|%d|%d|%d|%d" % (self.area_key, getattr(self, "room", None) or "", hash(tuple(_ts)), hash(tuple(_hi)), hash(tuple(_lo)), len(lift))
                _kept = sc.__dict__.get("_wh_kept")   # (12-18, "cut pauses": kept on the scene as a route's are - worked out ahead
                if _kept is None:                     #  by dev/tools/seamless_ground_bake.py, or once, then free on the way back)
                    from src.states.overworld.dungeon_live import _baked_ground
                    _kept = sc._wh_kept = _baked_ground(sc)
                if _kk not in _kept:
                    _kept[_kk] = sc.walk_heights(_ts, near, high=_hi, low=_lo)
                memo[(id(sc), getattr(self, "room", None))] = _kept[_kk]
                _tm0 = self.town_map if isinstance(getattr(self, "town_map", None), dict) else {}
                _wh = (((_tm0.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else _tm0) or {}).get("walk_h")
                if _wh:   # (a map's "walk_h" {"x,y": height}: tiles walked at their own height - a stage on stilts and its
                    G = dict(memo[(id(sc), getattr(self, "room", None))])   #  stairs, over the ground the walk grid reads
                    G.update({tuple(int(v) for v in k.split(",")): float(h) for k, h in _wh.items()})   #  under them (Artazon's court, 12-07)
                    memo[(id(sc), getattr(self, "room", None))] = G
            G = memo[(id(sc), getattr(self, "room", None))]
            own = G.get((x, y))
            if own is not None:   # (blended between the tiles around you, so a kerb is a slope mid-step, not a snap)
                x0, y0 = int(math.floor(fx)), int(math.floor(fy))
                ax, ay = fx - x0, fy - y0
                c = [[G.get((x0 + i, y0 + j), own) for i in (0, 1)] for j in (0, 1)]
                return (c[0][0] * (1 - ax) + c[0][1] * ax) * (1 - ay) + (c[1][0] * (1 - ax) + c[1][1] * ax) * ay
        cam = self._live()[1]
        lift, k = cam.get("lift") or [], float(cam.get("lift_k") or 1.0) or 1.0
        x, y = int(round(fx)), int(round(fy))
        if 0 <= y < len(lift) and 0 <= x < len(lift[y]):
            return float(lift[y][x]) / k + float(cam.get("base") or 0.0)
        return float(cam.get("base") or 0.0)

    LEVEL_STEP = 1.5   # (tiles: more than this between two neighbours' ground is a drop, not a step)
    LIFT_STEP = 10.0   # (tiles: more than this is a lift carrying you, not a drop: Violet Gym's, 11-22)

    def _stack_level(self, t, sc=None):
        """The floor height you stand at on tile t (tiles): where the game has two floors, the one you came in on
        (self._on_level, set as you step); one floor: that one; None when t has two and which isn't known."""
        sc = sc or (self._live() or (None,))[0]
        own = getattr(self, "_on_level", None)
        if own and own[0] == tuple(t) and own[1] == getattr(self, "room", None):
            return own[2]
        if sc is not None and sc.stacked(*t):
            return None
        s = sc.surfaces(*t) if sc is not None else []
        return s[0] if len(s) == 1 else self._live_height(*t)

    def _note_level(self, a, b):
        """After a step a -> b: which of b's floors you're on now (the one nearest the level you left), for _stack_level."""
        try:
            sc = (self._live() or (None,))[0]
            if sc is None or getattr(sc, "bdhc", None) is None:
                self._on_level = None
                return
            la = self._stack_level(a, sc)
            sb = sc.surfaces(*b)
            self._on_level = (tuple(b), getattr(self, "room", None),
                              min(sb, key=lambda v: abs(v - la)) if (sb and la is not None) else (sb[0] if len(sb) == 1 else None))
            if self._on_level[2] is None:
                self._on_level = None
        except Exception:   # (no live view: nothing to remember)
            self._on_level = None

    def _level_edge(self, a, b):
        """True when stepping a -> b goes off one level onto another (11-21, Jordan: "Yes, block them"): Black 2 never
        lets you step between two tiles at different heights, while the walk map only says walkable or not, so you
        could step straight off a street down onto Virbank's canal walkway, 4 tiles below. A drop only where the live 3D
        view's ground (on a PC that draws it) and Black 2's own heights both say so; ledges, bridges, ways out and doors
        are never edges."""
        if not self._live():
            return False
        _tm = self.town_map if isinstance(getattr(self, "town_map", None), dict) else {}
        _sl = (((_tm.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else _tm) or {}).get("slopes") or ()
        if f"{a[0]},{a[1]}" in _sl or f"{b[0]},{b[1]}" in _sl:   # (a map's "slopes": walked up and down whatever its heights read, 11-30)
            return False
        for t in (a, b):
            if not (0 <= t[1] < self.h and 0 <= t[0] < self.w) or self.rows[t[1]][t[0]] != "." or t in self.exits or t in self.doors:
                return False
            if (getattr(self, "town_map", None) or {}) and self._art_char(t) not in ".":
                return False
            if any(self._art_char((t[0] + dx, t[1] + dy)) in "|;" for dx, dy in DIRS):   # (beside a bridge: under it or onto
                return False   # it, two levels the height map can't tell apart: Virbank's underpass beneath the main street)
        _sc = self._live()[0]
        if getattr(_sc, "bdhc", None) is not None and (_sc.stacked(*a) or _sc.stacked(*b)):
            # (a tile where the game has two floors, one over the other: judged by the level you're on there, 11-23 -
            #  Oreburgh Gym's walkway over the floor: in under it from the floor, you can't step sideways up onto the platform
            #  at its end; on it from the platform, you can't step down off its side. Not known (a load): as before, allowed.)
            la = self._stack_level(a, _sc)
            if la is None:
                return False
            lb = min(_sc.surfaces(*b) or [self._live_height(*b)], key=lambda v: abs(v - la))
            return self.LEVEL_STEP < abs(lb - la) <= self.LIFT_STEP
        _diff = abs(self._live_height(*a) - self._live_height(*b))
        if _diff <= self.LEVEL_STEP:
            return False
        if getattr(self._live()[0], "bdhc", None) is not None:
            # (SoulSilver's places, 11-22: the heights ARE the game's own floors, so the drop is real with no second
            # opinion needed. The DS never lets you step between two floors far apart; our walk grid only says walkable,
            # so in Goldenrod Gym you stepped straight from the floor up onto a walkway three levels over it. A LIFT is
            # the one place the game carries you between far levels: more than LIFT_STEP apart is one (Violet Gym's
            # platform, 29 levels), never an edge. Nor is a tile where the game has two floors, one over the other
            # (Goldenrod Gym's walkway over the arch you pass under on the way to Whitney, Tohjo Falls' path behind the
            # water): our grid has one tile for both, so levels cross there.)
            if self._live()[0].stacked(*a) or self._live()[0].stacked(*b):
                return False
            return _diff <= self.LIFT_STEP
        # (and Black 2's own heights agree: the 3D ground alone misread seat tops in Pokestar's theater and a patch on
        # the way up to Aspertia's Outlook, and would have cut them off)
        cam = self._live()[1]
        lift, k = cam.get("lift") or [], float(cam.get("lift_k") or 1.0) or 1.0
        b2 = [lift[t[1]][t[0]] / k if 0 <= t[1] < len(lift) and 0 <= t[0] < len(lift[t[1]]) else None for t in (a, b)]
        return None not in b2 and abs(b2[0] - b2[1]) > self.LEVEL_STEP

    def _art_char(self, t):
        """The map's own letter at t (a ledge, a bridge...), not the walk rows' "."."""
        tm = self.town_map if isinstance(getattr(self, "town_map", None), dict) else {}
        m = (tm.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else tm
        art = (m or {}).get("art") or []
        c = art[t[1]][t[0]] if 0 <= t[1] < len(art) and 0 <= t[0] < len(art[t[1]]) else "."
        return "o" if c == "N" and [t[0], t[1]] in ((m or {}).get("wet") or []) else c   # (someone standing in the water)

    def _live_feet(self):
        """Where you are now (tiles, mid-step too)."""
        if getattr(self, "_climb", None):   # (to, up or down the lighthouse's ladder)
            from src.world import ladder_climb as _lc
            return _lc.feet(self._climb)
        if getattr(self, "_dride", None):   # (on a dragon head, gliding to the far pad: Drayden's Gym)
            from src.world import drayden_gym as _dg
            return _dg.feet(self._dride)
        if getattr(self, "_glide", None):   # (a scene's glide: src/world/scene_glide.py)
            from src.world import scene_glide as _sg
            return _sg.feet(self._glide)
        if getattr(self, "_air", None):   # (in the air over a steep face, on Paldea's ride: 12-12)
            from src.world import paldea_rides as _prd
            _a = _prd.air(self)
            if _a:
                return _prd.feet(self, _a)
        k = 1 - self.anim / STEP if self.anim > 0 else 1
        fx, fy = self.anim_from
        tx, ty = self.player
        from src.world import free_move as _fm   # (off the grid: src/world/free_move.py)
        return _fm.feet(self, fx + (tx - fx) * k, fy + (ty - fy) * k, self.player, self.anim, self.anim_from, STEP)

    def _live_cam(self):
        """Black 2's camera for this place, following you: [pitch, distance, fov, look offset x y z, (centre x, z)]."""
        from src.dungeon import live3d
        sc, _cam = self._live()
        c = [float(v) for v in sc.cam]
        if getattr(self, "_climb", None):   # (the climb: looking at you through the building's cut-away front, 12-06)
            from src.world import ladder_climb as _lc
            return _lc.cam(self, sc, live3d)
        if getattr(self, "_cam_focus", None):   # (a scene looking somewhere else)
            fx, fy = self._cam_focus[:2]
        else:
            fx, fy = self._live_feet()
        px, pz = fx + 0.5, sc.wz(fx, fy) + 0.5   # (wz: a Johto room's moved grid put back on the real room, 11-21)
        py = self._live_height(fx, fy)
        if getattr(self, "_cam_focus", None) and len(self._cam_focus) > 2 and self._cam_focus[2] is not None:   # (a scene's "look": [x, y, height] - up at someone
            py = float(self._cam_focus[2])                                   #  on a roof: Mina on Seafolk's Wailord ship, 12-06)
        from src.world import third_cam   # (12-06: behind your back, turned with you - src/world/third_cam.py)
        focus = getattr(self, "_cam_focus", None)
        if self._tp_fixed():   # (a town or a room: looking north, never turned - 12-06)
            yaw = self._tp_yaw = 0.0
        elif third_cam.free(self) and not focus:   # (the open-world regions: where you left it - swung() below, 12-16)
            yaw = 0.0
        else:
            yaw = third_cam.yaw(self, third_cam.face8(self)) if not focus else (getattr(self, "_tp_yaw", None) or 0.0)
        if focus and len(focus) > 3 and not self._tp_fixed():   # (a scene's own way to look, degrees: "look": [x, y, height or None,
            yaw = float(focus[3])                               #  yaw] - Perrin's scenes, framed however you came in, 12-15)
        if not focus:   # (turned N / E / S / W by the CAMERA button: Hisui, Paldea - 12-06)
            yaw += third_cam.swung(self, self.game)
            if third_cam.free(self) and not self._tp_fixed():
                self._tp_yaw = yaw   # (a scene looking elsewhere keeps your angle)
        tm = getattr(self, "town_map", None) or {}
        m = ((tm.get("rooms") or {}).get(self.room) if getattr(self, "room", None) else tm) or {}
        rc = m.get("cam3d") if getattr(self, "room", None) else None   # (a room's own camera: Paldea's, from Scarlet - 12-06)
        yaw += float(m.get("cam_turn") or 0.0)   # (a map turned for good, the arrows with it: Stow-on-Side Gym's hall looks south, 12-09)
        if rc:
            yaw += float(rc.get("yaw", 0.0))
        if getattr(self, "_ride", None):   # (round a winding stair with you: the past Elite Four's rooms)
            from src.world import spiral_stairs as _ss
            yaw += _ss.yaw(self)
        self._live_yaw = yaw   # (everyone drawn facing as this camera sees them: _live_face)
        _zc = live3d.zone_cam(m.get("cam"), px, pz)
        if _zc and _zc[1] and third_cam.locked(self):   # (a forced view - Stow-on-Side Gym's cup ride, Jordan 12-09: "the player
            sc = None                                  #  cannot change the camera"; it holds its place, never pulled in by a wall)
        from src.world import night_tint   # (12-10: a story night - cam["night"], live3d tints all but lamps and windows)
        return night_tint.dress(self, live3d.play_cam(px, py, pz, None if focus else sc, yaw, fog=__import__("src.world.paldea_photos", fromlist=["fog"]).fog(self, _fog_here(m.get("fog3d") or (None if getattr(self, "room", None) else tm.get("fog3d")), m, fx, fy)), indoor=bool(getattr(self, "room", None)), state=self, room=rc, zone=_zc))   # (a map's fog; a room indoors; eased; the map's own camera angles - 12-06)   # (12-01, Jordan: Hisui's third-person camera the only one, every 3D place - live3d.PLAY_CAM;
        # the scene's own game camera below, its rails, strips and zoom, kept for reference)
        _z = None if getattr(self, "_cam_focus", None) else self._cam_zone(fx, fy)
        if _z:   # (a moving strip from the game file: the view slides as you cross it, Aspertia's Outlook, 11-21)
            px, pz = px + _z[1][0], pz + _z[1][1]
        yaw = 0.0
        if len(c) >= 8:   # (the avenue: the camera circles the city's middle, looking in at it from beyond you)
            goal = math.degrees(math.atan2(px - c[6], pz - c[7]))
            cur = getattr(self, "_live_yaw", None)
            if cur is None:
                cur = goal
            cur += ((goal - cur + 540) % 360 - 180) * 0.12
            self._live_yaw = cur
            yaw = cur
        a = math.radians(yaw)
        ox, oz = c[3] * math.cos(a) + c[5] * math.sin(a), -c[3] * math.sin(a) + c[5] * math.cos(a)
        closer = max(0.25, float(getattr(self, "zoom", 1.0) or 1.0) / max(0.05, float(getattr(self, "zoom_base", 1.0) or 1.0)))
        return live3d.follow(px + ox, py + c[4], pz + oz, c[0], c[1] / closer, yaw, c[2])   # (a scene's zoom: the camera in closer)

    def _draw_world_live(self, screen, view, fonts):
        sc, _cam = self._live()
        cam = self._live_cam()
        size = view.size
        sprites, shadows, emotes = [], [], []
        h = self._live_height

        def put(img, fx, fy, tall=None, z=None, lift=0.0):
            if img is not None:
                g = h(fx, fy) if z is None else z   # (z: a height given - your Pokemon on your own path, follow_trail)
                sprites.append((img, (fx + 0.5, g + lift, sc.wz(fx, fy) + 0.55), tall or dn.live_height(img, LIVE_SPRITE)))   # (a person: one adult height, 11-23)
                shadows.append((fx + 0.5, g, sc.wz(fx, fy) + 0.55))
        people = self._people()
        mos = getattr(self, "motions", {})
        by_pos = {mo.pos: mo for mo in mos.values() if not mo.gone}
        for spot, opt in people.items():
            mo = by_pos.get(spot)
            img = self._figure_img(opt, self._live_face(mo.facing if mo else (0, 1)), mo.frame() if mo else 0)
            fx, fy = mo.at() if mo else spot
            _perch = opt.get("perch") if isinstance(opt, dict) else None
            if _perch and img is not None:   # (someone up out of reach - Mina on the Wailord ship's roof, 12-06: drawn up there at
                _qx, _qy, _qh = float(_perch[0]), float(_perch[1]), float(_perch[2])   # [x, y, height] in 3D; talked to from their spot below)
                sprites.append((img, (_qx + 0.5, _qh, sc.wz(_qx, _qy) + 0.55), dn.live_height(img, LIVE_SPRITE)))
            elif isinstance(opt, dict) and opt.get("big"):   # (far bigger than its kind: Kitakami's Loyal Three, 12-15)
                from src.world import scene_air as _sa
                put(img, fx, fy, tall=_sa.size({"spec": opt, "sheet": opt.get("_look")}, img, LIVE_SPRITE))
            else:
                put(img, fx, fy)
            if mo and mo.emote > 0:   # (they've noticed you: a "!" over them)
                emotes.append((fx, fy))
            _ev = next((o["event"] for o in ((opt.get("any") or [opt]) if isinstance(opt, dict) else [])
                        if isinstance(o, dict) and isinstance(o.get("event"), dict) and (o["event"].get("battle") or {}).get("rematch")), None)
            if _ev is not None:   # (the VS Seeker called them back)
                from src.world import vs_seeker as _vsm
                if _vsm.is_ready(self.game.story_manager, self.area_key, _vsm.town_key(_ev)):
                    emotes.append((fx, fy))
        _face = self.facing
        self.facing = self._live_me_face()
        try:
            me = self._snow(self._player_img())   # (deep snow: you sink in it, src/dungeon/snow.py)
            from src.world import scenery as _scenery
            me = _scenery.grass_hide(self, me)   # (in tall grass: your legs hidden, 12-14)
        finally:
            self.facing = _face
        mfx, mfy = self._live_feet()
        pose = self._ride_pose() if getattr(self, "_ride", None) else None
        from src.world import paldea_jump as _pj   # (Koraidon / Miraidon's jump: drawn up over your shadow, 12-20)
        lead = None if pose or getattr(self, "_glide", None) or _pj.soaring(self) else self.follower()   # (gliding: your Pokemon rides in its Ball)
        if pose:
            if pose[3] or me is None:
                me = None
            else:
                me = dn.same_kind(pygame.transform.smoothscale(me, (max(1, int(me.get_width() * pose[2])), max(1, int(me.get_height() * pose[2])))), me)
                mfx, mfy = mfx + pose[0], mfy + pose[1]
        _mz, _ml = _pj.drawn(self, h(mfx, mfy))
        put(me, mfx, mfy, z=_mz, lift=_ml)
        __import__("src.world.paldea_picnic", fromlist=["sprites"]).sprites(self, put)   # (your team out round a picnic, G8)
        __import__("src.world.paldea_photos", fromlist=["live_sprites"]).live_sprites(self, sprites, sc)   # (Perrin's photo survey: the Pokemon out in the fog, G14)
        __import__("src.world.scenery", fromlist=["live_sprites"]).live_sprites(self, sprites, h, sc, cam)   # (leaves flying up from the grass, 12-14)
        for (_bx, _by), _soil_img, _plant in self._town_soil_imgs():   # (a town's Berry plants on Platinum's own soil)
            if _plant is not None:   # (its height: the open ground beside it - a patch is in the way, so it has no road height of its own)
                _nb = next(((a, b) for a, b in ((_bx, _by + 1), (_bx, _by - 1), (_bx - 1, _by), (_bx + 1, _by))
                            if 0 <= b < self.h and 0 <= a < self.w and self.rows[b][a] != "#"), (_bx, _by))
                sprites.append((_plant, (_bx + 0.5, h(*_nb), sc.wz(_bx, _by) + 0.5), dn.live_height(_plant, LIVE_SPRITE)))
        from src.world import follow_trail as _ftr
        _ftr.note(self, mfx, mfy, h(mfx, mfy))   # (your path, for your Pokemon to walk: 12-17)
        _fs = _ftr.spot(self) if lead and me is not None else None
        if lead and (_fs or self.partner != self.player):
            k = 1 - self.anim / STEP if self.anim > 0 else 1
            if getattr(self, "_air", None):   # (in the air on Paldea's ride)
                from src.world import paldea_rides as _prd
                k = _prd.part(self) if _prd.air(self) else k
            if _fs:   # (12-17, Jordan: off the grid as you are, on the ground you stood on - never up a stair top's cliff)
                _fx, _fy, _fz, way = _fs
                way = self._live_face(way)
                _li = self._icon(lead, TILE, flip=way[0] > 0, facing=way)
                put(_li, _fx, _fy, tall=dn.follower_height(lead, _li, LIVE_SPRITE), z=_fz)   # (by its real height beside you, 12-06)
            for _sp, _x, _y, _way in self._trail_spots(k, back=1):   # (Artazon's Sunflora in a line behind it)
                _ti = self._mon_img(_sp, self._live_face(_way))
                if _ti is not None:
                    put(_ti, _x, _y, tall=dn.follower_height(type("_M", (), {"id": _sp})(), _ti, LIVE_SPRITE))
        for a in (self.scenes.actors if getattr(self, "scenes", None) else []):
            ax, ay = a["m"].at()
            _ai = self._actor_img(a["sheet"], self._live_face(a["m"].facing), a["m"].frame(), native=bool(a.get("native")))
            if a["spec"].get("big") or a["spec"].get("air") is not None:   # (up in the air, or a giant: src/world/scene_air.py, 12-15)
                from src.world import scene_air as _sa
                _ah, _at = _sa.height(a, pygame.time.get_ticks()), _sa.size(a, _ai, LIVE_SPRITE)
                if _ah is not None and _ai is not None:
                    sprites.append((_ai, (ax + 0.5, _ah, sc.wz(ax, ay) + 0.55), _at or dn.live_height(_ai, LIVE_SPRITE)))
                else:
                    put(_ai, ax, ay, tall=_at)
                continue
            put(_ai, ax, ay)
        bar_props = []   # (models stood in the scene: [(key, prop, (x, y, z))] - a bar's "prop:" look, Alola's ride rocks)
        if getattr(sc, "bdhc", None) is not None and getattr(self, "grid", None):   # (SoulSilver's own small trees and cracked
            from src.states.overworld.dungeon_live import SS_THINGS, SS_THING_K, RouteLive   # rocks: people to the game, so not in
            _key = tuple(map(id, self.grid))   # (the tiles that hold one, found again only when a row changes (a tree cut) - not every tile every frame: 12-07, Paldea's
            if getattr(self, "_ss_thing_at", (None,))[0] != _key:   # scenes carry floor heights too, and 512 tiles a side)
                self._ss_thing_at = (_key, [(_x, _y, _c) for _y, _row in enumerate(self.grid) for _x, _c in enumerate(_row) if _c in "20"])
            _own_rock = __import__("src.dungeon.live3d", fromlist=["prop"]).prop(self.game, "sm_ride_rock")                 if str(self.game.story_manager.get_current_region()).upper() == "ALOLA" else None   # (Alola: Ultra Moon's
            for _x, _y, _c in self._ss_thing_at[1]:   # own ride rock, model 0x0c - 12-09)  # the scene's model; 11-22, as routes)
                _thing = {"2": SS_THINGS["cut"], "0": SS_THINGS["crack"]}.get(_c)
                if not _thing or _c in getattr(self, "_cleared", ""):
                    continue
                if _c == "0" and _own_rock is not None:   # (on the floor under it, nearest its open neighbours' height)
                    _near = [h(*q) for q in ((_x + 1, _y), (_x - 1, _y), (_x, _y + 1), (_x, _y - 1)) if self._open(q)]
                    _want = sum(_near) / len(_near) if _near else h(_x, _y)
                    _hy = min(sc.surfaces(_x, _y) or [_want], key=lambda v: abs(v - _want))
                    bar_props.append(("rock:%d,%d" % (_x, _y), _own_rock, (_x + 0.5, _hy, sc.wz(_x, _y) + 0.5)))
                    continue
                _img = RouteLive._ss_thing(self, _thing)
                if _img is None:
                    continue
                _near = [h(*q) for q in ((_x + 1, _y), (_x - 1, _y), (_x, _y + 1), (_x, _y - 1)) if self._open(q)]
                _want = sum(_near) / len(_near) if _near else h(_x, _y)
                _hy = min(sc.surfaces(_x, _y) or [h(_x, _y)], key=lambda v: abs(v - _want))
                sprites.append((_img, (_x + 0.5, _hy, sc.wz(_x, _y) + 0.55), _img.get_height() / 4 / 16 * SS_THING_K))
        flat_bars = []   # (someone or something in the way: a sprite stood in the scene, else drawn over it)
        # ("prop:<name>": the game's own model, stood in the scene while the bar holds - Route 15's sea
        for _t, _bar in getattr(self, "barred", {}).items():   # rocks till Sharpedo Jet; its corners in the map's tiles)
            _look = str(_bar.get("look") or "person")
            if _look.startswith("prop:"):
                _p = __import__("src.dungeon.live3d", fromlist=["prop"]).prop(self.game, _look[5:])
                if _p is not None and _look not in {b[0] for b in bar_props}:
                    bar_props.append((_look, _p, (0.0, 0.0, 0.0)))
                continue
            if _look == "unseen" or _look.startswith("img:"):
                continue
            _img = self._stand_in_img(_look, _bar) if _look.startswith(("sheet:", "ow:", "mon:", "ribbon:")) else None
            if _img is not None and _bar.get("see_through"):   # (12-09, Galar: Hulbury Gym's falling water - blended, its own height in
                from src.dungeon import live3d as _l3w             #  tiles ("tall"), on its tile plus "nudge"; no shadow)
                _nx, _ny = _bar.get("nudge") or (0, 0)
                sprites.append((_l3w.see_through(_img), (_t[0] + _nx + 0.5, h(*_t), sc.wz(_t[0] + _nx, _t[1] + _ny) + 0.55),
                                float(_bar.get("tall") or 1.5)))
            elif _img is not None:
                _nx, _ny = _bar.get("nudge") or (0, 0)   # (off its tile, as on the flat map: a bag sliding)
                put(_img, _t[0] + _nx, _t[1] + _ny)
            elif not _look.startswith("ribbon:"):
                flat_bars.append((_t, _look))
        sc.props = [(_p, _at, False) for _n, _p, _at in bar_props]
        sc.props.extend(__import__("src.world.paldea_picnic", fromlist=["props"]).props(self, sc, h))   # (a picnic's table, chairs, basket: G8)
        sc.props.extend(__import__("src.world.paldea_photos", fromlist=["props"]).props(self, sc))   # (Perrin's tent: G14)
        from src.world import drayden_gym as _dg   # (Drayden's Gym: the black dragon heads under the lift pads)
        sc.props.extend(_dg.props(self, sc, h))
        from src.world import galar_camps as _gcs   # (Galar's campers' tents: G16 12-15)
        sc.props.extend(_gcs.props(self, sc, h))
        if getattr(self, "teacup", None):   # (Stow-on-Side Gym's teacups, Shield's own model: src/world/galar_teacup.py)
            from src.world import galar_teacup as _tcup
            sc.props.extend(_tcup.props(self, sc, h))
        if self.area_key in ("SHALOUR_CITY", "COUMARINE_CITY", "SNOWBELLE_CITY") and getattr(self, "room", None) == "gym":   # (Kalos's
            from src.world import kalos_gym_parts as _kgp   #  Gym puzzles' moving parts, X's own models: rails rise, platforms turn - 12-14)
            sc.props.extend(_kgp.props(self, sc, h))
        if self.area_key == "TURFFIELD" and getattr(self, "room", None) == "gym":   # (Turffield Gym's straw-bale walls, Shield's own models: src/world/galar_wooloo.py, 12-10)
            from src.world import galar_wooloo as _gw
            sc.props.extend(_gw.props(self, sc, h))
        if self.area_key == "JOIN_AVENUE" and not getattr(self, "room", None):   # (its open shops' storefronts, Black 2's own: 11-21)
            from src.world import join_avenue as _ja
            for _name, (_px, _pz), _flip in _ja.storefronts(self.game.story_manager):
                _p = __import__("src.dungeon.live3d", fromlist=["prop"]).prop(self.game, _name)
                if _p is not None:
                    sc.props.append((_p, (_px, h(int(_px), int(_pz)), _pz), _flip))
        screen.blit(sc.render(size, cam, sprites, shadows=shadows if getattr(self, "shadows", False) else (), you=me), view.topleft)

        def at(t):
            p = sc.project(size, cam, (t[0] + 0.5, h(*t), sc.wz(*t) + 0.55))
            if p is None:
                return pygame.Rect(-999, -999, TILE, TILE)
            return pygame.Rect(int(view.x + p[0] - TILE / 2), int(view.y + p[1] - TILE), TILE, TILE)
        at.ground = __import__("src.world.guide_arrow", fromlist=["live_ground"]).live_ground(sc, size, cam, h, view)
        if self.walk_goal:
            theme.tap_marker(screen, at(self.walk_goal))
        if self.tap_mark and self.tap_mark[2] > 0 and self.tap_mark[0] != self.walk_goal:
            theme.tap_marker(screen, at(self.tap_mark[0]), self.tap_mark[1])
            self.tap_mark[2] -= 1
        from src.dungeon import art as _art
        for _t, _look in flat_bars:
            _art.blocker(screen, at(_t), _look)
        for ex, ey in emotes:
            r = at((ex, ey))
            theme.shadow_text(screen, "!", fonts["label"], r.centerx - 4, r.y - 34, color=(230, 60, 50))
        me_at = at((int(round(mfx)), int(round(mfy))))
        self._me_drawn = (me_at.copy(), (0, 0))
        if getattr(self, "_ride", None):   # (along the thread: the streaming veil; into and out of a cocoon: its silk winding round, 11-21)
            self._draw_ride_silk(screen, 0, 0, centre=lambda t: (at(t).centerx, at(t).centery + TILE // 4))
        self._sheen(screen, view)
        self._draw_tags(screen, view, fonts, at, people, me_at.center)

    def _sheen(self, screen, view):
        """A map's "sheen": "iridescent" - drifting rainbow bands over its floor and people, under the tags (src/vfx/sheen.py;
        Hyperspace's rifts wear it)."""
        if ((getattr(self, "town_map", None) or {}).get("sheen")) == "iridescent":
            from src.vfx import sheen
            sheen.draw(self, screen, view)

    def _draw_tags(self, screen, view, fonts, at, people, centre):
        """Over the map: the buildings' names, the ways out, who people are, gates, the dark, the weather, the guide (at(tile):
        where a tile is on screen: the flat picture's, or the live camera's)."""
        if getattr(self.game, "fly_bare", False):   # (Fly's scene: no words on the map)
            return
        _quiet = getattr(self, "no_tags", False)   # (drawn as a flashback's backdrop, story_scene: no tags or marker over the memory)
        # the buildings' names over their doors, who the people are, where the ways out go
        _named = []   # (a building with several door tiles, the Dept. Store's two: its name once)
        for spot, kind in sorted(self.doors.items()):
            if kind == "house" or (kind == "home" and spot != min(t for t, k2 in self.doors.items() if k2 == "home")):
                continue
            if any(k2 == kind and abs(s2[0] - spot[0]) + abs(s2[1] - spot[1]) <= 6 for s2, k2 in _named):
                continue
            _named.append((spot, kind))
            label = (((getattr(self, "town_map", None) or {}).get("labels") or {}).get(kind) or LABELS.get(kind)   # (a map's own name
                     or next((o.get("text", "") for o in self.area_data.get("explore_options", [])   #  for a kind: Galar's stadiums, 12-06)
                             if o.get("door") == kind and o.get("action") not in (None, "EVENT")), "").upper())
            if label:   # (a landmark or a place the story names; a plain house or room has no tag)
                _quiet or self._pill(screen, label, at(spot).centerx, at(spot).y - 6, fonts)
        ways = {}
        for spot, target in self.exits.items():
            ways.setdefault(target, []).append(spot)
        for target, tiles in ways.items():
            tiles.sort()
            t = tiles[len(tiles) // 2]
            name = (self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(target) or {}).get("route_name") or target
            if str(target).startswith(("OUT:", "ROOM:")):  # (a room's mat or stairs: no place of their own to name, no tag)
                continue
            _quiet or self._pill(screen, str(name).upper(), at(t).centerx, at(t).centery + 10, fonts)
        from src.states.overworld.common import _fill_names
        taken = []  # (name tags that would sit on top of one another: the one with something to do is shown: a row of clerks)
        for spot, opt in sorted(people.items(), key=lambda kv: (kv[1].get("action") == "EVENT" and not (kv[1].get("event") or {}).get("battle"), kv[0])):
            if not important_person(opt):   # (townsfolk who only chat: no tag)
                continue
            _quiet or self._pill(screen, _fill_names(self.game, opt.get("who") or opt.get("text", "")).upper()[:28], at(spot).centerx,  # ("who": the person, when the option says what they offer)
                       at(spot).y - 34, fonts, taken)
        if getattr(self, "turnstiles", None):
            self._draw_gates(screen, *self._origin())
        if getattr(self, "dark", None):
            self._draw_dark(screen, view, centre, at)
        self._draw_story_weather(screen, view)   # (outdoors the weather; in a room only its own look - G5's fog)
        if not self._busy() and not _quiet:
            self._draw_guide(screen, at)

    @staticmethod
    def _pill(screen, text, cx, bottom, fonts, taken=None):
        box = screen.get_clip()  # (the map's frame, while the map is drawn)
        if not (box.x - 60 <= cx <= box.right + 60 and box.y - 40 <= bottom <= box.bottom + 60):
            return  # (off screen: no tag piling up at the edge)
        tag = fonts["caption"].render(theme.pokemon_word(text).replace("É", "é"), True, (255, 255, 255))  # (in capitals the game writes POKéMON: the font has no capital É)
        pill = tag.get_rect(midbottom=(cx, bottom)).inflate(12, 6)
        pill.clamp_ip(box.inflate(-8, -8))  # (one at the very edge stays in the frame)
        if taken is not None:
            if pill.collidelist(taken) >= 0:
                return
            taken.append(pill)
        pygame.draw.rect(screen, (30, 36, 58), pill, border_radius=8)
        screen.blit(tag, tag.get_rect(center=pill.center))

    tap_mark = None

    def _mini_scale(self):
        jr = self._journal_rect()
        top = jr.bottom + 10 if jr else 128
        return dn.mini_scale(self.w, self.h, dn.FRAME_LEFT - 32, self.game.height - 24 - top)

    def _minimap_rect(self):
        jr = self._journal_rect()
        s = self._mini_scale()
        w, h = dn.mini_size(self.w, self.h, s)
        return pygame.Rect(16, jr.bottom + 10 if jr else 128, w + 8, h + 8)

    # ---------------------------------------------------------------- the way to go
    def _guide_spot(self):
        """(tile, label) for the Journal's tracked mission: a door or person here that does what it needs,
        else the nearest way out toward its next stop. None when there's nowhere to point."""
        __import__("src.world.guide_look", fromlist=["finish"]).finish(self)   # (asked outright: whatever was being worked out first, 12-17)
        hit = self._guide_spot_now()
        hits = self.__dict__.setdefault("_guide_hits", {})   # (G6 12-11: the last few answers by key - on a big map the on-path key
        hits[getattr(self, "_guide_key", None)] = hit         #  and the off-path one took turns, and each turn threw the other's away:
        while len(hits) > 4:                                  #  a 1.5 s search on Casseroya every time you stepped back off the path)
            hits.pop(next(iter(hits)))
        return hit

    def _guide_spot_now(self):
        from src.world import guide
        key = (self.player, getattr(self, "room", None), pygame.time.get_ticks() // 1000)
        _on_path = (getattr(self, "_guide_memo", None) or (None, {}))[1].get((None, tuple(self.player))) is not None
        if max(getattr(self, "w", 0), getattr(self, "h", 0)) > self.BIG_MAP and not getattr(self, "room", None) and not _on_path:
            # (12-07, Paldea's whole-area maps: the way is searched over 100,000 tiles - a third of a second - so not every
            #  step and second there: every 6 tiles or 5 s; the marker's target barely moves in between. On the last path
            #  found (_guide_walk's memo, F4) every step is free, so the marker keeps up step by step there)
            _span = 16 if max(self.w, self.h) > 600 else 6   # (G6 12-11, the stopgap: past 600 tiles a side one search is up to 2 s -
            _secs = 20000 if _span == 16 else 5000            #  Casseroya - so every 16 tiles or 20 s there; the Journal lane's distance field is the fix)
            _fl = getattr(getattr(self.game, "story_manager", None), "story_flags", None) or {}
            _fh = hash(frozenset((k, repr(v)) for k, v in _fl.items() if not str(k).startswith("_")))   # (a story flag changed: searched again at once, as the F4
            #  memo's key; "_" flags are step counters and chatter - _shadow_steps goes up every step and searched again each one)
            key = ((self.player[0] // _span, self.player[1] // _span), None, pygame.time.get_ticks() // _secs, _fh,
                   getattr(getattr(self.game, "story_manager", None), "tracked_mission", None))   # (another mission picked: searched at once)
        if getattr(self, "_guide_key", None) == key:
            return self._guide_hit
        _hits = self.__dict__.get("_guide_hits") or {}
        if key in _hits:
            self._guide_key, self._guide_hit = key, _hits[key]
            return self._guide_hit
        self._guide_key, self._guide_hit = key, None
        mission = guide.tracked_mission(self.game)
        if not mission:
            return None
        if getattr(self, "town_map", None):  # (our own maps: through the rooms too, 11-17)
            aim = self._guide_aim(mission)
            self._guide_hit = self._guide_toward(*aim) if aim else None
            return self._guide_hit
        if getattr(self, "room", None):   # (a room of the old picture towns: none there)
            return None
        px, py = self.player
        near = lambda t: abs(t[0] - px) + abs(t[1] - py)
        for spot, opt in sorted(self._people().items(), key=lambda kv: near(kv[0])):
            if guide.advances_goal(self.game, self.area_key, opt, mission):
                self._guide_hit = (spot, "Here")
                return self._guide_hit
        for spot, kind in sorted(self.doors.items(), key=lambda kv: near(kv[0])):
            if any(guide.advances_goal(self.game, self.area_key, o, mission) for o in self._door_options(kind)):
                self._guide_hit = (spot, "Here")
                return self._guide_hit
        inside = {}  # (a building that is an area of its own: Celadon's Game Corner)
        for spot, kind in self.doors.items():
            for o in self._door_options(kind):
                to = guide.leads_to(self.game, self.area_key, o)
                if to:
                    inside.setdefault(to, spot)
        hop = guide.map_hop(self.game, list(self.exits.values()) + list(inside))
        if not hop or hop == self.area_key:
            return None
        if hop in inside and hop not in self.exits.values():
            self._guide_hit = (inside[hop], "Here")
            return self._guide_hit
        spot = min((t for t, target in self.exits.items() if target == hop), key=near, default=None)
        if spot:
            self._guide_hit = (spot, self._exit_label(hop))
        return self._guide_hit

    # The Journal's marker through a place and its rooms (Jordan, 11-17: "the marker always leads the next step").
    # _guide_aim says where the mission's next thing is (a room of this place, or outside, and a tile); _guide_toward
    # gives the tile to head for from where you stand: that tile, or the door / mat / stairs that starts the way to it.
    def _car_floor(self, room):
        """A lift car's floor now (its "dynamic_exit" {"flag", "rooms", "default"}: Kumquat Hotel's, 5.7's 39.0), else None."""
        dyn = ((self.town_map.get("rooms") or {}).get(room) or {}).get("dynamic_exit") if room and isinstance(getattr(self, "town_map", None), dict) else None
        if not dyn:
            return None
        return str(self.game.story_manager.story_flags.get(dyn["flag"]) or dyn.get("default"))

    def _guide_part(self, room):
        """What a room of this place (None: the map itself) holds, read from its map without walking in: its ways out
        {tile: target}, doors {tile: kind}, people {tile: option} and pads {tile: room}."""
        from src.dungeon import art
        cache = self.__dict__.setdefault("_guide_parts", {})
        key = (room, getattr(self, "_cleared", ""), self._has("HM_SURF"), self._has_waterfall(), id(self.town_map), self._car_floor(room), self._has("HM_ROCK_CLIMB"))
        if key in cache:
            return cache[key]
        from src.world import think   # (12-18, "cut pauses": a big place's rooms, read one by one, each a turn of the look - think.py)
        think.tick()
        m = self.town_map["rooms"][room] if room else self.town_map
        grid = m["art"]
        for c in getattr(self, "_cleared", ""):
            grid = [row.replace(c, ".") for row in grid]
        kinds, ways = m.get("buildings", {}), m.get("exits", {})
        part = {"exits": {}, "doors": {}, "people": {}, "pads": {}, "open": set(), "grid": grid, "stops": {tuple(t) for t in m.get("stops", [])}}
        deep = art.SEA_CHARS if m.get("surf", True) else ""   # (as _from_art: water needs Surf)
        wade = {tuple(t) for t in m.get("wade", [])}
        if m.get("dynamic_exit"):   # (a lift car: its doors open on the floor it's at now)
            ways = {c: ("ROOM:" + self._car_floor(room) if str(v).startswith("ROOM:") else v) for c, v in ways.items()}
        for (x, y), letter in art.doors(grid).items():
            target = ways.get(letter) or (ways.get("D") if kinds.get(letter) == "gate" else None)
            if target:
                part["exits"][(x, y)] = target
            else:
                part["doors"][(x, y)] = kinds.get(letter, "house")
        names = list(m.get("people", []))
        options = {o.get("text"): o for o in self.area_data.get("explore_options", [])}
        for y, row in enumerate(grid):
            for x, c in enumerate(row):
                if (c in art.EXIT_CHARS or c in MORE_EXIT_CHARS) and c in ways:   # (MORE, as the walker reads them: Castelia's
                    part["exits"][(x, y)] = ways[c]                              #  streets, Nimbasa's rooms; Unova 11-23)
                elif c == "N" and names:
                    who = names.pop(0)
                    opt = who if isinstance(who, dict) else None if isinstance(who, list) else options.get(who)
                    if isinstance(who, str) and who.startswith("door:"):
                        opt = {"any": [o for o in self.area_data.get("explore_options", []) if option_kind(o) == who[5:]]
                               + [dict(o, action="TRAVEL") for o in self.area_data.get("travel_options", []) if o.get("door") == who[5:]]}
                    if isinstance(who, list):
                        opt = {"any": [w if isinstance(w, dict) else options[w] for w in who if isinstance(w, dict) or w in options]}
                    if opt:
                        part["people"][(x, y)] = opt
                if ((key[3] if c == "$" else key[2] if c in deep and (x, y) not in wade else c in art.OPEN and (not m.get("walk_on") or c in m["walk_on"])) or (c == "/" and m.get("rock_climb") and key[6])) \
                        and (x, y) not in part["doors"]:
                    part["open"].add((x, y))
        part["open"] |= set(part["exits"])
        for k, to in (m.get("links") or {}).items():  # (a pad: to its far pad in this room (""), or into another room)
            part["pads"][tuple(int(v) for v in k.split(","))] = (to[0] if isinstance(to[0], str) else "", to[1], to[2])
        cache[key] = part
        return part

    _DLET = {(0, -1): "u", (0, 1): "d", (-1, 0): "l", (1, 0): "r"}

    def _guide_cocoons(self, room):
        """{(cocoon tile, the way you step into it): (room it carries you to, (x, y))} for a room's cocoons you can ride now
        (Castelia Gym's, Black 2; Unova 11-24: the marker and the playthroughs never used them, so Burgh had no marker)."""
        rooms = self.town_map.get("rooms") or {}
        m = rooms.get(room) if room else self.town_map
        out = {}
        for k, c in ((m or {}).get("cocoons") or {}).items():
            x, y, d = str(k).split(",")
            if len(c) > 4 and c[4] and not self._check_menu_condition(c[4]):
                continue
            to = None if c[0] in (None, "", "MAIN") else c[0]
            if to is None or to in rooms:
                way = next(v for v, letter in self._DLET.items() if letter == d)
                out[((int(x), int(y)), way)] = (to, (int(c[1]), int(c[2])))
        return out

    def _guide_rides(self, room):
        """({tile: [(condition, landing)]}, {tile: flag}) for a room's rides and switches told as its scenes: step on the tile and
        "you" are carried to the path's end (Nimbasa's roller coaster cars, each by its switch flag); a switch scene runs an
        event that flips a flag ({"toggle": flag}). Unova's card, 11-24: the marker found no way to the coaster's back room."""
        rooms = self.town_map.get("rooms") or {}
        m = rooms.get(room) if room else self.town_map
        rides, switches = {}, {}
        from src.world import story_events
        flags = self.game.story_manager.story_flags
        for sc in (m or {}).get("scenes") or []:
            trig = sc.get("trigger") if isinstance(sc, dict) else None
            z = (trig.get("zone") if isinstance(trig, dict) else None) or []
            if len(z) != 4 or z[0] != z[2] or z[1] != z[3]:
                continue
            tile = (int(z[0]), int(z[1]))
            to = sc.get("room")
            if isinstance(to, (list, tuple)) and len(to) == 3 and (sc.get("every") or not sc.get("flag"))                     and (to[0] == room or to[0] in rooms):   # (a scene that ends with you in a room: a cannon, a coaster car, the mine lift -
                rides.setdefault(tile, []).append((sc.get("condition") or [], (to[0], (int(to[1]), int(to[2])))))   #  BW's Gyms two years ago, 11-29)
                continue
            if sc.get("flag") and not sc.get("every") and not sc.get("cast") and not flags.get(sc["flag"]):
                switches.setdefault(tile, sc["flag"])   # (a one-shot switch: stepping on it sets its flag - Striaton's curtains two years ago)
                self._guide_oneway = getattr(self, "_guide_oneway", set()) | {sc["flag"]}
                continue
            if not sc.get("every"):
                continue
            you = next((c["you"] for c in sc.get("cast") or [] if isinstance(c, dict) and c.get("you")), None)
            if you:
                rides.setdefault(tile, []).append((sc.get("condition") or [], (room, tuple(you[-1]))))
            then = str(sc.get("then") or "")
            if then.startswith("event:"):
                ev = story_events.EVENTS.get(then[6:]) or {}
                if ev.get("toggle"):
                    switches[tile] = ev["toggle"]
        return rides, switches

    def _guide_lifts(self, room):
        """{tile: [[floor label, room, x, y], ...]} for a room's lift panels (a sign whose event is {"lift": [...]}: Driftveil
        Gym's mine lift, the Luxury Suites', Castelia's towers). Unova's card, 11-24: the marker saw no way through them."""
        rooms = self.town_map.get("rooms") or {}
        m = rooms.get(room) if room else self.town_map
        from src.world import guide
        out = {}
        for k, e in ((m or {}).get("sign_events") or {}).items():
            ev = ((e or {}).get("event") or {}) if isinstance(e, dict) else {}
            lift = ev.get("lift")
            if lift and ev.get("requires") and not guide._ok(self.game.story_manager, ev["requires"]):
                continue   # (a lift that won't take you yet: the League statue's, till the Elite Four are beaten - 11-25)
            if lift:
                out[tuple(int(v) for v in k.split(","))] = [f for f in lift if f[1] != room and f[1] in rooms]
        return out

    def _bar_met_tog(self, bar, tog):
        """A bar whose "until" is only flags, with the switches in tog pressed: Striaton's curtains (two years ago, 11-29)."""
        u = bar.get("until") if isinstance(bar, dict) else None
        cond = u.get("condition") if isinstance(u, dict) and set(u) == {"condition"} else None
        if not cond:
            return False
        cond = cond if isinstance(cond, (list, tuple)) else [cond]
        return any(str(c).replace("not:", "") in tog for c in cond) and self._ride_ok(cond, tog)

    def _ride_ok(self, cond, tog):
        """A ride's condition as the flags stand with the switches in tog flipped."""
        flags = self.game.story_manager.story_flags
        for c in (cond if isinstance(cond, (list, tuple)) else [cond]):
            c = str(c)
            neg = c.startswith("not:")
            f = c[4:] if neg else c
            if (bool(flags.get(f)) ^ (f in tog)) == neg:
                return False
        return True

    def _way_kind(self, room, to):
        """A room's passage to another room: "stairs", or "lift_way" where the room says it's a lift ("lift_ways": the
        rooms its lift goes to - Paldea's Zero Gate lift, G5 12-11)."""
        rm = (self.town_map.get("rooms") or {}).get(room) if room else self.town_map
        return "lift_way" if to in ((rm or {}).get("lift_ways") or ()) else "stairs"

    def _guide_passages(self, room):
        """[(tile, the room it leads to (None: outside), what kind)] for a room's doors, mats, stairs, pads and cocoons."""
        part, out = self._guide_part(room), []
        rooms = self.town_map.get("rooms") or {}
        for (t, _way), (to, _xy) in self._guide_cocoons(room).items():
            if to != room:
                out.append((t, to, "cocoon"))
        for t, target in part["exits"].items():
            target = str(target)
            if target.startswith("OUT:"):
                out.append((t, None, "out"))
            elif target.startswith("ROOM:"):
                to = None if target[5:] == "MAIN" else target[5:]
                if to is None or to in rooms:   # (ROOM:MAIN is the building's front door back to the town: "Way out", Unova 11-24)
                    out.append((t, to, "out" if to is None else self._way_kind(room, to)))
        dyn = (rooms.get(room) or {}).get("dynamic_exit") if room else None
        if dyn:   # (a lift car leads to every floor it serves: its attendant takes you there)
            mat = next((t for t, target in part["exits"].items() if str(target).startswith("ROOM:")), None)
            out += [(mat, to, "stairs") for to in dyn.get("rooms") or [] if mat is not None and to in rooms and to != self._car_floor(room)]
        if room is None:
            for t in part["doors"]:
                to = (self.town_map.get("inside") or {}).get("%d,%d" % t)
                if to in rooms:
                    out.append((t, to, "door"))
        for t, (to, _x, _y) in part["pads"].items():
            if to in rooms:
                out.append((t, to, "pad"))
        for t, floors in self._guide_lifts(room).items():   # (a lift panel: every floor it serves)
            out += [(t, f[1], "lift") for f in floors]
        for t, lands in self._guide_rides(room)[0].items():   # (a ride to another room: Driftveil's mine lift two years ago)
            out += [(t, to, "car") for _c, (to, _xy) in lands if to != room]
        return out

    def _guide_rooms(self):
        """{room: (how many passages from where you are, the passage of this room that starts the way)}."""
        here = getattr(self, "room", None)
        seen, q = {here: (0, None)}, deque([here])
        from src.world import think
        while q:
            cur = q.popleft()
            think.tick()
            for t, to, kind in self._guide_passages(cur):
                if to not in seen:
                    seen[to] = (seen[cur][0] + 1, seen[cur][1] or (to, kind) if cur != here else (to, kind))
                    q.append(to)
        return seen

    def _guide_aim(self, mission):
        """(tiles, label) of what the tracked mission needs in this place, tiles a set of (room, tile) (room None: the
        map itself): its next step's spot, else someone or a door that does what it needs, else the ways out toward
        its next stop. None: nothing here."""
        from src.world import guide
        game, here = self.game, getattr(self, "room", None)
        rooms = self.town_map.get("rooms") or {}
        step = guide.current_step(game, mission)
        if step and step.get("room"):   # (a room that "becomes" another on this save: Bea's / Gordie's halls on Sword, same spots - 12-06)
            step = dict(step, room=self._room_becomes(step["room"]))
        if step and step.get("at") and "floor" not in step and (step.get("room") is None or step["room"] in rooms) \
                and step.get("area", guide.mission_target(game, mission)) == self.area_key:
            return ({(step.get("room"), tuple(step["at"]))}, step.get("label") or "Here")
        reach = self._guide_rooms()
        px, py = self.player
        near = lambda t: abs(t[0] - px) + abs(t[1] - py)
        from src.world import think
        for room in sorted(reach, key=lambda r: (reach[r][0], str(r))):
            think.tick()
            part = self._guide_part(room)
            people = self._people() if room == here else \
                {t: (next((o for o in opt["any"] if self._shown(o)), None) if "any" in opt else opt)
                 for t, opt in part["people"].items() if self._shown(opt)}
            for spot, opt in sorted(people.items(), key=lambda kv: near(kv[0])):
                if opt and guide.advances_goal(game, self.area_key, opt, mission):
                    return ({(room, spot)}, "Here")
            if room is None and here is None:
                for spot, kind in sorted(part["doors"].items(), key=lambda kv: near(kv[0])):
                    if any(guide.advances_goal(game, self.area_key, o, mission) for o in self._door_options(kind)):
                        return ({(room, spot)}, "Here")
        if here is not None and None in reach:   # (11-30, Kalos: inside a building, its rooms' people first, then the street's
            part = self._guide_part(None)        #  doors - in Laverre Gym Valerie is three rooms in, and the Gym's own front
            for spot, kind in sorted(part["doors"].items(), key=lambda kv: near(kv[0])):   # door, one room away, sent you out)
                if any(guide.advances_goal(game, self.area_key, o, mission) for o in self._door_options(kind)):
                    return ({(None, spot)}, "Here")
        ways = {}   # area -> {(room, tile)}: the ways out of the place, from any of its rooms; a door that is a place of its own
        for room in reach:
            part = self._guide_part(room)
            for t, target in part["exits"].items():
                if not str(target).startswith(("OUT:", "ROOM:")):
                    ways.setdefault(target, set()).add((room, t))
            for t, opt in part["people"].items():   # (whoever runs a way out from inside its building: the harbour's sailor and the boats)
                for o in (opt["any"] if "any" in opt else [opt]):
                    to = guide.leads_to(game, self.area_key, o) if self._shown(o) else None
                    _tvs = [x for x in guide.travel_targets(game, o.get("event"), self.area_key) if x != self.area_key]   # (a lift, or
                    if not to and _tvs and self._shown(o) \
                            and str(game.story_manager.area_region(self.area_key)).upper() in guide.PEOPLE_LINKS:   # a pick of places)
                        for _tv in _tvs[1:]:   # (someone whose event takes you there - Hau'oli's marina ferry to Heahea: the guide's
                            ways.setdefault(_tv, set()).add((room, t))   # way on; Alola 12-01 - or each place of a pick: Hisui 12-03)
                        to = _tvs[0]
                    if to:
                        ways.setdefault(to, set()).add((room, t))
        if None in reach:
            for t, kind in self._guide_part(None)["doors"].items():
                for o in self._door_options(kind):
                    to = guide.leads_to(game, self.area_key, o)
                    if to and to not in ways:
                        ways[to] = {(None, t)}
        hop = guide.map_hop(game, list(ways))
        if not hop or hop == self.area_key or hop not in ways:
            return None
        return (self._ways_on(hop, ways[hop], mission), self._exit_label(hop))

    def _ways_on(self, hop, tiles, mission):
        """Of several ways out to the next place, the ones that come out in the part of it that leads on (11-24, Hoenn:
        Fortree's tree-top walkways come down by five ladders into four parts of the town, and only one part has the way
        east). Ways out to a town pair up with its ways back here in reading order, as _arrive does; the part you land in
        is flooded over its plain ground. All of them when that can't be told."""
        from src.world import guide
        _cd = __import__("src.world.cliff_drops", fromlist=["shut"])   # (not a cliff up from below, while another way is open: Paldea 12-18)
        _up = {(r, t) for r, t in tiles if r is None and _cd.shut(self.game.story_manager, self.area_key, t, hop)}
        if _up and len(_up) < len(tiles):
            tiles = {w for w in tiles if w not in _up}
        if not getattr(self, "room", None) and any(r is not None for r, t in tiles):   # (11-30, Kalos: a way out in a corner of the street you
            me = self._part_of(self.player)                                           #  can't walk to - Ambrette's to Route 8's Cyllage half - when a
            if me is not None:                                                        #  building's way out is there instead: the Aquarium's back door)
                tiles = {(r, t) for r, t in tiles if r is not None or self._part_of(t) in (None, me)}
        mine = sorted((t for r, t in tiles if r is None), key=lambda t: (t[1], t[0]))
        if len(mine) < 2:
            return tiles
        _st = guide.current_step(self.game, mission) if mission else None   # (the next place holds the way-point, in one of its
        if _st and _st.get("area") == hop and not _st.get("room"):   # parts: the ways out that land where it can be walked to -
            _gt = guide.step_ways(self.game, hop, _st)               # Honey Island's north side, Route 24's lookout; 12-21)
            _trip = {t: guide.part_trip(self.game, self.area_key, t, hop, hop, goal_tiles=_gt) for t in mine} if _gt else {}
            _best = min((v for v in _trip.values() if v is not None), default=float("inf"))
            if _best != float("inf"):
                return {(r, t) for r, t in tiles if r is not None or _trip.get(t) == _best}
        goal = guide.mission_target(self.game, mission)
        path = guide.path_to(self.game, hop, goal, came=self.area_key) if goal and goal != hop else None
        nxt = path[1] if path and len(path) > 1 else None
        other = story_map(self.game, hop) if nxt else None
        _good = guide.good_ways(self.game, self.area_key, [t for r, t in tiles if r is None], hop, nxt)   # (a place in parts, by
        if _good:                                                     #  the table: Route 213's sea edge can't reach Valor Lakefront; 11-24)
            return {(r, t) for r, t in tiles if r is not None or t in _good}
        if nxt and any(r is not None for r, t in tiles):   # (11-30, Kalos: every way out of the street lands in a part with no way on -
            groups = guide.place_groups(self.game, hop)    #  Ambrette's to Route 8's Connecting Cave half - while a building's own way
            if groups:                                     #  out lands right: the Aquarium's back door, the way to Cyllage)
                lp = [guide.landing_part(self.game, self.area_key, t, hop) for r, t in tiles if r is None]
                if lp and all(i is not None and not any(e[3] == nxt for e in groups[i]) for i in lp):
                    return {(r, t) for r, t in tiles if r is not None}
        if not isinstance(other, dict) or other.get("floors") or not other.get("art"):
            return tiles
        art, ex = other["art"], other.get("exits") or {}
        back = sorted(((x, y) for y, row in enumerate(art) for x, c in enumerate(row) if ex.get(c) == self.area_key), key=lambda t: (t[1], t[0]))
        if len(back) != len(mine):
            return tiles
        H, W = len(art), len(art[0])
        plain = lambda t: 0 <= t[0] < W and 0 <= t[1] < H and art[t[1]][t[0]] == "."
        good = set()
        # (12-09 Checks: each flood's answer kept per tile of the next map - every tile it crossed leads on the same way. It
        #  ran on every draw, a whole map per way out: Paldea's Glaseado North 30+ s a frame, Casseroya the same)
        memo = _WAYS_ON_MEMO.setdefault((hop, nxt, id(art)), {})
        for i, t in enumerate(mine):
            bx, by = back[i]
            land = next(((bx + dx, by + dy) for dx, dy in ((0, 1), (0, -1), (-1, 0), (1, 0)) if plain((bx + dx, by + dy))), None)
            if land is None:
                return tiles
            if land in memo:
                if memo[land]:
                    good.add((None, t))
                continue
            seen, q = {land}, deque([land])
            hit = False
            while q and not hit:
                x, y = q.popleft()
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= n[0] < W and 0 <= n[1] < H and ex.get(art[n[1]][n[0]]) == nxt:
                        hit = True
                        break
                    if n not in seen and plain(n):
                        seen.add(n)
                        q.append(n)
            memo.update(dict.fromkeys(seen, hit))
            if hit:
                good.add((None, t))
        return good or tiles

    def _guide_walk(self, goals, tog=frozenset(), frm=None):
        """The shortest walk from where you stand to one of goals ({(room, tile)}), over this place's rooms: through
        doors, mats, stairs and pads, round whoever and whatever stands in the way now. -> (the goal reached, the first
        door / mat / stairs / pad on the way and its kind, or None when the goal is in this room), or None: no way."""
        from src.world import think   # (12-17: worked out a few ms a frame as you walk - src/world/guide_look.py)
        here = getattr(self, "room", None)
        # (F3b/F4 12-10, Paldea's whole-area maps: the search covers 100,000+ tiles, a third of a second. On a big map the
        #  last path found is kept: standing on it, with the way ahead still clear and no flag changed since, the answer
        #  is the same - the goal, and the first door / pad still ahead - so no new search. Off it, or anything changed: search.)
        _big = max(getattr(self, "w", 0), getattr(self, "h", 0)) > self.BIG_MAP and not here and not tog and frm is None
        _flags = getattr(getattr(self.game, "story_manager", None), "story_flags", None) or {}
        _mkey = (getattr(self, "area_key", None), frozenset(goals), hash(tuple(sorted((k, repr(v)) for k, v in _flags.items() if not str(k).startswith("_"))))) if _big else None   # (G6 12-11: not the "_" step counters)   # (every flag and value: a counter going 1 -> 2, or one set while another clears, searches again)
        _memo = getattr(self, "_guide_memo", None) if _big else None
        if _memo and _memo[0] == _mkey:
            _i = _memo[1].get((here, tuple(self.player)))
            if _i is not None:
                _busy = set(self._people()) | set(self._rot_bars())
                _ahead = _memo[2][_i:]   # (from your own tile on: each entry's via is its way out)
                if not any(r == here and t in _busy for (r, t), _v in _ahead[1:]):
                    _first = next((v for _n, v in _ahead if v is not None), None)
                    return (_memo[3], _first)
        rooms = self.town_map.get("rooms") or {}
        inside = self.town_map.get("inside") or {}
        shut, parts = {}, {}   # room -> tiles nobody can stand on now: its people, whatever bars the way
        P = lambda room: parts.get(room) or parts.setdefault(room, self._guide_part(room))
        busy = set(self._people()) | set(self._rot_bars())   # (what bars the way as the story stands this moment: the map's own list is looked at afresh, a gate just opened counts)
        met = lambda bar: self._bar_met(bar) or bool(tog) and self._bar_met_tog(bar, tog)
        for bar in getattr(self, "_bar_list", []):
            if not met(bar) and self._bar_here(bar):
                busy.update(tuple(t) for t in bar.get("tiles", []))
        surf, cut, fall = self._has("HM_SURF"), self._has("HM_CUT"), self._has_waterfall()
        climb = self._has("HM_ROCK_CLIMB")
        from src.world import paldea_rides as _prd
        _lks = (_prd.links(self.game.story_manager, self.area_key, (self.town_map or {}).get("art") or [])
                if not climb and _prd.here(self.game.story_manager) else {})
        rows, ways = self.rows, self.exits

        def closed(room):
            if room not in shut:
                part = P(room)
                m = rooms[room] if room else self.town_map
                no = {t for t, opt in part["people"].items() if self._shown(opt)}
                for bar in m.get("barred", []):
                    if not met(bar) and self._bar_here(bar):
                        no.update(tuple(t) for t in bar.get("tiles", []))
                shut[room] = no
            return shut[room]

        def free(room, t):
            if room == here:
                x, y = t
                if not (0 <= x < self.w and 0 <= y < self.h) or t in busy:
                    return False
                c = rows[y][x]
                return c == "." or t in ways or (c == "o" and surf) or (c == "2" and cut) or (c == "$" and fall) or (c == "/" and climb)
            part = P(room)
            return t in part["open"] and t not in closed(room)

        def arrive(room, came):
            """Where you stand in a room, come in by its way out that leads back to came (as _go does)."""
            part = P(room)
            if room is None and came.startswith("OUT:"):
                x, y = (int(v) for v in came[4:].split(","))
                return (x, y + 1) if free(None, (x, y + 1)) else (x, y - 1) if free(None, (x, y - 1)) else None
            mats = [t for t, target in part["exits"].items() if target == came]   # (in the map's own order, as _go takes the middle one: sorted, Castelia's Unity Pier ring of steps landed you north of it - you come out east; 11-29)
            if not mats:
                return None
            t = mats[len(mats) // 2]
            return next(((t[0] + dx, t[1] + dy) for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0))
                         if free(room, (t[0] + dx, t[1] + dy)) and (t[0] + dx, t[1] + dy) not in part["exits"]), None)

        def beyond(room, t):
            """(where a door, mat, stairs or pad on t takes you, its kind), or None."""
            part = P(room)
            target = part["exits"].get(t)
            if target is not None:
                target = str(target)
                if target.startswith("OUT:"):
                    return ((None, arrive(None, target)), "out")
                if target.startswith("ROOM:"):
                    to = None if target[5:] == "MAIN" else target[5:]
                    return ((to, arrive(to, "ROOM:" + (room or "MAIN"))), "out" if to is None else self._way_kind(room, to)) if to is None or to in rooms else None
                return None
            if room is None and t in part["doors"]:
                to = inside.get("%d,%d" % t)
                return ((to, arrive(to, "OUT:%d,%d" % t)), "door") if to in rooms else None
            if t in part["pads"]:
                if (t in busy) if room == here else (t in closed(room)):   # (someone stands on it: no way through it - Lavaridge Gym's
                    return None                                          #  trainers on its sand pits, 11-24)
                to, x, y = part["pads"][t]
                to = room if to == "" else to
                return ((to, (x, y)), "pad") if to == room or to in rooms else None
            return None

        from src.dungeon.art import LEDGES as _LEDGES
        _coc = {}
        cocoons = lambda room: _coc[room] if room in _coc else _coc.setdefault(room, self._guide_cocoons(room))
        _rid = {}
        rides = lambda room: _rid[room] if room in _rid else _rid.setdefault(room, self._guide_rides(room)[0])
        _lif = {}
        lifts = lambda room: _lif[room] if room in _lif else _lif.setdefault(room, self._guide_lifts(room))
        start = frm or (here, tuple(self.player))   # (frm: walked on from a switch just pressed - the coaster's cars go one way)
        _sp = {}

        def special(room):
            """The tiles of a room the search must look at closely: its ways out, doors, pads, ride and lift tiles and cocoons.
            Every other tile is plain ground, a ledge or a counter (G6 12-12, Paldea: Area Two's 114,000 tiles each looked
            up every ride, lift and cocoon and asked where it leads - 0.8 s a search; the same answer, a fraction of it)."""
            if room not in _sp:
                part = P(room)
                _sp[room] = (set(part["exits"]) | set(part["doors"]) | set(part["pads"]) | set(rides(room)) | set(lifts(room))
                             | {k[0] for k in cocoons(room)})
            return _sp[room]
        W_, H_ = self.w, self.h
        _ph = P(here)["grid"]
        _pk = (id(rows), id(_ph), surf, cut, fall, climb, frozenset(special(here)))
        _pm = self.__dict__.get("_guide_plain")
        if not _pm or _pm[0] != _pk:   # (this room's plain ground: walkable now by your HMs, not a way out, door, pad, ride, lift, cocoon,
            _ok = "." + ("o" if surf else "") + ("2" if cut else "") + ("$" if fall else "") + ("/" if climb else "")   # ledge, counter
            _spc, _pl = special(here), bytearray(W_ * H_)   # or spin tile - kept while those stand; who stands where is looked at each step)
            for _y in range(H_):
                think.tick()
                _r, _g = rows[_y], (_ph[_y] if _y < len(_ph) else "")
                for _x in range(W_):
                    _gc = _g[_x] if _x < len(_g) else ""
                    if _r[_x] in _ok and (_x, _y) not in _spc and _gc != "m" and _gc not in "3456" and _LEDGES.get(_gc) is None:
                        _pl[_y * W_ + _x] = 1
            _pm = self._guide_plain = (_pk, _pl)
        plain = _pm[1]
        prev, q = think.spent({start: None}), deque([start])
        found, _n = None, 0
        while q and found is None:
            _n += 1
            if not _n & 31:
                think.tick()
            cur = q.popleft()
            room, (x, y) = cur
            part = P(room)
            spec = special(room)
            grid = part["grid"]
            for dx, dy in DIRS:
                n = (x + dx, y + dy)
                if (room, n) in goals:
                    found = (room, n)
                    if found not in prev:   # (the goal already reached, the start itself included: a second link would loop - Unova 11-23)
                        prev[found] = (cur, None)
                    break
                if room == here and 0 <= n[0] < W_ and 0 <= n[1] < H_ and plain[n[1] * W_ + n[0]]:   # (plain ground: a step, as the
                    if n not in busy and (room, n) not in prev:                                       #  long way below takes it)
                        prev[(room, n)] = (cur, None)
                        q.append((room, n))
                    continue
                if 0 <= n[1] < len(grid) and 0 <= n[0] < len(grid[0]) and grid[n[1]][n[0]] == "m":   # (someone behind a counter: talked to across it)
                    over = next(((room, (n[0] + k * dx, n[1] + k * dy)) for k in (1, 2) if (room, (n[0] + k * dx, n[1] + k * dy)) in goals), None)
                    if over:
                        found = over
                        if found not in prev:
                            prev[found] = (cur, None)
                        break
                if n in spec:   # (G6 12-12: a cocoon, ride, lift, door, mat or pad tile - plain ground skips these looks)
                    coc = cocoons(room).get((n, (dx, dy)))   # (into a cocoon that way: its thread carries you on, Castelia Gym)
                    if coc is not None:
                        if coc not in prev:
                            prev[coc] = (cur, (n, "cocoon"))
                            q.append(coc)
                        continue
                    _rd = rides(room).get(n)   # (onto a ride's tile: it carries you to its landing, as its switch stands - Nimbasa's coaster)
                    if _rd:
                        _land = next((l for c, l in _rd if self._ride_ok(c, tog)), None)
                        if _land is not None:
                            dest = _land
                            if dest not in prev:
                                prev[dest] = (cur, (n, "car"))
                                q.append(dest)
                            continue
                    _lf = lifts(room).get(n)   # (a lift panel: read it and pick a floor - Driftveil Gym's mine lift, 11-24)
                    if _lf is not None:
                        for f in _lf:
                            dest = (f[1], (int(f[2]), int(f[3])))
                            if dest not in prev:
                                prev[dest] = (cur, (n, "lift", f))
                                q.append(dest)
                        continue
                    on = beyond(room, n)
                    if on is not None:
                        dest, kind = on
                        if dest[1] is not None and dest not in prev:
                            prev[dest] = (cur, (n, kind))
                            q.append(dest)
                        continue
                if 0 <= n[1] < len(grid) and 0 <= n[0] < len(grid[0]) and _LEDGES.get(grid[n[1]][n[0]]) == (dx, dy):
                    over = (n[0] + dx, n[1] + dy)   # (a ledge from its high side: hop over it, as the walker does - Lavaridge Gym, 11-24)
                    if free(room, over) and over not in part["doors"] and (room, over) not in prev:
                        prev[(room, over)] = (cur, None)
                        q.append((room, over))
                    continue
                if room is None and (n[0] - dx, n[1] - dy, dx, dy) in _lks and (None, _lks[(n[0] - dx, n[1] - dy, dx, dy)][0]) not in prev:
                    over = _lks[(n[0] - dx, n[1] - dy, dx, dy)][0]   # (over a steep face on Paldea's ride, 12-12)
                    if free(room, over) and over not in part["doors"]:
                        prev[(room, over)] = (cur, None)
                        q.append((room, over))
                    continue
                if n not in part["exits"] and n not in part["doors"] and free(room, n):
                    if grid[n[1]][n[0]] in "3456":   # (a spin tile: it carries you its way till something stops you, or a stop tile does)
                        way = {"3": (-1, 0), "4": (1, 0), "5": (0, -1), "6": (0, 1)}
                        d = way[grid[n[1]][n[0]]]
                        for _ in range(len(grid) * len(grid[0])):
                            nxt = (n[0] + d[0], n[1] + d[1])
                            if not free(room, nxt) or nxt in part["doors"]:
                                break
                            n = nxt
                            if grid[n[1]][n[0]] in way:
                                d = way[grid[n[1]][n[0]]]
                            elif n in part["stops"] or n in part["exits"] or n in part["pads"]:
                                break
                        on = beyond(room, n) if n in part["exits"] else None
                        if on is not None:
                            if on[0][1] is not None and on[0] not in prev:
                                prev[on[0]] = (cur, (n, on[1]))
                                q.append(on[0])
                            continue
                    if (room, n) not in prev:
                        prev[(room, n)] = (cur, None)
                        q.append((room, n))
        if found is None:
            if _big:
                self._guide_memo = None
            return None
        first, node = None, found
        _path = [(found, None)]   # (the walk back: [(node, the via that led into the next node)], goal first)
        for _ in range(len(prev) + 1):   # (bounded: back-links can never spin forever)
            if prev.get(node) is None:
                break
            node, via = prev[node]
            _path.append((node, via))
            if via is not None:
                first = via
        if not tog and frm is None:   # (the guide arrow runs along it: this room's part, to the first way out of it)
            _tr = []
            for _k in range(len(_path) - 1, -1, -1):
                _tr.append(_path[_k][0][1])
                if _path[_k][1] is not None:
                    _tr.append(_path[_k][1][0])
                    break
            self._trail, self._trail_at = _tr, (self.area_key, here)
        if _big:   # (start first: each node, then the via that leads out of it toward the goal)
            _fw = [(_path[k][0], _path[k][1]) for k in range(len(_path) - 1, -1, -1)]
            self._guide_memo = (_mkey, {nd: k for k, (nd, _v) in enumerate(_fw)}, _fw, found)
        return (found, first)

    def _guide_toward(self, goals, label):
        """The tile to head for now: the nearest of the goals you can walk to when it's in this room (a person: where
        they stand now), else the door, mat, stairs or pad that starts the way to it. With no way you can walk yet:
        what opens one in this room (a quiz machine, a trash can to search), else the goal itself, or the first
        passage toward its room."""
        here = getattr(self, "room", None)
        mos = getattr(self, "motions", {})
        live = lambda t: mos[t].pos if t in mos and not mos[t].gone else t   # (a person: where they stand now)
        goals = {(r, live(tuple(t)) if r == here else tuple(t)) for r, t in goals}
        px, py = self.player
        near = lambda t: (abs(t[0] - px) + abs(t[1] - py), t)
        names = {"out": "Way out", "stairs": "Stairs", "pad": "Warp", "door": "Here", "cocoon": "Cocoon", "car": "Ride", "lift": "Lift",
                 "lift_way": "Lift"}
        if (here, tuple(self.player)) in goals:
            return (tuple(self.player), label)
        hit = self._guide_walk(goals)
        if not hit:   # (no way as the switches stand: the switch, or two, whose flip opens one - Nimbasa's coaster, 11-24)
            sw = {}
            for r in [here] + [r for r in (self.town_map.get("rooms") or {}) if r != here]:
                for t, f in self._guide_rides(r)[1].items():
                    sw.setdefault(f, (r, t))
            if sw:   # (a search over the switches' states and where you stand: each switch you can reach from there, as they
                from collections import deque as _dq   #  stand, flips one flag and leaves you on it; the first switch on the
                first_of, q2 = {(frozenset(), None): None}, _dq([(frozenset(), None)])   #  shortest run of presses that opens a way)
                while q2 and len(first_of) < 400:
                    T, at = q2.popleft()
                    if T and self._guide_walk(goals, T, at):
                        return self._guide_toward({sw[first_of[(T, at)]]}, "Switch")
                    for f, spot in sw.items():
                        S2 = ((T | {f}) if f in getattr(self, "_guide_oneway", ()) else (T ^ {f}), spot)
                        if S2 not in first_of and spot != at and self._guide_walk({spot}, T, at):
                            first_of[S2] = first_of[(T, at)] or f
                            q2.append(S2)
        if hit:
            (room, tile), first = hit
            if first is None:
                return (tile, label)
            if first[1] == "lift":   # (the floor to pick: the runner's panel reads it, as a dungeon lift's - _lift_plan)
                self._lift_plan = first[2]
                return (first[0], "Lift to " + str(first[2][0]))
            if first[0] == tuple(self.player):   # (you're standing on the pad to take: step off it, then back on)
                off = next(((px + dx, py + dy) for dx, dy in DIRS if self._open((px + dx, py + dy)) and (px + dx, py + dy) not in self.exits
                            and (px + dx, py + dy) not in getattr(self, "links", {})), None)
                if off:
                    return (off, names[first[1]])
            return (first[0], label if first[1] == "door" and room != here and len({r for r, _t in goals}) == 1
                    and self._guide_rooms().get(room, (9, None))[0] == 1 else names[first[1]])
        mine = sorted((t for r, t in goals if r == here), key=near)
        if mine:   # (it's in this room, and there's no way to it yet)
            unlock = self._guide_unlock()
            return unlock or self._guide_round(mine[0]) or (mine[0], label)
        rooms = self._guide_rooms()
        room = min((r for r, _t in goals), key=lambda r: (rooms.get(r, (99, None))[0], str(r)))
        first = rooms.get(room, (0, None))[1]
        if not first:
            return None
        ways = {t for t, target in self.exits.items() if str(target).startswith(("OUT:", "ROOM:"))} | set(self.doors) | set(getattr(self, "room_links", {}))             | {t for (t, _w) in self._guide_cocoons(here)}
        tiles = [(t, kind) for t, to, kind in self._guide_passages(here) if to == first[0] and t in ways]
        if not tiles:
            return None
        t, kind = min(tiles, key=lambda tk: near(tk[0]))
        return (t, names.get(kind, "Here"))

    # ---------------------------------------------------------------- a place in parts (Jordan 11-24)
    # A walked map can be split into parts you can't walk between (Floccesy's dead end, Castelia's piers, Route 38's two
    # halves): each part is reached through the places around it. The parts are found from the map itself (the open
    # ground joined up, with the HMs you have); a map may name them, as the games do: "part_names": {"x,y": "Outskirts"}
    # (any tile of the part). The Journal marker points the way round to the part it needs, and arriving in a named part
    # shows its name with the place's.
    def _parts(self):
        """{tile: part number} for the place's own map (not its rooms), worked out once per HM set."""
        key = (self.area_key, self._has("HM_SURF"), self._has("HM_CUT"), self._has_waterfall(), self._has("HM_ROCK_CLIMB"))
        if getattr(self, "_parts_key", None) == key:
            return self._parts_map
        if getattr(self, "room", None):   # (the place's own map only; inside a room you're in no part)
            return {}
        rows, exits = self.rows, self.exits
        h, w = len(rows), len(rows[0]) if rows else 0
        surf, cut, fall = key[1], key[2], key[3]
        ok = lambda x, y: 0 <= x < w and 0 <= y < h and (rows[y][x] == "." or (x, y) in exits or (rows[y][x] == "$" and fall)
                                                       or (rows[y][x] == "o" and surf) or (rows[y][x] == "2" and cut) or (rows[y][x] == "/" and key[4]))
        part, n = {}, 0
        for y in range(h):
            for x in range(w):
                if (x, y) in part or not ok(x, y):
                    continue
                todo = [(x, y)]
                part[(x, y)] = n
                while todo:
                    cx, cy = todo.pop()
                    for dx, dy in DIRS:
                        q = (cx + dx, cy + dy)
                        if q not in part and ok(*q):
                            part[q] = n
                            todo.append(q)
                n += 1
        self._parts_key, self._parts_map = key, part
        return part

    def _part_of(self, t):
        """The part a tile belongs to (a person or a counter: the part beside it)."""
        parts = self._parts()
        t = tuple(t)
        if t in parts:
            return parts[t]
        return next((parts[(t[0] + dx, t[1] + dy)] for dx, dy in DIRS if (t[0] + dx, t[1] + dy) in parts), None)

    def _sign_word(self):
        """The name on the sign: the town's, with the part you're in (Floccesy Town - Outskirts)."""
        name = theme.pokemon_word(self.area_data.get("route_name") or self.area_key.replace("_", " ").title())
        part = self.part_name() if self.town_map and self.town_map.get("part_names") else None
        return f"{name} - {part}" if part else name

    def _room_sign(self, outside):
        """Out of a building, back outdoors: the town's sign again, where the game shows it (src/vfx/area_changes.py)."""
        from src.vfx import area_changes
        got = area_changes.floor_sign(self, self._sign_word, inside=not outside or bool(getattr(self, "room", None)))
        if got is not False:
            self.sign, self.banner = got, 0

    def part_name(self, t=None):
        """The name the map gives the part a tile (default: where you stand) is in, or None."""
        names = self.town_map.get("part_names") or {}
        if not names or getattr(self, "room", None):
            return None
        mine = self._part_of(t or self.player)
        for k, name in names.items():
            x, y = (int(v) for v in str(k).split(","))
            if mine is not None and self._part_of((x, y)) == mine:
                return name
        return None

    def _guide_round(self, goal):
        """(tile, label) of the way out of the part you stand in that leads round to the part the goal is in, or None
        (the same part, or no way round known). Goes by the places around: the shortest trip from one of this part's
        ways out to one of that part's."""
        if getattr(self, "room", None):
            return None
        from src.world import guide
        gp, mp = self._part_of(goal), self._part_of(self.player)
        if gp is None or mp is None or gp == mp:
            return None
        parts = self._parts()
        outer = lambda t: not str(t).startswith(("OUT:", "ROOM:"))
        theirs = {tg for t, tg in self.exits.items() if parts.get(t) == gp and outer(tg)}
        px, py = self.player
        best = None
        for t, tg in self.exits.items():
            if parts.get(t) != mp or not outer(tg):
                continue
            for o in theirs:
                path = [tg] if tg == o else guide.path_to(self.game, tg, o, avoid={self.area_key})
                if not path or (self.area_key in path[:-1]):
                    continue
                rank = (len(path), abs(t[0] - px) + abs(t[1] - py), t)
                if best is None or rank < best[0]:
                    best = (rank, t)
        if best is None:
            return None
        name = self.part_name(goal)
        return (best[1], f"To {name}" if name else "Way round")

    def _guide_unlock(self):
        """(tile, label) of what opens the way on in this room, when the Journal's spot can't be walked to yet: the
        nearest quiz machine not answered that you can walk to (Cinnabar Gym's), the next trash can to search
        (Vermilion Gym's: the marker goes from can to can, it doesn't know where the switches are)."""
        px, py = self.player
        near = lambda t: (abs(t[0] - px) + abs(t[1] - py), t)
        flags = self.game.story_manager.story_flags
        here = getattr(self, "room", None)
        todo = [t for t, ev in getattr(self, "sign_events", {}).items()
                if not flags.get((ev.get("event") or {}).get("flag")) and (near(t)[0] == 1 or self._guide_walk({(here, t)}))]
        if todo:
            return (min(todo, key=near), "Quiz")
        room = (self.town_map.get("rooms") or {}).get(getattr(self, "room", None)) or {}
        tc = room.get("trashcans")
        if tc and not flags.get(tc["open"]):
            cans, cols = [tuple(c) for c in tc["cans"]], int(tc.get("cols", 5))
            tried = getattr(self, "_cans_tried", set())
            left = [i for i in range(len(cans)) if i not in tried]
            if flags.get(tc["first"]) and getattr(self, "_can_first", None) is not None:   # (the second switch is in a can next to the first)
                r, c = divmod(self._can_first, cols)
                beside = [rr * cols + cc for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                          if 0 <= cc < cols and 0 <= rr and rr * cols + cc < len(cans)]
                left = [i for i in beside if i not in tried] or beside
            if left:
                return (min((cans[i] for i in left), key=near), "Search")
        return None

    def _draw_guide(self, screen, at):
        """The guide arrow you asked for (src/world/guide_arrow.py; the way itself kept looked up, as on the routes)."""
        from src.world import guide_arrow, guide_look
        guide_look.frame(self)
        guide_arrow.draw(self, screen, at)

    def _draw_minimap(self, screen):
        mm, s = self._minimap_rect(), self._mini_scale()
        if getattr(self, "_mini", None) is None or self._mini.get_size() != mm.size:
            self._mini = pygame.Surface(mm.size, pygame.SRCALPHA)
            self._mini.fill((10, 14, 24, 170))
            ground, k = self._mini, s
            if s < 1:   # (too wide for a pixel a tile: drawn at one, then scaled down)
                ground, k = pygame.Surface((self.w + 8, self.h + 8), pygame.SRCALPHA), 1
                ground.fill((150, 190, 230, 0))
            for y, row in enumerate(self.rows):
                for x, c in enumerate(row):
                    if c == ".":
                        ground.fill((150, 190, 230), (4 + x * k, 4 + y * k, k, k))
            if s < 1:
                self._mini.blit(dn.mini_shrunk(ground.subsurface((4, 4, self.w, self.h)), s), (4, 4))
            for x, y in self.exits:
                self._mini.fill((250, 200, 60), pygame.Rect(dn.mini_mark(x, y, s, 1 if s >= 1 else 0)).move(4, 4))
            for x, y in self.doors:
                self._mini.fill((240, 120, 90), pygame.Rect(dn.mini_mark(x, y, s, 1)).move(4, 4))
        screen.blit(self._mini, mm.topleft)
        for (x, y) in self._people():
            screen.fill((250, 210, 60), pygame.Rect(dn.mini_mark(x, y, s)).move(mm.x + 4, mm.y + 4))
        pygame.draw.circle(screen, (255, 255, 255), (int(mm.x + 4 + self.player[0] * s + s // 2), int(mm.y + 4 + self.player[1] * s + s // 2)), 3)

    def _draw_hud(self, screen, fonts):
        self._draw_journal(screen)
        from src.world import itemfinder as _ifd   # (the Dowsing MCHN's screen while it's on, 11-21)
        if _ifd.dowsing_on(self.game.story_manager):
            _v = self._view()
            _ifd.draw_dowsing(screen, pygame.Rect(_v.x + 12, _v.bottom - 112, 132, 100), _ifd.dowse(self.game.story_manager, self._hidden_now(), tuple(self.player),
                              lambda x, y: f"hidden_{self.area_key}_{getattr(self, 'room', None) or ''}_{x}_{y}"), fonts)
        if not (getattr(self, "dark", None) and self.light_radius() is not None):  # (a dark room's map isn't given away)
            self._draw_minimap(screen)
        from src.world import meals as _meals   # (a meal's powers going, under the small map; sign-off 12-15)
        _meals.draw_corner(self.game, screen, 16, self._minimap_rect().bottom + 10)
        W, H = self.game.width, self.game.height
        if getattr(self, "sign", None):   # (this region's game's sign: src/vfx/area_changes.py)
            self.sign.draw(screen, dn.map_view(self.game))
        name = theme.pokemon_word(self.area_data.get("route_name") or self.area_key.replace("_", " ").title())
        _pn = ((self.town_map.get("rooms") or {}).get(getattr(self, "room", None)) or {}).get("place_name")
        if _pn:   # (a room that is a place of its own - the Zero Gate's lift room, G5 12-11: its name, not the map's)
            name = theme.pokemon_word(_pn)
        if self.banner > 0 and self.town_map.get("part_names"):   # (a named part: "Floccesy Town - Outskirts")
            if getattr(self, "_banner_part", 0) == 0:
                self._banner_part = self.part_name()
            if self._banner_part:
                name = f"{name} - {self._banner_part}"
        if self.banner > 0:
            t = fonts["big"].render(name, True, (255, 255, 255))
            r = t.get_rect(center=(dn.map_view(self.game).centerx, int(H * 0.3))).inflate(60, 24)
            panel = pygame.Surface(r.size, pygame.SRCALPHA)
            panel.fill((10, 14, 24, min(200, self.banner * 4)))
            screen.blit(panel, r.topleft)
            t.set_alpha(min(255, self.banner * 5))
            screen.blit(t, t.get_rect(center=r.center))
        from src.states.overworld import stream_overlay as _so
        _so.draw(self, screen, fonts, dn.map_view(self.game))   # (a livestream over the map: Iono's Gym Test, Paldea)
        if not self._busy():
            mouse = pygame.mouse.get_pos()
            for rect, label, color, _a in self._buttons():
                theme.command_button(screen, rect, label, fonts["caption"], color, hover=rect.collidepoint(mouse))
        if self.toast_timer > 0:
            t = fonts["label"].render(self.toast, True, (255, 255, 255))
            r = t.get_rect(midtop=(dn.map_view(self.game).centerx, 100)).inflate(28, 14)
            pygame.draw.rect(screen, (30, 36, 58), r, border_radius=12)
            pygame.draw.rect(screen, theme.BAG, r, 2, border_radius=12)
            screen.blit(t, t.get_rect(center=r.center))
