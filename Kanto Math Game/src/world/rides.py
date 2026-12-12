"""Riding your Pokemon on the map (12-02, the hub for Jordan: "Make riding sprite bases for regions with riding pokemon";
Jordan's picks, questions/SYSTEMS.md round 4: you seated on a big mount - "the side and back view of the player needs to be
visible from those POVs" - shown by what you're doing).

A ride is the Pokemon's own walking sheet (assets/graphics/dungeon/rides/<name>.png, 4 x 4: rows down, left, right, up; columns
its steps - dev/builders/import_ride_sheets.py: Everlasting X / Devastating Y's Ride Pager sheets and the Legends
Apotheosis pack's followers) drawn SCALE times its pixels (whole pixels, no stretching), with you on its back: your own
character's walking frame for that way, cut at the hips, so your side and back show from the side and from behind; facing
you, you sit behind its head, which covers your lap. Where the seat is: SEATS, per ride and per way.

Which ride, by what you're doing (active()):
- Hisui: on the water Basculegion (hi_ride_basculegion); in the wild areas the land ride the Celestica Flute picked
  (src/world/hisui_rides.current: Wyrdeer till you pick, Ursaluna, Sneasler, or on foot); towns on foot.
- Alola: on the water Lapras (the Lapras Paddle), or Sharpedo while you run (al_ride_sharpedo); on the routes Tauros
  while you run (al_ride_tauros); Mudsdale on Route 12's rough ground (al_ride_mudsdale, the map's "ride_ground").
- Paldea: Koraidon / Miraidon (src/world/paldea_rides.py; its walking sheet at half size): out in the wild while you run,
  in the air, and on the water.
- Kalos: Rhyhorn, Mamoswine or Skiddo while you're on it (xy_ride_rhyhorn / _mamoswine / _skiddo, batch 15's rides).
"""
import os

import pygame

SCALE = 3   # (the ride sheets' pixels, x3: a mount about two of you tall - Jordan's pick, 12-02)
CUT = 0.74   # (how much of you shows: head to hips)
FRONT_SHOW = 0.5   # (facing you: this much of you, head and shoulders, over the top of its head)
FRONT_OWN = {"wyrdeer": 0.8, "sharpedo": 0.65}   # (where its head, antlers or fin stand taller than the rest)
# (seat: fraction of the mount's outline across (fx) and down (fy) where your hips sit, per way: down, left, right, up)
SEATS = {   # (fx across its outline where you sit; sink: how far into its back you sit, as a share of its height. Down:
    #  facing you, your head and shoulders over its head - FRONT_SHOW of you)
    "tauros": ((0.5, 0), (0.62, 0.06), (0.38, 0.06), (0.5, 0.08)),
    "lapras": ((0.5, 0), (0.66, 0.06), (0.34, 0.06), (0.5, 0.10)),
    "sharpedo": ((0.5, 0), (0.55, 0.06), (0.45, 0.06), (0.5, 0.08)),
    "machamp": ((0.5, 0), (0.5, 0.04), (0.5, 0.04), (0.5, 0.06)),
    "mudsdale": ((0.5, 0), (0.62, 0.06), (0.38, 0.06), (0.5, 0.08)),
    "stoutland": ((0.5, 0), (0.62, 0.06), (0.38, 0.06), (0.5, 0.08)),
    "charizard": ((0.5, 0), (0.56, 0.06), (0.44, 0.06), (0.5, 0.08)),
    "rhyhorn": ((0.5, 0), (0.60, 0.06), (0.40, 0.06), (0.5, 0.08)),
    "mamoswine": ((0.5, 0), (0.60, 0.06), (0.40, 0.06), (0.5, 0.08)),
    "gogoat": ((0.5, 0), (0.60, 0.06), (0.40, 0.06), (0.5, 0.08)),
    "skiddo": ((0.5, 0), (0.60, 0.06), (0.40, 0.06), (0.5, 0.08)),
    "wyrdeer": ((0.5, 0), (0.76, 0.06), (0.24, 0.06), (0.5, 0.08)),
    "basculegion": ((0.5, 0), (0.56, 0.06), (0.44, 0.06), (0.5, 0.08)),
    "sneasler": ((0.5, 0), (0.55, 0.06), (0.45, 0.06), (0.5, 0.08)),
    "braviary": ((0.5, 0), (0.56, 0.06), (0.44, 0.06), (0.5, 0.08)),
    "ursaluna": ((0.5, 0), (0.60, 0.06), (0.40, 0.06), (0.5, 0.08)),
    "koraidon": ((0.5, 0), (0.56, 0.06), (0.44, 0.06), (0.5, 0.08)),
    "miraidon": ((0.5, 0), (0.56, 0.06), (0.44, 0.06), (0.5, 0.08)),
}
SEATS["koraidon_water"], SEATS["miraidon_water"] = SEATS["koraidon"], SEATS["miraidon"]   # (the same Pokemon, swimming: 12-12)
WATER = {"lapras", "sharpedo", "basculegion", "koraidon_water", "miraidon_water"}
ROWS = {(0, 1): 0, (-1, 0): 1, (1, 0): 2, (0, -1): 3}
_cache = {}


def _sheet(game, name):
    key = ("sheet", name)
    if key not in _cache:
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or "assets"
        path = os.path.join(base, "graphics", "dungeon", "rides", name.replace("_water", "") + ".png")
        try:
            img = pygame.image.load(path)
            _cache[key] = img.convert_alpha() if pygame.display.get_surface() is not None else img
        except (OSError, pygame.error):
            _cache[key] = None
    return _cache[key]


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
    wild = _area(state).get("area_type") in ("wild_route", "dungeon") and str(_area(state).get("battle_type") or "") not in ("cave", "indoor")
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
        return name if paldea_rides.air(state) or (outdoors and _running()) else None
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
        return "tauros" if wild and _running() and _flag(story, "al_ride_tauros") else None
    return None


def _back(img, sx, mb):
    """The top edge of img's outline around column sx: across a span of columns, the lower part of their tops, so a thin
    tail, horn or antler standing up there doesn't lift the seat."""
    span = max(3, mb.w // 8)
    tops = []
    for x in range(max(mb.x, sx - span), min(mb.right, sx + span + 1), max(1, SCALE)):
        for y in range(mb.y, mb.bottom):
            if img.get_at((x, y)).a > 0:
                tops.append(y)
                break
    if not tops:
        return mb.y
    tops.sort()
    return tops[int(len(tops) * 0.7)]


def compose(game, name, facing, col, rider_cell):
    """You (rider_cell: your walking frame that way, as drawn on the map) on ride name, its step col: a Surface whose
    bottom middle is where the ride stands, or None (no sheet)."""
    sheet = _sheet(game, name)
    if sheet is None or rider_cell is None:
        return None
    row = ROWS.get(tuple(facing), 0)
    key = ("ride", name, row, col, id(rider_cell))
    got = _cache.get(key)
    if got is not None and got[0] is rider_cell:
        return got[1]
    cw, ch = sheet.get_width() // 4, sheet.get_height() // 4
    cell = sheet.subsurface((col % 4 * cw, row * ch, cw, ch))
    mount = pygame.transform.scale(cell, (cw * SCALE, ch * SCALE))
    mb = mount.get_bounding_rect()
    rb = rider_cell.get_bounding_rect()
    me = rider_cell.subsurface((rb.x, rb.y, rb.w, max(1, int(rb.h * CUT))))
    fx, fy = SEATS.get(name, SEATS["tauros"])[row]
    sx = mb.x + int(mb.w * fx)
    top = _back(mount, sx, mb)   # (the top of its back there - a tail or a horn standing up doesn't count)
    if row == 0:   # (facing you, behind its head: your head and shoulders over it)
        sy = top + int(me.get_height() * (1 - FRONT_OWN.get(name, FRONT_SHOW)))
    else:          # (your hips a little into its back)
        sy = top + int(mb.h * fy)
    rx, ry = sx - me.get_width() // 2, sy - me.get_height()
    left, top = min(0, rx), min(0, ry)
    out = pygame.Surface((max(mount.get_width(), rx + me.get_width()) - left, max(mount.get_height(), ry + me.get_height()) - top), pygame.SRCALPHA)
    if row == 0:   # (facing you: you behind its head)
        out.blit(me, (rx - left, ry - top))
        out.blit(mount, (-left, -top))
    else:          # (from the side and from behind: you on its back, in full view)
        out.blit(mount, (-left, -top))
        out.blit(me, (rx - left, ry - top))
    # (its feet at the bottom of the picture: trim the empty rows under them)
    trim = out.subsurface((0, 0, out.get_width(), (mb.bottom - top)))
    res = trim.copy()
    _cache[key] = (rider_cell, res)
    return res


def player_img(state, walk_frame, rider_cell):
    """You drawn riding, if you're on a ride now (state: a map state; walk_frame: the step you're on), else None."""
    name = active(state)
    if not name:
        return None
    if name in WATER:   # (on the water it paddles along whether you move or not)
        import time
        col = int(time.time() * 6) % 4
    else:
        col = walk_frame % 4
    img = compose(state.game, name, getattr(state, "facing", (0, 1)), col, rider_cell)
    if img is not None:
        from src.states.overworld import dungeon as dn
        dn.PERSON_FRAMES.add(img)   # (its height in the 3D world by the same rule as yours)
    return img
