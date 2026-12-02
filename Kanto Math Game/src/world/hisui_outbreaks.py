"""Hisui's massive mass outbreaks (Legends: Arceus's Daybreak; Hisui batch 8, hisui-2, 12-02 - the Hisui session's OK).

The data: area data "HISUI_OUTBREAKS" (dev/builders/hisui_areas.py, from kanto_handoff/hisui_rom_tools/ploutbreaks.py:
the file's new_huge_outbreak tables and its outbreak spots, FSYS_NEW_OUTBREAK_AREA0n_nnn, placed on our maps).
Each area ("ha_area01".."ha_area05") has its spots and its packs (common / rare1 / rare2 groups with rates; a pack's
waves: the Pokemon, its pre-evolution now and then, levels).

When: an area has an outbreak today
- while Mai's investigation there is on (her brief given, the area not yet done) - the story makes it storm
  (hisui_areas "story_weather"), as PLA's request does;
- after that, on a day its camp's weather is rain or snow (src/world/seasons.py, Hisui's climate) - PLA's own rule:
  rainstorms, blizzards in the Icelands.
Today's outbreak picks SPOTS of the area's spots (by the date) and a pack for each: a rare2 pack 1 in 20 (5%), a
rare1 pack about 1 in 6 (17%), else a common one, each by the file's rates (the file's common lists hold the rare packs
too, at rates 1-2: kept as the file has them). A spot holds PACK Pokemon (PLA's 8-10 are many math battles: ours are fewer): each
walk-up meets one on the map; when the last is met, the spot is cleared. Clearing DONE spots in an area in a day sets
"hi_mmo_done_<area>" (Mai's chain, batch 8). A cleared spot may leave an Aguav Berry (the file's 10%).

Conditions "world:hisui_outbreaks:<arg>":
- "spot:<flag>": that spot has an outbreak now (today's, not cleared) - the spot's person shows.
- "on:<area>": the area has an outbreak today.
Events {"world": "hisui_outbreaks", ...}:
- "spot": <flag>, "at": [x, y]: walk up to a spot - meet one of its pack.
- "aguav": true: feed Mai's Munchlax an Aguav Berry - it tells today's outbreaks: where, and which Pokemon.
"""
import datetime
import random

SPOTS = 4
ALPHA_CHANCE = 0.05
PACK = 3
DONE = 3
STATE = "hi_mmo_state"
AREAS = {"ha_area01": "the Obsidian Fieldlands", "ha_area02": "the Crimson Mirelands", "ha_area03": "the Cobalt Coastlands",
         "ha_area04": "the Coronet Highlands", "ha_area05": "the Alabaster Icelands"}
STEP = {"ha_area01": 1, "ha_area02": 2, "ha_area03": 3, "ha_area04": 4, "ha_area05": 5}   # (Mai's hi_db_mmo<n>)


def data(game):
    return (game.loader.area_data.get("HISUI_OUTBREAKS") or {}).get("areas") or {}


def _today():
    return datetime.date.today()


def _flags(story):
    return story.story_flags


def investigating(story, area):
    f = _flags(story)
    n = STEP[area]
    return bool(f.get("hi_db_mmo%d_brief" % n)) and not f.get("hi_mmo_done_" + area)


def stormy(game, area):
    from src.world import seasons
    camp = (data(game).get(area) or {}).get("camp")
    return bool(camp) and seasons.area_weather(game, camp) in ("RAIN", "SNOW")


def on(game, area):
    f = _flags(game.story_manager)
    if area not in STEP:
        return False
    if investigating(game.story_manager, area):
        return True
    return bool(f.get("hi_db_mmo%d" % STEP[area])) and stormy(game, area)


def _pick_pack(rng, groups):
    roll = rng.random()
    kind = "rare2" if roll < 0.05 and groups.get("rare2") else "rare1" if roll < 0.22 and groups.get("rare1") else "common"
    pool = groups.get(kind) or groups.get("common") or []
    if not pool:
        return None
    return rng.choices(range(len(pool)), weights=[max(1, g["rate"]) for g in pool])[0], kind


def today(game, area, day=None):
    """{spot flag: {"pack": [kind, index], "left": n}} for today's outbreak in an area (made once a day, kept)."""
    day = day or _today()
    story = game.story_manager
    st = _flags(story).get(STATE)
    if not isinstance(st, dict) or st.get("date") != day.isoformat():
        st = {"date": day.isoformat(), "areas": {}}
        _flags(story)[STATE] = st
    if area in st["areas"]:
        return st["areas"][area]
    a = data(game).get(area) or {}
    rng = random.Random("%s:%s" % (day.toordinal(), area))
    spots = [s[3] for s in a.get("spots") or []]
    out = {}
    for fl in rng.sample(spots, min(SPOTS, len(spots))):
        pk = _pick_pack(rng, a.get("groups") or {})
        if pk:
            out[fl] = {"pack": [pk[1], pk[0]], "left": PACK}
    st["areas"][area] = out
    return out


def _area_of(flag):
    return "ha_area0" + flag.split("_AREA0", 1)[1][0]


def spot_on(game, flag):
    area = _area_of(flag)
    if not on(game, area):
        return False
    s = today(game, area).get(flag)
    return bool(s) and s["left"] > 0


def pack(game, flag):
    area = _area_of(flag)
    s = today(game, area).get(flag)
    if not s:
        return None
    kind, i = s["pack"]
    return ((data(game).get(area) or {}).get("groups") or {}).get(kind, [])[i]


def condition(story, arg):
    game = story.game
    if arg.startswith("spot:"):
        return spot_on(game, arg[5:])
    if arg.startswith("on:"):
        return on(game, arg[3:])
    return False


def _name(game, sid):
    try:
        return game.loader.fetch_specific(int(sid))["name"].title()
    except Exception:
        return "Pokemon #%d" % int(sid)


def _meet(state, p, at):
    from src.dungeon.core import Mover
    x, y = at or (0, 0)
    m = Mover("wild", int(x), int(y) + 1, p)
    state.run.floor.movers.append(m)
    if hasattr(state, "_sync_figures"):
        state._sync_figures()
    state._meet_wild(m)


def _make(game, wave, rng):
    from src.pokemon.data import Pokemon
    raw = game.loader.fetch_specific(int(wave["species"]))
    p = Pokemon(raw, game.assets, size_mult=3.125)
    lo, hi = wave["levels"]
    p.level = rng.randint(int(lo), int(hi))
    p.current_hp = p.get_max_hp()
    if rng.random() < ALPHA_CHANCE:   # (now and then an alpha among the pack - Jordan 12-02; the odds ours)
        p.make_alpha()
    return p


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    out = list(lines or [])
    if ev.get("aguav"):
        if story.inventory.get("AGUAV_BERRY", 0) <= 0:
            show(out + ["Munchlax sniffs your pockets... no Aguav Berries."])
            return
        story.inventory["AGUAV_BERRY"] -= 1
        told = []
        for area, nm in AREAS.items():
            if not on(game, area):
                continue
            places = {s[3]: s[0] for s in (data(game).get(area) or {}).get("spots") or []}
            for fl, s in today(game, area).items():
                if s["left"] > 0:
                    g = pack(game, fl)
                    told.append("%s: %s (%s)" % (places.get(fl, "?").replace("_", " ").title(),
                                                 _name(game, g["waves"][0]["species"]), nm))
        show(out + ["Munchlax gobbles the Aguav Berry... Munch!"] + (told or ["No outbreaks anywhere today."]))
        return
    fl = ev.get("spot")
    if not fl or not spot_on(game, fl):
        show(out + ["The Pokemon that gathered here have scattered."])
        return
    area = _area_of(fl)
    s = today(game, area)[fl]
    g = pack(game, fl)
    rng = random.Random()
    waves = g["waves"]
    wave = waves[0] if s["left"] == PACK else rng.choices(waves, weights=[max(1, w["rate"]) for w in waves])[0]
    s["left"] -= 1
    if s["left"] <= 0:
        done = _flags(story).setdefault("hi_mmo_cleared", {})
        day = _flags(story)[STATE]["date"]
        cleared = [f for f, d in done.items() if d == day and _area_of(f) == area] + [fl]
        done[fl] = day
        if len(cleared) >= DONE:
            _flags(story)["hi_mmo_done_" + area] = True
        if rng.random() < 0.10:   # (quietly: the meeting comes next)
            story.add_item("AGUAV_BERRY", 1)
    if not hasattr(state, "_meet_wild"):
        show(out + ["A pack of %s!" % _name(game, wave["species"])])
        return
    _meet(state, _make(game, wave, rng), ev.get("at"))
