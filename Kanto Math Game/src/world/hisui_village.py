"""Jubilife Village's services (Hisui batch 9, 12-02; Pokemon Legends: Arceus), through the region hook: event
{"world": "hisui_village", ...}.

- {"pastures": True}: Marie's Pastures - your Pokemon storage (the PC's boxes).
- {"trade_give": True}: Simona's Trading Post - give one of your party away for Merit Points (Jordan 12-02, questions 16:
  "from Pokemon given away"; PLA's Merit Points come from other players' lost satchels online). merit(p) points each,
  kept in story_flags["hi_merit_points"]. Never your last Pokemon.
- {"trade_shop": True}: spend Merit Points on the Trading Post's shelf (SHELF).
- {"charm": True}: Lucille's charm - the Shiny Charm once your Hisui Pokedex is complete (hisui_story "dex_complete").
An event's own "flag" / "gift_item" are set here too (the story runner hands world events over before its own).
"""
EVENT_HANDLES = ("flag", "gift_item")   # (this module sets an event's own flag and gifts: common.py leaves them to it)
MP = "hi_merit_points"
SHELF = (("RARE_CANDY", 40), ("PP_UP", 60), ("ABILITY_CAPSULE", 100), ("NUGGET", 20), ("STAR_PIECE", 30),
         ("COMET_SHARD", 80))   # (our pick: PLA's Trading Post sells Exp. Candy, Grit, Ability Capsules, rare berries...)


def merit(p):
    """Merit Points for a Pokemon given away: 5, plus one for every 5 levels."""
    return 5 + int(getattr(p, "level", 1) or 1) // 5


def points(story):
    return int((story.story_flags or {}).get(MP, 0) or 0)


def _back(state, game):
    if hasattr(state, "is_resuming"):
        state.is_resuming = True
    game.change_state(state)


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    if ev.get("flag"):
        story.story_flags[ev["flag"]] = True
    for k, n in (ev.get("gift_item") or {}).items():
        story.add_item(k, int(n))
    out = list(lines or [])
    if ev.get("pastures"):
        from src.states.overworld.common import _say_then
        from src.states.systems.pc import PCState
        _say_then(state, out or ["Marie: Your Pokemon are safe in the pastures. Who would you like to see?"],
                  lambda: game.change_state(PCState(game, state)))
        return
    if ev.get("trade_give"):
        return _give(state, game, story, out, show)
    if ev.get("trade_shop"):
        return _shop(state, game, story, out, show)
    if ev.get("charm"):
        from src.world import hisui_story
        if story.inventory.get("SHINY_CHARM", 0) > 0:
            show(out + ["Lucille: It suits you. May it bring you many shining Pokemon."])
        elif hisui_story.condition(story, "dex_complete"):
            story.add_item("SHINY_CHARM", 1)
            show(out + ["Lucille: Every Pokemon of Hisui, recorded... Then this charm is yours.",
                        "%s received the Shiny Charm!" % game.player_name])
        else:
            show(out + ["Lucille: My charms are for those who truly know Hisui's Pokemon. Fill your Pokedex, then come back."])
        return
    if out:
        show(out)


def _give(state, game, story, out, show):
    from src.states.overworld.common import _say_then
    from src.states.systems.party_menu import PokemonPartyMenuState
    team = [p for p in story.player_team if p is not None]
    if len(team) <= 1:
        show(out + ["Simona: You'd give away your only partner? I couldn't take it, dear."])
        return

    def picked(i):
        team_now = story.player_team
        if i is None or i >= len(team_now) or team_now[i] is None or len([p for p in team_now if p]) <= 1:
            return _back(state, game)
        p = team_now.pop(i)
        got = merit(p)
        story.story_flags[MP] = points(story) + got
        _back(state, game)
        show(["Simona: I'll find %s a good home. Here's %d Merit Points - you have %d now." %
              (getattr(p, "display_name", None) or getattr(p, "name", "it"), got, points(story))])
    _say_then(state, out or ["Simona: Which Pokemon will you give to the Trading Post?"],
              lambda: game.change_state(PokemonPartyMenuState(game, state, context="use_item", on_select=picked,
                                                              on_cancel=lambda: _back(state, game))))


def _shop(state, game, story, out, show):
    from src.pokemon import forms
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    opts = [("%s - %d MP" % (forms.item_label(k).upper(), cost), k) for k, cost in SHELF]

    def chose(k):
        cost = dict(SHELF)[k]
        _back(state, game)
        if points(story) < cost:
            show(["Simona: That's %d Merit Points, dear - you have %d." % (cost, points(story))])
            return
        story.story_flags[MP] = points(story) - cost
        story.add_item(k, 1)
        show(["You traded %d Merit Points for a %s. (%d left)" % (cost, forms.item_label(k).upper(), points(story))])
    _say_then(state, out or ["Simona: You have %d Merit Points. What catches your eye?" % points(story)],
              lambda: game.change_state(PickListState(game, state, "Merit Points: %d" % points(story), opts, chose)))
