"""Hisui's field actions (Legends: Arceus's; Hisui canon gaps G11b, 12-15): what the research tasks of that kind count.

- THROW (the map's action button, src/states/overworld/dungeon.py _act_here, when a wild Pokemon is within RANGE tiles
  and you carry something to throw; the game's own pick list): food (Berries and the Craftworks' cakes) - it stops to eat
  and pays you no mind for a while ("Times you've given it food"); a Ball of Mud, Snowball or Sticky Glob - stunned, it
  can't move or notice you ("stunned it by using items"); a Scatter Bang - it runs off ("scared it off"); a Pokeshi Doll -
  it comes to look and stays ("lured"). One thrown, one used up.
- HIDE (12-15: the same button and list, from HIDE_RANGE tiles): a Smoke Bomb - every wild one loses sight of you and can't
  see you for SMOKE_S; a Stealth Spray - they notice you only from SPRAY_SIGHT tiles for SPRAY_S (the times: ours).
- Sleeping: at night a calm or skittish one (never an alpha) is sometimes asleep where it spawns (SLEEP_CHANCE: ours):
  it stays put, never notices you, and a catch counts "caught while sleeping" (hisui_research's snapshot).
- Leaping out: picking up a tree's Wood or Apricorn, or an ore deposit's Iron Chunk / Tumblestone (the game's own material
  spots, hisui_craft.field), sometimes (LEAP_CHANCE: ours) sends out a Pokemon of the kinds the game has leap from them -
  the area's own if it has one, at its levels; it lands beside you, having seen you ("seen leap out of trees / ore").
  (Leaf piles, snow and tussocks: no species has those tasks.)
- The research shiny odds (PLA's): a species at research level 10 rolls twice, a Perfect one three times
  (shiny_rolls, used by hisui_outbreaks.make_mon).

A held one ("pinned": eating, stunned, lured, asleep) is put back where it was each frame and its noticing cleared
(tick, from hisui_field.tick after the Grit watch); hisui_temper leaves it be.
"""
import random
import time

REGION = "HISUI"
RANGE = 5
FOOD_S, STUN_S, LURE_S = 10.0, 6.0, 8.0
HIDE_RANGE = 10
SMOKE_S, SPRAY_S, SPRAY_SIGHT = 8.0, 60.0, 2
HIDES = ("SMOKE_BOMB", "STEALTH_SPRAY")
SLEEP_CHANCE = 1 / 3
LEAP_CHANCE = 0.25
CAKES = ("BEAN_CAKE", "GRAIN_CAKE", "HONEY_CAKE", "MUSHROOM_CAKE", "SALT_CAKE")
STUNS = ("BALL_OF_MUD", "SNOWBALL", "STICKY_GLOB")
TREE_ITEMS = ("WOOD", "APRICORN", "BLACK_APRICORN", "WHITE_APRICORN")
ORE_ITEMS = ("IRON_CHUNK", "TUMBLESTONE", "BLACK_TUMBLESTONE", "SKY_TUMBLESTONE")
NIGHT = ("night", "late_night")


def _here(ds):
    try:
        return ds.game.story_manager.get_current_region() == REGION and hasattr(ds, "run")
    except Exception:
        return False


def _foods(story):
    from src.pokemon import poffin
    inv = story.inventory or {}
    return [k for k in list(CAKES) + sorted(poffin.BERRIES) if inv.get(k, 0) > 0]


def throwables(story):
    """[(label, item, kind)] you carry: food, stun items, Scatter Bangs, Pokeshi Dolls."""
    inv = story.inventory or {}
    out = [(k, "food") for k in _foods(story)]
    out += [(k, "stun") for k in STUNS if inv.get(k, 0) > 0]
    out += [(k, kind) for k, kind in (("SCATTER_BANG", "scare"), ("POKESHI_DOLL", "lure")) if inv.get(k, 0) > 0]
    return [("%s x%d" % (k.replace("_", " ").title(), inv.get(k, 0)), k, kind) for k, kind in out]


def hides(story):
    inv = story.inventory or {}
    return [("%s x%d" % (k.replace("_", " ").title(), inv[k]), k, "hide") for k in HIDES if inv.get(k, 0) > 0]


def target(ds, within=RANGE):
    """The nearest wild Pokemon within that many tiles (None: none)."""
    px, py = ds.run.player
    best = None
    for m in ds.run.floor.movers:
        if m.kind != "wild" or getattr(m, "payload", None) is None:
            continue
        d = abs(m.x - px) + abs(m.y - py)
        if d <= within and (best is None or d < best[0]):
            best = (d, m)
    return best[1] if best else None


def act(ds):
    """The map's action button: ("THROW", what it does) near a wild Pokemon with something to throw."""
    if not _here(ds) or getattr(ds, "mode", "MAP") != "MAP" or getattr(ds, "encounter", None) is not None:
        return None
    story = ds.game.story_manager
    m = target(ds)
    if m is not None and throwables(story):
        return "THROW", lambda: menu(ds, m)
    if hides(story) and target(ds, HIDE_RANGE) is not None:
        return "HIDE", lambda: menu(ds, None)
    return None


def menu(ds, m):
    from src.states.systems.pick_list import PickListState
    game = ds.game
    story = game.story_manager
    rows = [(label, (item, kind)) for label, item, kind in (throwables(story) if m is not None else []) + hides(story)]
    title = "HIDE" if m is None else "THROW AT %s" % str(getattr(m.payload, "display_name", "it")).upper()

    def done(v):
        if v and v[1] == "hide":
            hide(ds, v[0])
        elif v:
            throw(ds, m, v[0], v[1])
    game.change_state(PickListState(game, ds, title, rows, done))


def _use_up(story, item):
    story.inventory[item] -= 1
    if story.inventory[item] <= 0:
        story.inventory.pop(item, None)


def hide(ds, item, now=None):
    """Use a Smoke Bomb or a Stealth Spray: how far wild ones notice you (run.SIGHT) until it wears off (tick)."""
    story = ds.game.story_manager
    if item not in HIDES or story.inventory.get(item, 0) <= 0:
        return ""
    _use_up(story, item)
    now = time.time() if now is None else now
    smoke = item == "SMOKE_BOMB"
    ds.run._hi_hide = now + (SMOKE_S if smoke else SPRAY_S)
    ds.run.SIGHT = 0 if smoke else SPRAY_SIGHT
    if smoke:
        for m in ds.run.floor.movers:
            if m.kind == "wild" and m is not getattr(ds, "encounter", None):
                m.alert = False
                m._hi_alert = False
    said = "Smoke! The wild Pokemon lose sight of you." if smoke else "You sprayed the Stealth Spray. You're harder to notice."
    if hasattr(ds, "flash"):
        ds.flash(said, 120)
    return said


def pin(m, seconds=None, now=None):
    now = time.time() if now is None else now
    m._hi_pin = (m.x, m.y, None if seconds is None else now + seconds)
    m.alert = False
    m._hi_alert = False


def pinned(m, now=None):
    p = getattr(m, "_hi_pin", None)
    if not p:
        return False
    now = time.time() if now is None else now
    return p[2] is None or now < p[2]


def throw(ds, m, item, kind, now=None):
    """Throw one: its effect, the research task it counts, one used up. Returns the line shown."""
    story = ds.game.story_manager
    if story.inventory.get(item, 0) <= 0 or m not in ds.run.floor.movers:
        return ""
    _use_up(story, item)
    from src.world import hisui_research as R
    sid = R.species(m.payload)
    name = str(getattr(m.payload, "display_name", "It"))
    m._hi_asleep = False
    if kind == "food":
        pin(m, FOOD_S, now)
        R.note(story, sid, "give_food")
        said = "%s is eating the %s!" % (name, item.replace("_", " ").title())
    elif kind == "stun":
        pin(m, STUN_S, now)
        R.note(story, sid, "stun_with_items")
        said = "%s is stunned!" % name
    elif kind == "scare":
        ds.run.floor.movers.remove(m)
        from src.world import hisui_spawns
        hisui_spawns.gone(ds, m)
        R.note(story, sid, "scare_with_scatter_bang")
        said = "Bang! %s ran off in a fright." % name
    else:
        pin(m, LURE_S, now)
        R.note(story, sid, "lure_with_pokeshi")
        said = "%s came to look at the Pokeshi Doll." % name
    if hasattr(ds, "flash"):
        ds.flash(said, 120)
    return said


def tick(ds, now=None):
    """Each frame: the held ones stay where they are, noticing nothing."""
    if not _here(ds):
        return
    now = time.time() if now is None else now
    if getattr(ds.run, "_hi_hide", None) is not None and now >= ds.run._hi_hide:   # (the smoke clears, the spray wears off)
        ds.run._hi_hide = None
        ds.run.__dict__.pop("SIGHT", None)
    for m in ds.run.floor.movers:
        p = getattr(m, "_hi_pin", None)
        if not p:
            continue
        if pinned(m, now):
            if getattr(ds, "encounter", None) is not m:
                m.x, m.y = p[0], p[1]
            m.alert = False
            m._hi_alert = False
        else:
            m._hi_pin = None


# ------------------------------------------------------------------------------------------------ sleeping
def maybe_sleep(m, rng=None):
    """A newly spawned one (hisui_spawns._put): at night, a calm or skittish one is sometimes asleep."""
    from src.world import game_clock
    rng = rng or random
    if game_clock.part() not in NIGHT or getattr(m.payload, "alpha", False):
        return False
    if getattr(m, "_hi_temper", "calm") == "aggressive" or rng.random() >= SLEEP_CHANCE:
        return False
    m._hi_asleep = True
    pin(m)
    return True


def asleep(m):
    return bool(getattr(m, "_hi_asleep", False)) and pinned(m)


def draw(ds, screen, at):
    """"z z" over the sleeping ones (each frame, hisui_distortion_fx.draw)."""
    if not _here(ds):
        return
    try:
        from src.ui import theme
        font = ds.game.assets.fonts["label"]
    except Exception:
        return
    t = time.time()
    for m in ds.run.floor.movers:
        if asleep(m):
            r = at(m.x, m.y)
            if r is None:
                continue
            bob = int(4 * ((t * 2) % 1))
            theme.shadow_text(screen, "z z", font, r.centerx + int(r.width * 0.3), r.y - int(r.height * 1.4) - bob,
                              color=(220, 230, 255))


# ------------------------------------------------------------------------------------------------ leaping out
def _pool(kind):
    from src.world import hisui_research as R
    want = "leap_from_trees" if kind == "tree" else "leap_from_ore"
    return [int(s) for s, ts in R.data()["tasks"].items() if any(t[0] == want for t in ts)]


def picked(ds, at, item, rng=None):
    """A material spot's item picked up (hisui_craft.field): a tree's or ore deposit's may have a Pokemon leap out."""
    if not _here(ds):
        return None
    kind = "tree" if item in TREE_ITEMS else "ore" if item in ORE_ITEMS else None
    rng = rng or random
    if kind is None or rng.random() >= LEAP_CHANCE:
        return None
    from src.dungeon.core import Mover
    from src.world import hisui_outbreaks, hisui_research as R, hisui_spawns, hisui_temper
    pool = _pool(kind)
    here = [s for sp in hisui_spawns.of(ds.area_key) for s in sp.get("slots", [])]
    local = [s for s in here if int(s[0]) in pool]
    if local:
        slot = rng.choice(local)
        sid, level = int(slot[0]), rng.randint(int(slot[2]), int(slot[3]))
    else:
        lv = sorted(int(s[2]) for s in here) or [10]
        sid, level = rng.choice(pool), lv[len(lv) // 2]
    f = ds.run.floor
    px, py = ds.run.player
    spot = next(((x, y) for x, y in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1), (px + 1, py + 1),
                                    (px - 1, py - 1), (px + 1, py - 1), (px - 1, py + 1))
                 if f.walkable(x, y) and not f.occupied(x, y)), None)
    if spot is None:
        return None
    p = hisui_outbreaks.make_mon(ds.game, sid, level, rng)
    m = Mover("wild", spot[0], spot[1], p)
    hisui_temper.dress(m)
    m.alert = True
    f.movers.append(m)
    R.note(ds.game.story_manager, R.species(p), "leap_from_trees" if kind == "tree" else "leap_from_ore")
    if hasattr(ds, "flash"):
        ds.flash("A wild %s leapt out of the %s!" % (getattr(p, "display_name", "Pokemon"),
                                                     "tree" if kind == "tree" else "ore deposit"), 120)
    return m


# ------------------------------------------------------------------------------------------------ shiny odds
def shiny_rolls(game, sid):
    """PLA's: research level 10 = 2 rolls, Perfect = 3 (sid: our id - a form counts as its species)."""
    try:
        from src.world import hisui_research as R
        story = game.story_manager
        if story.get_current_region() != REGION:
            return 1
        fm = game.loader.area_data.get("FORM_MAP", {})
        sp = int((fm.get(str(sid)) or {}).get("id", sid)) if int(sid) >= 2000 else int(sid)
        return 3 if R.perfect(story, sp) else 2 if R.complete(story, sp) else 1
    except Exception:
        return 1
