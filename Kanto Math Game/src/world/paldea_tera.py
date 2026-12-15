"""Scarlet's wild Tera Pokemon (Jordan 12-15): not a chance on any wild one, but set ones, each at its own spot in the game's
file with its own level, Tera Type and moves (dev/builders/town_maps/paldea_tera.json; Bulbapedia's "List of wild Tera Pokemon"
has the same 110). Beat or catch one and it's gone till midnight by the real clock (Scarlet brings it back half the days: every
day here, Jordan's word). It Terastallizes as the battle starts; while its jewel holds (over 20% of its HP) no Ball can be
thrown at it. It leaves League Points by its level.

The Terarium's Stellar crystals (after The Indigo Disk): twelve spots, each with its own first Pokemon till you've beaten it,
then one of that spot's others a day; ten Stellar Tera Shards on top.

    event      {"world": "paldea_tera", "tera": {"key", "id", "level", "tera", "moves"?}}
    condition  "world:paldea_tera:<spot>" / "world:paldea_tera:<stellar spot>:<n>" (its n-th Pokemon is the one out today)"""
import datetime
import random

FLAG = "pd_wild_tera"          # {"day": iso, "done": [spot]}
FIRST = "pd_stellar_first"     # [stellar spot whose first Pokemon you've beaten]
JEWEL = 0.20                   # (its share of HP where the jewel breaks)
PERFECT = 3                    # (at least three perfect IVs: the file's)
SHARDS = 10
# (League Points by level: Bulbapedia's League Point page)
LP = ((14, 1900), (17, 2000), (20, 2100), (22, 2200), (25, 2300), (28, 2400), (32, 2500), (37, 2600), (44, 2700), (49, 2800),
      (58, 2900), (64, 3000), (74, 3100), (86, 3200))


def _day():
    return datetime.date.today().isoformat()


def done(story):
    kept = story.story_flags.get(FLAG)
    return kept.get("done", []) if isinstance(kept, dict) and kept.get("day") == _day() else []


def points(level):
    return [n for at, n in LP if at <= max(LP[0][0], int(level))][-1]


def out_today(story, spot, many):
    """Which of a Stellar spot's Pokemon is out (0: its own first one, till you've beaten it)."""
    if spot not in (story.story_flags.get(FIRST) or []) or many < 2:
        return 0
    return random.Random("stellar@%s@%s" % (_day(), spot)).randrange(1, many)


def condition(story, arg):
    spot, _sep, n = str(arg).partition(":")
    if spot in done(story):
        return False
    if not n:
        return True
    n, _sep, many = n.partition("/")
    return out_today(story, spot, int(many)) == int(n)


def make(game, t):
    """The Pokemon of a spot."""
    from src.pokemon.data import Pokemon
    mon = Pokemon(game.loader.fetch_specific(int(t["id"])), game.assets, size_mult=3.125)
    mon.level = int(t["level"])
    if t.get("moves"):
        mon.moves = list(t["moves"])
        mon.__dict__.pop("pp", None)
    low = [k for k in mon.IV_KEYS if mon.ivs.get(k) != mon.PERFECT_IV]
    random.shuffle(low)
    for k in low[:max(0, PERFECT - (len(mon.IV_KEYS) - len(low)))]:
        mon.ivs[k] = mon.PERFECT_IV
    mon.tera_type = t["tera"]
    mon.size = random.randint(192, 255)   # (they stand bigger than most)
    mon._born = mon._story_tera = mon._tera_jewel = True
    mon._tera_spot = t["key"]
    mon.current_hp = mon.get_max_hp()
    return mon


def event(state, ev, lines, show):
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    t, game = ev["tera"], state.game
    mon = make(game, t)
    said = list(lines or ["(It's wrapped in shining Tera crystals... A Tera %s %s!)" % (str(t["tera"]).title(), mon.display_name.title())])

    def go():
        battle = WildBattleState(game, mon, getattr(state, "area_key", None) or game.story_manager.current_area_key)
        battle.back_to_town = True
        game.change_state(battle)
    _say_then(state, said, go)
    return True


def crowned(state, img, tera):
    """Its picture on the map with Scarlet's Tera Type icon over its head."""
    import os

    import pygame

    def make():
        path = os.path.join(state.game.assets.assets_dir or "assets", "graphics", "sprites", "icons", "tera", str(tera).lower() + ".png")
        icon = pygame.transform.smoothscale(pygame.image.load(path).convert_alpha(), (30, 30))
        out = pygame.Surface((max(30, img.get_width()), img.get_height() + 32), pygame.SRCALPHA)
        out.blit(img, ((out.get_width() - img.get_width()) // 2, 32))
        out.blit(icon, ((out.get_width() - 30) // 2, max(0, img.get_bounding_rect().top)))
        return out
    state._sprite(("tera_of", id(img)), lambda: img)   # (kept, so its id stays its own: as _jumbo)
    return state._sprite(("tera", id(img), tera), make)


def sealed(mon, hp, top):
    """No Ball while its Tera Jewel holds."""
    return bool(getattr(mon, "_tera_jewel", False) and getattr(mon, "_tera_types", None) and hp > top * JEWEL)


def crack(mon, hp, top):
    """Worn down to its last fifth, the jewel breaks: its own types again, and a Ball can be thrown. What's said ([] if it holds)."""
    if not getattr(mon, "_tera_jewel", False) or not getattr(mon, "_tera_types", None) or hp > top * JEWEL:
        return []
    mon._tera_jewel = False
    mon.types = list(mon._tera_types)
    mon._tera_types, mon._stellar = None, False
    return ["%s's Tera Jewel shattered! It can be caught now!" % str(mon.display_name).upper()] if hp > 0 else []


def over(battle):
    """The battle's done: beaten or caught, it's gone till midnight and leaves its League Points. The line to show ("": no Tera)."""
    mon = getattr(battle, "opponent_pokemon", None)
    spot = getattr(mon, "_tera_spot", None)
    if not spot or not (getattr(battle, "catch_phase", None) == "CAUGHT" or battle.opponent_hp <= 0):
        return ""
    from src.world import paldea_lp
    story = battle.game.story_manager
    mon._tera_spot = None
    day = done(story)
    story.story_flags[FLAG] = {"day": _day(), "done": day + [spot]}
    said = "You got {:,} League Points!".format(paldea_lp.add_lp(story, points(mon.level)))
    if str(mon.tera_type).upper() == "STELLAR":
        first = story.story_flags.setdefault(FIRST, [])
        if spot not in first:
            first.append(spot)
        story.add_item("STELLAR_TERA_SHARD", SHARDS)
        said = said[:-1] + " and {} Stellar Tera Shards!".format(SHARDS)
    return said
