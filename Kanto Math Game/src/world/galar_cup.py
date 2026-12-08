"""Galar's Champion tournaments (12-07; Sword / Shield's post-game Champion Cup rematches), through main's region hook
({"world": "galar_cup", "desk": true} at Wyndon Stadium's desk).

Bulbapedia (Wyndon Stadium/Champion tournaments): after the post-game story the Champion may enter any time; eight entrants,
three rounds of single elimination; Leon, Hop, Bede, Marnie, Piers and the Leaders (this save's version's) are the special
Trainers, with fifteen Gym Challengers. Our bracket: you and seven drawn from them (at least three special); the other
matches go to the stronger side (its strongest Pokemon), so you meet the bracket's own winners, as the game shows them.
Healed before each round; a loss ends the run (no whiting out). The special Trainers Gigantamax their last Pokemon (Piers
doesn't); Wyndon is a Power Spot, so you may Dynamax. The teams are Shield's own (assets/galar_cup.json; dev/builders/
galar_cup.py): the *_TN ones, and the stronger *_TN_2 once you've won the Galarian Star Tournament (gl_gst_won).
Winning: $50,000-100,000 from the receptionist (Bulbapedia's), and the Ball Guy's prize - a Wishing Piece for the day's first
win, else one from his list. Flags: gl_cup_run (the run now), gl_cup_wins, gl_cup_day (the day of the last first-win prize).
Not here yet: inviting a Trainer at the desk, and the special Trainers' League Cards (all of them come from the start)."""
import datetime
import json
import os
import random

OPEN = "gl_pg_hop_final"   # (the post-game story's last battle: Hop's in the Slumbering Weald, batch 9)
LATE = "gl_gst_won"        # (the Galarian Star Tournament won once: the *_TN_2 teams)
ROUNDS = ("the first round", "the semifinal", "the final")
BALL_GUY = [("NUGGET", 1, 5), ("NUGGET", 2, 5), ("NUGGET", 3, 5), ("POKE_BALL", 100, 10), ("GREAT_BALL", 5, 5),
            ("ULTRA_BALL", 5, 5), ("RARE_CANDY", 1, 5), ("BIG_NUGGET", 1, 5), ("NET_BALL", 3, 5), ("NEST_BALL", 3, 5),
            ("REPEAT_BALL", 3, 5), ("TIMER_BALL", 3, 5), ("LUXURY_BALL", 3, 5), ("DIVE_BALL", 3, 5), ("DUSK_BALL", 3, 5),
            ("HEAL_BALL", 3, 5), ("QUICK_BALL", 3, 5), ("RARE_CANDY", 3, 2)]   # (Bulbapedia's chances, roughly)
_DATA = None


def data(game=None):
    global _DATA
    if _DATA is None:
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or os.path.join(os.path.dirname(__file__), "..", "..", "assets")
        with open(os.path.join(base, "galar_cup.json"), encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


def _flags(game):
    return game.story_manager.story_flags


def _version(game):
    from src.world import galar_version
    return galar_version.version(game.story_manager)


def entry(game, name):
    """This save's team for a Trainer: its version's, its starter's (Leon, Hop), early or after the Star Tournament."""
    from src.states.overworld.common import _region_starter_id
    f = _flags(game)
    late = bool(f.get(LATE) or f.get("gl_gst_paid") or f.get("gl_gst_r3"))   # (a save that won it before gl_gst_won was kept)
    ver, sid = _version(game), _region_starter_id(game)
    fam = {811: 810, 812: 810, 814: 813, 815: 813, 817: 816, 818: 816}
    sid = fam.get(int(sid or 0), sid)
    for t in data(game)["trainers"]:
        if t["name"] == name and t["late"] == late and t["version"] in (None, ver) and t["starter"] in (None, sid):
            return t
    return next((t for t in data(game)["trainers"] if t["name"] == name and t["late"] == late), None)


def roster(game):
    """Everyone who may enter: the special Trainers of this save's version, then the Gym Challengers."""
    ver, seen, out = _version(game), set(), []
    for t in data(game)["trainers"]:
        if t["version"] in (None, ver) and t["name"] not in seen:
            seen.add(t["name"])
            out.append((t["name"], t["special"]))
    return out


def _power(game, name):
    return max(p["level"] for p in entry(game, name)["team"])


def draw(game):
    """Seven entrants beside you, at least three special; the bracket's other matches decided: who you meet in each round."""
    pool = roster(game)
    special = [n for n, s in pool if s]
    rest = [n for n, s in pool if not s]
    picks = random.sample(special, 3)
    picks += random.sample([n for n in special + rest if n not in picks], 4)
    random.shuffle(picks)
    bracket = [None] + picks   # (you first: you meet picks[0], then the winner of 1-2's pair, then of 3-6's)

    def win(a, b):
        pa, pb = _power(game, a), _power(game, b)
        return a if pa > pb or (pa == pb and random.random() < 0.5) else b
    r2 = win(bracket[2], bracket[3])
    r3 = win(win(bracket[4], bracket[5]), win(bracket[6], bracket[7]))
    return [bracket[1], r2, r3]


def battle_info(game, run):
    name = run["opponents"][run["round"] - 1]
    t = entry(game, name)
    team = t["team"]
    info = {"name": name, "class": t["class"], "sprite": t["sprite"], "team": [p["id"] for p in team],
            "levels": [p["level"] for p in team], "team_moves": [p["moves"] for p in team],
            "held": [p.get("item") for p in team], "rewards": {"balls": 3}, "is_boss_battle": bool(t["special"]),
            "battle_options": {"power_spot": True}}
    if t["special"] and name != "Piers":   # (Bulbapedia: every special Trainer but Piers Gigantamaxes)
        info["battle_options"]["foe_dynamax"] = True
    return info


def start_battle(game, run, said=()):
    from src.states.overworld.common import _start_event_battle
    info = battle_info(game, run)
    rnd = ROUNDS[run["round"] - 1]
    intro_lines = list(said) + ["Announcer: The Champion tournament, %s! %s versus %s!" % (rnd, game.player_name, info["name"]),
                                "%s: %s" % (info["name"], random.choice(["Let's give the crowd a show!", "I won't hold back!",
                                                                         "I've been waiting for this one!"]))]
    intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=intro_lines), None)
    battle = getattr(intro, "next_state", None) or intro
    battle.facility = {"world": "galar_cup"}
    battle.back_to_town = True
    game.change_state(intro)


def _heal(game):
    from src.states.overworld.area_transition import heal_team
    heal_team(game)


def begin(game, said=()):
    run = {"round": 1, "opponents": draw(game)}
    _flags(game)["gl_cup_run"] = run
    _heal(game)
    start_battle(game, run, list(said) + ["Announcer: Welcome to the Champion tournament! Eight Trainers, three rounds - "
                                          "win all three to take the trophy!"])


def event(state, ev, lines, show):
    """{"desk": true}: enter a Champion tournament (once the post-game story is done)."""
    game = state.game
    from src.states.overworld.common import _say_then
    f = _flags(game)
    if ev.get("desk"):
        if not f.get(OPEN):
            show(["Receptionist: The Champion tournaments start up again once things have settled down. Come back soon!"])
            return
        _say_then(state, list(lines or []) + ["Receptionist: The Champion tournament! Leaders, rivals and Challengers"
                                              " - all here to beat the Champion. Good luck!"], lambda: begin(game))
        return
    show(lines or ["..."])


def _prize(game):
    """The Ball Guy's: a Wishing Piece for the day's first win, else a draw from his list."""
    f = _flags(game)
    today = datetime.date.today().isoformat()
    if f.get("gl_cup_day") != today:
        f["gl_cup_day"] = today
        return "WISHING_PIECE", 1
    items = [(i, n) for i, n, _w in BALL_GUY]
    i, n = random.choices(items, weights=[w for _i, _n, w in BALL_GUY])[0]
    return i, n


def _back(game, lines):
    """Back in the stadium (the walked town), the lines said there."""
    def go():
        from src.states.overworld import CityState
        st = CityState(game)
        game.states["city"] = st
        game.change_state(st)
        if hasattr(st, "npc_say"):
            st.npc_say(list(lines), lambda: None)
        else:   # (as the PWT's: the town's own message box)
            st.show_message(list(lines))
    return go


def after_battle(game, info, won):
    """battle.py at a tournament battle's end: lines to say, or a function that goes on itself."""
    f = _flags(game)
    run = dict(f.get("gl_cup_run") or {})
    _heal(game)
    if not run:
        return ["..."]
    if not won:
        f.pop("gl_cup_run", None)
        return _back(game, ["Announcer: What a battle! But that's the end of the road this time.",
                            "Receptionist: Thank you for taking part! Come back any time."])
    if run["round"] < 3:
        run["round"] += 1
        f["gl_cup_run"] = run
        return lambda: start_battle(game, run, ["Announcer: What a win! On to %s!" % ROUNDS[run["round"] - 1],
                                                "Your Pokemon were healed."])
    f.pop("gl_cup_run", None)
    f["gl_cup_wins"] = int(f.get("gl_cup_wins", 0) or 0) + 1
    story = game.story_manager
    money = random.choice(range(50000, 100001, 10000))
    story.money += money
    item, n = _prize(game)
    story.inventory[item] = story.inventory.get(item, 0) + n
    return _back(game, ["Announcer: And the winner of the Champion tournament is... %s!" % game.player_name,
            "Receptionist: Congratulations! Your prize money: $%s!" % format(money, ","),
            "Ball Guy: Ball Guy is so proud! Take this!",
            "%s received %s%s!" % (game.player_name, "" if n == 1 else "%d " % n, item.replace("_", " ").title())])
