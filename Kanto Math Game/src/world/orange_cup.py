"""The Orange League bracket (12-13, Jordan's cards; the idea from Red Chapter's Chapter 24, the shape from Galar's Champion
tournaments, src/world/galar_cup.py), through main's region hook ({"world": "orange_cup", "desk": true} at Pummelo Stadium's desk).

Once Drake has met you (orange_drake_met), the desk signs you up: eight entrants, three rounds of single elimination, all
six-on-six. Beside you, seven drawn from Orange's own people (Jordan 12-13): the Leaders Cissy, Danny, Rudy and Luana, your
rival and Prima (the "special" ones: at least three in every draw), then Misty, Tracey, Ash, Professor Ivy, Brock, Tad,
Marina, Kay and Jessie & James. The other matches go to the stronger side, so you meet the bracket's own winners. Healed
before each round; a loss ends the run (no whiting out). Teams are fixed (Lv 46-48, below Drake's; never raised): assets/
data/orange_cup.json, made by kanto_handoff/orange_rom_tools/ocup.py.
Your first win opens Drake's arena (orange_cup_won: Pummelo's gym "requirements"). The desk stays open after: each win pays
prize money, and Pummelo Pete (our Ball Guy) gives a Star Piece and a Rare Candy for the day's first win, else a draw from
his list. Flags: orange_cup_run (the run now), orange_cup_won, orange_cup_wins, orange_cup_day."""
import datetime
import random

from src.world import bracket

OPEN = "orange_drake_met"
WON = "orange_cup_won"
ROUNDS = ("the first round", "the semifinal", "the final")
# (Pete's list: Galar's Ball Guy's, with island things swapped in; (item, count, weight))
PETE = [("NUGGET", 1, 5), ("NUGGET", 2, 5), ("NUGGET", 3, 5), ("PEARL", 1, 10), ("BIG_PEARL", 1, 5), ("GREAT_BALL", 5, 5),
        ("ULTRA_BALL", 5, 5), ("DIVE_BALL", 3, 5), ("NET_BALL", 3, 5), ("RARE_CANDY", 1, 5), ("RARE_CANDY", 3, 2),
        ("BIG_NUGGET", 1, 5)]
DAILY = [("STAR_PIECE", 1), ("RARE_CANDY", 1)]


def data(game=None):
    return bracket.load(game, "orange_cup.json")


def _flags(game):
    return game.story_manager.story_flags


def entry(game, name):
    return next(t for t in data(game)["trainers"] if t["name"] == name)


def _power(game, name):
    return max(p["level"] for p in entry(game, name)["team"])


def draw(game):
    """Seven entrants beside you, at least three special; who you meet in each round."""
    pool = data(game)["trainers"]
    special = [t["name"] for t in pool if t["special"]]
    rest = [t["name"] for t in pool if not t["special"]]
    picks = random.sample(special, 3)
    picks += random.sample([n for n in special + rest if n not in picks], 4)
    random.shuffle(picks)

    def win(a, b):
        return bracket.stronger(lambda n: _power(game, n), a, b)
    return [picks[0], win(picks[1], picks[2]), win(win(picks[3], picks[4]), win(picks[5], picks[6]))]


def battle_info(game, run):
    name = run["opponents"][run["round"] - 1]
    t = entry(game, name)
    team = t["team"]
    return {"name": t.get("shown", name), "class": t["class"], "sprite": t["sprite"], "team": [p["id"] for p in team],
            "levels": [p["level"] for p in team], "team_moves": [p.get("moves") for p in team],
            "team_natures": [p.get("nature") for p in team], "team_evs": [p.get("evs") or {} for p in team],
            "held": [p.get("item") for p in team], "rewards": {"balls": 3},
            "is_boss_battle": bool(t["special"]), "dialogue": {"player_won": [t["lost"]]}}


def _opening(game, run, info, said):
    from src.states.overworld.common import _fill_names
    t = entry(game, run["opponents"][run["round"] - 1])
    who = _fill_names(game, info["name"])
    return [_fill_names(game, x) for x in said + [
        "Announcer: The Orange League, %s! %s versus %s!" % (ROUNDS[run["round"] - 1], game.player_name, who), t["hello"]]]


def begin(game, said=()):
    CUP.begin(game, draw(game), list(said) + ["Announcer: Welcome to the Orange League! Eight Trainers, three rounds - "
                                              "win all three and the Champion's arena opens!"])


def event(state, ev, lines, show):
    """{"desk": true}: sign up for the Orange League (once Drake has met you)."""
    game = state.game
    from src.states.overworld.common import _say_then
    f = _flags(game)
    if ev.get("desk"):
        if not f.get(OPEN):
            show(["Receptionist: The Orange League is for trainers with all four Orange Crew badges.",
                  "Receptionist: Once you have them, find Champion Drake on the island, then come and sign up!"])
            return
        if not team_ready(game):
            show(["Receptionist: The Orange League is six-on-six. Come back with a full team of six Pokémon!"])
            return
        first = not f.get(WON)
        said = ["Receptionist: Welcome to the Orange League! Win three battles in a row and %s" %
                ("Champion Drake will face you in the arena!" if first else "the crowd goes wild. Good luck!")]
        _say_then(state, list(lines or []) + said, lambda: begin(game))
        return
    show(lines or ["..."])


def team_ready(game):
    return len([p for p in game.story_manager.player_team if p]) >= 6


def _prize(game):
    """Pummelo Pete's: a Star Piece and a Rare Candy for the day's first win, else a draw from his list."""
    f = _flags(game)
    today = datetime.date.today().isoformat()
    if f.get("orange_cup_day") != today:
        f["orange_cup_day"] = today
        return list(DAILY)
    i, n, _w = random.choices(PETE, weights=[w for _i, _n, w in PETE])[0]
    return [(i, n)]


def _name(item):
    from src.pokemon import items as _items
    try:
        return _items.display_name(item)
    except Exception:
        return item.replace("_", " ").title()


def _lost(game):
    return ["Announcer: What a battle! But that's the end of the road this time.",
            "Receptionist: Thank you for taking part! Your Pokémon were healed. Come back any time."]


def _won(game, run):
    f = _flags(game)
    first = not f.get(WON)
    f[WON] = True
    f["orange_cup_wins"] = int(f.get("orange_cup_wins", 0) or 0) + 1
    story = game.story_manager
    money = random.choice(range(10000, 20001, 2000))
    story.money += money
    got = _prize(game)
    for item, n in got:
        story.inventory[item] = story.inventory.get(item, 0) + n
    out = ["Announcer: And the winner of the Orange League is... %s!" % game.player_name,
           "Receptionist: Congratulations! Your prize money: $%s!" % format(money, ","),
           "Pummelo Pete: WOOO! That's my favourite trainer! Here, take this!"]
    out += ["%s received %s%s!" % (game.player_name, "" if n == 1 else "%d " % n, _name(item)) for item, n in got]
    if first:
        out += ["Announcer: The Champion's arena is open! Champion Drake awaits the winner up ahead!"]
    return out


CUP = bracket.Bracket("orange_cup", "orange_cup_run", ROUNDS, battle_info, _opening, _lost, _won, healed="Your Pokémon were healed.")


def after_battle(game, info, won):
    """battle.py at a bracket battle's end: lines to say, or a function that goes on itself."""
    return CUP.after_battle(game, won)
