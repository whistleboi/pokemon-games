"""The Pokemon World Tournament (Black 2 / White 2; Unova batch 5b, 11-24), through main's region hook ({"world": "pwt"}).
Data: assets/data/b2_pwt.json (dev/builders/unova_pwt.py, from Black 2's own file: the Leaders' and Champions' teams, the
Driftveil Tournament's; rosters and BP from Bulbapedia). Jordan's calls: every tournament, Black 2's levels; 12-13: Triple
and Rotation Battles as the game has them (Kalos's engines; doubles till then). 12-10 (Jordan): Rental and Mix as the game plays them, Bianca in their brackets, and the nine
Download Tournaments (Bulbapedia's teams) at the hall's terminal.
- Rental: a ticket (right: six weak rentals, middle: six strong, left: three of each), then you pick three (Single), four
  (Double, Rotation) or all six (Triple); your Trainers use rentals too (the Master's: fully evolved ones, and the Leaders and Bianca).
- Mix: before each battle you take one of your opponent's Pokemon and they take one of yours (copies: your own come back).
  The Mix Master's: no two of one species on a side.
Your own team waits out a Rental or Mix battle (as Max Lair's rentals): run["rental"] holds the set ids, so a save is safe.

A tournament: pick it at a desk (left: Driftveil, Rental, Mix; right: the specialty ones, as they open), then Single, Double,
Triple or Rotation; eight entrants, three rounds: each round a facility battle (no whiting out), healed between, at the tournament's
level (Driftveil 25, the rest 50; your Pokemon above it battle at it). Win all three: BP (Black 2's by tournament and
style) and the title; lose: a Shard as a consolation prize. The story's first Driftveil Tournament (Clay's invitation): Hugh,
Cheren, Colress in turn, your Pokemon at their own levels; winning it sets b2_pwt_driftveil_won.
Flags: b2_pwt_run (the tournament now: key, style, round, opponents), b2_pwt_won_<key> (wins), b2_pwt_driftveil_won."""
import json
import os
import random

AREA = "PWT"
LOBBY, STADIUM = "lobby", "stadium"
LOBBY_AT, STADIUM_AT = (15, 8), (24, 15)   # (the hall: before the stadium's doors; the stadium: your end of the field)
SHARDS = ["RED_SHARD", "BLUE_SHARD", "YELLOW_SHARD", "GREEN_SHARD"]
THEMES = {"KANTO": "unova/vs_rg_leader", "JOHTO": "unova/vs_gs_leader", "HOENN": "unova/vs_rs_leader",
          "SINNOH": "unova/vs_dp_leader", "UNOVA": "unova/vs_gymleader"}
CHAMP_THEMES = {"Blue": "unova/vs_rg_champ", "Red": "unova/vs_rg_champ", "Lance": "unova/vs_gs_champ",
                "Steven": "unova/vs_rs_champ", "Wallace": "unova/vs_rs_champ", "Cynthia": "unova/vs_dp_champ",
                "Alder": "unova/vs_bw_champ"}
_DATA = None


def data(game=None):
    global _DATA
    if _DATA is None:
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or os.path.join(os.path.dirname(__file__), "..", "..", "assets")
        with open(os.path.join(base, "data", "b2_pwt.json"), encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


def _flags(game):
    return game.story_manager.story_flags


def wins(game, key):
    return int(_flags(game).get("b2_pwt_won_" + key, 0) or 0)


def _region_of(name):
    for key in ("kanto", "johto", "hoenn", "sinnoh"):
        if name in tournament(key)["roster"]:
            return key.upper()
    return "UNOVA"


def tournament(key):
    return next((t for t in data()["tournaments"] if t["key"] == key), None)


def is_open(game, t):
    story = game.story_manager
    for need in t["opens"]:
        if need.startswith("won10:"):
            if wins(game, need[6:]) < 10:
                return False
        elif need.startswith("won:"):
            if wins(game, need[4:]) < 1:
                return False
        elif need == "beat_unova_champion":
            try:
                if not story.is_region_champion("UNOVA"):
                    return False
            except Exception:
                if not story.story_flags.get(need):
                    return False
        elif not story.story_flags.get(need):
            return False
    return True


def first_visit(game):
    return not _flags(game).get("b2_pwt_driftveil_won")


NOTABLE = ("Cheren", "Roxie", "Burgh", "Elesa", "Clay", "Bianca")   # (the Driftveil brackets' notable Trainers; Bianca not
#                                                                      in the Driftveil Tournament itself: Bulbapedia)
RENTAL_KEYS = ("rental", "rental_master")
MIX_KEYS = ("mix", "mix_master")


def _roster(game, t, kind=None):
    d = data(game)
    if t["roster"] == "driftveil":
        return [n for n in d["drift"] if n != "Bianca"]
    if t["roster"] == "rental":
        return list(d["drift"])
    if t["roster"] == "type":
        return [n for n, x in d["trainers"].items() if x.get("type") == kind]
    return list(t["roster"])


def opponents(game, t, kind=None):
    """The three you'll meet: the story's first visit Hugh, Cheren, Colress; the Driftveil Tournament after that one of
    its regulars, then two of its notable Trainers (Black 2: "two notable Trainers ... the second round and the final")."""
    if t["key"] == "driftveil" and first_visit(game):
        return ["Hugh", "Cheren", "Colress"]
    pool = _roster(game, t, kind)
    if t["roster"] in ("driftveil", "rental"):
        notable = [n for n in pool if n in NOTABLE]
        regular = [n for n in pool if n not in notable]
        picks = random.sample(notable, 2)
        return [random.choice(regular)] + picks
    final = t.get("final")   # (a Download Tournament's final: its star - Lance, the World Champion)
    if final and final in pool:
        rest = [n for n in pool if n != final]
        return random.sample(rest, min(2, len(rest))) + [final]
    return random.sample(pool, min(3, len(pool)))


def _entry(game, name, t):
    d = data(game)
    if t["key"] == "driftveil" and first_visit(game) and name in d["story"]:
        return d["story"][name], "drift"
    if t["roster"] in ("driftveil", "rental"):
        return d["drift"][name], "drift"
    if name in d.get("download", {}):
        return d["download"][name], "download"
    return d["trainers"][name], "main"


# ---------------------------------------------------------------- Rental and Mix
def team_size(style):
    """Black 2's PWT: three for a Single Battle, four for a Double or Rotation Battle, six for a Triple Battle."""
    return {"single": 3, "triple": 6}.get(style, 4)


def rental_offer(game, ticket, master=False, rng=random):
    """The six rentals a ticket offers (set ids in sets["rental"])."""
    r = data(game)["rental"]
    if master:
        return rng.sample(r["master"], 6)
    if ticket == "right":
        return rng.sample(r["weak"], 6)
    if ticket == "middle":
        return rng.sample(r["strong"], 6)
    return rng.sample(r["strong"], 3) + rng.sample(r["weak"], 3)


def _rental_foes(game, run, rng=random):
    """Each opponent's rentals: strong ones, filled with weak ones on the left ticket (Bulbapedia); the Master's fully evolved."""
    r, n = data(game)["rental"], team_size(run["style"])
    out = []
    for _ in run["opponents"]:
        if run["key"] == "rental_master":
            out.append(rng.sample(r["master"], n))
        elif run.get("ticket") == "right":
            out.append(rng.sample(r["weak"], n))
        elif run.get("ticket") == "left":
            k = n // 2 + 1
            out.append(rng.sample(r["strong"], k) + rng.sample(r["weak"], n - k))
        else:
            out.append(rng.sample(r["strong"], n))
    return out


def _from_set(game, pool, sid, level=50, size=2.5):
    """A Pokemon built from a tournament set: its moves, item, form, ability and gender, at full HP."""
    from src.pokemon.data import Pokemon
    from src.pokemon import forms
    s = data(game)["sets"][pool][str(sid)]
    form = s.get("form") or "normal"
    raw = game.loader.fetch_specific(int(s["species"]), form) if form != "normal" else game.loader.fetch_specific(int(s["species"]))
    mon = Pokemon(raw, game.assets, size_mult=size)
    if form != "normal":
        forms.form_extras(mon, form)
    mon.level = int(level)
    mon.moves = list(s["moves"])
    mon.held_item = s.get("item")
    if s.get("ability"):
        mon.ability_override = s["ability"]
    if s.get("gender"):
        mon.gender = s["gender"]
    mon.current_hp = mon.get_max_hp()
    mon.pwt_set = (pool, str(sid))
    return mon


def _copy(game, p, size=2.5):
    """A copy of a Pokemon (Mix's swaps: the real one is never handed over), drawn at a side's size."""
    from src.pokemon.data import Pokemon
    from src.pokemon.moves import OLD_NAMES
    story = game.story_manager
    rec = story._pokemon_record(p)
    form = rec.get("form") or "normal"
    raw = game.loader.fetch_specific(int(p.id), form="normal" if form == "gmax" else form, is_shiny=bool(rec.get("shiny")))
    mon = Pokemon(raw, game.assets, size_mult=size)
    story._apply_record(mon, rec, form)
    mon.level = int(p.level)
    mon.moves = [OLD_NAMES.get(m, m) for m in (list(getattr(p, "moves", None) or []) or list(getattr(p, "preset_moves", None) or []))]
    if getattr(p, "ability_override", None):
        mon.ability_override = p.ability_override
    mon.current_hp = mon.get_max_hp()
    return mon


def _own_side(game, run):
    """Your Pokemon for this battle: the rentals, or (Mix) copies of your own; the real team waits in game._pwt_real."""
    story = game.story_manager
    n = team_size(run["style"])
    if run["key"] in RENTAL_KEYS:
        return [_from_set(game, "rental", sid) for sid in run.get("rental") or []]
    own = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)][:n]
    return [_copy(game, p) for p in own]


def swap_in(game, side):
    story = game.story_manager
    if getattr(game, "_pwt_real", None) is None:
        game._pwt_real = story.player_team
    story.player_team = side


def swap_back(game):
    """Your own team back after a Rental or Mix battle (safe to call any time)."""
    real = getattr(game, "_pwt_real", None)
    if real is not None:
        game.story_manager.player_team = real
        game._pwt_real = None


def battle_info(game, run):
    t = tournament(run["key"])
    name = run["opponents"][run["round"] - 1]
    e, pool = _entry(game, name, t)
    ids = list(e["sets"])
    if run["key"] in RENTAL_KEYS and run.get("foes"):   # (the opponent's rentals)
        pool, ids = "rental", list(run["foes"][run["round"] - 1])
    sets = data(game)["sets"][pool]
    if e.get("by_starter"):   # (Hugh's starter: the one that beats yours)
        from src.states.overworld.common import _region_starter_id
        ids = e["by_starter"].get(str(_region_starter_id(game)), ids[:3])
    if pool == "download":   # (a downloaded team: three or four of its six, in its order)
        n = team_size(run["style"])
        if len(ids) > n:
            keep = sorted(random.sample(range(len(ids)), n))
            ids = [ids[i] for i in keep]
    elif pool == "rental":
        pass
    elif run["style"] == "single":   # (Black 2: the first two, and one of the other four)
        ids = ids[:2] + ([random.choice(ids[2:])] if len(ids) > 2 else [])
    else:
        ids = ids[:team_size(run["style"])]
    mons = [sets[str(s)] for s in ids if str(s) in sets]
    level = t["level"]
    info = {"name": e["name"], "class": e["class"], "sprite": e["sprite"], "team": [m["species"] for m in mons],
            "levels": [level] * len(mons), "team_moves": [m["moves"] for m in mons], "held": [m.get("item") for m in mons],
            "forms": [m.get("form") or None for m in mons],   # (Rotom's appliance by name: applied once forms.py has Rotom's, Main)
            "abilities": [m.get("ability") for m in mons], "genders": [m.get("gender") for m in mons],   # (Download teams')
            "rewards": {"balls": 3}, "is_boss_battle": e["class"] in ("GYM_LEADER", "CHAMPION")}
    music = CHAMP_THEMES.get(name) if e["class"] == "CHAMPION" else THEMES.get(_region_of(name)) if e["class"] == "GYM_LEADER" \
        else "unova/vs_wcs"
    opts = {"music": music}
    if not (t["key"] == "driftveil" and first_visit(game)):
        opts["level_cap"] = level   # (yours above the tournament's level battle at it)
    if run["style"] in ("double", "triple", "rotation"):   # (12-13: triple / rotation on Kalos's engines)
        opts[run["style"]] = True
    info["battle_options"] = opts
    info["facility"] = {"world": "pwt", "key": run["key"]}
    return info


def start_battle(game, run, said=(), take=None):
    """The round's battle. Mix: first you pick which of the opponent's Pokemon to take (take: its slot)."""
    from src.states.battle import TrainerBattleState, TrainerIntroState
    from src.states.battle_double import battle_options
    from src.states.overworld.common import _trainer_sprite, _fill_names
    from src.states.overworld.common import Pokemon
    from src.pokemon import forms
    from src.world import levels
    story = game.story_manager
    info = battle_info(game, run)
    team = [Pokemon(game.loader.fetch_specific(s), game.assets, size_mult=3.125) for s in info["team"]]
    forms.mark_trainer_team(team, info)
    levels.set_team(team, list(info["levels"]), exact=True)
    if take is not None and getattr(game, "_pwt_mix_team", None):   # (Mix: the team you picked from)
        team = game._pwt_mix_team
    for p, ab, gd in zip(team, info.get("abilities") or [], info.get("genders") or []):
        if p is not None and ab:
            p.ability_override = ab
        if p is not None and gd:
            p.gender = gd
    if run["key"] in RENTAL_KEYS or run["key"] in MIX_KEYS:
        swap_back(game)   # (from a battle before, should one not have ended cleanly)
        side = _own_side(game, run)
        if run["key"] in MIX_KEYS:
            if take is None:
                return _mix_pick(game, run, said, team)
            said = list(said) + _mix_swap(game, run, side, team, take)
        swap_in(game, side)
    sprite = _trainer_sprite(game, info["sprite"])
    name = _fill_names(game, info["name"])
    battle = TrainerBattleState(game, team, trainer_sprite=sprite, trainer_class=info["class"], trainer_name=name,
                                rewards=dict(info["rewards"]), battle_type="event", is_boss_battle=info.get("is_boss_battle", False),
                                area_name=story.current_area_key, victory_flag=None, options=battle_options(info))
    battle.facility = info["facility"]
    if run["key"] in RENTAL_KEYS or run["key"] in MIX_KEYS:
        battle.battle_options["level_cap"] = 50   # (no Exp. for borrowed Pokemon)
    rnd = ["the first round", "the semifinal", "the final"][run["round"] - 1]
    intro = list(said) + [f"Announcer: {tournament(run['key'])['name']}, {rnd}! {game.player_name} versus {name}!",
             f"{name}: " + random.choice(["Let's give the crowd a show!", "I won't hold back!", "This is what I came for!"])]
    game.change_state(TrainerIntroState(game, sprite, intro, battle))


def _mix_pick(game, run, said, team):
    """Mix: which of the opponent's Pokemon do you take?"""
    from src.states.systems.pick_list import PickListState
    st = game.current_state
    try:   # (the stadium behind the list, not the hall you left)
        st.draw()
    except Exception:
        pass
    own = {int(p.id) for p in _own_side(game, run)}
    rows = []
    for i, p in enumerate(team):
        if run["key"] == "mix_master" and int(p.id) in own:   # (the Mix Master's species rule)
            continue
        rows.append((str(p.display_name).upper(), i))
    if not rows:
        rows = [(str(p.display_name).upper(), i) for i, p in enumerate(team)]
    name = _entry(game, run["opponents"][run["round"] - 1], tournament(run["key"]))[0]["name"]
    game._pwt_mix_team = team
    game.change_state(PickListState(game, st, f"TAKE WHICH OF {name.upper()}'S?", rows,
                                    lambda i: start_battle(game, run, said, take=rows[0][1] if i is None else i)))


def _mix_swap(game, run, side, team, take):
    """Mix: you take the one picked, the opponent one of yours (at random; the Master's not a species it has)."""
    got = _copy(game, team[take])
    got.level = 50
    got.current_hp = got.get_max_hp()
    theirs = {int(p.id) for i, p in enumerate(team) if i != take}
    can = [i for i, p in enumerate(side) if not (run["key"] == "mix_master" and int(p.id) in theirs)] or list(range(len(side)))
    give = random.choice(can)
    gave = side[give]
    mon = _copy(game, gave, size=3.125)
    mon.level = min(int(mon.level), 50)
    mon.current_hp = mon.get_max_hp()
    team[take] = mon
    side[give] = got
    game._pwt_mix_team = None
    return [f"You took {str(got.display_name).upper()}, and your opponent took {str(gave.display_name).upper()}!"]


def _put(game, room, at, face=(0, -1), lines=None):
    """Into one of the PWT's rooms (the hall, the stadium), at a spot, saying lines (as the Battle Subway moves you)."""
    from src.states.overworld import CityState
    story = game.story_manager
    story.current_area_key = AREA
    game.walk_town_pos = (AREA, tuple(at), face)
    game.walk_town_room = (AREA, room)
    st = CityState(game)
    game.change_state(st)
    if lines:
        if hasattr(st, "npc_say"):
            st.npc_say(list(lines), lambda: None)
        else:
            st.show_message(list(lines))
    return st


def to_stadium(game, run, said=()):
    """Out onto the field, and the round's battle starts (its announcer first)."""
    _put(game, STADIUM, STADIUM_AT, (-1, 0))
    start_battle(game, run, said)


def begin(game, key, style, kind=None, rental=None, ticket=None):
    t = tournament(key)
    run = {"key": key, "style": style, "round": 1, "opponents": opponents(game, t, kind), "kind": kind}
    if key in RENTAL_KEYS:
        run.update({"rental": [str(x) for x in rental or []], "ticket": ticket})
        run["foes"] = _rental_foes(game, run)
    _flags(game)["b2_pwt_run"] = run
    to_stadium(game, run, [f"Announcer: Welcome to the {t['name']}! Eight Trainers, three rounds: win three in a row to take the title!"])


def event(state, ev, lines, show):
    """{"desk": "left" | "right"}: pick a tournament and a battle style; {"fight": true}: the stadium's next battle."""
    game = state.game
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    f = _flags(game)
    if ev.get("desk"):
        desk = ev["desk"]
        if not f.get("b2_drift_clay_out") and desk == "left":
            show(lines or ["Receptionist: The Pokemon World Tournament is about to open! Please come back soon."])
            return
        opts = [t for t in data(game)["tournaments"] if t["desk"] == desk and is_open(game, t)]
        if desk == "download" and not opts:
            show(["The terminal shows the Download Tournaments: open to Trainers who've beaten the Pokemon League."])
            return
        if not opts:
            show(["Receptionist: These tournaments open once you've proved yourself: first the Pokemon League, then the "
                  "Unova Leaders Tournament!"])
            return
        if desk == "left" and first_visit(game):
            said = list(lines or []) + ["Receptionist: Welcome to the Driftveil Tournament! Clay entered you himself. Good luck!"]
            _say_then(state, said, lambda: begin(game, "driftveil", "single"))
            return
        rows = [(t["name"].upper(), t["key"]) for t in opts]

        def chose(key):
            if key is None:
                show(["Receptionist: Come back any time!"])
                return
            if key == "type":
                types = sorted({x.get("type") for x in data(game)["trainers"].values() if x.get("type")})
                game.change_state(PickListState(game, state, "WHICH TYPE?", [(ty.title(), ty) for ty in types],
                                                lambda ty: style(key, ty) if ty else show(["Receptionist: Come back any time!"])))
                return
            t = tournament(key)
            if t.get("style"):   # (a Download Tournament: its own style)
                said = [f"{t['name']}: a {t['style'].title()} Battle tournament, every Pokemon at Lv 50."]
                _say_then(state, said, lambda: begin(game, key, t["style"]))
                return
            style(key, None)

        def bye():
            show(["Receptionist: Come back any time!"])

        def style(key, kind):
            def go(s):
                if not s:
                    return bye()
                if key == "rental":
                    return ticket(key, s)
                if key == "rental_master":
                    return pick(key, s, None, rental_offer(game, None, master=True), [])
                begin(game, key, s, kind)
            game.change_state(PickListState(game, state, "BATTLE STYLE?", [("SINGLE", "single"), ("DOUBLE", "double"),
                                                                             ("TRIPLE", "triple"), ("ROTATION", "rotation")], go))

        def ticket(key, s):
            rows = [("RIGHT: SIX WEAK", "right"), ("MIDDLE: SIX STRONG", "middle"), ("LEFT: THREE OF EACH", "left")]
            game.change_state(PickListState(game, state, "WHICH TICKET?", rows,
                                            lambda tk: pick(key, s, tk, rental_offer(game, tk), []) if tk else bye()))

        def pick(key, s, tk, offer, chosen):
            """Pick your rentals one at a time from the six on offer."""
            if len(chosen) >= team_size(s):
                return begin(game, key, s, None, rental=chosen, ticket=tk)
            sets = data(game)["sets"]["rental"]
            rows = [(_set_label(game, sets[sid]), sid) for sid in offer if sid not in chosen]
            n = len(chosen) + 1
            game.change_state(PickListState(game, state, f"RENTAL {n} OF {team_size(s)}?", rows,
                                            lambda sid: pick(key, s, tk, offer, chosen + [sid]) if sid else bye()))
        game.change_state(PickListState(game, state, "WHICH TOURNAMENT?", rows, chose))
        return
    if ev.get("fight"):
        run = f.get("b2_pwt_run")
        if run:
            start_battle(game, run)
        else:
            show(lines or ["(The stadium is empty.)"])
        return
    show(lines or ["..."])


def _set_label(game, s):
    try:
        raw = game.loader.fetch_specific(int(s["species"]))
        nm = raw.get("display_name") or raw.get("name") or ""
    except Exception:
        nm = ""
    item = (s.get("item") or "").replace("_", " ").title()
    return (str(nm).upper() or "#%d" % s["species"]) + (f" @ {item}" if item else "")


def after_battle(game, info, won):
    """battle.py at a tournament battle's end: lines to say, or a function that goes on itself."""
    from src.world import battle_points as bp
    from src.states.overworld.area_transition import heal_team
    f = _flags(game)
    run = dict(f.get("b2_pwt_run") or {})
    swap_back(game)   # (a Rental or Mix battle: your own team back)
    game._pwt_mix_team = None
    heal_team(game)
    if not run:
        return ["..."]
    t = tournament(run["key"])
    if not won:
        f.pop("b2_pwt_run", None)
        shard = random.choice(SHARDS)
        game.story_manager.inventory[shard] = game.story_manager.inventory.get(shard, 0) + 1
        return lambda: _put(game, LOBBY, LOBBY_AT, (0, 1), ["Announcer: What a battle! But that's the end of the road this time.",
                                                            f"Receptionist: Thanks for taking part. Please take this: a "
                                                            f"{shard.replace('_', ' ').title()}!"])
    if run["round"] < 3:
        run["round"] += 1
        f["b2_pwt_run"] = run
        return lambda: to_stadium(game, run, ["Announcer: What a win! On to the %s!" % ("semifinal" if run["round"] == 2 else "final"),
                                              "Your Pokemon were healed."])
    f.pop("b2_pwt_run", None)
    f["b2_pwt_won_" + run["key"]] = wins(game, run["key"]) + 1
    if run["key"] == "type" and run.get("kind"):
        f["b2_pwt_type_" + str(run["kind"]).lower()] = True   # (Black 2's All Types Champ Medal: every Type Expert, 12-13)
    got = bp.add_bp(game.story_manager, t["bp"][0 if run["style"] == "single" else 1])
    said = [f"Announcer: And the winner of the {t['name']} is... {game.player_name}!",
            f"You earned {got} BP! You have {bp.bp(game.story_manager)} BP."]
    if run["key"] == "driftveil" and not f.get("b2_pwt_driftveil_won"):
        f["b2_pwt_driftveil_won"] = True
    from src.world import feats
    feats.note(game.story_manager, "pwt")
    return lambda: _put(game, LOBBY, LOBBY_AT, (0, 1), said)
