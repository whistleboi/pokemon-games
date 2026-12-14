"""The Battle Frontier's own rules (Hoenn G6b, 12-14; Emerald's, from Bulbapedia's Battle Arena / Battle Palace pages,
saved in sources/hoenn). A battle opts in with its battle_options; src/world/frontier.py sets them for its facilities (and
the Battle Tents', which share the rules). You still answer each sum: it decides how well the move goes, as everywhere.

The Battle Arena ("arena"): one on one, in the order entered - no switching, no items. Three turns; if both Pokemon still
stand, they're judged on Mind (a damaging move picked +1; Protect / Detect / Endure -1, Fake Out -1; Counter, Mirror Coat
and Bide 0), Skill (a move that works +1, super effective +2, not very effective -1; a miss or failure -2, except against
Protect / Detect) and Body (HP left against HP at the start). Each category's better side scores 2, a tie 1 each; the loser
leaves the battle (it faints), both on a draw.

The Battle Palace ("palace"): Pokemon battle on their own - no commands. Each turn the Nature picks a style (Attack,
Defense or Support; Emerald's table, its second column once HP is at half or below) and a move of that style; with none
of that style, a random move, and half the time it loafs around instead. At half HP or below its style changes, with
Emerald's line for the Nature. Your sums still count.

The Battle Factory ("rental"): rented Pokemon, not your own - see the Factory's part below."""
import random

# ---------------------------------------------------------------- the Arena
NO_MIND = {"COUNTER", "MIRROR-COAT", "BIDE"}
MIND_MINUS = {"PROTECT", "DETECT", "ENDURE", "FAKE-OUT"}
SHIELDS = ("protected itself!",)
FAILED = ("attack missed!", "avoided the attack", "But it failed!", "It doesn't affect")
ROUNDS = 3


def _arena(b):
    return bool((getattr(b, "battle_options", None) or {}).get("arena"))


def _bout(b):
    """This pairing's scores (a new pair starts afresh: HP at its start, the turn count, Mind and Skill for each)."""
    you, foe = getattr(b, "player_pokemon", None), getattr(b, "opponent_pokemon", None)
    key = (id(you), id(foe))
    bout = b.__dict__.get("_arena_bout")
    if not bout or bout["key"] != key:
        bout = {"key": key, "turns": 0, "mind": {id(you): 0, id(foe): 0}, "skill": {id(you): 0, id(foe): 0},
                "hp0": {id(you): max(1, b._hp(you)) if you else 1, id(foe): max(1, b._hp(foe)) if foe else 1}}
        b._arena_bout = bout
    return bout


def note_choice(b, mon, name):
    """Mind: the move picked this turn."""
    if not _arena(b) or mon is None:
        return
    from src.pokemon import moves as movelib
    n = str(name or "").upper()
    d = movelib.info(b.game, n)
    bout = _bout(b)
    if id(mon) not in bout["mind"]:
        return
    if n in MIND_MINUS:
        bout["mind"][id(mon)] -= 1
    elif n not in NO_MIND and (d.get("power") or 0) > 0:
        bout["mind"][id(mon)] += 1


def note_used(b, mon, name, lines):
    """Skill: how the move went (its lines)."""
    if not _arena(b) or mon is None:
        return
    bout = _bout(b)
    if id(mon) not in bout["skill"]:
        return
    text = " ".join(str(l) for l in lines or [])
    if any(s in text for s in SHIELDS):
        return
    if any(s in text for s in FAILED):
        bout["skill"][id(mon)] -= 2
    elif "super effective" in text:
        bout["skill"][id(mon)] += 2
    elif "not very effective" in text:
        bout["skill"][id(mon)] -= 1
    else:
        bout["skill"][id(mon)] += 1


def judge(b):
    """(your points, theirs) for the bout: 2 to the better side in Mind, Skill and Body, 1 each on a tie."""
    bout = _bout(b)
    you, foe = b.player_pokemon, b.opponent_pokemon
    body = {id(you): b._hp(you) / bout["hp0"][id(you)], id(foe): b._hp(foe) / bout["hp0"][id(foe)]}
    pts = [0, 0]
    for table in (bout["mind"], bout["skill"], body):
        a, c = table[id(you)], table[id(foe)]
        pts[0] += 2 if a > c else 1 if a == c else 0
        pts[1] += 2 if c > a else 1 if a == c else 0
    return pts


def arena_end_of_turn(b):
    """After the third turn of a bout with both standing: the judges' decision (the loser's HP to 0). Returns lines."""
    if not _arena(b) or b.player_hp <= 0 or b.opponent_hp <= 0:
        return []
    bout = _bout(b)
    bout["turns"] += 1
    if bout["turns"] < ROUNDS:
        return []
    you, foe = b.player_pokemon, b.opponent_pokemon
    mine, theirs = judge(b)
    yn, fn = you.display_name, foe.display_name
    lines = ["Referee: That's three turns! We now go to the judges' decision!",
             f"Judges: {yn} {mine} - {fn} {theirs}."]
    if mine >= theirs:
        lines.append(f"{fn} lost the judgment!" if mine > theirs else "It's a draw! Both leave the battle!")
        b._adjust_hp(foe, -b._hp(foe))
    if theirs >= mine:
        if mine != theirs:
            lines.append(f"{yn} lost the judgment!")
        b._adjust_hp(you, -b._hp(you))
    b._arena_bout = None
    return lines


# ---------------------------------------------------------------- the Palace
# (Nature: Attack, Defense, Support above half HP; then at half or below) - Bulbapedia's Battle Palace table
STYLE = {
    "HARDY": ((61, 7, 32), (61, 7, 32)), "LONELY": ((20, 25, 55), (84, 8, 8)), "BRAVE": ((70, 15, 15), (32, 60, 8)),
    "ADAMANT": ((38, 31, 31), (70, 15, 15)), "NAUGHTY": ((20, 70, 10), (70, 22, 8)), "BOLD": ((30, 20, 50), (32, 58, 10)),
    "DOCILE": ((56, 22, 22), (56, 22, 22)), "RELAXED": ((25, 15, 60), (75, 15, 10)), "IMPISH": ((69, 6, 25), (28, 55, 17)),
    "LAX": ((35, 10, 55), (29, 6, 65)), "TIMID": ((62, 10, 28), (30, 20, 50)), "HASTY": ((58, 37, 5), (88, 6, 6)),
    "SERIOUS": ((34, 11, 55), (29, 11, 60)), "JOLLY": ((35, 5, 60), (35, 60, 5)), "NAIVE": ((56, 22, 22), (56, 22, 22)),
    "MODEST": ((35, 45, 20), (34, 60, 6)), "MILD": ((44, 50, 6), (34, 6, 60)), "QUIET": ((56, 22, 22), (56, 22, 22)),
    "BASHFUL": ((30, 58, 12), (30, 58, 12)), "RASH": ((30, 13, 57), (27, 6, 67)), "CALM": ((40, 50, 10), (25, 62, 13)),
    "GENTLE": ((18, 70, 12), (90, 5, 5)), "SASSY": ((88, 6, 6), (22, 20, 58)), "CAREFUL": ((42, 50, 8), (42, 5, 53)),
    "QUIRKY": ((56, 22, 22), (56, 22, 22)),
}
STYLE_LINE = {}
for _n in ("LONELY", "ADAMANT", "NAUGHTY", "RELAXED", "HASTY", "GENTLE"):
    STYLE_LINE[_n] = "A glint appears in {}'s eyes!"
for _n in ("BRAVE", "BOLD", "IMPISH", "JOLLY", "MODEST", "CALM"):
    STYLE_LINE[_n] = "{} is getting into position!"
for _n in ("LAX", "TIMID", "MILD", "RASH", "SASSY", "CAREFUL"):
    STYLE_LINE[_n] = "{} began growling deeply!"
CALLERS = {"METRONOME", "ASSIST", "MIRROR-MOVE", "SLEEP-TALK", "NATURE-POWER", "COPYCAT", "ME-FIRST"}
DEFENSE_TARGETS = {"user", "users-field", "entire-field", "user-and-allies", "user-or-ally", "all-allies"}


def _palace(b):
    return bool((getattr(b, "battle_options", None) or {}).get("palace"))


def style_of(game, name):
    """"attack" / "defense" / "support" for a move, as the Battle Palace sorts them."""
    from src.pokemon import moves as movelib
    n = str(name or "").upper()
    d = movelib.info(game, n)
    if n in ("COUNTER", "MIRROR-COAT") or n in CALLERS:
        return "support"
    if (d.get("power") or 0) > 0 or str(d.get("category") or "").upper() != "STATUS":
        return "attack"
    return "defense" if d.get("target") in DEFENSE_TARGETS else "support"


def nature_of(mon):
    return str(getattr(mon, "nature", "") or "HARDY").upper()


def low(b, mon):
    return b._hp(mon) * 2 <= max(1, b._max_hp(mon))


def pick(b, mon, rng=random):
    """The move this Pokemon picks on its own (its Nature's style), or None: it loafs around this turn."""
    moves = list(b._battle_moves(mon)) or ["STRUGGLE"]
    weights = STYLE.get(nature_of(mon), STYLE["HARDY"])[1 if low(b, mon) else 0]
    style = rng.choices(("attack", "defense", "support"), weights=weights)[0]
    fits = [m for m in moves if style_of(b.game, m) == style]
    if fits:
        return rng.choice(fits)
    return None if rng.random() < 0.5 else rng.choice(moves)


def fight(b):
    """FIGHT in the Palace: your Pokemon picks its own move, then your sum."""
    mon = b.player_pokemon
    name = pick(b, mon)
    b.phase = "MENU"
    if name is None:
        b.chosen_move = "SPLASH"   # (it loafs: nothing happens - your sum still comes, as every turn)
        b.show_message([f"{mon.display_name} appears incapable of using its power!"], callback=b.start_math_phase)
        return
    b.chosen_move = name
    b.show_message([f"{mon.display_name} decided to use {name.replace('-', ' ').title()}!"], callback=b.start_math_phase)


def palace_end_of_turn(b):
    """At half HP or below, once per Pokemon: its style changes, with its Nature's line."""
    if not _palace(b):
        return []
    lines, said = [], b.__dict__.setdefault("_palace_said", set())
    for mon in (b.player_pokemon, b.opponent_pokemon):
        if mon is None or id(mon) in said or b._hp(mon) <= 0 or not low(b, mon):
            continue
        said.add(id(mon))
        lines.append(STYLE_LINE.get(nature_of(mon), "{} is eager for more!").format(mon.display_name))
    return lines


def turn_end(b):
    """The rules' lines at a turn's end (battle.py, beside the weather's): the Palace's style changes, the Arena's judges."""
    return palace_end_of_turn(b) + arena_end_of_turn(b)


def ai_choose(b, attacker):
    """The opponent's move under the Palace's rule (its Nature picks; loafing: Splash), else None (the normal AI)."""
    if not _palace(b):
        return None
    return pick(b, attacker) or "SPLASH"


# ---------------------------------------------------------------- the Factory
# The Battle Factory ("rental"): you battle with rented Pokemon, not your own. A streak starts with six to choose three
# from; after each win you may swap one of yours for one of the team you just beat. They're as strong as your opponents
# (the foes' top level, which they all share), healed before each battle, and handed back when the streak ends. Your own team waits at the counter.
RENTAL_PICK, RENTAL_TEAM = 6, 3


def _f(game):
    return game.story_manager.story_flags


def rentals(game, fac):
    return list(_f(game).get(f"frontier_{fac}_rentals") or [])


def clear(game, fac):
    for k in ("rentals", "foe_next", "foe_last", "swap"):
        _f(game).pop(f"frontier_{fac}_{k}", None)


def _name(game, pid):
    try:
        return str(game.loader.fetch_specific(int(pid)).get("name", pid)).replace("-", " ").title()
    except Exception:
        return str(pid)


def make(game, ids, level):
    from src.pokemon.data import Pokemon
    team = []
    for pid in ids:
        p = Pokemon(game.loader.fetch_specific(int(pid)), game.assets, size_mult=2.5)
        p.level = int(level)
        p.current_hp = p.get_max_hp()
        p.frontier_rental = True
        team.append(p)
    return team


def rental_apply(b, foes):
    """(battle.py, as the battle is set up) your rentals stand in for your team; every Pokemon in the battle at one level
    ("flat_level", else the foes' top level)."""
    opts = getattr(b, "battle_options", None) or {}
    ids, flat = opts.get("rental"), opts.get("flat_level")
    b._rental_saved = None
    if __import__("src.world.frontier_hall", fromlist=["apply"]).apply(b):   # (Sinnoh's Battle Hall: your one entered Pokemon)
        return
    if __import__("src.world.frontier_castle", fromlist=["apply"]).apply(b):   # (Sinnoh's Battle Castle: your three, rented items)
        return
    if __import__("src.world.frontier_arcade", fromlist=["apply"]).apply(b):   # (Sinnoh's Battle Arcade: your three, the board's event)
        return
    if not ids and not flat:
        return
    story = b.game.story_manager
    lv = int(flat) if flat else max([getattr(p, "level", 50) or 50 for p in (foes or []) if p is not None] or [50])
    for p in foes or []:   # (one level for every Pokemon in the battle, as the Factory's rooms have)
        if p is not None:
            p.level = lv
            p.current_hp = p.get_max_hp()
    if not ids:   # ("flat_level" alone: the foes at that level - the Battle Tents' Lv 30)
        return
    b._rental_saved = story.player_team
    story.player_team = make(b.game, ids, lv)


def rental_restore(b):
    __import__("src.world.frontier_castle", fromlist=["restore"]).restore(b)   # (the Battle Castle: your own held items back)
    __import__("src.world.frontier_arcade", fromlist=["restore"]).restore(b)   # (the Battle Arcade: items and levels back)
    if getattr(b, "_rental_saved", None) is not None:
        b.game.story_manager.player_team = b._rental_saved
        b._rental_saved = None


def counter(state, game, fac, then):
    """At the Factory's counter, before the next battle: choose your rentals (a new streak), or swap one after a win.
    Returns True when it's asking (then() goes on to the battle), False when there's nothing to ask."""
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    if fac == "stower":   # (Sinnoh's Battle Tower: which room - Single, Double or Multi; src/world/frontier_tower.py)
        return __import__("src.world.frontier_tower", fromlist=["counter"]).counter(state, game, then)
    if fac == "sarcade":   # (Sinnoh's Battle Arcade: the game board before each battle - src/world/frontier_arcade.py)
        return __import__("src.world.frontier_arcade", fromlist=["counter"]).counter(state, game, then)
    if fac == "scastle":   # (Sinnoh's Battle Castle: Castle Points, rentals, a look at the foe - src/world/frontier_castle.py)
        return __import__("src.world.frontier_castle", fromlist=["counter"]).counter(state, game, then)
    if fac == "shall":   # (Sinnoh's Battle Hall: enter one Pokemon, then pick a type - src/world/frontier_hall.py)
        return __import__("src.world.frontier_hall", fromlist=["counter"]).counter(state, game, then)
    if fac == "sfactory" and not rentals(game, fac) and not getattr(state, "_factory_room", False):   # (Sinnoh's Factory:
        def rest():                                                                     #  Single or Double Battles, G9-6)
            state._factory_room = True
            try:
                return counter(state, game, fac, then)
            finally:
                state._factory_room = False
        return __import__("src.world.frontier_tower", fromlist=["factory_counter"]).factory_counter(state, game, then, rest)
    flags = _f(game)
    if not rentals(game, fac):
        from src.world import frontier
        offer = frontier._team(game, frontier._groups(game, fac), n=RENTAL_PICK, fac=fac)
        chosen = []

        def ask():
            rows = [(_name(game, p), p) for p in offer if p not in chosen]
            game.change_state(PickListState(game, game.current_state, f"RENTAL {len(chosen) + 1} OF {RENTAL_TEAM}", rows, took))

        def took(v):
            if v is None:   # (backing out: the rest are picked for you, in order)
                v = next(p for p in offer if p not in chosen)
            chosen.append(v)
            if len(chosen) < RENTAL_TEAM:
                return ask()
            flags[f"frontier_{fac}_rentals"] = list(chosen)
            _say_then(game.current_state, [f"Your rentals: {', '.join(_name(game, p) for p in chosen)}. Good luck!"], then)
        from src.world import frontier as _fr   # (the Frontier's Factory, or Slateport's Battle Tent)
        _say_then(state, [f"Here at the {_fr.NAMES.get(fac, 'Battle Factory')} you battle with rental Pokemon. Choose three of these six!"], ask)
        return True
    foes = list(flags.get(f"frontier_{fac}_foe_last") or [])
    if flags.get(f"frontier_{fac}_swap") and foes:
        flags[f"frontier_{fac}_swap"] = False
        mine = rentals(game, fac)

        def take(v):
            if v is None:
                return then()
            give_rows = [(_name(game, p), i) for i, p in enumerate(mine)]

            def give(i):
                if i is None:
                    return then()
                mine[i] = v
                flags[f"frontier_{fac}_rentals"] = mine
                _say_then(game.current_state, [f"You swapped for {_name(game, v)}! Your rentals: "
                                               f"{', '.join(_name(game, p) for p in mine)}."], then)
            game.change_state(PickListState(game, game.current_state, "GIVE WHICH?", give_rows, give))
        _say_then(state, ["Would you like to swap one of your rentals for one of the Pokemon you just beat?"],
                  lambda: game.change_state(PickListState(game, game.current_state, "TAKE WHICH? (CANCEL: KEEP YOURS)",
                                                          [(_name(game, p), p) for p in foes], take)))
        return True
    return False
