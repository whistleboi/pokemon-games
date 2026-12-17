"""A knockout cup's running: healed before each round, the next battle, the walk back to the desk, a loss ends the run (12-17; Galar's
Champion tournaments, the Orange League bracket and Paldea's Academy Ace Tournament each had their own copy). Who enters, the
number of rounds, the lines and the prizes stay with each cup (galar_cup.py, orange_cup.py, paldea_ace.py).

A cup makes one Bracket and its module keeps the region hook's names (event, after_battle):
    world    its module's name, which battle.py gives the result to ({"world": "galar_cup"})
    flag     the story flag that holds the run: {"round": 1.., "opponents": [who you meet in each round]}
    rounds   the rounds' names, the final last
    info     info(game, run): the battle's trainer
    opening  opening(game, run, info, said): every line before the battle (said: what was just said, to come first)
    lost     lost(game): the lines back at the desk after a loss
    won      won(game, run): gives the prizes; the lines back at the desk
"""
import json
import os
import random

_DATA = {}


def load(game, name):
    """assets/data/<name>, read once."""
    if name not in _DATA:
        base = getattr(getattr(game, "assets", None), "assets_dir", None) or os.path.join(os.path.dirname(__file__), "..", "..", "assets")
        with open(os.path.join(base, "data", name), encoding="utf-8") as f:
            _DATA[name] = json.load(f)
    return _DATA[name]


def stronger(power, a, b):
    """A match between two others: the stronger side (power(name)), a coin toss when they're level."""
    pa, pb = power(a), power(b)
    return a if pa > pb or (pa == pb and random.random() < 0.5) else b


def _heal(game):
    from src.states.overworld.area_transition import heal_team
    heal_team(game)


def back(game, lines):
    """Back where you entered (the walked town or room), the lines said there."""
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


class Bracket:
    def __init__(self, world, flag, rounds, info, opening, lost, won, healed="Your Pokemon were healed."):
        self.world, self.flag, self.rounds, self.healed = world, flag, rounds, healed
        self.info, self.opening, self.lost, self.won = info, opening, lost, won

    def begin(self, game, opponents, said, **extra):
        run = dict({"round": 1, "opponents": opponents}, **extra)
        game.story_manager.story_flags[self.flag] = run
        _heal(game)
        self.battle(game, run, said)

    def battle(self, game, run, said=()):
        from src.states.overworld.common import _start_event_battle
        info = self.info(game, run)
        lines = self.opening(game, run, info, list(said))
        intro = _start_event_battle(game, game.story_manager.current_area_key, dict(info, _intro_lines=lines), None)
        battle = getattr(intro, "next_state", None) or intro
        battle.facility = {"world": self.world}
        battle.back_to_town = True
        game.change_state(intro)

    def after_battle(self, game, won):
        """A battle's end: lines to say, or a function that goes on itself."""
        f = game.story_manager.story_flags
        run = dict(f.get(self.flag) or {})
        _heal(game)
        if not run:
            return ["..."]
        if won and run["round"] < len(self.rounds):
            run["round"] += 1
            f[self.flag] = run
            return lambda: self.battle(game, run, ["Announcer: What a win! On to %s!" % self.rounds[run["round"] - 1], self.healed])
        f.pop(self.flag, None)
        return back(game, self.won(game, run) if won else self.lost(game))
