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
course, its counter asks which course - normal or Super (frontier.py SUPER: their own streaks).

Batch 20 (12-10, Jordan: "do all as one batch"; Bulbapedia's Battle Tree page):
- the Tree's own Trainers and Pokemon sets, read from Ultra Moon (assets/data/alola_tree.json, dev/builders/import_alola_tree.py):
  weakest first, a window moving up the list as the streak grows; no two of the same Pokemon or item on a team;
- the Super courses' special Trainers (every SPECIAL_EVERY-th battle): Anabel, Colress, Cynthia, Grimsley, Kukui and Wally,
  with Dexio, Guzma and Mallow on the Moon side, Kiawe, Plumeria and Sina on the Sun side;
- scouting costs SCOUT_BP; Lillie joins the partner list once you talk to her in Kukui's lab after Episode RR;
- the receptionist's streak prizes (PRIZES), the IV judge, the entry rules (rule_problem)."""
import json
import os
import random

SCOUT_KEEP = 10
SCOUTED = "al_tree_scouted"
LAST_FOE = "al_tree_last_foe"
PARTNER = "frontier_tree_multi_partner"
# The Battle Legends as partners (their two Pokemon: the first two of their Tree teams, frontier.py).
LEGENDS = {
    "Red": {"name": "Battle Legend Red", "class": "BATTLE_LEGEND", "sprite": "red.png", "team": [25, 131],
            "held": ["LIGHT_BALL", None]},
    "Blue": {"name": "Battle Legend Blue", "class": "BATTLE_LEGEND", "sprite": "blue.png", "team": [65, 68]},
}
# Pokemon Breeder Rada: the default partner (USUM's Multi Battles; Bulbapedia's Battle Tree page, her two sets).
RADA = {"name": "Pokemon Breeder Rada", "class": "POKEMON_BREEDER", "sprite": "exdy_pokemonbreeder_f.png", "team": [689, 701],
        "held": ["BRIGHT_POWDER", "SALAC_BERRY"],
        "movesets": {"689": ["STONE-EDGE", "RAZOR-SHELL", "SHELL-SMASH", "DOUBLE-TEAM"],
                     "701": ["ACROBATICS", "HIGH-JUMP-KICK", "FEATHER-DANCE", "TAUNT"]}}
MULTI = ("tree_multi", "tree_multi_super")
# Red and Blue together at the end of a Multi streak: two each, first time and after (their Tree teams' halves).
LEGEND_PAIRS = {"Red": ([25, 131], [3, 6]), "Blue": ([65, 68], [59, 130])}
SCOUT_BP = 10
LILLIE_FLAG = "al_tree_lillie"
SPECIAL_EVERY = 2   # (USUM: every 10th of the Super course's 50 battles; ours is SUPER_WINS long - the same share)
SPECIAL_SIDE = {"Kiawe": "SUN", "Plumeria": "SUN", "Sina": "SUN", "Dexio": "MOON", "Guzma": "MOON", "Mallow": "MOON"}
TEAM_SIZE = {"tree": 3, "tree_double": 4, "tree_multi": 2}
# The receptionist's prizes for a streak (USUM: 5, 10, 20, 30, 40, 50, 100, 200 wins in a row; our streaks are a
# quarter as long - the Battle Legend at 5, not 20). The best run of any Tree format counts.
PRIZES = [(2, "MOOMOO_MILK"), (3, "PP_UP"), (5, "RARE_CANDY"), (8, "BOTTLE_CAP"), (10, "PP_MAX"), (13, "GOLD_BOTTLE_CAP"),
          (25, "LANSAT_BERRY"), (50, "STARF_BERRY")]
PRIZE_FLAG = "al_tree_prizes"
JUDGE_EGGS = 21   # (the IV judge: Eggs hatched before he looks)
# Special Pokemon: kept out of the Super courses (Bulbapedia's list; every form of them).
BANNED = {150, 151, 249, 250, 251, 382, 383, 384, 385, 386, 483, 484, 487, 489, 490, 491, 492, 493, 494, 643, 644, 646,
          647, 648, 649, 716, 717, 718, 719, 720, 721, 789, 790, 791, 792, 800, 801, 802, 807}
_DATA = None


def tree_data(game):
    """assets/data/alola_tree.json: the Tree's sets and Trainers (Ultra Moon's)."""
    global _DATA
    if _DATA is None:
        with open(os.path.join(game.assets.assets_dir, "data", "alola_tree.json"), encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


def _species(game, pid):
    """A Pokemon's species (a form's own id -> its species: the no-two-the-same rule)."""
    m = (game.loader.area_data.get("FORM_MAP") or {}).get(str(pid)) or {}
    return int(m.get("id") or pid)


def tree_team(game, sets, n):
    """n of a Trainer's sets: no two of one species or one held item. -> team, movesets, held."""
    data = tree_data(game)["sets"]
    pool = [i for i in sets if 0 <= i < len(data)]
    random.shuffle(pool)
    team, moves, held, kinds, items = [], {}, [], set(), set()
    for i in pool:
        pid, mv, item = data[i]
        if _species(game, pid) in kinds or (item and item in items) or pid in team:
            continue
        team.append(pid)
        moves[str(pid)] = list(mv)
        held.append(item)
        kinds.add(_species(game, pid))
        if item:
            items.add(item)
        if len(team) >= n:
            break
    return team, moves, held


def _info(game, t, n):
    team, moves, held = tree_team(game, t["sets"], n)
    return {"name": t["name"], "class": t["class"], "sprite": t["sprite"], "team": team, "movesets": moves, "held": held,
            "rewards": {"balls": 2}}


def specials(game):
    """The special Trainers for your side (the Sun or Moon side's three, and the six both have)."""
    from src.world import alola_version
    side = alola_version.version(game.story_manager) or "MOON"
    return [t for k, t in tree_data(game)["special"].items() if SPECIAL_SIDE.get(k, side) == side]


def tree_trainer(game, fac, n=None):
    """The Tree's next ordinary opponent (or a special Trainer in a Super course), as trainer info."""
    from src.world import frontier
    n = n or TEAM_SIZE.get(frontier.SUPER_OF.get(fac, fac), 3)
    w = frontier.wins(game, fac)
    if fac in frontier.SUPER_OF and w and (w + 1) % SPECIAL_EVERY == 0:
        info = _info(game, random.choice(specials(game)), n)
        info["is_boss_battle"] = True
        return info
    pool = tree_data(game)["trainers"]
    col = frontier.trainer_column(game, fac)   # (0-7: the window moves up the list, weakest first)
    lo = col * len(pool) // 8
    hi = min(len(pool), lo + len(pool) // 4)
    return _info(game, random.choice(pool[lo:hi] or pool), n)


def _flags(game):
    return game.story_manager.story_flags


def scouted(game):
    """Partners you can pick: Rada, Red, Blue, then the Trainers you scouted (newest first)."""
    out = [dict(RADA, key="Rada")]
    for key in ("Red", "Blue"):
        out.append(dict(LEGENDS[key], key=key))
    if _flags(game).get(LILLIE_FLAG):   # (Ultra Sun / Ultra Moon: after Episode RR, in Kukui's lab)
        lil = tree_data(game).get("lillie") or {}
        if lil:
            team, moves, held = tree_team(game, lil["sets"], 2)
            out.append({"name": lil["name"], "class": lil["class"], "sprite": lil["sprite"], "team": team,
                        "movesets": moves, "held": held, "key": "Lillie"})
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
        info = {"name": title, "class": "BATTLE_LEGEND", "sprite": LEGENDS[key]["sprite"], "team": team,
                "movesets": {str(p): moves[str(p)] for p in team if str(p) in moves}, "is_boss_battle": True,
                "rewards": {"balls": 5}}
        if 25 in team:
            info["held"] = ["LIGHT_BALL" if p == 25 else None for p in team]
        return info
    first = legend(foes[0])
    second = legend(foes[1]) if len(foes) > 1 else _info(game, random.choice(specials(game)), 2)
    first["battle_options"] = {"double": True, "partner": partner_info(game), "second_trainer": second}
    first["double"] = True
    return first


def _trainer(game, fac, groups=None):
    """A Multi Battle opponent: one of the Tree's Trainers, two Pokemon (groups: unused, kept for old callers)."""
    return tree_trainer(game, fac, 2)


def next_multi(game, fac="tree_multi"):
    """The Multi streak's next battle: two Tree Trainers (or the Battle Legends), your partner beside you."""
    from src.world import frontier
    if frontier.brain_next(game, fac):
        return _legend_battle(game, fac)
    info = _trainer(game, fac)
    info["double"] = True
    info["battle_options"] = {"double": True, "partner": partner_info(game), "second_trainer": _trainer(game, fac)}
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
    problem = rule_problem(game, fac) or frontier.rule_problem(game, fac)   # (the Tree's rules; another facility's, if a town has its counter)
    if problem:
        return _say_then(state, problem, lambda: None)
    if fac in MULTI and partner_info(game) is None:
        return _say_then(state, ["Please pick a partner first!"], lambda: None)
    if frontier.RULE_OF.get(fac) == "factory" and not picked == "factory":   # (rentals: chosen, or one swapped - frontier_rules.py;
        from src.world import frontier_rules                                   #  Slateport's Battle Tent)
        if frontier_rules.counter(state, game, fac, lambda: start(state, fac, picked="factory")):
            return
    frontier.heal(game)
    if fac in MULTI:
        info, intro = next_multi(game, fac), intro_multi(game, fac)
    else:
        info, intro = frontier.next_trainer(game, fac), frontier.intro_lines(game, fac)
    flags.pop(LAST_FOE, None)
    if frontier.SUPER_OF.get(fac, fac) in ("tree", "tree_double") and not frontier.brain_next(game, fac):   # (one you may scout if you win)
        flags[LAST_FOE] = {"name": info["name"], "class": info.get("class"), "sprite": info.get("sprite"),
                           "team": list(info.get("team") or [])[:2], "movesets": dict(info.get("movesets") or {}),
                           "held": list(info.get("held") or [])[:2]}
    battle_intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=["..."]), None)
    battle = getattr(battle_intro, "next_state", None) or battle_intro
    battle.frontier = fac
    _say_then(state, intro, lambda: game.change_state(battle_intro))


def rule_problem(game, fac):
    """Why your party can't enter this Tree format (lines), else None: three Pokemon for Single Battles, four for Double,
    two for Multi; no two of the same Pokemon or held item; the Super courses keep out the special Pokemon (Bulbapedia's
    Battle Tree page, Ultra Sun / Ultra Moon's rules)."""
    from src.world import frontier
    base = frontier.SUPER_OF.get(fac, fac)
    if base not in TEAM_SIZE:
        return None
    n = TEAM_SIZE[base]
    team = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    what = {"tree": "Single", "tree_double": "Double", "tree_multi": "Multi"}[base]
    if len(team) != n:
        return [f"{what} Battles take exactly {n} Pokemon. You have {len(team)} with you.",
                "Leave the rest in the PC - there's one right here in the lobby."]
    kinds = [_species(game, getattr(p, "id", 0)) for p in team]
    if len(set(kinds)) < len(kinds):
        return ["You can't enter two of the same Pokemon. Swap one in the PC, then come back."]
    items = [getattr(p, "held_item", None) for p in team if getattr(p, "held_item", None)]
    if len(set(items)) < len(items):
        return ["Two of your Pokemon hold the same item. Each must hold a different one (or none)."]
    if fac in frontier.SUPER_OF and any(k in BANNED for k in kinds):
        return ["The Super courses don't allow special Pokemon such as legends and mythical Pokemon.",
                "Leave them in the PC for the Super course - the normal course takes them."]
    return None


def give_prizes(game):
    """The receptionist's prizes for your best Tree streak: each one once. Returns lines."""
    from src.world import frontier
    flags = _flags(game)
    best = max(frontier.best(game, f) for f in frontier.TREE)
    got = set(flags.get(PRIZE_FLAG) or [])
    lines = []
    for need, item in PRIZES:
        if best >= need and item not in got:
            if game.story_manager.add_item(item, 1):
                got.add(item)
                lines.append(f"For a streak of {need} wins: a {item.replace('_', ' ').title()}!")
    flags[PRIZE_FLAG] = sorted(got)
    nxt = next((need for need, item in PRIZES if item not in got), None)
    if not lines:
        lines.append(f"Your best streak is {best}. " + (f"Reach {nxt} wins in a row for your next prize!" if nxt
                                                          else "You've earned every prize - wonderful!"))
    elif nxt:
        lines.append(f"Reach {nxt} wins in a row for the next one!")
    return lines


def eggs_hatched(game):
    return int(_flags(game).get("eggs_hatched", 0) or 0)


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
            from src.world import battle_points as _bp
            if yes and _bp.bp(game.story_manager) < SCOUT_BP:
                say = [f"Scouting takes {SCOUT_BP} BP. You have {_bp.bp(game.story_manager)} BP."]
            elif yes:
                _bp.add_bp(game.story_manager, -SCOUT_BP)
                scout(game, foe)
                say = [f"{foe['name']} was scouted for {SCOUT_BP} BP! Pick them as your partner at the Multi Battle counter."]
            else:
                say = [f"{foe['name']}: Maybe next time, then."]
            from src.states.overworld.common import _say_then
            _say_then(back, say, lambda: None)
        game.change_state(PickListState(game, back, f"SCOUT {foe['name'].upper()}? ({SCOUT_BP} BP)",
                                        [("Yes, scout them", True), ("No thanks", False)], chose))
    return ask


def scout(game, foe):
    """Add a Trainer to the scouted list (the newest SCOUT_KEEP kept)."""
    flags = _flags(game)
    got = [t for t in (flags.get(SCOUTED) or []) if t.get("name") != foe["name"]]
    keep = {k: foe[k] for k in ("name", "class", "sprite", "team") if k in foe}
    team = keep.get("team") or []
    if foe.get("movesets"):
        keep["movesets"] = {str(p): foe["movesets"][str(p)] for p in team if str(p) in foe["movesets"]}
    if foe.get("held"):
        keep["held"] = list(foe["held"])[:len(team)]
    got.append(keep)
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
    from src.states.overworld.common import _say_then
    if ev.get("pc"):   # (the lobby's Pokemon Center Lady: a heal, then the PC - three, four or two Pokemon for each format)
        from src.states.systems.pc import PCState
        from src.world import frontier as _fr
        _fr.heal(game)
        return _say_then(state, list(lines or []) or ["(You booted up the PC.)"], lambda: game.change_state(PCState(game, state)))
    if ev.get("prizes"):   # (the receptionist: Moomoo Milk ... Starf Berry for a streak)
        return show(list(lines or []) + give_prizes(game))
    if ev.get("judge"):   # (USUM's IV judge: he won't judge until you've hatched JUDGE_EGGS Eggs)
        if eggs_hatched(game) < JUDGE_EGGS:
            return show(["Ace Trainer: Judge your Pokemon's potential? Hmph. Hatch some Eggs first - "
                         f"{JUDGE_EGGS} of them. You've hatched {eggs_hatched(game)}."])
        from src.states.overworld.common import judge_lines
        return show(["Ace Trainer: You've hatched plenty of Eggs. Fine - let me see your lead Pokemon."] + judge_lines(game))
    if ev.get("lillie"):   # (Kukui's lab, after Episode RR: Lillie joins the Tree's partner list)
        _flags(game)[LILLIE_FLAG] = True
        return show(list(lines or []))
    if not ev.get("multi"):
        return show(list(lines or []) or ["..."])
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
