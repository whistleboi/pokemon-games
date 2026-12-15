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
        rent = pid if isinstance(pid, dict) else {}   # (a rental with its own set - {"id", "moves", "held"}: Alola's Battle Agency, 12-14)
        pid = rent.get("id", pid)
        p = Pokemon(game.loader.fetch_specific(int(pid)), game.assets, size_mult=2.5)
        if rent.get("moves"):
            p.preset_moves, p.moves = list(rent["moves"]), []
        if rent.get("held"):
            p.held_item = rent["held"]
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
    if opts.get("team_only"):   # (the Battle Dome: the two of your three you picked for this round)
        story = b.game.story_manager
        b._rental_saved = story.player_team
        story.player_team = [story.player_team[i] for i in opts["team_only"] if 0 <= i < len(story.player_team)]
        return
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


# ---------------------------------------------------------------- the Dome
# The Battle Dome (Hoenn G8, 12-14; Bulbapedia's Battle Dome page, Emerald's rules): every challenge is a tournament of 16
# Trainers, four rounds. Before each round you see your opponent's card - their Pokemon, how strong a seed they are, how
# they battle (from their moves) and how they raise their Pokemon - then both sides pick two of their three. You enter your
# first three Pokemon. Seeds come from each team's strength (base stat totals, and the types times the level / 20); the
# bracket is Emerald's (1 v 9, 13 v 5, 8 v 16, 12 v 4 | 3 v 11, 15 v 7, 6 v 14, 10 v 2). Battles between two other
# Trainers aren't played: each scores its moves' type matchups, its base stats / 10, its seed - 1 and 0-31 by chance.
# Dome Ace Tucker enters as the 2nd seed and never loses to another Trainer, so you meet him in the final - of your 2nd
# tournament for the Silver Symbol, your 3rd after that for the Gold (DOME_FIRST / DOME_AGAIN wins, then his battle).
DOME_FIRST, DOME_AGAIN = 7, 11
ROUNDS_DOME = 4
SEED_AT = [1, 9, 13, 5, 8, 16, 12, 4, 3, 11, 15, 7, 6, 14, 10, 2]   # (the seed in each of the bracket's 16 slots)
ROUND_NAMES = ["the first round", "the quarterfinals", "the semifinals", "the final"]
# (the Trainer card's move styles: Bulbapedia's flag lists, the names as moves.json has them)
DOME_LISTS = {
    "no_damage": {"COVET", "OVERHEAT", "LUSTER-PURGE", "MIST-BALL", "HEAT-WAVE", "MIRROR-COAT", "MAGNITUDE", "SACRED-FIRE",
                  "SNORE", "THIEF", "DREAM-EATER", "COUNTER"},
    "risky": {"EXPLOSION", "SPITE", "PERISH-SONG", "DESTINY-BOND"},
    "heal_also": {"INGRAIN", "LEECH-LIFE", "DREAM-EATER", "REFRESH", "SWALLOW", "WISH"},
    "defensive": {"COUNTER", "DOUBLE-TEAM", "HARDEN", "MINIMIZE", "SMOKESCREEN", "WITHDRAW", "DEFENSE-CURL", "BARRIER",
                  "LIGHT-SCREEN", "REFLECT", "AMNESIA", "ACID-ARMOR", "SHARPEN", "CONVERSION", "SUBSTITUTE", "PROTECT",
                  "DETECT", "ENDURE", "SAFEGUARD", "MIRROR-COAT", "INGRAIN", "MAGIC-COAT", "IRON-DEFENSE"},
    "status_not": {"PERISH-SONG", "CONFUSE-RAY", "TEETER-DANCE", "IMPRISON", "GLARE", "SWAGGER", "FLATTER", "SWEET-KISS",
                   "GRASS-WHISTLE", "HYPNOSIS"},
    "combo": {"SWORDS-DANCE", "WHIRLWIND", "HYDRO-PUMP", "SURF", "LEECH-SEED", "SOLAR-BEAM", "HYPNOSIS", "MEDITATE",
              "FOCUS-ENERGY", "DREAM-EATER", "REST", "NIGHTMARE", "SNORE", "REVERSAL", "BELLY-DRUM", "SPIKES", "LOCK-ON",
              "SLEEP-TALK", "BATON-PASS", "MORNING-SUN", "SYNTHESIS", "MOONLIGHT", "RAIN-DANCE", "SUNNY-DAY", "STOCKPILE",
              "SPIT-UP", "SWALLOW", "CHARGE", "INGRAIN", "YAWN", "BULK-UP", "CALM-MIND", "DRAGON-DANCE"},
    "raise_not": {"BARRIER", "BULK-UP", "CURSE", "COSMIC-POWER", "HOWL", "IRON-DEFENSE", "TAIL-GLOW"},
    "lower_not": {"TICKLE", "CHARM", "MEMENTO", "FAKE-TEARS", "METAL-SOUND", "SCARY-FACE", "FLASH"},
    "rare": {"PAY-DAY", "MIMIC", "METRONOME", "MIRROR-MOVE", "DREAM-EATER", "TRANSFORM", "SPLASH", "SUBSTITUTE", "SKETCH",
             "THIEF", "SPITE", "PAIN-SPLIT", "BATON-PASS", "HIDDEN-POWER", "FUTURE-SIGHT", "BEAT-UP", "MEMENTO", "FOLLOW-ME",
             "HELPING-HAND", "TRICK", "ASSIST", "SKILL-SWAP", "IMPRISON", "SNATCH", "SECRET-POWER", "CAMOUFLAGE", "DOOM-DESIRE"},
    "lucky": {"COUNTER", "FISSURE", "METRONOME", "MIRROR-MOVE", "SKETCH", "ZAP-CANNON", "SLEEP-TALK", "PRESENT",
              "DYNAMIC-PUNCH", "ASSIST", "MAGIC-COAT", "REVENGE", "IMPRISON", "SNATCH", "SHEER-COLD"},
    "popular": {"SWORDS-DANCE", "FLAMETHROWER", "SURF", "ICE-BEAM", "HYPER-BEAM", "SOLAR-BEAM", "THUNDERBOLT", "EARTHQUAKE",
                "PSYCHIC", "EXPLOSION", "PROTECT"},
    "strong": {"FLAMETHROWER", "SURF", "ICE-BEAM", "HYPER-BEAM", "SOLAR-BEAM", "THUNDERBOLT", "THUNDER", "PSYCHIC",
               "SELF-DESTRUCT", "EGG-BOMB", "FIRE-BLAST", "SKULL-BASH", "DREAM-EATER", "SKY-ATTACK", "CRABHAMMER"},
    "accurate_also": {"SOFT-BOILED", "FOLLOW-ME", "CHARGE", "WISH", "ASSIST", "INGRAIN", "RECYCLE", "REFRESH", "CAMOUFLAGE",
                      "TAIL-GLOW", "SLACK-OFF"},
    "powerful": {"HYDRO-PUMP", "BLIZZARD", "HYPER-BEAM", "SOLAR-BEAM", "THUNDER", "EARTHQUAKE", "SELF-DESTRUCT", "EGG-BOMB",
                 "FIRE-BLAST", "SKY-ATTACK", "EXPLOSION", "AEROBLAST", "ZAP-CANNON", "SACRED-FIRE", "ERUPTION", "BLAST-BURN",
                 "HYDRO-CANNON", "METEOR-MASH", "OVERHEAT", "FRENZY-PLANT", "VOLT-TACKLE", "DOOM-DESIRE", "PSYCHO-BOOST"},
    "effects_also": {"PAY-DAY", "TOXIC", "THIEF", "SWAGGER", "UPROAR", "KNOCK-OFF", "COVET", "PSYCHO-BOOST"},
}
# (the card's second line: Emerald's list, read top to bottom - the first whose need is met)
DOME_STYLES = [
    ("Willing to risk total disaster at times.", {"risky": 1}),
    ("Skilled at enduring long battles.", {"healing": 2, "status": 1, "defensive": 2}),
    ("Varies tactics to suit the opponent.", {"combo": 1, "raise": 1, "lower": 1, "healing": 1, "status": 1, "defensive": 1}),
    ("Has a tough winning pattern.", {"combo": 3}),
    ("Occasionally uses a very rare move.", {"rare": 2}),
    ("Uses startling and disruptive moves.", {"rare": 1}),
    ("Constantly watches HP in battle.", {"healing": 3}),
    ("Good at storing then loosing power.", {"raise": 1, "healing": 1}),
    ("Skilled at enfeebling foes.", {"lower": 1, "status": 1}),
    ("Prefers tactics that rely on luck.", {"lucky": 2}),
    ("Attacks with a regal atmosphere.", {"raise": 1, "healing": 1, "defensive": 1, "popular": 1, "strong": 1}),
    ("Attacks with powerful, low-PP moves.", {"low_pp": 3}),
    ("Skilled at enfeebling, then attacking.", {"raise": 1, "status": 1}),
    ("Battles while enduring all attacks.", {"healing": 2, "defensive": 2}),
    ("Skilled at upsetting foes emotionally.", {"status": 2}),
    ("Uses strong and straightforward moves.", {"strong": 3, "accurate": 3}),
    ("Aggressively uses strong moves.", {"strong": 4}),
    ("Battles while cleverly dodging attacks.", {"defensive": 3}),
    ("Skilled at using upsetting attacks.", {"lower": 2, "status": 2}),
    ("Uses many popular moves.", {"popular": 3, "powerful": 3}),
    ("Has moves for powerful combinations.", {"combo": 2}),
    ("Uses high-probability attacks.", {"healing": 1, "accurate": 3}),
    ("Aggressively uses spectacular moves.", {"powerful": 4}),
    ("Emphasizes offense over defense.", {"damaging": 7}),
    ("Emphasizes defense over offense.", {"defensive": 4}),
    ("Attacks quickly with strong moves.", {"popular": 2, "strong": 4}),
    ("Often uses moves with added effects.", {"effects": 4}),
]
STAT_WORDS = {"HP": "HP", "ATTACK": "Attack", "DEFENSE": "Defense", "SPATK": "Sp. Atk", "SPDEF": "Sp. Def", "SPEED": "Speed"}
# (Tucker's own sets, Bulbapedia: Silver, then Gold)
TUCKER = (
    [(260, "FOCUS_BAND", ["SURF", "EARTHQUAKE", "ICE-BEAM", "COUNTER"], "BRAVE", {"HP": 152, "ATTACK": 152, "DEFENSE": 106, "SPATK": 100}),
     (373, "LUM_BERRY", ["EARTHQUAKE", "BRICK-BREAK", "DRAGON-CLAW", "AERIAL-ACE"], "ADAMANT", {"HP": 152, "ATTACK": 152, "DEFENSE": 106, "SPEED": 100}),
     (6, "WHITE_HERB", ["OVERHEAT", "ROCK-SLIDE", "AERIAL-ACE", "EARTHQUAKE"], "QUIET", {"HP": 100, "ATTACK": 152, "DEFENSE": 106, "SPEED": 152})],
    [(260, "LEFTOVERS", ["SURF", "EARTHQUAKE", "ICE-BEAM", "MIRROR-COAT"], "BRAVE", {"HP": 252, "ATTACK": 252, "DEFENSE": 6}),
     (376, "QUICK_CLAW", ["PSYCHIC", "METEOR-MASH", "EARTHQUAKE", "PROTECT"], "BRAVE", {"HP": 252, "ATTACK": 252, "DEFENSE": 6}),
     (380, "CHESTO_BERRY", ["THUNDERBOLT", "PSYCHIC", "CALM-MIND", "REST"], "MODEST", {"HP": 252, "DEFENSE": 252, "SPEED": 6})])


def _raw(game, pid):
    return game.loader.fetch_specific(int(pid))


def _types(game, pid):
    return [str(t).upper() for t in (_raw(game, pid).get("types") or [])]


def _bst(game, pid):
    return sum(int(v or 0) for v in (_raw(game, pid).get("stats") or {}).values())


def _chart(game):
    from src.pokemon.mechanics import TypeAdvantage
    return TypeAdvantage(game.loader.area_data.get("TYPE_CHART", {}))


def dome_team(game):
    """The three you enter: your first three Pokemon (not Eggs). Their places in your party."""
    return [i for i, p in enumerate(game.story_manager.player_team) if p is not None and not getattr(p, "is_egg", False)][:3]


def rank(game, ids, level):
    """A team's strength for the seeding: base stat totals, plus the number of types times the top level / 20."""
    types = {t for pid in ids for t in _types(game, pid)}
    return sum(_bst(game, pid) for pid in ids) + len(types) * int(level or 50) / 20


def _affinity(game, attack_types, foe_ids, scores):
    """Emerald's type-matchup points for attacks of these types against a team (scores: normal, x2, x4, resisted,
    x1/4, none)."""
    chart, pts = _chart(game), 0
    for at in attack_types:
        for pid in foe_ids:
            m = chart.get_multiplier(at, _types(game, pid))
            pts += (scores[5] if m == 0 else scores[2] if m >= 4 else scores[1] if m >= 2 else scores[0] if m == 1
                    else scores[4] if m <= 0.25 else scores[3])
    return pts


def _lv(game):
    from src.world import levels
    return max(levels.trainer_team_levels(game, game.story_manager.current_area_key, 3, False) or [50])


def _moves_at(game, pid, level):
    from src.pokemon import moves as movelib
    from src.pokemon.data import Pokemon
    p = Pokemon(_raw(game, pid), game.assets)
    p.level = int(level)
    return list(movelib.default_moves(game, p))


def bracket(game, fac):
    return _f(game).get(f"frontier_{fac}_bracket")


def new_bracket(game, fac, tucker=False):
    """A new tournament: 15 Frontier Trainers (Tucker one of them when he's due) and you, seeded and placed."""
    from src.world import frontier
    lv = _lv(game)
    yours = [int(getattr(game.story_manager.player_team[i], "id", 0)) for i in dome_team(game)]
    people = [{"name": "YOU", "you": True, "team": yours}]
    seen = set()
    while len(people) < 16:
        t = frontier.next_plain(game, fac)
        if t["name"] in seen:
            continue
        seen.add(t["name"])
        people.append({"name": t["name"], "class": t["class"], "sprite": t["sprite"], "team": list(t["team"])[:3]})
    if tucker:
        title, sprite, _s, _g, _sym = frontier.BRAINS[fac]
        gold = bool(_f(game).get(f"frontier_{fac}_silver"))
        people[-1] = {"name": title, "class": "FRONTIER_BRAIN", "sprite": sprite, "tucker": True,
                      "team": [s[0] for s in TUCKER[1 if gold else 0]]}
    for p in people:
        p["rank"] = rank(game, p["team"], lv)
    # (the higher rank first; on a tie you win it, and Tucker against any other Trainer)
    order = sorted(people, key=lambda p: (-p["rank"], 0 if p.get("you") else 1 if p.get("tucker") else 2))
    if tucker:   # (he's always the 2nd seed in the tournaments where you may meet him)
        tk = next(p for p in order if p.get("tucker"))
        order.remove(tk)
        order.insert(1, tk)
    for s, p in enumerate(order, 1):
        p["seed"] = s
    by_seed = {p["seed"]: p for p in order}
    b = {"slots": [by_seed[s] for s in SEED_AT], "alive": [True] * 16, "round": 0, "lv": lv}
    _f(game)[f"frontier_{fac}_bracket"] = b
    return b


def _you_slot(b):
    return next(i for i, p in enumerate(b["slots"]) if p.get("you"))


def opponent_slot(b):
    """Your opponent this round: the one still in the other half of your block."""
    r, me = b["round"], _you_slot(b)
    size = 2 ** (r + 1)
    start = me // size * size
    half = range(start + size // 2, start + size) if me < start + size // 2 else range(start, start + size // 2)
    return next(i for i in half if b["alive"][i])


def _cpu_score(game, p, foe):
    types = {t for pid in p["team"] for t in _types(game, pid)}
    return (_affinity(game, types, foe["team"], (4, 12, 20, 0, -8, -16)) + sum(_bst(game, pid) for pid in p["team"]) // 10
            + p["seed"] - 1 + random.randint(0, 31))


def play_round(game, fac):
    """After your win: your opponent is out, the round's other battles decided; the next round. Returns result lines."""
    b = bracket(game, fac)
    if not b:
        return []
    r = b["round"]
    b["alive"][opponent_slot(b)] = False
    size, me, out = 2 ** (r + 1), _you_slot(b), []
    for start in range(0, 16, size):
        if start <= me < start + size:
            continue
        a = next(i for i in range(start, start + size // 2) if b["alive"][i])
        c = next(i for i in range(start + size // 2, start + size) if b["alive"][i])
        pa, pc = b["slots"][a], b["slots"][c]
        if pa.get("tucker") or pc.get("tucker"):
            win = a if pa.get("tucker") else c
        else:
            sa, sc = _cpu_score(game, pa, pc), _cpu_score(game, pc, pa)
            win = a if (sa, -pa["seed"]) > (sc, -pc["seed"]) else c
        lose = c if win == a else a
        b["alive"][lose] = False
        out.append(f"{b['slots'][win]['name']} beat {b['slots'][lose]['name']}")
    b["round"] = r + 1
    if b["round"] >= ROUNDS_DOME:
        _f(game).pop(f"frontier_{fac}_bracket", None)
        return []
    return [f"The other results: {'; '.join(out)}."] if out else []


def potential(seed, tucker=False):
    if tucker:
        return "The Dome Ace, the Battle Dome's superstar - unbeatable so far!"
    return ("The favourite to win the whole tournament!" if seed <= 2 else "A strong contender with great potential." if seed <= 4
            else "Has the potential to go far." if seed <= 8 else "Could be a dark horse." if seed <= 12
            else "Little is expected - can they cause an upset?")


def style(game, moves):
    """Emerald's description of how a Trainer battles, from their Pokemon's moves (Bulbapedia's table)."""
    from src.pokemon import moves as movelib
    L, n = DOME_LISTS, {}

    def add(k):
        n[k] = n.get(k, 0) + 1
    for name in moves:
        d = movelib.info(game, name)
        meta, cat = str(d.get("category_meta") or ""), str(d.get("category") or "").upper()
        dmg = (d.get("power") or 0) > 0 or meta.startswith("damage")
        stats = d.get("stat_changes") or []
        if dmg and name not in L["no_damage"]:
            add("damaging")
        if name in L["risky"]:
            add("risky")
        if (meta == "heal" and name != "RECOVER") or name in L["heal_also"]:
            add("healing")
        if name in L["defensive"]:
            add("defensive")
        if (cat == "STATUS" and meta in ("ailment", "swagger") and name not in L["status_not"]) or name in ("BIND", "CONSTRICT"):
            add("status")
        if name in L["combo"]:
            add("combo")
        if (cat == "STATUS" and any(v > 0 for _s, v in stats) and d.get("target") == "user" and name not in L["raise_not"]) or name == "PSYCH-UP":
            add("raise")
        if (cat == "STATUS" and any(v < 0 for _s, v in stats) and name not in L["lower_not"]) or name in ("SPIDER-WEB", "GLARE", "MUD-SLAP"):
            add("lower")
        for k in ("rare", "lucky", "popular", "strong", "powerful"):
            if name in L[k]:
                add(k)
        if (d.get("pp") or 99) <= 5:
            add("low_pp")
        if name in L["accurate_also"] or (d.get("target") not in ("user", None) and d.get("accuracy") in (100, None)
                                          and not (dmg and d.get("accuracy") is None) and name != "PSYCH-UP"):
            add("accurate")
        if name in L["effects_also"] or (dmg and ((d.get("ailment_chance") or 0) > 0 or (d.get("stat_chance") or 0) > 0)):
            add("effects")
    for words, need in DOME_STYLES:
        if all(n.get(k, 0) >= v for k, v in need.items()):
            return words
    return "Uses a well-balanced mix of moves."


def raising(game, ids, evs=None):
    """How they raise their Pokemon: a stat that is a big share of the team's effort values (30%, Emerald's rule - Tucker's
    own) is emphasized; the Frontier's other Trainers have none here, so their base stats stand in (20%). Else well balanced."""
    tot = {k: 0 for k in STAT_WORDS}
    for i, pid in enumerate(ids):
        for k, v in ((evs[i] if evs else None) or _raw(game, pid).get("stats") or {}).items():
            if k in tot:
                tot[k] += int(v or 0)
    s = sum(tot.values()) or 1
    big = [k for k in STAT_WORDS if tot[k] / s >= (0.3 if evs else 0.2)]
    if big:
        return f"Emphasizes {' and '.join(STAT_WORDS[k] for k in big[-2:])}."
    return "Raises Pokemon in a well-balanced way."


def choose_two(game, foe_ids, your_ids, moves):
    """The Trainer's two of three (Emerald's way): each scored on its attacks' types against your three, by the offensive
    or the defensive count (one at random; the other if all three tie); the top two - 40% of the time the better leads."""
    from src.pokemon import moves as movelib

    def atk_types(pid):
        return [movelib.info(game, m).get("type") for m in moves.get(str(pid)) or []
                if (movelib.info(game, m).get("power") or 0) > 0] or _types(game, pid)
    ways = [(2, 4, 8, 0, 0, 0), (0, -2, -4, 2, 4, 8)]
    random.shuffle(ways)
    for way in ways:
        sc = {pid: _affinity(game, [t for t in atk_types(pid) if t], your_ids, way) for pid in foe_ids}
        if len(set(sc.values())) > 1:
            break
    else:
        return random.sample(list(foe_ids), 2)
    top = sorted(foe_ids, key=lambda pid: (-sc[pid], random.random()))[:2]
    return top if random.random() < 0.4 else top[::-1]


def dome_card(game, fac, info):
    """The Trainer card's lines before a round."""
    from src.world import frontier
    b = bracket(game, fac) or {}
    r = b.get("round", 0)
    slot = b["slots"][opponent_slot(b)] if b else {}
    team = list(info.get("_dome_three") or info.get("team") or [])
    lines = [f"The Battle Dome tournament - {ROUND_NAMES[min(r, 3)]}! Your opponent: {info['name']}"
             + (f" (seed {slot.get('seed')})." if slot.get("seed") else "."),
             f"Their Pokemon: {', '.join(_name(game, p) for p in team)}.",
             potential(slot.get("seed", 2), tucker=frontier.brain_next(game, fac)),
             style(game, [m for ms in (info.get("movesets") or {}).values() for m in ms]),
             raising(game, team, info.get("_dome_evs")),
             "Both sides choose two of their three Pokemon. Which two will you send out?"]
    return lines


def dome_counter(state, game, fac, info, then):
    """Before a round: the opponent's card, then your two of three (the battle's "team_only"). then() starts it."""
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    three = dome_team(game)
    team = game.story_manager.player_team
    chosen = []

    def ask():
        rows = [(f"{team[i].display_name} Lv{team[i].level}", i) for i in three if i not in chosen]
        if chosen:   # (the list keeps a picture of the screen behind it: the map's, not the first list's)
            try:
                state.draw()
            except Exception:
                pass
        game.change_state(PickListState(game, state, "FIRST POKEMON" if not chosen else "SECOND POKEMON", rows, took))

    def took(v):
        if v is None:   # (backing out: the rest picked for you, in order)
            v = next(i for i in three if i not in chosen)
        chosen.append(v)
        if len(chosen) < 2:
            return ask()
        info.setdefault("battle_options", {})["team_only"] = list(chosen)
        then()
    _say_then(state, dome_card(game, fac, info), ask)


# ---------------------------------------------------------------- the Pike
# The Battle Pike (Hoenn G8b, 12-14; Bulbapedia's Battle Pike page, Emerald's rules): a pass is seven rooms, and before each
# you choose one of three paths. Each room holds one of eight events, each as likely (those that can't happen left out):
# a Trainer (three Pokemon); two Trainers with one each, a Double Battle (not with two of yours down); a tougher Trainer who
# heals your team if you win; a wild Pokemon in a long corridor; nobody (small talk); a Gentleman whose Timid Kirlia or
# Dusclops gives one, two or all three of yours a status (by pass: 1-5, 6-10, later; Emerald's odds and immunities); a
# Gentleman who heals one or two; the receptionist who heals all three. No healing otherwise - not even between battles.
# The lady by the paths names one and hints at it (Emerald's four hints, each one of two events; the other paths can't be
# either). You enter your first three Pokemon. Pike Queen Lucy waits in the last room once you've made it through two
# passes in a row (Silver), then ten (Gold) - "From every path I sense a dreadful presence...".
PIKE_ROOMS, PIKE_FIRST, PIKE_AGAIN = 7, 2, 10
PIKE_EVENTS = ("single", "double", "hard", "wild", "none", "status", "heal_some", "heal_all")
PIKE_HINTS = (("For some odd reason, I felt a wave of nostalgia coming from it...", ("status", "heal_some")),
              ("Is it... A Trainer? I sense the presence of people...", ("single", "heal_all")),
              ("It seems to have the distinct aroma of Pokemon wafting around it...", ("wild", "hard")),
              ("I seem to have heard something... It may have been whispering...", ("none", "double")))
PIKE_BRAIN_HINT = "From every path I sense a dreadful presence..."
PATHS = ("left", "middle", "right")
# (the Gentleman's status: Emerald's odds, the move, the types and Abilities it can't touch)
PIKE_STATUS = (("toxic", 35, "TOXIC", {"POISON", "STEEL"}, {"IMMUNITY"}, "was badly poisoned"),
               ("freeze", 25, "ICE-BEAM", {"ICE"}, {"MAGMAARMOR"}, "was frozen solid"),
               ("paralysis", 20, "THUNDER-WAVE", {"GROUND", "ELECTRIC"}, {"LIMBER"}, "was paralyzed"),
               ("sleep", 10, "HYPNOSIS", set(), {"INSOMNIA", "VITALSPIRIT"}, "fell asleep"),
               ("burn", 10, "WILL-O-WISP", {"FIRE"}, {"WATERVEIL"}, "was burned"))
# (its wild Pokemon, Emerald's Lv 50 sets: Seviper and Milotic 26% each, Dusclops 48% - the first 280 rooms' third)
PIKE_WILD = ((336, 26, ["TOXIC", "GLARE", "SLUDGE-BOMB", "BODY-SLAM"]), (350, 26, ["TOXIC", "HYPNOSIS", "BODY-SLAM", "SURF"]),
             (356, 48, ["WILL-O-WISP", "MEAN-LOOK", "TOXIC", "SHADOW-PUNCH"]))
# (Lucy's own sets, Bulbapedia: Silver, then Gold - species, item, moves, Nature, EVs)
LUCY = (
    [(336, "QUICK_CLAW", ["SWAGGER", "CRUNCH", "POISON-FANG", "GIGA-DRAIN"], "BRAVE", {"HP": 252, "DEFENSE": 252, "SPATK": 6}),
     (213, "CHESTO_BERRY", ["TOXIC", "SANDSTORM", "PROTECT", "REST"], "BOLD", {"HP": 252, "SPATK": 106, "SPDEF": 252}),
     (350, "LEFTOVERS", ["ICE-BEAM", "MIRROR-COAT", "SURF", "RECOVER"], "MODEST", {"HP": 152, "DEFENSE": 100, "SPATK": 152, "SPDEF": 106})],
    [(336, "FOCUS_BAND", ["SWAGGER", "CRUNCH", "SLUDGE-BOMB", "GIGA-DRAIN"], "BOLD", {"HP": 252, "SPATK": 252, "SPDEF": 6}),
     (208, "BRIGHT_POWDER", ["EARTHQUAKE", "ROCK-SLIDE", "EXPLOSION", "SCREECH"], "BRAVE", {"HP": 252, "SPATK": 6, "SPDEF": 252}),
     (130, "CHESTO_BERRY", ["DRAGON-DANCE", "RETURN", "REST", "ROAR"], "ADAMANT", {"HP": 252, "ATTACK": 6, "SPDEF": 252})])
PIKE_TALK = ("Hello! I'm just taking a rest here. The Pike is a long way through - keep going!",
             "This room is quiet, isn't it? Lucky you. On you go!",
             "Oh, a challenger! Nothing happens in this room. Good luck in the next one!")


def pike_room(game, fac):
    return int(_f(game).get(f"frontier_{fac}_room", 0) or 0)


def three(game):
    """The three you entered (your first three), as Pokemon."""
    team = game.story_manager.player_team
    return [team[i] for i in dome_team(game)]


def _pike_ok(game, kind):
    mons = three(game)
    if kind == "double":
        return sum(1 for p in mons if p.current_hp <= 0) < 2
    if kind == "status":
        return any(p.current_hp > 0 and not getattr(p, "status", None) for p in mons)
    if kind in ("heal_some", "heal_all"):
        return any(p.current_hp < p.get_max_hp() or getattr(p, "status", None) for p in mons)
    return True


def pike_doors(game, rng=random):
    """The three paths' events and the lady's hint: (events, hinted path, hint words)."""
    ok = [k for k in PIKE_EVENTS if _pike_ok(game, k)]
    hints = [h for h in PIKE_HINTS if any(k in ok for k in h[1])]
    words, pair = rng.choice(hints)
    at = rng.randrange(3)
    doors = [rng.choice([k for k in ok if k not in pair] or ok) for _ in range(3)]
    doors[at] = rng.choice([k for k in pair if k in ok])
    return doors, at, words


def _passes(game, fac):
    from src.world import frontier
    return frontier.wins(game, fac)


def _status_count(game, fac):
    n = _passes(game, fac) + 1   # (the pass you're on)
    return 1 if n <= 5 else 2 if n <= 10 else 3


def pike_status(game, fac, rng=random):
    """The Gentleman's Kirlia or Dusclops: a status on some of your three. Returns the lines."""
    from src.pokemon import abilities
    who = rng.choice(("KIRLIA", "DUSCLOPS"))
    kind, _w, move, types, abil, words = rng.choices(PIKE_STATUS, weights=[s[1] for s in PIKE_STATUS])[0]
    pool = [p for p in three(game) if p.current_hp > 0 and not getattr(p, "status", None)]
    rng.shuffle(pool)
    lines = [f"Gentleman: My {who.title()} is so very Timid... Oh dear! It used {move.replace('-', ' ').title()}!"]
    for p in pool[:_status_count(game, fac)]:
        if set(str(t).upper() for t in (p.types or [])) & types or abilities.ability(game, p) in abil:
            lines.append(f"It doesn't affect {p.display_name}...")
            continue
        p.status = kind
        if kind == "sleep":
            p.sleep_turns = rng.randint(1, 3)
        lines.append(f"{p.display_name} {words}!")
    lines.append("Gentleman: I'm terribly sorry! It's just so Timid...")
    return lines


def pike_heal(game, some, rng=random):
    mons = [p for p in three(game) if p.current_hp < p.get_max_hp() or getattr(p, "status", None)]
    if some:
        mons = sorted(mons, key=lambda p: p.current_hp / max(1, p.get_max_hp()))[:rng.choice((1, 2))]
        lines = ["Gentleman: Your Pokemon look worn out. Allow me to restore them."]
    else:
        mons = three(game)
        lines = ["Receptionist: Welcome! I'll restore your Pokemon to full health."]
    for p in mons:
        p.heal_full()
    return lines + [f"{', '.join(p.display_name for p in mons)} {'was' if len(mons) == 1 else 'were'} fully restored!"]


def pike_wild(game, fac, rng=random):
    """The corridor's wild Pokemon (Emerald's, a few levels under the Trainers': 46 to their 50)."""
    from src.pokemon.data import Pokemon
    pid, _w, moves = rng.choices(PIKE_WILD, weights=[w[1] for w in PIKE_WILD])[0]
    p = Pokemon(_raw(game, pid), game.assets, size_mult=3.125)
    p.level = max(5, _lv(game) - 4)
    p.current_hp = p.get_max_hp()
    p.preset_moves, p.moves = list(moves), []
    return p


def pike_advance(game, fac):
    """A room cleared: the next; the seventh: a pass made (Battle Points). Returns lines."""
    from src.world import frontier
    from src.world import battle_points as _bp
    flags = _f(game)
    r = pike_room(game, fac) + 1
    if r < PIKE_ROOMS:
        flags[f"frontier_{fac}_room"] = r
        return [f"Room {r} of {PIKE_ROOMS} cleared!"]
    flags[f"frontier_{fac}_room"] = 0
    w = frontier.wins(game, fac) + 1
    flags[f"frontier_{fac}_wins"] = w
    flags[f"frontier_{fac}_best"] = max(int(flags.get(f"frontier_{fac}_best", 0) or 0), w)
    got = _bp.add_bp(game.story_manager, _bp.WIN_BP)
    return [f"You made it through the Battle Pike! Passes in a row: {w}.", f"You earned {got} BP! You have {_bp.bp(game.story_manager)} BP."]


def pike_counter(state, game, fac, battle, wild):
    """At the Pike: the room's three paths, then what's in the one you pick. battle(info) / wild(pokemon) start a fight."""
    from src.world import frontier
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    flags = _f(game)
    if pike_room(game, fac) == 0 and not flags.get(f"frontier_{fac}_on"):   # (a new pass: a challenge starts healed)
        flags[f"frontier_{fac}_on"] = True
        if frontier.wins(game, fac) == 0:
            for p in three(game):
                p.heal_full()
    brain = frontier.brain_next(game, fac)
    if brain:
        doors, at, words = ["brain"] * 3, random.randrange(3), PIKE_BRAIN_HINT
    else:
        doors, at, words = pike_doors(game)
    room = pike_room(game, fac) + 1
    said = [f"Room {room} of {PIKE_ROOMS}{f', pass {frontier.wins(game, fac) + 1}' if room == 1 else ''}. Choose one of three paths!",
            f"Lady: The {PATHS[at]} path... {words}"]

    def go(i):
        if i is None:   # (backing away: still in front of the paths)
            return
        kind = doors[i]
        flags[f"frontier_{fac}_pending"] = kind
        if kind in ("single", "hard", "double", "brain"):
            info = pike_trainer(game, fac, kind)
            lead = {"single": "A Trainer walks up to you!", "hard": "A tough-looking Trainer blocks the way! Win, and your team will be healed.",
                    "double": "Two Trainers team up against you - a Double Battle!",
                    "brain": "Lucy: ...I am the Pike Queen. Show me your luck."}[kind]
            return _say_then(game.current_state, [lead], lambda: battle(info))
        if kind == "wild":
            flags.pop(f"frontier_{fac}_pending", None)
            done = pike_advance(game, fac)   # (the room counts once you're in the corridor: running away is fine)
            done = [l for l in done if not l.startswith("Room ")]
            return _say_then(game.current_state, ["A long corridor... Wild Pokemon live here!"] + done, lambda: wild(pike_wild(game, fac)))
        flags.pop(f"frontier_{fac}_pending", None)
        lines = (pike_status(game, fac) if kind == "status" else pike_heal(game, kind == "heal_some") if kind.startswith("heal")
                 else [random.choice(PIKE_TALK)])
        _say_then(game.current_state, lines + pike_advance(game, fac), lambda: None)
    _say_then(state, said, lambda: game.change_state(PickListState(game, state, "WHICH PATH?",
                                                                    [(f"The {p} path", i) for i, p in enumerate(PATHS)], go)))


def pike_trainer(game, fac, kind):
    """The room's Trainer(s): a plain one, a tougher one (stronger Pokemon), two with one each, or Lucy."""
    from src.world import frontier
    opts = {"team_only": dome_team(game), "no_bag": True}
    if kind == "brain":
        title, sprite, _s, _g, _sym = frontier.BRAINS[fac]
        sets = LUCY[1 if _f(game).get(f"frontier_{fac}_silver") else 0]
        return {"name": title, "class": "FRONTIER_BRAIN", "sprite": sprite, "is_boss_battle": True, "rewards": {"balls": 5},
                "team": [s[0] for s in sets], "held": [s[1] for s in sets], "team_moves": [list(s[2]) for s in sets],
                "team_natures": [s[3] for s in sets], "team_evs": [dict(s[4]) for s in sets], "battle_options": opts}
    info = frontier.next_plain(game, fac)
    info["team"] = list(info["team"])[:3]
    if kind == "hard":   # (a "somewhat tough Trainer": the strongest group's Pokemon)
        info["team"] = frontier._team(game, [3], 3, fac=fac)
    if kind == "double":   # (two Trainers, one Pokemon each)
        t2 = frontier.next_plain(game, fac)
        info["team"] = info["team"][:1]
        opts = dict(opts, double=True, second_trainer={"name": t2["name"], "class": t2["class"], "sprite": t2["sprite"],
                                                       "team": list(t2["team"])[:1]})
    info["battle_options"] = opts
    return info


def pike_after(game, fac, won):
    """A Pike battle's end (frontier.after_battle): the next room, healed after a tough Trainer; a loss ends it."""
    flags = _f(game)
    kind = flags.pop(f"frontier_{fac}_pending", None)
    if not won:
        flags[f"frontier_{fac}_room"] = 0
        flags.pop(f"frontier_{fac}_on", None)
        return None   # (frontier's own: the streak over)
    if kind == "brain":
        return None   # (frontier's own: the Symbol - frontier.after_battle starts the Pike afresh after)
    lines = []
    if kind == "hard":
        for p in three(game):
            p.heal_full()
        lines.append("Your team was fully healed as a reward!")
    if kind in ("single", "double", "hard"):
        lines += pike_advance(game, fac)
    return lines


def pike_wild_battle(state, fac, mon):
    """The corridor's wild Pokemon: a wild battle you can't catch it in (no Bag), your three only; running is fine."""
    from src.states.battle import WildBattleState
    game = state.game
    bg = state._get_battle_background_for_area() if hasattr(state, "_get_battle_background_for_area") else None
    b = WildBattleState(game, mon, game.story_manager.current_area_key, background_image=bg)
    b.frontier, b.no_catch = fac, True
    b.battle_options = dict(getattr(b, "battle_options", None) or {}, no_bag=True, team_only=dome_team(game))
    rental_apply(b, [mon])
    _f(game)[f"frontier_{fac}_pending"] = "wild"
    if hasattr(state, "hide_menu_buttons"):
        state.hide_menu_buttons()
    game.change_state(b)
