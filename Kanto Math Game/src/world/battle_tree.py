"""Alola's Battle Tree from the walked map (Ultra Sun / Ultra Moon; Alola batches 14b and 18c).

The counters' streaks are src/world/frontier.py's ("tree" Single Battles, "tree_double" Double Battles, "tree_multi" Multi
Battles). A town has no route menu, so its FRONTIER counters start here: start(state, fac) - healed first, no whiting
out, BP for each win, the Battle Legends at the end of the streak.

The Multi Battles (batch 18c): you and a partner against two Trainers, two Pokemon each (a tag battle in
src/states/battle_double.py: "partner" + "second_trainer"). The partner is picked from your scouted Trainers:
- Red and Blue from the start (you met them as Champion);
- after a Single or Double Battle win on the Tree, the Trainer you beat may be scouted (asked here, back on the map);
  the newest SCOUT_KEEP are kept (story flag "al_tree_scouted").
The streak is the Tree's (5 to the Battle Legends, 10 after that; BP for each win); at its end Red and Blue battle you
together - with Red or Blue as your partner, the other Legend comes with one of the Tree's strongest Trainers.
The map's Multi counter: event {"world": "battle_tree", "multi": true}.

Batch 19 (Ultra Sun / Ultra Moon): Pokemon Breeder Rada, the Tree's own Multi partner (her Barbaracle and Hawlucha, the
first two sets of the Tree's list), heads the partner list; and once a format's Battle Legend has fallen in its normal
course, its counter asks which course - normal or Super (frontier.py SUPER: their own streaks)."""
import random

SCOUT_KEEP = 10
SCOUTED = "al_tree_scouted"
LAST_FOE = "al_tree_last_foe"
PARTNER = "frontier_tree_multi_partner"
# The Battle Legends as partners (their two Pokemon: the first two of their Tree teams, frontier.py).
LEGENDS = {
    "Red": {"name": "Battle Legend Red", "class": "PKMN_TRAINER", "sprite": "red.png", "team": [25, 131],
            "held": ["LIGHT_BALL", None]},
    "Blue": {"name": "Battle Legend Blue", "class": "PKMN_TRAINER", "sprite": "blue.png", "team": [65, 68]},
}
# Pokemon Breeder Rada: the default partner (USUM's Multi Battles; Bulbapedia's Battle Tree page, her two sets).
RADA = {"name": "Pokemon Breeder Rada", "class": "POKEMON_BREEDER", "sprite": "exdy_pokemonbreeder_f.png", "team": [689, 701],
        "held": ["BRIGHT_POWDER", "SALAC_BERRY"],
        "movesets": {"689": ["STONE-EDGE", "RAZOR-SHELL", "SHELL-SMASH", "DOUBLE-TEAM"],
                     "701": ["ACROBATICS", "HIGH-JUMP-KICK", "FEATHER-DANCE", "TAUNT"]}}
MULTI = ("tree_multi", "tree_multi_super")
# Red and Blue together at the end of a Multi streak: two each, first time and after (their Tree teams' halves).
LEGEND_PAIRS = {"Red": ([25, 131], [3, 6]), "Blue": ([65, 68], [59, 130])}


def _flags(game):
    return game.story_manager.story_flags


def scouted(game):
    """Partners you can pick: Rada, Red, Blue, then the Trainers you scouted (newest first)."""
    out = [dict(RADA, key="Rada")]
    for key in ("Red", "Blue"):
        out.append(dict(LEGENDS[key], key=key))
    for t in reversed(list(_flags(game).get(SCOUTED) or [])):
        if isinstance(t, dict) and t.get("team"):
            out.append(dict(t, key=t.get("name")))
    return out


def partner_info(game):
    """The partner picked at the Multi counter, as a trainer."""
    got = _flags(game).get(PARTNER) or {}
    for t in scouted(game):
        if t.get("key") == got.get("key"):
            return {k: v for k, v in t.items() if k != "key"}
    return None


def _legend_battle(game, fac):
    """Red and Blue together (or, when one is your partner, the other with a strong Tree Trainer)."""
    from src.world import frontier
    flags = _flags(game)
    gold = 1 if flags.get(f"frontier_{fac}_silver") or fac in frontier.SUPER_OF else 0   # (a Super course: the second teams)
    mate = (flags.get(PARTNER) or {}).get("key")
    foes = [k for k in ("Red", "Blue") if k != mate]

    def legend(key):
        title, _sp, _a, _b, _s = frontier.BRAINS["tree" if key == "Red" else "tree_double"]
        team = list(LEGEND_PAIRS[key][gold])
        moves = frontier.BRAIN_MOVES["tree" if key == "Red" else "tree_double"][0]
        info = {"name": title, "class": "FRONTIER_BRAIN", "sprite": LEGENDS[key]["sprite"], "team": team,
                "movesets": {str(p): moves[str(p)] for p in team if str(p) in moves}, "is_boss_battle": True,
                "rewards": {"balls": 5}}
        if 25 in team:
            info["held"] = ["LIGHT_BALL" if p == 25 else None for p in team]
        return info
    first = legend(foes[0])
    second = legend(foes[1]) if len(foes) > 1 else _trainer(game, fac, [3])
    first["battle_options"] = {"double": True, "partner": partner_info(game), "second_trainer": second}
    first["double"] = True
    return first


def _trainer(game, fac, groups):
    from src.world import frontier
    col = frontier.trainer_column(game, fac)
    pool = frontier.data(game)["trainers"]
    t = random.choice([x for x in pool if col in x["cols"]] or pool)
    cls = t["class"].rstrip("♂♀")
    return {"name": f"{cls} {t['name']}", "class": cls.upper().replace(" ", "_").replace("É", "E").replace("é", "E"),
            "sprite": t["sprite"], "team": frontier._team(game, groups, 2)}


def next_multi(game, fac="tree_multi"):
    """The Multi streak's next battle: two Tree Trainers (or the Battle Legends), your partner beside you."""
    from src.world import frontier
    if frontier.brain_next(game, fac):
        return _legend_battle(game, fac)
    groups = frontier._groups(game, fac)
    info = _trainer(game, fac, groups)
    info["double"] = True
    info["battle_options"] = {"double": True, "partner": partner_info(game), "second_trainer": _trainer(game, fac, groups)}
    return info


def intro_multi(game, fac="tree_multi"):
    from src.world import frontier
    w, g = frontier.wins(game, fac), frontier.goal(game, fac)
    if frontier.brain_next(game, fac):
        return [f"{w} wins in a row! The Battle Legends are waiting at the top of the Tree - together!"]
    if w == 0:
        return [f"Welcome to the {'Super ' if fac in frontier.SUPER_OF else ''}Multi Battles! You and your partner take on two Trainers at once. Win {g} in a row and the "
                "Battle Legends will battle you.", "Your team will be healed before every battle. Good luck!"]
    return [f"Your streak: {w} win{'s' if w != 1 else ''}. Battle {w + 1} of {g}. Your team has been healed. Good luck!"]


def _course(game, fac, then):
    """Normal or Super (once the Super course is open): a pick, then then(facility)."""
    from src.world import frontier
    from src.states.systems.pick_list import PickListState
    sup = frontier.SUPER[fac]
    rows = [(f"Normal course ({frontier.wins(game, fac)} win streak)", fac),
            (f"Super course ({frontier.wins(game, sup)} win streak)", sup)]
    back = game.current_state
    game.change_state(PickListState(game, back, "WHICH COURSE?", rows,
                                    lambda pick: then(pick) if pick else None))


def start(state, fac, picked=False):
    """A counter's streak: its next battle, from a walked town (or the town menu)."""
    from src.world import frontier
    from src.states.overworld.common import _say_then, _start_event_battle
    game = state.game
    flags = _flags(game)
    if not picked and frontier.super_open(game, fac):   # (batch 19: the Super course is open - which one?)
        return _course(game, fac, lambda f: start(state, f, picked=True))
    able = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    problem = frontier.rule_problem(game, fac)   # (another facility's entry rule, if a town has its counter)
    if problem:
        return _say_then(state, problem, lambda: None)
    if fac in frontier.DOUBLES and len(able) < 2:
        return _say_then(state, ["Double Battles take at least two Pokemon. Bring more, then come back."], lambda: None)
    if fac in MULTI and partner_info(game) is None:
        return _say_then(state, ["Please pick a partner first!"], lambda: None)
    frontier.heal(game)
    if fac in MULTI:
        info, intro = next_multi(game, fac), intro_multi(game, fac)
    else:
        info, intro = frontier.next_trainer(game, fac), frontier.intro_lines(game, fac)
    flags.pop(LAST_FOE, None)
    if frontier.SUPER_OF.get(fac, fac) in ("tree", "tree_double") and not frontier.brain_next(game, fac):   # (one you may scout if you win)
        flags[LAST_FOE] = {"name": info["name"], "class": info.get("class"), "sprite": info.get("sprite"),
                           "team": list(info.get("team") or [])[:2]}
    battle_intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=["..."]), None)
    battle = getattr(battle_intro, "next_state", None) or battle_intro
    battle.frontier = fac
    _say_then(state, intro, lambda: game.change_state(battle_intro))


def scout_then(game, fac, won, back):
    """After a Tree battle (src/states/battle.py): a beaten Trainer of the Single or Double Battles asks to be scouted.
    Returns a function that asks (a Yes / No pick, then back to `back`), or None."""
    from src.world import frontier
    flags = _flags(game)
    foe = flags.pop(LAST_FOE, None)
    if not won or frontier.SUPER_OF.get(fac, fac) not in ("tree", "tree_double") or not foe or not foe.get("team"):
        return None
    if any(t.get("name") == foe["name"] for t in flags.get(SCOUTED) or []):
        return None

    def ask():
        from src.states.systems.pick_list import PickListState

        def chose(yes):
            if yes:
                scout(game, foe)
                say = [f"{foe['name']} was scouted! Pick them as your partner at the Multi Battle counter."]
            else:
                say = [f"{foe['name']}: Maybe next time, then."]
            from src.states.overworld.common import _say_then
            _say_then(back, say, lambda: None)
        game.change_state(PickListState(game, back, f"SCOUT {foe['name'].upper()}?",
                                        [("Yes, scout them", True), ("No thanks", False)], chose))
    return ask


def scout(game, foe):
    """Add a Trainer to the scouted list (the newest SCOUT_KEEP kept)."""
    flags = _flags(game)
    got = [t for t in (flags.get(SCOUTED) or []) if t.get("name") != foe["name"]]
    got.append({k: foe[k] for k in ("name", "class", "sprite", "team") if k in foe})
    flags[SCOUTED] = got[-SCOUT_KEEP:]


def condition(story, arg):
    return False


def _name(game, pid):
    try:
        return game.loader.fetch_specific(int(pid)).get("name", str(pid)).title()
    except Exception:
        return str(pid)


def event(state, ev, lines, show):
    """{"world": "battle_tree", "multi": true}: the Multi Battle counter - pick a scouted partner, then the streak."""
    game = state.game
    if not ev.get("multi"):
        return show(list(lines or []) or ["..."])
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    rows = [(f"{t['name']}: {' & '.join(_name(game, p) for p in t['team'][:2])}", t["key"]) for t in scouted(game)]
    said = list(lines or []) + ["Welcome to the Multi Battles! You and a partner take on two Trainers at once.",
                                "Who will you team up with? Rada is always ready - beat Trainers in the Single or Double Battles "
                                "to scout more partners."]

    def chose(key):
        if key is None:
            return show(["Please come back when you're ready."])
        _flags(game)[PARTNER] = {"key": key}
        mate = partner_info(game)
        _say_then(state, [f"{mate['name']}: Let's do this together!"], lambda: start(state, "tree_multi"))
    _say_then(state, said, lambda: game.change_state(PickListState(game, state, "PICK A PARTNER", rows, chose)))
