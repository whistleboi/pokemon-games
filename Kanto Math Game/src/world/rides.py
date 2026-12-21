"""Riding your Pokemon on the map (12-02, the hub for Jordan: "Make riding sprite bases for regions with riding pokemon";
Jordan's picks, questions/SYSTEMS.md round 4: you seated on a big mount - "the side and back view of the player needs to be
visible from those POVs" - shown by what you're doing).

A ride is the Pokemon's own walking sheet (assets/graphics/dungeon/rides/<name>.png, 4 x 4: rows down, left, right, up; columns
its steps - dev/builders/import_ride_sheets.py: Everlasting X / Devastating Y's Ride Pager sheets and the Legends
Apotheosis pack's followers) drawn SCALE times its pixels (whole pixels, no stretching), in two layers with you between them:
your own character in a riding pose (dev/builders/draw_riders.py, 12-12: every character you can be), its neck or head over
your hands and lap. Where you sit and what is over you: SEATS, per ride and per way.

Which ride, by what you're doing (active()):
- Hisui: on the water Basculegion (hi_ride_basculegion); in the wild areas the land ride the Celestica Flute picked
  (src/world/hisui_rides.current: Wyrdeer till you pick, Ursaluna, Sneasler, or on foot); towns on foot.
- Orange: on the water Lapras, once it joins you (Jordan 12-13: no HM Surf there).
- Alola: on the water Lapras (the Lapras Paddle), or Sharpedo while you run (al_ride_sharpedo); on the routes Tauros
  while you run (al_ride_tauros); Mudsdale on Route 12's rough ground (al_ride_mudsdale, the map's "ride_ground");
  Stoutland while Stoutland Search is on (the MENU's STOUTLAND, once Mallow registers it: stoutland_on; gap G6, 12-14) -
  it sniffs out hidden items (src/world/itemfinder.py's panel).
- Paldea: Koraidon / Miraidon (src/world/paldea_rides.py; DarkusShadow's riding poses, 12-12): out in the wild while you run,
  jumping, gliding and climbing (src/world/paldea_jump.py), and on the water.
- Kanto: the Pokemon behind you, if it's one of Let's Go's 18 (PARTNERS; Jordan 12-12), out in the wild while you run; on
  the water Gyarados or Lapras, and for the Champion Aerodactyl, Charizard or Dragonite. Its shiny colours if it's shiny.
- Hoenn: on the water, the first Wailmer, Sharpedo or Kyogre on your team (ORAS's own Surf pictures).
- Kalos: Rhyhorn, Mamoswine or Skiddo while you're on it (xy_ride_rhyhorn / _mamoswine / _skiddo, batch 15's rides).
"""
import json
import os

import pygame

SCALE = 3   # (the ride sheets' pixels, x3: a mount about two of you tall - Jordan's pick, 12-02)
PX = 2 * SCALE   # (the sheets hold each drawn pixel twice: a mount pixel on the map)
# Where you sit, in the mount's own 32 x 32 pixels, per way (down, left, up; right is left mirrored): (x, y, what of the mount
# is drawn over you). Facing you: x its middle, y where your lap is behind its head. Each ride looked at on its own (12-12).
SEATS = {
    "tauros": ((15.5, 13, lambda x, y: y >= 12), (18.5, 18, lambda x, y: x <= 14 and y >= 14), (15.5, 17.5, lambda x, y: y >= 18 and 13 <= x <= 17)),
    "lapras": ((16.5, 10.5, lambda x, y: True), (23.5, 19, lambda x, y: x <= 19), (16.5, 19, lambda x, y: False)),
    "sharpedo": ((16.5, 7.5, lambda x, y: True), (21.5, 13, lambda x, y: x <= 18), (16.5, 18, lambda x, y: False)),
    "machamp": ((16.5, 8.5, lambda x, y: True), (19, 16, lambda x, y: x <= 16 and y >= 15), (16.5, 17, lambda x, y: False)),
    "mudsdale": ((15.5, 7.5, lambda x, y: True), (18.5, 17.5, lambda x, y: x <= 15), (15.5, 18, lambda x, y: False)),
    "stoutland": ((16, 13, lambda x, y: y >= 12), (19.5, 18, lambda x, y: x <= 16), (16, 19, lambda x, y: False)),
    "charizard": ((16, 10, lambda x, y: True), (19.5, 14, lambda x, y: x <= 15 or y >= 14), (16, 16, lambda x, y: 13 <= x <= 17 and 14 <= y <= 20)),
    "rhyhorn": ((15.5, 12.5, lambda x, y: y >= 12), (21, 16.5, lambda x, y: x <= 17), (15.5, 16, lambda x, y: False)),
    "mamoswine": ((15.5, 7.5, lambda x, y: True), (16.5, 8, lambda x, y: x <= 11), (15.5, 9, lambda x, y: False)),
    "gogoat": ((16, 8.5, lambda x, y: True), (19, 18, lambda x, y: x <= 16), (16, 18.5, lambda x, y: False)),
    "skiddo": ((16, 13, lambda x, y: y >= 12), (17.5, 21.5, lambda x, y: x <= 13), (16, 19, lambda x, y: False)),
    "wyrdeer": ((16, 12, lambda x, y: y >= 10), (18.5, 21, lambda x, y: x <= 14), (15, 20.5, lambda x, y: False)),
    "basculegion": ((15.5, 14.5, lambda x, y: y >= 14), (21, 13, lambda x, y: x <= 19), (15.5, 14, lambda x, y: False)),
    "sneasler": ((15.5, 7, lambda x, y: True), (21, 17.5, lambda x, y: x <= 18 and y >= 15), (15.5, 18, lambda x, y: False)),
    "braviary": ((15.5, 8, lambda x, y: True), (18.5, 9, lambda x, y: x <= 15 or (x >= 17 and y >= 9)), (15.5, 15, lambda x, y: False)),
    "ursaluna": ((16, 9.5, lambda x, y: True), (21, 12.5, lambda x, y: x <= 16), (16, 12, lambda x, y: False)),
    "koraidon": ((16, 14.5, lambda x, y: True), (17, 21.5, lambda x, y: x <= 11.5), (16, 21, lambda x, y: False)),
    "miraidon": ((16, 17, lambda x, y: True), (17.5, 22.5, lambda x, y: x <= 13), (16, 22.5, lambda x, y: False)),
    # (12-12: Let's Go's partners, ORAS's Wailmer, Kyogre, Latios and Latias, and Mantine: on the sheet that walks behind you, SHEETS)
    "aerodactyl": ((15.5, 10, lambda x, y: True), (16.5, 17, lambda x, y: x <= 13.5), (16, 19, lambda x, y: False)),
    "arcanine": ((16, 11, lambda x, y: y >= 10), (18.5, 18.5, lambda x, y: x <= 16.5), (16, 20, lambda x, y: False)),
    "dodrio": ((16, 6.5, lambda x, y: y >= 7), (21.5, 20.5, lambda x, y: x <= 20 and y <= 17), (16.5, 22, lambda x, y: False)),
    "dragonite": ((16, 8.5, lambda x, y: True), (19.5, 19.5, lambda x, y: x <= 15.5), (15.5, 20, lambda x, y: False)),
    "gyarados": ((12, 5.5, lambda x, y: y >= 6), (20.5, 16, lambda x, y: x <= 18 and y <= 16), (15.5, 18, lambda x, y: False)),
    "haunter": ((16, 13, lambda x, y: True), (18, 14, lambda x, y: False), (15.5, 15, lambda x, y: False)),
    "kangaskhan": ((16, 10.5, lambda x, y: True), (19.5, 20, lambda x, y: x <= 17), (16, 22, lambda x, y: False)),
    "onix": ((13, 6.5, lambda x, y: y >= 6), (21, 11, lambda x, y: x <= 18), (17, 10.5, lambda x, y: False)),
    "persian": ((16, 14.5, lambda x, y: y >= 13), (19.5, 19.5, lambda x, y: x <= 15.5), (16, 20, lambda x, y: False)),
    "rapidash": ((15.5, 7.5, lambda x, y: y >= 5), (20, 20.5, lambda x, y: x <= 16.5), (15.5, 21, lambda x, y: False)),
    "rhydon": ((16, 11, lambda x, y: True), (20, 17, lambda x, y: x <= 15), (16, 19, lambda x, y: False)),
    "snorlax": ((16, 7.5, lambda x, y: True), (22, 12.5, lambda x, y: x <= 18.5), (16.5, 15, lambda x, y: False)),
    "starmie": ((16, 9.5, lambda x, y: True), (18, 11, lambda x, y: x <= 16.5), (16, 19, lambda x, y: False)),
    "mantine": ((16, 13.5, lambda x, y: y >= 12), (15.5, 15, lambda x, y: False), (15.5, 15, lambda x, y: False)),
    "latios": ((16, 10, lambda x, y: True), (18.5, 18, lambda x, y: x <= 14.5), (15.5, 18, lambda x, y: False)),
    "latias": ((16, 10, lambda x, y: True), (18.5, 18, lambda x, y: x <= 14.5), (15.5, 18, lambda x, y: False)),
    "wailmer": ((16, 12, lambda x, y: True), (17.5, 12.5, lambda x, y: False), (16, 13.5, lambda x, y: False)),
    "kyogre": ((16, 20, lambda x, y: y >= 18), (17.5, 18.5, lambda x, y: False), (15.75, 19.5, lambda x, y: False)),
    # (12-14, Hoenn G12 D: Mega Rayquaza, the Delta Episode's ride into space - src/states/delta_ride.py; seen from behind)
    "rayquaza_mega": ((16, 10, lambda x, y: True), (18, 15, lambda x, y: x <= 14), (16, 14, lambda x, y: False)),
}
FINE = {"koraidon": 4, "miraidon": 4, "kyogre": 4, "rayquaza_mega": 4}   # (sheets 64 of their own pixels across a cell, each this many map pixels; seats still in 32nds)
# rides with no sheet of their own in rides/: the following-Pokemon sheet of that species (followers/<id>.png)
SHEETS = {"aerodactyl": 142, "arcanine": 59, "dodrio": 85, "dragonite": 149, "gyarados": 130, "haunter": 93, "kangaskhan": 115,
          "onix": 95, "persian": 53, "rapidash": 78, "rhydon": 112, "snorlax": 143, "starmie": 121, "mantine": 226,
          "latios": 381, "latias": 380, "wailmer": 320, "kyogre": 382, "rayquaza_mega": "384_mega",
          "charizard": 6, "lapras": 131, "machamp": 68, "rhyhorn": 111, "tauros": 128, "sharpedo": 319}   # (these six: for a shiny one)
# your own lap in your riding picture: so many map pixels under your chin (facing you), or over your feet (side, behind)
LAP = (15, 9, 12)
# the partners you ride in Kanto, by species (Let's Go's 18, Jordan 12-12): the one walking behind you carries you while you
# run outdoors; on the water Gyarados and Lapras, and once you are the Champion the three that fly
PARTNERS = {SHEETS[n]: n for n in ("aerodactyl", "arcanine", "charizard", "dodrio", "dragonite", "gyarados", "haunter", "kangaskhan",
                                   "lapras", "machamp", "onix", "persian", "rapidash", "rhydon", "rhyhorn", "snorlax", "starmie", "tauros")}
SWIMS, FLIES = {"gyarados", "lapras"}, {"aerodactyl", "charizard", "dragonite"}
SURFERS = {320: "wailmer", 319: "sharpedo", 382: "kyogre"}   # (Hoenn: ORAS's three with a Surf picture of their own)
WATER = {"lapras", "sharpedo", "basculegion", "koraidon_water", "miraidon_water"}   # ("<ride>_water": the same sheet and seat, swimming; 12-12)
ROWS = {(0, 1): 0, (-1, 0): 1, (1, 0): 2, (0, -1): 3}
_cache = {}


def _sheet(game, name):
    key = ("sheet", name)
    if key not in _cache:
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or "assets"
        kind, d = plain(name), os.path.join(base, "graphics", "dungeon")
        path = os.path.join(d, "rides", kind + ".png")
        if kind in SHEETS and ("_shiny" in name or not os.path.isfile(path)):
            path = os.path.join(d, "followers", *(["shiny"] if "_shiny" in name else []), f"{SHEETS[kind]}.png")
        try:
            img = pygame.image.load(path)
            _cache[key] = img.convert_alpha() if pygame.display.get_surface() is not None else img
        except (OSError, pygame.error):
            _cache[key] = None
    return _cache[key]


def plain(name):
    """A ride's own name: without "_shiny" (its shiny sheet) and "_water" (swimming)."""
    return name.replace("_water", "").replace("_shiny", "")


def _flag(story, f):
    return bool((getattr(story, "story_flags", None) or {}).get(f))


def _running():
    from src.states.overworld import dungeon as dn
    return bool(dn.running())


def _area(state):
    from src.world import seasons
    return seasons._areas(state.game).get(getattr(state, "area_key", None)) or {}


def on_water(state):
    """You're on the water (surfing) here."""
    if hasattr(state, "run") and hasattr(state, "_on_surf"):
        try:
            return bool(state._on_surf() or (state.anim > 0 and state._on_surf(state.anim_from)))
        except Exception:
            return False
    rows = getattr(state, "rows", None)
    x, y = getattr(state, "player", (0, 0))
    return bool(rows) and 0 <= y < len(rows) and 0 <= x < len(rows[y]) and rows[y][x] == "o"


def _own(mon, table):
    """The ride a Pokemon of yours is (table: {species: ride}), "_shiny" if it is, or None: another species, another form, fainted."""
    try:
        if mon is None or mon.current_hp <= 0 or str(getattr(mon, "form", "normal") or "normal").lower() != "normal":
            return None
        name = table.get(int(mon.id))
    except (AttributeError, TypeError, ValueError):
        return None
    return name and name + ("_shiny" if getattr(mon, "is_shiny", False) else "")


def partner(state):
    """The ride the Pokemon behind you is (Kanto, as in Let's Go), or None."""
    from src.pokemon import rowdy
    story = state.game.story_manager
    return None if rowdy.in_party(story) or not hasattr(state, "lead") else _own(state.lead(), PARTNERS)   # (a picture screen has no one walking)


def on_partner(state):
    """None follows: you're on the Pokemon that walks behind you (Kanto), or on Koraidon / Miraidon (Jordan 12-20)."""
    name = active(state)
    if not name:
        return False
    try:
        return str(state.game.story_manager.get_current_region()).upper() in ("KANTO", "PALDEA")
    except Exception:
        return False


def swimming(name):
    """This ride is in (or over) the water: its picture is you on it, no Surf mount under you."""
    return bool(name) and (name in WATER or name.endswith("_water"))


def active(state):
    """The ride you're on now (a key of SEATS), or None: on foot."""
    try:
        story = state.game.story_manager
        region = str(story.get_current_region()).upper()
    except Exception:
        return None
    if getattr(state, "room", None):
        return None
    water = on_water(state)
    if region == "KALOS":
        for f, m in (("xy_ride_rhyhorn", "rhyhorn"), ("xy_ride_mamoswine", "mamoswine"), ("xy_ride_skiddo", "skiddo")):
            if _flag(story, f):
                return m
        return None
    if region == "HOENN":
        if water:   # (the first of your team that is one of ORAS's three: you surf on it)
            own = next((n for n in (_own(p, SURFERS) for p in story.player_team) if n), None)
            return own and own + "_water"
        return None
    wild = _area(state).get("area_type") in ("wild_route", "dungeon") and str(_area(state).get("battle_type") or "") not in ("cave", "indoor")
    if region == "KANTO":
        name = partner(state)
        if not name:
            return None
        if water:
            swims = plain(name) in SWIMS or (plain(name) in FLIES and _flag(story, "beat_champion"))
            return name + "_water" if swims else None
        caves = str(_area(state).get("battle_type") or "") == "mountain" and "_ROUTE_" not in str(getattr(state, "area_key", ""))
        return name if wild and not caves and _running() else None   # (caves: Mt. Moon, Rock Tunnel and Victory Road are "mountain")
    if region == "HISUI":
        if water:
            return "basculegion" if _flag(story, "hi_ride_basculegion") else None
        from src.world import hisui_rides   # (the land ride the Celestica Flute picked - Wyrdeer till you pick: Hisui 12-02)
        return (hisui_rides.current(story) if wild else None) or None
    if region == "PALDEA":
        from src.world import paldea_rides   # (12-12)
        name = paldea_rides.mount(story)
        if not name or paldea_rides.crater(getattr(state, "area_key", None)):
            return None
        if water:
            return name + "_water"
        outdoors = _area(state).get("area_type") == "wild_route" and str(_area(state).get("battle_type") or "") != "cave"
        from src.world import paldea_jump   # (its jump, glide and climb: 12-20)
        return name if paldea_rides.air(state) or paldea_jump.up(state) or paldea_jump.riding(state) or (outdoors and _running()) else None
    if region == "ORANGE":   # (12-13, Jordan's card: Lapras carries you over the sea, as in 5.7 and the anime)
        return "lapras" if water and _flag(story, "orange_got_lapras") else None
    if region == "ALOLA":
        if water:
            if _running() and _flag(story, "al_ride_sharpedo"):
                return "sharpedo"
            return "lapras" if story.inventory.get("LAPRAS_PADDLE", 0) > 0 else None
        _rg = getattr(state, "_ride_tiles", None)
        _rg = _rg if isinstance(_rg, dict) else {}   # (rough ground: on Mudsdale while you cross it, as USUM's
        _here = {tuple(getattr(state, "player", (0, 0)))}  # Mudsdale Gallop; the step onto / off it too - 12-09)
        if getattr(state, "anim", 0) > 0 and getattr(state, "anim_from", None):
            _here.add(tuple(state.anim_from))
        if _here & _rg.get("mudsdale", set()) and _flag(story, "al_ride_mudsdale"):
            return "mudsdale"
        if stoutland_on(story):
            return "stoutland"
        return "tauros" if wild and _running() and _flag(story, "al_ride_tauros") else None
    return None


STOUTLAND_FLAG, STOUTLAND_ON = "al_ride_stoutland", "al_stoutland_on"


def stoutland_on(story):
    """Stoutland Search (USUM's Ride Pager): Mallow registered it, it's switched on, and you're in Alola."""
    try:
        here = str(story.get_current_region()).upper() == "ALOLA"
    except Exception:
        return False
    flags = story.story_flags or {}
    return here and bool(flags.get(STOUTLAND_FLAG)) and bool(flags.get(STOUTLAND_ON))


def toggle_stoutland(story):
    """Switch Stoutland Search on or off; returns the line to show."""
    on = not (story.story_flags or {}).get(STOUTLAND_ON)
    story.story_flags[STOUTLAND_ON] = on
    return ("Stoutland bounds over - hop on! It sniffs the ground for hidden items." if on
            else "You hop off Stoutland. Good dog!")


def riders(game):
    """Who has riding pictures: {character: {tall: your walking picture's height per way, chin, mid}} (draw_riders.py)."""
    if "riders" not in _cache:
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or "assets"
        try:
            with open(os.path.join(base, "graphics", "dungeon", "rides", "riders", "riders.json"), encoding="utf-8") as f:
                _cache["riders"] = json.load(f)
        except (OSError, ValueError):
            _cache["riders"] = {}
    return _cache["riders"]


def rider_name(game):
    """Your character, if you have riding pictures; else Red or Leaf, as your walking picture falls back."""
    who = str(getattr(game, "player_character", "") or "red").lower()
    look = ((getattr(getattr(game, "story_manager", None), "story_flags", None) or {}).get("player_look") or {}).get(who)
    if look and str(look).rsplit(".", 1)[0] in riders(game):   # (an outfit with riding pictures of its own: the ninja suits, 12-15)
        return str(look).rsplit(".", 1)[0]
    if who in riders(game):
        return who
    from src.states.overworld import dungeon as dn
    girls = (dn.sprite_map(game).get("players") or {}).get("girls") or []
    return "leaf" if who in girls or who == "female" else "red"


def compose(game, name, facing, col, rider_cell, who=None):
    """You (who, riding: assets/graphics/dungeon/rides/riders) on ride name, its step col: a Surface whose bottom middle is
    where the ride stands, or None (no sheet). rider_cell: your walking picture that way, as drawn on the map - you ride at
    the same size. The mount goes on in two layers with you between them: SEATS says which of its pixels are over you."""
    sheet = _sheet(game, name)
    who = who or rider_name(game)
    you = _sheet(game, "riders/" + who)
    if sheet is None or rider_cell is None or you is None:
        return None
    row = ROWS.get(tuple(facing), 0)
    key = ("ride", name, row, col % 4, who, rider_cell.get_height())
    if key in _cache:
        return _cache[key]
    flip, way = row == 2, (0, 1, 1, 2)[row]   # (way: down, left, up)
    line = (0, 1, 1, 3)[row]
    base = plain(name)
    fine = 2 if base in FINE else 1
    n, PX = 32 * fine, FINE.get(base, 2 * SCALE)   # (the mount's own pixels across a cell, and one of them on the map)
    small = pygame.transform.scale(sheet, (n * 4, n * 4))
    cell = small.subsurface((col % 4 * n, line * n, n, n))
    dy = cell.get_bounding_rect().y - small.subsurface((0, line * n, n, n)).get_bounding_rect().y   # (it bobs: you with it)
    sx, sy, over = SEATS.get(base, SEATS["tauros"])[way]
    sx, sy = sx * fine, sy * fine
    front = pygame.Surface((n, n), pygame.SRCALPHA)
    for y in range(n):
        for x in range(n):
            if over(x / fine, (y - dy) / fine) and cell.get_at((x, y)).a:
                front.set_at((x, y), cell.get_at((x, y)))
    info = riders(game)[who]
    pw, ph = you.get_width() // 3, you.get_height()
    k = rider_cell.get_bounding_rect().h / max(1, info["tall"][way])
    me = pygame.transform.scale(you.subsurface((way * pw, 0, pw, ph)), (round(pw * k), round(ph * k)))
    lap = (ph - info["chin"]) * k + LAP[0] if way == 0 else ph * k - LAP[way]
    side = round(12 * fine * PX)   # (room around it: the same both sides, so its middle stays its middle)
    head = round(24 * fine * PX)
    out = pygame.Surface((n * PX + 2 * side, n * PX + head), pygame.SRCALPHA)
    big = (n * PX, n * PX)
    out.blit(pygame.transform.scale(cell, big), (side, head))
    out.blit(me, (side + round(sx * PX - info["mid"][way] * k), head + round((sy + dy) * PX - lap)))
    out.blit(pygame.transform.scale(front, big), (side, head))
    if flip:
        out = pygame.transform.flip(out, True, False)
    box = out.get_bounding_rect()
    half = max(out.get_width() // 2 - box.x, box.right - out.get_width() // 2)
    feet = head + cell.get_bounding_rect().bottom * PX
    res = out.subsurface((out.get_width() // 2 - half, box.y, 2 * half, feet - box.y)).copy()
    _cache[key] = res
    return res


def picture(game, name, facing, col=0):
    """You on a ride where there is no map to walk on (a minigame), as big as on the map; None without the sheets."""
    from src.states.overworld import dungeon as dn
    from src.core.sprite_paths import char_sheet
    who = rider_name(game)
    sheet = (dn.sprite_map(game).get("players") or {}).get(who) or who + ".png"   # (an outfit's rider is named by its sheet)
    try:
        img = pygame.image.load(char_sheet(getattr(game.assets, "assets_dir", None) or "assets", sheet)).convert_alpha()
    except (OSError, TypeError, pygame.error):
        return None
    w, h = img.get_width() // 4, img.get_height() // 4
    cell = img.subsurface((0, ROWS.get(tuple(facing), 0) * h, w, h))
    cell = cell.subsurface(cell.get_bounding_rect())
    k = dn.person_scale(sheet, w, h) or 3.6
    return compose(game, name, facing, col, pygame.transform.scale(cell, (round(cell.get_width() * k), round(cell.get_height() * k))), who)


def player_img(state, walk_frame, rider_cell):
    """You drawn riding, if you're on a ride now (state: a map state; walk_frame: the step you're on), else None."""
    name = active(state)
    if not name:
        return None
    if swimming(name):   # (on the water it paddles along whether you move or not)
        import time
        col = int(time.time() * 6) % 4
    else:
        col = walk_frame % 4
    img = compose(state.game, name, getattr(state, "facing", (0, 1)), col, rider_cell)
    if img is not None:
        from src.states.overworld import dungeon as dn
        dn.PERSON_FRAMES.add(img)   # (its height in the 3D world by the same rule as yours)
    return img
