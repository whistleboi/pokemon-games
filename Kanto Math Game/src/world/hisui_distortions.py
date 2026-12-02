"""Hisui's space-time distortions (Legends: Arceus; hisui-2, 12-02 - the close-out's species gaps: Porygon, Magnemite,
Cranidos, Shieldon, Johto's Sneasel and the rest that only come through a distortion).

The data: area data "HISUI_DISTORTIONS" (dev/builders/hisui_areas.py, from kanto_handoff/hisui_rom_tools/plcollect.py: each
area's wormhole_spawners - up to six of their spots on our maps, and the Pokemon of their tables with the file's levels).
When: from three stars (the Coastlands open), each area has a distortion on about one day in three (by the date), at one
of its spots. Walking into it meets one of its Pokemon on the map; a distortion lasts for LASTS meetings, then closes. A
meeting may leave a Red, Blue or Green Shard behind (PLA's distortions drop shards). (PLA's distortions come and go by the
minute with a warning and items scattered about: here a day's distortion and its meetings.)

Conditions "world:hisui_distortions:<arg>": "spot:<area>:<n>" - that spot has today's open distortion.
Events {"world": "hisui_distortions", "spot": [area, n], "at": [x, y]}: walk in.
"""
import datetime
import random

STATE = "hi_distortion_state"
LASTS = 4
CHANCE = 0.34
SHARD = 0.2


def data(game):
    return game.loader.area_data.get("HISUI_DISTORTIONS") or {}


def _open(story):
    from src.world import hisui_story
    return hisui_story.rank(story) >= 3


def today(game, area, day=None):
    """{"spot": n, "left": count} for today's distortion in an area, or None (made once a day, kept)."""
    day = day or datetime.date.today()
    f = game.story_manager.story_flags
    st = f.get(STATE)
    if not isinstance(st, dict) or st.get("date") != day.isoformat():
        st = {"date": day.isoformat(), "areas": {}}
        f[STATE] = st
    if area not in st["areas"]:
        a = data(game).get(area) or {}
        rng = random.Random("%s:distortion:%s" % (day.toordinal(), area))
        st["areas"][area] = ({"spot": rng.randrange(len(a["spots"])), "left": LASTS}
                             if a.get("spots") and rng.random() < CHANCE else None)
    return st["areas"][area]


def condition(story, arg):
    if arg.startswith("spot:"):
        _, area, n = arg.split(":")
        if not _open(story):
            return False
        t = today(story.game, area)
        return bool(t) and t["spot"] == int(n) and t["left"] > 0
    return False


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    area, n = ev.get("spot") or ["", -1]
    if not condition(story, "spot:%s:%d" % (area, int(n))):
        return show(["The air is still. The distortion has closed."])
    t = today(game, area)
    t["left"] -= 1
    mons = (data(game).get(area) or {}).get("mons") or {}
    rng = random.Random()
    sid = rng.choices(list(mons), weights=[max(0.01, v[0]) for v in mons.values()])[0]
    lo, hi = mons[sid][1], mons[sid][2]
    if rng.random() < SHARD:
        story.add_item(rng.choice(("RED_SHARD", "BLUE_SHARD", "GREEN_SHARD")), 1)
    from src.pokemon.data import Pokemon
    p = Pokemon(game.loader.fetch_specific(int(sid)), game.assets, size_mult=3.125)
    p.level = rng.randint(int(lo), int(max(lo, hi)))
    p.current_hp = p.get_max_hp()
    if not hasattr(state, "_meet_wild"):
        return show(["Something comes through the distortion - a %s!" % getattr(p, "name", "Pokemon")])
    from src.dungeon.core import Mover
    x, y = ev.get("at") or (0, 0)
    m = Mover("wild", int(x), int(y) + 1, p)
    state.run.floor.movers.append(m)
    if hasattr(state, "_sync_figures"):
        state._sync_figures()
    state._meet_wild(m)
