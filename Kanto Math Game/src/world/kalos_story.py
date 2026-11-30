"""Kalos's own story conditions and events (11-29, the pilot), through main's region hook: "world:kalos_story:<arg>".

- "female_player" / "male_player": X / Y's rival is Serena for a boy and Calem for a girl (our characters, by look:
  unova_story.female).
- "version_x" / "version_y": the version picked at the start (src/world/kalos_version.py)."""
from src.world.unova_story import female


def condition(story, arg):
    if arg == "female_player":
        return female(story)
    if arg == "male_player":
        return not female(story)
    if arg.startswith("item:"):   # (an item in the Bag: a Fossil to restore, Ambrette's lab)
        return (getattr(story, "inventory", {}) or {}).get(arg[5:], 0) > 0
    if arg in ("version_x", "version_y"):   # (the version picked at the start: src/world/kalos_version.py)
        return (story.story_flags or {}).get("kalos_version") == arg[-1].upper()
    return False


KANTO = {1: ("Bulbasaur", "VENUSAURITE"), 4: ("Charmander", None), 7: ("Squirtle", "BLASTOISINITE")}


def _stone(story, pid):
    if pid == 4:   # (Charizardite X in X, Y in Y: Sycamore's gift by the version)
        return "CHARIZARDITE_Y" if (story.story_flags or {}).get("kalos_version") == "Y" else "CHARIZARDITE_X"
    return KANTO[pid][1]


def event(state, ev, lines, show):
    """{"world": "kalos_story", "kanto_starter": true}: Sycamore's second Pokemon, chosen from Bulbasaur, Charmander and
    Squirtle at Lv. 10, and its Mega Stone (X / Y, the Lab's third floor; Bulbapedia's walkthrough, part 3)."""
    if not ev.get("kanto_starter"):
        return False
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import story_events
    from src.pokemon import forms
    game = state.game
    story = game.story_manager
    if story.story_flags.get("xy_kanto_starter"):
        show(["Sycamore: Take good care of it! Mega Evolution is waiting to be understood."])
        return True

    def picked(v):
        if v is None:
            show(["Sycamore: Take your time! They'll wait for you."])
            return
        story.story_flags["xy_kanto_starter"] = int(v)
        got = [story_events.gift_pokemon(game, int(v), 10, None)]
        stone = _stone(story, int(v))
        story.inventory[stone] = story.inventory.get(stone, 0) + 1
        got += ["Sycamore: Since you chose %s, take this Mega Stone too." % KANTO[int(v)][0],
                "%s received the %s!" % (getattr(game, "player_name", "You"), forms.item_label(stone).upper())]
        show(got)
    rows = [(name.upper(), pid) for pid, (name, _s) in KANTO.items()]
    _say_then(state, list(lines or []), lambda: game.change_state(PickListState(game, state, "WHICH POKEMON?", rows, picked)))
    return True
