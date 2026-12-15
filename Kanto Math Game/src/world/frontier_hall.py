"""Sinnoh's Battle Hall by Platinum's rules (Sinnoh G9-2, 12-14; Bulbapedia's "Battle Hall" page).

- You enter ONE Pokemon, Lv 30 or over, and battle one on one with it. Enter a different Pokemon and the streak starts over.
- Before each battle you pick a type (Gen IV's 17). The foe is a Pokemon of that type. Each type starts at Rank 1 and goes up
  a Rank each time you beat it, to Rank 10; a type beaten at Rank 10 can't be picked again.
- The foe's level, Platinum's formula: min(yours, ceil(yours - 3*sqrt(yours) + others/2 + (rank - 1) * sqrt(yours)/5)),
  where "others" counts the other types at Rank 2 or more. So early foes are well below you.
- Hall Matron Argenta: a Pokemon from your Pokemon's base-stat band (339 or less, 340-439, 440-499, 500 or more) at your
  Pokemon's level; the Gold Print battle, always one of 500 or more.
- Our streaks are the Frontier's own here (frontier.py: 5, then 10), not Platinum's 50 and 170 (Jordan 11-14).
The flags: frontier_shall_mon (the species entered), frontier_shall_ranks {type: rank}, frontier_shall_type (the pick)."""
import math
import random

FAC = "shall"
MIN_LEVEL = 30
MAX_RANK = 10
TYPES = ["NORMAL", "FIRE", "WATER", "ELECTRIC", "GRASS", "ICE", "FIGHTING", "POISON", "GROUND", "FLYING", "PSYCHIC",
         "BUG", "ROCK", "GHOST", "DRAGON", "DARK", "STEEL"]
BANDS = (339, 439, 499)          # base-stat totals: up to 339, 340-439, 440-499, 500 and over
LEGENDS = {144, 145, 146, 150, 151, 243, 244, 245, 249, 250, 251, 377, 378, 379, 380, 381, 382, 383, 384, 385, 386,
           480, 481, 482, 483, 484, 485, 486, 487, 488, 489, 490, 491, 492, 493}


def _f(game):
    return game.story_manager.story_flags


def ranks(game):
    return dict(_f(game).get("frontier_shall_ranks") or {})


def rank(game, t):
    return int(ranks(game).get(t, 1))


def entrant(game):
    """Your entered Pokemon in the team (the first of the entered species at Lv 30+), or None."""
    pid = _f(game).get("frontier_shall_mon")
    for i, p in enumerate(game.story_manager.player_team):
        if p and p.id == pid and (p.level or 0) >= MIN_LEVEL:
            return i, p
    return None


def foe_level(player_level, t_rank, others):
    p = int(player_level)
    lv = math.ceil(p - 3 * math.sqrt(p) + others / 2 + (t_rank - 1) * math.sqrt(p) / 5)
    return max(1, min(p, lv))


def level_for(game, t):
    e = entrant(game)
    others = sum(1 for k, v in ranks(game).items() if k != t and int(v) >= 2)
    return foe_level(e[1].level if e else 50, rank(game, t), others)


def _info(game, pid):
    return game.assets.movesets.get(str(pid)) or {}


def bst(game, pid):
    return sum((_info(game, pid).get("stats") or {}).values())


def band(total):
    return sum(1 for b in BANDS if total > b)


def pool(game, t):
    """Pokemon of that type (Gen I-IV, no legends): the Frontier's own Gen IV picks first, any of the type if none."""
    from src.world import frontier
    groups = (frontier.data4(game).get("groups") or {})
    picks = {int(i) for g in groups.values() for i in g}
    of_type = [i for i in range(1, 494) if i not in LEGENDS and t in [str(x).upper() for x in _info(game, i).get("types", [])]]
    return [i for i in of_type if i in picks] or of_type


def open_types(game):
    return [t for t in TYPES if rank(game, t) <= MAX_RANK and not ranks(game).get(t + "_done")]


def win(game, t):
    r = ranks(game)
    if int(r.get(t, 1)) >= MAX_RANK:
        r[t + "_done"] = True
    else:
        r[t] = int(r.get(t, 1)) + 1
    _f(game)["frontier_shall_ranks"] = r


def reset(game):
    for k in ("ranks", "type"):
        _f(game).pop(f"frontier_shall_{k}", None)


def argenta_team(game, rng=random):
    """Hall Matron Argenta: one Pokemon of your Pokemon's base-stat band (500+ for the Gold Print), at your level."""
    from src.world import frontier
    e = entrant(game)
    mine = band(bst(game, e[1].id)) if e else 3
    if _f(game).get("frontier_shall_silver"):
        mine = 3
    choices = [i for i in range(1, 494) if i not in LEGENDS and _info(game, i).get("stats") and band(bst(game, i)) == mine
               and (_info(game, i).get("evolution") is None or mine == 3)]
    return [rng.choice(choices or [445])]


# ---------------------------------------------------------------- the counter, before each battle
def counter(state, game, then):
    """Enter a Pokemon (a new streak, or a new one), then pick the type to battle. Always asks; then() goes on."""
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import frontier
    flags = _f(game)

    def pick_type():
        if frontier.brain_next(game, FAC):
            flags["frontier_shall_type"] = None
            return then()
        rows = [(f"{t.title()}  (Rank {rank(game, t)}, Lv {level_for(game, t)})", t) for t in open_types(game)]
        if not rows:   # (every type beaten at Rank 10: the grid starts again)
            reset(game)
            rows = [(f"{t.title()}  (Rank 1, Lv {level_for(game, t)})", t) for t in TYPES]

        def chose(t):
            if t is None:
                return
            flags["frontier_shall_type"] = t
            then()
        game.change_state(PickListState(game, game.current_state, "BATTLE WHICH TYPE?", rows, chose))

    if entrant(game) and (frontier.wins(game, FAC) > 0 or flags.get("frontier_shall_ranks")):
        return _say_then(state, ["Which type would you like to battle next?"], pick_type) or True
    team = [(i, p) for i, p in enumerate(game.story_manager.player_team) if p and (p.level or 0) >= MIN_LEVEL]
    if not team:
        _say_then(state, [f"In the Battle Hall, one Pokemon battles alone. It must be Lv {MIN_LEVEL} or over!"], lambda: None)
        return True

    def entered(pid):
        if pid is None:
            return
        if flags.get("frontier_shall_mon") not in (None, pid):
            flags[f"frontier_{FAC}_wins"] = 0
            reset(game)
            words = ["That's a different Pokemon from last time, so your streak starts over."]
        else:
            words = []
        flags["frontier_shall_mon"] = pid
        _say_then(game.current_state, words + ["Now choose a type. Beat a type to raise its Rank - and its Pokemon's level!"], pick_type)
    rows = [(f"{p.display_name.title()}  Lv {p.level}", p.id) for _, p in team]
    _say_then(state, ["Welcome to the Battle Hall! Here one Pokemon battles alone, one on one.",
                      "Enter the Pokemon you'll battle with."],
              lambda: game.change_state(PickListState(game, game.current_state, "ENTER WHICH POKEMON?", rows, entered)))
    return True


# ---------------------------------------------------------------- the battle itself
def apply(b):
    """(frontier_rules.rental_apply) only your entered Pokemon battles."""
    i = (getattr(b, "battle_options", None) or {}).get("hall_mon")
    if i is None:
        return False
    story = b.game.story_manager
    b._rental_saved = story.player_team
    story.player_team = [story.player_team[i]]
    return True


def next_trainer(game, info):
    from src.world import frontier
    e = entrant(game)
    opts = dict(info.get("battle_options") or {}, hall_mon=e[0] if e else 0, no_switch="In the Battle Hall, one Pokemon battles alone!")
    if frontier.brain_next(game, FAC):
        info["team"] = argenta_team(game)
        info["levels"] = [e[1].level if e else 50]
        info.pop("movesets", None)
    else:
        t = _f(game).get("frontier_shall_type") or "NORMAL"
        info["team"] = [random.choice(pool(game, t) or [143])]
        info["levels"] = [level_for(game, t)]
        info.pop("movesets", None)
    info["battle_options"] = opts
    return info


def after_battle(game, won):
    from src.world import frontier
    t = _f(game).pop("frontier_shall_type", None)
    if won and t and frontier.wins(game, FAC) > 0:
        win(game, t)
        return [f"{t.title()} is now Rank {rank(game, t)}." if not ranks(game).get(t + "_done") else f"{t.title()} is cleared at Rank 10!"]
    if not won or frontier.wins(game, FAC) == 0:
        reset(game)
    return []
