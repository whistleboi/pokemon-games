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
    "auction": {"purse", "rounds": [[their bid, [your choices...]], ...], "flag", "lot"} - Kofu's Gym Test at Porto
        Marinada's market (12-07, Batch 5): each round another bidder calls a price and you pick yours - it must beat
        theirs and stay within the purse Kofu gave you. A wrong pick is told why and asked again; you can walk away (ask
        again later). Win: the flag, and you keep what's left of the purse (Scarlet: "keep the change").
    "slope": {"start": True} / {"limit", "flag", "won", "late"} - Grusha's Snow Slope Run (Glaseado, Batch 8): the staff
        at the top starts the clock (flag pd_slope_on); stepping into the goal at the foot of the course stops it. Inside
        the limit (90 s, Scarlet's): the flag. Too slow, or the clock lost (a reload): try again from the top.
"""
import time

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
    if ev.get("menu"):
        return _secret_menu(state, ev["menu"], lines)
    if ev.get("slope"):
        return _slope(state, ev["slope"], lines, show)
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


def _auction(state, au, lines, at=0):
    """Kofu's auction: see the module's notes. at: the round being bid."""
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    purse, rounds = int(au["purse"]), au["rounds"]
    theirs, choices = rounds[at]

    def picked(bid):
        if bid is None:
            _say_then(state, ["Auctioneer: No bid? The lot stays open - come back before it goes!"], lambda: None)
            return
        if bid > purse:
            why = ["(You only have ${:,} from Kofu - you can't bid ${:,}!)".format(purse, bid)]
        elif bid <= theirs:
            why = ["Auctioneer: ${:,}? The bid already stands at ${:,} - you have to go higher!".format(bid, theirs)]
        else:
            why = None
        if why:
            _say_then(state, why, lambda: _auction(state, au, [], at))
            return
        if at + 1 < len(rounds):
            _say_then(state, ["You: ${:,}!".format(bid)], lambda: _auction(state, au, [], at + 1))
            return
        story.story_flags[au["flag"]] = True
        story.money = getattr(story, "money", 0) + purse - bid
        _say_then(state, ["You: ${:,}!".format(bid), "Auctioneer: ...No one? Sold! The {} goes for ${:,}!".format(au["lot"], bid),
                          "You keep the change: ${:,}.".format(purse - bid)] + list(au.get("won") or []), lambda: None)

    ask = list(lines or []) + ["Bidder: ${:,}!".format(theirs), "(You have ${:,}. Beat the bid!)".format(purse)]
    rows = [("${:,}".format(c), c) for c in choices]
    _say_then(state, ask, lambda: game.change_state(PickListState(game, state, "YOUR BID?", rows, picked)))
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


def _slope(state, sl, lines, show):
    """Grusha's Snow Slope Run: see the module's notes."""
    game = state.game
    flags = game.story_manager.story_flags
    if sl.get("start"):
        flags["pd_slope_on"] = True
        game._pd_slope_t0 = time.monotonic()
        show(list(lines or []))
        return True
    t0 = getattr(game, "_pd_slope_t0", None)
    flags.pop("pd_slope_on", None)
    game._pd_slope_t0 = None
    secs = time.monotonic() - t0 if t0 else None
    if secs is not None and secs <= float(sl.get("limit", 90)):
        flags[sl["flag"]] = True
        show(["Goal! Your time: {:.1f} seconds.".format(secs)] + list(sl.get("won") or []))
    else:
        show((["Goal... but your time was {:.1f} seconds.".format(secs)] if secs is not None else []) + list(sl.get("late") or []))
    return True
