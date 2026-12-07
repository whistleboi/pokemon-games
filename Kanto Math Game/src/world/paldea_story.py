"""Paldea's own story mechanics on its walked maps (12-06, the pilot: Scarlet / Violet's opening, in our words).

Conditions ("world:paldea_story:<arg>"):
    scarlet / violet - the side picked at the start (src/world/paldea_version.py); none picked yet counts as Scarlet,
    the game file we have. Who looks different by side (Director Clavell's and Clive's clothes) is listed twice.

Events ({"world": "paldea_story", ...}):
    "houndoom": {"id", "level"} - Inlet Grotto's Houndoom (Bulbapedia's walkthrough, part 2): your partner can't touch
        it, and after two turns the weak dragon from the beach leaps in and drives it off. Nothing is won or lost; you
        can't run or open the Bag. The event's flag says it happened.
    "legend": True - the dragon (Koraidon / Miraidon by side) comes with you, its Poke Ball from Arven: your ride, not a
        member of your team (flag pd_legend; the ride itself comes with Systems' shared rides).
"""
from src.world import paldea_version as pv

HOUNDOOM_TURNS = 2


def condition(story, arg):
    side = pv.version(story) or "SCARLET"
    if arg in ("scarlet", "violet"):
        return side == arg.upper()
    return False


def event(state, ev, lines, show):
    if ev.get("houndoom"):
        return _houndoom(state, ev, lines)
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
