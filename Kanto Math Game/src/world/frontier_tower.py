"""Sinnoh's Battle Tower, its other two rooms (Sinnoh G9-5, 12-14; Bulbapedia's "Battle Tower (Generation IV)" and the
Stat Trainers' pages).

- The Tower attendant asks which room: Single (the streak to Tower Tycoon Palmer, as before), Double or Multi.
- Double Battle Room: four Pokemon a side, two at a time; Platinum's own Tower Trainers and Pokemon (frontier_gen4.json).
- Multi Battle Room: you and a partner against two Trainers, two Pokemon each. The partners are Platinum's five Stat
  Trainers - Cheryl (HP), Mira (Sp. Atk), Riley (Attack), Marley (Speed), Buck (Defense) - each bringing two of their own
  Tower Pokemon, with Platinum's moves and items (assets/data/sinnoh_tower_partners.json).
- As in Platinum, Palmer battles only in the Single room: Double and Multi are endless streaks, the best kept, BP for each
  win (frontier.ENDLESS, as Hoenn's Double and Multi rooms).
- OURS: all five partners are there from the start (HGSS's way; Platinum has only the ones you met on your journey).
Flags: frontier_stower_double_*, frontier_stower_multi_* (the streaks), frontier_stower_partner (the partner's key)."""
import json
import os
import random

ROOMS = ("stower", "stower_double", "stower_multi")
PARTNERS = [("cheryl", "Cheryl", "HP"), ("mira", "Mira", "Sp. Atk"), ("riley", "Riley", "Attack"),
            ("marley", "Marley", "Speed"), ("buck", "Buck", "Defense")]
_DATA = None
FACTORY_LEVEL = 50


def _f(game):
    return game.story_manager.story_flags


def partner_sets(game):
    global _DATA
    if _DATA is None:
        with open(os.path.join(game.assets.assets_dir, "data", "sinnoh_tower_partners.json"), encoding="utf-8") as f:
            _DATA = json.load(f)["partners"]
    return _DATA


def partner(game):
    key = _f(game).get("frontier_stower_partner") or "cheryl"
    return next((p for p in PARTNERS if p[0] == key), PARTNERS[0])


def partner_info(game, rng=random):
    """The partner as a trainer: two of their Tower Pokemon (two different kinds), with Platinum's moves and items."""
    key, name, _stat = partner(game)
    sets = list(partner_sets(game)[key])
    rng.shuffle(sets)
    picked = []
    for s in sets:
        if s[0] not in [x[0] for x in picked]:
            picked.append(s)
        if len(picked) == 2:
            break
    return {"name": name, "class": "PKMN_TRAINER", "sprite": f"{key}.png", "team": [s[0] for s in picked],
            "team_items": [s[1] for s in picked], "team_moves": [list(s[2]) for s in picked]}


def _trainer(game, fac, n):
    from src.world import frontier
    w = frontier.wins(game, fac)
    pool = frontier.data4(game)["trainers"]
    col = min(7, w // 3)
    t = random.choice([t for t in pool if col in t["cols"]] or pool)
    cls = t["class"].rstrip("♂♀")
    return {"name": f"{cls} {t['name']}", "class": cls.upper().replace(" ", "_").replace("É", "E").replace("é", "E"),
            "sprite": t["sprite"], "team": frontier._team(game, [2, 3] if w < 10 else [3], n, fac=fac)}


def next_trainer(game, fac):
    """(frontier.next_trainer) the Double / Multi rooms' next battle."""
    if fac == "stower_double":
        info = _trainer(game, fac, 4)
        info["double"] = True
        return info
    if fac in ("sfactory_double", "sfactory_double_open"):   # (G9-6: the Factory's Double Battles - rentals, Lv 50 (the Open
        from src.world import frontier, frontier_rules         #  Level: Lv 100, its strongest sets), the beaten team kept for a swap)
        lv = frontier.SINNOH_FACTORY_OPEN if fac.endswith("_open") else FACTORY_LEVEL
        info = _trainer(game, fac, 3)
        if fac.endswith("_open"):
            info["team"] = frontier._team(game, frontier._groups(game, fac), 3, fac=fac)
        info["double"] = True
        info["levels"] = [lv] * 3
        info["battle_options"] = dict(frontier.RULES["factory"], double=True, flat_level=lv,
                                      rental=frontier_rules.rentals(game, fac))
        _f(game)[f"frontier_{fac}_foe_next"] = list(info["team"])
        return info
    info = _trainer(game, fac, 2)
    info["double"] = True
    info["battle_options"] = {"double": True, "partner": partner_info(game), "second_trainer": _trainer(game, fac, 2)}
    return info


def rule_problem(game, fac):
    team = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False) and p.current_hp > 0]
    if fac == "stower_double" and len(team) < 2:
        return ["Double Battles take at least two Pokemon that can battle. Heal your team or bring more, then come back."]
    return None


# ---------------------------------------------------------------- the Factory's attendant (G9-6): Single or Double
def factory_counter(state, game, then, rest):
    """Single (the streak to Thorton: rest() - the usual rental counter) or Double Battles (their own streak), then Level 50
    or Open Level (Lv 100, its own streak - leftovers (d), 12-14), as Platinum's attendant asks."""
    from src.states.systems.pick_list import PickListState
    from src.world import frontier

    def row(fac, label):
        w = frontier.wins(game, fac)
        return (f"{label}{f' - {w} win streak' if w else ''}", fac)

    def level(fac):
        if fac is None:
            return
        if fac == "sfactory":
            return rest() or then()
        return state.action_frontier({"facility": fac})

    def chose(kind):
        if kind is None:
            return
        base = "sfactory" if kind == "single" else "sfactory_double"
        game.change_state(PickListState(game, game.current_state, "WHICH LEVEL?",
                                        [row(base, "Level 50"), row(base + "_open", "Open Level - Lv 100")], level))
    rows = [("Single Battles", "single"), ("Double Battles", "double")]
    game.change_state(PickListState(game, game.current_state, "WHICH BATTLES?", rows, chose))
    return True


# ---------------------------------------------------------------- the attendant
def counter(state, game, then):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import frontier
    go = game.change_state

    def room_row(fac, label):
        w = frontier.wins(game, fac)
        return (f"{label}{f' - {w} win streak' if w else ''}", fac)

    def chose(fac):
        if fac is None:
            return
        if fac == "stower":
            return then()
        if fac == "stower_double":
            return state.action_frontier({"facility": "stower_double"})
        rows = [(f"{name} - {stat}", key) for key, name, stat in PARTNERS]
        go(PickListState(game, game.current_state, "WHICH PARTNER?", rows, partnered))

    def partnered(key):
        if key is None:
            return
        _f(game)["frontier_stower_partner"] = key
        name = partner(game)[1]
        _say_then(game.current_state, [f"{name}: Let's team up! I'll do my best!"],
                  lambda: state.action_frontier({"facility": "stower_multi"}))

    rows = [room_row("stower", "Single Battle Room"), room_row("stower_double", "Double Battle Room"),
            room_row("stower_multi", "Multi Battle Room")]
    go(PickListState(game, game.current_state, "WHICH BATTLE ROOM?", rows, chose))
    return True
