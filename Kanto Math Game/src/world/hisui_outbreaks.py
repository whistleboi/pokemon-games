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
Today's outbreak picks 11-15 of the area's spots (PLA's SPOTS_MIN..SPOTS_MAX, by the date) and a pack for each: a rare2
pack 1 in 20 (5%), a rare1 pack about 1 in 6 (17%), else a common one, each by the file's rates (the file's common lists
hold the rare packs too, at rates 1-2: kept as the file has them). A spot holds PLA's 8-10 Pokemon (WAVE1): each walk-up
meets one on the map. PLA's marks (canon gaps G2, 12-14; Bulbapedia, Mass outbreak): a starred spot (STAR, ours - PLA's
rate isn't given) has a second wave of 6-7 (WAVE2) - the first wave's Pokemon evolved, or the same as alphas, or both;
a plain spot still gets one now and then (SURPRISE, ours); a Berry spot (10% of the unstarred, PLA's) leaves an Aguav
Berry with every Pokemon met. Shiny odds in a massive outbreak: MMO_SHINY times the usual (PLA: 0.46% against 0.17%).
When the last is met, the spot is cleared. Clearing DONE spots in an area in a day sets "hi_mmo_done_<area>" (Mai's
chain, batch 8).

Ordinary mass outbreaks (canon gaps G2, 12-14 - PLA's, Bulbapedia): one species, one place per area, any day once the
area's open: each day an area without one starts one 20% of the time and one that's on ends 20% of the time (PLA rolls
those when you go back to Jubilife). Its Pokemon stand on the map together, MO_AT_ONCE at a time (PLA's 4), MO_TOTAL
(PLA's 10-15) in all; shiny odds MO_SHINY times the usual (PLA: 0.78%). src/world/hisui_field.py puts them on the map;
hisui_grit's wild_battle hook counts them off (battle_over). markers(story) - [(species, map key)] - for a Town Map.

Conditions "world:hisui_outbreaks:<arg>":
- "spot:<flag>": that spot has an outbreak now (today's, not cleared) - the spot's person shows.
- "on:<area>": the area has an outbreak today.
- "mo:<area>": the area has an ordinary mass outbreak today.
Events {"world": "hisui_outbreaks", ...}:
- "spot": <flag>, "at": [x, y]: walk up to a spot - meet one of its pack.
- "aguav": true: feed Mai's Munchlax an Aguav Berry - it tells today's outbreaks: where, and which Pokemon.
"""
import datetime
import random

SPOTS_MIN, SPOTS_MAX = 11, 15
ALPHA_CHANCE = 0.05
WAVE1 = (8, 10)
WAVE2 = (6, 7)
STAR = 0.25        # (ours)
SURPRISE = 0.10    # (ours)
BERRY = 0.10
MMO_SHINY = 2.7
DONE = 3
MO_STATE = "hi_mo_state"
MO_ON = MO_OFF = 0.20
MO_AT_ONCE = 4
MO_TOTAL = (10, 15)
MO_SHINY = 4.6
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
    for fl in rng.sample(spots, min(rng.randint(SPOTS_MIN, SPOTS_MAX), len(spots))):
        pk = _pick_pack(rng, a.get("groups") or {})
        if pk:
            star = rng.random() < STAR
            out[fl] = {"pack": [pk[1], pk[0]], "left": rng.randint(*WAVE1), "wave": 1, "star": star,
                       "berry": not star and rng.random() < BERRY}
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
    if arg.startswith("mo:"):
        return bool(mo_today(game).get(arg[3:]))
    return False


# ------------------------------------------------------------------------------------------- ordinary mass outbreaks
def _area_open(story, area):
    from src.world import hisui_story
    return hisui_story.rank(story) >= STEP[area]


def _mo_new(game, area, rng):
    """A new ordinary outbreak in an area: one of its maps (where the file's outbreak spots are), one of that map's own
    wild Pokemon, at one of its spots."""
    a = data(game).get(area) or {}
    spots = [s for s in a.get("spots") or [] if game.loader.area_data.get(s[0] + "_PERCENTAGES")]
    if not spots:
        return None
    key, x, y, _fl = rng.choice(spots)
    pool = {int(k): v for k, v in (game.loader.area_data.get(key + "_PERCENTAGES") or {}).items() if str(k).isdigit()}
    if not pool:
        return None
    sid = rng.choices(list(pool), weights=[max(1, v) for v in pool.values()])[0]
    return {"species": sid, "map": key, "at": [x, y], "left": rng.randint(*MO_TOTAL)}


def mo_today(game, day=None):
    """{area: outbreak or None}: today's ordinary mass outbreaks (rolled once a day, kept; PLA's 20% on / 20% off)."""
    day = day or _today()
    story = game.story_manager
    st = _flags(story).get(MO_STATE)
    if not isinstance(st, dict):
        st = {"date": "", "areas": {}}
    if st.get("date") != day.isoformat():
        rng = random.Random("%s:mo" % day.toordinal())
        for area in AREAS:
            cur = st["areas"].get(area)
            if cur and cur.get("left", 0) > 0 and rng.random() >= MO_OFF:
                continue
            st["areas"][area] = _mo_new(game, area, rng) if _area_open(story, area) and rng.random() < MO_ON else None
        st["date"] = day.isoformat()
        _flags(story)[MO_STATE] = st
    return {a: o for a, o in st["areas"].items() if o and o.get("left", 0) > 0 and _area_open(story, a)}


def markers(story):
    """[(species, map key)]: where today's ordinary mass outbreaks are (PLA's map shows each one's Pokemon)."""
    return [(o["species"], o["map"]) for o in mo_today(story.game).values()]


def shiny_odds(game, times=1.0):
    cfg = game.loader.area_data.get("GAME_CONFIG", {}).get("SHINY_ODDS", {})
    odds = float(cfg.get("BASE", 0.01))
    if game.story_manager.inventory.get("SHINY_CHARM", 0) > 0:
        odds *= 3
    return min(1.0, odds * times)


def make_mon(game, sid, level, rng, shiny_times=1.0, alpha=False):
    from src.world import hisui_field_acts   # (research Complete: twice the shiny rolls, Perfect three times - G11b)
    shiny_times = shiny_times * hisui_field_acts.shiny_rolls(game, sid)
    from src.pokemon.data import Pokemon
    raw = game.loader.fetch_specific(int(sid), is_shiny=rng.random() < shiny_odds(game, shiny_times))
    p = Pokemon(raw, game.assets, size_mult=3.125)
    p.level = int(level)
    p.current_hp = p.get_max_hp()
    if alpha:
        p.make_alpha()
    return p


def mo_spawn(game, area, level, rng):
    """One of an ordinary outbreak's Pokemon (its level the place's own wild level), tagged to count it off."""
    o = mo_today(game).get(area)
    if not o:
        return None
    p = make_mon(game, o["species"], level, rng, MO_SHINY, alpha=rng.random() < ALPHA_CHANCE)
    p._hisui_mo = area
    return p


def battle_over(battle):
    """A wild battle ended (hisui_grit's hook): an ordinary outbreak's Pokemon beaten or caught counts off."""
    if getattr(battle, "_mo_done", False):
        return
    battle._mo_done = True
    foes = [p for p in (getattr(battle, "opponent_team", None) or [getattr(battle, "opponent_pokemon", None)]) if p is not None]
    caught = getattr(battle, "catch_phase", None) == "CAUGHT"
    st = _flags(battle.game.story_manager).get(MO_STATE) or {}
    for p in foes:
        area = getattr(p, "_hisui_mo", None)
        o = (st.get("areas") or {}).get(area) if area else None
        if o and (caught or p.current_hp <= 0):
            o["left"] = max(0, o["left"] - 1)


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


def _evolved(game, sid):
    """The species a Pokemon evolves into (its first, by the game's pairs), or None."""
    try:
        import json, os
        cache = game.__dict__.setdefault("_hi_evo", {})
        if not cache:
            pairs = json.load(open(os.path.join(game.assets.assets_dir, "data", "pokemon_levels.json"),
                                   encoding="utf-8")).get("pairs", {})
            for k in pairs:
                a, _, b = k.partition(">")
                cache.setdefault(int(a), int(b))
        return cache.get(int(sid))
    except Exception:
        return None


def _make(game, wave, rng, second=None):
    """A pack's Pokemon (now and then an alpha - Jordan 12-02, the odds ours). second: a second wave's kind - "evolve"
    (the next form), "alpha" (always an alpha) or "both" (PLA's)."""
    lo, hi = wave["levels"]
    sid = int(wave["species"])
    if second in ("evolve", "both"):
        sid = _evolved(game, sid) or sid
    alpha = second in ("alpha", "both") or rng.random() < ALPHA_CHANCE
    return make_mon(game, sid, rng.randint(int(lo), int(hi)), rng, MMO_SHINY, alpha=alpha)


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
        for area, o in mo_today(game).items():
            told.append("%s: a mass outbreak of %s (%s)" % (o["map"].replace("_", " ").title(), _name(game, o["species"]),
                                                            AREAS[area]))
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
    wave = waves[0] if not s.get("met") else rng.choices(waves, weights=[max(1, w["rate"]) for w in waves])[0]
    s["met"] = True
    s["left"] -= 1
    second = s.get("second")
    if s.get("berry"):   # (a Berry spot: an Aguav Berry with each one, PLA's)
        story.add_item("AGUAV_BERRY", 1)
    if s["left"] <= 0 and s.get("wave", 1) == 1 and (s.get("star") or rng.random() < SURPRISE):
        s.update(wave=2, left=rng.randint(*WAVE2), second=rng.choice(("evolve", "alpha", "both")))
        out.append("More Pokemon are gathering here - a second wave!")
    elif s["left"] <= 0:
        done = _flags(story).setdefault("hi_mmo_cleared", {})
        day = _flags(story)[STATE]["date"]
        cleared = [f for f, d in done.items() if d == day and _area_of(f) == area] + [fl]
        done[fl] = day
        if len(cleared) >= DONE:
            _flags(story)["hi_mmo_done_" + area] = True
    mon = _make(game, wave, rng, second)
    if not hasattr(state, "_meet_wild"):
        show(out + ["A pack of %s!" % _name(game, mon.id)])
        return
    if out:
        state.flash(out[-1], 150) if hasattr(state, "flash") else None
    _meet(state, mon, ev.get("at"))
