"""Field abilities (12-13, Jordan: "all field abilities", every region, in batches - the most-used first): what a Pokemon's
ability does outside battle, as in the games (Gen 4 on; Gen 8's type pullers and Ball Fetch too). The lead is the first Pokemon in
the party that isn't an Egg, fainted or not, as in the games.

- Encounter rate (rate_mult): Stench, White Smoke, Quick Feet, Infiltrator halve it; Sand Veil in a sandstorm and Snow
  Cloak in snow halve it; Arena Trap, Illuminate, No Guard double it.
- Who you meet (steer): Static / Lightning Rod - Electric, Magnet Pull - Steel, Flash Fire - Fire, Harvest - Grass,
  Storm Drain - Water: half the time, one of that type when the place has one.
- Synchronize: half the time a wild one has the lead's nature. Cute Charm: 2 in 3 the other gender (wild_traits).
- Hustle / Pressure / Vital Spirit: half the time a wild one is at the top of its levels (levels.set_wild).
- Intimidate / Keen Eye: a wild one 5+ levels under the lead runs off half the time (scared_off): walked maps' grass and
  water, and fewer weak ones about on walked routes and caves.
- Compound Eyes / Super Luck: wild held items more often, 60 / 20 / 5 (wild_items.roll).
- Pickup (1 in 10 after a battle, by level) and Honey Gather (Honey, more often at higher levels): a Pokemon holding
  nothing finds something (after_battle).
- Ball Fetch: the first ball that doesn't hold in a battle comes back (ball_fetch).
Already elsewhere: Flame Body / Magma Armor / Steam Engine hatch Eggs faster (breeding.HATCH_HELPERS), Run Away always
gets away (battle.py), Arena Trap / Shadow Tag hold roamers (roamers.py).
- Fishing: a cast bites 25 / 50 / 75 in 100 by rod, doubled by the lead's Suction Cups / Sticky Hold (bites, HGSS).
Randomness is drawn only when an ability is at work, so nothing else's rolls move.
"""
import random

HALVE = {"STENCH", "WHITESMOKE", "QUICKFEET", "INFILTRATOR"}
DOUBLE = {"ARENATRAP", "ILLUMINATE", "NOGUARD"}
WEATHER_HALVE = {"SANDVEIL": "SAND", "SNOWCLOAK": "SNOW"}
PULL = {"STATIC": "ELECTRIC", "LIGHTNINGROD": "ELECTRIC", "MAGNETPULL": "STEEL", "FLASHFIRE": "FIRE",
        "HARVEST": "GRASS", "STORMDRAIN": "WATER"}
TOP_LEVEL = {"HUSTLE", "PRESSURE", "VITALSPIRIT"}
SCARE = {"INTIMIDATE", "KEENEYE"}
ITEM_BOOST = {"COMPOUNDEYES", "SUPERLUCK"}

# Pickup, as Gen 4 on: a level band b (1-10 -> 0, ..., 91-100 -> 9) picks from COMMON[b:b + 9] (30 / 10 x6 / 4 / 4 in 100)
# or, 1 in 100 each, RARE[b] / RARE[b + 1].
PICKUP_CHANCE = 0.10
COMMON = ["POTION", "ANTIDOTE", "SUPER_POTION", "GREAT_BALL", "REPEL", "ESCAPE_ROPE", "FULL_HEAL", "HYPER_POTION",
          "ULTRA_BALL", "REVIVE", "RARE_CANDY", "SUN_STONE", "MOON_STONE", "HEART_SCALE", "FULL_RESTORE", "MAX_REVIVE",
          "PP_UP", "MAX_ELIXIR"]
COMMON_SHARE = [30, 10, 10, 10, 10, 10, 10, 4, 4]
RARE = ["HYPER_POTION", "NUGGET", "KINGS_ROCK", "FULL_RESTORE", "ETHER", "WHITE_HERB", "ELIXIR", "MAX_ELIXIR",
        "LEFTOVERS", "MAX_REVIVE", "PP_UP"]


def _ab(game, mon):
    from src.pokemon import abilities
    try:
        return abilities.ability(game, mon)
    except Exception:
        return None


def lead(game):
    """The first Pokemon in the party that isn't an Egg (fainted or not)."""
    for p in getattr(game.story_manager, "player_team", None) or []:
        if p is not None and not getattr(p, "is_egg", False):
            return p
    return None


def lead_ability(game):
    mon = lead(game)
    return _ab(game, mon) if mon is not None else None


def rate_mult(game, area_key=None):
    """The lead's say in how often wild Pokemon appear (1.0 for most)."""
    a = lead_ability(game)
    if a in HALVE:
        return 0.5
    if a in DOUBLE:
        return 2.0
    if a in WEATHER_HALVE:
        from src.world import seasons
        try:
            w = seasons.area_weather(game, area_key or game.story_manager.current_area_key)
        except Exception:
            w = None
        if w == WEATHER_HALVE[a]:
            return 0.5
    return 1.0


def steer(game, pool, rng=random):
    """The pool (percentages by species id) the lead's type puller leaves: half the time only its type's, when the place has
    one; else the pool as it is."""
    want = PULL.get(lead_ability(game))
    if not want or not isinstance(pool, dict) or not pool:
        return pool
    from src.world import seasons
    own = {k: v for k, v in pool.items() if want in seasons.species_types(game, str(k).split("_")[0])}
    if not own or rng.random() >= 0.5:
        return pool
    return own


def pick(game, pool, rng=random):
    """A species from a wild pool, the lead's type puller heard."""
    from src.utils import Utils
    return Utils.weighted_random_choice(steer(game, pool, rng))


def wild_traits(game, mon, rng=random):
    """A newly met wild Pokemon: Synchronize's nature, Cute Charm's gender."""
    me = lead(game)
    if me is None or mon is None or me is mon:
        return mon
    a = _ab(game, me)
    if a == "SYNCHRONIZE" and rng.random() < 0.5:
        from src.pokemon import natures
        natures.set_nature(mon, natures.of(me))
    elif a == "CUTECHARM" and getattr(me, "gender", None) in ("M", "F") and getattr(mon, "gender", None) in ("M", "F"):
        from src.pokemon import breeding
        other = "F" if me.gender == "M" else "M"
        if mon.gender != other and rng.random() < 2 / 3 and _can_be(game, mon, other, breeding):
            mon.gender = other
    return mon


def _can_be(game, mon, gender, breeding):
    """Does this species come in that gender (not an all-male or all-female one)?"""
    try:
        return any(breeding.roll_gender(game, mon.id) == gender for _ in range(40))
    except Exception:
        return False


def top_level(game):
    """Does the lead pull wild Pokemon to the top of their levels this time (half the time with Hustle and the like)?"""
    return lead_ability(game) in TOP_LEVEL and random.random() < 0.5


def scared_off(game, mon, rng=random):
    """Intimidate / Keen Eye: a wild one 5+ levels under the lead runs off half the time (no battle)."""
    me = lead(game)
    if me is None or mon is None or _ab(game, me) not in SCARE:
        return False
    return int(getattr(mon, "level", 0)) <= int(getattr(me, "level", 0)) - 5 and rng.random() < 0.5


def item_boost(game):
    return lead_ability(game) in ITEM_BOOST


def pickup_item(level, rng=random):
    """What Pickup finds at this level."""
    band = max(0, min(9, (int(level) - 1) // 10))
    n = rng.randrange(100)
    if n < 98:
        for item, share in zip(COMMON[band:band + 9], COMMON_SHARE):
            if n < share:
                return item
            n -= share
    return RARE[band] if n == 98 else RARE[band + 1]


def honey_chance(level):
    """Honey Gather: 5% at levels 1-10, up 5% a band, 50% at 91-100."""
    return 0.05 * (max(0, min(9, (int(level) - 1) // 10)) + 1)


def after_battle(game, rng=random):
    """After any battle: party Pokemon with Pickup or Honey Gather holding nothing may find something. The lines to say."""
    lines = []
    for p in getattr(game.story_manager, "player_team", None) or []:
        if p is None or getattr(p, "is_egg", False) or getattr(p, "held_item", None):
            continue
        a = _ab(game, p)
        if a == "PICKUP" and rng.random() < PICKUP_CHANCE:
            p.held_item = pickup_item(getattr(p, "level", 1), rng)
        elif a == "HONEYGATHER" and rng.random() < honey_chance(getattr(p, "level", 1)):
            p.held_item = "HONEY"
        else:
            continue
        lines.append(f"{p.display_name.upper()} picked up something! (It's holding it.)")
    return lines


def ball_fetch(battle):
    """Ball Fetch (Sword / Shield): the first ball in a battle that doesn't hold, the battling Pokemon with Ball Fetch and
    nothing held runs off and brings it back (to your balls: ours can't throw a held one). Its line, or None."""
    if getattr(battle, "_ball_fetched", False):
        return None
    me, ball = getattr(battle, "player_pokemon", None), getattr(battle, "_thrown_ball", None)
    if me is None or not ball or getattr(me, "held_item", None) or _ab(battle.game, me) != "BALLFETCH":
        return None
    battle._ball_fetched = True
    from src.pokemon import catching
    story = battle.game.story_manager
    if ball == catching.POKE:
        story.balls_left = int(getattr(story, "balls_left", 0)) + 1
    else:
        story.inventory[ball] = int(story.inventory.get(ball, 0)) + 1
    return f"{me.display_name.upper()} fetched the {catching.label(ball).upper()}!"


# Fishing (HeartGold / SoulSilver, where these two work - Diamond / Pearl / Platinum's typo kept them from it): a cast
# bites 25 / 50 / 75 times in 100 by rod; the lead's Suction Cups or Sticky Hold doubles it (all of them at most).
BITE = {"OLD_ROD": 0.25, "GOOD_ROD": 0.50, "SUPER_ROD": 0.75}
HOOK = {"SUCTIONCUPS", "STICKYHOLD"}


def best_rod(story):
    inv = getattr(story, "inventory", None) or {}
    return next((r for r in ("SUPER_ROD", "GOOD_ROD") if inv.get(r, 0) > 0), "OLD_ROD")


def bite_chance(game, rod=None):
    base = BITE.get(rod or best_rod(game.story_manager), BITE["OLD_ROD"])
    return min(1.0, base * 2) if lead_ability(game) in HOOK else base


def bites(game, rod=None, rng=random):
    """Does this cast get a bite? (game.always_bite: every cast does - the checks, dev/checks/harness_head.py)"""
    if getattr(game, "always_bite", False):
        return True
    return rng.random() < bite_chance(game, rod)
