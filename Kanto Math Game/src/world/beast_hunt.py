"""Alola's Ultra Beasts at Looker's spots (Sun and Moon's UB missions; Alola batch 14c, 12-01).

An area's "beast_hunt": [{"id", "level", "when": [conditions]}] - while the mission is on ("when": its flag, the side
picked, ...) and you don't own one yet, the area's wild Pokemon on a walked map are now and then that Ultra Beast
instead (CHANCE), at its level. Caught (or once you own one some other way), it stops turning up; beaten or run from, it
comes back - as in the games. The mission's next step asks for it with the condition "world:beast_hunt:own_<id>".
"""
import random

CHANCE = 0.25


def owns(story, pid):
    """You have one of pid (team, PC, or the Pokedex's caught record)."""
    pid = int(pid)
    for p in list(getattr(story, "player_team", []) or []) + list(getattr(story, "pc_pokemon", []) or []):
        if p is not None and int(getattr(p, "id", 0) or 0) == pid:
            return True
    game = getattr(story, "game", None)
    dex = ((getattr(getattr(game, "data", None), "data", None) or {}).get("pokedex") or {}) if game else {}
    got = dex.get(str(pid))
    return isinstance(got, dict) and bool(got.get("caught"))


def condition(story, arg):
    """"world:beast_hunt:own_<id>": you own that Ultra Beast."""
    if str(arg).startswith("own_"):
        try:
            return owns(story, int(str(arg)[4:]))
        except ValueError:
            return False
    return False


def hunting(game, area_key):
    """The area's Ultra Beasts out now: [entry]."""
    from src.world import guide
    story = game.story_manager
    area = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(area_key) or {}
    return [e for e in area.get("beast_hunt") or [] if guide._ok(story, e.get("when")) and not owns(story, e["id"])]


def _make(game, pid, level, shiny=False):
    from src.pokemon.data import Pokemon
    raw = game.loader._fetch_raw(id_pool=[int(pid)], area_data={})
    if not raw or raw.get("id", 0) == 0:
        return None
    p = Pokemon(raw, game.assets, size_mult=3.125)
    p.level = int(level)
    if hasattr(p, "recalc_stats"):
        p.recalc_stats()
    p.current_hp = p.get_max_hp()
    if shiny:
        p.is_shiny = True
    return p


def visitor(game, area_key):
    """The Ultra Warp Ride's landing (or the Island Scan's Pokemon: story flag "al_scan_visitor", while its hour lasts) (src/minigames/ultra_warp_ride.py, story flag "al_warp_visitor"): the one Pokemon
    waiting in the world you dived into - once a visit (then it's gone, caught, beaten or run from)."""
    import time
    story = game.story_manager
    for key in ("al_warp_visitor", "al_scan_visitor"):   # (the Island Scan's Pokemon too: within its hour - alola_scan.py)
        v = story.story_flags.get(key)
        if isinstance(v, dict) and v.get("area") == area_key and float(v.get("until", time.time() + 1)) > time.time():
            break
    else:
        return None
    story.story_flags.pop(key, None)
    p = _make(game, v["id"], v.get("level", 60), v.get("shiny"))
    if p is not None and v.get("legend"):
        p.warp_legend = True
    return p


def roll(game, area_key, rng=None):
    """The Warp Ride's visitor (first), else now and then the area's Ultra Beast instead of its usual wild Pokemon (a
    Pokemon), else None."""
    got = visitor(game, area_key)
    if got is not None:
        return got
    out = hunting(game, area_key)
    if not out or (rng or random).random() >= CHANCE:
        return None
    e = (rng or random).choice(out)
    p = _make(game, e["id"], e.get("level", 60))
    if p is not None:
        p.ultra_beast = True
    return p
