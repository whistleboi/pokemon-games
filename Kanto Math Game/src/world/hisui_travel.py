"""Fly to and from Hisui (Jordan 12-17): "it should be able to be flewn to and from after becoming champion of that region.
so a hisui 1st player must win to get out, and can revisit after becoming a 2nd champion. after becoming a 2nd champion,
all pokemon center-like areas are available to fly to and from".

- open(story): Hisui's title AND at least two titles in all. Before that nothing changes: no Fly into Hisui, none out of
  it, its Fly list empty (a Hisui-first player leaves as before: the title, then on through the portal to the next region).
- SPOTS: Hisui's Center-like places, the ones Legends: Arceus flies you to: Jubilife Village (outside Galaxy Hall),
  every base camp (its own guard, the one who rests your team: the map's HEAL person, named as the game names the camp)
  and the Diamond and Pearl settlements (outside their chief's tent). You land at the camp, as PLA's Braviary does.
- Crossing into or out of Hisui by Fly plays the space-time rift (src/states/systems/rift_scene.py) instead of the
  carrier's flight: the way Hisui is reached in the game (the rift over Jubilife) - fly_map.fly_to / region_map.fly_now.
"""
REGION = "HISUI"

# The camps by their area (the map's HEAL guard says "<name> Camp"; Aspiration Hill's says only "Camp": Fieldlands Camp).
CAMPS = ("ASPIRATION_HILL", "DEERTRACK_HEIGHTS", "GOLDEN_LOWLANDS", "SCARLET_BOG", "GINKGO_LANDING", "TOMBOLO_WALK",
         "SONOROUS_PATH", "WAYWARD_WOOD", "MOONVIEW_ARENA", "WHITEOUT_VALLEY", "ICEPEAK_CAMP")
NAMES = {"ASPIRATION_HILL": "Fieldlands Camp"}
# Not camps: the village and the clans' settlements, by a door (outside Galaxy Hall; the chief's tent).
FIXED = {"HISUI_JUBILIFE": ("Jubilife Village", (47, 24)),
         "DIAMOND_SETTLEMENT": ("Diamond Settlement", (100, 148)),
         "PEARL_SETTLEMENT": ("Pearl Settlement", (16, 110))}
_SPOTS = {}


def titles(game):
    """How many region titles this save holds (as the trainer card counts them)."""
    from src.ui.trainer_card import _titles
    return _titles(game, game.story_manager.story_flags or {})


def open_(game):
    """Fly reaches Hisui (both ways): Hisui's title and a second one."""
    story = game.story_manager
    return story.is_region_champion(REGION) and titles(game) >= 2


def in_hisui(game, key):
    try:
        return str(game.story_manager.area_region(key)).upper() == REGION
    except Exception:
        return False


def _guard(m):
    """The camp guard's tile on a map (the HEAL person: people are the map's N tiles, in order)."""
    i = next((i for i, p in enumerate(m.get("people") or []) if isinstance(p, dict) and p.get("action") == "HEAL"), None)
    if i is None:
        return None, None
    ns = [(x, y) for y, row in enumerate(m.get("art") or []) for x, c in enumerate(row) if c == "N"]
    return (ns[i] if i < len(ns) else None), m["people"][i].get("text")


def _ground(m, at):
    """The open ground nearest a tile (straight below it first): where you land."""
    art = m.get("art") or []
    best = None
    for r in range(1, 6):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                x, y = at[0] + dx, at[1] + dy
                if 0 <= y < len(art) and 0 <= x < len(art[y]) and art[y][x] in '."':
                    d = (abs(dx) + abs(dy), dy < 0, abs(dx))
                    if best is None or d < best[0]:
                        best = (d, (x, y))
        if best:
            return best[1]
    return tuple(at)


def spots(game):
    """{area key: (name, landing tile)}: every Fly spot in Hisui."""
    if "all" not in _SPOTS:
        from src.states.overworld import walk_town
        maps = walk_town.custom(game)
        out = dict(FIXED)
        for key in CAMPS:
            m = maps.get(key) or {}
            at, text = _guard(m)
            if at is None:
                continue
            name = NAMES.get(key) or (text if str(text).endswith("Camp") else f"{text} Camp")
            out[key] = (name, _ground(m, at))
        _SPOTS["all"] = out
    return _SPOTS["all"]


def fly_ok(game, key):
    """fly_map.fly_ok's word for Hisui: None where Hisui isn't involved (the usual rule then), else True / False."""
    here = in_hisui(game, game.story_manager.current_area_key)
    there = in_hisui(game, key)
    if not (here or there):
        return None
    if not open_(game):
        return False
    if there:
        return key in spots(game)
    return None   # (out of Hisui to another region's town: that region's own rule)


def crosses(game, key):
    """Does Fly to key cross into or out of Hisui (the rift, not the carrier)?"""
    return in_hisui(game, key) != in_hisui(game, game.story_manager.current_area_key)


def land(game, key):
    """Fly's landing in Hisui: at the camp (beside its guard), outside Galaxy Hall, by a settlement chief's tent."""
    spot = spots(game).get(key)
    if not spot:
        return
    x, y = spot[1]
    data = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(key) or {}
    if data.get("area_type") == "town":
        game.walk_town_pos = (key, [x, y], (0, 1))
    else:
        game.arrive_floor = (key, 0, [x, y])
