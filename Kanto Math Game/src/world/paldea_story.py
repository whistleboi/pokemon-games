"""Paldea's own story mechanics on its walked maps (12-06, the pilot: Scarlet / Violet's opening, in our words).

Conditions ("world:paldea_story:<arg>"):
    scarlet / violet - the side picked at the start (src/world/paldea_version.py); none picked yet counts as Scarlet,
    the game file we have. Who looks different by side (Director Clavell's and Clive's clothes) is listed twice.
    badges_<n> - at least n of Paldea's eight Badges, won in any order (F8 12-12: Nemona turns up by the count, as in Scarlet).

Events ({"world": "paldea_story", ...}):
    "houndoom": {"id", "level"} - Inlet Grotto's Houndoom (Bulbapedia's walkthrough, part 2): your partner can't touch
        it, and after two turns the weak dragon from the beach leaps in and drives it off. Nothing is won or lost; you
        can't run or open the Bag. The event's flag says it happened.
    "legend": True - the dragon (Koraidon / Miraidon by side) comes with you, its Poke Ball from Arven: your ride, not a
        member of your team (flag pd_legend; the ride itself comes with Systems' shared rides).
    "auction": {"purse", "start", "raises": [small, large], "bidders": [{"name", "budget"}], "large_rate", "flag", "lot"} -
        Kofu's Gym Test at Porto Marinada's market, by Scarlet's own auction table (F10, 12-13): you open at the starting
        price; whoever can still afford it tops you, by the small step or the large one, up to their budget (so many times
        the start). Raise by either step, or walk away and come back. Nobody left to top you: sold, and you keep what's
        left of the purse ("keep the change").
    "practice": {"poses", "seconds", "flag", "right"} - Tulip's practice with Dendra, to the beat.
    "menu": Larry's secret menu (below).
"""
import random
from src.world import paldea_version as pv

HOUNDOOM_TURNS = 2
GYM_FLAGS = ("pd_katy", "pd_brassius", "pd_iono", "pd_kofu", "pd_larry", "pd_ryme", "pd_tulip", "pd_grusha")


def condition(story, arg):
    side = pv.version(story) or "SCARLET"
    if arg in ("scarlet", "violet"):
        return side == arg.upper()
    if str(arg).startswith("badges_"):
        return sum(1 for f in GYM_FLAGS if story.story_flags.get(f)) >= int(arg[7:])
    return False


def event(state, ev, lines, show):
    if ev.get("houndoom"):
        return _houndoom(state, ev, lines)
    if ev.get("auction"):
        return _auction(state, ev["auction"], lines)
    if ev.get("practice"):
        return _practice(state, ev["practice"], lines)
    if ev.get("menu"):
        return _secret_menu(state, ev["menu"], lines)
    if ev.get("legend"):
        story = state.game.story_manager
        story.story_flags["pd_legend"] = True
        w = pv.words(story)
        show(list(lines or []) + ["Arven gave you {}'s Poke Ball!".format(w["legend"]),
                                  "{} will carry you across Paldea!".format(w["legend"])])
        return True
    show(lines or ["..."])
    return True


def _back(state, battle):
    if hasattr(state, "_play_data"):   # (a walked route: back to it as it was)
        battle.play_state_data = state._play_data()
    else:
        battle.back_to_town = True


def houndoom_battle_class():
    from src.states.battle import WildBattleState

    class HoundoomBattle(WildBattleState):
        """Inlet Grotto's Houndoom: see the module's notes."""
        turns = HOUNDOOM_TURNS

        def _use_move(self, attacker, defender, name, att_label, def_label, defender_max_hp, defender_hp):
            if attacker is self.opponent_pokemon:
                return 0, [f"{att_label} snarled and bared its fangs!", "Your Pokemon backed away..."], False
            used = self.game.assets.get_text("used_move", name=att_label, move=name.replace("-", " "))
            return 0, [used, f"...but {def_label} shrugged it off!"], False

        def handle_run(self):
            self.show_message("The Houndour pack blocks the way!", callback=self.return_to_menu)

        def _open_bag(self):
            self.show_message("There's no time for that!", callback=self.return_to_menu)

        def resolve_turn(self, player_was_correct):
            super().resolve_turn(player_was_correct)
            if self.turn_count >= self.turns:
                self.turn_actions.append(self._legend_in)

        def _legend_in(self):
            self.turn_actions.clear()
            w = pv.words(self.game.story_manager)
            self.show_message([f"With a roar, {w['legend']} leaped in front of you!",
                               f"{w['legend']} smashed into Houndoom!", "Houndoom and its pack fled!"],
                              callback=self.on_flee_complete)

    return HoundoomBattle


def _houndoom(state, ev, lines):
    from src.pokemon.data import Pokemon
    from src.states.overworld.common import _say_then
    game, b = state.game, ev["houndoom"]
    mon = Pokemon(game.loader.fetch_specific(int(b.get("id", 229))), game.assets, size_mult=3.125)
    mon.level = int(b.get("level", 40))
    mon.current_hp = mon.get_max_hp()

    def go():
        battle = houndoom_battle_class()(game, mon, getattr(state, "area_key", None) or game.story_manager.current_area_key,
                                         is_boss_battle=True)
        _back(state, battle)
        game.change_state(battle)
    _say_then(state, list(lines or []), go)
    return True


def rival_bid(au, bid, rng=random):
    """Who tops a bid, as Scarlet's table has it: [name, their bid] or None. Each bidder stops at a budget (so many times
    the starting price); they raise by the small step or the large one."""
    start, small, large = int(au["start"]), int(au["raises"][0]), int(au["raises"][1])
    able = [b for b in au["bidders"] if bid + small <= start * b["budget"]]
    if not able:
        return None
    b = rng.choice(able)
    up = large if rng.random() < au.get("large_rate", 0.3) and bid + large <= start * b["budget"] else small
    return [b["name"], bid + up]


def _auction(state, au, lines, bid=None):
    """Kofu's auction: see the module's notes. bid: the standing bid, a rival's (None: not opened yet)."""
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    purse, start = int(au["purse"]), int(au["start"])

    def money(v):
        return "${:,}".format(v)

    def picked(mine):
        if mine is None:
            _say_then(state, ["Auctioneer: No bid? The lot stays open - come back before it goes!"], lambda: None)
            return
        top = rival_bid(au, mine)
        if top:
            _say_then(state, ["You: {}!".format(money(mine)), "{}: {}!".format(top[0], money(top[1]))],
                      lambda: _auction(state, au, [], top[1]))
            return
        story.story_flags[au["flag"]] = True
        story.money = getattr(story, "money", 0) + purse - mine
        _say_then(state, ["You: {}!".format(money(mine)), "Auctioneer: Going once... going twice...",
                          "Auctioneer: Sold! The {} goes for {}!".format(au["lot"], money(mine)),
                          "You keep the change: {}.".format(money(purse - mine))] + list(au.get("won") or []), lambda: None)

    if bid is None:
        ask = list(lines or []) + ["Auctioneer: We start at {}!".format(money(start)), "(You have {} from Kofu.)".format(money(purse))]
        mine = [("Open at", start)]
    else:
        ask = ["(The bid stands at {}. You have {}.)".format(money(bid), money(purse))]
        mine = [("Raise to", bid + int(r)) for r in au["raises"]]
    rows = [("{} {}".format(w, money(v)), v) for w, v in mine if v <= purse]
    _say_then(state, ask, lambda: game.change_state(PickListState(game, state, "YOUR BID?", rows, picked)))
    return True


def _practice(state, pr, lines):
    """Tulip's Emotional Spectrum Practice: src/states/dendra_practice.py. {"poses": [[words, feeling]], "seconds", "flag", "right"}."""
    from src.states.dendra_practice import PracticeState
    from src.states.overworld.common import _say_then
    game = state.game

    def then(passed):
        if passed:
            game.story_manager.story_flags[pr["flag"]] = True
        _say_then(state, list(pr["right"]) if passed else ["Dendra: Take your time - copy me when you're ready."], lambda: None)
    _say_then(state, list(lines or []), lambda: game.change_state(PracticeState(game, state, pr["poses"], pr["seconds"], then)))
    return True


def _secret_menu(state, menu, lines, at=0, right=True):
    """Larry's Gym Test (Medali): order the secret menu at the Treasure Eatery. menu: {"flag", "asks": [[question,
    [choices], answer], ...], "right", "wrong"}. Every question is asked; only an order right on all four passes."""
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    asks = menu["asks"]
    if at >= len(asks):
        if right:
            game.story_manager.story_flags[menu["flag"]] = True
            _say_then(state, list(menu["right"]), lambda: None)
        else:
            _say_then(state, list(menu["wrong"]), lambda: None)
        return True
    question, choices, answer = asks[at]

    def picked(c):
        if c is None:
            _say_then(state, list(menu.get("wait") or ["Waiter: Take your time. Call me when you're ready to order."]), lambda: None)
            return
        _secret_menu(state, menu, [], at + 1, right and c == answer)

    _say_then(state, list(lines or []) + [menu.get("ask", "Waiter: ") + question],   # (a quiz's own words: Dendra's practice, 12-08)
              lambda: game.change_state(PickListState(game, state, menu.get("title", "ORDER"), [(c, c) for c in choices], picked)))
    return True
