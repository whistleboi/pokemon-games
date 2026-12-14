"""Emerald's Battle Pyramid, walked (Hoenn G8c, 12-14). The maps: area HOENN_BATTLE_PYRAMID (kanto_handoff/hoenn_rom_tools/
h_g8_pyramid.py): seven dark floors made from Emerald's own 8 x 8 squares (floors 0-6), and the peak (floor 7). The data:
assets/data/battle_pyramid.json (Bulbapedia's lists for Emerald: each round's wild Pokemon with their moves, Abilities and
levels, the Hex Maniac's hints, the items for each round and the odds by floor).

Emerald's rules, kept:
- The attendant in the Pyramid's lobby (HOENN_BATTLE_FRONTIER room "pyramid") starts a round: your first three Pokemon,
  none holding an item, none of the legends Emerald turns away. Your team is healed; your own Bag stays behind - you
  carry the Battle Bag (one Hyper Potion and one Ether at the start of a streak), and the items you find go in it.
- Each floor is dark; each Trainer you beat lights it up a little more, and tells you where the way up is or how many
  Trainers are left. The blue tile takes you up. No healing between battles; no Exp. or money.
- Wild Pokemon on every floor, by the round's tactic (20 tactics, the Hex Maniac's hints; then they start over), stronger
  higher up. Lose a battle and the round is over: your team healed, the Battle Bag emptied.
- Clear the seventh floor: the round is won (Battle Points by the round, Emerald's table), the Battle Bag kept for next
  time (with what your Pokemon hold; ten kinds at most). After 3 rounds in a row Pyramid King Brandon waits at the peak
  (Silver Brave Symbol), after 10 more his Gold team.
Map options: the attendants' {"world": "battle_pyramid", "bp": "top"}; the map's "warp_world" (the blue tiles), its
"loot_world" (the floors' items), the area data's "wild_world" (the wild Pokemon and their battles); a floor Trainer's
"facility": trainer_info (its team, made for the round) and after_battle."""
import json
import os
import random

AREA = "HOENN_BATTLE_PYRAMID"
FAC = "pyramid"
LOBBY = ("HOENN_BATTLE_FRONTIER", "pyramid", (9, 14))   # (in front of the attendant)
PEAK = 7
FIRST_BAG = {"HYPER_POTION": 1, "ETHER": 1}
BAG_KINDS = 10
BANNED = {150, 151, 249, 250, 251, 382, 383, 384, 385, 386}   # (Mewtwo, Mew, Lugia, Ho-Oh, Celebi, Kyogre, Groudon, Rayquaza, Jirachi, Deoxys)
BP = [5, 5, 16, 6, 7, 7, 8, 8, 9, 19, 10, 10, 11, 11, 22, 12, 13, 13, 14, 24, 15, 15, 15, 15, 25]   # (Emerald's Battle Points by round; then 15)
LIGHT_MAX = 5
# (Brandon's own sets, Bulbapedia: Silver, then Gold - species, item, moves, Nature, EVs)
BRANDON = (
    [(377, "QUICK_CLAW", ["EXPLOSION", "SUPERPOWER", "EARTHQUAKE", "ANCIENT-POWER"], "ADAMANT", {"HP": 152, "ATTACK": 152, "SPDEF": 106, "SPEED": 100}),
     (379, "LEFTOVERS", ["EARTHQUAKE", "METAL-CLAW", "TOXIC", "IRON-DEFENSE"], "ADAMANT", {"HP": 152, "ATTACK": 152, "SPATK": 6, "SPDEF": 200}),
     (378, "CHESTO_BERRY", ["ICE-BEAM", "AMNESIA", "THUNDER", "REST"], "MODEST", {"HP": 106, "DEFENSE": 152, "SPATK": 100, "SPDEF": 152})],
    [(144, "SCOPE_LENS", ["BLIZZARD", "WATER-PULSE", "AERIAL-ACE", "REFLECT"], "MILD", {"HP": 6, "DEFENSE": 252, "SPEED": 252}),
     (145, "LUM_BERRY", ["THUNDER", "DETECT", "DRILL-PECK", "LIGHT-SCREEN"], "MILD", {"HP": 6, "DEFENSE": 252, "SPEED": 252}),
     (146, "BRIGHT_POWDER", ["FIRE-BLAST", "HYPER-BEAM", "AERIAL-ACE", "SAFEGUARD"], "MILD", {"HP": 6, "DEFENSE": 252, "SPEED": 252})])
TRAINER_WORDS = ("In the dark, you never know who you'll run into. Like me!", "You found me! Now let's see if you can beat me!",
                 "The Pyramid's dark hides strong Trainers. I'm one of them!", "You've climbed this far? Then show me what you've got!")
_DATA = None


def data(game):
    global _DATA
    if _DATA is None:
        with open(os.path.join(game.assets.assets_dir, "data", "battle_pyramid.json"), encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


def _f(game):
    return game.story_manager.story_flags


def on(game):
    return bool(_f(game).get("pyr_on"))


def streak(game):
    """Rounds cleared in a row (a loss starts it over): the round you're on picks the wild tactic and the items."""
    return int(_f(game).get("pyr_streak", 0) or 0)


def floor(game):
    return int(_f(game).get("pyr_floor", 0) or 0)


def _making(game):
    """The floor being made or walked (the dungeon makes floors ahead of you: core.CURRENT_FLOOR names the one)."""
    from src.dungeon import core
    return core.CURRENT_FLOOR if isinstance(getattr(core, "CURRENT_FLOOR", None), int) else floor(game)


def three(game):
    from src.world import frontier_rules
    return frontier_rules.dome_team(game)


def meta(game):
    from src.states.overworld.walk_town import custom
    return (custom(game).get(AREA) or {}).get("pyramid") or {}


def rule_problem(game):
    team = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    if len(team) < 3:
        return ["The Battle Quest takes three Pokemon. Your first three go in with you."]
    first = team[:3]
    if any(getattr(p, "held_item", None) for p in first):
        return ["No Pokemon may enter holding an item. Please take their items away first."]
    if any(int(getattr(p, "id", 0)) in BANNED for p in first):
        return ["I'm sorry, some Pokemon can't take part in the Battle Quest - Mewtwo, Mew, Lugia, Ho-Oh, Celebi,",
                "Kyogre, Groudon, Rayquaza, Jirachi and Deoxys. Please move them out of your first three."]
    return None


# ---------------------------------------------------------------- the Battle Bag
def _bag_in(game):
    story = game.story_manager
    f = _f(game)
    f["pyr_real_bag"] = dict(story.inventory)
    story.inventory = dict(f.get("pyr_bag") or FIRST_BAG)


def _bag_out(game, keep):
    """Your own Bag back. keep: the round won - the Battle Bag (with what your three hold) kept for next time, ten kinds."""
    story = game.story_manager
    f = _f(game)
    bag = {k: int(v) for k, v in dict(story.inventory).items() if int(v or 0) > 0}
    team = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)][:3]
    for p in team:   # (what they picked up in here goes back in the Battle Bag)
        it = getattr(p, "held_item", None)
        if it:
            bag[it] = min(99, bag.get(it, 0) + 1)
            p.held_item = None
    if not keep:   # (a loss: the streak starts over)
        f["pyr_streak"] = 0
        f[f"frontier_{FAC}_wins"] = 0
    if keep:
        f["pyr_bag"] = {k: min(99, v) for k, v in list(bag.items())[:BAG_KINDS]}
    else:
        f.pop("pyr_bag", None)
    if "pyr_real_bag" in f:
        story.inventory = dict(f.pop("pyr_real_bag") or {})


# ---------------------------------------------------------------- the lobby's attendant
def start(state):
    """The attendant: Emerald's welcome, the Hex Maniac's hint for this round, then into the Pyramid."""
    game = state.game
    say = state.say if hasattr(state, "say") else state.show_dialogue
    problem = rule_problem(game)
    if problem:
        return say(problem)
    from src.states.overworld import AreaTransitionState
    from src.states.overworld.area_transition import heal_team
    f = _f(game)
    heal_team(game)
    _bag_in(game)
    f.update({"pyr_on": True, "pyr_floor": 0, "pyr_light": 0})
    game.story_manager.defeated_trainers.pop(AREA, None)   # (every Trainer waits again)
    rnd = streak(game)
    hint = data(game)["hints"][rnd % len(data(game)["hints"])]
    at = (meta(game).get("arrive") or [[4, 4]])[0]
    game.arrive_floor = (AREA, 0, list(at))
    lines = ["Attendant: Welcome to the Battle Pyramid! Your Battle Quest begins: climb all seven floors to the top.",
             f"Round {rnd + 1}. Your Bag stays with us - you'll carry the Battle Bag. Your first three Pokemon go with you.",
             "A Hex Maniac whispers: " + hint]
    game.change_state(AreaTransitionState(game, AREA, initial_message=lines))


def end(game, lines, keep):
    """Back to the lobby: your own Bag, your team healed."""
    from src.states.overworld import AreaTransitionState
    from src.states.overworld.area_transition import heal_team
    f = _f(game)
    _bag_out(game, keep)
    for k in ("pyr_on", "pyr_floor", "pyr_light"):
        f.pop(k, None)
    heal_team(game)
    area, room, (x, y) = LOBBY
    game.walk_town_pos = (area, (x, y), (0, -1))
    game.walk_town_room = (area, room)
    game.change_state(AreaTransitionState(game, area, initial_message=list(lines)))


# ---------------------------------------------------------------- the blue tiles (the map's warp_world)
def warp(state, door, to):
    i = int(to[0])
    f = _f(state.game)
    f["pyr_floor"] = i
    if i >= PEAK:
        f["pyr_light"] = "lit"
        state.recipe = dict(state.recipe, dark_radius=None, fog=False, dark=False)
        return (i, to[1], to[2], ["You made it to the top of the Battle Pyramid! The attendant is waiting."])
    f["pyr_light"] = 0
    if isinstance(getattr(state, "recipe", None), dict):
        state.recipe = dict(state.recipe, dark_radius=radius(state.game))
    return (i, to[1], to[2], [f"Floor {i + 1}"])


def radius(game, base=2):
    lit = _f(game).get("pyr_light")
    return None if lit == "lit" else base + min(LIGHT_MAX, int(lit or 0))


# ---------------------------------------------------------------- the floors' Trainers
def trainer_info(game, info):
    """A floor Trainer met: a Frontier Trainer for this round, three Pokemon, your first three only."""
    fac = info.get("facility") or {}
    if fac.get("brain"):
        return info
    from src.world import frontier
    t = frontier.next_plain(game, FAC)
    out = dict(info, name=t["name"], sprite=t["sprite"], team=list(t["team"])[:3],
               battle_options={"team_only": three(game)},
               dialogue={"intro": [f"{t['name']}: " + random.choice(TRAINER_WORDS)],
                         "player_won": ["You're strong... Here, let me tell you something."], "player_lost": ["The dark got the better of you!"]})
    out["class"] = t["class"]
    return out


def _left(game, fl):
    pool = (game.loader.area_data.get(AREA) or {}).get("trainer_pool") or []
    story = game.story_manager
    return sum(1 for i, t in enumerate(pool) if (t.get("facility") or {}).get("floor") == fl and not story.is_trainer_defeated(AREA, i))


def _exit_hint(game, fl):
    ex = (meta(game).get("exits") or [])[fl] if fl < len(meta(game).get("exits") or []) else None
    st = getattr(game, "states", {}).get("play") if isinstance(getattr(game, "states", None), dict) else None
    me = getattr(getattr(st, "run", None), "player", None)
    if not ex or not me:
        return None
    dx, dy = ex[0] - me[0], ex[1] - me[1]
    ns = "north" if dy < -2 else "south" if dy > 2 else ""
    ew = "west" if dx < -2 else "east" if dx > 2 else ""
    return "The way up is close by!" if not (ns or ew) else f"The way up is to the {ns}{'-' if ns and ew else ''}{ew} of here."


def after_battle(game, info, won):
    if info.get("brain"):
        return _brain_after(game, won)
    if not won:
        return lambda: end(game, ["Attendant: Your Battle Quest is over. Your Pokemon have been healed.",
                                  "Your Battle Bag was emptied. Please try again!"], keep=False)
    if info.get("wild"):
        return None
    f = _f(game)
    f["pyr_light"] = min(LIGHT_MAX, int(f.get("pyr_light", 0) or 0) + 1)
    fl = floor(game)
    n = _left(game, fl)
    hint = _exit_hint(game, fl) if random.random() < 0.5 else None
    return ["The floor grew a little lighter!", hint or (f"Trainers left on this floor: {n}." if n else "There are no more Trainers on this floor.")]


# ---------------------------------------------------------------- the wild Pokemon (the area's wild_world)
def wild(game, area_key, rng=random):
    from src.pokemon.data import Pokemon
    from src.world import frontier_rules
    if _making(game) >= PEAK:   # (the peak: nothing wild)
        return None
    rnd = data(game)["rounds"][streak(game) % 20]
    fl = min(_making(game), 6)
    name = rng.choice(rnd["floors"][min(fl, 4)])
    m = rnd["mons"][name]
    p = Pokemon(frontier_rules._raw(game, m["id"]), game.assets, size_mult=3.125)
    lo, hi = m["lv"]
    p.level = lo + round((hi - lo) * fl / 6)
    p.current_hp = p.get_max_hp()
    p.preset_moves, p.moves = list(m["moves"]), []
    p.ability_override = rng.choice(m["abilities"])
    return p


def wild_battle(state, battle):
    """A Pyramid wild battle: not to be caught, no Exp., your first three only; lose it and the round is over."""
    from src.world import frontier_rules
    battle.no_catch = True
    battle.facility = {"world": "battle_pyramid", "wild": True}
    battle.battle_options = dict(getattr(battle, "battle_options", None) or {}, no_xp=True, team_only=three(state.game))
    frontier_rules.rental_apply(battle, list(getattr(battle, "opponent_team", None) or []))


# ---------------------------------------------------------------- the items (the map's loot_world)
def loot(game, rng):
    d = data(game)
    if _making(game) >= PEAK:
        return []
    pool = d["item_pools"][streak(game) % len(d["item_pools"])]
    odds = d["item_odds"][min(_making(game), len(d["item_odds"]) - 1)]
    return [rng.choices(pool, weights=odds)[0] for _ in range(rng.randint(3, 5))]


# ---------------------------------------------------------------- the peak
def event(state, ev, lines, show):
    if ev.get("bp") == "top":
        return _top(state, show)
    show(lines or ["..."])


def brandon_info(game):
    from src.world import frontier
    title, sprite, _s, _g, _sym = frontier.BRAINS[FAC]
    sets = BRANDON[1 if _f(game).get(f"frontier_{FAC}_silver") else 0]
    return {"name": title, "class": "FRONTIER_BRAIN", "sprite": sprite, "is_boss_battle": True, "rewards": {"balls": 0},
            "team": [s[0] for s in sets], "held": [s[1] for s in sets], "team_moves": [list(s[2]) for s in sets],
            "team_natures": [s[3] for s in sets], "team_evs": [dict(s[4]) for s in sets], "no_xp": True, "no_prize": True,
            "battle_options": {"team_only": three(game)}, "facility": {"world": "battle_pyramid", "brain": True},
            "dialogue": {"intro": ["Brandon: Ha ha ha! You've climbed all the way up! Now show me your courage!"],
                         "player_won": ["Brandon: Splendid! Your bravery is the real thing!"],
                         "player_lost": ["Brandon: Hm! Climb again, and come back braver!"]}}


def _top(state, show):
    from src.world import frontier
    game = state.game
    if not on(game):
        show(["Attendant: This is the top of the Battle Pyramid. Please head back down to the lobby."])
        return
    if frontier.brain_next(game, FAC):
        from src.world.trainer_tower import state_say
        state_say(state, ["Attendant: Wait - someone's here to see you...", "Brandon: The Pyramid King! I've been watching you climb."],
                  lambda: state.trigger_trainer_battle(info=brandon_info(game)))
        return
    end(game, round_won(game), keep=True)


def round_won(game, brain_lines=None):
    """A round cleared (Brandon's or not): the streak goes on, Battle Points by the round."""
    from src.world import battle_points as _bp
    f = _f(game)
    n = streak(game) + 1
    f["pyr_streak"] = n
    lines = ["Attendant: Congratulations! You've conquered the Battle Pyramid!", f"Rounds won in a row: {n}."]
    if brain_lines is None:
        w = int(f.get(f"frontier_{FAC}_wins", 0) or 0) + 1
        f[f"frontier_{FAC}_wins"] = w
        f[f"frontier_{FAC}_best"] = max(int(f.get(f"frontier_{FAC}_best", 0) or 0), w)
        got = _bp.add_bp(game.story_manager, BP[n - 1] if n <= len(BP) else 15)
        lines.append(f"You earned {got} BP! You have {_bp.bp(game.story_manager)} BP.")
    else:
        lines += [l for l in brain_lines if not l.startswith("Next time it's")]
        if not f.get(f"frontier_{FAC}_gold"):
            lines.append("Next time, Brandon waits at the peak after ten rounds in a row - with his Gold team.")
    lines.append("Your Battle Bag will be kept for your next challenge.")
    return lines


def _brain_after(game, won):
    from src.world import frontier
    said = frontier.after_battle(game, FAC, won)
    if not won:
        f = _f(game)
        f["pyr_streak"] = 0
        return lambda: end(game, ["Attendant: Your Battle Quest is over. Your Pokemon have been healed.",
                                  "Your Battle Bag was emptied. Please try again!"], keep=False)
    lines = round_won(game, said)
    return lambda: end(game, lines, keep=True)
