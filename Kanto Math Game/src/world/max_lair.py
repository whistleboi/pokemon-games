"""The Crown Tundra's Dynamax Adventure: the Max Lair (Galar, 12-07; Jordan: "I want the run with the path map and ai
partners and swapping as in the game, with the helpers on different paths").

A run, as in Sword / Shield:
  - at the desk you pick one of three rental Pokemon; three computer partners join, each with a rental of their own;
  - the den is a path map: rows of Dynamax Pokemon (you see their types, not who they are) branching up to a legend at
    the top. At each fork the partners say which way they'd go (each by its own Pokemon's moves and types, and they
    don't all agree), and you choose;
  - some spots hold something on the way: berries (everyone heals), a scientist (a new rental, if you like), a
    backpacker (an item for your Pokemon to hold);
  - each Dynamax battle is a Max Raid with the three partners (battle.py's raid_allies), your rental alone on your side;
    the run's four knockouts are shared by all four of you (battle option "raid_kos": a Pokemon knocked out is back at
    once while any are left; the fourth ends the run);
  - after each win the Pokemon is caught, and you may swap your rental for it (else a partner may take it);
  - the last battle is a legend (Gen 1-7 legends and the Ultra Beasts, the game's own list); at the end, won or lost,
    you keep one Pokemon caught on the run.

The Pokemon, their levels (65, the legends 70) and moves are Shield's own table (assets/data/galar_max_lair.json, read by
kanto_handoff/galar_rom_tools/swmaxlair.py). Nothing on the run gains Exp. (rentals stay as lent).

Map side: the desk is the event {"world": "max_lair", "desk": True} (Galar puts it in MAX_LAIR).
A run is kept in story.__dict__["max_lair_run"] (never saved: your own team is only away while a battle is on).

    event(state, ev, lines, show)      the desk (opens src/states/max_lair.py)
    new_run(game, spot, seed=None)     a run's rentals, partners and map
    options(run) / votes(game, run)    the next spots and the partners' picks
    after_battle(game, info, won)      battle.py's facility hook
"""
import json
import os
import random

AREA = "MAX_LAIR"
# (Galar's story flags: the first run done, Legendary Clue 3 done, Clue? - "They Came From The Ultra Beyond!" - done)
ADVENTURE1, CLUE3, CLUE4 = "gl_ct_adventure1", "gl_ct_clue3", "gl_ct_clue4"
ULTRA = {793, 794, 795, 796, 797, 798, 799, 800, 805, 806}   # (the Ultra Beasts and Necrozma)
NECROZMA, POIPOLE = 800, 803
SAVED, UBS, ORE = "max_lair_saved", "max_lair_ultra_beasts", "DYNITE_ORE"
TIP_COST = 5
# The Dynite Ore trader's goods, as in the game (Bulbapedia's Max Lair page), those we have: (item, ore)
TRADES = (("EXP_CANDY_L", 1), ("EXP_CANDY_XL", 3), ("HP_UP", 2), ("PROTEIN", 2), ("IRON", 2), ("CALCIUM", 2),
          ("ZINC", 2), ("CARBOS", 2), ("PREMIER_BALL", 1), ("ABILITY_CAPSULE", 50), ("BEAST_BALL", 150),
          ("ABILITY_PATCH", 200))
# Peony's daily battle in the foyer (after "They Came From The Ultra Beyond!"; his team as Bulbapedia gives it)
PEONY_TEAM = ((863, 74, ["U-TURN", "IRON-HEAD", "SEED-BOMB", "THROAT-CHOP"]),
              (437, 73, ["EXTRASENSORY", "FLASH-CANNON", "CALM-MIND", "SHADOW-BALL"]),
              (212, 73, ["X-SCISSOR", "BULLET-PUNCH", "WING-ATTACK", "DOUBLE-HIT"]),
              (306, 74, ["BODY-PRESS", "STONE-EDGE", "CRUNCH", "IRON-HEAD"]),
              (879, 74, ["HIGH-HORSEPOWER", "HEAVY-SLAM", "PLAY-ROUGH", "SUPERPOWER"]))
PEONY_DAY = "max_lair_peony_day"
KOS = 4
ROWS = (2, 3, 2)                       # (no den file only - the battles before the legend: one per row on any path, 3 + the legend = 4;
                                       #  Shield's own dens are 2, 4, 4 then the legend: den_rows)
EDGES = ({0: [0, 1], 1: [1, 2]},       # (row 0 -> row 1)
         {0: [0], 1: [0, 1], 2: [1]},  # (row 1 -> row 2)
         {0: [0], 1: [0]})             # (row 2 -> the legend)
EXTRA_CHANCE = 0.4
EXTRAS = ("berry", "scientist", "backpacker")
HELD = ("LEFTOVERS", "SITRUS_BERRY", "EXPERT_BELT", "FOCUS_SASH", "LIFE_ORB", "SHELL_BELL", "WIDE_LENS", "QUICK_CLAW",
        "CHOICE_SPECS")
SHINY = 300                            # (1 in 300 on a run, as in the game)
RENTAL_SIZE, PARTNER_SIZE, BOSS_SIZE = 2.5, 3.125, 2.0
_CACHE = {}


# ---------------------------------------------------------------- the game's table
def data(game):
    if "data" not in _CACHE:
        path = os.path.join(getattr(game.assets, "assets_dir", None) or "assets", "data", "galar_max_lair.json")
        try:
            _CACHE["data"] = json.load(open(path, encoding="utf-8"))
        except (OSError, ValueError):
            _CACHE["data"] = {"pool": [], "legends": []}
    return _CACHE["data"]


def dens(game):
    """Shield's three dens (assets/data/galar_max_lair_maps.json, kanto_handoff/galar_rom_tools/swmaxlair_maps.py; 12-09): each
    a painting (assets/graphics/sprites/max_lair/<bg>) and its spots - start, Pokemon, forks walked through, the legend."""
    if "dens" not in _CACHE:
        path = os.path.join(getattr(game.assets, "assets_dir", None) or "assets", "data", "galar_max_lair_maps.json")
        try:
            _CACHE["dens"] = json.load(open(path, encoding="utf-8")).get("maps") or []
        except (OSError, ValueError):
            _CACHE["dens"] = []
    return _CACHE["dens"]


WALKED = ("transit", "way")   # (a den's nodes the group walks through: forks and the path's bends)


def den_rows(den):
    """A den's Pokemon in rows, as the run walks them: [[(spot, [indexes in the next row])...] ...], the legend last.
    A fork (transit) or a bend of the path (way) is walked through: what it leads to counts as the spot's own way on."""
    sp = den["spots"]

    def reach(k):
        out = []
        for j in sp[str(k)]["next"]:
            if sp[str(j)]["kind"] in WALKED:
                out += [x for x in reach(j) if x not in out]
            elif j not in out:
                out.append(j)
        return out

    rows, cur = [], reach(0)
    while cur:
        cur = sorted(cur, key=lambda k: sp[str(k)]["at"][0])
        nxt = []
        for k in cur:
            nxt += [x for x in reach(k) if x not in nxt]
        nxt = sorted(nxt, key=lambda k: sp[str(k)]["at"][0])
        rows.append([(k, [nxt.index(x) for x in reach(k)]) for k in cur])
        cur = nxt
    return rows


def route(den, a, b):
    """The nodes from spot a to spot b: a, the bends and forks between (Shield's own path), b. [] if b isn't next."""
    sp = den["spots"]
    if b in sp[str(a)]["next"]:
        return [a, b]
    for j in sp[str(a)]["next"]:
        if sp[str(j)]["kind"] in WALKED:
            rest = route(den, j, b)
            if rest:
                return [a] + rest
    return []


def path_to(den, a, b):
    """The painting's points from spot a to spot b along the path (for the walk)."""
    return [den["spots"][str(k)]["at"] for k in route(den, a, b)]


def extra(run, rc):
    """What waits on the way to a spot: in one of Shield's dens, the event on the path from where the group stands (the
    run's layout, one of the den's ten); else the spot's own."""
    n = node(run, rc)
    if run.get("den") is None or "events" not in run:
        return n.get("extra")
    was = node(run, run["at"]).get("spot") if run.get("at") else 0
    for k in route(dens_of(run), was, n.get("spot")):
        if run["events"].get(str(k)):
            return run["events"][str(k)]
    return None


def dens_of(run):
    return _CACHE["dens"][run["den"]]


def _raw(game, spec, shiny=False):
    try:
        return game.loader.fetch_specific(int(spec["id"]), form=spec.get("form") or "normal", is_shiny=shiny)
    except Exception:
        return game.loader.fetch_specific(int(spec["id"]), is_shiny=shiny)


def types(game, spec):
    key = (spec["id"], spec.get("form"))
    if key not in _CACHE:
        try:
            _CACHE[key] = list(_raw(game, spec).get("types") or [])
        except Exception:
            _CACHE[key] = []
    return _CACHE[key]


def make(game, spec, size=RENTAL_SIZE, shiny=False, boss=False):
    """A Pokemon from the table: its level and its four moves, full HP. A boss is Dynamaxed (2x HP, the raid's look)."""
    from src.pokemon.data import Pokemon
    raw = _raw(game, spec, shiny)
    name = raw.get("display_name") or raw.get("name")
    if boss:
        raw["display_name"] = f"DYNAMAX {name}"
    mon = Pokemon(raw, game.assets, size_mult=BOSS_SIZE if boss else size)
    mon.level = int(spec.get("level") or 65)
    if spec.get("moves"):
        mon.moves = list(spec["moves"])
    if boss:
        mon.raid_stage, mon.raid_star, mon.raid_base_name = 3, 5, name
    mon.current_hp = mon.get_max_hp()
    mon.max_lair_spec = dict(spec)
    return mon


def name_of(game, spec):
    try:
        return str(_raw(game, spec).get("display_name") or _raw(game, spec).get("name")).upper()
    except Exception:
        return "???"


# ---------------------------------------------------------------- a run
def current(game):
    return game.story_manager.__dict__.get("max_lair_run")


def legends(game):
    """The legends a run can end with: the Ultra Beasts and Necrozma only once Legendary Clue 3 is done (gl_ct_clue3:
    "They Came From The Ultra Beyond!", as in the game)."""
    out = list(data(game).get("legends") or [])
    if not game.story_manager.story_flags.get(CLUE3):
        out = [s for s in out if int(s["id"]) not in ULTRA]
    return out or [{"id": 150, "level": 70, "moves": []}]


def saved(game):
    """Legends the scientist can send you to: reached and lost, or told of by Peonia ([species ids])."""
    return [int(x) for x in (game.story_manager.story_flags.get(SAVED) or [])]


def _save(game, pid, on=True):
    flags = game.story_manager.story_flags
    ids = [x for x in saved(game) if x != int(pid)]
    flags[SAVED] = ids + [int(pid)] if on else ids


def new_run(game, spot=None, seed=None, target=None):
    """Three rentals to choose from, three partners (each with a rental), the path map and its legend (target: a
    legend's species id to end with - one the scientist remembers for you)."""
    rng = random.Random(seed)
    d = data(game)
    pool = list(d.get("pool") or [])
    rng.shuffle(pool)
    offer, mates = pool[:3], pool[3:6]
    from src.states.overworld.route_encounters import RouteEncounters as R
    who = [(f"{cls} {name}", sprite) for (cls, sprite), name in zip(rng.sample(R.RAID_TRAINERS, 3), rng.sample(R.RAID_NAMES, 3))]
    partners = [(n, s, make(game, spec, PARTNER_SIZE)) for (n, s), spec in zip(who, mates)]
    all_dens = dens(game)
    den = rng.randrange(len(all_dens)) if all_dens else None   # (one of Shield's three dens; else the plain rows)
    shape = den_rows(all_dens[den])[:-1] if den is not None else [
        [(None, list(EDGES[r][c])) for c in range(width)] for r, width in enumerate(ROWS)]
    nodes = pool[6:6 + sum(len(r) for r in shape)]
    rows, k = [], 0
    for r, row_shape in enumerate(shape):
        row = []
        for at, nxt in row_shape:
            row.append({"spec": nodes[k], "next": list(nxt), "done": False, "spot": at,
                        "extra": None if den is not None else rng.choice(EXTRAS) if rng.random() < EXTRA_CHANCE else None,
                        "shiny": rng.randrange(SHINY) == 0})
            k += 1
        rows.append(row)
    pick = legends(game)
    legend = next((s for s in pick if target is not None and int(s["id"]) == int(target)), None) or rng.choice(pick)
    goal = den_rows(all_dens[den])[-1][0][0] if den is not None else None
    rows.append([{"spec": legend, "next": [], "done": False, "extra": None, "shiny": rng.randrange(SHINY) == 0, "legend": True,
                  "spot": goal}])
    layout, events = None, {}
    if den is not None:   # (one of the den's ten layouts: Berries, a backpacker, a scientist on the paths' bends)
        layout = rng.randrange(all_dens[den].get("layouts") or 1)
        events = {k: s["events"][layout] for k, s in all_dens[den]["spots"].items() if (s.get("events") or [None] * 10)[layout]}
    run = {"spot": dict(spot) if spot else None, "offer": offer, "rental": None, "partners": partners, "rows": rows, "den": den,
           "layout": layout, "events": events,
           "at": None, "kos": {"left": KOS}, "caught": [], "real": None, "rng": rng, "over": False, "won_legend": False}
    game.story_manager.__dict__["max_lair_run"] = run
    return run


def choose_rental(game, run, spec):
    run["rental"] = make(game, spec)
    return run["rental"]


def options(run):
    """The spots you can go to next: [(row, col)] (the first row from the start, then along the path's links)."""
    at = run.get("at")
    if at is None:
        return [(0, c) for c in range(len(run["rows"][0]))]
    r, c = at
    return [(r + 1, n) for n in run["rows"][r][c]["next"]] if r + 1 < len(run["rows"]) else []


def node(run, rc):
    return run["rows"][rc[0]][rc[1]]


def is_legend(run, rc):
    return bool(node(run, rc).get("legend"))


def _score(game, mon, spec):
    """How well a partner's Pokemon fits a spot: its best damaging move against the spot's types, less the worst the
    spot's own types do to it. (score, the move, its multiplier)."""
    from src.pokemon import moves as movelib
    from src.pokemon.mechanics import TypeAdvantage
    chart = TypeAdvantage(game.loader.area_data.get("TYPE_CHART", {}))
    foe = types(game, spec)
    best, best_move = 1.0, None
    for m in mon.moves or []:
        i = movelib.info(game, m)
        if (i.get("power") or 0) <= 0:
            continue
        x = chart.get_multiplier(i.get("type"), foe) * (1.5 if i.get("type") in (mon.types or []) else 1.0)
        if x > best:
            best, best_move = x, m
    hurt = max([chart.get_multiplier(t, mon.types or []) for t in foe] or [1.0])
    return best - 0.6 * hurt, best_move, best, hurt


def votes(game, run):
    """Each partner's pick of the next spots and what they say: [(partner index, option index, line)]. They don't all
    pick the same way where there's a choice (Jordan: the helpers on different paths): if all three agree, the one who
    minds least goes for its second best."""
    opts = options(run)
    if not opts:
        return []
    out = []
    for k, (name, _s, mon) in enumerate(run["partners"]):
        scored = sorted(((_score(game, mon, node(run, o)["spec"]), j) for j, o in enumerate(opts)), key=lambda t: -t[0][0])
        out.append([k, scored])
    picks = [s[0][1] for _k, s in out]
    if len(opts) > 1 and len(set(picks)) == 1:
        gap = [s[0][0][0] - s[1][0][0] for _k, s in out]
        k = min(range(len(out)), key=lambda i: gap[i])
        out[k][1] = out[k][1][1:] + out[k][1][:1]
    said = []
    for k, scored in out:
        (score, move, best, hurt), j = scored[0]
        name, _s, mon = run["partners"][k]
        spec = node(run, opts[j])["spec"]
        kind = "/".join(t.title() for t in types(game, spec)) or "that one"
        mine = mon.display_name.upper().split("-")[0]
        if move and best >= 2:
            line = f"{name}: My {mine}'s {move.replace('-', ' ').title()} will hit that {kind} type hard!"
        elif hurt < 1:
            line = f"{name}: That {kind} type can't do much to my {mine}."
        elif extra(run, opts[j]):
            line = f"{name}: There's something on the way there. Let's look!"
        else:
            line = f"{name}: My {mine} can handle that {kind} type."
        said.append((k, j, line))
    return said


def extra_lines(game, run, rc, rental_choice=None):
    """What a spot holds, met on the way: the lines, and does it (berries heal; a backpacker's item). A scientist's
    rental is offered by the screen (offer_rental / take_rental)."""
    kind = node(run, rc).get("extra")
    rng = run["rng"]
    if kind == "berry":   # (Shield's common/chika healevent_01..03)
        mons = [m for m in [run["rental"]] + [p[2] for p in run["partners"]] if m is not None]
        if all(m.current_hp >= m.get_max_hp() for m in mons):
            return ["You found some Berries lying on the ground!",
                    "Your Pokemon's HP is already full, though, so they don't need these Berries!"]
        for mon in mons:
            mon.current_hp = min(mon.get_max_hp(), mon.current_hp + mon.get_max_hp() // 2)
        return ["You found some Berries lying on the ground!",
                "Your Pokemon ate the Berries, and some of their HP was restored!"]
    if kind == "backpacker":   # (itemevent_01..02; the item is picked on the screen: backpacker_items / give_item)
        return ["You encountered a backpacker!",
                "Backpacker: I can share my supplies with you if you're in need. What item would you like?"]
    return []


def backpacker_items(run, k=5):
    """The backpacker's supplies to pick from (Shield offers a handful of held items)."""
    return run["rng"].sample(HELD, min(k, len(HELD)))


def give_item(run, item):
    """The backpacker's item to your rental (itemevent_04..05). Returns the lines."""
    from src.pokemon import forms
    run["rental"].held_item = item
    label = forms.item_label(item).upper()
    return [f"Backpacker: That {label}, eh? Then here you go!",
            f"You decided to give your {run['rental'].display_name.upper()} the {label} to hold!"]


def offer_rental(game, run):
    """A scientist's spare rental: a Pokemon from the pool no one on the run has met yet."""
    used = {(n["spec"]["id"], n["spec"].get("form")) for row in run["rows"] for n in row}
    used |= {(s["id"], s.get("form")) for s in run["offer"]}
    pool = [s for s in data(game).get("pool") or [] if (s["id"], s.get("form")) not in used]
    return run["rng"].choice(pool) if pool else None


def boss(game, run, rc):
    n = node(run, rc)
    return make(game, n["spec"], shiny=n.get("shiny"), boss=True)


def catch(game, run, rc):
    """The boss you beat, caught (as in the game: every one is caught): a full-HP Pokemon for your side."""
    n = node(run, rc)
    mon = make(game, n["spec"], shiny=n.get("shiny"))
    mon.caught_ball = "POKE_BALL"
    mon.caught_region = game.story_manager.get_current_region()
    run["caught"].append(mon)
    game.data.mark_seen(mon.id)
    return mon


def swap(run, mon):
    run["rental"] = mon


def partner_takes(game, run, mon):
    """You kept yours: now and then the partner worst off (lowest HP) catches one of its own and swaps to it, as the
    game's partners do. Returns the line, or None."""
    rng = run["rng"]
    if rng.random() < 0.5:
        return None
    k = min(range(len(run["partners"])), key=lambda i: run["partners"][i][2].current_hp / max(1, run["partners"][i][2].get_max_hp()))
    name, sprite, old = run["partners"][k]
    run["partners"][k] = (name, sprite, make(game, mon.max_lair_spec, PARTNER_SIZE, shiny=bool(getattr(mon, "is_shiny", False))))
    return f"{name} decided to take the newly caught {mon.display_name.upper()} with them!"   # (pokeget_02)


# ---------------------------------------------------------------- battles
def start_battle(game, run, rc):
    """The Dynamax battle at a spot: your rental alone on your side (your own team waits), the partners beside you."""
    from src.states.max_lair import LairBattleState
    story = game.story_manager
    run["at"] = list(rc)
    run["real"] = story.player_team
    story.player_team = [run["rental"]]
    foe = boss(game, run, rc)
    b = LairBattleState(game, foe, AREA, is_boss_battle=True)
    b.raid_allies = list(run["partners"])
    b.no_catch = True
    b.facility = {"world": "max_lair", "at": list(rc)}
    b.battle_options["raid_kos"] = run["kos"]
    b.battle_options["level_cap"] = 100   # (no Exp. on a run: the rentals stay as lent)
    b.rewards = {"balls": 0}
    b._calc_money_reward = lambda: 0
    b._calc_candy_reward = lambda: 0
    b.win_lines = [f"{foe.display_name.upper()} was defeated!"]
    return b


def restore(game):
    """Your own team back (safe when no battle is on)."""
    run = current(game)
    story = game.story_manager
    if run and run.get("real") is not None:
        side = [p for p in story.player_team if p is not None]
        if side:
            run["rental"] = side[0]
        story.player_team = run["real"]
        run["real"] = None


def after_battle(game, info, won):
    """battle.py's facility hook: your team back, then the Lair's screen (the catch, or the run's end)."""
    run = current(game)
    restore(game)
    if not run:
        return []
    rc = tuple(info.get("at") or run.get("at") or (0, 0))
    node(run, rc)["done"] = True
    from src.states.max_lair import LairState
    if not won:
        run["over"] = True
        if is_legend(run, rc):   # (the scientist remembers where it was: you can be sent back to it)
            _save(game, node(run, rc)["spec"]["id"])
            run["remembered"] = name_of(game, node(run, rc)["spec"])
        return lambda: game.change_state(LairState(game, run, "lost"))
    if is_legend(run, rc):
        run["won_legend"] = True
    return lambda: game.change_state(LairState(game, run, "won"))


def keep(game, run, mon):
    """The one you keep at the end: to your team, or the PC when it's full. Returns the line."""
    story = game.story_manager
    mon.current_hp = mon.get_max_hp()
    mon.held_item = None
    if len([p for p in story.player_team if p is not None]) < 6:
        story.player_team.append(mon)
        where = "joined your team"
    else:
        slot = next((i for i, p in enumerate(story.pc_pokemon) if p is None), None)
        if slot is None:
            story.pc_pokemon.append(mon)
        else:
            story.pc_pokemon[slot] = mon
        where = "was sent to the PC"
    game.data.mark_seen(mon.id)
    game.data.add_pokemon(mon)
    flags = story.story_flags
    run["kept"] = mon
    if is_legend_mon(mon):
        flags["max_lair_legends"] = int(flags.get("max_lair_legends") or 0) + 1
        _save(game, (getattr(mon, "max_lair_spec", None) or {}).get("id", mon.id), on=False)
    if int((getattr(mon, "max_lair_spec", None) or {}).get("id") or 0) in ULTRA - {NECROZMA}:
        flags[UBS] = int(flags.get(UBS) or 0) + 1
    return f"{mon.display_name.upper()} {where}!"


def rewards(game, run):
    """The run's end, won or lost: Dynite Ore (ours: one a Pokemon beaten, one more for the legend), the story's first-run
    flag, Necrozma's clue and Poipole. Returns the lines."""
    story = game.story_manager
    flags = story.story_flags
    who = getattr(game, "player_name", "You")
    beaten = sum(1 for row in run["rows"] for n in row if n["done"] and not (n.get("legend") and not run.get("won_legend")))
    ore = beaten + (1 if run.get("won_legend") else 0)
    lines = []
    if ore:
        story.add_item(ORE, ore)
        lines.append(f"{who} received {ore} Dynite Ore!")
    flags[ADVENTURE1] = True
    flags["max_lair_runs"] = int(flags.get("max_lair_runs") or 0) + 1
    from src.world import feats as _feats
    _feats.note(story, "lair_runs")   # (Galar's Feats: Dynamax Adventures finished, 12-07)
    kept = run.get("kept")
    if kept is not None and int((getattr(kept, "max_lair_spec", None) or {}).get("id") or 0) == NECROZMA \
            and flags.get(CLUE3) and not flags.get(CLUE4):
        flags[CLUE4] = True
        story.add_item("ABILITY_PATCH", 1)
        story.add_item("BEAST_BALL", 1)
        lines += ["Scientist: You caught Necrozma! It must have been what opened that hole in the sky.",
                  "Scientist: That clue was my note... thank you for making sense of it. Please, take these.",
                  f"{who} received an ABILITY PATCH and a BEAST BALL!"]
    if int(flags.get(UBS) or 0) >= 5 and not flags.get("max_lair_poipole"):
        flags["max_lair_poipole"] = True
        from src.world import story_events
        lines += ["Scientist: I found this little one deep in the den, but I can't study it and the dens at once.",
                  "Scientist: You've met so many Ultra Beasts. Would you look after it for me?",
                  story_events.gift_pokemon(game, POIPOLE, level=20, no_shiny=True)]
    return lines


def leave(game, run, lines):
    """The run's over: back by the desk, where you stood."""
    restore(game)
    game.story_manager.__dict__["max_lair_run"] = None
    if run:
        lines = list(lines or []) + rewards(game, run)
    spot = (run or {}).get("spot") or {}
    area = spot.get("area") or game.story_manager.current_area_key
    if spot:
        game._restore_spot(spot, area)
    from src.states.overworld import AreaTransitionState
    game.change_state(AreaTransitionState(game, area, initial_message=list(lines or []) or None))


# ---------------------------------------------------------------- the desk and the foyer
def event(state, ev, lines, show):
    """{"desk": True} the scientist's desk (a run); {"ore": True} the Dynite Ore trade; {"peonia": True} her tip;
    {"peony": True} Peony (his daily battle once "They Came From The Ultra Beyond!" is done)."""
    game = state.game
    if ev.get("ore"):
        return trade(state, show)
    if ev.get("peonia"):
        return peonia(state, show)
    if ev.get("peony"):
        return peony(state, show)
    if not ev.get("desk"):
        return show(list(lines) or ["..."])
    if not data(game).get("pool"):
        return show(["The Max Lair is closed for now."])
    if hasattr(state, "_remember"):
        state._remember()
    spot = dict(getattr(game, "last_spot", None) or {"area": game.story_manager.current_area_key})
    from src.states.max_lair import LairState
    game.change_state(LairState(game, None, "desk", back=state, spot=spot, intro=list(lines or [])))


def _ore(game):
    return int(game.story_manager.inventory.get(ORE, 0) or 0)


def buy(game, item, cost):
    """One of the trader's goods for Dynite Ore. Returns the line."""
    from src.pokemon import forms
    story = game.story_manager
    if _ore(game) < cost:
        return f"You need {cost} Dynite Ore for that. (You have {_ore(game)}.)"
    if not story.add_item(item, 1):   # (999 already: no trade, 12-17)
        return f"Your Bag can't hold any more {forms.item_label(item)}."
    story.inventory[ORE] = _ore(game) - cost
    return f"You traded {cost} Dynite Ore for the {forms.item_label(item).upper()}!"


def trade(state, show):
    from src.states.systems.pick_list import PickListState
    from src.pokemon import forms
    game = state.game
    choices = [(f"{forms.item_label(i).upper()} - {c} ore", (i, c)) for i, c in TRADES]

    def done(pick):
        game.change_state(state)
        if pick:
            show([buy(game, *pick)])
    game.change_state(PickListState(game, state, f"DYNITE ORE: {_ore(game)}", choices, done))


def tip(game, today=None):
    """Peonia's Pokemon of the day: a legend from the den's pool (Necrozma while its clue is open)."""
    import datetime
    flags = game.story_manager.story_flags
    if flags.get(CLUE3) and not flags.get(CLUE4):
        return NECROZMA
    day = (today or datetime.date.today()).toordinal()
    pool = sorted({int(s["id"]) for s in legends(game)})
    return random.Random(f"peonia@{day}").choice(pool)


def peonia(state, show):
    game = state.game
    pid = tip(game)
    name = name_of(game, {"id": pid})
    if pid in saved(game):
        return show([f"Peonia: The scientist already knows where {name} is. Go get it!"])
    from src.states.overworld.common import _say_then

    def ask():
        from src.states.systems.pick_list import PickListState

        def done(yes):
            game.change_state(state)
            if not yes:
                return show(["Peonia: Suit yourself! It might not be there tomorrow, though."])
            if _ore(game) < TIP_COST:
                return show([f"Peonia: Hey, you don't have {TIP_COST} Dynite Ore!"])
            game.story_manager.inventory[ORE] = _ore(game) - TIP_COST
            _save(game, pid)
            show([f"You gave Peonia {TIP_COST} Dynite Ore.", f"Peonia: Tell the scientist you're after {name}. She'll send you its way!"])
        game.change_state(PickListState(game, state, f"Pay {TIP_COST} Dynite Ore?", [("YES", True), ("NO", False)], done))
    _say_then(state, [f"Peonia: I spotted {name} deep in the den today!",
                      f"Peonia: For {TIP_COST} Dynite Ore I'll tell you the way. Deal?"], ask)


def peony(state, show):
    import datetime
    game = state.game
    flags = game.story_manager.story_flags
    if not flags.get(CLUE4):
        return show(["Peony: The den's full of surprises! Bring me back something legendary!"])
    today = datetime.date.today().toordinal()
    if flags.get(PEONY_DAY) == today:
        return show(["Peony: Whew, that was a good one today! Let's go again tomorrow!"])
    flags[PEONY_DAY] = today
    from src.states.overworld.common import _start_event_battle
    story = game.story_manager
    info = {"name": "Peony", "class": "POKEMON_TRAINER", "sprite": "peony.png",
            "team": [t[0] for t in PEONY_TEAM], "levels": [t[1] for t in PEONY_TEAM],
            "team_moves": [list(t[2]) for t in PEONY_TEAM],
            "_intro_lines": ["Peony: A battle a day keeps the boredom away! Let's go!"],
            "dialogue": {"player_won": ["Peony: Unbelievable! You're the real deal!"],
                         "player_lost": ["Peony: Ha! The old man's still got it!"]}}
    game.change_state(_start_event_battle(game, story.current_area_key, info, None))


def is_legend_mon(mon):
    return int((getattr(mon, "max_lair_spec", None) or {}).get("level") or 0) >= 70
