# [REF-0082: Poke Balls and catching]
"""Catching works like the games (Jordan): the Gen 8/9 formula, real ball bonuses, status and the
low-level bonus, four shake checks and critical captures.

  a = (3*maxHP - 2*HP) * catch_rate * ball / (3*maxHP) * status * low_level
  caught at once if a >= 255; else each shake check passes with b = 65536 / (255/a)^(3/16)
  (four checks; the ball wobbles once per check passed, up to three times). A critical capture
  (more likely the more species you've caught) needs only one check.

Poke Balls are the story's one count (story.balls_left, 'POKE_BALLS'); every other ball is an
item in the Bag. The player picks which ball to throw (story.selected_ball)."""
import datetime
import math
import random

POKE = "POKE_BALLS"
# Ball -> (label, flat bonus). Balls with a condition are worked out in ball_bonus().
BALLS = {
    POKE: ("POKE BALL", 1.0), "GREAT_BALL": ("GREAT BALL", 1.5), "ULTRA_BALL": ("ULTRA BALL", 2.0),
    "MASTER_BALL": ("MASTER BALL", 255.0), "PREMIER_BALL": ("PREMIER BALL", 1.0),
    "LUXURY_BALL": ("LUXURY BALL", 1.0), "HEAL_BALL": ("HEAL BALL", 1.0), "CHERISH_BALL": ("CHERISH BALL", 1.0),
    "FRIEND_BALL": ("FRIEND BALL", 1.0), "LOVE_BALL": ("LOVE BALL", 1.0), "HEAVY_BALL": ("HEAVY BALL", 1.0),
    "NET_BALL": ("NET BALL", 1.0), "DIVE_BALL": ("DIVE BALL", 1.0), "NEST_BALL": ("NEST BALL", 1.0),
    "REPEAT_BALL": ("REPEAT BALL", 1.0), "TIMER_BALL": ("TIMER BALL", 1.0), "QUICK_BALL": ("QUICK BALL", 1.0),
    "DUSK_BALL": ("DUSK BALL", 1.0), "LEVEL_BALL": ("LEVEL BALL", 1.0), "LURE_BALL": ("LURE BALL", 1.0),
    "MOON_BALL": ("MOON BALL", 1.0), "FAST_BALL": ("FAST BALL", 1.0), "DREAM_BALL": ("DREAM BALL", 1.0),
    "BEAST_BALL": ("BEAST BALL", 1.0), "SAFARI_BALL": ("SAFARI BALL", 1.5), "SPORT_BALL": ("SPORT BALL", 1.5),
}
# What each ball does (the Bag and the Mart show it).
BALL_TEXT = {
    POKE: "A ball for catching wild Pokemon.", "GREAT_BALL": "Better than a Poke Ball (x1.5).",
    "ULTRA_BALL": "Better than a Great Ball (x2).", "MASTER_BALL": "Catches any wild Pokemon for sure.",
    "PREMIER_BALL": "A rare ball made to celebrate an event.", "LUXURY_BALL": "Pokemon caught in it grow friendly fast.",
    "HEAL_BALL": "Heals the Pokemon it catches.", "NET_BALL": "Great for Water and Bug types (x3.5).",
    "DIVE_BALL": "Great on the water and underwater (x3.5).", "NEST_BALL": "Better the lower the Pokemon's level.",
    "REPEAT_BALL": "Great for species you've caught before (x3.5).",
    "TIMER_BALL": "Gets better the longer the battle goes (up to x4).",
    "QUICK_BALL": "Great on the first turn of a battle (x5).", "DUSK_BALL": "Great at night and in caves (x3).",
    "LEVEL_BALL": "Better when your Pokemon is a higher level.", "LURE_BALL": "Great for fished-up Pokemon (x4).",
    "MOON_BALL": "Great for Pokemon that evolve with a Moon Stone (x4).", "FAST_BALL": "Great for fast Pokemon (x4).",
    "DREAM_BALL": "Great for sleeping Pokemon (x4).", "FRIEND_BALL": "Pokemon caught in it are friendly at once.",
    "BEAST_BALL": "Made for Ultra Beasts (x5); poor for others.",
    "SAFARI_BALL": "A ball used in the Safari Zone (x1.5).", "SPORT_BALL": "A ball for the Bug-Catching Contest (x1.5).",
    "LOVE_BALL": "Great for a Pokemon of your own Pokemon's species and the other gender (x8).",
    "HEAVY_BALL": "Better the heavier the Pokemon (worse for light ones).",
    "CHERISH_BALL": "A rare ball for special Pokemon.",
}
MOON_STONE_LINES = {29, 30, 32, 33, 35, 39, 300, 517}  # Nidoran lines, Clefairy, Jigglypuff, Skitty, Munna
ULTRA_BEASTS = {793, 794, 795, 796, 797, 798, 799, 803, 804, 805, 806}
STATUS_BONUS = {"sleep": 2.5, "freeze": 2.5, "paralysis": 1.5, "poison": 1.5, "toxic": 1.5, "burn": 1.5}

# ---- S11 catch hooks (Systems 2, 12-14): all off unless a region or a caller asks ----
# (a) Per-ball odds. Hisui's balls, from Bulbapedia's Legends: Arceus ball pages: ball -> (label, plain,
#     boosted, when). "flying": boosted on a flying encounter (the caller passes flying=True); "unseen":
#     boosted unless the Pokemon noticed you (in a battle it always counts as unseen, as in the game).
#     RANGE is how far each throws, in tiles, for an overworld thrower (the game gives no figures: ours).
HISUI_BALLS = {
    "FEATHER_BALL": ("FEATHER BALL", 1.0, 1.25, "flying"), "WING_BALL": ("WING BALL", 1.25, 2.0, "flying"),
    "JET_BALL": ("JET BALL", 2.0, 2.75, "flying"),
    "HISUI_HEAVY_BALL": ("HEAVY BALL", 1.0, 1.25, "unseen"), "LEADEN_BALL": ("LEADEN BALL", 1.75, 2.0, "unseen"),
    "GIGATON_BALL": ("GIGATON BALL", 2.5, 2.75, "unseen"),
}
RANGE = {"FEATHER_BALL": 8, "WING_BALL": 9, "JET_BALL": 10,
         "HISUI_HEAVY_BALL": 3, "LEADEN_BALL": 3, "GIGATON_BALL": 3}
DEFAULT_RANGE = 5
for _b, (_label, _plain, _boost, _when) in HISUI_BALLS.items():
    BALLS[_b] = (_label, _plain)
BALL_TEXT.update({
    "FEATHER_BALL": "Flies far and straight. Better on flying Pokemon (x1.25).",
    "WING_BALL": "Flies far and straight (x1.25). Better on flying Pokemon (x2).",
    "JET_BALL": "Flies farthest and straight (x2). Better on flying Pokemon (x2.75).",
    "HISUI_HEAVY_BALL": "Heavy and short. Better on a Pokemon that hasn't seen you (x1.25).",
    "LEADEN_BALL": "Heavy and short (x1.75). Better on a Pokemon that hasn't seen you (x2).",
    "GIGATON_BALL": "Heavy and short (x2.5). Better on a Pokemon that hasn't seen you (x2.75).",
})
# A region's own ball rules: BALL_HOOKS[ball] = fn(game, target, ctx) -> multiplier, or None for the
# usual. ctx holds turn, fishing, terrain, flying, noticed and kg (the target's weight).
BALL_HOOKS = {}
# (b) Sneaking up: a caller passes sneak="behind" (hit from behind, Legends: Arceus's back strike x1.75)
#     or "unseen" (reached without being seen, Z-A's x1.5), or its own number.
SNEAK = {"behind": 1.75, "unseen": 1.5}
# (c) A catch-level cap a region sets: CAP_RULES[region] = a level, a list of levels by the region's
#     badge count (past its end: no cap), or fn(game) -> level or None. Over it, no ball can be thrown.
CAP_RULES = {}
GALAR_BADGE_CAPS = (20, 25, 30, 35, 40, 45, 50, 55)   # (Sword / Shield: no badges Lv 20 ... 7 badges Lv 55, 8: any)
CAP_LINE = "It's too strong! It won't let its guard down long enough to throw a ball."


def set_cap(region, rule):
    """A region's catch-level cap (see CAP_RULES); rule None takes it away."""
    if rule is None:
        CAP_RULES.pop(str(region).upper(), None)
    else:
        CAP_RULES[str(region).upper()] = rule


def catch_cap(game):
    """The highest level the player can catch right now, or None for no cap."""
    story = game.story_manager
    region = str(story.get_current_region()).upper()
    rule = CAP_RULES.get(region)
    if rule is None:
        return None
    if callable(rule):
        return rule(game)
    if isinstance(rule, (list, tuple)):
        n = len((getattr(story, "badges", None) or {}).get(region, []))
        return rule[n] if n < len(rule) else None
    return int(rule)


def blocked(game, target):
    """The line to show when this Pokemon is over the catch cap (no ball can be thrown), else None."""
    cap = catch_cap(game)
    if cap is not None and int(getattr(target, "level", 1) or 1) > cap:
        return CAP_LINE
    return None


def sneak_mult(sneak):
    if not sneak:
        return 1.0
    if isinstance(sneak, (int, float)):
        return float(sneak)
    return SNEAK.get(str(sneak), 1.0)


def battle_hooks(battle):
    """A battle's S11 throw hooks from its options: "flying" (a flying encounter: True) and "sneak" (it
    began from behind / unseen: "behind", "unseen" or a number). A battle never counts as noticed."""
    opts = getattr(battle, "battle_options", None) or {}
    out = {}
    if opts.get("flying"):
        out["flying"] = True
    if opts.get("sneak"):
        out["sneak"] = opts["sneak"]
    return out


def in_range(ball, tiles):
    """Can this ball reach a Pokemon this many tiles away (for an overworld thrower)?"""
    return tiles <= RANGE.get(ball, DEFAULT_RANGE)


def owned(story, ball):
    if ball == POKE:
        return max(0, int(getattr(story, "balls_left", 0)))
    return max(0, int(story.inventory.get(ball, 0)))


def total_balls(story):
    """Every ball you can throw (Poke Balls and the rest)."""
    return sum(owned(story, b) for b in BALLS)


def balls_owned(story):
    return [b for b in BALLS if owned(story, b) > 0]


def selected(story):
    """The ball you'll throw: the one you picked, while you still have it, else the first you own."""
    pick = getattr(story, "selected_ball", None) or POKE
    if owned(story, pick) > 0:
        return pick
    have = balls_owned(story)
    return have[0] if have else POKE


def cycle(story):
    """Pick the next ball you own (the BALL button)."""
    have = balls_owned(story)
    if not have:
        return POKE
    cur = selected(story)
    story.selected_ball = have[(have.index(cur) + 1) % len(have)] if cur in have else have[0]
    return story.selected_ball


def use(story, ball):
    if ball == POKE:
        story.balls_left = max(0, story.balls_left - 1)
    else:
        story.inventory[ball] = max(0, story.inventory.get(ball, 0) - 1)
        if story.inventory[ball] <= 0:
            story.inventory.pop(ball, None)


def label(ball):
    return BALLS.get(ball, (ball.replace("_", " "), 1.0))[0]


def ball_bonus(ball, game, target, turn=1, fishing=False, terrain="", flying=False, noticed=False):
    """The ball's multiplier for this throw (Gen 8/9 values; Hisui's balls and BALL_HOOKS above)."""
    bonus = BALLS.get(ball, (None, 1.0))[1]
    hook = BALL_HOOKS.get(ball)
    if hook is not None:
        got = hook(game, target, {"turn": turn, "fishing": fishing, "terrain": terrain, "flying": flying,
                                  "noticed": noticed, "kg": weight(game, target)})
        if got is not None:
            return float(got)
    if ball in HISUI_BALLS:
        _label, plain, boost, when = HISUI_BALLS[ball]
        return boost if (flying if when == "flying" else not noticed) else plain
    types = set(getattr(target, "types", None) or [])
    level = int(getattr(target, "level", 5) or 5)
    story = game.story_manager
    if ball == "NET_BALL" and types & {"WATER", "BUG"}:
        return 3.5
    if ball == "DIVE_BALL" and terrain in ("ocean", "water", "surf", "underwater", "dive"):
        return 3.5
    if ball == "NEST_BALL":
        return max(1.0, (41 - level) / 10)
    if ball == "REPEAT_BALL" and _caught_before(game, target.id):
        return 3.5
    if ball == "TIMER_BALL":
        return min(4.0, 1 + turn * 1229 / 4096)
    if ball == "QUICK_BALL" and turn <= 1:
        return 5.0
    if ball == "DUSK_BALL" and (terrain in ("cave", "dungeon") or __import__("src.world.game_clock", fromlist=["is_night"]).is_night()):
        return 3.0
    if ball == "LEVEL_BALL":
        mine = max((int(p.level) for p in story.player_team if p), default=1)
        return 8.0 if mine >= 4 * level else 4.0 if mine >= 2 * level else 2.0 if mine > level else 1.0
    if ball == "LURE_BALL" and fishing:
        return 4.0
    if ball == "MOON_BALL" and target.id in MOON_STONE_LINES:
        return 4.0
    if ball == "FAST_BALL":
        speed = (game.assets.movesets.get(str(target.id), {}).get("stats") or {}).get("SPEED", 0)
        return 4.0 if speed >= 100 else 1.0
    if ball == "DREAM_BALL" and getattr(target, "status", None) == "sleep":
        return 4.0
    if ball == "BEAST_BALL":
        return 5.0 if target.id in ULTRA_BEASTS else 0.1
    if ball == "HEAVY_BALL":  # (Gen 7 on: the catch rate -20 under 100 kg, +20 from 200 kg, +30 from 300 kg)
        kg = weight(game, target)
        add = -20 if kg < 100 else 0 if kg < 200 else 20 if kg < 300 else 30
        rate = catch_rate(game, target)
        return max(1, rate + add) / rate
    if ball == "LOVE_BALL":  # (x8 against the same species as your Pokemon, of the other gender)
        mine = getattr(getattr(game, "current_state", None), "player_pokemon", None)
        from src.pokemon.evolution import base_id
        if mine is not None and base_id(mine) == base_id(target) and {getattr(mine, "gender", None), getattr(target, "gender", None)} == {"M", "F"}:
            return 8.0
    return bonus


def weight(game, mon):
    """A Pokemon's weight in kg (assets/data/dex_info.json); a held Float Stone halves it."""
    info = getattr(game, "_dex_info", None)
    if info is None:
        import json, os
        try:
            with open(os.path.join(game.assets.assets_dir, "data", "dex_info.json"), encoding="utf-8") as f:
                info = json.load(f)
        except OSError:
            info = {}
        game._dex_info = info
    from src.pokemon.evolution import base_id
    kg = float((info.get(str(getattr(mon, "id", 0))) or info.get(str(base_id(mon))) or {}).get("weight") or 0)
    kg = max(0.1, kg - 100 * getattr(mon, "_autotomized", 0)) if getattr(mon, "_autotomized", 0) else kg  # (Autotomize)
    return kg / 2 if getattr(mon, "held_item", None) == "FLOAT_STONE" else kg


def _caught_before(game, pid):
    return any(isinstance(v, dict) and v.get("id") == pid for v in game.data.data.get("pokedex", {}).values())


def catch_rate(game, target):
    """The species' catch rate (forms such as Shadow or Pinkan Pokemon use their species')."""
    from src.pokemon.evolution import base_id
    snag = ((game.loader.area_data.get("SHADOW_DATA") or {}).get(str(target.id)) or {}).get("catch_rate")
    if snag:   # (a Shadow Pokemon's own snag rate, from the Colosseum / XD disc)
        return max(1, int(snag))
    sets = game.assets.movesets
    rate = (sets.get(str(target.id)) or {}).get("capture_rate")
    if rate is None:
        rate = (sets.get(str(base_id(target))) or {}).get("capture_rate", 45)
    return max(1, int(rate))


def crit_multiplier(game):
    """Critical captures get likelier the more species you've caught (Gen 8)."""
    caught = len({v.get("id") for v in game.data.data.get("pokedex", {}).values() if isinstance(v, dict)})
    mult = 2.5 if caught > 600 else 2.0 if caught > 450 else 1.5 if caught > 300 else 1.0 if caught > 150 \
        else 0.5 if caught > 30 else 0.0
    if game.story_manager.inventory.get("CATCHING_CHARM", 0) > 0:   # (the Catching Charm doubles it, as in Sword / Shield; Galar 12-07)
        mult *= 2
    return mult


def throw(game, target, ball, hp=None, max_hp=None, turn=1, fishing=False, terrain="", bonus=1.0,
          flying=False, noticed=False, sneak=None):
    """One throw. Returns (caught, shakes 0-3, critical). hp/max_hp: how weak the target is (a
    knocked-out Pokemon counts as 1 HP); bonus: extra multiplier (a quick right answer); flying /
    noticed / sneak: the S11 hooks above. Over a region's catch cap it always fails (blocked())."""
    if blocked(game, target):
        return False, 0, False
    if ball == "MASTER_BALL":
        return True, 3, False
    max_hp = max(1, int(max_hp or target.get_max_hp()))
    hp = max(1, min(max_hp, int(hp if hp is not None else target.current_hp)))
    level = int(getattr(target, "level", 5) or 5)
    a = ((3 * max_hp - 2 * hp) * catch_rate(game, target)
         * ball_bonus(ball, game, target, turn, fishing, terrain, flying, noticed)
         / (3 * max_hp))
    a *= STATUS_BONUS.get(getattr(target, "status", None), 1.0)
    a *= sneak_mult(sneak)
    if level < 13:  # the games' low-level bonus (Gen 8)
        a *= (36 - 2 * level) / 10
    a *= bonus
    from src.world import meals as _meals   # (a Catching Power meal: Paldea's restaurants, 12-07)
    a *= _meals.catch_mult(game, target)
    a *= __import__("src.world.boosts", fromlist=["mult"]).mult(game.story_manager, "capture")   # (a Capture boost: src/world/boosts.py)
    if a >= 255:
        return True, 3, False
    a = max(1.0, a)
    b = 65536 / math.pow(255 / a, 0.1875)
    crit_chance = min(1.0, a * crit_multiplier(game) / 6 / 256)
    if random.random() < crit_chance:  # critical capture: one check
        ok = random.randrange(65536) < b
        return ok, 1, True
    shakes = 0
    for _ in range(4):
        if random.randrange(65536) >= b:
            return False, min(shakes, 3), False
        shakes += 1
    return True, 3, False


def window_throw(game, target, ball, guaranteed=False, **kw):
    """A throw at the catch window (after the battle, or a route's right answer), Jordan's rules:
    legendaries, mythicals and bosses are a sure catch (like SwSh's Dynamax Adventures), and
    everything else keeps the ball's odds with half the chance to break free."""
    if blocked(game, target):
        return False, 0, False
    if guaranteed:
        return True, 3, False
    result = throw(game, target, ball, **kw)
    if not result[0] and random.random() < 0.5:  # half the fails become catches
        return True, 3, False
    return result


def chance(game, target, ball, hp=None, max_hp=None, turn=1, fishing=False, terrain="", bonus=1.0,
           flying=False, noticed=False, sneak=None):
    """Roughly how likely this throw is to work (0-1), for tests and hints."""
    if blocked(game, target):
        return 0.0
    if ball == "MASTER_BALL":
        return 1.0
    max_hp = max(1, int(max_hp or target.get_max_hp()))
    hp = max(1, min(max_hp, int(hp if hp is not None else target.current_hp)))
    level = int(getattr(target, "level", 5) or 5)
    a = ((3 * max_hp - 2 * hp) * catch_rate(game, target) * ball_bonus(ball, game, target, turn, fishing, terrain, flying, noticed)
         / (3 * max_hp)) * STATUS_BONUS.get(getattr(target, "status", None), 1.0) * bonus * sneak_mult(sneak)
    from src.world import meals as _meals
    a *= _meals.catch_mult(game, target)
    a *= __import__("src.world.boosts", fromlist=["mult"]).mult(game.story_manager, "capture")   # (a Capture boost: src/world/boosts.py)
    if level < 13:
        a *= (36 - 2 * level) / 10
    if a >= 255:
        return 1.0
    b = 65536 / math.pow(255 / max(1.0, a), 0.1875)
    return (b / 65536) ** 4


def after_catch(game, pokemon, ball):
    """What the ball does to the Pokemon it caught: a Heal Ball heals it, a Friend Ball makes it
    friendly at once, a Luxury Ball starts it a little friendlier (it also grows friendlier faster
    in the games)."""
    if not pokemon or not ball:
        return
    pokemon.caught_ball = ball
    from src.pokemon import wild_items   # (the item it held in the wild: kept, and the Bag gets its copy - 12-13)
    wild_items.on_caught(game, pokemon)
    try:
        from src.world import feats as _feats
        story = game.story_manager
        _feats.note(story, "caught")   # (Feats: Pokemon caught, and caught in the Safari Zone)
        for _t in set(str(t).upper() for t in (getattr(pokemon, "types", None) or [])):   # (and of each type: Blueberry
            _feats.note(story, "caught_" + _t)                                          #  Quests, Paldea 12-10)
        if ball == "SAFARI_BALL":
            _feats.note(story, "safari")
        from src.world import swarms as _swarms   # (a Feat: today's swarm Pokemon caught where it swarms; J6 11-24)
        _sw = _swarms.today(story, story.get_current_region())
        if _sw and _sw[0] == story.current_area_key and int(getattr(pokemon, "id", 0) or 0) == int(_sw[1]):
            _feats.note(story, "swarm")
    except Exception:
        pass
    if ball == "HEAL_BALL":
        pokemon.current_hp = pokemon.get_max_hp()
        if getattr(pokemon, "status", None):
            pokemon.cure_status()
    if ball == "FRIEND_BALL":
        pokemon.friendship = max(getattr(pokemon, "friendship", 0), 200)
    if ball == "LUXURY_BALL":
        pokemon.friendship = getattr(pokemon, "friendship", 0) + 50
