"""The Berry Pots screen (HGSS; Jordan 12-13): use them from the Bag. Four pots - pick one to plant (Mulch first if you
have any), water it (the Squirt Bottle) or pick its Berries. The growing itself is the shared Berry engine:
src/world/berries.py (POT_AREA)."""
from src.world import berries


def _say(game, back, lines, then=None):
    """Back to where the pots were opened from (the Bag), then the lines."""
    if hasattr(back, "_back_to_bag"):
        back._back_to_bag(None)
    else:
        game.change_state(back)
    if lines:
        game.show_dialogue(lines, callback=then)


def open_pots(game, back):
    from src.states.systems.pick_list import PickListState
    story = game.story_manager
    rows = [(berries.pot_label(story, i), i) for i in range(berries.POTS)]

    def picked(i):
        if i is None:
            return
        rec = berries.settle(story, i) or {"berry": None}
        if berries.stage(rec) is not None:
            lines, _ = berries.touch(story, berries.POT_AREA, (i, 0), None)
            game.data.save()
            return _say(game, back, lines)
        if not berries.plantable(story):
            return _say(game, back, ["You have no Berries to plant."])
        mulch = [m for m in berries.MULCHES if story.inventory.get(m, 0) > 0]
        if mulch:
            rows_m = [(f"{m.replace('_', ' ').upper()} ({berries.MULCHES[m]})", m) for m in mulch] + [("NO MULCH", "none")]
            game.change_state(PickListState(game, back, "SPREAD MULCH FIRST?", rows_m,
                                            lambda m: None if m is None else _plant(game, back, i, None if m == "none" else m)))
        else:
            _plant(game, back, i, None)

    game.change_state(PickListState(game, back, "BERRY POTS", rows, picked))


def _plant(game, back, i, mulch):
    from src.states.berry_patch import PlantBerryState
    story = game.story_manager

    def put(berry):
        lines = berries.plant(story, berries.POT_AREA, (i, 0), berry, mulch=mulch)
        game.data.save()
        _say(game, back, lines)
    game.change_state(PlantBerryState(game, back, put))
