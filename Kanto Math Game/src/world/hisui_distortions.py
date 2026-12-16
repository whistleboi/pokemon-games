"""Hisui's space-time distortions (Legends: Arceus; hisui-2, 12-02 - the close-out's species gaps: Porygon, Magnemite,
Cranidos, Shieldon, Johto's Sneasel and the rest that only come through a distortion; timed as PLA's, canon gaps G2, 12-14).

The data: area data "HISUI_DISTORTIONS" (dev/builders/hisui_areas.py, from kanto_handoff/hisui_rom_tools/plcollect.py: each
area's wormhole_spawners - up to six of their spots on our maps, and the Pokemon of their tables with the file's levels).

When (PLA's, Bulbapedia "Space-time distortion"): from three stars (the Coastlands open), while you walk an area's maps
the clock runs (only on the map: not in battles or menus); the chance one has formed by then is FORMS - 10% by 5 minutes,
30% by 10, 50% by 15, 75% by 25, sure by 40. Leaving the area (to Jubilife, another area) starts the clock again. None
forms in a thunderstorm, snowstorm or harsh sun (ours: our weather's RAIN-with-storm isn't told apart, so only SUN here).
"A space-time distortion seems to be forming!" - then it opens after WAIT seconds, longer the farther you are (PLA's
waiting time grows with the distance), at one of the area's spots, for OPEN_FOR seconds (ours: PLA's runs a few minutes).
Inside: the file's waves - every WAVE_EVERY seconds while you're within RADIUS tiles, 2-3 of its Pokemon (the
wormhole spawners' MinSpawnCount / MaxSpawnCount) come through - and ITEMS lying about to pick up (PLA's table isn't
in our dumps or Bulbapedia: ours, the kinds PLA's are - shards, evolution items, Stardust and Star Pieces). Walking into
the middle meets one too. A meeting may leave a Red, Blue or Green Shard behind (PLA's distortions drop shards). When it
closes, what's still lying about goes with it, and its Pokemon too.

State: story_flags[STATE] = {"area", "walked" (seconds), "dist": {"spot", "warn_at", "opens", "closes", "items"}}.
Conditions "world:hisui_distortions:<arg>": "spot:<area>:<n>" - that spot's distortion is open now.
Events {"world": "hisui_distortions", "spot": [area, n], "at": [x, y]}: walk in.
tick(ds, area): src/world/hisui_field.py, each frame on a Hisui map.
"""
import random
import time

STATE = "hi_distortion_state"
FORMS = ((300, 0.10), (600, 0.30), (900, 0.50), (1500, 0.75), (2400, 1.0))
CHECK_EVERY = 30.0
WAIT = (20.0, 0.5)   # (seconds, plus this per tile away)
OPEN_FOR = 300.0
RADIUS = 7
WAVE_EVERY = 40.0
WAVE = (2, 3)
ITEMS = (3, 5)
ITEM_POOL = ("RED_SHARD", "BLUE_SHARD", "GREEN_SHARD", "STARDUST", "STAR_PIECE", "ELECTIRIZER", "MAGMARIZER",
             "PROTECTOR", "REAPER_CLOTH", "UP_GRADE", "DUBIOUS_DISC", "RAZOR_CLAW", "RAZOR_FANG", "METAL_COAT",
             "DRAGON_SCALE", "LINKING_CORD")
SHARD = 0.2
NO_WEATHER = ("SUN",)


def data(game):
    return game.loader.area_data.get("HISUI_DISTORTIONS") or {}


def _open(story):
    from src.world import hisui_story
    return hisui_story.rank(story) >= 3


def _st(story):
    st = story.story_flags.get(STATE)
    if not isinstance(st, dict) or "walked" not in st:
        st = {"area": "", "walked": 0.0, "dist": None}
        story.story_flags[STATE] = st
    return st


def chance_by(seconds):
    """PLA's: the chance a distortion has formed after this long walking an area."""
    got = 0.0
    for t, p in FORMS:
        if seconds >= t:
            got = p
    return got


def current(game, now=None):
    """The distortion now: {"area", "spot", "opens", "closes"...} - forming (now < opens) or open - else None."""
    st = _st(game.story_manager)
    d = st.get("dist")
    now = time.time() if now is None else now
    if d and now >= d["closes"]:
        st["dist"] = None
        return None
    return d


def is_open(game, area, n=None, now=None):
    d = current(game, now)
    now = time.time() if now is None else now
    return bool(d) and d["area"] == area and (n is None or d["spot"] == int(n)) and d["opens"] <= now


def form(game, area, rng, player=None, now=None):
    """A distortion forms in an area now (at one of its spots; player: (map key, x, y) - the wait grows with distance)."""
    spots = (data(game).get(area) or {}).get("spots") or []
    if not spots:
        return None
    now = time.time() if now is None else now
    n = rng.randrange(len(spots))
    key, x, y = spots[n][:3]
    far = abs(player[1] - x) + abs(player[2] - y) if player and player[0] == key else 60
    d = {"area": area, "spot": n, "map": key, "at": [x, y], "warned": False, "opens": now + WAIT[0] + WAIT[1] * far,
         "closes": now + WAIT[0] + WAIT[1] * far + OPEN_FOR, "next_wave": 0.0, "items": False}
    _st(game.story_manager)["dist"] = d
    return d


def _weather_ok(game, key):
    try:
        from src.world import seasons
        return str(seasons.area_weather(game, key) or "").upper() not in NO_WEATHER
    except Exception:
        return True


def tick(ds, area, now=None, dt=None):
    """One frame on a Hisui map: the area's clock, a distortion forming, its warning, its waves and items, closing."""
    game = ds.game
    story = game.story_manager
    st = _st(story)
    now = time.time() if now is None else now
    last = getattr(ds, "_hi_dist_last", None)
    ds._hi_dist_last = now
    if dt is None:
        dt = 0.0 if last is None else max(0.0, min(1.0, now - last))   # (a pause, a battle: not counted)
    if area != st.get("area"):   # (another area: the clock starts again, and any distortion is left behind)
        st.update(area=area, walked=0.0, checked=0.0)
        if (st.get("dist") or {}).get("area") != area:
            st["dist"] = None
    if not area or not _open(story):
        return
    old = st.get("dist")
    if old and now >= old["closes"]:   # (it closes: the clock starts again)
        st.update(dist=None, walked=0.0, checked=0.0)
        if old.get("map") == ds.area_key:
            closed(ds)
            _say(ds, "The space-time distortion has faded away.")
            if hasattr(ds, "_sync_figures"):
                ds._sync_figures()
    d = current(game, now)
    if d is None:
        before = st["walked"]
        st["walked"] = before + dt
        if int(st["walked"] // CHECK_EVERY) > int(before // CHECK_EVERY) and _weather_ok(game, ds.area_key):
            p0, p1 = chance_by(st.get("checked", 0.0)), chance_by(st["walked"])
            st["checked"] = st["walked"]
            if p1 > p0 and random.random() < (p1 - p0) / max(1e-9, 1.0 - p0):
                px, py = ds.run.player
                form(game, area, random.Random(), (ds.area_key, px, py), now)
        return
    if not d.get("warned"):
        d["warned"] = True
        _say(ds, "A space-time distortion seems to be forming!")
    if now < d["opens"] or d["map"] != ds.area_key:
        return
    if not d.get("shown"):
        d["shown"] = True
        _say(ds, "A space-time distortion has appeared!")
        if hasattr(ds, "_sync_figures"):
            ds._sync_figures()
    _inside(ds, d, now)


def _say(ds, text):
    if hasattr(ds, "flash"):
        ds.flash(text, 180)


def _near(ds, d, r=RADIUS):
    px, py = ds.run.player
    return abs(px - d["at"][0]) + abs(py - d["at"][1]) <= r


def _inside(ds, d, now):
    from src.world.hisui_field import _free
    rng = random.Random()
    f = ds.run.floor
    if not d.get("items"):   # (what lies about inside, once it opens)
        d["items"] = True
        for _ in range(rng.randint(*ITEMS)):
            at = _free(ds, d["at"][0], d["at"][1], rng, RADIUS - 1)
            if at:
                f.items[at] = rng.choice(ITEM_POOL)
                ds.__dict__.setdefault("_hi_dist_items", set()).add(at)
    if _near(ds, d) and now >= d.get("next_wave", 0.0):
        d["next_wave"] = now + WAVE_EVERY
        ds.game.story_manager.story_flags["hi_distortion_met"] = True   # (the Journal's page: J14 12-15)
        from src.dungeon.core import Mover
        for _ in range(rng.randint(*WAVE)):
            at = _free(ds, d["at"][0], d["at"][1], rng, RADIUS - 2)
            p = _mon(ds.game, d["area"], rng)
            if at and p is not None:
                m = Mover("wild", at[0], at[1], p)
                p._hisui_distortion = True
                f.movers.append(m)
        _say(ds, "Pokemon are coming through the distortion!")


def closed(ds):
    """After it closes: what it left lying about, and its Pokemon, go with it."""
    f = ds.run.floor
    for at in list(getattr(ds, "_hi_dist_items", ())):
        f.items.pop(at, None)
    ds._hi_dist_items = set()
    f.movers[:] = [m for m in f.movers if not (m.kind == "wild" and getattr(m.payload, "_hisui_distortion", False))]


def _mon(game, area, rng):
    mons = (data(game).get(area) or {}).get("mons") or {}
    if not mons:
        return None
    sid = rng.choices(list(mons), weights=[max(0.01, v[0]) for v in mons.values()])[0]
    lo, hi = mons[sid][1], mons[sid][2]
    from src.pokemon.data import Pokemon
    p = Pokemon(game.loader.fetch_specific(int(sid)), game.assets, size_mult=3.125)
    p.level = rng.randint(int(lo), int(max(lo, hi)))
    p.current_hp = p.get_max_hp()
    return p


def condition(story, arg):
    if arg.startswith("spot:"):
        _, area, n = arg.split(":")
        return _open(story) and is_open(story.game, area, int(n))
    return False


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    area, n = ev.get("spot") or ["", -1]
    if not condition(story, "spot:%s:%d" % (area, int(n))):
        return show(["The air is still. The distortion has closed."])
    rng = random.Random()
    p = _mon(game, area, rng)
    if rng.random() < SHARD:
        story.add_item(rng.choice(("RED_SHARD", "BLUE_SHARD", "GREEN_SHARD")), 1)
    if p is None:
        return show(["The air shimmers..."])
    if not hasattr(state, "_meet_wild"):
        return show(["Something comes through the distortion - a %s!" % getattr(p, "name", "Pokemon")])
    from src.dungeon.core import Mover
    x, y = ev.get("at") or (0, 0)
    m = Mover("wild", int(x), int(y) + 1, p)
    state.run.floor.movers.append(m)
    if hasattr(state, "_sync_figures"):
        state._sync_figures()
    state._meet_wild(m)
