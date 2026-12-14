"""The Pokemon Center 2F desks point at the game's co-op (Jordan 12-13, canon gaps, Kanto G10: "Attendants point at the
game's co-op"). FireRed's upstairs has the Cable Club: the Union Room, the Trade Center and the Colosseum, over the GBA's
link. Here each attendant tells you what it's for and offers to open a co-op session (Options' CO-OP screen,
src/states/coop_lobby.py) so friends on the same Wi-Fi can join from their title screen (JOIN SESSION). A session
already open: they say so.
    event {"world": "coop_desk", "desk": "union" | "trade" | "colosseum"}"""

DESKS = {
    "union": ["Welcome to the Union Room!",
              "Friends playing on the same Wi-Fi can meet up here. Open a co-op session, and they join it from their title screen."],
    "trade": ["Welcome to the Trade Center!",
              "Trade Pokemon with friends in a co-op session. Open one, and a friend joins from their title screen."],
    "colosseum": ["Welcome to the Colosseum!",
                  "Battle side by side with friends in a co-op session. Open one, and a friend joins from their title screen."],
}


def event(state, ev, lines, show):
    game = state.game
    head = list(lines or []) + list(DESKS.get(ev.get("desk"), DESKS["union"]))
    crush = ev.get("desk") == "union" and game.story_manager.inventory.get("POWDER_JAR")   # (FireRed's Direct Corner: the Berry crusher, once
    if getattr(game, "coop_host", None) is not None and not crush:                         #  Cerulean's man has given you the Powder Jar)
        show(head + ["Your co-op session is open already. Friends can join it now!"])
        return
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then

    def done(v):
        game.change_state(state)
        if v == "crush":
            from src.world import berry_powder
            berry_powder.crush(state)
        elif v == "open":
            from src.states.coop_lobby import CoopState
            game.change_state(CoopState(game, state, "host"))
        else:
            _say_then(state, ["Please come again!"], None)

    rows = ([] if getattr(game, "coop_host", None) is not None else [("OPEN A SESSION", "open")]) + \
        ([("BERRY CRUSH", "crush")] if crush else []) + [("NOT NOW", None)]
    if crush:
        head = head + ["And our new Berry crusher is here too, for your Powder Jar."]
    _say_then(state, head, lambda: game.change_state(PickListState(game, state, "What would you like to do?" if crush else "Open a co-op session?",
                                                                     rows, done)))
